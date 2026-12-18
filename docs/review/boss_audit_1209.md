# 全ボスの技・アニメ・技の形の棚卸し（2026-12-09）

ユーザーの声「全ボスのアニメーションとモデル（攻撃時のモデルも含む）、攻撃の種類を再確認して…質素じゃないか等々調査して直して」。

## 調べ方
- アニメ: `animations/entity/<id>.animation.json` を読み、技のアニメ（待機・歩き・倒れ・被弾・気づき・仕草・登場を除く）の本数、1 本あたりの動く骨の数とキーの数、歩きの動く骨の数を数えた。下の表は悪い順。
- 技の形（攻撃時の模型）: 本体のクラスが出す `AttackProps` / `PropFx` の種類。
- 手で並べた表を作った道具: スクラッチの `boss_rank.py`（`python -X utf8 -I boss_rank.py <id,...>`）。

## 分かったこと
1. **心臓 4 体には技の形（模型）が一つもない。** 技は床の予告と粒（AttackLook）だけ。技の数（12〜14）とアニメの量はボスで一番多い。HANDOFF の残り「心臓の技の小道具（prop_*）」のまま。
2. **技の形はボス専用でないものが多い。** ダンジョンの主は共通の `DungeonBoss` から crystal_spike・fireball・lightning・wind_blade を借りる。終章・月のボスは pearl・light_pillar・wind_blade を使い回す。専用の形は ash_smith（灰の玉）・moon_scale（重り）・shadow_embracer（墨）くらい。
3. **アニメが質素な主**（技のアニメが 1 本あたり骨 2〜4 本・キー 15 前後。体の骨は 8〜13 本あるのに、技で動くのは鋏だけ・体だけ）: 潮の招き手（中ボス）・巡礼者の手・影の抱き手・月の秤・巡礼者の月・満ちの番人・月の核・灯守の目、淵の主の一部の技（灰の主 snuff・嵐の主 lure）。
4. **技の数が少ない主**（技のアニメ 2〜3 本）: 野の頭目（盗賊の頭 2）・浜の番人（2）・鯨骨の船長（3）・古い番兵（3）・巡礼者の手（3）・灯守の目（3）。
5. **歩きのアニメがない**: 塔の主（tower_master。動かない主なので歩きは要らない）。
6. 光: 心臓の「核の光」（崩れた間だけ出る白いにじみと回る十字の光の筋、`CoreGlowFx`）を消した。作り直した心臓は光る面が旧の 3〜4 倍あったので、心臓の光る層の強さを 0.4 倍にし、夜に「消していい」の声で 0 にして光る層を描かないようにした（`LowPolyGeoRenderer.HEART_GLOW`。戻すときはこの値を上げる）。雷翼の閃光の白い画面も 0.92 → 0.3。

