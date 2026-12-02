# MISSING_ASSETS — 足りない素材

生成用プロンプト: `prompts/chatgpt/requests/01_missing.md`（1回送れば全部作れる）。
保存先: `art/raw/misc/13_missing.png`（ダイオウイカは `art/raw/enemies/boss_squid_2.png`）

| 名前 | 用途 | 必要コマ | 今の代用 |
|---|---|---|---|
| `rattle_idle` / `rattle_talk` / `rattle_surprised` | 相棒のしゃべるドクロ | 待機2・口パク3・驚く1 | なし（会話は吹き出しのみ） |
| `crack_1`〜`crack_4` | ブロックのヒビ4段階 | 各1（16×16） | なし |
| `tree` / `tree_dead` / `grass_1-3` | 地上の木・枯れ木・草 | 各1 | `deco_dead_bush` |
| `wall_dirt` / `wall_stone` / `wall_planks` / `wall_bricks` | 背景の壁（暗め） | 各1（16×16） | 各ブロックを暗くして使う |
| `block_mud` / `block_logwall` / `block_glass` | 地形タイル | 各1（16×16） | `block_dirt` / `block_dark_planks` / `block_ice` |
| `hammer_iron` / `hammer_gold` / `hammer_obsidian` | 道具アイコン | 各1 | `hammer_stone` |
| `boomerang` / `coin` | アイテムアイコン | 各1 | `lasso` / `pu_heavy_wallet` |
| `boss_squid_tentacle` / `boss_squid_sweep` | ダイオウイカの触手攻撃 | 4・4 | `boss_squid_ink` |
| `boss_mountain_throw` + 岩 | 岩山の巨人の岩投げ | 4＋1 | `boss_mountain_slam` |

※ 敵の絵（02_enemies）が当初のデータと違う（腐った人形・小鬼・骸骨弓兵の代わりに、骸骨フード・幽霊・キノコクラゲ・噛みつく花・ランタンの魔女）。
  絵を正として enemies.json を絵に合わせる。
