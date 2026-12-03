# 引き継ぎ

今の作業の状態と、防具・武器の模型の作り方だけを書く。古い記録は `docs/history/`（11/18〜12/01 の本文は `handoff_2026-11-18_to_12-01.md`、11/30 夜の見直しの中身は `gear_review_2026-11-30_night.md`）。

## 今
- 12/03 敵・NPC の箱化（mob_rebuild_plan の手順 1〜6）は完了。心臓 heart_p ×9・watcher は旧メッシュのまま、prop_* は対象外。ゲーム内の確かめも済み（台本 `tools/shots/mob_verify_*.txt`、一覧 `docs/review/mob_rebuild/verify_*_1203.png`）。
- 12/03 鞍の高さ（`MountLook` の seat）を箱の鞍に合わせ、馬車の後ろの腰掛けを戻して `CARRIAGE_SEATS` を合わせた。乗り物の自己テストは PASSED。
- 残り: heart_warden の闇の中の輪郭だけの姿は絵に出ない（未調査）。乗り手の座りは防具立てでの確認だけ。
- 1.1.7 は 11/30 に main へ出した。次のリリースはユーザーの指示待ち。
- 12/03 夜 王 5 人（ash・bone・salt・shadow・storm）を STYLE.md（ユーザー添付 `C:\Users\nisimoto\.claude\uploads\48f7f405-bfcb-4848-b638-b3842e1e192c\e896827d-STYLE.md`、本体 1 塊＋浮遊最大 2 組＋核・24 色以内・手順 2〜6 を飛ばさない）で作り直し中。ユーザー指示: STYLE.md 優先、参照の水準へ、かくかくを避け Blockbench で大幅に手直し。
  - 骨の王（12/03 夜、ユーザーが案 B 背骨の蛇王 + 配色 1 骨と煤を選択。**1 回目を実機へ取り込み済み・未コミット**）: 226 箱・22 色・256×256。台座の渦 + S 字の背骨 + 肋の檻 + 獣の頭蓋（目が不揃い・右の角は折れ）+ 背の肋の扇（浮遊 1 = sw_rib0〜9、支点を扇の中心 `FAN` へ移し親を chest に） + 浮く骨の手（浮遊 2 = arm・fore）+ 胸の灯（核）。leg_l/r は箱なし。作り方: `tools/models/mob/kb_layout.py`（箱の出発点・MATS）→ `kb_rebuild.py import-geo`（箱 1 つ = 骨名 `<素材>_<名>@<骨>` の geo）→ Blockbench に bedrock プロジェクト（create_project format=bedrock）→ from_geo_json → modify_cube → export_model(project) = `docs/review/mob_rebuild/kb_work/kb1.bbmodel` → `kb_rebuild.py build kb1.bbmodel kb_work` → `kb_rebuild.py install kb_work kb1.bbmodel`（mob_install は支点が違うと止めるので使わない）。ash と違い bedrock 形式なので Blockbench の画面は geo と同じ向き（箱の x は反転して入る。modify_cube の左右は鏡）。幾何: geo の rz は + で上端が +X（vrod はこれで合わせた）。待機は 3 秒継ぎ目なしに書き直し済み（`anim_time*120/240/360` だけ）。ほかのアニメ（攻撃・死亡など）の sw_rib は支点が変わったので未確認。実機 `docs/review/mob_rebuild/king_bone_v2_1203.png`・`king_bone_idle_1203.png`（台本 `tools/shots/mob_box_king_bone_v2.txt`）。12/03 夜 2 回目: 手描きの模様と擦れ（`tools/models/mob/kb_decor.py`: 布の縫いと裾の裂け・椎骨の割れ・頭蓋の縫合線と赤い割れ目・手の継ぎ目・扇の骨の溝・台の放射の溝。`kb_rebuild.make` が通す。21 色）を足して再取り込み済み。実機 `king_bone_v3_1203.png`。12/03 夜 3 回目（Opus の見直し）: 扇の根元を半径 10 へ離して頭の周りに暗い間を作り、長短を交互・4 節の先細りに、扇の先の光を外した（光は顔と核だけ）。前の布を外して背骨の S 字を前から見せ、背の布だけ残した。手の上の欠片を浮く前腕の 2 本の骨と肘に替え、掌を薄く、鼻の穴を 2 つの細い穴に、下あごを大きく開けた。扇の骨は節ごとの明暗で縞に見えたので grad を弱めた素材（色は同じ）。新しい正本 `kb_work/kb2.bbmodel`（kb_layout を直して import-geo → Blockbench の新しいプロジェクトへ読み込み・確認 → 書き出し。228 箱・21 色）。アニメ: `tools/models/mob/kb_anim.py` が全アニメの sw_rib0〜9 を扇の動きに書き直す（溜め = 開いて持ち上がる、打つ = 前へ振り下ろす、段 = 波、死 = 外へ崩れ落ちる、待機・歩き = 継ぎ目なしの揺れ）。実機 `docs/review/mob_rebuild/king_bone_anim_1203.png`（台本 `tools/shots/mob_box_king_bone_anim.txt`、`bossdo slam`・`strike_slam`・`phase`・kill。`SHOTS FAILED` は kill の対象なしだけで無害。カメラが近くて足元が切れる）。12/03 夜 4 回目（9 点への 3 案）: 扇の 6 番を折り（折れ口のささくれ 2 本、先の欠片は離れて浮く）、2 番を途中で内へ曲げて左右対称を崩した。核を背骨の前・肋の前の開きへ移し（上では下あごに隠れた）、骨の枠だけの透ける殻 `cs_shell`（pat clear、縁の線は kb_decor.shell）で包み、灯は 45° 回した（Blockbench で）。描画は cutout なので本当の半透明ではなく「枠だけの殻」。台座の板の渦をやめ、背骨の尾が暗い芯に 1 周半巻いて先細りで地へ降りる形に。正本 `kb_work/kb5.bbmodel`（253 箱・21 色）。実機 `docs/review/mob_rebuild/king_bone_anim2_1203.png`（静止・胸の寄り・痛み・溜め・打ち・段・死）。12/03 夜 アニメの最終確認: 歩き（1.5 秒）の式が 1.8 秒・6 秒周期で継ぎ目が出ていたので 1.5 秒の倍数に直した（待機 3 秒は継ぎ目なしを式で確認済み）。歩きは `data merge entity ... {NoAI:0b}` で実機に流して確認（台本 `tools/shots/mob_box_king_bone_final.txt`、一覧 `king_bone_anim_final_1203.png`）。攻撃（0.5 秒）は `kb_anim.attack_body` で書き直した: 浮く右手を後ろ上へ引いて溜め、前へ突き出して爪を握る（arm_r の回し＋位置）、胸と頭はひねり、左手を添え、扇は開いてから前へ振る。王の攻撃は `skyabyss dev anim ... attack` では流れない（action の操作。王は振りの合図 swinging で流す）ので、台本 `tools/shots/mob_box_king_bone_attack.txt`（撮る人を survival＋耐性にして王の NoAI を外し、殴らせて 3 tick ごとに撮る）で確認。**骨の王はユーザーの指示で仕上げ（12/03）**。ユーザー指示（12/03）: 次の王からは、アニメは形・絵が仕上がったあとの最後にまとめてやる。採点 8/10（参照: 5 作品の 1・3・5）。AI っぽい所（悪い順）: 尾の骨の明暗の交互が細かく散らかる・扇が多くて頭の周りが忙しい・顔の正面がまだ漫画的。12/03 夜 最後の直し（ユーザー指示）: 尾は骨色を基本に 4 つおきだけ暗い節（椎骨の割れの絵も尾には付けない）、扇は 8 本（`kb_layout.FAN_ANG` = -77+22i、sw_rib0〜7。8・9 は箱なし、`kb_anim.sgn` もこれを読む）で長短を大きく・折れ = 4 番・曲がり = 1 番、暗い根元の節には明るい欠けを置かない。顔は四角い目の穴をやめ、片目 = 傾いた縦の裂け目（下に灯）、もう片目 = 小さな穴、鼻 = 片寄った細い裂け目 1 本、歯は上 2・下 3 の不揃い。正本 `kb_work/kb7.bbmodel`（239 箱）。実機 c0〜c2 `docs/review/mob_rebuild/king_bone_v4_1203.png`（台本 `tools/shots/mob_box_king_bone_v3.txt`）。採点 8.5/10。
- 12/02〜12/03 の詳しい記録は `docs/history/handoff_now_2026-12-02_to_03.md`。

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
