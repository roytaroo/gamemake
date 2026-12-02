# gamemake — テラリア × Muck × 英語学習の2Dサバイバル（Unity）

このリポジトリは「ChatGPTで生成したスプライトシート → 自動切り出し → Unity 2Dで実装」までを
Claude Code が Unity MCP 経由で自動で進めるためのキットです。ゲーム仕様は `docs/GAME_DESIGN.md`。
ユーザー（だいき）は画像生成だけを手動で行います。返答は日本語で、ユーザーは「だいき」と呼ぶ。
だいきは別のUnityプロジェクトでも同じ Unity MCP を使っている。**操作対象が `Game` プロジェクトであることを
最初に必ず確認し、別プロジェクトのエディタに繋がっていたら何も変更せずにだいきに伝える。**

## フォルダ構成

| パス | 内容 |
|---|---|
| `art/raw/<category>/*.png` | ChatGPTで生成した元画像（だいきが入れる）。対応表は `prompts/chatgpt/README.md` |
| `art/sliced/` | `tools/slice_sprites.py` の出力（生成物、git管理外） |
| `art/labels/<category>/<sheet>.json` | 切り出した素材の名前・アニメ定義（Claudeが書く） |
| `art/slice_config.json` | シートごとの切り出しパラメータ上書き |
| `tools/` | Pythonツール（切り出し・ラベル適用） |
| `unity-kit/Assets/` | Unity に入れるエディタ拡張の原本（setup で `Game/Assets/` にコピー済み） |
| `Game/` | Unity プロジェクト本体（Unity Hub で Universal 2D テンプレートから作成） |
| `Game/Assets/Art/` | **ツール管理領域**。`apply_labels.py` が上書き・削除するので手で編集しない |
| `Game/Assets/Scripts/` | ゲームのC#コード（`Core/` に GameDB・Lang・BilingualText が入っている） |
| `Game/Assets/Resources/Data/*.json` | **ゲームデータの正本**（アイテム・レシピ・パワーアップ・敵・会話・UI文言。英語と日本語） |
| `Game/Assets/Fonts/` | DotGothic16（日本語対応ドットフォント、OFL） |
| `docs/GAME_DESIGN.md` | ゲーム仕様（実装はこれに従う） |
| `PROGRESS.md` | フェーズの進捗と次にやること（毎フェーズ更新） |
| `MISSING_ASSETS.md` | 足りない素材のリスト（だいきが追加生成する） |

## 絶対ルール

1. **仮素材の禁止**: 単色の四角・円、Unity標準スプライト、シート画像の丸ごと使用、雑な切り抜きは禁止。
   見た目は必ず `Game/Assets/Art/` の切り出し済みスプライトを使う。
2. **足りない素材があっても止まらない**: `MISSING_ASSETS.md` に「名前・用途・必要フレーム数」を追記し、
   `prompts/chatgpt/requests/` にその素材用の ChatGPT プロンプトを作ってから、
   一時的に最も近い既存スプライトで代用して先へ進む（代用したことも MISSING_ASSETS.md に書く）。
3. **ドット絵の表示設定**: Point Filter / 圧縮なし / ミップマップなし / PPU=16。
   `PixelArtImporter.cs` が自動設定するので、Art 以下の Import Settings を手で変えない。
   カメラは Pixel Perfect Camera（Assets PPU 16、Reference Resolution 480×270、Upscale Render Texture ON）。
4. **スケールの基準**: 1タイル = 16px = 1 Unity unit。プレイヤーの身長は約 2.6〜3 タイル（42〜48px）。
   素材の大きさがシート間でばらつく場合はラベルの `resize` で揃える（コード側でスケールしない）。
5. **英語学習ルール**: 画面に出る文字はすべて `Resources/Data/*.json` の `en` / `ja` から `BilingualText` で表示する。
   C# に表示用の英語・日本語を直書きしない。新しい文言が必要なら JSON に追加（英語は中学レベルの短文＋ひとボケ、
   日本語訳も必ず付ける）。アイテム名は「形容詞＋名詞」の癖のある名前にする。
6. **スプライト名 = データの id**: アイテムのアイコンは items.json の `id`（例 `pickaxe_wood`, `ore_copper`）、
   パワーアップは `pu_*`、敵アニメは `<敵id>_<動き>`（例 `shadow_slime_hop`, `boss_tree_attack`）、
   設置物は `<id>` / `<id>_open` / `<id>_loop` で命名する。コードはこの名前でスプライトを引く。
