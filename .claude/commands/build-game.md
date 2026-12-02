---
description: 素材の切り出しからUnityでのゲーム実装まで、フェーズ順に自動で進める
argument-hint: "[開始フェーズ番号（省略時は PROGRESS.md の続きから）]"
---

CLAUDE.md と docs/GAME_DESIGN.md を読み、以下のフェーズを順番に、だいきへの確認なしで最後まで自律的に進めてください。
開始フェーズ: $ARGUMENTS（空なら PROGRESS.md を読んで未完了の最初のフェーズから。PROGRESS.md が無ければ Phase 0 から）

各フェーズの進め方:
- 作業 → Play Mode で動作確認（コンソールのエラー0、スクリーンショットを見て目視確認）→ 問題があれば直す
- 完了したら PROGRESS.md に「完了内容・確認方法・残課題」を追記し、`git add -A && git commit`
- 判断に迷う仕様は docs/GAME_DESIGN.md に沿って自分で決め、決めたことを PROGRESS.md に書く
- 素材不足では止まらない（CLAUDE.md 絶対ルール2）。画面の文字は必ず JSON の en/ja から（絶対ルール5）
- 手抜き禁止: 仮素材・単色図形・シート丸ごと使用は禁止。要求された機能は省略しない

---

## Phase 0: 事前チェック（ここだけは問題があれば止まってよい）
- Unity MCP の接続先が **このリポジトリの `Game` プロジェクト** か確認（プロジェクトのパス・名前）。
  別プロジェクトなら何も変更せず、「Unity で Game プロジェクトだけを開いてください」とだいきに伝えて停止。
- `Game/Assets/Editor/GameKit/`, `Game/Assets/Scripts/Core/`, `Game/Assets/Resources/Data/`, `Game/Assets/Fonts/` があるか
  （無ければ `unity-kit/Assets/` の中身を `Game/Assets/` にコピー。既存の Data は上書きしない）。
- コンソールにコンパイルエラーが無いか。GameKit / Core のスクリプトにエラーがあれば直す。
- Input System パッケージが有効か（Universal 2D テンプレートは通常有効）。TextMeshPro の Essential Resources を導入。
- `python tools/slice_sprites.py --help` が動くか（無ければ `pip install -r tools/requirements.txt`）。
- `art/raw/` の画像を一覧し、`prompts/chatgpt/README.md` の12枚との過不足を MISSING_ASSETS.md に書く。

## Phase 1: 素材の解析・切り出し・命名（最重要。時間をかけて正確に）
- `slice_sprites.py --all` → 全シートの contact.png / boxes.png を **すべて画像として見る**。
- 割れ・くっつき・背景残り・倍率ずれを slice_config.json とラベルの `+` 合成で直す。
- 全シートのラベルを書く。名前は CLAUDE.md 絶対ルール6（スプライト名 = データの id）に従い、
  items.json / powerups.json / enemies.json の id と突き合わせる。データにあるのに絵が無いものは MISSING_ASSETS.md へ。
- サイズを揃える（プレイヤー身長 42〜48px、タイル 16px、アイコン 12〜20px を目安に `resize`）。
- `apply_labels.py` → Unity で GameKit > Reimport Art → Build Animation Clips。
- `docs/ART_CATALOG.md` を作成。

## Phase 2: 英語学習の土台とUIの基盤
- DotGothic16 の TMP Font Asset（Dynamic）を作成し、既定フォントに設定。英語・日本語の両方が表示できるか確認。
- シーン構成（Title / Game）、Canvas（Pixel Perfect に合う Canvas Scaler 設定）、LanguageToggle を常駐させる。
- 翻訳ボタン（UIスプライト）と T キーで、BilingualText の日本語が出る/消えることを確認。

## Phase 3: ワールドと地形
- Tile アセットと硬さ設定、ワールド生成（GAME_DESIGN 2章）、Tilemap 3枚と当たり判定。
- 採掘（ヒビ4段階 → 破壊 → ドロップ）と設置。宝箱の配置。
- 背景（空3種のクロスフェード・地下）とパララックス、昼夜サイクルと 2D ライト、Pixel Perfect Camera と追従。

## Phase 4: プレイヤー
- 移動・走る（スタミナ）・可変ジャンプ・コヨーテタイム。Animator（全アニメ）と左右反転。
- HP・空腹・スタミナ、被弾無敵・ノックバック、死亡 → リザルト → タイトル（ローグライト）。

## Phase 5: アイテム・インベントリ・クラフト・戦闘
- GameDB からアイテム生成、ドロップ（バウンド・吸い寄せ・スタック）、インベントリ40・ホットバー10・収納箱。
- 道具と武器（ツルハシ威力・斧・剣の軌跡・槍・ブーメラン・弓と矢・爆弾）、食べ物・薬。
- recipes.json のクラフト（作業台/かまど/金床/たき火の近接判定）。ツールチップは BilingualText。

## Phase 6: パワーアップと宝箱（Muck要素）
- 宝箱をコインで開ける（値上がり）→ レア度抽選 → 取得演出（光る枠・きらめき・名前と効果）。
- 全26種の効果を実装（重ねがけ対応）。取得済み一覧のUI。

## Phase 7: 敵・夜の襲撃・ボス
- 敵の基底クラスと enemies.json の `ai` ごとの行動（ザコ8種）、被弾・死亡・ドロップ。夜の襲撃スケジューラ（日数で数と強さが増える）。
- ボス7体（5日ごと、GAME_DESIGN 6章。紳士は2段階）、祭壇と召喚石、ボスHPバー。

## Phase 8: 相棒 Rattle と会話
- 吹き出しUI、text_dialogue.json の各セリフを GAME_DESIGN 7章のタイミングで表示（T で日本語）。

## Phase 9: 設置物・エフェクト・仕上げ
- ドア・柵・罠・タレット・たいまつ/たき火/かまど（ループアニメ＋ライト）・ベッド（復活地点）。
- 斬撃・ヒット・破片・爆発・きらめき・呪いの煙・夜の開始の光の柱。
- タイトル画面（難易度・最高記録）、ポーズ、中断セーブ。
- 通しプレイ確認（起動 → 採掘 → クラフト → 宝箱 → 夜 → ボス → 死亡 → タイトル）、T キーでの翻訳を全画面で確認。
- Windows ビルドを作って起動確認。README の「遊び方」を更新し、PROGRESS.md に最終報告。

最後にだいきへ、遊び方と、追加で生成すると良くなる素材（MISSING_ASSETS.md）を短く報告してください。
