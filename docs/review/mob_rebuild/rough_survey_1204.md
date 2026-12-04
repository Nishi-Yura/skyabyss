# 敵モデルとアニメの見直し（12/04 夜）

対象は `geo/entity` の敵・ボス（prop_*・NPC は外す）。武器（`tools/models/x32/manifest.json`）と防具は別の流れなので含めない。
判定は実機の写真（`*_mesh_v*_ingame_1204.png` の昼の前）を 1 枚に並べ、基準の心臓（`heart_horror/installed_ember_heart.png`）・骨の王と比べて目で付けた。数値（三角の数・色の数）は補助。

## 1. 全体で見えたこと

- 心臓は面ごとに割れ目・濃淡・縁の線を手で描いてある（絵の色 90〜170 色）。12/04 に作り直した敵 144 体はほとんどが **面ごとに単色** で、色は 9〜40 色。形はできていても、肌の描き込みがない分「ラフ」に見える。
- 自己採点の 8〜8.5 は形の採点で、肌の水準は心臓に届いていない。A 組でも肌の描き込みは足りない。

## 2. 判定（写真で）

- **A 形も見どころもある（肌の描き込みだけ足す）**: 王 5、lord_ash・lord_salt・lord_storm、forge_giant、fort_warlord、lava_wyrm、ice_lord、crystal_lizard、geode_golem、shell_octopus、bone_centipede、bone_mortar、bone_roller、basalt_scorpion、bellows_imp、temple_keeper、tower_master、moon_core、whalebone_captain、tide_beckoner、moss_crawler
- **C ラフ（単色の箱を並べただけ・特徴が 1 つしかない・動物そのまま）**: bell_hare、bolt_weasel、grain_rat、feral_dog、ember_jackal、ember_mole、pearl_otter、moss_roller、rock_boar、thunder_wolf、spine_hare、shell_hare、bandit・bandit_archer・bandit_chief、ash_striker、ash_lizard、backfire、bolt_slinger、bone_gull、cinder_mite、cinder_roller、cave_jelly、heartbeat_mimic、horn_beetle、lamp_moth、static_moth、mist_bird、rift_wing、fallen_plume、core_shard、storm_jelly、tidepool_clam、tide_crab、rope_hanger、sand_burrower、rock_shell_beetle、crag_tortoise、drift_hermit、peak_fledgling、thunder_owl、past_shadow、shadow_stitcher、shade_strider、nameless_shape、rift_serpent、ox_smith、pit_digger、mirror_bearer（約 50）
- **B 中間（形はよいが面が平ら・小物が少ない）**: 残りの約 60 体（人型の番兵・骨の兵・巡礼・月の敵など）
- **写真で判定できない（撮り直しが要る）**: ash_husk（枠の外）、dust_crawler・soot_child・ash_dragger（小さすぎ）、lamp_eye・light_swarm（粒だけ）、rock_boar・storm_ram・bone_lancer（遠い・背中）、lord_rib（実機の写真なし）
  - 12/05 撮り直しの判定（`<名前>_mesh_<版>_ingame_1204.png`）: よい = bone_lancer v5（骨の騎兵）・rock_boar v4（背の岩）・soot_child v2（とげの玉と火）・lamp_eye v5（目の灯籠と屋根、撮るときは `Tags:["anim"]` で呼ぶ。でないと主の間へ戻る）。形は読めるが肌が平凡 = ash_dragger v2（灰の殻と尾の槌）・dust_crawler v4（白い鋏の平たい甲殻、ふだんは砂に潜る）・light_swarm v3（銀のとげの輪）。平凡で作り直す候補 = storm_ram v3（箱っぽい胴）・ash_husk v2（細い人型で特徴が薄い）。lord_rib v1 はよい（心臓を抱く骨の巨人と背の赤白の輪。王なので判定だけで作り直さない）。

## 3. まだメッシュになっていないもの

- 箱のまま（`tools/models/mob/box_models.txt` 89）: 乗り物 11、若い巨人 4（young_*）、skiff、shore_harpoon、whale_chaser。NPC 71 は「今のまま」の決まり（12/04）なので対象外。
- 12/01 の古いメッシュのまま: 巨人 4 体（stone_whale・tide_shell・thunder_wing・ember_titan と遠景）、watcher、storyteller。心臓は基準なので触らない。
- 監査（`mesh_audit_report.md`）: 関節の離れ 15・浅い 15 が残る。

## 4. アニメ（`tools` なしの集計。178 ファイル）

- 待機・歩きはほぼ全部が sin の式だけ（重さ・ため・揺れ戻しがない）。
- **被弾 148 本・倒れ 93 本がキー 3 つだけ**（例: bandit の被弾は胴と頭の 2 骨だけ）。いちばん薄い所。
- 技はたいてい 1 種類・キー 6 前後。待機の仕草・気づき・走り・怯み（ブレイク）など、状況ごとの動きはほとんどの敵にない。
- 動かない骨（作り直しで増えた部品にアニメがない）: 47 ファイル 102 骨。例: crag_tortoise の尾、basalt_scorpion の針、cinder_roller の節 8、whalebone_captain の背骨 8、raiju のたてがみ、thunder_owl の尾、人型の左前腕（bandit 系・番兵系）。
- アニメを回す土台は 1 つではない: GuardMob（大陸の敵の多く）、AbyssMob・EmberMob・StormMob・TideMob・HeartBoss・RareBeast・YoungEntity など約 37 か所。新しい種類は土台ごとに呼び出しを足す。

## 5. 進める順（提案）

1. 形が仕上がっている A 組からアニメを作り込む（形を直す予定の C 組を先に動かすと無駄になる）。被弾・倒れを作り直し、動かない骨に揺れを足し、新しい種類（気づき・待機の仕草）を足す。1 体で実機と監査を通してから広げる。
2. C 組の形と肌を作り直す（肌の描き込みは A・B 組にも要る）。
3. 撮れていない 10 体を撮り直して判定する。