## 表（悪い順）
| ボス | 技のアニメ数 | 1 本の骨 | 1 本のキー | 歩きの骨 | 技のアニメ |
|---|---|---|---|---|---|
| circuit_stake | 1 | 2.0 | 19 | 2 | pulse(2骨19キー) |
| tower_eye | 3 | 2.7 | 12 | 1 | stare(4骨17キー) rain(2骨9キー) call(2骨9キー) |
| ember_keeper | 0 | 0.0 | 0 | 13 |  |
| lamp_eye | 3 | 2.7 | 20 | 1 | stare(4骨17キー) rain(2骨13キー) call(2骨29キー) |
| rift_serpent | 3 | 1.7 | 10 | 5 | spit(3骨18キー) sink(1骨6キー) rise(1骨6キー) |
| tower_moon | 5 | 2.2 | 6 | 3 | pull(3骨7キー) sweep(1骨4キー) rewind(2骨4キー) fall(3骨12キー) call(2骨5キー) |
| plume_warden | 1 | 6.0 | 30 | 5 | charge(6骨30キー) |
| feather_warden | 1 | 9.0 | 9 | 8 | dive(9骨9キー) |
| bandit_chief | 2 | 5.5 | 28 | 8 | sweep(6骨36キー) shout(5骨20キー) |
| pilgrim_hand | 3 | 4.0 | 35 | 6 | slam(6骨52キー) rise(1骨2キー) scrape(5骨50キー) |
| shadow_embracer | 6 | 3.8 | 26 | 6 | sink(1骨5キー) rise(5骨18キー) grab(3骨40キー) throw(2骨14キー) wave(6骨70キー) frozen(6骨12キー) |
| moon_scale | 5 | 3.8 | 44 | 4 | throw(3骨24キー) tilt(5骨88キー) slam(4骨66キー) sweep(2骨16キー) topple(5骨24キー) |
| pilgrim_moon | 5 | 7.2 | 15 | 8 | pull(8骨12キー) sweep(6骨14キー) rewind(7骨9キー) fall(8骨32キー) call(7骨10キー) |
| full_keeper | 5 | 6.8 | 32 | 5 | charge(8骨14キー) release(8骨68キー) kneel(8骨28キー) sweep(5骨32キー) orbs(5骨17キー) |
| elder_thrall | 3 | 5.3 | 51 | 6 | shell_break(5骨55キー) crack(6骨42キー) wave(5骨55キー) |
| lord_ash | 6 | 4.2 | 40 | 5 | strike_roar(5骨52キー) snuff(2骨15キー) strike_sweep(4骨28キー) strike_bolts(5骨52キー) strike_slam(5骨52キー) strike_charge(4骨38キー) |
| tide_beckoner | 8 | 3.4 | 14 | 9 | slam_raise(4骨8キー) slam_strike(4骨10キー) slam_stuck(3骨4キー) slam_pull(4骨10キー) beckon(3骨26キー) breath(3骨22キー) burrow(3骨28キー) emerge(3骨8キー) |
| waning_blade | 4 | 5.5 | 44 | 8 | slash(5骨49キー) thrust(6骨71キー) wave(3骨24キー) kneel(8骨32キー) |
| pit_foreman | 5 | 4.8 | 47 | 6 | slam(7骨65キー) sweep(2骨18キー) stomp(4骨37キー) leap(6骨70キー) throw(5骨45キー) |
| pilgrim_eye | 3 | 9.0 | 27 | 11 | stare(10骨14キー) rain(8骨11キー) call(9骨56キー) |
| geode_golem | 5 | 5.2 | 48 | 6 | punch(6骨50キー) pound(4骨37キー) shards(4骨16キー) rockfall(5骨59キー) charge(7骨80キー) |
| lord_salt | 5 | 5.8 | 49 | 7 | strike_crush(7骨70キー) strike_slam(7骨56キー) strike_bolts(5骨35キー) strike_sweep(4骨35キー) strike_charge(6骨49キー) |
| rewinder | 4 | 6.0 | 57 | 7 | slam(6骨57キー) sweep(6骨54キー) prints(6骨53キー) call(6骨63キー) |
| shore_warden | 2 | 7.0 | 72 | 7 | thrust(7骨63キー) ring(7骨80キー) |
| elder_sentry | 3 | 8.3 | 45 | 11 | charge(11骨61キー) whistle(7骨19キー) stomp(7骨54キー) |
| moon_core | 4 | 10.2 | 17 | 14 | sweep(10骨18キー) rewind(11骨11キー) stagger(10骨23キー) drop(10骨17キー) |
| scorched_warden | 4 | 8.8 | 40 | 10 | dive(11骨11キー) ring(10骨101キー) leap(10骨34キー) struck(4骨16キー) |
| pilgrim_plume | 5 | 9.8 | 26 | 11 | beat(10骨39キー) rain(9骨19キー) mark(10骨24キー) judge(11骨32キー) call(9骨15キー) |
| lord_storm | 7 | 4.3 | 36 | 15 | lure(2骨9キー) strike_split(3骨35キー) bite(2骨15キー) lure(2骨9キー) strike_charge(9骨70キー) strike_bolts(4骨42キー) strike_sweep(8骨70キー) |
| lava_wyrm | 6 | 8.0 | 59 | 8 | bite(7骨49キー) lunge(11骨66キー) breath(6骨66キー) lash(11骨55キー) dive(7骨35キー) scream(6骨84キー) |
| tower_master | 12 | 6.4 | 51 | 0 | rake(5骨28キー) flense(5骨28キー) clap(9骨61キー) breath(5骨38キー) sigil(5骨26キー) beams(6骨61キー) stars(7骨69キー) arrows(6骨46キー) stoke(6骨65キー) palm(6骨60キー) moon(9骨80キー) bow(8骨50キー) |
| ash_smith | 6 | 7.2 | 60 | 10 | slam(7骨67キー) slam_cold(7骨67キー) breath(6骨66キー) quench(8骨32キー) sparks(7骨46キー) rage(8骨82キー) |
| heart_warden | 10 | 6.7 | 56 | 6 | claw(7骨48キー) lunge(7骨62キー) snuff(5骨21キー) sweep(7骨50キー) slam(8骨69キー) spikes(8骨77キー) pulse(6骨52キー) pincer(5骨30キー) leap(7骨64キー) frenzy(7骨84キー) |
| king_salt | 6 | 9.7 | 62 | 10 | strike_slam(11骨71キー) strike_charge(11骨71キー) strike_summon(11骨71キー) strike_bolts(11骨71キー) strike_sweep(11骨71キー) mirror(3骨18キー) |
| jelly_priestess | 4 | 8.2 | 80 | 11 | lash(9骨63キー) rain(3骨18キー) pulse(9骨72キー) scream(12骨168キー) |
| raiju | 9 | 11.3 | 32 | 13 | rail_charge(15骨33キー) land(12骨26キー) pounce_crouch(15骨32キー) pounce_leap(15骨32キー) pounce_land(15骨30キー) claw(6骨80キー) stun_fall(9骨21キー) stand_up(9骨20キー) leap_up(6骨12キー) |
| ice_lord | 5 | 9.6 | 92 | 10 | swipe(6骨49キー) maul(8骨72キー) slam(12骨78キー) charge(10骨77キー) scream(12骨182キー) |
| whalebone_captain | 3 | 11.7 | 69 | 19 | sweep(11骨68キー) slam(11骨59キー) leap(13骨79キー) |
| founder | 12 | 10.2 | 45 | 12 | thrust(11骨68キー) sweep(9骨22キー) dash(10骨50キー) counter(9骨24キー) sing(10骨39キー) spin(10骨36キー) leap(12骨67キー) moon(9骨27キー) beat(10骨138キー) split(9骨17キー) call(10骨22キー) kneel(13骨29キー) |
| forge_giant | 9 | 10.0 | 83 | 9 | hammer(11骨77キー) combo(11骨110キー) sweep(10骨70キー) stomp(9骨54キー) trench(10骨50キー) blast(11骨88キー) leap(12骨96キー) breath(8骨88キー) scream(8骨112キー) |
| temple_keeper | 6 | 11.5 | 104 | 10 | thrust(13骨91キー) pierce(11骨99キー) whirl(12骨72キー) flood(11骨66キー) gaze(11骨143キー) scream(11骨154キー) |
| fort_warlord | 5 | 12.0 | 116 | 9 | sweep(12骨84キー) combo(12骨144キー) leap(13骨104キー) charge(12骨96キー) scream(11骨154キー) |
| king_storm | 6 | 14.7 | 86 | 15 | strike_slam(16骨98キー) strike_charge(16骨98キー) strike_summon(16骨98キー) strike_bolts(16骨98キー) strike_sweep(16骨98キー) mirror(8骨23キー) |
| lord_rib | 4 | 17.2 | 76 | 20 | strike_snuff(20骨99キー) strike_sweep(17骨67キー) strike_slam(16骨67キー) strike_bolts(16骨71キー) |
| last_bellkeeper | 4 | 26.5 | 58 | 27 | slam(27骨70キー) wave(27骨82キー) silence(26骨37キー) call(26骨41キー) |
| king_ash | 6 | 21.7 | 82 | 22 | strike_slam(23骨92キー) strike_charge(23骨92キー) strike_summon(23骨92キー) strike_bolts(23骨92キー) strike_sweep(23骨92キー) mirror(15骨30キー) |
| king_shadow | 7 | 22.7 | 74 | 24 | strike_slam(25骨91キー) strike_charge(25骨91キー) strike_summon(25骨91キー) strike_bolts(25骨91キー) strike_sweep(25骨91キー) mirror(17骨32キー) mirror(17骨32キー) |
| stone_whale_heart | 12 | 12.8 | 135 | 9 | roar_1(14骨115キー) roar_2(11骨98キー) thrust(10骨106キー) sweep(5骨81キー) leap(11骨181キー) crack(40骨397キー) reclose(10骨86キー) volley(4骨31キー) beam(3骨19キー) chain(2骨6キー) shell_drop(3骨40キー) stagger(41骨460キー) |
| king_bone | 6 | 19.7 | 133 | 20 | strike_slam(21骨148キー) strike_charge(21骨148キー) strike_summon(21骨148キー) strike_bolts(21骨148キー) strike_sweep(21骨148キー) mirror(13骨58キー) |
| ember_heart | 13 | 11.0 | 151 | 13 | roar_1(5骨34キー) roar_2(5骨25キー) breath(13骨184キー) pulse(13骨207キー) orb(13骨184キー) floor(13骨202キー) gale(13骨149キー) pellet(13骨203キー) chill(3骨9キー) embers(13骨209キー) fading(13骨204キー) veil(13骨189キー) stagger(13骨159キー) |
| storm_heart | 13 | 11.1 | 158 | 12 | roar_1(4骨40キー) roar_2(6骨74キー) summon(13骨177キー) blade(13骨202キー) chain(13骨179キー) split(4骨20キー) wingbeat(13骨214キー) charge(13骨205キー) feather(13骨222キー) flash(13骨184キー) web(13骨198キー) barrage(13骨178キー) stagger(13骨166キー) |
| tide_heart | 12 | 12.5 | 171 | 14 | roar_1(6骨61キー) roar_2(4骨31キー) breath(14骨192キー) shell_strike(14骨200キー) whirl(14骨190キー) flood(14骨204キー) bubble(14骨173キー) pearl(14骨202キー) ebb(14骨208キー) moon_wave(14骨219キー) pearl_rain(14骨194キー) stagger(14骨175キー) |
| bone_centipede | 8 | 28.0 | 320 | 42 | bite(35骨245キー) combo(35骨490キー) sweep(20骨140キー) spit(13骨78キー) burrow(14骨56キー) emerge(36骨396キー) erupt(36骨592キー) scream(35骨560キー) |

