#!/usr/bin/env python3
"""
切り出したスプライトに名前を付け、Unity プロジェクトへ書き出すツール

ラベルファイル art/labels/<category>/<sheet>.json を読み、
Game/Assets/Art/ 以下に PNG と art_index.json を生成します。
（Unity 側の GameKit メニューが art_index.json からアニメーションクリップを作ります）

ラベルファイルの書式:
{
  "pivot": "bottom",            // bottom(足元) / center。省略時はカテゴリで自動
  "resize": 1.0,                // このシートだけ追加で拡大縮小したい場合（例 0.5）
  "fit": [16, 16],              // 単体スプライトをこの大きさに合わせる（地形タイル用。グループごとにも書ける）
  （グループごとに "resize" を書くと、そのグループだけ拡大縮小。NEARESTなので 0.5 など整数分の1を推奨）
  "groups": [
    {"name": "player_idle", "kind": "anim", "row": 0, "cols": "0-3", "fps": 6, "loop": true},
    {"name": "player_attack", "kind": "anim",
     "frames": ["r03c00", "r03c01+r03c02", "r03c03"], "fps": 14, "loop": false},
    {"name": "chest_wood_closed", "kind": "single", "sprite": "r01c00"},
    {"kind": "singles", "row": 2, "names": ["copper_ore", "iron_ore", null, "gold_ore"]},
    {"name": "sky", "kind": "background", "sprite": "r00c00"}
  ]
}
- "r03c01+r03c02" のように + でつなぐと、別々に切り出された部品（剣の軌跡など）を
  元の位置関係のまま1枚に合成します。
- "cols" は "0-3", "0,2,4", "all" が使えます。
- names に null を入れた列は書き出しません。

使い方:
    python tools/apply_labels.py            # 全ラベルを適用
    python tools/apply_labels.py --check    # 書き出さずに検証だけ
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SLICED = ROOT / "art" / "sliced"
LABELS = ROOT / "art" / "labels"
DEFAULT_ASSETS = ROOT / "Game" / "Assets"

BOTTOM_PIVOT_CATEGORIES = {"player", "enemies", "npc", "characters", "bosses"}
NAME_RE = re.compile(r"^[a-z0-9_]+$")


def parse_cols(spec, available: list[int]) -> list[int]:
    if spec in (None, "all"):
        return sorted(available)
    if isinstance(spec, list):
        return [int(c) for c in spec]
    out = []
    for part in str(spec).split(","):
        part = part.strip()
        if "-" in part:
            a, b = part.split("-")
            out.extend(range(int(a), int(b) + 1))
        elif part:
            out.append(int(part))
    return out


class Sheet:
    def __init__(self, category: str, stem: str):
        self.dir = SLICED / category / stem
        mf = self.dir / "manifest.json"
        if not mf.exists():
            raise FileNotFoundError(f"{mf} がありません。先に slice_sprites.py を実行してください")
        with open(mf, encoding="utf-8") as f:
            self.manifest = json.load(f)
        self.scale = float(self.manifest.get("scale", 1.0)) or 1.0
        self.by_id = {s["id"]: s for s in self.manifest["sprites"]}

    def cols_in_row(self, row: int) -> list[int]:
        return [s["col"] for s in self.manifest["sprites"] if s["row"] == row]

    def load(self, spec: str) -> tuple[Image.Image, tuple[float, float]]:
        """'r00c01' または 'r00c01+r00c02' を読み込み、(画像, 元シート上の左上座標/scale) を返す"""
        ids = [p.strip() for p in spec.split("+")]
        for i in ids:
            if i not in self.by_id:
                raise KeyError(f"{self.dir.name}: スプライト {i} は存在しません")
        if len(ids) == 1:
            s = self.by_id[ids[0]]
            return Image.open(self.dir / f"{ids[0]}.png").convert("RGBA"), (s["src"][0] / self.scale, s["src"][1] / self.scale)
        parts = []
        for i in ids:
            s = self.by_id[i]
            parts.append((Image.open(self.dir / f"{i}.png").convert("RGBA"),
                          round(s["src"][0] / self.scale), round(s["src"][1] / self.scale)))
        x0 = min(p[1] for p in parts)
        y0 = min(p[2] for p in parts)
        W = max(p[1] + p[0].width for p in parts) - x0
        H = max(p[2] + p[0].height for p in parts) - y0
        canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        for im, x, y in parts:
            canvas.alpha_composite(im, (x - x0, y - y0))
        return canvas, (x0, y0)


def foot_anchor_x(im: Image.Image) -> float:
    """足元（下25%）の不透明ピクセルの平均 x。剣を振っても体がぶれない基準点"""
    a = np.asarray(im.getchannel("A")) > 0
    h = a.shape[0]
    low = a[int(h * 0.75):]
    ys, xs = np.nonzero(low if low.any() else a)
    return float(xs.mean()) if xs.size else im.width / 2


def align_frames(frames: list[Image.Image], pivot: str) -> list[Image.Image]:
    """全フレームを同じキャンバスサイズにそろえ、基準点を中央下（or 中央）に置く"""
    if pivot == "bottom":
        anchors = [foot_anchor_x(f) for f in frames]
        half = max(max(a, f.width - a) for a, f in zip(anchors, frames))
        W = int(np.ceil(half * 2))
        H = max(f.height for f in frames)
        out = []
        for a, f in zip(anchors, frames):
            c = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            c.alpha_composite(f, (int(round(W / 2 - a)), H - f.height))
            out.append(c)
        return out
    W = max(f.width for f in frames)
    H = max(f.height for f in frames)
    W += W % 2
    H += H % 2
    out = []
    for f in frames:
        c = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        c.alpha_composite(f, ((W - f.width) // 2, (H - f.height) // 2))
        out.append(c)
    return out


def save_if_changed(im: Image.Image, path: Path, written: set):
    path.parent.mkdir(parents=True, exist_ok=True)
    written.add(path.resolve())
    if path.exists():
        try:
            old = Image.open(path)
            if old.size == im.size and old.mode == im.mode and old.tobytes() == im.tobytes():
                return
        except Exception:
            pass
    im.save(path)


def resized(im: Image.Image, k: float) -> Image.Image:
    if abs(k - 1.0) < 1e-6:
        return im
    return im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.Resampling.NEAREST)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--assets", type=Path, default=DEFAULT_ASSETS, help="Unity の Assets フォルダ")
    p.add_argument("--check", action="store_true", help="検証のみ（書き出さない）")
    a = p.parse_args(argv)

    assets: Path = a.assets
    art = assets / "Art"
    sprite_root = art / "Sprites"
    bg_root = art / "Backgrounds"
    label_files = sorted(LABELS.rglob("*.json"))
    if not label_files:
        print(f"ラベルファイルがありません: {LABELS}")
        return 1
    if not a.check and not assets.exists():
        print(f"Unity の Assets フォルダが見つかりません: {assets}")
        return 1

    entries, errors, written, names = [], [], set(), {}
    for lf in label_files:
        rel = lf.relative_to(LABELS)
        category = rel.parts[0] if len(rel.parts) > 1 else "misc"
        stem = lf.stem
        try:
            with open(lf, encoding="utf-8") as f:
                label = json.load(f)
            sheet = Sheet(category, stem)
        except Exception as e:
            errors.append(f"{rel}: {e}")
            continue
        pivot_default = label.get("pivot") or ("bottom" if category in BOTTOM_PIVOT_CATEGORIES else "center")
        k = float(label.get("resize", 1.0))

        for gi, g in enumerate(label.get("groups", [])):
            kind = g.get("kind", "single")
            pivot = g.get("pivot", pivot_default)
            try:
                if kind == "singles":
                    row = int(g["row"])
                    cols = parse_cols(g.get("cols"), sheet.cols_in_row(row))
                    items = [(n, f"r{row:02d}c{c:02d}") for n, c in zip(g["names"], cols) if n]
                    if len(g["names"]) > len(cols):
                        errors.append(f"{rel} groups[{gi}]: names が列数({len(cols)})より多い")
                    for n, sid in items:
                        g2 = {"name": n, "kind": "single", "sprite": sid, "pivot": pivot, **({"fit": g["fit"]} if "fit" in g else {})}
                        label.setdefault("_expanded", []).append(g2)
                    continue
                group_list = [g]
            except Exception as e:
                errors.append(f"{rel} groups[{gi}]: {e}")
                continue
            label.setdefault("_expanded", []).extend(group_list)

        for g in label.get("_expanded", []):
            name, kind = g.get("name"), g.get("kind", "single")
            pivot = g.get("pivot", pivot_default)
            if not name or not NAME_RE.match(name):
                errors.append(f"{rel}: 名前 '{name}' は英小文字・数字・_ のみにしてください")
                continue
            if name in names:
                errors.append(f"{rel}: 名前 '{name}' が {names[name]} と重複しています")
                continue
            names[name] = str(rel)
            try:
                if kind == "anim":
                    if "frames" in g:
                        specs = list(g["frames"])
                    else:
                        row = int(g["row"])
                        specs = [f"r{row:02d}c{c:02d}" for c in parse_cols(g.get("cols"), sheet.cols_in_row(row))]
                    if not specs:
                        raise ValueError("フレームが0枚です")
                    frames = [resized(sheet.load(s)[0], float(g.get("resize", k))) for s in specs]
                    frames = align_frames(frames, pivot)
                    paths = []
                    for i, im in enumerate(frames):
                        out = sprite_root / category / name / f"{name}_{i:02d}.png"
                        if not a.check:
                            save_if_changed(im, out, written)
                        paths.append(out.relative_to(assets.parent).as_posix())
                    entries.append({"name": name, "kind": "anim", "category": category, "pivot": pivot,
                                    "fps": float(g.get("fps", 10)), "loop": bool(g.get("loop", True)),
                                    "frames": paths, "size": list(frames[0].size)})
                elif kind in ("single", "background"):
                    im = resized(sheet.load(g["sprite"])[0], float(g.get("resize", k)))
                    fit = g.get("fit", label.get("fit"))  # 例 [16, 16]: タイルをぴったりこの大きさにする
                    if fit:
                        im = im.resize((int(fit[0]), int(fit[1])), Image.Resampling.NEAREST)
                    root = bg_root if kind == "background" else sprite_root / category
                    out = root / f"{name}.png"
                    if not a.check:
                        save_if_changed(im, out, written)
                    entries.append({"name": name, "kind": kind, "category": category, "pivot": pivot,
                                    "fps": 0.0, "loop": False,
                                    "frames": [out.relative_to(assets.parent).as_posix()], "size": list(im.size)})
                else:
                    errors.append(f"{rel}: 不明な kind '{kind}'")
            except Exception as e:
                errors.append(f"{rel} '{name}': {e}")

    if errors:
        print("エラー:")
        for e in errors:
            print("  -", e)

    n_anim = sum(1 for e in entries if e["kind"] == "anim")
    print(f"{len(entries)} 件（アニメ {n_anim} / 単体 {len(entries) - n_anim}）")
    if a.check:
        return 1 if errors else 0

    # このツールが管理するフォルダから、今回出力しなかった古いファイルを削除
    removed = 0
    for root in (sprite_root, bg_root):
        if not root.exists():
            continue
        for f in root.rglob("*.png"):
            if f.resolve() not in written:
                f.unlink()
                meta = f.with_name(f.name + ".meta")
                if meta.exists():
                    meta.unlink()
                removed += 1
    art.mkdir(parents=True, exist_ok=True)
    index = {"pixels_per_unit": 16, "entries": entries}
    with open(art / "art_index.json", "w", encoding="utf-8") as f:
        json.dump(index, f, ensure_ascii=False, indent=1)
    print(f"書き出し先: {art}  （古いファイル削除 {removed} 件）")
    print("Unity でメニュー GameKit > Build Animation Clips を実行してください")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
