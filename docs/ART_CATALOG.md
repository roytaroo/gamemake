# ART_CATALOG — 切り出し済み素材の一覧

`tools/apply_labels.py` が `art/labels/` から自動生成した名前。コードはこの名前でスプライトを引く（CLAUDE.md 絶対ルール6）。

PPU 16。サイズは px（幅×高さ）。anim はフレーム数と fps。

## backgrounds（4）

単体: `bg_cave`, `bg_sky_day`, `bg_sky_dusk`, `bg_sky_night`

## effects（19）

| アニメ | コマ | fps | loop | サイズ |
|---|---|---|---|---|
| `fx_slash` | 5 | 18 |  | 68×48 |
| `fx_hit` | 4 | 16 |  | 56×44 |
| `fx_smoke` | 3 | 10 |  | 76×42 |
| `fx_dirt` | 4 | 12 |  | 50×40 |
| `fx_stone` | 4 | 12 |  | 58×40 |
| `fx_explosion` | 6 | 14 |  | 78×54 |
| `fx_sparkle` | 3 | 10 | ○ | 58×34 |
| `fx_heal` | 4 | 10 |  | 32×32 |
| `fx_curse` | 4 | 8 |  | 38×38 |
| `fx_raid_pillar` | 4 | 8 | ○ | 65×48 |
| `fx_bone_bullet` | 2 | 10 | ○ | 74×42 |
| `fx_purple_burst` | 5 | 14 |  | 84×60 |
| `fx_ink_ball` | 2 | 8 | ○ | 74×36 |
| `fx_ink_splat` | 4 | 14 |  | 84×60 |
| `fx_broth_splash` | 3 | 12 |  | 82×56 |
| `fx_steam` | 4 | 8 |  | 72×73 |
| `fx_shadow_claw` | 3 | 16 |  | 82×66 |
| `fx_shadow_smoke` | 4 | 10 |  | 74×58 |
| `fx_ground_crack` | 4 | 12 |  | 133×62 |

## enemies（58）

