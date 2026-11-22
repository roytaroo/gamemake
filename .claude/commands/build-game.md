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
- 素材不足では止まらない（CLAUDE.md の絶対ルール2）
- 手抜き禁止: 仮素材・単色図形・シート丸ごと使用は禁止。要求された機能は省略しない

---

## Phase 0: 事前チェック
- Unity MCP でエディタに接続できるか（プロジェクト名・Unity バージョン・シーン一覧を取得）。
  接続できなければ、原因と直し方をだいきに伝えて停止（ここだけは停止してよい）。
- `Game/Assets/Editor/GameKit/` があるか（無ければ `unity-kit/Assets/` を `Game/Assets/` にコピー）。
- `python tools/slice_sprites.py --help` が動くか（無ければ `pip install -r tools/requirements.txt`）。
- `art/raw/` の画像を一覧し、カテゴリ（player, enemies, items, tiles, furniture, ui, effects, backgrounds）の過不足を
  MISSING_ASSETS.md に書く。

## Phase 1: 素材の解析・切り出し・命名（最重要。時間をかけて正確に）
- `slice_sprites.py --all` → 全シートの contact.png / boxes.png を **すべて画像として見る**。
- 割れ・くっつき・背景残り・倍率ずれを slice_config.json とラベルの `+` 合成で直す（CLAUDE.md「ラベル付けの手順」）。
- 全シートのラベルを書く。透明部分・境界・サイズ・用途・アニメーション順を絵を見て特定する。
  - プレイヤー: idle / run / jump / fall / attack / mine / hurt / death（あれば climb 等も）
  - 敵ごと: idle or move / attack / hurt / death
  - 設置物: door_open/closed, chest_*_open/closed, torch_loop, campfire_loop, furnace_loop など
  - UI: heart_full/half/empty, mana_full/half/empty, slot_normal/selected, panel など
  - エフェクト: slash, hit, debris, explosion, magic_*, sparkle
- シート間の大きさを揃える（プレイヤー身長 42〜48px、ブロック 16px、アイテムアイコン 16〜24px を目安に `resize`）。
- `apply_labels.py` → Unity で Reimport Art → Build Animation Clips。
- Unity 上で各スプライトの Import Settings（Point / 圧縮なし / PPU16 / ピボット）を数個確認。
- `docs/ART_CATALOG.md` を作成。

## Phase 2: ワールドと地形
- Tile アセット（ブロックごと）と TileData（硬さ・ドロップ・必要ティア）を作成。
- ワールド生成（GAME_DESIGN 1章）、Tilemap 3枚、TilemapCollider2D + CompositeCollider2D。
- 採掘（ヒビ表示 → 破壊 → ドロップ）と設置。
- 背景のパララックス3層＋地下背景、昼夜サイクル、URP 2D ライト。
- Pixel Perfect Camera とカメラ追従（スムーズ、ワールド端でクランプ）。

## Phase 3: プレイヤー
- 移動・可変ジャンプ・コヨーテタイム・落下速度上限。
- Animator（Idle/Run/Jump/Fall/Attack/Mine/Hurt/Death）と遷移、左右反転。
- 見た目に合わせた Collider、被弾無敵・ノックバック・死亡と復活。

## Phase 4: アイテム・インベントリ・クラフト・戦闘
- ItemData / RecipeData、ドロップ（バウンド・吸い寄せ・スタック）、インベントリ40・ホットバー10。
- ツール使用: ツルハシ（ティア）、斧（木）、剣（軌跡エフェクト付き当たり判定）、弓と矢、
  杖（マナ消費の魔法弾 Projectile）、爆弾（タイル破壊）、回復薬。
- 作業台/かまど/金床の近接判定つきクラフト。装備スロットと防御力。

## Phase 5: 敵
- 敵の基底クラス（HP・接触ダメージ・ノックバック・白点滅・死亡アニメ・ドロップ）。
- GAME_DESIGN 4章の各敵のAIとアニメーション。スポーン管理（時間帯・深さ・上限）。ボスと召喚アイテム。

## Phase 6: UI
- ハート（満/半/空）・マナ星をステータスに応じて差し替え。
- ホットバー（選択スロットのスプライト切替）、インベントリ、装備、チェスト、クラフト一覧、ツールチップ、ダメージ数字。

## Phase 7: 設置物とエフェクト
- ドア（開閉と当たり判定）、チェスト（開閉アニメと中身）、たいまつ・たき火・かまど（ループアニメ＋ライトの揺らぎ）。
- 攻撃・ヒット・採掘破片・爆発・魔法・取得きらめきのエフェクト（Animator or スクリプトで再生後に破棄/プール）。

## Phase 8: 仕上げ
- セーブ/ロード、タイトル画面、ポーズメニュー。
- 通しプレイ確認（起動 → 採掘 → クラフト → 戦闘 → 夜 → 死亡/復活 → セーブ → ロード）。
- Windows ビルドを作って起動確認。
- README の「遊び方」を更新し、PROGRESS.md に最終報告（できたこと / 既知の問題 / MISSING_ASSETS の要約）。

最後にだいきへ、遊び方と、追加で生成すると良くなる素材（MISSING_ASSETS.md）を短く報告してください。
