#!/usr/bin/env python3
"""
AI生成スプライトシート自動切り出しツール

背景（単色 or 透過）を除去し、素材ごとに切り出し、行ごとに並べて番号を付け、
ドット絵の「1ドットの大きさ」を推定して本来の解像度へ縮小します。

使い方:
    python tools/slice_sprites.py --all
    python tools/slice_sprites.py art/raw/enemies/enemies_a.png

出力 (art/sliced/<category>/<sheet>/):
    rRRcCC.png      切り出し後のスプライト（縮小・減色済み）
    manifest.json   各スプライトの元座標・サイズ・行列番号
    boxes.png       元画像に切り出し枠と番号を描いた確認用画像
    contact.png     切り出し結果を行ごとに並べた確認用画像

シートごとの調整は art/slice_config.json に書きます（例は --help 参照）:
    {
      "enemies/enemies_a.png": {"gap": 6, "scale": 4.0, "tol": 40},
      "backgrounds/*": {"whole": true}
    }
"""
from __future__ import annotations

import argparse
import fnmatch
import json
import math
import sys
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "art" / "raw"
OUT_DIR = ROOT / "art" / "sliced"
CONFIG_PATH = ROOT / "art" / "slice_config.json"
IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp"}

# カテゴリごとの既定値（slice_config.json で上書き可）
CATEGORY_DEFAULTS = {
    # 背景はグラデーション中心でドット推定が効きにくいので、プロンプト通り 4px=1ドットを既定に
    "backgrounds": {"whole": True, "scale": 4, "colors": 96},
}


# ---------------------------------------------------------------- utilities

def font(size: int):
    try:
        return ImageFont.load_default(size=size)
    except TypeError:  # Pillow < 10.1
        return ImageFont.load_default()


def load_config() -> dict:
    if CONFIG_PATH.exists():
        with open(CONFIG_PATH, encoding="utf-8") as f:
            return json.load(f)
    return {}


def options_for(rel: str, category: str, cli: dict, config: dict) -> dict:
    opts = dict(CATEGORY_DEFAULTS.get(category, {}))
    # パターン（ワイルドカード）→ 完全一致の順で適用
    for key, val in config.items():
        if key.startswith("_") or not isinstance(val, dict):
            continue
        if key != rel and fnmatch.fnmatch(rel, key):
            opts.update(val)
    if rel in config:
        opts.update(config[rel])
    opts.update({k: v for k, v in cli.items() if v is not None})
    return opts


# ---------------------------------------------------------------- background

def is_chroma(rgb: np.ndarray) -> bool:
    """マゼンタ/グリーンバックのような『絵に使われない色』か"""
    r, g, b = [int(x) for x in rgb]
    mx, mn = max(r, g, b), min(r, g, b)
    return mx > 150 and (mx - mn) > 120


