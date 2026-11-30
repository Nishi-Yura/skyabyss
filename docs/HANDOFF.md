# 引き継ぎ

今の作業の状態と、防具・武器の模型の作り方だけを書く。古い記録は `docs/history/`（11/18〜12/01 の本文は `handoff_2026-11-18_to_12-01.md`、11/30 夜の見直しの中身は `gear_review_2026-11-30_night.md`）。

## 今

- 1.1.6 は 11/29 に main へ出した（PR #26）。今は `m1-sky-pass` で防具・武器の見た目を磨いている。次のリリース（1.1.7 の PR）を出すかはユーザーが決める。
- 防具 37 組・武器は全部 Blockbench で作り直し済み（武器は look5 218・polished 7）。11/30 夜に防具 18 組と武器 6 品に飾りを足し、12/01 にゲームで確かめた（`docs/review/armor_1201_ingame/<組>.png`、`docs/review/gear_1130_offline/weapons6_*.png`）。
- 12/01 に書類を全部整理し、判断待ち 93 件をユーザーの答え（帳面 https://claude.ai/artifact/HSH33NUQim9TXBs55zPW45 、db `answers`）どおりに反映した。コードも決まりに合わせた（耐久・修理素材の片づけ、装飾を落とさない、技の枠 4、岩鯨の心臓の死の音、バニラの敵、紙の UI のパック B）。担当ごとの記録は side-session-notes の doc_cleanup_*.md。
- 12/02 の判断 7 件（帳面 https://claude.ai/artifact/VxvGnw2arxeCi2o94CcoSQ 、全部 a）を反映: 余燼の段階 3 は心臓の間でふだんの冷えを止め残り火は倍率なし（+4/秒）、三つの心臓の倒れる音を被弾の音に、天職の名残を消去、同梱パック C を削除、35 に市の三人と塔守、12 の手ごたえの表を自己テストの値に。11/30 にコミット済み。
- 12/02（コミットなし）: 武器 6 品はユーザーが全部よいと判断。部位がやや無地だった防具 7 組に Blockbench で飾りを足し、ゲームで撮った（fix src `docs/review/armor_look5/<組>_1202_fix_src.bbmodel`、台本 `tools/shots/armor_parts_1202.txt`、前後の絵 `docs/review/armor_1202_ingame/<組>.png`）: 深淵潜りの靴の前・鐘守の脚と靴の後ろ・霧歩きの脚の前・塔の鱗の脚・要塞の脚・吊られ人の脚・羊毛の靴の後ろ。
- 防具 7 組の飾りはユーザーが「これでよい」と判断（12/02）。
- 11/30（コミットなし）: 二〜四章のメインを土地の中で完結する形に作り直した（設計 `docs/design/42` の 2 章、生成 `python -X utf8 -I tools/gen/story/gen_land_mains.py`）。新しいメイン 10 本（渡し場の灯・網干し小屋・澪の野営・風待の里・峰の番小屋・旋風の野営・灰炉の村・鉄の野営・灰像の坑道・灰を返す）、サブ 2 本をメインへ、炉跡の報告は坑の口の職人へ、噂の段は土地の町に着けば済む、天の鍵はどちらか一人。イサナは三章の噂を越えたら風待へ。名のある場所と町の人への標を土地の頼みにも出す（`RegionErrandSpots`）。章のクエストの経験値の総量は変えず、足した分を同じ章のメインの報酬から引いた。自己テスト 23 段（lang・npc・story・ch2〜ch4 ground・ch4 flow・xp table・xp budget・isana post ほか）は通った。ゲームの中で三つの町の会話・頼みの一覧・行き先の標を撮って確かめた（台本 `tools/shots/land_mains.txt`、`SKYABYSS_OPENING_SITES=1` で流す。一覧 `docs/review/land_mains_1130/sheet.png`）。跡地・背まで通しての試遊はまだ。
- 1.1.7 は 11/30 に main へ出した。速い確認すべて OK、自己テスト全段 245 通過（キーの数の確認だけ技の枠 4 に合わせて直した）、本番の形の確認（`skyabyss_prod`。1.1.1 の世界の作り直し・マルチ・一人遊び）も通った。次のリリースはユーザーが決める。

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