## 12/09 に直したもの
- 光: 上の 6。確かめ `tools/shots/heart_glow_1209.txt` → `docs/review/heart_glow_1209.png`（夜、4 体の段 1 と余燼の段 2）。
- アニメの付いてくる動き（`tools/gen/anim/boss_body_moves.py`、かけたものは `body_moved.json`。打つ時刻と長さは変えていない。関節の検査 0）:
  - 潮の招き手: 叩き（構え・打ち・引き抜き）で 6 本の脚が踏ん張り、小鋏が引いて返り、目が持ち上がる。手招きで体が揺れ小鋏が真似る。泡の息で後ろ脚の踏ん張りと両鋏の開き。潜りで脚が砂を掻く、出るときに脚を開く。
  - 巡礼者の手: 起き上がりで指が順に開き、手のひらが返り、行き過ぎて戻る。
  - 影の抱き手: 沈むときに 4 本の腕が上へ伸びて頭が反る。投げで頭と他の腕が釣り合う。掴みで下の腕も閉じる。
  - 灯守の目: 光の雨で蓋が開き籠が浮き瞳が脈打つ。見据えで瞳が膨らみ撃つ前に縮む。呼ぶで蓋がはためく。
  - 月の秤: 投げで頭・左腕・脚が付く。薙ぎで両腕が外へ振られ頭が遅れる。叩きで梁を両腕で担いで叩く。
  - 満ちの番人: 薙ぎで頭・左腕・体・衣が付く。玉で頭が上を見て右腕が添う。
  - 灰の主（吹き消し）: 鉤が前へ振られ灯が遅れて揺れる。嵐の主（誘い）: 脚を縮めて低くなり背の蕾が開く。
  - 確かめ `tools/shots/boss_body_moves_1209.txt`。