| アニメ | コマ | fps | loop | サイズ |
|---|---|---|---|---|
| `hooded_reaper_walk` | 4 | 10 | ○ | 36×34 |
| `hooded_reaper_attack` | 3 | 12 |  | 49×34 |
| `hooded_reaper_death` | 3 | 10 |  | 34×28 |
| `bone_wolf_run` | 5 | 12 | ○ | 51×27 |
| `bone_wolf_pounce` | 5 | 12 |  | 63×30 |
| `bone_wolf_death` | 4 | 10 |  | 36×23 |
| `lost_ghost_float` | 8 | 8 | ○ | 48×35 |
| `lost_ghost_attack` | 2 | 10 |  | 46×32 |
| `lost_ghost_death` | 4 | 10 |  | 42×28 |
| `eyeball_bat_fly` | 5 | 12 | ○ | 44×24 |
| `eyeball_bat_dive` | 6 | 12 |  | 43×23 |
| `eyeball_bat_death` | 3 | 10 |  | 34×17 |
| `shadow_slime_hop` | 7 | 10 | ○ | 32×19 |
| `shadow_slime_spit` | 3 | 10 |  | 36×20 |
| `shadow_slime_death` | 4 | 10 |  | 32×13 |
| `spore_jelly_float` | 7 | 8 | ○ | 42×33 |
| `spore_jelly_attack` | 3 | 10 |  | 53×33 |
| `spore_jelly_death` | 3 | 10 |  | 43×28 |
| `biting_flower_idle` | 5 | 6 | ○ | 42×33 |
| `biting_flower_bite` | 5 | 14 |  | 55×34 |
| `biting_flower_death` | 3 | 10 |  | 44×29 |
| `lantern_witch_walk` | 4 | 10 | ○ | 38×35 |
| `lantern_witch_attack` | 6 | 12 |  | 59×38 |
| `lantern_witch_death` | 3 | 10 |  | 38×24 |
| `boss_mountain_idle` | 4 | 6 | ○ | 91×74 |
| `boss_mountain_slam` | 8 | 12 |  | 102×88 |
| `boss_mountain_death` | 6 | 8 |  | 88×61 |
| `boss_tree_idle` | 4 | 6 | ○ | 89×79 |
| `boss_tree_attack` | 8 | 12 |  | 114×78 |
| `boss_tree_death` | 6 | 8 |  | 134×73 |
| `boss_crow_idle` | 4 | 6 | ○ | 97×71 |
| `boss_crow_fly` | 5 | 10 | ○ | 110×87 |
| `boss_crow_dive` | 4 | 12 |  | 111×88 |
| `boss_crow_death` | 5 | 8 |  | 99×69 |
| `boss_gashadokuro_idle` | 4 | 6 | ○ | 175×123 |
| `boss_gashadokuro_emerge` | 4 | 8 | ○ | 173×122 |
| `boss_gashadokuro_sink` | 4 | 8 |  | 173×122 |
| `boss_gashadokuro_slam` | 4 | 12 | ○ | 167×123 |
| `boss_gashadokuro_spit` | 5 | 12 |  | 170×131 |
| `boss_gashadokuro_death` | 4 | 8 |  | 164×133 |
| `boss_gentleman_idle` | 4 | 6 | ○ | 95×110 |
| `boss_gentleman_cane` | 4 | 12 | ○ | 147×109 |
| `boss_gentleman_transform` | 4 | 8 | ○ | 138×115 |
| `boss_gentleman_true_idle` | 4 | 6 | ○ | 126×110 |
| `boss_gentleman_stab` | 4 | 14 | ○ | 143×112 |
| `boss_gentleman_death` | 3 | 8 | ○ | 112×108 |
| `boss_squid_idle` | 3 | 6 | ○ | 151×124 |
| `boss_squid_ink` | 4 | 10 |  | 150×162 |
| `boss_squid_death` | 4 | 8 | ○ | 146×122 |
| `boss_yamauba_idle` | 4 | 6 | ○ | 96×100 |
| `boss_yamauba_run` | 4 | 12 | ○ | 128×75 |
| `boss_yamauba_chop` | 4 | 12 | ○ | 122×108 |
| `boss_yamauba_splash` | 7 | 12 |  | 156×104 |
| `boss_yamauba_death` | 4 | 8 | ○ | 115×102 |

単体: `boss_gashadokuro_hurt`, `boss_gentleman_hurt`, `boss_squid_hurt`, `boss_yamauba_hurt`

## furniture（71）

| アニメ | コマ | fps | loop | サイズ |
|---|---|---|---|---|
| `furnace_loop` | 2 | 6 | ○ | 28×24 |

単体: `door_wood`, `door_wood_open`, `door_iron`, `door_iron_open`, `platform_wood`, `fence`, `fence_iron`, `banner_red`, `banner_blue`, `banner_torn`, `lamp_post_dark`, `lamp_post`, `street_lamp`, `workbench`, `furnace`, `anvil`, `cauldron`, `alchemy_table`, `sawbench`, `campfire`, `spike_trap_crystal`, `altar`, `chest_common`, `chest_common_open`, `chest_uncommon`, `chest_uncommon_open`, `chest_legendary`, `chest_legendary_open`, `barrel`, `storage_box`, `bookshelf`, `shelf`, `wardrobe`, `bed`, `bed_blue`, `table_small`, `chair`, `table`, `round_table`, `dresser`, `torch`, `torch_wall`, `campfire_small`, `brazier`, `candelabra`, `chandelier`, `candle`, `candles`, `potted_plant`, `flower_box`, `hanging_roots`, `vine`, `deco_mushroom_white`, `deco_mushroom_big`, `crystal_big`, `crystal_small`, `spike_trap`, `spike_trap_iron`, `saw_trap`, `saw_trap_big`, `turret`, `cannon`, `stump_chopper`, `pressure_plate`, `spring_pad`, `lever`, `gate_wood`, `gate_iron`, `portal_stone`, `portal_dark`

## items（201）

