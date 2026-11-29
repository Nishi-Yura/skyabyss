# 天と淵のあいだ 進捗と碑

- 文書番号: 19
- 範囲: この Mod 専用の進捗（advancement）の木と、構造物に置く看板の代わりの石の碑（`skyabyss:tablet`）。
- 関連: [18](18_notices.md)（札・字幕）、[05](05_lore_npc_quest.md)（碑文の条件 `sign`）、[10](10_progression_multiplayer.md)

---

## 1. 方針

- 進捗は物語の道しるべ。本を開かなくても、今どこまで来たかが分かる。文は短く、先を明かさない。
- L を押すと、バニラの進捗画面の代わりに控え帳の「記し」のつまみが開く（`record/DeedPages`・`client/record/RecordClient`）。中身はこの Mod の進捗そのもので、分け方と並びは `data/skyabyss/deeds.json`。
- 先に起きる出来事（後の巨神の枝・高いレベルなど）は hidden にして、起きるまで出さない。
- 看板は置かない。文字は石の碑に刻み、見る・触れると画面の字幕に出す。

---

## 2. 進捗の木

データは `data/skyabyss/advancement/*.json`、文は `assets/skyabyss/lang/{ja_jp,en_us}.json` の `advancement.skyabyss.*`。データも背景の絵 `textures/gui/advancements/backgrounds/skyabyss.png` も直接直す（生成スクリプトはない）。物語の木は 59 個（転生の `rebirth_*` 5 個を含む）、実績は 9 個（2.x）。

| 枝 | 進捗（id。→ は親から子。H = hidden） |
| --- | --- |
| 根 | `root`（「天と淵のあいだ」。入った時点で付く。アイコンは天の鍵の欠片、背景は暗い石） |
| はじまりの島・都 | `root` → `island_job` 戦い方を選ぶ → `island_prints` 足あとを追う / `island_bandits` 峠を越える → `island_ferry` 海を渡る → `capital_tour` 都をめぐる → `lore_book` 伝承の書。`capital_tour` → `town_whale` 鯨見の町、`town_tide`・`town_storm`・`town_ember`（H） |
| 岩鯨 | `town_whale` → `bone_pit` 骨の坑（坑の頁 `lore:ch1/trail_iron`）→ `whale_trail` 鯨追いの支度（`signal:ch1_ready`）。`capital_tour` → `stone_whale_board` 岩鯨の背 → `tablet` 刻まれた言葉 / `stone_whale_trial` 最初の試練 → `stone_whale_heart`（H）→ `voyage` 巨神の旅 |
| 潮殻・雷翼・余燼 | 前の巨神の心臓 → `*_board`（背）→ `*_trial`（試練を一つ越える）→ `*_heart`（心臓を止める）。同じく前の心臓 → 寄り道の頁（`salt_vault` 沈んだ塩の蔵 / `scorched_watch` 焼けた見張り塔 / `dead_forge_pit` 消えた炉の坑）→ 支度（`tide_trail` / `storm_trail` / `ember_trail`。`signal:ch2_ready`〜`ch4_ready`）。どれも H |
| 鍵 | `ember_heart` → `sky_key` 天の鍵（H） |
| 名のある強敵 | `root` → `named_any` → 土地ごと `named_island`・`named_meadow`・`named_whale`・`named_tide`・`named_storm`・`named_ember`、六つ全部で `named_all` 六つの名（巨神の土地の四つと `named_all` は H） |
| 成長 | `root` → `skill` 最初の技 → `tree_sword` 剣の道 / `tree_bow` 弓の道。`root` → `level_5` → `level_10` → `level_20` → `level_30`（H）→ `level_40`（H）→ `level_50`（H）→ 転生 `rebirth_1` → `rebirth_5` → `rebirth_10` → `rebirth_20`、`rebirth_1` → `rebirth_flawless`（[31](31_freedom_and_rebirth.md)） |
| 鍛え | `root` → `forge` 共鳴の炉 → `forge_enhance` 一打ち → `forge_dismantle` 砕いて、残す |