## 心臓 4 体の専用の技の形（12/09 夜）
- 8 種: 岩鯨 `whale_rib`（反った肋骨の柱）・`whale_shell`（殻の甲羅）/ 潮 `tide_coral`（枝の珊瑚）・`tide_pearl`（開いた貝と真珠）/ 嵐 `storm_feather`（羽根の扇）・`storm_bolt`（羽根の根の雷）/ 余燼 `ember_vent`（玄武岩の噴き口）・`ember_shard`（槍先の熔け欠片）。
- 作り: `tools/models/skill_rough/d/heart_props.py` で下地を書き出し（台本）→ Blockbench (MCP) で 1 つずつ手で直して保存（肋骨の先を細く・板を寝かせる、殻に背の稜線、珊瑚の枝を開く・下に枝を 1 本、貝の口を開く・真珠を丸く、羽根を扇に開く、雷に芯 2 本・羽根を反らす、柱の高さに差、欠片に槍先）→ `BB_LOOK=d bb_import.py`。下地の資産は `heart_props_base.py` で元の共通の形から写す。
- 配線: `AttackProps.heartKind` が、心臓が出す共通の形（bone_spike・rock・pearl・lightning・lava_pillar・fireball など）をその心臓の専用の形に替える（`make` の中なので、AttackLook・HeartPursuit・心臓自身の技のどれから出ても替わる）。動き・粒の色・燃え尽きは `baseKind` で元の形から借りる。
- 確かめ: `tools/shots/heart_props_1209.txt` → `docs/review/heart_props_1209.png`。戦いの確かめ `tools/shots/heart_fight_props_1209.txt`（SKYABYSS_PROP_LOG=1、`mc_run.sh` を通す）: 30 秒ずつで ember_heart → ember_shard 9 回、thunder_wing_heart → storm_bolt 2 回、共通の形の漏れ 0。岩鯨・潮は 30 秒の間に形を出す技を使わなかった（範囲の模型 AreaFx の技が多い）。

