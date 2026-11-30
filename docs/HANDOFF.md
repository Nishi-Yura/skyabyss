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
- 11/30 夜（コミットなし）: 旅の地図をどの縮尺でも 4 ブロックで 1 点の絵（`all_1024.png`）に。道の線と「道」の組を消した（8×8 区画と all_256 は `git rm` 済み、旧設定の印は `MapPrefs` が `layers_hidden` へ読み替え）。ゲームで撮って確認（`run/shots/map_dump/shots/map_blocks/`）。引いて動かしたときのちらつきは未確認。
- 11/30（コミットなし）: UI を A 鐘の譜面で清書して全画面へ広げた（doc 56 の 2.1 を書き直し）。板なし・上下の飾り罫（`Plate.ornament`、鐘・骨・碑）・鐘の形の釦・字と下線のつまみ・左の印の選んだ行・点線の区切り。店は行を選んで決めの釦で買う形に。動きは DESIGN.md 3.2 の表どおりに削った（題の滑り・段ごとの遅れ・待ちの揺れ・明滅・乗せると浮く・題の 2 倍）。ゲームで撮った一覧 `docs/review/ui_a_1130/all_1〜7.png`（台本 `tools/shots/ui_a_1130_{shop,map,all}.txt`）。ユーザーの確かめ待ち。
- 12/01（コミットなし）: A の残り（乗り物屋を選ぶ行 + 鐘の釦、SP と歌片の数を等倍）を直した。続けて 2 周目の 3 案を帳面 https://claude.ai/artifact/WFDRw5EX6kX3aA3YQ1x7xf に出した。最初の D・E・F は「もっといいの出せるはず」で描き直し、G 骨と鐘の祭具・H 鐘楼の木組み・I 淵の石碑に差し替えた（db `choices` の `ui_1201b`、参考 `docs/review/ui_rough_1201/DESIGN.md` の 5 章、絵 `tools/rough/ui_rough_1201c.py`）。さらに「見た目は場所で変えてよい・組み方が一番大事」の声で、組み方 3 案（α 帳場・β 三つの柱・γ 舞台と札、店・頼み・地図の 3 画面）に作り替えた（db `ui_1202`、DESIGN.md の 6 章、絵 `tools/rough/ui_rough_1202.py`）。それも「しっくりこない」で、世界を隠さない 3 案（W1 下の帯・W2 横の札・W3 小さな箱。背景は `tools/shots/ui_world_bg.txt` で撮った町の人の前の素の画面）に作り替えた（db `ui_1203`、DESIGN.md の 7 章、絵 `tools/rough/ui_rough_1203.py`）。ユーザーは W1 を好き（全画面ではない）。W1 の清書（会話と店を同じ下の箱に、本物の鍛冶場の中身、昼・浜・夜）と 43 画面の型分けを `docs/review/ui_w1/W1.md`・同じ帳面（db `ui_w1`）に出した。決め待ち: 読み物の組み方 B1/B2/B3・題の 2 倍・主の釦の銅・A をコミットしてよいか。その後「Arcadia は正直あまりよくない・W1 でなくてもよい」で、RPG 15 作から店と会話の 3 系統（O1 BotW 型・O2 エルデン型・O3 どう森型）を同じ帳面に出した（db `ui_o`、DESIGN.md の 8 章、絵 `tools/rough/ui_o.py`）。**ユーザーは O3（吹き出しと品の札）を選んだ**。添えの声「デザインはそれぞれ場所で変わるようにして」→ 組み方と部品の文法は共通、皮（色・材料・縁の飾り）だけ場所で替える（町 = 木組み、巨神の背 = 骨と鐘、深淵 = 石碑。DESIGN.md 6.3）。O3 を町・巨神の背・深淵の 3 か所 × 会話・店で清書し、同じ帳面に出した（仕様の下書き `docs/review/ui_o3/O3.md`、絵 `tools/rough/ui_o3.py`、背景の台本 `tools/shots/ui_place_bg.txt`、db `choices/ui_o3`）。OK 待ち。その後ユーザー:「O3 は店だから良いと思っただけ。ほかの UI は調査して変にならないように。これまでと同じデザインは良くない」「皮はもっと用意してよい」→ 店の皮を 12 種に（都・鯨見・汐守の港・風待・灰炉・四つの巨神の背・深淵・月・雲海。`tools/rough/ui_o3_skins.py`、db `choices/ui_o3b`）。店のつまみを耳の形に直した（押せる札に見えるように）。頼みの帳を 12 作から調べ直し 4 案（QA 人の札・QB 三段の帳・QC 地図と頼み・QD 留まる者の手帳）を帳面に出した（`docs/review/ui_quest/QUEST.md`、絵 `tools/rough/ui_quest.py`、db `choices/ui_quest`）。**頼みの帳は QC（地図と頼み）に決まった**。次: 残りの型（持ち物と預かり所・地図・技の木・選ぶ画面）を同じ手順で一つずつ（持ち物から）。次: OK のあとで Java（`DialogueScreen` と `ShopScreen` を同じ吹き出しの部品に。A をコミットしてよいか先に聞く）。ユーザーの選び待ち。 12/01: 持ち物の 4 案（IA 人物と装備の柱・IB 格子と姿・IC 帳と姿・ID 小さな箱、`docs/review/ui_inv/INV.md`、絵 `tools/rough/ui_inv.py`、db `choices/ui_inv`）を同じ帳面に出した。持ち物は ID（作業台なし、左の札に能力と鐘銭、右の札は R1 品と R5 技の切り替え）に決まった。地図は MC 地図と一覧（`docs/review/ui_map/MAP.md`、地図の絵は今の 4 ブロック = 1 画素のまま）に決まった。技の木は SB 星座（`docs/review/ui_skill/SKILL.md`）に決まった。選ぶ画面は PA 人物と札の列（`docs/review/ui_pick/PICK.md`）に決まった。6 つの型がそろった。次は Java（店 O3・頼み QC・持ち物 ID・地図 MC・技 SB・選ぶ PA。各型の .md の「決まり」を読む）。その前に A の作り（未コミット 30 余り）をコミットするか聞く。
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