- **章**（[05](05_lore_npc_quest.md) の 8 章、`story/Chapters`）: 文（description）の頭に章の名前を付けて、枝を章ごとに読めるようにする（「一章　岩鯨　岩の鯨の背に乗った。」、英語は「Ch. I Stone Whale: …」）。序章 = はじまりの島、一章 = 岩鯨、二章 = 潮殻、三章 = 雷翼、四章 = 余燼と `sky_key`。根・都・名のある強敵・成長・鍛えの枝は章に属さない。章の名前の表は `tools/lib/regroup_lore_chapters.py` の `CHAPTERS`。
- 枠: 通常は `task`。背・最初の試練・技の木・巨神の旅・支度・島を渡る・都めぐりなどは `goal`。心臓・天の鍵・高いレベル・巨神の土地の強敵は `challenge`。
- チャットには流さない（`announce_to_chat: false`）。画面の右上に札（トースト）だけ出す。
- 職は島の祠と職の間で選ぶ（43・48）。「職を選んだ」は `island_job`、「その木の最初の技」は `tree_*`。

### 2.1 条件

| 種類 | 使う所 |
| --- | --- |
| `minecraft:tick` | 根（物語・実績） |
| `minecraft:changed_dimension`（`to` が各背のディメンション） | 4 つの背に乗る |
| `minecraft:inventory_changed` | 伝承の書、共鳴の炉 |
| `skyabyss:beat`（`{"event": "<名前>"}`） | そのほか全部 |

`skyabyss:beat` は `advancement/BeatTrigger`（`SimpleCriterionTrigger`）。物語のコードからは `Beats.fire(player, "<名前>")` の一行で送る。名前の一覧は `advancement/Beats` の先頭の表。既存の呼び出しの中に自動で送る口を置いてあるので、個々のクエストやボスの処理には手を入れない。

| 名前 | 送る場所 |
| --- | --- |
| `signal:<合図>` | `Quests.signal`（`ch1_ready`、`titan_voyage`、`sky_key_assembled` など） |
| `talk:<役>` | `Quests.onTalk`（`skyabyss:storyteller`、`skyabyss:whale_chaser`） |
| `lore:<項目>` | `Lore.unlock`（記された頁すべて） |
| `place:camp / shelter / footprint / ribs` | `OpeningDirector.placeBeats`（序盤の場所が建っていて、その半径内に入った。今の進捗に、これを条件にするものは無い） |
| `job:chosen` | `JobChoice.choose` |
| `island:<段>` | `IslandTrail`（`prints` / `bandits` / `shrine` / `ferry`） |
| `town:tour` / `town:visit:<土地>` | `TownTour` / `world/continent/TownVisits`（`whale` / `tide` / `storm` / `ember`） |
| `named:any` / `named:<土地>` | `world/continent/NamedFoes`（倒したときそばにいた人みな） |
| `trial:<巨神>` | `Quests.signal` が背中の試練の達成 `back_trial_cleared` を受けたとき、いる背の巨神で |
| `stopped:<巨神>` | `Progression.onTitanStopped`（その場にいる参加者） |
| `level:<n>` | `Growth.celebrate`（飛び越えた分も一つずつ） |
| `rebirth:<n>` / `rebirth:flawless` | `rebirth/Rebirth` |
| `skill:learned`、`skill:tree:<木>` | `SkillManager.learn` |
| `forge:enhance / dismantle / reforge` | `ResonanceForgeMenu` |
| `tablet:read` | `Tablets.read`（碑を読んだ） |

新しい区切りを足すときは、進捗のデータ（json）を一つ足し、必要なら `Beats.fire` を一行呼ぶ。

### 2.2 札の重なり