## 終章・月のボス 9 体の専用の技の形（12/09 夜）
- 13 種: 始祖 `founder_spire`（銀の刃の冠）・`founder_moon`（金の棘の冠の月）/ 灯の眼 `lamp_wick`（灯の柱）・`lamp_drop`（菱の吊り灯）/ 巡礼の眼 `pilgrim_gaze`（金の瞼と青い瞳の立った眼）・`pilgrim_tear`（金の縁の涙）/ 巡礼の月 `moon_sickle`（平たい三日月の刃）・`moon_orb`（半分陰の月）/ 巡礼の羽 `plume_quill`（金の羽ペン）/ 最後の鐘守 `bell_toll`（伏せた鐘）/ 満月の番人 `full_pillar`（輪の柱と満月の円盤）/ 鏡持ち `mirror_shard`（六角の鏡の板・欠けた破片 1 つ）/ 月の核 `core_moon`（満月と軌道の輪 2 本）。
- 作り: `tools/models/skill_rough/d/boss_props.py`（台本の下地）→ Blockbench で 1 つずつ数個の箱を直す（瞳を瞼に付ける・柱の首を伸ばす・刃の握りを消して節を重ねる・鏡の破片を外へ・顔の板を回した箱より前へ など）→ `BB_LOOK=d bb_import.py`。下地の資産は `heart_props_base.py`（BASE に 13 種を足した）。
- 配線: `AttackProps.BOSS_KINDS`（持ち主の型の名前 → 共通の形 → 専用の形。心臓と同じ `make` の中）、`baseKind` は `BOSS_BASE` から元の形を返す。
- 確かめ: `tools/shots/boss_props_1209.txt` → `docs/review/boss_props_1209.png`（13 種とも出る。刃・玉を「せり上がり」で出した 2 列目は床に埋もれて小さい）。戦いの中の確かめ（SKYABYSS_PROP_LOG）はまだ。

## ダンジョンの主の専用の技の形（12/09 夜、1 組目 5 体）
- 戦いの中で出る形（`tools/shots/dungeon_fight_props_1209.txt`。登場を飛ばす `{skyabyss_intro_done:1b}` で出し、`damage ... by @p` で叩いて怒らせる。叩かないと平地では襲ってこない。1 体 30 秒）:

