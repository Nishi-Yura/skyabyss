# 敵・NPC の箱の作り直し 手順 1（並列・Blockbench なし）の指示書

12/02 ユーザーの決定: まず全員の**ラフ**を Blockbench を使わずに設計ファイルで作る（並列）。作り込みは手順 2 の Blockbench で行うので、ここで決めるのは骨に合った大きな形・構え・何の生き物か・色の割り振り・光る所。細部を磨きすぎない。そのあと主セッションが 1 体ずつ Blockbench で清書・手直しして取り込む。最後に全員を並べて確かめる。
組の一覧は `docs/review/mob_rebuild/phase1_groups.txt`（`python -I tools/models/mob/phase1_groups.py` が書く）。

## やること（担当の 1 体ごと）

1. **調べる**（大きな書類は丸ごと読まない。`Grep` で名前を探し、`Read` は offset/limit）
   - 何者か: `docs/design/*.md` を名前で Grep（多くは 44・13・15・46・55）。動き（技の名前）も見る。
   - 骨: `src/main/resources/assets/skyabyss/geo/entity/<名前>_lowpoly.geo.json` の骨の名前・支点・親。**骨の名前・支点・親は変えない**（今のアニメがそのまま動くように）。その名前の geo が無いときは、`src/main/java` と `geo/` で名前を Grep して、どの geo・どの描き方で使われているかを確かめ、報告に書く（分からなければ作らずに報告だけでよい）。**手に持つ武器**（持ち主の模型の手の骨 socket_main などに付く物。例 coral_spear・captain_pike・shore_harpoon）は作らず、どの模型に付くかを報告するだけにする（持ち主の担当が組み込む）。アニメは `src/main/resources/assets/skyabyss/animations/` で名前を Grep し、どの骨が動くかを見る。
   - **参照**: `docs/review/mob_rebuild_plan.md` の「## 1. 参照の調べ」（9〜60 行）の決まり 1〜13 を読み、参照の絵 `docs/review/mob_rebuild/refs_wynncraft_beasts.jpg`・`refs_sketchfab_grid.jpg`・`refs_wynncraft_grid.jpg` を見る。合格の目安は承認済みの `docs/review/mob_rebuild/lizard_v5_ingame_1202.png`（設計 `crystal_lizard_v5.py`）。
   - 今の色: `src/main/resources/assets/skyabyss/textures/lowpoly/<名前>.png`（色合いの手がかり。形はまねなくてよい）。
2. **設計ファイルを書く**: `tools/models/mob/<名前>_final.py`
   - 書き方の手本: `tools/models/mob/sand_burrower_final.py`（獣）・`bandit_final.py`（人型の敵）・`npc_artisan_final.py`（NPC）・`bone_footman_final.py`・`tide_crab_v2.py`（斜めの脚の置き方）。道具は `mobkit.py`（`Box`・`mirror`・`build`・`seg`。`seg(名前, 骨, 始点, 終点, 高さ, 幅, 素材)` は斜めの角材を端から端へ置く。脚・腕・角・尾の節はこれを使い、回す角度を手で探さない）。説明は `tools/README.md` の 47〜51 行あたり（「設計 `<名前>_rough.py`」で始まる段落）。
   - 先頭の文書文字列に、何者か・形・色・光る所を 3〜6 行で書く（手本と同じ書き方）。
   - 出力: `python -I tools/models/mob/<名前>_final.py tools/sources/mob_box_wip/<名前>` で `<名前>_F.geo.json`・`<名前>_F.png`・`<名前>_glow.png`。
3. **下見して直す**（ゲームも Blockbench も使わない）
   - `python -I tools/models/mob/geo_preview.py tools/sources/mob_box_wip/<名前>/<名前>_F.geo.json tools/sources/mob_box_wip/<名前>/<名前>_F.png docs/review/mob_rebuild/phase1/<名前>.png --title "<日本語名>（<名前>）" --scale 8`
   - 絵を見て **2〜3 周**直す。毎周、参照の絵と自分の下見を見比べ、下の「出来の基準」と参照の決まりを照らす。隙間・浮いた部品・中が見える所・左右の片側だけの飾りがないかも見る。

