# gamemake — Rattle & Ruin（仮）

**テラリアの「掘る・作る・建てる」× Muck の「毎晩強くなる襲撃・死んだら最初から」× 英語学習**の2Dサバイバル。
アイテムも会話も英語、**T キー1つで日本語訳**。アイテム名は *Grumpy Stone Axe*（不機嫌な石の斧）みたいな癖のある名前。

素材は ChatGPT で一気に生成 → Claude Code が Unity MCP 経由で切り出しから実装まで自動で進めます。

## 用意済みのもの

| もの | 場所 |
|---|---|
| ゲーム仕様 | `docs/GAME_DESIGN.md` |
| ChatGPT に1回送るだけの素材生成プロンプト（12枚） | `prompts/chatgpt/ALL_IN_ONE.md` |
| ゲームデータ（英語＋日本語）: アイテム94・レシピ62・パワーアップ26・宝箱3・敵9・会話28・UI文言44 | `unity-kit/Assets/Resources/Data/*.json` |
| 翻訳切り替えシステム（T キー / ボタン、英語の下に日本語を表示） | `unity-kit/Assets/Scripts/Core/` |
| 日本語対応のドット絵フォント DotGothic16（OFL） | `unity-kit/Assets/Fonts/` |
| 素材の自動切り出し・命名ツール | `tools/` |
| ドット絵の自動インポート設定・アニメ自動生成（Unity メニュー「GameKit」） | `unity-kit/Assets/Editor/GameKit/` |
| Claude Code へのルールと自動実行コマンド | `CLAUDE.md`, `/build-game`, `/add-art` |

## はじめ方（Unity と Unity MCP はもう使える前提）

### 1. このリポジトリを PC に置く
```powershell
cd ~\Documents
git clone -b claude/2d-terraria-game-dev-e7kp4s https://github.com/roytaroo/gamemake
```
Python 3.10 以上が必要です（無ければ https://www.python.org/downloads/ 、「Add python.exe to PATH」にチェック）。

### 2. Unity Hub でこのゲーム用のプロジェクトを作る
- テンプレート: **Universal 2D**
- プロジェクト名: **Game**
- 場所: **gamemake フォルダ**（`gamemake\Game` ができる）

作ったら、**Unity MCP のパッケージをこの新しいプロジェクトにも入れる**（MCP はプロジェクトごと）。
いつもと同じ手順で入れるか、Claude Code に「Game プロジェクトに Unity MCP を入れて」と頼めばOK。

### 3. setup.bat をダブルクリック
Python の部品を入れ、キット一式を `Game\Assets` にコピーします。「準備完了！」と出ればOK。

### 4. 素材を生成
`prompts/chatgpt/README.md` を見て、ChatGPT に `ALL_IN_ONE.md` を1回送り、12枚を `art/raw/` に保存。

### 5. 作らせる
1. Unity では **Game プロジェクトだけ**を開く（別のプロジェクトを開いたままだと、MCP の繋がり先がズレる）
2. gamemake フォルダで Claude Code を起動し、エフォートを「高」にして
   ```
   /build-game
   ```
   途中で止まっても、もう一度 `/build-game` で続きから再開します（進捗は `PROGRESS.md`）。

確認ダイアログを減らしたいときは、Claude Code の許可モードを **auto mode** にしてください。

## 素材を足す・差し替える
足りない素材は Claude が `MISSING_ASSETS.md` と `prompts/chatgpt/requests/` に書きます。
画像を `art/raw/<カテゴリ>/` に入れて `/add-art`。

## アイテムや会話を変えたい
`Game/Assets/Resources/Data/*.json` を直接編集するか、Claude に「〜なアイテムを追加して」と頼んでください。
英語（`en_*`）と日本語（`ja_*`）を必ずセットで書きます。
