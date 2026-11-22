# ChatGPT 素材生成プロンプト集

## 使い方

1. ChatGPT で **新しいチャット** を開き、`00_common.md` の内容を最初に送る（ルールの共有）。
2. 続けて `01_player.md` を送る → 画像ができたら保存。
3. **2枚目以降は、1枚目（プレイヤー）の画像を添付して**「この画像と同じ画風・同じドットの大きさで」と送る。
   （画風とサイズをそろえるため。プロンプトにも書いてあります）
4. 保存した画像を `art/raw/<カテゴリ>/` に入れる。ファイル名は自由（英数字推奨）。

| ファイル | 保存先 |
|---|---|
| 01_player.md | `art/raw/player/` |
| 02_enemies_a.md, 03_enemies_b.md | `art/raw/enemies/` |
| 04_tools_weapons.md, 05_materials.md | `art/raw/items/` |
| 06_tiles.md | `art/raw/tiles/` |
| 07_furniture.md | `art/raw/furniture/` |
| 08_ui.md | `art/raw/ui/` |
| 09_effects.md | `art/raw/effects/` |
| 10_backgrounds.md | `art/raw/backgrounds/`（4枚に分けて生成） |

## うまくいかないとき

- **文字やラベルが描かれた** → 「文字・数字・ラベルを一切描かないで」と言って再生成
- **背景がマゼンタ単色じゃない（グラデーション、床、影）** → 「背景は #FF00FF の完全な単色、影も床も無し」と再生成
- **素材同士がくっついている** → 「素材同士の間隔をもっと広く。どれも重ならないように」
- **途中で画風が変わる** → 1枚目の画像を添付し直す
- 足りない素材は、Claude が `prompts/chatgpt/requests/` に追加のプロンプトを作ってくれます