7. **オリジナリティ**: 既存ゲーム（テラリア等）の固有名・ボス・キャラクター・UIデザインを再現しない。
   名前と見た目はオリジナルにする。
8. **検証してから次へ**: 各フェーズの最後に「コンソールのエラー0・Play Modeで動作確認・スクリーンショット確認」
   をしてから PROGRESS.md を更新し、git commit する。
9. Unity のシーン・Prefab・ScriptableObject は可能な限り MCP 経由のエディタ操作か、エディタ拡張コードで作る。
   `.unity` / `.prefab` の YAML を手で書かない。

## 素材パイプライン

Windows の Bash（Git Bash）では `python` が無ければ `py -3` を使う。

```bash
python tools/slice_sprites.py --all                 # 全シートを切り出し
python tools/slice_sprites.py art/raw/enemies/a.png --gap 2   # 1枚だけ・パラメータ指定で再実行
python tools/apply_labels.py --check                # ラベル検証
python tools/apply_labels.py                        # Game/Assets/Art へ書き出し
```

その後 Unity でメニュー **GameKit > Reimport Art** → **GameKit > Build Animation Clips** を実行
（MCPでメニュー実行ができない場合は `AnimationClipBuilder.BatchBuild()` を呼ぶ）。

### ラベル付けの手順（最重要）

1. `art/sliced/<category>/<sheet>/contact.png`（行ごとの一覧）と `boxes.png`（元画像に枠と番号）を
   **必ず Read ツールで画像として見る**。`manifest.json` で各スプライトの行・列・サイズを確認。
2. 切り出しの問題を直す:
   - 1つの素材が複数に割れている（剣の軌跡、粒子、離れたパーツ）→ ラベルで `"r03c01+r03c02"` と合成
   - 2つの素材がくっついている → `art/slice_config.json` でそのシートの `tol` を下げる / `gap` を0にして再切り出し
   - 背景の残り・にじみ → `tol` を上げる / `bg` を明示
   - 縮小倍率（scale）がおかしい（素材がつぶれる・大きすぎる）→ `scale` を明示
   - 「ドット格子が検出できません」と出た（ChatGPTの絵は格子が無いことが多い）→ `target_height` で
     目標の高さを指定（例: player 41〜46、敵は体格に合わせて、アイテム 24、タイル 16、UIアイコン 11〜16）
3. 行ごとに「何の素材か」「アニメなら何フレーム目までが何の動きか」を判断し、
   `art/labels/<category>/<sheet>.json` を書く（書式は `tools/apply_labels.py` の先頭コメント）。
   - 名前は英小文字スネークケース: `player_run`, `slime_green_hop`, `ore_copper`, `heart_half`
   - アニメのフレーム順は左→右が基本だが、絵を見て動きとして正しい順番か確認する
   - 1行に複数のアニメが並ぶことが多い（例: 待機4枚＋歩き6枚）。絵を見て区切る
   - fps目安: 待機6 / 歩き・走り10〜12 / 攻撃14〜18（loop:false）/ 死亡10（loop:false）/ 炎・たいまつ8
   - **品質で選別する**: ほぼ同じ見た目の重複・形が崩れたもの・雑なものは使わない（ラベルに書かない＝書き出されない）。
     採用しなかった理由は `docs/ART_CATALOG.md` の「不採用」欄に1行で残す。足りなくなった分は MISSING_ASSETS.md へ。
4. `apply_labels.py` を実行し、出力された PNG を何枚か Read して、向き・揃い・欠けが無いか確認。
5. `docs/ART_CATALOG.md` に「名前 → 用途」の一覧を書く（以降の実装はこの名前で参照）。

## Unity 実装の方針

- Unity 6 / URP 2D（Universal 2D テンプレート）/ 新 Input System。
- コードは `Game/Assets/Scripts/<領域>/`（World, Player, Items, Combat, Enemies, UI, Interactables, Effects, Core）。
  名前空間 `Game.<領域>`。
- アイテム・レシピ・パワーアップ・敵・文言は `Resources/Data/*.json` を `Game.Core.GameDB` で読む（ScriptableObject に二重管理しない）。
  タイルの硬さ等のゲーム内部だけで使う設定は ScriptableObject（`Game/Assets/Data/`）でよい。
