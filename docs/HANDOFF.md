# 引き継ぎ

今の作業の状態と、防具・武器の模型の作り方だけを書く。古い記録は `docs/history/`（11/18〜12/01 の本文は `handoff_2026-11-18_to_12-01.md`、11/30 夜の見直しの中身は `gear_review_2026-11-30_night.md`）。

## 今
- 12/23 ペットと音の作り直し（コミット済み。CurseForge の test の jar は 08:14 に入れ替え済み、前の jar は `build/old_jar/`）:
  - ペット 11 体の形と塗りを作り直し（`tools/models/mob/pets.py`）、見た目ごとの特性（`mount/MountTraits`、38 の 2）と声・足音を足した。自己テスト `mount` 合格。絵は `docs/review/pets_1223/`（`before.png`・`after.png`・`ride.png`・`traits.png`）。
  - 効果音: 電気・光・月・影・時などを蜂の巣や山羊の鈴で代えていたのをやめ、`tools/gen/lumina/fx.py` で作った。敵の予兆が全員同じ風の音だったのを、属性・材質・声で分けた。検めは `check_se.py`。
  - BGM: よくある和音の回しを使っていた曲を書き直した（49 の 2。検めは `tools/gen/music/cliche.py`）。都の曲はそのまま。
  - 残り: 耳での確かめはユーザー待ち。聞き比べの頁は `build/sound_1223/index.html`、曲をまるごと聞くのは `loops.html`（git に入らない。`gradlew clean` で消える）。元の音の 14 半音より下げて使っている層が 74 あり（巨神・空の声、下げの上限 18）、耳で確かめる候補。
- 12/23 敵の模型の総点検: 220 体を見て、直す所の表は `docs/review/foe_audit_1223.md`（全部済み）。作り直し 28 体（深淵の 9 種 × 3 段と見る者）、変な部品の作り直し 12 体（煤の番・余燼もぐら・雷羊・影の脚長・骨の衛兵の盾・灯喰いなど）、段 1・2 に形の違いを足したのが 17 体、付け根の沈め方や余分な部品の整理が 17 体、塗りだけ 80 体、変えていないのが 66 体（心臓 12・巨神 4 を含む）。
  - 見比べ `docs/review/foe_1223_before_after.png`、ゲーム内 `docs/review/foe_1223_ingame_*.jpg`。道具と流し方は `tools/README.md` の「敵の総点検と直し（12/23）」。検査 `mesh_audit` は 10 件 → 0 件、動きのがくつき 3 → 0 本。Java は 1 行だけ（心臓の番の鍵が闇で見えていたのを `WardenRenderer` で直した）。
  - 形の土台はスクリプトで作り、Blockbench では一部の頂点・部品を手で直した。次はユーザーの見た目の返事待ち。
- 12/22 夜 地形の残り・クエスト・UI・HP の帯・全ダンジョンの見直し:
  - 地形: 見どころの情景と野の自然物（`scenes.py`・`wild.py` ほか、`tools/README.md` の「見どころの情景と小さな自然物」）。`ContinentRegen.VERSION` 21。
  - ダンジョン: 36 層を全部建て直し（55 の 5.1）。確かめは `dungeon_check.py`（直す所 0）と `tools/audit/check_reach.py`（0 件）。部屋を直したら `build_dungeons.py <id>`・`build_mini_dungeons.py`、入口の部品が変わったら `restamp.py`。
  - クエスト: 一〜四章の五つの場所に、その場所だけの行い（`quest/PlaceDeeds`、42 の 2）。
  - UI: 目盛り・送り棒・小さな札・文の後ろの幕を `PlaceSkin` にそろえた（56 の 2.1）。敵の帯は離れても読める（56 の 5）。
  - 確かめ: 自己テスト全段 440 を通し、落ちた段は直して流し直しで合格。`quick_check` 全部 OK。絵は `docs/review/overnight_1222/`。次は人が通しで遊ぶ試遊（ダンジョンの手ごたえ・新しい行い）。
