# 引き継ぎ

今の作業の状態と、防具・武器の模型の作り方だけを書く。古い記録は `docs/history/`（11/18〜12/01 の本文は `handoff_2026-11-18_to_12-01.md`、11/30 夜の見直しの中身は `gear_review_2026-11-30_night.md`）。

## 今
- 12/09 夜 ダンジョンの主 2 組目 9 体の専用の技の形 14 種を入れた（`AttackProps.BOSS_KINDS`。詳しくは `docs/review/boss_audit_1209.md` の「2 組目」）。ログで 14 種とも確かめ（`hermit_shell` は再走 `1209f` で 20 件）、共通の形の漏れ 0。二枚貝 `hermit_orb` は殻が後ろへ開いていたのを前へ開くよう Blockbench で直し、蝶番・筋を殻に付けた（`docs/review/hermit_orb_1209.png`。下地 `dungeon_props.py` の殻の角度の符号と筋も直した）。寄りの絵 `docs/review/dungeon_props_1209c.png`（1 種 1 枠）、遠い絵 `docs/review/dungeon_props_1209b.png`。形は 1 組目より弱かったので 14 種を作り直した（下地を台本で太く組み直し、1 種ずつ Blockbench で手直し）。未コミット。
- 12/09 ボスの棚卸し（`docs/review/boss_audit_1209.md`）。心臓の「核の光」`CoreGlowFx` を消し、心臓の光る層は 12/09 夜に消した（`LowPolyGeoRenderer.HEART_GLOW` = 0。戻すときはこの値を上げる）、雷翼の閃光の白い画面を 0.3 へ。質素な 8 体の技のアニメに付いてくる動きを `tools/gen/anim/boss_body_moves.py` で足した。夜: 心臓 4 体の専用の技の形 8 種（台本 `heart_props.py` の下地に Blockbench で 3〜7 個の箱を直した 1 回目）を入れ、`AttackProps.heartKind` で心臓が出す共通の形と差し替えた（`docs/review/heart_props_1209.png`）。続けて終章・月のボス 9 体の専用の形 13 種（`boss_props.py` の下地 + Blockbench の手直し。`AttackProps.BOSS_KINDS`、`docs/review/boss_props_1209.png`）。ダンジョンの主 1 組目 5 体（炉負い・牛頭・坑頭・大百足・晶洞）の 10 種も入れた（`dungeon_props.py`、`BOSS_KINDS` は型の名前で引く、戦いのログで差し替えを確かめた）。残り: 2 組目 9 体（`docs/review/boss_audit_1209.md` の表の「まだ」）、終章・月の戦いの中での確かめ。
- 12/06 夜 潮殻の心臓 p1〜p3 を Opus で作り直した（Haiku の版は捨てた）。`tools/models/mob/tide_gen.py`（sil B）・`tide_paint.py`（配色 1、光は段 1・2 青緑／段 3 白銀、三日月は明るい体に光る縁）。前は −Z。正本 `docs/review/heart_pet_up/tide_work/v2/tide1_hand4, tide2_hand8, tide3_hand7.bbmodel`、手直しは `tide<段>_edits.txt` → `lordmesh.py tide_heart_p<段> make <正本> <作業>` → install。audit 失敗 0。段は段 1 が壊れていく並び（`tide_gen.build`: 段 2 は節 0〜4 が残り節 5〜7 がフジツボごと欠片、段 3 は節 0〜2 が残り節 3〜4 が欠片・段 2 の欠片は真珠に、三日月は +X のまま）。残る節は同じ名前・同じ種で、絵は `tide_paint._rel`（部品の主軸）で動かしても同じ。比べ `docs/review/heart_pet_up/tide_before_after_1206.png`。欠片は段 1 の節の 0.8 倍（12/06 ユーザーが決めた、`SHARD_SCALE`）。残り: 段 3 の光が昼に弱い。shard の骨は idle で Y に 1080 度回るので、欠片は Y の軸のまわりに置く。
- 12/06 夜 雷翼の心臓 p1〜p3 を作り直した。`tools/models/mob/sth_gen.py`（翼は 1 枚を一度だけ作り、段ごとに関節の向きだけ変える: 段 1 畳んで心臓を包む／段 2 開く／段 3 骨だけ・羽は shed で漂う 0.8 倍・翼の骨から心臓へ不揃いな稲妻の帯 2 本。骨の上には雨覆い m0〜m3・h0〜h2 を重ねて羽の根を隠す）・`sth_paint.py`（光は全段 青白、面の芯は白・縁は濃い青。段 3 の黄はチープと言われてやめた）。正本 `docs/review/heart_pet_up/storm_work/storm1_hand5, storm2_hand5, storm3_hand6.bbmodel`。段 3 は 12/07 に作り直した（`sth_gen.V3` = D: 翼を V に掲げて雨覆だけ残す・房が裂けて光る・核 1.3 倍・手の先から外へ回って房へ落ちる雷 1 本・漂う羽は 0.55 倍 4 枚。光は濃い青 `GL[3]`）、手直しは `storm_edits.txt`。audit 失敗 0。比べ `docs/review/heart_pet_up/storm_before_after_1206.png`。注意: 雷翼の描き手は `textures/lowpoly/storm_heart_pN_glow.png`（光る画素のアトラス色 ×0.8、黒地）を読む。lordmesh の install は _glowmask しか書かないので、入れ直したら `tools/install/install_lowpoly_storm.py` の末尾と同じ焼きをする。次は熾火の心臓。
- 12/07 余燼の心臓 p1〜p3 を作り直した。`tools/models/mob/emh_gen.py`（殻の板は球面のボロノイで 1 度だけ割り、`heartify` で心臓の形へ。段 1 黒い玄武岩の板・割れ目の底が光る・前の板を抜いて核／段 2 上の板が熔け落ちて白熱の心臓・縁の板が垂れて熔岩が滴る／段 3 同じ板が灰になって縮み穴があく・焦げた心臓の割れ目に残り火 5 本・小さな核）・`emh_paint.py`（光は段 1 橙・段 2 黄白・段 3 くすんだ赤）。正本 `docs/review/heart_pet_up/ember_work/ember1_hand1, ember2_hand2, ember3_hand3.bbmodel`、手直しは `ember_edits.txt`。audit 失敗 0（殻 crust・drips・ash_shell は mesh_audit の FLOATERS）。撮影 `tools/shots/heart_up_ember_1207.txt`。描き手は `textures/lowpoly/ember_heart_pN_glow.png`（光る画素のアトラス色 × 0.8/0.7/0.8、黒地）を読むので、入れ直したら焼く（`tools/install/install_lowpoly_ember_npc.py` の bake_glow と同じ）。
- 潮殻の撮影は `tools/shots/heart_up_tide_1206.txt`（1 本で段 1〜3。段は `data merge ... {Health:600f}` / `{Health:300f}` → wait 160。`tideheart phase` は戦いの外では効かない）。撮影中に install すると OSError 22。
- 12/09 の作り直し 4 体（淵の守宮 mag: 前腕の膨らみ / 鯨の子 mwc: 膝で締まる脛 / 空の鱏 msr: 胴の腹を深く / 星の山猫 msl: 脛を太く）を gen → Blockbench export → make → install → audit 0 まで入れた。ゲーム内の比べ絵は未（`tools/shots/pet_redo_1209.txt`）。作業 `docs/review/heart_pet_up/pet_work/<短い名>_w*/`。
- ペット（乗り物）11 体の低ポリは 12/07 に入れた（検査は通るが、作り込みは基準に届かない体がある）（敵の水準: 三角の低ポリ・32 px・32 色以下・光は線と小さな所だけ。検査は関節も 0）。設計は `tools/models/mob/m<短い名>_gen.py`・`_paint.py`（mhb 角の荷獣・mad 灰の鹿・mgl 大蜥蜴・mwc 鯨の子・mst 甲羅の亀・msc 嵐の雛・mef 余燼の狐・mag 淵の守宮・msl 星の山猫・msr 空の鱏・mca 馬車）。12/03 の箱の大きさと骨のまま、鞍の上面は y = `MountLook.seat` × 16 + 0.8。正本は `docs/review/heart_pet_up/pet_work/<短い名>_hand*.bbmodel`、箱の geo の控えは同じ所の `mount_<id>_box_1203.geo.json`。流れ: gen bb → `lordmesh.py mount_<id> open` → Blockbench で頂点を動かし書き出し → make → install → `mesh_audit.py --check --joints`。同じ点から出る 2 本の筒（尾びれ・指）は辺がねじれる（nonman）ので根元をずらす。馬車の root の骨にメッシュを置くと子が「離れ」になる（軛は cart へ）。撮影 `tools/shots/pet_up_all_1207.txt`（1 体ずつ: 見本を出して NoAI、他は y -200 へ移す。kill は煙が写る）、比べ `docs/review/heart_pet_up/pets_ingame_1209.png`（実機）と `pets_before_after_1207.png`（正本を描いた絵）。
- 次（12/09 ユーザー「全然作りこめていないやつがいる」）: 作り直しは悪い順に 空の鱏（紙のように薄く胴の厚みがない）・淵の守宮（棒の脚に平たい頭、守宮に見えない）・鯨の子（丸い胴に棒の脚 4 本）・星の山猫（青い犬。猫にも星にも見えない）、次点 灰の鹿・甲羅の亀。共通の弱さ: 脚が太さの変わらない棒（腿・膝・足先の形がない）、絵が単色の面ばかりで心臓のような手描きの模様（目地・斑・毛並み）が少ない。1 体ずつ gen で脚・胴を作り直し → Blockbench で 3 回以上の手直し → 心臓の絵と並べて採点。角の荷獣・余燼の狐・嵐の雛・馬車は今のまま。
- 12/09 1 回目の作り直し済み（入れて検査 0・撮影 `tools/shots/pet_redo_1209.txt`・比べ `docs/review/heart_pet_up/pets_redo_1209.png`）: 空の鱏 = 平面形を翼型の断面でつなぐ（`msr_gen.py` の PX/PLE/PTE/PTH）、守宮 = 楕円の輪の胴・楔の頭・脇の目・5 本指・曲がる尾、鯨の子 = 鯨の輪郭の胴と頭・口の線・胸びれ・鰭の足、山猫 = 尻の高い胴・短い鼻面・2 枚の頬の房・斑・脇まで回る星座。正本は各 `*_hand2/3.bbmodel`。残り: ゲームの距離ではまだ差が小さい（守宮の前腕が棒、鯨の子は正面で玉に柱、鱏は下から見て平板）。2 回目以降で脚の形と模様の大きさを上げる。灰の鹿・甲羅の亀は未着手。
- 12/06〜 心臓 12 体（4 巨神 × 段 1〜3）とペット（乗り物の獣 10 体と馬車）を敵の水準へ上げる。基準は王・bherm・asmith（STYLE §1 の「心臓が基準」はこの作業では使わない）。旧の心臓は 91〜169 色・画素の密度が段で混ざる、ペットは箱の geo。
- 岩鯨の心臓: `tools/models/mob/swh_gen.py`・`swh_paint.py`（板・継ぎ目・鉢の骨は Y の休めの回しつき。Blockbench は回しを外した世界の座標、`lordmesh.py` の make が `to_rest` で戻す）。正本 `docs/review/heart_pet_up/swh_work/swh1_d,swh2_e,swh3_d.bbmodel` → `lordmesh.py stone_whale_heart_p<段> make <正本> <作業>` → install。板・継ぎ目・鉢・殻の欠片は FLOATERS（mesh_audit）。段 3 の骨の弓は chains、shard_0/1 は鉢の横を回る殻の欠片（旧の役のまま）。実機の台本 `tools/shots/heart_up_swh_1206.txt`（吠えて段を進める）・`heart_up_swh_anim_1206.txt`。岩鯨は 8 点（絵 `docs/review/heart_pet_up/swh_before_after_1206.png`・技 `swh_anim_1206.png`）。9 へ: 板の肌が均一・継ぎ目の光がどこも同じ太さ・段 3 の脈が縞に見える。残り: 潮殻・雷翼・余燼の心臓、ペット 10 体と馬車、心臓の技の小道具（prop_*）。
- 敵の全身の低ポリメッシュ化（12/04〜12/05）は済み。王 4 体・bherm・asmith は 9、ほかの主・中ボス・名のある強敵は 8.5、普通の敵に 8 の群れ。関節の検査は全部 0。
- 体ごとの正本の .bbmodel の並び・点・残りは `docs/history/handoff_now_2026-12-04_to_05.md`（名前で Grep）。直すときは並びに新しい .bbmodel を足して `make` → `install` → `mesh_audit.py <名前> --check --joints`。
- 道具の不具合: `mesh_shoot.sh` の「頭」の寄りの枠は、どの敵も空か地面しか写らない（--eye を変えても同じ）。頭は引きの絵で見る。
- 敵のレベル（12/05）: `combat/FoeLevel`。基準の Lv（土地・外れ・深淵の深さ・種の表）から −2〜+2 の個体差で体力・攻撃・経験値（±10%/Lv）が変わる。入る人のレベルで固くなる主はそのときの Lv（`LevelScale.shownLevel`）。塔・月の再戦・深淵の層の主にも掛け、群れの頭は基準 +3。仕様は doc 44 の 8 章。
- 頭の上の帯は銅の札（ラフ A を選んで清書。`EnemyHealthBars`）、ボスバーは帯の左に Lv の札（`PhasedBossBar.drawLevel`）。絵 `docs/review/foe_level/`、自己テスト `foe level`、撮影 `tools/shots/foe_level_check.txt`。