- UI は uGUI + TextMeshPro。フォントは DotGothic16 から TMP Font Asset（Dynamic）を作り、Point Filter 相当でくっきり表示する。
- Sorting Layer: Background, Tiles, Interactables, Items, Characters, Effects, UI の順。
- Collider は見た目に合わせる: プレイヤーは足元に合わせた CapsuleCollider2D（体の幅の約60%）、
  敵は種類ごとに調整、ドロップアイテムは小さめの CircleCollider2D。
- 物理: プレイヤーと敵は Rigidbody2D（Continuous、回転固定）、地形は TilemapCollider2D + CompositeCollider2D。
- 状態で見た目が変わるUIは必ず対応スプライトに差し替える（ハート満/半/空、マナ星、選択中スロット等）。

## 動作確認のやり方

- MCP で Play Mode に入り、コンソールログとスクリーンショットを取得して確認する。
- 入力の自動テストが難しい場合は、`Game/Assets/Scripts/Core/DebugAutoPlay.cs` のような
  デバッグ用自動操作（右に歩く・ジャンプ・採掘を数秒ずつ）を作って確認してよい（ビルドには含めない）。
- 目視で「仮素材が出ていないか」「ドットがぼやけていないか」「キャラが浮いていないか」を必ず見る。

## Git

- 各フェーズ完了時に `git add -A && git commit -m "Phase N: ..."`。
- `Game/Library`, `Game/Temp`, `Game/Logs`, `Game/UserSettings`, `art/sliced` はコミットしない（.gitignore 済み）。

## 作業スタイル（だいきの指定）

- クオリティは下げずに容量を節約する。無駄に重い作業をしない。
- 頼まれない限り、大きいファイルを丸ごと読まない・出力しない。必要な所だけ読む（grep / offset 指定）。
- 画像やスクショは反復して読み込まない（確認は1回、必要な画像だけ）。
- 大きい作業の前は、先に一言聞いてから動く。
- 会話が長くなったら（長い作業の区切り、大きいファイルや画像を多く読んだ後）、返事の最後に
  「/compact をおすすめ」か「新しいセッションに切り替えをおすすめ」と一言添える。
- 作業がひと区切りついたら、下の「現在の状況」を更新する（compact・セッション切り替え後の引き継ぎ用）。

## 現在の状況（引き継ぎメモ）

- 作業ブランチ: `claude/2d-terraria-game-dev-e7kp4s`（main は空。main への反映はだいきの許可待ち）
- Unity と Unity MCP はだいきのPCで導入済み（別プロジェクトで使用中）。この `Game` プロジェクトはまだ未作成。
- `art/raw/` に全22枚そろった（だいきがブラウザでアップロード → Claudeが中身を見て改名・分類済み）:
  player/01_player, enemies/02_enemies・03_bosses（旧ボス3体）・boss_gashadokuro_1/2・boss_yamauba_1/2・boss_gentleman_1/2・boss_squid_1（イカは1枚のみ）,
  items/04_tools・05_materials（食べ物）・05b_materials（鉱石・インゴット等）・06_powerups・boss_drops（ボス武器＋エフェクト混在）,
  tiles/07_tiles, furniture/08_furniture, ui/09_ui, effects/10_effects・boss_effects, backgrounds/sky_day・sky_dusk・sky_night・12_cave（背景は不透過で正常）。
  player と 05_materials のみ切り出し確認済み。**次の作業: 残り全シートの切り出し → ラベル付け → ART_CATALOG**（だいきの了承待ち。ボスだけ先にやる案もあり）。
  slice_config の `backgrounds/11_sky.png` 設定は空が3枚に分かれたので不要。
- 未決定: `05_materials.png`（食べ物）と items.json の食い違い → 05b_materials（鉱石等）が届いたので、絵に合わせてデータ側を調整する方向で確認する。
- ボス4体（がしゃどくろ / ダイオウイカ / 山姥 / 人間ではない紳士）を enemies.json に追加予定（既存3ボスと入れ替えか追加かは未決定）。
  ボスの弾はボスシートにも入っているが、effects/boss_effects を優先して使う。
  教訓: プレイヤー画像を添付したり「プレイヤーの◯倍」と指定すると、ChatGPTはちびキャラになる。大きさは target_height で合わせる。
  教訓: GitHubのブラウザアップロードは1回の合計サイズに上限あり。数枚ずつに分ければ通る。
- 未検証: unity-kit の C#（GameKit, Core）はコンパイル未確認。Phase 0 で確認・修正する。