- 12/22 夕 斜面の段のそろいを全土で崩した（`tools/gen/world/authored/ledges.py` を `polish.py` の最後に。コミット済み、`ContinentRegen.VERSION` 20）。前後は `docs/review/slope_all_1222.jpg`。建築の監査（`SiteAudit`）は、読み込んでいない区画を必ず「陸でない」と見ていた不具合を直した（部品の試し建てが湖や集落に重ならない）。地形に関わる段は合格、全段は流していない。見つけたまま残っているもの（`docs/review/terrain_check_1222.jpg`）: 嵐の (-1034, 253) の崖に残る海底の砂と水、海面より高すぎる渡し場 約 12 か所と内陸の難破船・釣り小屋、名所のまわりの丸い平地 35 か所、行き先の少ない所、洞・坑道・深いダンジョンの入口と小集落の作り直し。
- 12/22 午後 試遊の前の確認（コミット済み）: 自己テスト全段 439 段・失敗 0（前に落ちた `site cave`・`frontier hamlets` も合格）、`quick_check` 全部 OK、大陸の版 18 → 19 の作り直し OK（`regen_check.txt`。都のカメラを直し、鯨見の北の門を足した）、本番の形（サーバー・一人遊び・新しい世界）でエラー 0、人のデータは 132 項目とも残る。自己テスト `mount` の区画の外し忘れを直した。`prod_check.txt` の世界の名前は `opening_…`（この名前でないと撮影では始まりの島を建てない）。遊び方の戦いの説明を新しい操作に直した。**次: ユーザーの試遊（`docs/review/playtest_1222.md`）→ 出た声を直す → 1.1.9**。
- 12/22 全土の見直し（コミット済み）: 地形の仕上げ `tools/gen/world/authored/polish.py`（起伏・境目の混ぜ・氷の原の縁・道の途切れ・町の縁。海と草木の色の境は `gen_continent.py`。流し方は `tools/README.md` の「全土の仕上げ」）、`ContinentRegen` 19 で既存の世界も作り直す。使わない絵・記録の掃除。別のワールドへ移ると連撃・回避・魔弾・雷のダッシュ・大事件が止まる不具合と、弾きのほうびの重複を直した。
- 12/22 模型と動きの見直し（コミット済み）: 雷の槌の先の石を外した。敵の技 147 本を直した（背中側への振り下ろし・一瞬の振り上げ・当たりの時刻とのずれ・輪の途切れ。`tools/gen/anim/swing_front.py` の `SPEC` が正本、比べは `docs/review/anim_1222/before_after.png`）。心臓 11 体に形を足した（`tools/models/mob/hearts_1222.py` → Blockbench で手直し。正本と点は `hearts_score_1215.md` の末尾、比べは `hearts_before_after_1222.png`）。
- 12/22 ゲーム内の確かめ（コミット済み）: 心臓 12 体は崩れなし（`docs/review/heart_pet_up/hearts_ingame_1222.png`）。直した敵 21 体と王・領主 8 体の技も前へ出ている（`docs/review/anim_1222/ingame.png`、台本 `tools/shots/look_1222.txt`・`look_1222b.txt`）。潮の番人（`shore_warden`）の銛が 12/04 から抜けていたので作って持たせた（`tools/models/mob/shwd_harpoon_1222.py` → Blockbench。受け口の支点は拳の中心へ移した）。
- 12/22 銛はゲーム内でも確かめた（`docs/review/anim_1222/shore_warden_ingame.png`）。自己テストは全段で 248 合格・2 段落ち（`site cave` の同じ区画に 2 体、`frontier hamlets` の hamlet_w_ne の住人）→ その 2 段だけの流し直しは合格。落ちた理由は未特定で、また出たら調べる。余燼の段 1 は手をつけていない。心臓の夜の光が無いのは 12/09 の声で消したもの（`LowPolyGeoRenderer.HEART_GLOW`）。
- 12/21 戦いの作り直し（47 の 1・1.1・1.2・2.1、コミット済み 350a9f7e5 とその次）: 崩し主役（ゲージ 0.12・致命 20%）・勢い・回避（C）・構えと弾き（右クリック）・`FightPace`（想定の人で前の 0.6 倍、主の体力 ×2.1/×1.84/×1.68）はできた。連撃と強攻撃もできた（近接の職の武器。連撃の間 = 攻撃の間 ×0.9 で毎秒の傷は前と同じ、長押しは間が明けてから。`WeaponStrikes.comboGap`・`heavyTicks`、`MoveKeysClient.attackKeys`）。台本 `tools/shots/combo_heavy.txt` で 3 段（0.7・0.85・1.45）と強攻撃（1.8）が当たり、帯が満ちて金に残るのを確かめた。全部の自己テスト 439 段: 落ちた 2 つを直した（心臓の人形の深淵は地形しだい、2 回流して通る）。12/22 構えの姿（`client/combat/GuardPose`、三人称 `WeaponArmPoses.guard`・一人称 `WeaponClient.guardShape`）と、サーバーが構えを受けなかったときの送り直し（弾きの間は開けない）、冒険でブロックを狙っても連撃・強攻撃が出るようにした。8 つの型の絵 `docs/review/guard_pose_1222.png`（台本 `tools/shots/guard_pose.txt`）。**まだ: ユーザーの試遊（手ざわり・ほかの人から見た構え）**。心臓はユーザーの選びで「攻撃の間を詰める」（`FightPace.TEMPO`）。間だけでは足りず、心臓の長さは前の 0.8 倍・体力 ×2.67 にした（`HIT_SCALE` を上げると 2.3 の公平の決まりが外れた）。
- 12/20〜21 音を全部作り直した（コミット済み 5738a4a0f・b83fadd43・05c3c6404）。効果音は lumina-sfx（`tools/README.md` の「lumina-sfx の効果音と BGM の敷き」）、BGM は `tools/gen/music/build_all.py`（聞き比べの書き出し `docs/review/music/` は作り直せるので git に入れない）。耳での確かめはユーザー待ち。
- 1.1.8 は 12/19 に main へ出した（PR #28）。00 の未決は空。
- 12/21 の見直しの直し: `check_generators` は読まない素材を写さず 8 分半 → 1 分半（`SKIP_DIRS`）。潮殻の巨神は掴んだ先の区画を保存し、再起動のあとも外せるように（`TideShellEntity` の `AheadChunks`）。自己テストの終わりの「forced chunk(s) left」は、runner の出現地点と 8 組（心臓の孤児・施設・物語・序盤の物語・巨神の子・雷翼と潮殻の心臓・心臓の演出・心臓の人形）の外し忘れだった（直した。組の終わりに「(unload)」の段、外すのは `SelfTestRunner.unforce`＝runner の出現地点の 5×5 は外さない。段ごとの増減は `changed forced chunks` の行に出る。12/21 の全部の流しは 430 段・失敗 0）。夜の曲が昼より 3 dB 小さいのは `night.py` の決め（`target_rms_db=-22`）なのでそのまま。ペットの絵の直しはゲーム内で見た（`docs/review/heart_pet_up/pets_paint_ingame_1221.png`。山猫の頬の房は遠目にまだ淡い）。自己テスト `tide raid` が揺れて落ちていたのは 2 つの不具合だった（直した。3 回続けて通過）: ①雷翼・余燼の背の建て直し・リセット（`resetGroup` → `TrialRoute.finish`）が、別の背で進む同じ組のレイドまで終わらせ、建てた部屋の箱をリセットした側の世界で消していた → `RaidRun.BUILT_IN` で部屋のある背を覚え、別の背からは触らない。②TR1 の持ち手の灯りは頭の高さが飾りでふさがると置かれなかった → 一つ上・足元の空気にも置く（`TidePearlRoom.moveLight`）。
- 残り: 心臓 12 体は 8〜8.5 点（`docs/review/heart_pet_up/hearts_score_1215.md`）、灰の鍛冶を基準に残すかは未決、人が通しで遊ぶ試遊（14 の既知の問題 2・3・13〜15）。
- 12/06〜12/21 の記録（心臓・ペット・灰の鍛冶・頼み・順路・1.1.8・音）は `docs/history/handoff_now_2026-12-06_to_21.md`（名前で Grep）。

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