## 防具の作り方（look5）

- 1 部位ずつ作り、部位ごとのアップで見直す。見直しの回数に上限はない。作る前に名前と役割（`ja_jp.json` の `item.skyabyss.<組>_*`・`.desc`）を確かめる。
- 大きさは体・頭の箱＋1 画素（x32 で ±2 単位。兜の外面 ±10）。1 画素 = 2 単位、板の厚さは 2 単位。
- 形は Blockbench (MCP) で place_cube。角は外側の面どうしを突き合わせる。のぞき穴・格子は本当の隙間にして暗い芯（d_）を置く。覆う兜に顔を描かない。左右対称の点 2 つ（鋲・光・留め金）は目に見えやすいので外側へ寄せる。
- 直し: Blockbench で足す箱だけを群（armorHead … armorLeftBoot）の下に置いて書き出し（`docs/review/armor_look5/<組>_<日付>_fix_src.bbmodel`）→ `python -X utf8 -I tools/models/x32/look5/armor_pass.py prep <組> <work> tools/models/x32/armor/<組>.bbmodel <fix src> ['-<外す箱の正規表現>' ...]` → Blockbench で create_project(free)・from_geo_json・create_texture（uv は絵の 2 倍）・export_model → `armor_pass.py done <組> <work>`（正本へ書いて取り込む）。箱名の頭で素材が決まる（b_ 骨 / c_ / k_ / d_ 影 / g_ 光）。
- 確かめ: `python -I tools/shots/gen_armor_parts.py <台本> [--parts=boots] <組>...` → `./gradlew runShots --offline --no-daemon -Pscript=<台本> -PshotsName=<名>`（4 部位 × 前・斜め・後ろ。裸の防具立ての絵との差で切り抜ける）。マイクラなしの下見は `tools/gen/pixel/armor_view.py --parts`、頭を回したときの当たりは `armor_turn_check.py`。
- 描画は `GearLook.armor` の 'a' が既定（`LowPolyArmorRenderer`）。古い `lowpoly/armor/`・`splat/armor/` は触らない。