進捗の札、18 の知らせの札（`NoticeToast`）、クエストの札、伝承の札は、すべてバニラの `ToastComponent`（右上の同じ列）に並ぶ。列が一つなので重ならない。同時に出た札は順番に積まれる（最大 5 枚が見え、残りは待つ）。字幕・上の帯・画面中央は別の場所なので、進捗の札とは重ならない。ただし、心臓を倒した瞬間は「獲得」「進展」「伝承」「進捗」が続くので、札の列がしばらく埋まる。

---

### 2.x 進捗・実績のつまみと報酬

- 画面の名は「控え帳（記し）」（バニラの `gui.advancements` を `assets/minecraft/lang` で上書き）。mod のつまみは二つ: 物語の進捗（根 `skyabyss:root`）と **実績**（根 `skyabyss:achievement/root`）。
- 実績: はじめての買い物（店）・取引成立（取引所）・頼まれごと（クエストを終える）・言伝ての板・都の顔なじみ（町のクエスト）・旗の下に（ギルド）・鍛え直し（師範）・置いてきたもの（墓）。合図は `skyabyss:beat` の `shop:buy`・`trade:done`・`quest:done`・`quest:board`・`quest:town`・`guild:join`・`facility:respec`・`grave:open`。
- **報酬**: 進捗と実績は鐘銭を渡す（既定 task 3・goal 10・challenge 25、`named_all` は 50。実績は 3〜10。`root` と `rebirth_*` は渡さない）。進捗の `rewards.function`（`data/skyabyss/function/reward/coins_<n>.mcfunction`）で渡し、説明の終わりに「報酬: 鐘銭 n」と書く。

## 3. 碑（`skyabyss:tablet`）

- ブロック: `tablet`（`tablet/TabletBlock`、持ち主のエンティティ `TabletBlockEntity` が文のキーを持つ）。壊せない（構造物の一部）、当たり判定なし（看板と同じ）、明るさ 5。壁掛け（`standing=false`、`facing` = 文の向き。板が反対側の壁にぴったり付く）と、台つきで立てる形（`standing=true`）がある。
- 見た目: 青みの暗い石に、読めない古い印がかすかに青緑に光る。ときどき光の粒（`END_ROD`）が昇る。
- 読み方: **右クリック**か、**4.5 ブロック以内で目を向ける**（0.25 秒ごとに見回す）と、刻まれた文が画面下中央の字幕（NARRATE、[18](18_notices.md)）に行ごとに出る。同じ碑は 30 秒たつまで読み直さない。読むと伝承の条件 `sign`（05）と進捗 `tablet:read` が進む。
- 文: lang の `sign.skyabyss.<名前>.1〜4`（空の行は飛ばす）。
- 置き方: キット（`BuildKit` など）の `wallSign` と、立てる碑の `standingSign` / `standingTablet`（今の呼び出しは `titan/dungeon/BossGates` の心臓の門の碑）。序盤の石板は blueprint `opening/slab.json`（`tools/rough/opening_sites.py` の `slab`）に碑を入れ、`RibBuilder` が文を刻む。
- 置いてある所: 背は外形だけなので背の上には置かない。序盤の骨の石板 1、骨の坑 2（坑口 `sign.skyabyss.ch1_bone_pit`・冷えの戸の奥 `sign.skyabyss.ch1_cold_door`。部品の碑に `BonePit.finish` が刻む）。順路のレイドの部屋は、入口の間の西の壁に碑を一つ置く（`trial/raid/RaidLore`。[29](29_trial_pool.md) の 5）。順路の入口は [32](32_titan_raid_route.md) の 2.2。
- `dev/StructureDump` は碑を看板と同じ欄（`signs`）に 4 行のキーで書く（`tools/structure` の `## signs` で見える）。

### 3.1 自己テスト

| 段 | 見ること |
| --- | --- |
| `opening`（`SiteSelfTest`） | 骨の石板に碑があり、`lore_bone_slab` の文が刻まれている |
| `lore` | 碑文のキーが全部、伝承の `sign` の条件と対応する |
