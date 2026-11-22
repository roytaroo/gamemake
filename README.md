# gamemake

ChatGPTで生成したドット絵素材から、Claude Code が Unity MCP 経由で
テラリア／コアキーパーのような2Dサンドボックスゲームを自動で作るためのキット。

```
[だいき] ChatGPTで素材シートを生成 → art/raw/ に保存
   ↓
[Claude Code] /build-game
   切り出し（背景除去・分割・ドット解像度へ縮小）→ 命名・アニメ定義 → Unityへ書き出し
   → 地形 → プレイヤー → アイテム・戦闘 → 敵 → UI → 設置物・エフェクト → 仕上げ
```

だいきがやるのは **①準備 ②画像生成 ③コマンド1つ** だけです。

---

## ① 準備（最初の1回だけ）

### 1. インストールするもの
| ソフト | 入手先 | メモ |
|---|---|---|
| Git for Windows | https://git-scm.com/download/win | Claude Code が使う |
| Python 3.10 以上 | https://www.python.org/downloads/ | **「Add python.exe to PATH」にチェック** |
| Unity Hub + Unity 6 | https://unity.com/download | Hub から Unity 6 の最新版を入れる |
| Claude Code | PowerShell で `irm https://claude.ai/install.ps1 \| iex` | デスクトップアプリの Claude Code でも可 |

### 2. このリポジトリを PC に置く
```powershell
cd ~\Documents
git clone https://github.com/roytaroo/gamemake
cd gamemake
```

### 3. Unity プロジェクトを作る
Unity Hub → 「新しいプロジェクト」
- テンプレート: **Universal 2D**
- プロジェクト名: **Game**
- 場所: さっきの **gamemake フォルダ**（`...\gamemake\Game` ができる）

### 4. setup.bat をダブルクリック
必要なものが揃っているかチェックし、Unity 用のツール（GameKit）を `Game\Assets` に入れます。
「準備完了！」と出ればOK。

## ② 素材を生成する（ChatGPT）

`prompts/chatgpt/README.md` の手順どおりに、`00_common.md` → `01_player.md` → … の順で送って画像を作り、
`art/raw/<カテゴリ>/` に保存します（全部で13枚くらい）。

> 💡 Unity AI の無料トライアルは14日間なので、**素材を全部作ってから**③に進むのがおすすめ。

## ③ Unity と Claude Code をつないで、作らせる

1. Unity で `Game` プロジェクトを開き、Unity Cloud に接続して **Unity AI のトライアルを開始**
2. Claude Code に **Unity 公式プラグイン** を入れる（手順は公式を参照）
   - https://unity.com/blog/unity-plugin-for-claude-code
   - https://docs.unity3d.com/Packages/com.unity.ai.assistant@latest （「Unity MCP」のページ）
3. gamemake フォルダで Claude Code を起動
   ```powershell
   cd ~\Documents\gamemake
   claude
   ```
4. エフォートを「高」にして、次を入力
   ```
   /build-game
   ```
   あとは待つだけ。途中で止まったら、もう一度 `/build-game` で続きから再開します（進捗は PROGRESS.md）。

### 確認ダイアログを減らすには
自動で進めたいので、Claude Code の許可モードを **auto mode** にするか、
最初に出る Unity MCP やツール実行の確認で「今後は確認しない」を選んでください。

## 素材を足したい・差し替えたいとき

`MISSING_ASSETS.md` に足りない素材、`prompts/chatgpt/requests/` に追加用プロンプトを Claude が書いてくれます。
画像を作って `art/raw/` に入れたら:
```
/add-art
```

## 中身

| パス | 内容 |
|---|---|
| `tools/slice_sprites.py` | スプライトシートの自動切り出し（背景除去・分割・行列番号・ドットサイズ推定・縮小・減色・確認画像） |
| `tools/apply_labels.py` | 切り出した素材の命名・アニメのフレーム揃え・部品の合成 → Unity へ書き出し |
| `unity-kit/Assets/Editor/GameKit/` | ドット絵用インポート設定の自動化、AnimationClip 自動生成（Unity メニュー「GameKit」） |
| `CLAUDE.md` | Claude Code へのルール（仮素材禁止、PPU、検証手順など） |
| `.claude/commands/` | `/build-game`, `/add-art` |
| `docs/GAME_DESIGN.md` | ゲーム仕様（ここを書き換えればゲーム内容を変えられる） |
| `prompts/chatgpt/` | 素材生成プロンプト |
