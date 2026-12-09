# 引き継ぎ

今の作業の状態と、防具・武器の模型の作り方だけを書く。古い記録は `docs/history/`（11/18〜12/01 の本文は `handoff_2026-11-18_to_12-01.md`、11/30 夜の見直しの中身は `gear_review_2026-11-30_night.md`）。

## 今
- 12/09 夜 ダンジョンの主 2 組目 9 体の専用の技の形 14 種を入れた（`AttackProps.BOSS_KINDS`。詳しくは `docs/review/boss_audit_1209.md` の「2 組目」）。ログで 14 種とも確かめ（`hermit_shell` は再走 `1209f` で 20 件）、共通の形の漏れ 0。二枚貝 `hermit_orb` は殻が後ろへ開いていたのを前へ開くよう Blockbench で直し、蝶番・筋を殻に付けた（`docs/review/hermit_orb_1209.png`。下地 `dungeon_props.py` の殻の角度の符号と筋も直した）。寄りの絵 `docs/review/dungeon_props_1209c.png`（1 種 1 枠）、遠い絵 `docs/review/dungeon_props_1209b.png`。形は 1 組目より弱かったので 14 種を作り直した（下地を台本で太く組み直し、1 種ずつ Blockbench で手直し）。未コミット。
- 12/09 ボスの棚卸し（`docs/review/boss_audit_1209.md`）。心臓の「核の光」`CoreGlowFx` を消し、心臓の光る層を 0.4 倍（`LowPolyGeoRenderer.HEART_GLOW`）、雷翼の閃光の白い画面を 0.3 へ。質素な 8 体の技のアニメに付いてくる動きを `tools/gen/anim/boss_body_moves.py` で足した。夜: 心臓 4 体の専用の技の形 8 種（台本 `heart_props.py` の下地に Blockbench で 3〜7 個の箱を直した 1 回目）を入れ、`AttackProps.heartKind` で心臓が出す共通の形と差し替えた（`docs/review/heart_props_1209.png`）。続けて終章・月のボス 9 体の専用の形 13 種（`boss_props.py` の下地 + Blockbench の手直し。`AttackProps.BOSS_KINDS`、`docs/review/boss_props_1209.png`）。ダンジョンの主 1 組目 5 体（炉負い・牛頭・坑頭・大百足・晶洞）の 10 種も入れた（`dungeon_props.py`、`BOSS_KINDS` は型の名前で引く、戦いのログで差し替えを確かめた）。残り: 2 組目 9 体（`docs/review/boss_audit_1209.md` の表の「まだ」）、終章・月の戦いの中での確かめ。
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