## 出来の基準（ユーザーがこれまでに決めたこと）

- 1 体に 1 つの自信のある形。色違いで済ませない。同じ土地の他の敵・兄弟の敵と形がはっきり違うこと（遠目の影で区別できる）。
- 形が先: 何の生き物・何の人かを一目で分かる大きな形を決め、細部はそのあと。箱を体に貼り並べただけにしない。
- 水密: 部品は親に少し沈めてつなぐ。中が見える隙間を作らない。関節に玉を足さない。
- 飾り（宝石・模様・光）は表と裏・左右の両方に置く（片側だけにしない）。
- 光る所は 1 か所程度。物語から場所を選ぶ（いつも目、いつも胸にしない）。光 ≠ 派手。
- 模様は乱数で埋めず `art`（面に 1 字 = 1 画素）と `tiles` で描く。縁の明るい線・影の線で形を読ませる。
- 強い敵（名のある強敵・ボス・主）ほど形を大胆に: 大きな頭・厚い板・浮く部品・左右非対称を 2 つ以上。
- NPC: 体の比率はプレイヤーと同じ。頭・帽子・髪・服の形・背負い物・手の道具で一人ずつ違う形にする。覆う兜でなければ顔を描く。
- 箱の数より読みやすさ。画素の細かさは 1 単位 = 2 画素（`build(..., ppu=2, ...)`。蜥蜴 v5 と同じ）。
- ppu 2 では art が引き伸ばされない。1 字 = 1 単位で描いた絵は `mobkit.dbl(lines)` で 2 倍にして渡す。
- 構えは水平な台・まっすぐな柱にしない（参照の決まり 10）。脚は節ごとに角度を変え、櫛のように平行に並べない。爪・歯・唇の縁は明るく大きく。

## NPC の組のとき（npc01〜18）

- 手本は承認済みの `tools/models/mob/npc_artisan_final.py`（旅の職人）。ゲーム内の絵は `docs/review/mob_rebuild/anim_artisan_1202.png`。語り部 `storyteller_final.py`（下見 `phase1/storyteller.png`）は NPC の手本の形。
- 体の比率はプレイヤーと同じ（頭 8・胴 12・腕と脚 12 単位の割り）。骨は各自の `geo/entity/npc_<名前>_lowpoly.geo.json` のまま。
- 一人ずつ影で見分けられること: 頭（帽子・頭巾・髪型・兜）、服の形（長衣・前掛け・外套・半纏）、背負い物、手の道具のうち 2 つ以上を、その人の仕事・土地から決める。色違いだけにしない。同じ組の 4 人を並べて見比べる。
- 顔は描く（覆う兜・面のときを除く）。年齢・性格が分かる目・眉・口・髭。
- 何者か・どこにいるかは `docs/design/05_lore_npc_quest.md`・`07_npc_quest.md`・`45_town_building.md` と `src/main/resources/data/skyabyss/dialogue/` を名前で Grep。
- 光る所は無くてよい（持ち物の灯など、物語にあるときだけ）。

## してはいけないこと（ほかのエージェントと同時に動くため）

- Blockbench（MCP）を使わない。取り込み（`mob_install.py`）をしない。
- `src/main/resources/` の中・`tools/models/mob/box_models.txt`・`mobkit.py`・`geo_preview.py`・他の人の `*_final.py` を変えない。共通の道具に足りない所があれば、自分の設計ファイルの中で補う（足りない点は報告に書く）。
- 一時ファイルは共有の scratchpad に直接置かず、`<scratchpad>/<組の名前>/` の中に置く（他の組と上書きし合わないように）。
- git の操作（add・commit・checkout・stash）をしない。
- 会話を短く保つ: 長い出力は `tail` で絞る。絵は自分の下見だけを見る。

## 報告（最後の返事）

1 体ごとに 1〜2 行: 何にしたか（形の一言）・下見の絵の場所・気になる点（骨と形が合わない、アニメで外れそう など）。全体で 15 行以内。