| 主 | 出た形 | 置き換え |
|---|---|---|
| 炉負いの巨人 forge_giant | lava_pillar・fireball | `forge_vent`（煉瓦の煙突、前の壁が割れて熔けた芯）・`forge_slag`（注ぎ口のある坩堝） |
| 牛頭の鍛冶番 ox_smith | fireball（lava_pillar も持つ） | `ox_horn`（熔けた溜まりから外へ反る角 2 本）・`ox_anvil`（赤熱の金床） |
| 骨鯨の兜の坑頭 pit_foreman | bone_spike・bone_shard | `pit_pick`（床に刺さった骨の鶴嘴 3 本）・`pit_vertebra`（鯨の背骨の節） |
| 骨掘りの大百足 bone_centipede | bone_spike・bone_shard（rock も持つ） | `centi_leg`（輪に突き出す節の脚 6 本）・`centi_plate`（背の殻と顎） |
| 晶洞の傀儡 geode_golem | rock（crystal_spike も持つ） | `geode_cluster`（割れて開いた晶洞）・`geode_chunk`（前が割れて晶がのぞく岩） |
| 殻負いの大蛸 shell_octopus | ink_blob・tentacle・water_spout | `octo_column`（三つ巻きに立つ腕・吸盤の輪）・`octo_ink`（墨の糸を引く玉） |
| 背晶の大蜥蜴 crystal_lizard | crystal_spike・lightning | `lizard_crystal`（不揃いな晶の棘 5 本・鱗の輪）。雷もこれに寄せる |
| 珊瑚に呑まれた祭司 temple_keeper | water_spout（coral_spear も持つ） | `temple_coral`（珊瑚の幹と枝 4 本）。coral_spear は共通のまま |
| 氷鎧の大熊 ice_lord | ice_spike・icicle | `ice_lord_spike`（氷の錐 3 本）・`ice_lord_icicle`（大きな氷柱と小さな 2 本） |
| 熔岩の大蛇 lava_wyrm | fireball・lava_pillar | `wyrm_fire`（角の棘と長い尾の火玉）・`wyrm_pillar`（芯と炎の板の柱） |
| 大海月の巫女 jelly_priestess | pearl | `jelly_orb`（傘と触手 6 本） |
| 雷の大梟 thunder_owl | ice_spike・lightning・wind_blade | `owl_talon`（三本の鉤の足。雷もこれに寄せる）・`owl_feather`（羽の板 4 段） |
| 熔岩の大蛙 lava_toad | lava_pillar | `toad_bubble`（泡の山） |
| 鐘負いの大寄居蟹 bell_hermit | pearl・shell_spike | `hermit_orb`（殻の輪の真珠）・`hermit_shell`（扇に開く貝の板 5 枚） |
| 出ず: 骨鎧の野盗王・骨馬の槍騎兵 | 30 秒では形を出す技なし | |

- 作り: `tools/models/skill_rough/d/dungeon_props.py`（台本の下地）→ Blockbench で 1 つずつ 2〜4 個の箱を直す（煙突の前の壁を低く割る・坩堝に注ぎ口・角の先を外へ反らす・金床の角を細く・鶴嘴の頭を薄く・背骨の横突起を横へ・脚 1 本の鉤を深く・殻に顎 2 本を足す・晶洞の前の板を外へ開く・晶を細く）→ `BB_LOOK=d bb_import.py`。下地の資産は `heart_props_base.py`。
- 配線: `AttackProps.BOSS_KINDS` を型の名前（`skyabyss:<id>` の `<id>`）で引くようにした（終章・月のボスも同じ表）。
- 確かめ: 戦いのログ（5 体 30 秒ずつ）で centi_leg 18・centi_plate 3・forge_vent 40・geode_chunk 15・geode_cluster 8・ox_anvil 4・pit_pick 42・pit_vertebra 3、共通の形の漏れ 0（ox_horn・forge_slag はこの間に出る技が来なかった）。並びの絵 `tools/shots/dungeon_props_1209.txt` → `docs/review/dungeon_props_1209.png`。
- 終章・月のボスは平地に出しても技を出さなかった（灯の眼で試した。場が要るらしい）ので、戦いの中の確かめはまだ。