単体: `pickaxe_wood`, `pickaxe_stone`, `pickaxe_iron`, `pickaxe_gold`, `pickaxe_obsidian`, `axe_wood`, `axe_stone`, `axe_iron`, `axe_gold`, `axe_obsidian`, `axe_frost`, `sword_wood`, `sword_stone`, `sword_iron`, `sword_gold`, `sword_obsidian`, `sword_copper`, `sword_leaf`, `dagger_iron`, `dagger_gold`, `dagger_shadow`, `scythe_iron`, `bow_wood`, `bow_bone`, `bow_gold`, `bow_iron`, `bow_flower`, `crossbow`, `quiver`, `arrow_stone`, `arrow_fire`, `arrow_poison`, `arrow_iron`, `spear`, `trident`, `staff_wood`, `wand_sapphire`, `staff_orb`, `wand_frost`, `wand_fire`, `wand_sun`, `staff_crook`, `wand_flower`, `spellbook`, `scroll`, `lantern`, `bomb`, `lasso`, `fishing_rod`, `bug_net`, `bucket`, `watering_can`, `hammer_wood`, `hammer_stone`, `chisel`, `shears`, `key_gold`, `key_iron`, `chest_icon_wood`, `backpack`, `clay_pot`, `sack`, `potion_orange`, `potion_blue`, `potion_amber`, `potion_yellow`, `potion_milk`, `hourglass`, `compass`, `pocket_watch`, `spyglass`, `shield_wood`, `shield_iron`, `shield_gold`, `shield_shadow`, `shield_frost`, `goo`, `rope`, `berry`, `potion_big`, `pu_dragon_heart`, `food_watermelon`, `food_orange`, `food_strawberry`, `food_banana`, `food_rice`, `food_miso_soup`, `food_ramen`, `food_curry`, `food_cake`, `food_pudding`, `food_cookie`, `food_donut`, `food_cupcake`, `food_chocolate`, `fish_tuna`, `fish_shrimp`, `fish_crab`, `fish_squid`, `fish_salmon`, `seaweed`, `seashell`, `honey`, `flower_blue`, `flower_red`, `herb`, `cotton`, `crystal_blue`, `crystal_white`, `map_scroll`, `wood`, `stone`, `fiber`, `bone`, `leather`, `feather`, `ore_copper`, `ore_iron`, `ore_gold`, `ore_obsidian`, `gem_ruby`, `gem_sapphire`, `coal`, `bar_copper`, `bar_iron`, `bar_gold`, `bar_obsidian`, `cloth`, `meat_raw`, `meat_cooked`, `meat_burnt`, `apple`, `mushroom_brown`, `mushroom_red`, `soup`, `potion_small`, `potion_stamina`, `boss_stone`, `pu_thirsty_blood`, `pu_golden_wings`, `pu_watching_necklace`, `pu_bad_chains`, `plank`, `stick`, `stump`, `spider_web`, `snail_shell`, `fish_bone_fish`, `carrot`, `grapes`, `wheat`, `egg`, `milk`, `cheese`, `bread`, `skewer`, `grilled_fish`, `stew`, `porridge`, `pie`, `custard`, `pancakes`, `pudding_pot`, `pu_brave_mushroom`, `pu_light_shoes`, `pu_tiny_shield`, `pu_warm_milk`, `pu_old_bread`, `pu_bouncy_spring`, `pu_shy_candle`, `pu_heavy_wallet`, `pu_patience_acorn`, `pu_wolf_fang`, `pu_bottled_lightning`, `pu_four_leaf`, `pu_late_hourglass`, `pu_clingy_magnet`, `pu_bone_ring`, `pu_fallen_star`, `pu_forgotten_crown`, `pu_flame_feather`, `pu_liar_mask`, `pu_cold_heart`, `pu_shiny_apple`, `chest_icon_gold`, `drop_rock_sword`, `drop_rock_hammer`, `drop_rock_ring`, `drop_thorn_scythe`, `drop_thorn_staff`, `drop_thorn_wreath`, `drop_crow_blade`, `drop_crow_bow`, `drop_crow_amulet`, `fx_rock_burst`, `fx_rock_ring`, `fx_root_burst`, `fx_root_burst_2`, `fx_petal_burst`, `fx_feather_burst`, `fx_feather_ring`

## player（13）

