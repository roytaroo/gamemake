---
description: art/raw に追加・差し替えた画像だけを切り出し・命名して、ゲームに反映する
argument-hint: "[画像パス（省略時は未ラベルのシート全部）]"
---

対象: $ARGUMENTS（空なら art/raw のうち art/labels に対応するラベルファイルが無いシート、
または元画像がラベルより新しいシート）

1. 対象シートを `python tools/slice_sprites.py <path>` で切り出し、contact.png と boxes.png を画像として見る。
2. CLAUDE.md「ラベル付けの手順」に従って修正・ラベル作成（既存の名前と重複させない。
   既存素材の差し替えなら同じ名前を使う）。
3. `python tools/apply_labels.py` → Unity で GameKit > Reimport Art → Build Animation Clips。
4. MISSING_ASSETS.md で代用していた素材なら、ゲーム側の参照を新しいスプライトに切り替え、リストから消す。
5. Play Mode で確認 → docs/ART_CATALOG.md と PROGRESS.md を更新 → git commit。