## ダンジョンの主の専用の技の形（12/09 夜、2 組目 9 体）
- 形は 14 種（上の表）。作り: `dungeon_props.py` の台本の下地 → Blockbench で 1 種につき 2〜3 個の箱を直しただけ（14 種で計 33 回）→ `BB_LOOK=d bb_import.py`。下地の資産は `heart_props_base.py <種類...>`（引数で写す種類を絞れるようにした。引数なしは全種を上書きするので使わない）。
- 雷: 背晶の大蜥蜴と雷の大梟は lightning も出す（ログで 2 件・6 件）。共通の雷は嵐の形なので、両者とも自分の立つ形へ寄せた（蜥蜴 → `lizard_crystal`、梟 → `owl_talon`）。寄せたあとは lightning 0 件。
- 元にする形（動き・粒の色）: `temple_coral` は water_spout、`owl_talon` は crystal_spike（雷の粒）。祭司の coral_spear（飛ぶ）は立つ形の `temple_coral` へまとめず共通のまま（立つ形と飛ぶ形を 1 つにしない）。
- 確かめ: 戦いのログ（`tools/shots/dungeon_fight_props_1209b.txt`・`1209c`・`1209d`・`1209e`）で、lizard_crystal 60・owl_talon 52・owl_feather 36・ice_lord_icicle 28・ice_lord_spike 15・wyrm_fire 21・wyrm_pillar 180・hermit_orb 12・toad_bubble 36・octo_column 14・octo_ink 2・jelly_orb 12・temple_coral 6、共通の形の漏れ 0。大蛇は HP 60% 未満で跳びかかる（`1209d` は 300 を 2 回入れる）。大熊の叩きつけは 5 マス以内に出さないと氷柱と突進が先に来る（`1209e`）。
- 確かめ（12/09 夜の再走 `tools/shots/dungeon_fight_props_1209f.txt`）: `hermit_shell`（大寄居蟹の鐘の輪）は 20 件（bell_hermit から）、`hermit_orb` は 18 件。HP 80% 未満・9 マス以内の条件は `BellHermit.choose()` のとおり。ログの順は「吐き出し（hermit_orb）→ 鐘の輪（hermit_shell 10 本）」が 2 回。
- 二枚貝の直し（Blockbench で直して保存、`BB_LOOK=d bb_import.py`）: 殻（valve）の回転の向きが逆で、貝が後ろ（蝶番の側）へ開き前（真珠の側）で閉じていた。殻を上 +40°・下 -20° にして前へ開かせ、蝶番（hinge）を [-2,-2.6,4.3]〜[2,1.2,5.9] にして上下の殻の後ろの端を埋めた。筋（rib）は殻と同じ回転の中心・殻の角度 +90° にして、殻の内側の面に沿わせた（殻の角度を変えても筋が付いてくる）。殻の向きの誤りは下地 `dungeon_props.py` の valve の角度 `sy * -28` の符号から来ていた。下地も `sy * 28` に直し、筋も殻と同じ回転の中心・+90° で殻の内側に沿うようにした（保存せずに組んで、筋が殻の内側に 0.1 沈み、蝶番が上下の殻の後ろの端に届くことを確かめた）。正本は Blockbench で直した `prop_hermit_orb.bbmodel`（殻 +40°/-20°）で、下地は ±28°。絵 `docs/review/hermit_orb_1209.png`（落ちて止まった形を 4 方向から）。
- 並びの絵: 遠い `docs/review/dungeon_props_1209b.png`、寄り（1 種 1 枠、14 種同時に出してカメラを動かす）`tools/shots/dungeon_props_1209c.txt` → `python -I tools/shots/props_grid_1209c.py` → `docs/review/dungeon_props_1209c.png`。`dev prop ... rise <x y z> <留まる tick>` は留まる tick を過ぎると燃え尽きて消えるので、撮るのはその前。
- 見直し（Opus）: 最初の形は 1 組目より弱かった（棒・箱に見えた）。12/09 夜に 14 種を作り直した。下地（`dungeon_props.py` の 14 の枝）を太く・高く・部品を多くして台本で組み直し、そのあと 1 種ずつ Blockbench（MCP）で開いて、目で見ながら部品の角度・大きさを手で直した（例: 炎の柱の炎を外へ傾ける、梟の爪を内へ曲げる、貝の段をねじる、二枚貝を大きく開ける、泡の芯を小さくして丸く見せる）。下地は台本、仕上げは Blockbench の手直し。前の形は作業用の控えに残した。

## 止まっているもの
- 案: 心臓ごとに 2〜3 の目玉の技（岩鯨=殻の落下・骨の柱、潮殻=真珠の雨・珊瑚の槍、雷翼=羽の刃・雷の網、余燼=熔けた玉・灰の柱）から作る。

## 対象から外したもの
- 盗賊の頭（野の強敵。体力 50 の群れの頭で、ボスバーのないボスではない敵）、淵の杭（壊す課題の的）、塔の側の目（塔の主の飾りの砲台）、燠の番人・逆さ砂の蛇（層の敵）。技が少ないのは役のとおり。
- 小ダンジョンの主（番兵長・潮の番人・老いた歩哨・羽守・焼けた番人）は自前の技 2〜4 に後半の場の技（`MiniBossFields`）が重なる。潮の番人は自前が 2 つで一番少ない。