| アニメ | コマ | fps | loop | サイズ |
|---|---|---|---|---|
| `player_idle` | 6 | 6 | ○ | 37×48 |
| `player_walk` | 7 | 10 | ○ | 36×46 |
| `player_run` | 8 | 12 | ○ | 46×45 |
| `player_jump_rise` | 3 | 10 |  | 50×45 |
| `player_jump_apex` | 2 | 8 |  | 53×41 |
| `player_jump_fall` | 3 | 10 | ○ | 48×43 |
| `player_land` | 2 | 12 |  | 40×34 |
| `player_attack` | 10 | 18 |  | 71×45 |
| `player_mine` | 9 | 14 | ○ | 76×48 |
| `player_chop` | 4 | 12 | ○ | 71×45 |
| `player_eat` | 4 | 8 |  | 54×40 |
| `player_hurt` | 2 | 10 |  | 50×36 |
| `player_death` | 7 | 10 |  | 51×27 |

## tiles（59）

単体: `block_grass`, `block_dirt`, `block_stone`, `block_cobble`, `block_mossy`, `block_sand`, `block_snow`, `block_ice`, `block_magma`, `block_deepstone`, `block_sandstone`, `block_crystal_stone`, `block_planks`, `block_dark_planks`, `tile_ore_copper`, `tile_ore_iron`, `tile_ore_gold`, `tile_ore_sapphire`, `tile_ore_ruby`, `tile_ore_obsidian`, `tile_ore_coal`, `block_dark_bricks`, `block_bricks`, `block_grey_bricks`, `block_red_bricks`, `block_sand_bricks`, `block_carved_stone`, `block_tile_floor`, `water_deep`, `water_deep_2`, `block_ice_frame`, `lava`, `water_body`, `snow_stone`, `grass_dark`, `grass_red`, `grass_top_dirt`, `snow_top_stone`, `water_top`, `deco_log`, `deco_roots`, `deco_bones`, `deco_berry_bush`, `deco_dead_bush`, `deco_mushroom_red`, `deco_mushroom_blue`, `deco_crystal`, `deco_stalactite`, `deco_icicle`, `deco_lava_drip`, `deco_vines`, `deco_bench`, `deco_ladder`, `deco_chain`, `deco_hanging_lantern`, `deco_arch`, `deco_pillar`, `deco_banner_red`, `deco_banner_blue`

## ui（30）

単体: `heart_full`, `heart_half`, `heart_empty`, `hunger_full`, `hunger_half`, `hunger_empty`, `stamina_full`, `stamina_half`, `stamina_empty`, `slot`, `slot_selected`, `panel_bar`, `button`, `button_pressed`, `speech_bubble`, `icon_sun`, `icon_moon`, `icon_raid`, `bossbar_frame`, `bossbar_fill`, `glow_common`, `glow_uncommon`, `glow_legendary`, `glow_cursed`, `cursor`, `mine_corner_tl`, `mine_corner_bl`, `mine_corner_tr`, `mine_corner_br`, `icon_talk`

## 不採用（ラベルに書かず、書き出していないもの）

- player r01c08-12: 走りの重複コマ（r01c00-07 で1周している）
- player r02c10-11, r06c00/c03-07, r07c00-02: マント姿の大きいしゃがみ絵が混ざっていて、他のコマと体格が合わない
- player r05c00-02: ツルハシ採掘の重複（r04 を使用）
- 02_enemies r00c07-09: 骸骨フードの敵が途中で武器が鎌に変わる。こん棒の攻撃（c04-06）だけ採用
- boss_gashadokuro_2 の骨の弾、boss_squid_1 の墨の玉、boss_yamauba_2 の煮汁: effects/boss_effects の単体エフェクトを優先
- items/05b・06 の食べ物・薬の多く: 05_materials と見た目が重複。データにある id に一番合う1枚だけ採用
- items/boss_drops の小さな破片（岩・花びら・羽根の粒）: 単体では使い道がない。大きいバースト絵だけ fx_* として採用
- tiles r01c07: 鉱石入りの石の重複
- furniture r01c02（かまど点火の重複）, r01c09（用途不明の石の台）
- effects/10_effects r01c07: 煙の粒（小さすぎる）