## 武器の作り方（look5）

- 手本は鯨の鎚 v5（`tools/models/x32/whale_hammer.bbmodel`）。細く長く、部品は 2 ドット以上、曲線は少しずつ回した節、1 色相の系統＋差し色 1 つ＋光 1 つ、色は長さ方向に流す。シリーズごとにモチーフで形を立て、他のシリーズの部品を写さない。剣は全長 70 前後を超えない。
- 流れ: シリーズの設計 `tools/models/x32/look5/<series>_bold.py` → `dump.py <id>`（place_cube の引数）→ Blockbench で置いて 3/4 で見て直し・筆入れ → export → `install.py`（弓は `install_bow.py`）。
- 既にある模型の直し: `bbpass.py prep <id> <work>` → Blockbench で読み込み・直し・書き出し → `bbpass.py done <id> <work> [--edited]`。`.bbmodel` に数値を直接書かない。
- 検査: `model_check.py`（離れ・面の重なり・突き抜け）、`look_holds.py --check`（持ち方）。道具を直したら `bash tools/models/x32/build_shrine.sh` で祠の 6 品に差分が出ないことを確かめる。

## Blockbench の注意

- プロジェクトを閉じない（`close_project` の確認の窓が出ると MCP が止まる）。Blockbench は 1 つなので、作業は 1 人ずつ。
- `create_project` のあとは作業先を確かめる。offscreen view は 4 つまで（既にある `look` を使い回す）。
- 絵は PNG の絶対パスで `create_texture` に渡す。書き出しは `export_model`（codec project、path、overwrite）。