def detect_background(arr: np.ndarray) -> np.ndarray:
    h, w, _ = arr.shape
    bw = max(2, min(h, w) // 200)
    border = np.concatenate([
        arr[:bw].reshape(-1, 3), arr[-bw:].reshape(-1, 3),
        arr[:, :bw].reshape(-1, 3), arr[:, -bw:].reshape(-1, 3),
    ]).astype(np.int32)
    q = (border // 16)
    keys = q[:, 0] * 256 + q[:, 1] * 16 + q[:, 2]
    vals, counts = np.unique(keys, return_counts=True)
    top = vals[np.argmax(counts)]
    sel = border[keys == top]
    return np.median(sel, axis=0)


def foreground_mask(img: Image.Image, opts: dict) -> tuple[np.ndarray, np.ndarray, str]:
    """前景マスクと RGB 配列、背景の説明を返す"""
    rgba = np.asarray(img.convert("RGBA")).astype(np.int32)
    rgb = rgba[..., :3]
    alpha = rgba[..., 3]

    if opts.get("bg", "auto") == "auto" and (alpha < 16).mean() > 0.05:
        return alpha >= 128, rgb, "alpha"

    bg_opt = opts.get("bg", "auto")
    if bg_opt != "auto":
        s = bg_opt.lstrip("#")
        bg = np.array([int(s[i:i + 2], 16) for i in (0, 2, 4)])
    else:
        bg = detect_background(rgb)

    tol = float(opts.get("tol", 48))
    dist = np.sqrt(((rgb - bg) ** 2).sum(axis=2))
    near_bg = dist <= tol

    if is_chroma(bg):
        # 絵の中に背景色は出てこない前提 → 色だけで抜く
        mask = ~near_bg
        # 輪郭に残る背景色のにじみを1周だけ削る
        weak = dist <= tol * 2.2
        edge = mask & ~ndimage.binary_erosion(mask)
        mask &= ~(edge & weak)
        # にじみの残り（背景色寄りの色味）を中和
    else:
        # 白・灰など絵にも使われる色 → 外周からつながる背景だけ抜く
        lab, _ = ndimage.label(near_bg)
        touching = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
        touching = touching[touching > 0]
        outside = np.isin(lab, touching)
        # 閉じた背景色の穴のうち大きいもの（腕と体のすき間など）も抜く
        hole_min = float(opts.get("hole_area", 0.00025)) * near_bg.size
        hole_lab, n = ndimage.label(near_bg & ~outside)
        if n:
            sizes = ndimage.sum(np.ones_like(hole_lab), hole_lab, index=np.arange(1, n + 1))
            big = np.where(sizes >= hole_min)[0] + 1
            outside |= np.isin(hole_lab, big)
        mask = ~outside
        weak = dist <= tol * 1.6
        edge = mask & ~ndimage.binary_erosion(mask)
        mask &= ~(edge & weak)

    desc = "#%02X%02X%02X tol=%g" % (int(bg[0]), int(bg[1]), int(bg[2]), tol)
    return mask, rgb, desc


# ---------------------------------------------------------------- components

@dataclass
class Sprite:
    x0: int
    y0: int
    x1: int  # exclusive
    y1: int
    mask: np.ndarray  # (y1-y0, x1-x0) bool
    area: int
    row: int = -1
    col: int = -1
    touches_edge: bool = False
    out_size: tuple = (0, 0)

    @property
    def id(self) -> str:
        return f"r{self.row:02d}c{self.col:02d}"

    @property
    def cy(self) -> float:
        return (self.y0 + self.y1) / 2

    @property
    def cx(self) -> float:
        return (self.x0 + self.x1) / 2


def find_sprites(mask: np.ndarray, opts: dict) -> tuple[list[Sprite], int]:
    h, w = mask.shape
    gap = opts.get("gap", "auto")
    gap = 1 if gap == "auto" else int(gap)
    min_area = opts.get("min_area", "auto")
    min_area = max(6, int(h * w * 0.00002)) if min_area == "auto" else int(min_area)
    attach = float(opts.get("attach", 0.5))  # 破片を吸着させる距離（本体サイズ中央値に対する比）

    # 1) ほぼ隙間なしでラベリング（隣の素材とくっつけないため）
    grown = ndimage.binary_dilation(mask, structure=np.ones((2 * gap + 1, 2 * gap + 1), bool)) if gap > 0 else mask
    lab, n = ndimage.label(grown, structure=np.ones((3, 3), bool))
    lab = np.where(mask, lab, 0)
    if n == 0:
        return [], 0
    idx = np.arange(1, n + 1)
    areas = ndimage.sum(mask, lab, idx).astype(int)
    slices = ndimage.find_objects(lab)

    # 2) 大きい塊＝本体、小さい塊＝破片（粒エフェクト・目のハイライト等）に分ける
    big_areas = np.sort(areas)[::-1][: max(1, n // 2)]
    ref = float(np.median(big_areas))
    is_main = areas >= max(min_area, ref * float(opts.get("main_ratio", 0.12)))
    main_ids = idx[is_main]
    sizes = [max(slices[i - 1][0].stop - slices[i - 1][0].start, slices[i - 1][1].stop - slices[i - 1][1].start)
             for i in main_ids]
    reach = attach * (float(np.median(sizes)) if sizes else 0)

    # 3) 破片を一番近い本体に吸着（距離変換で最寄りの本体ピクセルを求める）
    owner = {int(i): int(i) for i in main_ids}
    dropped = 0
    frag_ids = idx[~is_main]
    if frag_ids.size and main_ids.size:
        main_mask = np.isin(lab, main_ids)
        dist, (iy, ix) = ndimage.distance_transform_edt(~main_mask, return_indices=True)
        for i in frag_ids:
            sl = slices[i - 1]
            sub = lab[sl] == i
            d = np.where(sub, dist[sl], np.inf)
            k = np.unravel_index(np.argmin(d), d.shape)
            if d[k] <= reach:
                y, x = sl[0].start + k[0], sl[1].start + k[1]
                owner[int(i)] = int(lab[iy[y, x], ix[y, x]])
            elif areas[i - 1] >= min_area * 4:
                owner[int(i)] = int(i)  # 離れていても大きめなら独立した素材として残す
            else:
                dropped += 1
    elif frag_ids.size:
        for i in frag_ids:
            owner[int(i)] = int(i)

    groups: dict[int, list[int]] = {}
    for i, o in owner.items():
        groups.setdefault(o, []).append(i)

    sprites = []
    for o, members in groups.items():
        y0 = min(slices[i - 1][0].start for i in members)
        y1 = max(slices[i - 1][0].stop for i in members)
        x0 = min(slices[i - 1][1].start for i in members)
        x1 = max(slices[i - 1][1].stop for i in members)
        m = np.isin(lab[y0:y1, x0:x1], members)
        sp = Sprite(int(x0), int(y0), int(x1), int(y1), m, int(m.sum()))
        sp.touches_edge = x0 == 0 or y0 == 0 or x1 == w or y1 == h
        sprites.append(sp)
    return sprites, dropped


def assign_rows(sprites: list[Sprite]) -> int:
    """縦位置が重なるもの同士を同じ行にする"""
    rows: list[list[Sprite]] = []
    for sp in sorted(sprites, key=lambda s: s.cy):
        best, best_ov = None, 0.0
        for r in rows:
            ry0 = np.median([s.y0 for s in r])
            ry1 = np.median([s.y1 for s in r])
            ov = min(sp.y1, ry1) - max(sp.y0, ry0)
            need = 0.5 * min(sp.y1 - sp.y0, ry1 - ry0)
            if ov >= need and ov > best_ov:
                best, best_ov = r, ov
        if best is None:
            rows.append([sp])
        else:
            best.append(sp)
    rows.sort(key=lambda r: np.median([s.cy for s in r]))
    for ri, r in enumerate(rows):
        for ci, sp in enumerate(sorted(r, key=lambda s: s.cx)):
            sp.row, sp.col = ri, ci
    return len(rows)


# ---------------------------------------------------------------- pixel scale

def estimate_scale(rgb: np.ndarray, mask: np.ndarray) -> float:
    """ドット絵の『1ドット＝何ピクセルか』を、同色ランの長さの分布から推定する"""
    # 色の境目（エッジ）の位置を求め、隣り合うエッジ間の距離が
    # 「s の整数倍」に最もよく揃う s を探す。ぼかし・圧縮ノイズに強い。
    img = rgb.astype(np.int32)
    dists = []
    for arr, m in ((img, mask), (img.transpose(1, 0, 2), mask.T)):
        g = np.abs(np.diff(arr, axis=1)).max(axis=2).astype(np.int32)
        g[~(m[:, 1:] & m[:, :-1])] = 0
        # 横方向の極大だけ残す（ぼけたエッジを1本にする）
        left = np.pad(g, ((0, 0), (1, 0)))[:, :-1]
        right = np.pad(g, ((0, 0), (0, 1)))[:, 1:]
        edge = (g >= 40) & (g >= left) & (g > right)
        step = max(1, arr.shape[0] // 400)
        for y in range(0, arr.shape[0], step):
            idx = np.flatnonzero(edge[y])
            if idx.size < 2:
                continue
            d = np.diff(idx)
            # 間が透明でない（同じ素材の中の）距離だけ使う
            dists.append(d[(d >= 2) & (d <= 64)])
    if not dists:
        return 1.0
    d = np.concatenate(dists).astype(float)
    if d.size < 150:
        return 1.0
    cands = np.arange(2.0, 16.01, 0.05)
    scores = np.array([np.cos(2 * np.pi * d / s).mean() for s in cands])
    best = scores.max()
    if best < 0.3:
        return 1.0  # ドット格子が見つからない（すでに等倍 or ドット絵でない）
    # s の約数（s/2, s/3…）も高得点になるので、ほぼ最高点の中で最大の s を採る
    ok = cands[scores >= best * 0.9]
    return float(round(ok.max(), 2))


def downscale(rgb_crop: np.ndarray, mask_crop: np.ndarray, scale: float, palette: Image.Image | None,
              smooth: bool = False) -> Image.Image:
    """smooth=False: ドット格子がある絵（各ドットの中心を採る）/ True: 格子が無い絵（面積平均→減色）"""
    h, w = mask_crop.shape
    m = mask_crop.astype(np.float32)
    # 透明部分のRGBはゴミ（グラデーション等）なので、縮小前に前景色だけで埋めておく
    rgb = rgb_crop.astype(np.float32) * m[..., None]
    if scale <= 1.01:
        out = Image.fromarray(np.dstack([rgb_crop.astype(np.uint8), (mask_crop * 255).astype(np.uint8)]), "RGBA")
    else:
        tw, th = max(1, round(w / scale)), max(1, round(h / scale))
        a = Image.fromarray((m * 255).astype(np.uint8)).resize((tw, th), Image.Resampling.BOX)
        if smooth:
            chans = [Image.fromarray(rgb[..., c]).resize((tw, th), Image.Resampling.BOX) for c in range(3)]
            af = np.asarray(a).astype(np.float32) / 255.0
            col = np.dstack([np.asarray(ch) for ch in chans]) / np.maximum(af[..., None], 1e-3)
            color = Image.fromarray(np.clip(col, 0, 255).astype(np.uint8), "RGB")
        else:
            color = Image.fromarray(rgb_crop.astype(np.uint8)).resize((tw, th), Image.Resampling.NEAREST)
        a = a.point(lambda v: 255 if v >= 110 else 0)
        out = color.convert("RGBA")
        out.putalpha(a)
    if palette is not None:
        q = out.convert("RGB").quantize(palette=palette, dither=Image.Dither.NONE).convert("RGB")
        q.putalpha(out.getchannel("A"))
        out = q
    arr = np.asarray(out).copy()
    arr[arr[..., 3] == 0] = 0
    return Image.fromarray(arr, "RGBA")


def build_palette(rgb: np.ndarray, mask: np.ndarray, colors: int) -> Image.Image | None:
    if colors <= 0:
        return None
    px = rgb[mask].astype(np.uint8)
    if px.shape[0] == 0:
        return None
    if px.shape[0] > 200000:
        px = px[np.random.default_rng(0).choice(px.shape[0], 200000, replace=False)]
    strip = Image.fromarray(px.reshape(1, -1, 3), "RGB")
    return strip.quantize(colors=colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)


# ---------------------------------------------------------------- previews

ROW_COLORS = [(230, 25, 75), (60, 180, 75), (0, 130, 200), (245, 130, 48), (145, 30, 180),
              (70, 200, 200), (240, 50, 230), (128, 128, 0), (0, 0, 128), (170, 110, 40)]


def draw_boxes(img: Image.Image, sprites: list[Sprite], path: Path):
    im = img.convert("RGB").copy()
    d = ImageDraw.Draw(im)
    fs = max(10, min(im.size) // 70)
    f = font(fs)
    for sp in sprites:
        c = ROW_COLORS[sp.row % len(ROW_COLORS)]
        d.rectangle([sp.x0, sp.y0, sp.x1 - 1, sp.y1 - 1], outline=c, width=max(1, fs // 8))
        label = sp.id
        tx, ty = sp.x0, max(0, sp.y0 - fs - 2)
        tb = d.textbbox((tx, ty), label, font=f)
        d.rectangle(tb, fill=(255, 255, 255))
        d.text((tx, ty), label, fill=c, font=f)
    im.save(path)


def draw_contact(sprites: list[Sprite], images: dict[str, Image.Image], path: Path):
    if not sprites:
        return
    nrows = max(s.row for s in sprites) + 1
    cell = 72
    pad = 8
    label_h = 14
    f = font(11)
    rows = [[s for s in sprites if s.row == r] for r in range(nrows)]
    ncols = max(len(r) for r in rows)
    W = pad + 40 + ncols * (cell + pad)
    H = pad + nrows * (cell + label_h + pad)
    sheet = Image.new("RGB", (W, H), (40, 40, 48))
    d = ImageDraw.Draw(sheet)
    # 透過がわかるよう市松模様
    for r, row in enumerate(rows):
        y = pad + r * (cell + label_h + pad)
        d.text((4, y + cell // 2 - 6), f"r{r:02d}", fill=(220, 220, 220), font=f)
        for sp in sorted(row, key=lambda s: s.col):
            x = pad + 40 + sp.col * (cell + pad)
            for cy in range(0, cell, 8):
                for cx in range(0, cell, 8):
                    shade = 90 if (cx // 8 + cy // 8) % 2 else 70
                    d.rectangle([x + cx, y + cy, x + cx + 7, y + cy + 7], fill=(shade, shade, shade))
            im = images[sp.id]
            k = max(1, min(cell // max(1, im.width), cell // max(1, im.height)))
            big = im.resize((im.width * k, im.height * k), Image.Resampling.NEAREST)
            if big.width > cell or big.height > cell:
                big.thumbnail((cell, cell), Image.Resampling.NEAREST)
            sheet.paste(big, (x + (cell - big.width) // 2, y + cell - big.height), big)
            d.text((x, y + cell + 1), f"c{sp.col:02d} {im.width}x{im.height}", fill=(200, 200, 200), font=f)
    sheet.save(path)


# ---------------------------------------------------------------- main

def process(path: Path, cli: dict, config: dict) -> dict:
    path = path.resolve()
    try:
        rel = path.relative_to(RAW_DIR).as_posix()
    except ValueError:
        rel = path.name
    category = rel.split("/")[0] if "/" in rel else "misc"
    opts = options_for(rel, category, cli, config)
    out = OUT_DIR / category / path.stem
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("r*c*.png"):
        old.unlink()

    img = Image.open(path)
    mask, rgb, bg_desc = foreground_mask(img, opts)

    scale_opt = opts.get("scale", "auto")
    scale = estimate_scale(rgb, mask) if scale_opt == "auto" else float(scale_opt)
    if opts.get("no_downscale"):
        scale = 1.0
    palette = build_palette(rgb, mask, int(opts.get("colors", 48)))

    manifest = {
        "source": rel, "category": category, "background": bg_desc,
        "scale": round(scale, 2), "image_size": list(img.size), "options": opts,
    }

    if opts.get("whole"):
        # 切り分けず画像全体を1枚に。マゼンタ等のクロマキー色だけ透明にし、キャンバスサイズは保つ
        if bg_desc != "alpha" and not is_chroma(detect_background(rgb)):
            mask = np.ones((img.height, img.width), bool)
            bg_desc += " (opaque)"
        # bands: N を指定すると縦に N 等分（例: 空を3段重ねた画像 → r00/r01/r02）
        n = max(1, int(opts.get("bands", 1)))
        sprites, dropped = [], 0
        for i in range(n):
            y0, y1 = img.height * i // n, img.height * (i + 1) // n
            sprites.append(Sprite(0, y0, img.width, y1, mask[y0:y1], int(mask[y0:y1].sum()), row=i, col=0))
    else:
        sprites, dropped = find_sprites(mask, opts)
        assign_rows(sprites)

    # target_height: 「この行の素材の高さを N px にする」で倍率を決める（ドット格子が無いAI絵向け）
    smooth = bool(opts.get("smooth", False))  # AI絵（格子なし）を scale 指定で縮める時は true
    th_opt = opts.get("target_height")
    if th_opt and sprites:
        hs = [s.y1 - s.y0 for s in sprites]
        scale = max(1.0, float(np.median(hs)) / float(th_opt))
        smooth = True
        manifest["scale"] = round(scale, 2)
        manifest["scale_from"] = f"target_height={th_opt}"
    elif scale_opt == "auto" and scale == 1.0 and not opts.get("whole"):
        print(f"   ! [{rel}] ドット格子が検出できません（AIがドット絵風に描いただけの画像）。"
              f"slice_config.json で target_height（目標の高さpx）を指定してください")

    images: dict[str, Image.Image] = {}
    for sp in sprites:
        crop_rgb = rgb[sp.y0:sp.y1, sp.x0:sp.x1]
        im = downscale(crop_rgb, sp.mask, scale, palette, smooth)
        bbox = im.getbbox()
        if bbox and not opts.get("whole"):
            im = im.crop(bbox)
        sp.out_size = im.size
        images[sp.id] = im
        im.save(out / f"{sp.id}.png")

    sprites.sort(key=lambda s: (s.row, s.col))
    rows = {}
    for sp in sprites:
        rows.setdefault(sp.row, []).append(sp)
    manifest["rows"] = [
        {"row": r, "count": len(v), "median_height": int(np.median([s.out_size[1] for s in v])),
         "ids": [s.id for s in v]} for r, v in sorted(rows.items())
    ]
    manifest["sprites"] = [
        {"id": s.id, "row": s.row, "col": s.col, "src": [s.x0, s.y0, s.x1 - s.x0, s.y1 - s.y0],
         "size": list(s.out_size), "touches_edge": s.touches_edge} for s in sprites
    ]
    manifest["dropped_small_pieces"] = dropped
    with open(out / "manifest.json", "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
    draw_boxes(img, sprites, out / "boxes.png")
    draw_contact(sprites, images, out / "contact.png")

    summary = (f"[{rel}] bg={bg_desc} scale={scale:.2f} sprites={len(sprites)} rows={len(rows)} "
               f"dropped={dropped} -> {out.relative_to(ROOT).as_posix()}")
    print(summary)
    for r, v in sorted(rows.items()):
        print(f"   r{r:02d}: {len(v):2d} sprites, h~{int(np.median([s.out_size[1] for s in v]))}px")
    edge = [s.id for s in sprites if s.touches_edge]
    if edge:
        print(f"   ! 画像の端に接している素材: {', '.join(edge)}（切れている可能性あり）")
    return manifest


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("images", nargs="*", type=Path, help="処理する画像（省略時は --all）")
    p.add_argument("--all", action="store_true", help="art/raw/ 以下を全部処理")
    p.add_argument("--bg", help="背景色 (#RRGGBB) / auto")
    p.add_argument("--tol", type=float, help="背景色とみなす色差 (既定 48)")
    p.add_argument("--gap", help="この距離(px)以内の破片を同じ素材にまとめる (既定 auto)")
    p.add_argument("--min-area", dest="min_area", help="これより小さい破片は捨てる (既定 auto)")
    p.add_argument("--scale", help="1ドットのピクセル数 (既定 auto, 1で縮小なし)")
    p.add_argument("--colors", type=int, help="減色後の色数 (既定 48, 0で減色なし)")
    p.add_argument("--whole", action="store_true", default=None, help="切り分けず1枚として扱う（背景など）")
    p.add_argument("--target-height", dest="target_height", type=float,
                   help="素材の高さ(中央値)がこのpxになるよう縮小（ドット格子が無い画像向け）")
    p.add_argument("--bands", type=int, help="--whole のとき縦に N 等分する（空を3段重ねた画像など）")
    a = p.parse_args(argv)

    cli = {k: getattr(a, k) for k in ("bg", "tol", "gap", "min_area", "scale", "colors", "whole", "bands", "target_height")}
    config = load_config()
    targets = list(a.images)
    if a.all or not targets:
        targets = sorted(x for x in RAW_DIR.rglob("*") if x.suffix.lower() in IMAGE_EXTS)
    if not targets:
        print(f"画像がありません: {RAW_DIR} にカテゴリ別フォルダで入れてください")
        return 1
    for t in targets:
        try:
            process(t, cli, config)
        except Exception as e:  # 1枚の失敗で全体を止めない
            print(f"[ERROR] {t}: {e}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
