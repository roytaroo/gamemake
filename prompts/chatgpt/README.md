# ChatGPT で素材を一気に生成する

1. ChatGPT で新しいチャットを開き、[`ALL_IN_ONE.md`](ALL_IN_ONE.md) の「ここから」〜「ここまで」を丸ごと貼って送る。
2. 12枚の画像ができたら、下の表のとおりの **フォルダとファイル名** で保存する。

| # | 内容 | 保存先 |
|---|---|---|
| 1 | プレイヤー | `art/raw/player/01_player.png` |
| 2 | 夜の敵 | `art/raw/enemies/02_enemies.png` |
| 3 | ボス | `art/raw/enemies/03_bosses.png` |
| 4 | 道具・武器 | `art/raw/items/04_tools.png` |
| 5 | 素材・食べ物 | `art/raw/items/05_materials.png` |
| 6 | パワーアップ | `art/raw/items/06_powerups.png` |
| 7 | 地形タイル | `art/raw/tiles/07_tiles.png` |
| 8 | 設置物 | `art/raw/furniture/08_furniture.png` |
| 9 | UI | `art/raw/ui/09_ui.png` |
| 10 | エフェクト | `art/raw/effects/10_effects.png` |
| 11 | 空（3段） | `art/raw/backgrounds/11_sky.png` |
| 12 | 地下 | `art/raw/backgrounds/12_cave.png` |

ファイル名は多少違っても動きます（11 の空だけは名前を `11_sky.png` にしてください。3段に分割する設定が付いています）。

## 一度で全部出なかったら
- 途中で止まった → 「続きの◯枚目から最後まで作って」
- 1枚だけおかしい → 「◯枚目だけ作り直して。文字は描かず、背景はマゼンタ単色で」
- 後半の質が落ちた → 「◯枚目から、1枚目と同じ画風・同じドットの大きさで作り直して」

## 素材を後から足すとき
Claude が `MISSING_ASSETS.md` に足りない素材、`prompts/chatgpt/requests/` に追加用プロンプトを書きます。
生成した画像を `art/raw/<カテゴリ>/` に入れて、Claude Code で `/add-art` と打てば反映されます。
