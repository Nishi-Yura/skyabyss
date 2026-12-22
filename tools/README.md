# tools/

素材を作るスクリプト。どれもリポジトリ直下で `python tools/<グループ>/<名前>.py` のように実行する。

## フォルダの地図

| フォルダ | 中身 |
|---|---|
| `gen/ch1` … `gen/ch5` | 章ごとの地上・部品・レシピ・文を書く生成スクリプト |
| `gen/abyss` | 深淵の層・敵・文 |
| `gen/items` | 武器・防具・装飾・ブロック・背の形の素材 |
| `gen/mobs` | モブ・NPC・肖像 |
| `gen/sound` | 効果音・声・字幕の生成 |
| `gen/story` | 物語・クエスト・台詞・進捗・伝承の文 |
| `gen/ui` | UI・アイコン・スキルの素材 |
| `gen/world` | 巨神 (背・心臓・ハート)・街・地形・旅の地図の素材 |
| `gen/shots` | 撮影用の台本 (`tools/shots/*.txt`) を書くスクリプト |
| ほかの `gen/<系統>` | 系統ごとの生成スクリプト (`pixel` は模型の下見と検査、`splat` は点の模型など) |
| `install/` | 生成物を `src/main/resources` に取り込むスクリプト (`install_*.py`) |
| `sheets/` | `docs/review` の比べシート・レビューページを作るスクリプト (テンプレート html を含む) |
| `audit/` | 検査 (`check_*.py`、`mesh_audit.py`、`check_text_fit.py` など) |
| `lib/` | ほかのスクリプトが `import` する共有の部品 (`mesh_close`、`whale_bin`、`weapon_display` など) |
| `misc/` | 単発の調査・プローブ |
| `dev/` | 開発用 (`rcon.py`、`mc_run.sh`、`quick_check.sh`、`world_template.sh`)。使い方は下の「開発の速い回し方」 |
| `shots/` | 撮影の台本 (`*.txt`) だけ。台本を書くスクリプトは `gen/shots/`、撮った絵を並べる台紙のスクリプトは `sheets/` に置く |
| `abyss/` `capital/` `rough/` `readme/` `structure/` `ui/` `trial_lang/` `sources/` | 既存の作業フォルダ (ラフ・都・構造の検査・入力の素材など) |
| `site/` | サイト用 (別作業) |
| `models/` | 武器・防具の模型の正本と道具 (`models/x32/`) |

フォルダの移動にともなう `sys.path` は、各スクリプトの先頭で他グループを足して解決する。
採用済みの素材を古い版で上書きしてしまう生成スクリプトは置かない (古い版は git の履歴に任せる)。
今の素材の元でも、流すと上書きするものは止めてある (`SKYABYSS_ALLOW_REGEN=1` を付けたときだけ動く。下の「止めてあるもの」)。

## ゲームを立ち上げる担当の決まり (並列で動かすとき)

マイクラをいくつ同時に立ち上げてもよい。ただし、ほかの担当のウィンドウに入力が入らないよう、次を守る。

- **OS のキー送り・マウス操作・ウィンドウのフォーカス操作は禁止** (PowerShell の SendKeys、AppActivate、SetForegroundWindow、nircmd など全部)。前面のウィンドウは誰のものか分からない
- **画面の確認は台本で撮る** (下の「台本で撮るスクショ」)。ゲームの中から撮るので、ウィンドウが裏にあっても撮れる。最小化だけはしない
- **建築の抜け・不具合はデータで確かめる** (下の「構造をデータで確かめる」)。試遊 (歩いて回る) での確認はしない
- **コマンドを打つときは** 台本の `cmd`、または専用サーバー (`./gradlew runServer`) の RCON か自己テスト。クライアントのチャット欄へ打ち込まない
- 専用サーバーを並べて立てるときは、worktree ごとに `run/server.properties` の `server-port` (と `rcon.port`) を別の番号にする (同じ番号だと起動時にポートを取れない)
- 終わったら java を残さない。台本は最後に自分でゲームを閉じる (止まっても `timeout` 秒で閉じる)

## 敵・NPC の箱の模型 (`tools/models/mob/`、12/01〜)

- abyss_*（12/03）: geo は `abyss_<id>_s{1,2,3}`（id は bone_flute など）。取り込みは `mob_batch.py inst <作業> abyss_<id>_s<n>` を 3 回。撮影は `mob_shots.py ... forms:<id>`（A 組は summon に `abyss_y` が要る。入れてある）。設計の見本は `abyss_bone_flute_final.py`。

- 設計 `<名前>_rough.py`（箱を geo の座標で 1 つずつ。骨は今の geo のまま）→ `mobkit.py` が UV・下塗り・置いた画素・発光マスクを書く → Blockbench で create_project(bedrock)・from_geo_json・create_texture（絵の絶対パス）で見て直す → `export_model`（codec bedrock）→ `python -I tools/models/mob/mob_install.py <書き出し.geo.json> <絵.png> <名前> [--textures a,b|名前:絵,...] [--glow <マスク>]`（書き出しの geo は `tools/sources/mob_box/<名前>.geo.json` に残す）。清書は `<名前>_final.py`（蜥蜴は 3 周目の `crystal_lizard_v3.py`）。模様は乱数で埋めず、`Box(art=…)`（面に 1 字 = 1 画素の絵）・`box.tiles`（小さな模様を面の幅に繰り返す）で描く。棘・結晶の房は素材 `pat: clear` の厚さ 0 の板に `art`。撮影 `tools/shots/mob_box_lizard.txt`（明るい床の昼と夜）。メッシュの json は `tools/sources/lowpoly_retired/` へ移り、箱で描かれる。済んだ名前は `box_models.txt`（古いメッシュの取り込み道具はそれを飛ばす）。撮影 `tools/shots/mob_box_trial.txt`。 箱の `rot` の X は + で +Z の端が上がる（背へ垂らす頭巾・尾は -）。台本の `camera` の y は足もと（目は +1.62）。手に持つ物はアニメの最大の構えで向きを確かめる（今の「射る」は腕を前へ 90° 上げるので、弓は休めで前後に寝かせる。`bandit_archer_final.py`）。

- 平らな世界に出ない主（12/03）: heart_warden は淵の心臓の間で灯りの中だけ描かれ、last_bellkeeper は島 1 の lord_spawn へ戻る。撮り方は `tools/shots/mob_verify_f.txt`（bellkeeper は観戦の姿だと片付けられるので、`gamemode creative` で闘技場に立つ。`mob_verify_g.txt`）。乗り物の座る高さは、防具立て（`ride` で乗せる。バニラの敵は mod が消す）で確かめる（`mob_verify_h.txt`）。
- 撮影と一覧（12/02〜）: `python -I tools/models/mob/mob_shots.py tools/shots/<台本>.txt <名前> ...` が 1 回の起動で何体も撮る台本を書く（昼の前・両脇・背・頭・技の途中・夜。寸法と技は中の `SPEC` に足す）→ `./gradlew runShots --no-daemon -Pscript=...` → `python -I tools/models/mob/mob_sheet.py <台本の名前> docs/review/mob_rebuild/<名前>_ingame_<日付>.png --prefix <名前>_ --title 題`。Blockbench での手直し（必ず挟む。12/02 ユーザー）: 書き出した geo を from_geo_json で読み、modify_cube（回す・動かす）・paint_with_brush（筆）で直す。面の絵の場所は `python -I tools/models/mob/geo_faces.py <geo> [骨]`、筆を入れた絵は export_model（codec project）の .bbmodel から `python -I tools/models/mob/bb_texture.py <bbmodel> <png>` で取り出して mob_install.py へ。Blockbench は一つなので、二つのセッションで同時に使わない。骸の兵（歩兵・弓兵・旗手）の共通の骨の体は `bone_kit.py`（旗手は `s=1.15`）。透ける板（`pat: clear`）は Blockbench の画面では奥の箱が透けて見えることがあるが、ゲームでは正しい。
- 前の向きは敵ごとに確かめる: アニメの X の + は、下向きの腕を +Z へ、上の端を -Z へ倒す。技で腕が後ろへ上がったら前は +Z（骨棘の射手。設計は前 -Z で書き `rib_archer_final.py` の `zflip` で返す）。前のメッシュ `tools/sources/lowpoly_retired/<名前>.json` の頭の頂点の z でも分かる。上下の面（`up`・`down`）の絵の列は左右が逆に出ることがあるので Blockbench で見て返す（骨鳥の翼）。持ち物が別のメッシュ（GearLayer）の敵は、箱の受け口の骨に作って描き手の行を消し、メッシュは退避する（骨棘の射手の弓）。
- Blockbench の手直し（ユーザーの指示 12/02「blockbenchでちゃんと手直しを挟んで」）: 読み込んだあと modify_cube（箱を動かす・回す）と paint_with_brush（画素）で必ず直してから書き出す。読み込むと箱の名前は骨の名前になるので、相手は find_elements_by_criteria（parent_group）の骨ごとの順番、筆の座標は `python -I tools/models/mob/mob_uv.py <設計.py> <geo> <箱の名前> ...`（面の四角と骨の何番目か）で引く。書き出しは codec bedrock の geo と codec project の `tools/sources/mob_box/<名前>.bbmodel` の両方 → `python -I tools/models/mob/bb_texture.py <名前>.bbmodel <名前>.png` で筆を入れた絵を取り出して mob_install に渡す（発光のマスクは設計ファイルのものを `<名前>_glow.png` として同じ所へ）。
- 筆の確かめ（12/02）: paint_with_brush のあとは bb_texture で取り出した絵を設計の絵と画素で比べる（cave_jelly の 64×64 で 1 行下へずれた）。直した点は設計ファイルへ書き戻し、書き戻した絵を Blockbench へ読み直して見え方を確かめてから書き出す。箱の一致は `python -I tools/models/mob/geo_same.py <書き出し.geo.json> <設計の出力.geo.json>`（最後の行が OK）。Blockbench の回しは geo の X・Y の符号が逆（Z は同じ）、x の座標も逆。
- 何体も続けて回す（12/02）: `python -I tools/models/mob/mob_batch.py pv <作業フォルダ> <出力.png> <倍率> <名前> ...`（設計を組み立て、下見を縦に並べて 1 枚）・`... inst <作業フォルダ> <名前> [mob_install の引数]`（書き出しを geo_same・画素の差 0 で確かめて取り込む）。古いメッシュの取り込み道具（install_lowpoly.py・gen_cloud_mobs.py・gen_moon_mobs.py）は box_models.txt の名前を飛ばす。
- 段の姿 _s1/_s2（12/02）: 段は形 1 元・2 歪み・3 崩れ（doc 36 §4.2: 模様は暗く、割れ目と発光が増える）。飾りを足すのではなく、暗くして光る割れ目を足し、部品を欠く・割って浮かせる（手本 `mist_bird_final.py` の `bird(stage)`・`darken`）。設計は 3 つの geo を書き、`mob_install.py <geo> <絵> <id>_s1` で取り込む。雲・月・深淵 B の描き手は `LowPolyGeoRenderer.stageGeo` で `geo/entity/<id>_s1_lowpoly.geo.json` があればそれを使う（ほかの描き手で段を持つ物は同じ一行を足す）。雲の敵は y 20 より下で消えるので台本は y 100 で撮る。段はゲームでは summon の NBT `{abyss_stage:2}` で出す（`AbyssMobB` が読む。`mob_shots.py` の名前に `forms:` を付けると y 100 の台で形 1〜3 を撮る台本になる）。
- 段の取り込み（12/02 余燼）: 設計の `__main__` で `darken(MATS, P0, k, keep=光の字)` を段ごとに元の P0 から作り（前の段の P を暗くし直さない）、`<id>{,_s1,_s2}_F.*` を書く。Blockbench は段ごとに読んで書き出し（`tools/sources/mob_box/<id>_s1.*`）、`mob_batch.py inst` は `<作業>/<id>_s1/` を見るので段の出力をそこへ写してから流す。箱の大きさを Blockbench で変えると絵の配置がずれ geo_same が落ちる → 設計へ書き戻して組み直した geo を読み直して書き出す。`mob_shots.py` の `HIGH`（雲・淵の描き手）は y 100 で撮り、`flare:<名前>` は灰被りの仲間の燃え上がった姿（NBT Flared:1b）。
- 灰被りの仲間（12/02）: 描き手 `Ch4Renderers.VariantModel` は `geo/entity/<名前>_lowpoly.geo.json` を読む（ash_husk は箱、elder_thrall は灰被りの骨の写し + メッシュ）。持ち物を箱にした体は `ThrallVariant` の gear を null に。燃え上がりの絵は `--textures <名前>,<名前>_flared:<絵>` で入れ、光のマスクは取り込みの後に `<名前>_flared_glowmask.png` を設計の flared の光で上書きする。
- 共通の道具（12/02、手順 2〜）: 新しい設計は `mobkit` の `rod_up`（Y に長い棒）・`rod_fwd`（Z に長い棒）で斜めの角材を置く（断面が転がらない）。左右の対は `pair`/`mirror_lr`（`mirror` は east/west の絵の前後が逆になる。承認済みの模型のため直していない）。`forearm`・`fit`/`both`（絵の引き伸ばし）・`draw`・`check_art`（絵と面の大きさ）・`unplane`（ちらつき）・`mat`/`ramp` もある。組ごとの `*_kit.py` は手順 1 の名残。
- 並列の手直し（12/02、手順 1）: 組は `python -I tools/models/mob/phase1_groups.py`（→ `docs/review/mob_rebuild/phase1_groups.txt`）、指示は `docs/review/mob_rebuild/phase1_brief.md`。出力は `tools/sources/mob_box_wip/<名前>/`。ゲームなしの下見は `python -I tools/models/mob/geo_preview.py <geo> <絵> <出力.png> [--title 題]`（5 方向。Blockbench と同じ座標の直し）。

## 低ポリメッシュのモデルを入れる (`tools/install/install_lowpoly.py`)

```
python tools/install/install_lowpoly.py bone_sentinel --gear docs/review/lowpoly_roughs/bone_sentinel_shield_mesh.json:docs/review/lowpoly_roughs/bone_sentinel_shield_atlas.png:bone_sentinel_shield:socket_off
```

- 心臓に部品を足す（12/15）: `python -I tools/models/mob/<swh|tide|emh|sth>_gen.py part <段> <関数> <出力.bbmodel>`（関数は `smalls`・`jaws`）で足す分だけの .bbmodel を作り、Blockbench で直して書き出し、`lordmesh.py <名前>_p<段> make <正本>,…,<足し> <作業>` の並びの最後に足す。作り直した .bbmodel は別の名前で書く（同じパスだと Blockbench は開いている古いタブを前に出すだけ）。雷翼・余燼は install のあと `python -I tools/models/mob/heart_glow_bake.py [storm] [ember]`
- 敵のメッシュを Blockbench で直す往復（12/04〜）: `tools/models/mob/meshkit.py`。骨の王の見本: `python -I tools/models/mob/kbm_gen.py bb A <出発点.bbmodel>` → `kbm.py open <出発点>`（起動中の Blockbench.exe に渡すと free 形式のメッシュで開く。開いている名前と同じファイルは古いタブを使い回すので、毎回新しい名前で）→ MCP の `move_mesh_vertices` で直し `export_model`（codec project）→ `kbm.py make <書き出し>[,<足し>] <作業>` → `kbm.py install <作業>`（`box_models.txt` から外して install_lowpoly）。正本は `docs/review/mob_rebuild/kbm_work/kbm*.bbmodel`。`gen_abyss_boss_models.py`・`install_boss_split.py` を流すと骨の王のメッシュが古い版で上書きされる。
- 敵の総点検と直し（12/23）: 一覧の絵 `python -X utf8 tools/sheets/foe_sheet.py <出力フォルダ|.png> [名前 ...]`（`FOE_ASSETS=<別の assets/skyabyss>` で前の版も描ける）。形を直す往復は `foe_bench.py pack <作業.bbmodel> [--fix] <名前> ...`（何体も 1 つの Blockbench に並べる。`--fix` は `foe_fixes.py` の作り直した部品を入れる。初回だけ）→ Blockbench で直して `export_model` → `foe_bench.py unpack <作業> <書き出し> <フォルダ>` → `python -X utf8 tools/models/mob/foe_remake.py <作業フォルダ> <名前>=src,<フォルダ>/<名前>_hand.bbmodel ...`（絵を焼いて入れ、付け根も沈める。並列）。今の元データの場所は `foe_src.json`（王は `tools/sources/king_*_mesh/king_*_src.bbmodel` と `kam.py` など）。
- 敵の塗りの重ね（12/23）: `foe_skin.py` が面 1 色の塗りに陰・縁・素材の筆の目を足す（`lordmesh.make` が自動で通す。`skinkit` を使う絵は通さない。要らない敵は paint に `SKIN = None`）。深淵の 9 種の形は `abyss_forms.py`、見る者は `watcher_gen.py`（入れ直したら `watcher_glow.png` = 光る画素を黒の上に、も書き直す）。
- 敵を 1 回の起動で全部撮る（12/23）: `python -X utf8 tools/shots/foe_lineup.py script <台本.txt> [名前 ...]` → `bash tools/dev/mc_run.sh runShots -Pscript=<台本.txt>` → `... sheet <台本.txt> <出力.png> [1 枚の数]`。
- 王ごとの道具は同じ形: 灰の王 `kam_gen.py`・`kam_paint.py`・`kam.py`、塩の王 `ksm_*`、影の王 `kshm_*`、雷の王 `kstm_*`（新しい王は skeleton_1204.json を今の geo から書き出して始める。部品だけ直すときはその部品だけを to_bb で書き出し Blockbench を通して make に後ろから足す）（12/04）。make は後に渡した .bbmodel が同じ名前の部品を置き換える（直した部品だけを別ファイルで渡せる）。周ごとの骨の支点は `tools/sources/king_<名>_mesh/skeleton_1204.json`。
- 敵アニメの作り込み（12/04〜）: 台本は `tools/models/mob/anims/<名前>.py`（小道具 `animkit.py`: easing つきキー・`enrich_all_hurts` で薄い被弾を 4 段に）。新しい動作 `notice`・`fidget` は種の動作の並びに足すだけで GuardMob が流す。関節だけ数分で確かめる: `python -I -c "import sys,os;sys.path.insert(0,'tools/audit');import mesh_audit as m;[print(os.path.basename(p),{k:j['status'] for k,j in m.joint_check(m.load_mesh(p),os.path.basename(p)[:-5]).items() if j['status']!='ok'}) for p in m.mesh_files() if os.path.basename(p)[:-5] in sys.argv[1:]]" <名前> ...`（全体の監査は約 55 分）
- 気づき・仕草の相対の書き方（12/05）: `animkit.rclip(名前, 長さ, 骨, flip=...)` は待機の t0 の姿勢からの差で書く（action の層が骨を上書きするので）。前が逆に組まれた体（腕を前へ = +X、胴の前屈み = -X。rib_archer・ash_smith・raiju ほか）は `flip=True` で X・Z を反転する。前の見分け: 頭の支点が胴より +Z なら逆（root の Y 180° は関係ない）。人型は頭が真上なので元の攻撃のキーの符号で決める。翼の Z のように元のキーから写した値は反転しない（ember_moth は X だけ手で逆に書く）。止めた構え・続く姿勢の最中は GuardMob の `idleMovesBlocked()` が気づき・仕草を止める（holdsAction の構え・EmberMob/StormMob/TideMob の state()・雷獣の宙・瞼を閉じた目・沈んだ影）。
- `meshkit` の模型を Blockbench で開くと x が反転する（gen の +x の部品は Blockbench で −x）。左右の脚を Blockbench で内・外へ動かすときは符号に注意。頂点の鍵は gen の点の順（`v<番号>`、管の輪 i は `v[i*n:(i+1)*n]`）。
- 子の骨を分ける（12/05、細い怯みを厚くするため）: `python -I tools/models/mob/bone_split.py <名前> <正本.bbmodel> <新しい骨> <親の骨> <x,y,z> <出力.bbmodel> <部品の頭> ...` が skeleton_1204.json に骨を足して移す部品だけ書き出す → Blockbench で開いて書き出し → `lordmesh.py <名前> make <正本>,<書き出し> <作業>` → install。cave_jelly mouth・fallen_plume down・circuit_stake xtals。共有アニメの体（ash_husk は ash_thrall）の関節検査は anim_ranges が見つけないので、共有先の名前で回して確かめる。
- 実機の一覧: `python -I tools/shots/mesh_sheet.py <出力.png> <撮影フォルダ> <名前の頭> --ref docs/review/heart_horror/installed_<心臓>.png`。静止とアニメは 1 つの台本で撮る（見本 `tools/shots/mob_mesh_king_ash_v2.txt`）。
- 敵メッシュの小道具（12/04）: 骨の書き出し `python -I tools/models/mob/mesh_skel.py <今の geo> tools/sources/<名前>_mesh/skeleton_1204.json`。部品だけ差し替え `PYTHONPATH=tools/models/mob python tools/models/mob/mesh_sub.py <名前>_gen <出力.bbmodel> "<正規表現,...>" [消す部品,...]`（fullmatch なので `seg3_.*` のように書く）→ `lordmesh.py <名前> open` → export → `make 前の.bbmodel,新しい.bbmodel <作業>`。撮影は `bash tools/models/mob/mesh_shoot.sh <ログ> "<名前> <版> --dist .. --anims a,b" ...` をバックグラウンドで（小さい敵は --dist 6 --eye 1.6）。継ぎ目は `mesh_audit.joint_check`。`lordmesh.py` は `make`・`install`・`open` の前に名前が要る。 敵の武器を体から分ける: gen に `SPLIT = ('socket_main', ...)`（武器だけの骨）を書き `lordmesh.py <名前> install tools/sources/<名前>_mesh`（作り直しなしで入れ直せる）。腕の骨にある武器は skeleton_1204.json に受け口の骨を足して部品を移してから。
- 関節の検査（`tools/audit/mesh_audit.py` の joint_check）は動きの角度の範囲を使うので、`anims/<名前>.py` を書いた後にもう一度流す（12/05、脚の付け根が抜けた 3 体はこれで見逃した）。
- 深淵の敵 A の 9 体（12/05）: アニメは `abyss_<id>_s1.animation.json` に `animation.<id>.*`（段 1〜3 で共有）。`animkit` に名前 `abyss_<id>` を渡せば `stem()` が読み替える。気づき・仕草・被弾は `anims/abyss_<id>.py`。census は描画が借りるアニメ（`ALIAS`）と、被弾・倒れが要らない体（`EXEMPT`、理由つき）を知っている。クリップの頭がファイル名とずれていないかは全アニメで `animation.<頭>.` を数えて確かめる（tower_eye・tower_moon は借りた名前のままで何も流れていなかった）。
- 別の部品どうしが辺をぴったり共有すると、取り込み（`tools/lib/mesh_close.py` の fix_orientation）が 1 つの塊とみなして片方を裏返す（裏面透けが急に増える）。薄い板を十字に組むときは少しずらす（12/05 fallen_plume の矢羽）。
- 月の段で姿が変わる敵（MoonMob・AbyssMobB・CloudMob の描き手）は段 2・3 で `textures/lowpoly/<名前>_s1/_s2.png` を読む。作り直すときは `_paint.py` に `TEX_STAGES` を置くか `<名前>_s1`・`_s2` も make/install して、古い段の絵を残さない（12/05。残ると古い絵の並びが新しい UV に合わない。ゲームでの見え方は未確認）。
- 敵の撮影 `mesh_shoot.sh` の 1 体の指定は空白で切るので、`--cmd`・`--extra`（湧かせた後の命令、; 区切り）の空白は `+` で書く。光で姿を見せる shadow_stitcher は `--extra setblock+0+-59+3+minecraft:light[level=15]`、主の間へ戻る lamp_eye・潜る dust_crawler は `Tags:["anim"]` を付けて呼ぶ（dust_crawler は `--extra tag+@e[type=skyabyss:dust_crawler]+add+anim` でも出る）。

`docs/review/lowpoly_roughs/<名前>_lowpoly_mesh.json` / `_lowpoly_atlas.png` / `_lowpoly_glowmask.png` を `assets/skyabyss/lowpoly/` と `textures/lowpoly/` に入れ、骨だけの geo (`geo/entity/<名前>_lowpoly.geo.json`) を書く。元の geo・アニメは触らない。メッシュはゲームの中で描く。盾などを別メッシュにするときは `--gear`、メッシュの中の骨を切り出すときは `--split 骨:受け口:名前`。仕様は `docs/design/15_high_poly.md` の 9 章。骨の休めの回転・親・pivot は元の geo から写す（メッシュ JSON に書いてあればそちら。元のキューブの geo は `tools/sources/geo_cube/`、`python tools/dev/cube_geo.py back` で一時的に戻せる）。4 体 (番兵長・苔這い・射手・心臓) は `python tools/install/install_lowpoly_five.py`、雷翼の背の 5 体と珊瑚憑きは `python tools/install/install_lowpoly_storm.py`、余燼の背の敵・心臓・鍛え手、語り部・イサナ・見る者は `python tools/install/install_lowpoly_ember_npc.py` で入る (15 の 9.6)。

## モデルの透けの検査と修理・心臓の演出

- **水密性の検査 (`python tools/audit/mesh_audit.py`)**: 低ポリのメッシュ (`assets/skyabyss/lowpoly/**`) を骨ごとに、開いた辺・向きの食い違い・逆法線・つぶれた三角形・裏面透け (外からの光線の最初の当たりが裏面)・親子の付け根 (埋まりが足りない・離れる。アニメの最大回転で曲げて見る) を数え、`docs/review/mesh_audit_report.md` に悪い順で書く。キューブの geo の透けとブロックモデルの欠けた面・宙に浮く部品も見る。**ゲートは `python tools/audit/mesh_audit.py --check`** (数秒。開いた辺・向き違い・逆法線・ブロックの欠けが 1 つでもあれば終了コード 1。`--full` で裏面透け (全体の 0.2% 超で失敗)、`--joints` で付け根も失敗にする)。`--selftest` は検査器自身の自己テストと、入っている全メッシュの `--check`。
- **関節を沈める (`python -I tools/audit/sink_joints.py [メッシュ名 …] [--dry]`)**: 監査で付け根が離れる・浅い子の骨の、支点側 3 割の頂点を支点の方へ少しずつ動かし、休めの姿勢でもアニメの最大の回転でも親に埋まるまで沈める (部品の長さの 45% まで。玉は足さない)。沈めた骨はメッシュの `skyabyss_sunk` に書く。生成器で作り直したら、もう一度流す。浮いて回る飾り (宙の粒・輪・籠の中の目など) は `mesh_audit.FLOATERS` で付け根を見ない。
- **水密にする (`python tools/lib/mesh_close.py --all`)**: 生成スクリプトは見える面だけを書くので、書き出したメッシュは縁が開いている。`tools/lib/mesh_close.py` が、開いた縁の輪を蓋で塞ぎ (蓋は内側へ少し引っ込めた扇。貼りつく面と同じ平面で z が競らない)、向きの食い違い・逆法線を直し、子の骨の回転軸 (pivot) に袖 (`collar`: 根元の輪の断面のまま細めた筒を親の中へ延ばす。輪がない閉じた部品は親へ向いた端の面を取り `extrude_root` で押し出す) を足す。`install_lowpoly*.py` ・`tools/install/install_armor_lowpoly.py` ・`tools/install/install_whale_road_assets.py` は書き出すときに自動で通す (書き出し直しても水密のまま)。巨神は蓋の頂点の始まり (`cap_vertex_start`) を JSON に残し、読み込み側 (`LowPolyMesh`) が蓋の面を暗く出す。
- 関節の見た目の確認 (休め / 動作の最大付近。モブを目の前の決まった位置に出し、体の高さに合わせて構える): `python -I tools/gen/shots/gen_joints_shots.py` → `./gradlew runShots --no-daemon -Pscript=tools/shots/joints.txt` → `python -I tools/sheets/joints_sheet.py` で `docs/review/previews/joints_sheet.png`。付け根が抜ける・浅い骨は `mesh_close.fix_joints` が付け根の頂点を親の中へ沈めて直す (新しい面は足さない)。
- 直す前 / 直した後の接写の比べ表: `python tools/sheets/watertight_sheet.py` → `docs/review/previews/watertight_sheet.png` (関節をアニメの最大回転まで曲げ、裏面が見える所を紫で塗る)
- `python tools/lib/fix_geo_face_sides.py --check` : 全 geo の「透けて中が見える穴」を数える。`--apply --fill` で直す (面の左右の名前を GeckoLib に合わせ、元から抜けた面を塞ぐ。二度は直さない)。くわしくは `docs/design/15_high_poly.md` の 5 章。書き出し直したら、そのあとにもう一度流す。見た目の比べは `tools/shots/geo_sides.txt`
- `python tools/install/install_heart_cinematics.py` : 四つの心臓の登場 (intro) と倒れる (death) のアニメーションを各 `animation.json` に足す。`install_*_heart.py` で書き出し直したら、そのあとにもう一度流す。長さは `HeartBoss` の `INTRO_TICKS` `DEATH_TICKS` と合わせる

- 木の外の技の仕組み (`docs/design/48` の 8 章。熟練・試着・紋の盤・淵・前世): 自己テストは `SKYABYSS_SELFTEST=1 SKYABYSS_SELFTEST_ONLY="skills,tree" ./gradlew runServer`
- 備えの三灯 (`docs/design/11` の 9 章): `tools/shots/readiness.txt` (控え帳の巨神の頁の「備え」の行、乗り込み口の一言、前室の囁き。`/skyabyss dev readiness prompt|whisper <巨神>` を使う)。絵は `docs/review/previews/readiness_sheet.png`。自己テストは `SKYABYSS_SELFTEST=1 SKYABYSS_SELFTEST_ONLY=readiness ./gradlew runServer`
- 二章の地上の敵 (`docs/design/21` の 4.1 の P12。潮だまり貝・砂潜り・宿借り・潮の番人): ラフ 3 案は `python -I tools/rough/lowpoly/ch2/<id>.py` (`tidepool_clam` `sand_burrower` `drift_hermit` `shore_warden`。共通は `ch2/ck2.py` = 一章の `ch1/ck.py` の出力先と色を替えたもの。番人は珊瑚憑きの `coral_thrall2/opt_a` に部品を足す) → `docs/review/ch2_roughs/<id>/{a,b,c}/` とシート `<id>.png`・`<id>_manifest.json`。選んだ案の取り込みは `python -I tools/gen/ch2/gen_ch2_ground_mobs.py` (案は先頭の `CHOICE`。メッシュ・アトラス・番人の銛 `shore_harpoon`・アニメ・`sounds.json` の末尾の塊 (既存の音の出来事の別名)・文 `assets/skyabyss_ch2mob/lang`・スポーンエッグの絵)。撮影は `./gradlew runShots -Pscript=tools/shots/ch2_mobs.txt` (待機・予告・技の姿と 4 体の並び)。自己テストは `SKYABYSS_SELFTEST=1 SKYABYSS_SELFTEST_ONLY="ch2 mobs" ./gradlew runServer`
- 三章の地上の敵 (`docs/design/21` の 5.1 の P16。帯電毛玉・峰の雛・雷拾い・焼けた羽守): ラフ 3 案は `python -I tools/rough/lowpoly/ch3/<id>.py` (`static_puff` `peak_fledgling` `lightning_gleaner` `scorched_warden`。共通は `ch3/ck3.py`。羽守は `feather_warden/opt_a` に色と部品を足す) → `docs/review/ch3_roughs/<id>/{a,b,c}/` とシート `<id>.png`。取り込みは `python -I tools/gen/ch3/gen_ch3_ground_mobs.py` (案は `CHOICE`。メッシュ・アトラス・鉤槍 `scorched_glaive`・アニメ・`sounds.json` の末尾の塊・文 `assets/skyabyss_ch3mob/lang`)。撮影は `./gradlew runShots -Pscript=tools/shots/ch3_extra.txt -PshotsName=ch3_extra` (敵の姿と技・品の額・旅装)。自己テストは `SKYABYSS_SELFTEST_ONLY="ch3 mobs"`
- 使い心地の磨き (rpg_brushup A4 / A8 / A11): `tools/shots/ux_polish.txt` (仲間の札の記号・自分の墓の標の札と矢印・石の「誰が鳴らしたか」の知らせ・控え帳の試練の石の行。見本は `/skyabyss dev ux stele|party|clear` で出す)。絵は `python tools/sheets/ux_polish_sheet.py` で `docs/review/previews/ux_polish_sheet.png`。自己テストは `SKYABYSS_SELFTEST=1 SKYABYSS_SELFTEST_ONLY="ux polish" ./gradlew runServer` (背中の復活の守り・誰が鳴らしたか・墓の標のパケット)
- 巨神の眠り (心臓を止めたあと。`docs/design/20_cinematics.md` の 3.4) の絵: `tools/shots/titan_end_whale.txt`・`titan_end_ember.txt`・`titan_end_storm.txt` (平らな世界。巨神を眠らせて場面を流し、見せ場を撮る)、`titan_end_tide.txt` (普通の世界の海。座標は `titan_end_scout.txt` が `locate` で探す)、乗り込み口の光 `titan_end_glow.txt`、到着の台と登りの階段 `titan_end_arrival.txt`。絵は `docs/review/previews/titan_end_*.png`。自己テストは `SKYABYSS_SELFTEST=1 SKYABYSS_SELFTEST_ONLY="titan end" ./gradlew runServer` (server.properties の `max-tick-time=-1` を付けると、重い読み込みでウォッチドッグに止められない)
- はじまりの都の施設 (`docs/design/35` の 2.1・6.6): 設計図は `python -I tools/capital/town.py` (施設の建物と中身は `tools/capital/facilities.py`、家具の型と町のクエストの家の住み手・施設の上の階は `interiors.py`、古井戸の下の迷路と酒場の地下の隠し通路は `backalley.py`)、検査は `python -I tools/capital/audit.py` (戸の前と内側・係の人 `npc_*`・宿の寝台・クエストの家・梯子・歩いて届くか・建物どうしの間) と `check_states.py`、見た目の違和感 (浮いた塊・支えのない付き物・外の通りで跳ばないと上がれない段・外の段の行き止まり) は `python -I tools/capital/audit_odd.py [-q]`。絵は `tools/shots/capital_rebuild.txt` (上から・四つの大通り・施設の中と係の人。台本は移るたびに `skyabyss facility place` で係の人を立たせる。設計図を変えたら `run/shots/capital_rebuild/saves` を消す)。作り込み (宿の廊下・クエストの家 11 の一階と二階・施設の上の階・井戸の下・地下の隠し通路・訓練場の門) は `tools/shots/capital_rebuild2.txt`。古井戸の下は、検査 (`audit.py`) が井戸の底 `well_down` からも歩く (格子はレバーで開く)
- 雷翼の背の拡大 (`docs/design/26` の 9 章。版 20): `tools/shots/storm_scale.txt` (到着・羽軸の道・広場・門・広間・肩の階段・風の谷・島・書庫・肘・全景。場所の表は `python tools/gen/shots/gen_storm_scale_shots.py` が台本へ書く) → `python tools/sheets/storm_scale_sheet.py` で `docs/review/previews/storm_scale_sheet.png`。鳥の形は `python tools/gen/items/gen_back_shape.py bird` (既定が版 20 の倍率)。建てた形を絵なしで見るには `SKYABYSS_STORM_SPEC="plan,y,x1,x2,z1,z2;secz,z,x1,x2,y1,y2;secx,x,z1,z2,y1,y2" SKYABYSS_SELFTEST=1 SKYABYSS_SELFTEST_ONLY="storm back" ./gradlew runServer` (`run/storm_back_dump/`)。嵐だけの建築の監査は `SKYABYSS_AUDIT_ONLY=storm SKYABYSS_SELFTEST_ONLY="build audit"`。歩く道の灯りは `/skyabyss dev routelight storm` (rcon でよい。`run/route_lamps_storm.json` を `data/skyabyss/storm_back/route_lamps.json` へ写す)
- 雷翼の背の任意の翼 (`docs/design/26` の 9.5。版 21): `python tools/gen/shots/gen_storm_scale2_shots.py` が台本 `tools/shots/storm_scale2.txt` を書く (関所・背の広場・二つの塔・外廊・翼の先・庭・広間の天井と壁。場所の表はそちら) → `./gradlew runShots -Pscript=tools/shots/storm_scale2.txt` → `python tools/sheets/storm_scale2_sheet.py` で `docs/review/previews/storm_scale2_sheet.png`。自己テストは `SKYABYSS_SELFTEST=1 SKYABYSS_SELFTEST_ONLY="storm back,storm scan,build audit,trial hub,lang" SKYABYSS_AUDIT_ONLY=storm ./gradlew runServer` (`StormBackSelfTest.checkExtra`)
- 岩鯨の背の作り直し (`docs/design/26` の 8.5。版 18): `tools/shots/whale_fix.txt` (鐘楼・西の三つの谷・鼓動の間・封印の回廊・胸びれの先・書庫) → `python -I tools/sheets/whale_fix_sheet.py` で `docs/review/previews/whale_fix_sheet.png`。建てた形を絵なしで見るには、環境変数 `SKYABYSS_WHALE_DUMP=whale_dump.txt` を付けて `SKYABYSS_SELFTEST_ONLY="titan back (build),whale scale"` を流し、`run/whale_dump.txt.spec` (`plan y x1 x2 z1 z2`・`secz`・`secx`・`light y …`・`widths y`) の図を `run/whale_dump.txt` に書かせる。
- 潮殻の背の拡大 (`docs/design/26` の 9 章。版 20): `python tools/gen/items/gen_back_shape.py turtle` が体 (`TURTLE_H`・`TURTLE_V` で倍率。既定 1.6・1.3) を作り、`tools/shots/tide_scale.txt` (浜・広間・庭・潮見の間・首の廊下・干潟・ひれの道・息の間・冠の回廊) → `python tools/sheets/tide_scale_sheet.py` で `docs/review/previews/tide_scale_sheet.png`。自己テストは `SKYABYSS_SELFTEST=1 SKYABYSS_SELFTEST_ONLY="tide back,tide fins,breath,pearl keeper" ./gradlew runServer`。歩く道の灯りの測り直しは、島を建てた専用サーバーへ rcon で `skyabyss dev routelight tide` を流し、サーバーのフォルダの `route_lamps_tide.json` を `data/skyabyss/tide_back/route_lamps.json` へ写す。
- 余燼の背の拡大 (`docs/design/26` の 11 章。版 20): 体は `python tools/gen/items/gen_ember_back_body.py --cache --preview` (環境変数 `WH`・`WV`・`ZSHIFT`・`EMBER_OUT`。既定 x1.6・x1.3)。撮影は `tools/shots/ember_scale.txt` (口・尾根の広間・広間・洞・三つの試練・背へ出る洞。世界は `run/shots/ember_scale/saves` を消すと建て直す) → `python -I tools/sheets/ember_scale_sheet.py` で `docs/review/previews/ember_scale_sheet.png`。建てた形を絵なしで見るには、環境変数 `SKYABYSS_EMBER_DUMP=dump.txt` と `run/dump.txt.spec` (行 `plan y x1 x2 z1 z2`・`secx x y1 y2 z1 z2`・`secz z y1 y2 x1 x2`) を用意して `SKYABYSS_SELFTEST_ONLY="ember back (load)"` を流す。歩く道の灯りは、`route_lamps.json` を `[]` にして建て直し、専用サーバーで `python tools/dev/rcon.py --port <rcon> "skyabyss dev routelight ember"` を流し、サーバーの `route_lamps_ember.json` を `data/skyabyss/ember_back/route_lamps.json` へ写す。自己テストは `SKYABYSS_SELFTEST=1 SKYABYSS_SELFTEST_ONLY="build audit,ember,ash smith,trial,lang" ./gradlew runServer`

- 章の跡地 (`docs/design/33` の 3 章。W2): 撮影は `tools/shots/chapter_grounds.txt` (四つの跡地を整え、`skyabyss dev grounds shrine <章>` で祠も置き場に建てて、上と地面から撮る。形を撮り直すときは `run/shots/chapter_grounds/saves` を消す)。自己テストは `SKYABYSS_SELFTEST=1 SKYABYSS_SELFTEST_ONLY="chapter grounds" ./gradlew runServer`
- 心臓の予告（赤だけ）と領域をまとめて撮る: `tools/shots/telegraph_red.txt`（`telegraph_heart`・`telegraph_tide_heart`・`telegraph_storm`・`telegraph_ember_heart`・`heart_domains` をつないだもの。絵の名前の頭に元の台本の名前）
- 旅の地図 (M。`docs/design/33` の 4 章): `python tools/gen/world/gen_travel_map_assets.py` が印・地・海図の盤 (`textures/gui/map/`) を書く。撮影は `tools/shots/travel_map.txt` (3 案 x 縮尺 2 段と子の海図、最後に本物の M)。自己テストは `SKYABYSS_SELFTEST=1 SKYABYSS_SELFTEST_ONLY="travel map" ./gradlew runServer`

## 台本で撮るスクショ (`client/dev/ShotRunner`)

- ボスに技を出させて撮る・ログを取る: ダンジョンの主は `summon ... {skyabyss_intro_done:1b}` で登場を飛ばし、`damage @e[type=skyabyss:<id>,limit=1] 1 minecraft:player_attack by @p` で叩いて怒らせる (叩かないと平地では襲ってこない)。出た技の形は `SKYABYSS_PROP_LOG=1 bash tools/dev/mc_run.sh runShots ...` のログの `[prop] <形> by <型>`。例 `tools/shots/dungeon_fight_props_1209.txt`

```
./gradlew runShots -Pscript=tools/shots/example_tide_back.txt
```

- 素材を入れ直した直後に `runShots` を 2 本同時に始めない（`processResources` がぶつかって片方が BUILD FAILED になり、古い絵が残る）。順に流し、絵の時刻を install の時刻と比べる
- 心臓の近くの絵（段 1〜3 × 前・斜め・後ろ）: 台本 `tools/shots/{swh,tide,storm,ember}_close_1215.txt` → `python -I tools/shots/close_sheet.py <shotsName> <出力.png>` で 1 枚に
- ゲームのフォルダは `run/shots/<台本の名前>/`、撮った絵と記録は `run/shots/<台本の名前>/shots/<台本の名前>/` (`*.png` と `shots.log`)。台本ごとにフォルダが分かれるので、同じ worktree で別の台本を同時に動かしても混ざらない。同じ台本を 2 本同時に動かすときは `-PshotsName=<別名>` を付ける
- `-PshotsName=<名>` を付けると、ゲームのフォルダは `run/shots/<名>/` だが、撮った絵と `shots.log` は `run/shots/<名>/shots/<台本の名前>/` に出る（同じ名で別の台本を流したら、台本の名前のフォルダを見る）
- 連撃・強攻撃の確かめ: 台本の `attackdown`・`attackup` で攻撃のキーを押す・放す（`attack` は新しい入力の道を通らない）。`SKYABYSS_STRIKE_LOG=1 bash tools/dev/mc_run.sh runShots ...` で記録に `[strike] step 重み strong 傷`。見本 `tools/shots/combo_heavy.txt`。構え（右クリック）は `use`・`stopuse`、型ごとの一人称と三人称の見本 `tools/shots/guard_pose.txt`
- `shots.log` の最後の行が `SHOTS OK <枚数> shots` なら成功、`SHOTS FAILED: <理由>` なら失敗。コマンドの返事もここに出る (チャットには出さない)
- 敵の Lv（12/05）: `summon ... {NeoForgeData:{skyabyss_foe_level:N}}` でその Lv の敵を出せる（個体差なし）。`/skyabyss dev foelevel <対象>` は Lv・個体差・体力の倍率を返事に、`/skyabyss dev levelscale <対象> <想定の Lv>` はまわりの人の Lv で主を固くする。`dev foelead <対象>` は群れの頭にする。`/skyabyss dev foeland <土地 0-5> <near|far>` はその土地の町の近く（150〜400）か外れの帯へ跳ぶ（本当の大陸で土地の Lv を見る）。見本 `tools/shots/foe_level_check.txt`
- `skyabyss play quest set` は id の「/」を受けない。`ch1/…` などの段は `skyabyss quest stage @s "ch1/whale_town" guide`（始めるのは `quest start @s "<id>"`）。台本ごとにゲームのフォルダが分かれるので、前の台本の世界を使うときは `-PshotsName=<前の台本の名>`
- 頼みを台本で通す（12/18）: `skyabyss dev spot "<poi:@名|town_hand:guest_人>"` で地図の印と同じ行き先へ飛ぶ（野営・集落・町は近づくと建つので、`waitchunks` と待ちのあとにもう一度呼ぶ。鯨見の町の人は先に `townflag goto whale`）。会話の選択肢は `dev talk say <選択肢の id>` でも選べる。`play chapter <n>` は持ち物を装備で埋めるので、品を渡す頼みの前に `clear @s`（満杯だと品は足元に落ちる）。見本 `tools/shots/side_quests_1218.txt`
- 台本で建て物（町・集落・見どころ）を建てさせるには `SKYABYSS_OPENING_SITES=1 bash tools/dev/mc_run.sh runShots ...`（`./gradlew runShots` だと建たない）。外れの集落は観戦者のそばでは建たないので、建つまではクリエイティブでいる。建った世界で建て直しを見るには、前の台本のフォルダを写して開く（`ContinentRegen.VERSION` を上げてあれば、開いたときに置き場を決め直して建て直す）。見本 `tools/shots/hamlet_t_se_1218.txt`
- `runClientTest` などほかの起動でも、環境変数 `SKYABYSS_SHOTS=<台本の絶対パス>` を付ければ動く (出力先は `SKYABYSS_SHOTS_OUT` で変えられる)。開発環境でだけ動く
- 台本の世界は `world` の名前で作る (無ければ平らな世界をクリエイティブ・コマンド可で作る。昼は進まない)。2 回目からは同じ世界を開く。巨神の背は `cmd skyabyss dev arrive <titan_back|tide_back>` で建って (無ければ) 移れる
- 防具立てを寄って撮るとき、`camera` の y は足の高さで、目はその +1.62。y -60 の防具立てなら兜 -59.4・胴 -60.5・脚 -61.0・靴 -61.4（距離 2〜2.4）。部位ごとの台本の見本は `tools/shots/armor_{helm,chest,legs,boots,set}_delver.txt`
- 兜を首の軸で ±50° 回したとき胴・腕に当たる箱: `python -X utf8 -I tools/gen/pixel/armor_turn_check.py <正本.bbmodel>`（0° で重なる箱は除く。首の高さ y47 前後の当たりは承認済みの組にもある）。頭を回して腕と脚を振った姿の撮影の見本は `tools/shots/armor_turn_1129.txt`
- 防具の部位ごとのアップをマイクラなしで: `python -X utf8 -I tools/gen/pixel/armor_view.py <出力.png> --parts <組.bbmodel>... [--labels A,B]`（1 組 1 行、4 部位 × 前・斜め・後ろ、人形は暗く）
- 防具の部位ごとのアップ: `python -I tools/shots/gen_armor_parts.py <台本> <組>...` → `runShots` で 4 部位 × 前・斜め・後ろ（防具立ては見える。裸の防具立ての絵 `empty__<部位>__<向き>` と差を取ると防具だけを切り抜ける）

台本の書き方 (1 行 1 手順。`#` で始まる行は注釈):

| 手順 | 意味 |
|---|---|
| `world <名前> [flat\|normal]` | 使う世界 (既定 `shots flat`)。頭に書く |
| `size <幅> <高さ>` | ウィンドウの大きさ (撮る絵の大きさ) |
| `timeout <秒>` | これを過ぎたら失敗として閉じる (既定 600) |
| `cmd <コマンド>` | 統合サーバーで権限 4 で実行 (`/` はあってもなくても)。終わるまで待つ |
| `camera [次元] <x> <y> <z> <yaw> <pitch>` | 体ごとそこへ置いて向きを決める (yaw 0=南 90=西 180=北 270=東、pitch 90=真下)。着くまで待つ。壁を抜けたいときは先に `cmd gamemode spectator` |
| `camerahead [距離] [高さの割合]` | いちばん近い敵 (人とゾンビを除く) の頭の前へ置く。場所は当たりの箱から決める (距離の既定は背丈 × 1.2、高さの割合の既定は 0.85)。`lord_shots.py` の頭の寄りはこれ |
| `look <yaw> <pitch>` | 向きだけ変える |
| `waitchunks [最大 tick]` | まわりの描画が出そろうまで待つ (既定 600 tick まで) |
| `wait <tick>` | 待つ |
| `hud on\|off` | HUD と手を出す/隠す |
| `huddemo <all\|opening\|back\|boss\|midboss\|cooldown\|lesson\|off>` | HUD の見本を出す (`client/hud/HudDemo`)。midboss は出ているボスバー (`cmd bossbar add …`) を中ボスの帯で、cooldown は技の枠に待ちの覆い、lesson は技の画面で取れる技を光らせる。見本の技は鍵 (`key key.skyabyss.skill_slot_1`) ではサーバーが撃たないので、待ちは cooldown で出す |
| `overlap <名前>` | 今の画面の字と部品の重なりを調べて、撮影のフォルダの `overlap.txt` に書く (`client/dev/OverlapAudit`)。名前が `hud` で始まるもの (`overlap hud_demo_g4`) は、画面を開いていなければ HUD の一枚を調べる (あとに `wait 3` を置く。例 `tools/shots/hud_v2.txt`) |
| `clouds on\|off`、`render <チャンク>`、`fov <度>`、`guiscale <n>` | 描き方の設定 |
| `open <名前>` | mod の画面を開く: `lore` `quests` `growth` `skills` `inventory` `journey` `hunt` `profile` `soul` `tower_desk` など（全部は `ShotRunner` の open の分かれ）、`travel_map_demo` / `travel_map_voyage_demo`（旅の地図の見本の印。子の海図を重ねた姿）、または引数なしで作れる画面のクラスの完全な名前 |
| `key <キーの名前>` | そのキーを押したことにする (KeyMapping。OS の入力ではない)。サーバーから中身を受け取る画面に使う。例 `key key.skyabyss_record.open` (控え帳) |
| `close` | 画面を閉じる |
| `respawn` | 死んだ画面なら起き上がる (前の回で倒れたまま入った人)。生きていれば何もしない |
| `mapstyle slate\|parchment\|ink`、`mapscale near\|far` | 旅の地図の見た目 (設定 `mapStyle`) と縮尺。開いている地図にもすぐ効く |
| `chat clear` | チャット欄と右上の通知 (トースト) を消す |
| `shot <名前>` | 次に描いた絵を `<名前>.png` に保存 |
| `waitdump` | 構造の書き出し (`cmd skyabyss dev dump ...`) が終わるまで待つ |
| `perspective first\|back\|front` | 視点 (一人称 / 三人称の背中側 / 三人称の正面) |
| `swingpose <0..1\|off>` | 武器を振る途中の姿で止める (自分だけ。一人称・三人称とも。`client/weapon/WeaponClient.forcedSwing`)。弓は 0 = 放した直後の反動の最大、1 = 戻りきった |
| `swing` | 利き手を一振りする (止めずに動かす) |
| `swingclock on\|off` | 武器の振りの長さ (攻撃速度で決まる。`client/weapon/SwingClock`) の入り切り。`off` = 昔のバニラの 6 tick (変更前後の比べ用) |
| `use` / `stopuse` | 右クリックを押し続ける / 放す (KeyMapping。弓を引く姿と放す動きの確認用) |
| `mainhand left\|right` | 利き手の設定 (左利きの確認用。終わったら `right` に戻す) |
| `bodyyaw <度>` | 体の向きを視線から何度ずらすか (人は 50 度までしかずれないので、それ以上は効かない。斜めの絵用) |
| `echo <文>` | 記録に書くだけ |
| `wikidump` | この mod の品と生き物を、説明の行 (色つき) ごと `wiki.json` (出力先) に書く。公式サイトの wiki の元 (`client/dev/WikiDump`・`tools/shots/wiki_dump.txt`) |
| `watch on\|off` | 開発用の監視。on のあいだ、目的の帯の文・開いた画面・流れた知らせが変わるたびに、ゲーム内の時刻 (`game=` 総 tick・`day=`・`tod=`) つきで記録 (`[watch]`) に書く (`first_hour.txt`) |
| `band` | いまの目的の帯の文 (と距離・方角の札) を一行 `[band]` に書く |
| `waitgame <総 tick>` | 総 tick (`time set` に左右されない通算) がその値になるまで待つ。`cmd tick rate 100` でサーバーを 5 倍にした台本の待ちはこれで書く (`wait` はクライアントの tick) |
| `waitband <最大 tick> <語>` / `waitnotice <最大 tick> <語>` | 帯の文 / 知らせにその語が出るまで待つ。来なければ `[gap]` を記録して先へ進む (失敗にはしない)。`waitnotice` は `watch on` が要る |
| `waitscreen <最大 tick> <none\|画面のクラス名>` | その画面が開く / 全部閉じるまで待つ。来なければ `[gap]` |
| `gearlook weapon\|armor\|skill\|all 0\|a\|b\|c` | 武器・防具・技の描き方を替える (`client/look/GearLook`。既定は武器・防具 `a`、技 `d`。`0` = 前の描き方) |
| `shopskin <場所>` | 開いている店・会話・頼みの帳・持ち物・旅袋・封印の箱の画面の場所の皮を替え、あとで開く画面 (`PlaceSkin.here()` を使う地図・技・選ぶ画面) もその皮にする (`client/ui/PlaceSkin` のキー。例 `abyss`・`whale_back`。`-` で立つ場所に戻す) |
|  | 撮った UI の絵を並べる: `python -I tools/sheets/ui_grid_sheet.py <撮った絵のフォルダ> <書き出す png> <列> <名前 ...>` |
| `uitab <番号>` | 開いている画面のつまみを開く (頼みの帳: 0 メイン・1 サブ・2 済み・3 日と週) |
| `quit` | ゲームを閉じる (書かなくても、最後まで来たら閉じる) |

UI の型ごとの組み方 (会話 → 店・頼みの帳・持ち物・地図・技・職選び) を町の本物の店主の前で撮る: `SKYABYSS_OPENING_SITES=1 bash tools/dev/mc_run.sh runShots -Pscript=tools/shots/ui_o3_talk.txt -PshotsName=land_mains`。

例: `tools/shots/example_titan_arrival.txt` (岩鯨の背の到着)、`tools/shots/example_tide_back.txt` (潮殻の背の全景)。

### 武器を持った姿 (一人称・三人称・振りの途中)

```
python tools/gen/shots/gen_weapon_pose_shots.py [--left] [武器の id ...]   # 台本 tools/shots/weapon_poses.txt を作る (id を省くと全部。--left は左利き)
./gradlew runShots -Pscript=tools/shots/weapon_poses.txt           # 約 2 分 (195 枚)
python tools/sheets/weapon_pose_sheet.py                                  # 武器ごとの 1 枚 docs/review/previews/weapon_pose_<id>.png (行 = 一人称 / 三人称正面 / 横向き、列 = 構え・進み 0.2 / 0.4 / 0.55 / 0.75)
./gradlew runShots -Pscript=tools/shots/weapon_bow.txt             # 雷翼の弓: 引く・放す
python tools/gen/shots/gen_weapon_swing_shots.py [--new-only] [id[!] ...]    # 台本 tools/shots/weapon_swing.txt: 実際に `swing` して 1,3,5,7,9,11 tick 後を撮る (一人称・三人称、昔 old / 今 new。id の末尾 ! = new だけ)
./gradlew runShots -Pscript=tools/shots/weapon_swing.txt
python tools/sheets/weapon_swing_sheet.py                                 # docs/review/previews/weapon_swing_sheet.png (代表 4 本の昔 / 今) と weapon_swing_<id>.png
python tools/gen/shots/gen_weapon_swing_mp_shots.py <合図の置き場>            # マルチ: swing_mp_alice.txt (振る側) / swing_mp_bob.txt (見る側。old → new で 60 枚ずつ)。下の「マルチの確かめ」で二人入れ、rcon で Alice に武器・Bob を正面 4 ブロックに置き、置き場に go を作る
python tools/lib/weapon_display.py [--check]                            # 持ち方 (display) の表を models/item に反映 / 食い違いの確認
```

持ち方と動きの決まりは `docs/design/15_high_poly.md` の 4.6.1。

### 装飾品の低ポリメッシュ (手・地面・額縁と、体に付けた姿。15 の 4.6.4)

```
cd tools/rough/lowpoly/accessories && python build_final.py   # 採用した A 案 16 品 x 階級 3 -> docs/review/lowpoly_roughs/accessories_final/<id>/ (面数は summary.json)
python tools/install/install_lowpoly_accessories.py                     # メッシュ・アトラス・光る画像を入れ、models/item/<id>.json の base を builtin/entity にする (何度でも)
python tools/gen/shots/gen_accessory_lp_shots.py [thunder|ember|whale|tide]  # 台本 tools/shots/acc_lp_<巨神>.txt (手・平絵・地面・額縁・体に付けた姿)
./gradlew runShots -Pscript=tools/shots/acc_lp_<巨神>.txt
python tools/sheets/accessory_lp_sheet.py [巨神]                       # docs/review/previews/acc_lp_<巨神>.png (コンタクトシート)
```

台本の手順 `acctier common|rare|legend|off` (階級を固定)、`accequip <id> [<id>]` (自分のクライアントの装飾の枠に品を入れる。見た目だけ)。元の平絵のモデルは `models/item_flat/` にある (メッシュの無い品だけの受け皿)。ラフの形は `tools/rough/lowpoly/accessories/{thunder,ember,whale,tide}.py` (A 案)。`tools/gen/items/gen_accessory_assets.py` 以外で models/item/<id>.json を書き直す生成スクリプトを動かしたら `tools/install/install_lowpoly_accessories.py` を流し直す。燠の灯 (ブロック) の持ち物欄の絵は `tools/rough/lowpoly/accessories/cinder_sprite.py`。

### 武器の低ポリメッシュ (手・地面・額縁。15 の 4.6.2)

武器・防具は、`lowpoly/look/a/` の模型 (`tools/models/x32/` の正本から look5 で作る) があればそれで描く (`client/look/GearLook`)。この節と装飾品の節は、a の模型が無い品の描き方。

```
python tools/install/install_lowpoly_weapons.py        # weapons_final/ のメッシュ・アトラス・光る画像を入れ、models/item/<id>.json の base を builtin/entity にする (何度でも)
python tools/install/install_lowpoly_abyss_weapons.py  # 深淵の専用伝説 4 点 (docs/review/lowpoly_roughs/abyss_weapons/<id>/<案> から。--option abyss_greatsword=b で案を替える。3 案は rough/lowpoly/weapons/abyss/build_abyss.py)
python tools/gen/shots/gen_weapon_lp_shots.py [id ...]   # 台本 tools/shots/weapon_lp_<id>.txt (階級 3 x 強化 3 x 一人称/三人称、ボクセル版、弓の引き、盾の構え、地面・額縁) と weapon_lp_perf.txt
./gradlew runShots -Pscript=tools/shots/weapon_lp_<id>.txt
python tools/sheets/weapon_lp_sheet.py [id ...]       # docs/review/previews/weapon_lp_<id>.png (コンタクトシート) ほか
```

台本の手順 `weapontier common|rare|legend|off` (メッシュの階級を固定。開発用。品の階級は一つに決まっているので、その段のメッシュが無い品は品の階級で描く)。元のボクセル版の models/item/*.json は `models/item_voxel/` にある (メッシュの無い品だけの受け皿)。`tools/gen/items/gen_ember_items.py` `tools/install/install_storm_gear.py` `tools/install/install_tide_gear.py` `tools/gen/items/gen_weapon_models_v2.py` は models/item/<id>.json をボクセルで書き直すので流さない (下の「止めてあるもの」)。

### マルチの確かめ (専用サーバー + 二人)
`run/server.properties` に `online-mode=false`・`server-port=25666`・`enable-rcon=true`・`rcon.port=25766`・`rcon.password=test`・新しい `level-name`・`level-seed=4242`、`run/eula.txt` に `eula=true`。`./gradlew runServer` で起動し、台本の頭の `server localhost:25666` で専用サーバーへ入るクライアントを `./gradlew runShots -Pscript=tools/shots/mp_alice.txt -PshotsUser=Alice`、`mp_bob.txt -PshotsUser=Bob` で動かす (Alice が入ってから Bob を起動)。台本の `waitfile <ファイル>` は外 (`signal` か手) がファイルを置くまで待つ。サーバーへの命令は `python tools/dev/rcon.py "<命令>"` (OP の権限。`skyabyss cinematic play <場面> Bob` など)。

### 最初の 1 時間の通し (`tools/shots/first_hour.txt`、rpg_brushup A10)

```
rm -rf run/shots/first_hour/saves/opening_first_hour      # 毎回、新しい世界で (新しいプレイヤーの目覚めから)
SKYABYSS_LANG=en_us ./gradlew runShots -Pscript=tools/shots/first_hour.txt   # 約 25 分。音は自動で 0。台本の待ち (waitband / waitnotice) は英語の文なので英語で
```

新しいプレイヤーが、序章 → 帳面 → 煙 → 語り部 → 最初の影 → 破れた頁 → イサナ → 足音の夜 → 歌の夜 → 岩鯨の初見 → 鎖、を進む間の「帯の文・画面・知らせ」を、ゲーム内の時刻つきで `run/shots/first_hour/shots/first_hour/shots.log` の `[watch]` に残す (開発用。本番の計測ではない)。拍子の強制 (`opening <拍子>`) は使わず、影・足音・歌・岩鯨は本物の判断に任せて総 tick を 60 分ぶん流す (`cmd tick rate 100` でサーバーだけ 5 倍)。歩きは `dev opening view|goto` で運び、会話は `dev talk "<役>"` / `dev talk say <continue|leave|番号>` で本物の会話 (DialogueService) を進める (節と選択肢が `[dialogue]` に出る)。

- 巨神が地形にめり込まない・潮殻の乗り場の輪 (`TitanGround`、08 の 2.2〜2.4): `python tools/gen/shots/gen_titan_ground_shots.py` → `SKYABYSS_SHOTS_SEED=4242 ./gradlew runShots -Pscript=tools/shots/titan_ground.txt` → `python tools/sheets/titan_ground_sheet.py` で `docs/review/previews/titan_ground_sheet.png` (前後。開発コマンド `/skyabyss dev titanground <true|false>`・`place tide <x> <z> <yaw>`・`scout`)。自己テストは `SKYABYSS_SELFTEST=1 SKYABYSS_SELFTEST_ONLY="titan ground" ./gradlew runServer` (体積の柱ごとにブロックを数える)。台本の世界の種は環境変数 `SKYABYSS_SHOTS_SEED` で変えられる
- 施設の浮く名札 (`opening/site/FacilityLabels`、35 の 2.1): `bash tools/dev/mc_run.sh runShots -Pscript=tools/shots/facility_labels.txt -PshotsName=facility_labels` (都の 10 枚と鯨見の町・風待の里の市を、係の人から名札の向きの正面と、壁に沿った横から。係の人は観戦の人のそばには立たないので、はじめは創造で待つ)。置き場の検めは自己テスト `facility labels` (設計図だけで 38 枚)。
- 乗り物（ペット）11 体の作り直し（12/23、38 の 5 章）: `python -X utf8 tools/models/mob/pets.py bb|make|sheet <作業フォルダ> [mhb mad mgl …]`（共通の部品は `petkit.py`、Blockbench の手直しは `hand_table.py` が `tools/sources/mount_<id>_mesh/hand_1223.json` に残し、作り直しても消えない）。ゲーム内は `tools/shots/pet_ride_1223.txt`・`pet_traits_1223.txt`、呼んですぐ乗る開発コマンドは `/skyabyss facility mount demo <見た目>`。
- 乗り物の新しい見た目のラフ (38 の 2 章): `python -I tools/rough/lowpoly/mounts2/roughs.py [abyss|moon|sky]` → `docs/review/roughs_mounts2/<題>.png` と案ごとの `<題>_<a|b|c>.png`。部品は `tools/gen/mobs/mounts_lp/mlp.py`。選んだ案は `mounts_lp/<id>.py` へ移して作り込み、`build_all.py` で入れる。

- 1 tick ずつの連続撮影: `shot` は 1 枚に 5 tick ほどかかり、`cmd tick rate` を落としても同じ。世界を `cmd tick freeze` で止め、1 枚ごとに `cmd tick step <n>` → `wait 3` → `shot` で撮り、終わりに `cmd tick unfreeze` (gen_skill_rough_shots.py の assassin())。次の `tick step` は残りの歩みを打ち消すので、n が大きいときは `wait n+3` まで待つ。数 tick で飛び切る矢は、放つ前に freeze する (archer())。

## 生成スクリプトとコミット済みデータの同期 (`tools/audit/check_generators.py`)

`src/main/resources` の `data/` と `assets/*/lang` はコミット済みのデータが正。章の地上・会話・クエスト・伝承・深淵の層などは生成スクリプトを置かないので、データを直接直す。残った生成スクリプトのずれは次で確かめる。

```
PYTHONPATH=tools/lib python tools/audit/check_generators.py                 # 一覧を順に走らせ、最後にコミット済みと違うファイルを出す (一時コピーの中で走る。本物は触らない)
PYTHONPATH=tools/lib python tools/audit/check_generators.py --isolated      # 1 本ずつ別々に走らせ、本ごとに出す (ほかの生成スクリプトが足す分は、その本では足りなく見える)
PYTHONPATH=tools/lib python tools/audit/check_generators.py story_quests --diff   # 名前の一部で絞る / 差分の中身も出す
PYTHONPATH=tools/lib python tools/audit/check_generators.py --list          # 一覧だけ
```

- 比べ方: 改行コード (CRLF/LF) と PNG の再圧縮は無視、JSON はキー順を無視 (`--strict` でバイト列まで)。見る場所は `data/` と `assets/*/lang`。終了コードは 0 (ドリフトなし) か 1。
- 一時コピーを使い回す開発用の環境変数: `SKYABYSS_GENCHECK_DIR` (コピー先。2 回目から速い)、`SKYABYSS_GENCHECK_EXPORT` (ドリフトしたファイルの生成結果の書き出し先)。
- 古い・見ない生成スクリプト (一覧に入れていない。止めたまま残す):
  - `tools/gen/world/gen_titan_volumes.py` — 巨神の立入禁止の体積をメッシュから焼く。メッシュが変わると結果が変わる (`data/skyabyss/titan_volumes/*`)。メッシュを直したときだけ手で走らせる。
  - `tools/gen/ch4/gen_ch4_gear.py`・`tools/gen/abyss/gen_abyss_mobs_a.py` など `docs/review` のラフを読むもの — ラフが無いと走らない (一時コピーに入れていない)。
  - `*_ground_mobs.py`・`gen_weapon_models_v2.py`・`gen_sky_sounds.py` — 採用済みの素材を上書きするので止めてある (`SKYABYSS_ALLOW_REGEN`)。

## ソースの検査 (ゲームを立てずに)

```
python tools/audit/check_lang_keys.py     # コード・データの文字列リテラルの翻訳キーが ja_jp / en_us にあるか (LangSelfTest (4) と同じ規則。偽陽性の許可リストは両方に同じ内容)
python tools/audit/check_band_width.py    # 目的の帯の文が幅 230 px に入るか (ObjectiveBandSelfTest と同じ字幅表。目印の付く目的は距離の札の分を引く)
python tools/audit/check_reach.py         # 設計図と地下の階 (dungeon/*.json) の、上がれない足場 (手すり・箱・地下の木の床)。許す例は ALLOW に理由つきで
python tools/audit/check_stairs.py        # 設計図 (data/skyabyss/opening/*.json) の階段: 床の逆さ・逆向き・並びの食い違い・1 段より高い段・埋まった段・戸口の段・屋根の抜け・角の抜け。--sbd <書き出し> で Java で建てる物 (祠は SKYABYSS_DUMP=shrine_<巨神>) も。都は town.py が同じ規則の fix() で直してから書く
python tools/audit/check_light.py        # 都の街路・広場・階段の明るさ (夜の一番暗い見え方。ブロックの明るさが 4 未満の所を数える)。town.py の street_light が、中心の暗い所の近くの壁に魂の松明・柱の灯りを足す (道はふさがない)
```

自己テストは `SKYABYSS_SELFTEST=1 SKYABYSS_SELFTEST_ONLY=lang ./gradlew runServer` (`lang` と `lang objective band` の二段)。

## 地上の場所を新しい世界で確かめる

- 監査: `run/server.properties` の `level-seed` を変え、`run/world` を消してから `SKYABYSS_SELFTEST=1 SKYABYSS_SELFTEST_ONLY="chapter grounds,build audit" ./gradlew runServer`。地形しだいで指摘が変わるので、2〜3 の種で流す（共有のロックを取る）
- 撮影: `./gradlew runShots -Pscript=tools/shots/ground_sites_qa.txt -PshotsName=ground_sites_qa`（一〜三章の地上の場所を、目の高さと上から。拠点のまわりの場所＝旅の跡・荷車・日記は、この世界には建たない）
- 地上の場所の浮き・くぼみ・漏れは、部品ごとに直す前に、建て終わりの仕上げ `SiteJob.settle()` で直せないかを見る

## 前もって組む土地 (`world/continent/ContinentAuthored`、既定で使う)

- 土地全体: `python -I tools/gen/world/authored/gen_land_dump.py whale` → `SKYABYSS_AUTHORED=0 SKYABYSS_OPENING_SITES=1 bash tools/dev/mc_run.sh runShots -Pscript=tools/shots/land_dump_whale.txt -PshotsName=land_whale`（約 45 分）→ `python -I -u tools/gen/world/authored/land.py whale [tx_tz ...]`（約 7 分）→ `authored/whale/<tx>_<tz>.bin` と `index.json`。比べは `gen_land_shots.py whale` の台本 2 本と `gen_land_shots.py whale sheet`。
- 岩鯨より後の土地は `land.py` の `LANDS` で `style: relief`（書き出しの地面・木・草を列ごと上下させて起伏をつけ、岩山・池・岩の門は `subst` で土地の石に読み替える）。撮る場所は `gen_land_shots.py` が `run/shots/land_<土地>/feats.json` から選ぶ。二つの土地にまたがる区画は、ゲームが列ごとにその地域の土地の列を使う。
- 確かめ（ゲームなし）: `python -I tools/gen/world/authored/check_land.py <土地> ...`（道の 2 段以上・自己テストの穴の見本の所・巨神の体の下と祠の台）。
- 岩鯨の `build_tile` は最後に `_fill_pits` で見える穴と 2 段の段差を土で埋める（町・建物と水のそば・道・巨神の体の下は触らない）。check_land の穴の数には大きな木の幹の真下（見えない）も入る。
- **見どころの情景と小さな自然物** (`polish.py apply` のあと必ず): `python -X utf8 tools/gen/world/authored/scenes.py <区画のフォルダ> <作業フォルダ>`。中で順に、見どころの部品を焼き込み（`bake.py`）→ 大きな情景（`scenes_small.py`・`scenes_new.py`）→ 野の自然物（`wild.py`）→ 灰の地の岩の下の低いすき間を埋める（`lowgap.py`。1 つだけなら `lowgap.py <区画のフォルダ>`）。地面の細部の手直しは `touch.py`（`polish.py` が呼ぶ）、区画の読み書きは `world.py`、ゲームなしの下見は `eye.py`。
- 見どころの部品 (`opening/poi_*.json`) だけを作り直したときは、変わったマスだけ入れ直す: `python -X utf8 tools/gen/world/authored/restamp.py <区画のフォルダ> <前の部品のフォルダ> <部品の名 ...>`（前の部品を先に写しておく）。どちらも `ContinentRegen.VERSION` を上げる。
- 地下のあるダンジョンの入口（見どころ `dungeon_*`）の坑と入口の間は組んだ土地では埋まっている。ゲームが建ったあと一度 `ContinentPois.fixMouth`（印 `mouth_v4`）で部品の地下を置き直す。
- `land.py` は巨神の体の下と祠の広場（`lairs.py`）・生成器の平らに残す所（都・町・船着き場）・章の跡地から 160 を書き出しの地面のまま守り、縁を 16 でなじませる。守る所を変えると岩山などの置き場が土地全体でずれるので、1 枚だけでなく土地全体を組み直す。ゲームが動いている間に組むときは `SKYABYSS_AUTHORED_OUT=<仮の置き場>` で書いてから写す（動いているゲームがあると processResources が失敗する）。
- **全土の仕上げ** (`land.py` のあと。山なみと谷・境目の混ぜ・崖の岩・道の切れ目): `python -u -X utf8 tools/gen/world/authored/polish.py plan|ground|apply <作業フォルダ>`（45 秒＋25 秒＋100 秒。元は git の版 `BASE` から取るので何度流しても重ならない。`land.py` で組み直したらコミットして `BASE` を替える）。土地ごとの山の高さは `SHAPE`、道の切れ目は `PAVE`、守る所は `holds`（変えたら作業フォルダの `prep.npz` を、`survey.py` を変えたら `raw.npz` も消す）。`apply` の 3 つ目に出力先を渡すと仮に書ける。確かめは `check_land.py`、全土の数値は `survey.py <出力.npz>`、撮影は `tools/shots/polish_look.txt`。
  - 斜面の段のそろいは `plan` の最後に `ledges.py` が崩す（岩棚の高さは `st`、登り道は `way`、岩のかたまりの大きさは `chunk` の 3.6）。`plan` の記録の `climb`（道から 1 段ずつで行ける割合）が前より 1% を超えて下がらないこと、`cut off places` が最後に 0 になることを見る。
  - 直したあとは `python -X utf8 tools/gen/world/authored/check_columns.py <作業フォルダ>` (約 60 秒) で、浮いた草花と岩の下の薄いすき間が前の版より増えていないかを全土で見る。
- 区画の頭の `roofs` は、地下の広間の屋根が歩く地面の列（`ContinentAuthored.Tile.roofs`。無いと入口の上の道が穴の底と読まれる）。
- 看板の比べ: `sign_check.py gen` → `SKYABYSS_OPENING_SITES=1 bash tools/dev/mc_run.sh runShots -Pscript=tools/shots/land_signs.txt -PshotsName=land_signs` → `sign_check.py cmp`（元の看板は `run/shots/land_<土地>/dumps` の書き出し。x, z で合わせる）。
- 組み直したあとに後の絵を撮り直すときは、先に `run/shots/land_<土地>_after/saves/land_<土地>_after` を消す（残っていると前の地形のまま）。
- 書き出しの世界で外れの集落が建たないときは、木の房 (歪んだ菌の塊) を地面と見ていないか (`SiteJob.solidGround`) を見る。
- 書き出し `SKYABYSS_AUTHORED=0 SKYABYSS_OPENING_SITES=1 bash tools/dev/mc_run.sh runShots -Pscript=tools/shots/whale_authored_dump.txt -PshotsName=whale_authored` → `python -I tools/gen/world/authored/whale_town.py` → `data/skyabyss/continent/authored/whale_town.sbd`（`index.json` に名前）。ゲームは既定で読む。組む前の世界を書き出す・見るときは `SKYABYSS_AUTHORED=0`。上から見る `preview.py <.sbd> <png>`、比べの台本 `gen_whale_shots.py`、比べ絵 `cmp_sheet.py`。
- 書き出しは観戦者だと見どころが建たない（創造で町に立って待つ）。範囲は `forceload` を 256 チャンク以下ずつ。書き出しの header の `sites` が、建て直さない町・見どころ・祠の記録。

## 地下のダンジョンの層 (`tools/gen/world/dungeon_*.py`)

- 書き出し（そのフォルダで）: `python -X utf8 build_dungeons.py [id ...]`（中ダンジョンと外れの奥。入口の部品も書く）、`python -X utf8 build_mini_dungeons.py`（章の跡地の六つ）。出すのは `data/skyabyss/dungeon/<id>_<1|2|boss>.json`。
- 分担: `dungeon_kit.py` = 彫る・塗る・書く土台、`dungeon_arch.py` = 大きな部屋の部品（`Hall`: 円天井・アーチ・柱・梯子 `ladder`／`ladder_near`・見えない灯り `glow`）、`dungeon_rooms.py` = 層ごとの石の貼り方・形・飾り（`SHAPE`・`DRESS`・`LIGHT`・`ZONES`）、`dungeon_halls.py` = 主の間 14、`dungeon_minis.py` = 小ダンジョンの道中 6。印（`mark`）の座標は遊びの中身が使うので動かさない。
- 手すりのある足場・歩廊には必ず上がる道（`ladder`）を付ける。
- 確かめ: `python -X utf8 tools/gen/world/dungeon_check.py`（約 30 秒）、`python -X utf8 tools/audit/check_reach.py`（上がれない足場）、下見 `dungeon_look.py`、ゲーム内の絵 `tools/shots/dungeon_views_big.txt`・`dungeon_views_mini.txt`。

## 旅の地図の絵 (ブロックを写す。`dev/MapDump` → `tools/gen/world/map/render_map.py`)

- **組んだ土地だけを変えたとき**は書き出しは要らない: `python -X utf8 tools/gen/world/map/from_tiles.py`（区画から `.smap` を直す。約 1 分）→ `python -I tools/gen/world/map/render_map.py --tiles`。
- 書き出し: `bash tools/dev/mc_run.sh runShots -Pscript=tools/shots/map_dump.txt -PshotsName=map_dump`（64 区画、約 20 分。`/skyabyss dev mapdump <名> x0 z0 x1 z1` → `dumps/<名>.smap`）。絵にする: `python -I tools/gen/world/map/render_map.py --tiles`（`textures/gui/map/blocks/all_1024.png` の一枚。4 ブロックで 1 点で、地図はどの縮尺でもこれを使う。道の線は重ねない。出た海の色を `TravelMapScreen.SEA_COLOR` へ）。ゲームで見る: `tools/shots/map_blocks.txt`（`SKYABYSS_OPENING_SITES=1`）。土地を変えたら書き出しからやり直す。

## 構造をデータで確かめる (`dev/StructureDump` と `tools/structure/`)

ブロックを範囲ごとファイル (`.sbd`) に書き出し、Python で図と検査を出す。歩いて回らなくても、穴・行き止まり・水漏れ・看板が分かる。

書き出し (どれか):

```
./gradlew runShots -Pscript=tools/shots/dump_backs.txt                              # 岩鯨・潮殻の背 → run/shots/dump_backs/dumps/*.sbd
SKYABYSS_DUMP=titan_back,tide_back ./gradlew runServer                               # 専用サーバーで書いて止まる → run/dumps/*.sbd (ポートが空いているとき)
/skyabyss dev dump preset <titan_back|tide_back|storm_back>                           # 台本の cmd や RCON から (島が無ければ建てる)
/execute in skyabyss:titan_back run skyabyss dev dump <名前> <x1 y1 z1> <x2 y2 z2>     # 好きな範囲
```

書き出し先は `<ゲームのフォルダ>/dumps/<名前>.sbd` (環境変数 `SKYABYSS_DUMP_OUT` で変えられる)。台本では書き終わるまで `waitdump` で待つ。
`/skyabyss dev arrive <titan_back|tide_back|storm_back>` は到着地点へ到着の向きで移る (台本で撮るとき用)。

図と検査:

```
python tools/structure/check.py run/shots/dump_backs/dumps/titan_back.sbd --out docs/review --prefix structure_titan_back     --goal shrine --goal hub --seed hub --section y=94 --section x=0 --iso-step 1
```

| 出力 (`<out>/<prefix>_`) | 中身 |
|---|---|
| `top.png` / `iso.png` / `sections.png` | 真上から・等角 (南東の上から)・断面 (`--section y=/x=/z=`)。色はブロックの地図の色、水は青 |
| `walk.png` | 歩き始め (`--walk-from`、既定 `arrival`) から歩いて行ける足の位置 (高さで色) と目標の印 |
| `report.txt` | 目標 (`--goal`) に何歩で着くか (着かなければ一番近くまで来た所。終了コード 1)、部屋 (`--seed`) から外への口の一覧、水が広がる見積もり (今流れている水、流れたら埋まる空気。部屋の中の分)、看板の一覧 (lang のキー) |

起点の名前はヘッダにある (`titan_back`: `arrival` `shrine` `hub`、`tide_back`: `arrival` `rest_hub` `rest_g0` …、`storm_back`: `arrival` `hub` `rest_*`)。雷翼の背は `tools/shots/storm_back.txt` で書き出しと撮影を一度にする。`"x,y,z"`、`"x,~,z"` (列でいちばん上の立てる所) でもよい。
歩く決まり (上り 1・下り 3・頭 2 マス・水の中は 1 つ上へ) は背の自己テスト (`TideBackSelfTest.walk`) と同じ。水は実際より多めに出る (バニラは近くの落ち口の方へだけ流れるため)。
部品は `sbd.py` (読む)、`analyze.py` (囲まれた空間と口・歩く・水・看板)、`render.py` (図)。新しく背中の検査を書くときは、自己テストに同じ探索を書き足す前にこれで見る。例は `docs/review/structure_*`。

## lumina-sfx の効果音と BGM の敷き (`tools/gen/lumina/`)

効果音は全部 lumina-sfx (https://github.com/LuminaBench/lumina-sfx、版 81939e5、Node 22.12 以上。音は CC0 の録音から。リポジトリには写さない) の重ね合わせで作る。置き場は `assets/skyabyss/sounds/se/<名前空間>/<出来事>_<n>.ogg`。どの出来事も自分の音を持つ (借り物・バニラの行はない)。台詞の声 (`skyabyss_cinematic`) は対象外。
- 作り直し: `git clone --depth 1 https://github.com/LuminaBench/lumina-sfx <置き場>` → `python -I tools/gen/lumina/build.py <置き場> [--only 名前の一部 ...]`（全部で約 3 分）。聞き比べ `python -I tools/gen/lumina/review.py` → `docs/review/sound_lumina/index.html`。
- 設計: `se_map.py`（種の性格 PROFILES × 動きの型 ACTIONS、1 本ずつは SPECIAL）、`vanilla_map.py`（コードが鳴らしていたバニラの音の代わり `skyabyss:se.<x>`）。長さ・大きさの目安は `targets.json`（初回に古い音から測った値。消すと今の音から測り直してしまう）。
- 決まり: 音を作る元は lumina の音の約款（ゲームに入れて配るのは可、音だけを素材集として配るのは不可。クレジットは不要）。録音はすべて CC0 (`sources/recordings.json`)。大きさは元の音に合わせる（小さい音は元から小さい）。バニラの代わりはコードでよく鳴るもの (5 か所以上) に 2〜3 通り、音階で鳴らすもの (紫水晶・鐘・音符・経験値) は 1 本。
- コードの `SoundEvents.X` は `registry/SeSounds.X` に置きかえ済み (`wire_vanilla.py`。新しくバニラの音を使ったら targets.json に足して build → wire を流す)。土地 (biome) の JSON の `"minecraft:ambient.*"` も build が拾い、`skyabyss:se.ambient_*` に書きかえ済み。見張り・雲の目の場面の消音は `se.` の音もバニラ扱いで消す。
- 出来事を足す: `add_events.py` の EVENTS に名前と字幕を書いて流す (sounds.json・字幕・`MobSounds.java` へ) → se_map.py に PROFILES か SPECIAL を足す → build。画面の音は `client/ui/UiSfx`（音のなかった画面の開け閉め・押し・欄・輪をまとめて。画面を足したら QUIET に名前を足す）、ブロックの音は `registry/ModSoundTypes`（`SoundType.X` の代わり）。
- ありきたりの音を使わない (12/21): 録音のない合成だけの素材と、動画の転換・見出しの決まった音 (title-rise・panel-reveal・whip-cut など) は `se_map.REPLACE`/`CLICHE` で録音の素材に置きかえる (役ごとの組 POOLS から出来事の名前で選ぶ)。電気・光・月・影・時・鐘・癒やし・鼓動は似た録音がないので、別の録音で代えずに `fx.py` が作る（id は `fx:<名>`。実録の爆竹・落雷の粒と GeneralUser GS の生楽器。12/23）。`LUMINA_STRICT=1` で流すと合成の素材が残っていれば止まる。合図・音階の音 (頼み・成長・音符ブロック・鐘・ビーコン) は spec の `notes` で楽器 (GeneralUser GS) を重ねる。敵は `TEXTURE` で材質・属性の手ざわりの層と、名前から決まる高さ・速さの違いを足す。鼓動は `fx:heart`。同じ敵の似た技（溜め・叩き・波など）は `ACCENT` の一枚で分ける。
- 検め: `python -X utf8 tools/gen/lumina/check_se.py`（約 15 秒。欠け・割れ・末尾のぷつり・大きさの外れ・別の出来事なのに似すぎる組）。直したら `build.py … --only`（`=名前空間:出来事` でちょうど 1 つ）で作り直す。
- 新しい曲・合図を足す (12/22): 曲は `tools/gen/music/track_<id>.py` → `build_all.py <id>` → `lumina/music_beds.py <lumina> <id>` (BEDS に敷きを足す) → `MusicTracks.ALL` と `sounds.json` の `music.<id>`。夜の曲は `track_<id>_night.py` で `night.make("<昼の id>", 声, scale)` (昼の和音と旋律を借りる)。合図は `se_map` の SPECIAL に `cue_*` → `sounds.json` と `targets.json` (長さの目安) → `build.py <lumina> --only skyabyss:cue_` → `registry/CueSounds`。
- BGM: lumina-sfx に楽器はないので、曲は今までどおり楽譜 (`tools/gen/music/track_*.py`) から作り、土地の空気 (風・波・火・虫・鳥) をループの層として敷く。`python -X utf8 tools/gen/lumina/music_beds.py <置き場> [<曲> ...]`（曲を作り、検め、敷いて入れるまで。3 曲ずつ同時。曲ごとの層と大きさは `BEDS`）。書く前後に `python -X utf8 tools/gen/music/cliche.py` で、よくある和音の回し・曲どうしの同じ並び・ぶつかりを見る。

## 場面の台詞の声 (`tools/gen/sound/gen_cinematic_voice.py`)

台詞の「声のようなもの」(言葉にならないつぶやき。自前の合成) を作る。仕様は `docs/design/20_cinematics.md` の 5 章。

```
python tools/gen/sound/gen_cinematic_voice.py --install [--style a|b|c]   # 全台詞の .ogg と sounds.json を src に書く (既定 a。いまの様式は voice_style.txt (l2)。足すときは必ず --style l2 を付ける)
python tools/gen/sound/gen_cinematic_voice.py --check                      # 全台詞にクリップ・音の登録があるか、長さが表示時間に収まるか
python tools/gen/sound/gen_cinematic_voice.py --review                     # 3 様式の見本を docs/review/voice/ に (選定ページ。テンプレートは tools/sheets/voice_review_template.html)
```

入力は `src/main/resources/assets/skyabyss_cinematic/voice_manifest.json` (台本の台詞の一覧)。台本を変えたら、環境変数 `SKYABYSS_DUMP_VOICE=<そのパス>` を付けて `SKYABYSS_SELFTEST=1 SKYABYSS_SELFTEST_ONLY=cinematic ./gradlew runServer` を一度流して書き直し、`--install` する (自己テスト `SELFTEST cinematic` が、一覧・sounds.json・.ogg が台本と合っているかを見る)。書く先は `skyabyss_cinematic/sounds/voice/` と `sounds.json` と `voice_style.txt` だけ。

## 技の木の線 (`tools/gen/skill_tree/trim_links.py`)

職の木の `requires` は星座に描く線と同じ (最初が星座の親、残りはときどき足す線)。木の JSON を手で直したら `python -I tools/gen/skill_tree/trim_links.py` で線をそろえる (`--check` は確かめるだけ)。`gen_trees_v3.py` の書き出しからも呼ぶ。

## 採用版の生成元 (実行してよい)

キューブの geo (`geo/entity/<名>.geo.json`・`textures/entity/<名>.png`) を書く生成元は、流したあと `python tools/dev/cube_geo.py out` で `tools/sources/geo_cube/` へ出す (ゲームは低ポリのメッシュから作る点の模型で描く。キューブの geo は骨の位置の元)。武器・防具は `tools/models/x32/` の模型が先 (上の「武器の低ポリメッシュ」)。

| 素材 (`src/main/resources/assets/skyabyss/` 以下) | 生成元 | 備考 |
|---|---|---|
| `textures/item/*.png` (32x32)、`textures/block/*.png` | `rough/items_blocks_32.py` | 作り直すときは一時フォルダに書き出し、採用した物だけ src へ手でコピーする |
| 岩鯨: `geo/entity/stone_whale{,_mid,_far}.geo.json`、`textures/entity/stone_whale{,_glowmask}.png`、`animations/entity/stone_whale.animation.json` | `tools/install/install_stone_whale.py` | 実行しても今の素材と同じ物ができる |
| 潮殻の巨神: `geo/entity/tide_shell{,_mid,_far}.geo.json`、`textures/entity/tide_shell{,_glowmask}.png`、`animations/entity/tide_shell.animation.json`、`sounds/tide/*.ogg` | `tools/install/install_tide_shell.py` (形の元は `rough/tide_shell_titan.py` の案 B。珊瑚の LOD の塊・塔・段々の庭は install 側で足す)、音は `tools/gen/lumina/build.py` (lumina-sfx。置き場は `sounds/se/`) | 同じ物ができる (ogg はバイト列だけ毎回変わる)。確認用の絵は `docs/review/tide_shell_roughs/install/`。アニメの角度は `tools/install/install_tide_shell.py` の `ANIM` に意図した向きで書く (GeckoLib の符号はスクリプトが直す) |
| 潮殻の背の島 (低ポリ案 B「段になった珊瑚礁の島」をブロックにした亀、08 の 3.2・3.8節): `data/skyabyss/tide_back/turtle.bin` | `tools/gen/mobs/gen_tide_back_turtle.py` (形は `tools/lib/lowpoly_tide_voxel.py` が案 B の近景メッシュから作る格子。材料はアトラスの色にいちばん近いバニラのブロック。置き方・体の中・腹の板は共通の `tools/gen/items/gen_back_shape.py` の turtle。`--preview` で上・横・正面の色の地図)。構造の書き出しとメッシュの並べ描きは `tools/sheets/tide_back_b_views.py` | 同じ物ができる。変えたら配置の版 (`TideBackLayout.LAYOUT_VERSION`) を上げる |
| 潮殻の背の敵: `geo/entity/{coral_thrall,reef_scuttler,bubble_puffer}.geo.json`、`textures/entity/<名前>{,_glowmask}.png` (珊瑚憑きは `_statue` も)、`animations/entity/<名前>.animation.json`、銛 `geo/gear/coral_spear{,_statue}.geo.json` など | `tools/install/install_tide_mobs.py` (形の元は `rough/tide_mobs_v2.py` の A 案。頭と泡吹きの目を変えた) | 同じ物ができる。`--eyes original` で泡吹きの目をラフ A に戻す。目の比較は `docs/review/tide_shell_roughs/bubble_puffer_eyes.png`、確認用の絵は `docs/review/previews/tide_mobs/` |
| 雷翼の背の敵: `geo/entity/{feather_warden,static_moth,thunder_supplicant}.geo.json`、`textures/entity/<名前>{,_glowmask}.png` (雷蛾は帯電で足す光 `static_moth_charge.png` も)、`animations/entity/<名前>.animation.json`、鉤槍と杖 `geo/gear/{hooked_glaive,supplicant_staff}.geo.json` など | `tools/install/install_storm_mobs.py` (形の元は `rough/thunder_mobs.py`。既定は 12 の 14 章の推奨 羽守 B・雷蛾 B・雷乞い C、`--warden/--moth/--supplicant a\|b\|c` で選び直せる。面の隠れは同じ骨の中だけで数える) | 同じ物ができる。確認用の絵は `docs/review/previews/storm_mobs/` |
| 雷翼の背の敵の音 `sounds/storm_mobs/*.ogg` と `sounds.json` の 18 行、スポーンエッグのモデル | `tools/gen/mobs/gen_storm_mob_assets.py` | 同じ物ができる (ogg はバイト列だけ毎回変わる)。`sounds.json` は自分の行だけ書き直す |
| 余燼の背の敵: `geo/entity/{ash_thrall,ember_moth,cinder_roller}.geo.json`、`textures/entity/<名前>{,_glowmask}.png` (灰被りは燃え上がった姿の `ash_thrall_flared` も)、`animations/entity/<名前>.animation.json`、火掻き棒 `geo/gear/ash_poker.geo.json` など。音 `sounds/ember_mobs/*.ogg` | `tools/install/install_ember_mobs.py` (形の元は `rough/ember_mobs_{thrall,moth,roller}.py` の A 案。`--option thrall=c` などで差し替え。アニメの姿勢の重なりも検査する。約 2 分)、音は `tools/gen/lumina/build.py` (lumina-sfx。置き場は `sounds/se/`) | 同じ物ができる (ogg はバイト列だけ毎回変わる)。確認用の絵は `docs/review/previews/ember_mobs/`、ゲームの中は台本 `tools/shots/ember_mobs.txt` (13 の 18 章) |
| モブの鳴き声・足音・攻撃音 (岩鯨の背の番兵たち・各心臓の被弾・背の敵の足音): `sounds/mobs/*.ogg` | `tools/gen/lumina/build.py` (lumina-sfx。置き場は `sounds/se/`) (登録は `registry/MobSounds`、`sounds.json` は末尾の行) | 同じ物ができる (ogg はバイト列だけ毎回変わる) |
| 余燼の中ボス 灰の鍛え手: `geo/entity/ash_smith.geo.json`、`textures/entity/ash_smith{,_glowmask,_glowmask_white}.png`、`animations/entity/ash_smith.animation.json`、大鎚・火箸 `geo/gear/{smith_hammer,smith_tongs}.*` (受け口 socket_main / socket_off に付く別モデル)、ボスバー `textures/gui/boss/ash_smith_{frame,notches,icon}.png`。音 `sounds/ember_smith/*.ogg` と `sounds.json` の ash_smith_* の行 | `tools/install/install_ember_smith.py` (形の元は `rough/ember_smith.py` の案 A 鞴の巨人。`--option b\|c` で差し替え。基のテクスチャを持ち上げ、白の発光とバーも作る。アニメの姿勢の重なりも検査する。約 2.5 分)、音は `tools/gen/lumina/build.py` (lumina-sfx。置き場は `sounds/se/`) | 同じ物ができる (ogg はバイト列だけ毎回変わる)。確認用の絵は `docs/review/previews/ember_smith/`。体を前へ倒す技では、腹・前掛けが脚の箱に数単位食い込む (姿勢の検査が数える。リグの限界) |
| 天の鍵 `textures/item/sky_key.png`、場面の音 `assets/skyabyss_story/sounds/*.ogg` と `sounds.json` (14 の 4 章) | `tools/gen/story/gen_story_assets.py` (`--option A\|B\|C`、既定 C。比較は `docs/review/sky_key_roughs/compare.png`) | 同じ物ができる (ogg はバイト列だけ毎回変わる) |
| 潮殻の背の敵の音 `sounds/tide_mobs/*.ogg`、泡 `textures/entity/bubble_shot.png`、素材の絵 `textures/item/{tide_shell_shard,tide_dried_shell,bubble_sac}.png` (仮) | `tools/gen/mobs/gen_tide_mob_assets.py` | 同じ物ができる (ogg はバイト列だけ毎回変わる) |
| 心臓: `geo/entity/stone_whale_heart_p1..p3.geo.json`、`textures/entity/stone_whale_heart_p*`、`animations/entity/stone_whale_heart.animation.json` | `tools/install/install_heart_v4.py` (形の元は `tools/sources/heart/`。`rough/boss_v4.py` の A 案) | |
| 射手: `geo/entity/rib_archer.geo.json`、弓の `geo/gear/rib_archer_bow.geo.json` など | なし (今の geo が正本) | 直すときは geo とアトラスを直接編集する |
| 番兵長: `geo/entity/whalebone_captain.geo.json` / png / glowmask / animation | なし (今の geo が正本) | 直すときは geo とアトラスを直接編集する |
| 苔這い (苔芋虫 B 案): geo / png / glowmask / animation | `tools/install/install_moss_crawler_b.py` (形の元は `rough/smooth_mob2.py` の `opt_b`。ラフの出力 `docs/review/smooth_mob_roughs2/moss_crawler/b/` も更新する) | 同じ物ができる |
| `textures/gui/sky_vignette.png` | `tools/gen/ui/gen_vignette.py` | 同じ物ができる |
| `textures/font/element.png`、`font/element.json`（技の属性の記号） | `tools/gen/ui/gen_element_glyphs.py` | 同じ物ができる |
| 成長: `textures/gui/growth/{status,hud}.png`、`sounds/rpg/level_up.ogg` | `tools/gen/items/gen_growth_assets.py` | 同じ物ができる (ogg はバイト列だけ毎回変わるが、音は同じ)。画面の配置を変えたら `GrowthScreen.java` と値をそろえる |
| 見る者: `geo/entity/watcher.geo.json`、`textures/entity/watcher{,_glowmask,_glint}.png`、`animations/entity/watcher.animation.json` | なし (今の geo が正本) | 直すときは geo とアトラスを直接編集する |
| `sounds/prologue/*.ogg` (見る者の音) | `tools/gen/lumina/build.py` (lumina-sfx。置き場は `sounds/se/`) | 同じ物ができる |
| 技: `textures/gui/skill/{icons,skills}.png`、`textures/particle/{rune_spark,sky_mote}_*.png`、`particles/*.json`、`sounds/rpg/skill/*.ogg` | `tools/gen/ui/gen_skill_assets.py` | 同じ物ができる (ogg はバイト列だけ毎回変わる)。アイコンのラフ 3 案と比較画像は `docs/review/skill_icons_roughs/`、採用は `ADOPTED`。`--roughs` なら docs にだけ書く。画面の配置を変えたら `SkillScreen.java` と値をそろえる |
| 共鳴の炉の画面: `textures/gui/forge/forge.png` (左右の板・つまみ・印・候補の札、2 倍密度) | `tools/gen/items/gen_forge_assets.py` | 同じ物ができる。画面の配置を変えたら `ResonanceForgeScreen.java` と値をそろえる |
| 旅袋の画面: `textures/gui/pouch/pouch.png` (画面・枠 3 種・「？」・ボタン 3 状態・輪の札と中心、2 倍密度。装飾の画面と同じ作り。`--preview` で `docs/review/_gallery_pouch/pouch_screen_preview.png`) | `tools/gen/items/gen_pouch_assets.py` | 同じ物ができる。画面の配置を変えたら `PouchLayout.java`・`PouchScreen.java` と値をそろえる。つまみは装飾の画面の素材を使う (`tools/gen/items/gen_accessory_assets.py`) |
| 語り部・鯨追い: `lowpoly/{storyteller,whale_chaser}.json`、`textures/lowpoly/{storyteller,whale_chaser}.png`、`animations/entity/{storyteller,whale_chaser}.animation.json`、顔 `textures/gui/npc/face/{storyteller,whale_chaser}_<表情>.png` | 今の素材が正本 (顔は `tools/gen/mobs/gen_portraits.py` の案 A) | |
| 係の人・町の人・生き残り・旅の職人 (人ごとの形。NPC v2): `lowpoly/npc_<名>.json` (+ 持ち物 `_prop_*`)、`textures/lowpoly/npc_<名>.png`、`geo/entity/npc_<名>_lowpoly.geo.json`、`animations/entity/npc_<名>.animation.json` | `python -I tools/rough/lowpoly/npc2/build.py <名>` → `python -I tools/install/install_npc2.py <名>` (人の表は `rough/lowpoly/npc2/cast*.py`) | 同じ物ができる (決定的)。町の案内人の体と肖像は `tools/install/install_town_guide_body.py` で都の案内人から写す |
| 会話の肖像 (NPC v2 の人): `textures/gui/npc/face/<肖像名>_<表情>.png` | `python -I tools/gen/mobs/gen_portraits_v2.py --install <名>` (人のメッシュから描く。背景の色の表 `BG` もここ) | 同じ物ができる。人を足したら必ずこれで描く |
| 1章の空 雲の目: `textures/environment/sky_eye/{sclera,iris,lid,lid_glow,patch}.png` | `rough/sky_eye.py --install` | ラフ 3 案と夜空の比較は `docs/review/sky_eye_roughs/`、採用は `CHOSEN` (今は b 月蝕の瞳)。`--install` なしなら docs にだけ書く。描画の割合を変えたら `CloudEyeRenderer.java` と値をそろえる |
| `sounds/sky_ch1/*.ogg` (削られた山頂・雲の目の音) | `tools/gen/lumina/build.py` (lumina-sfx。置き場は `sounds/se/`) | 同じ物ができる (ogg はバイト列だけ毎回変わる) |
| 巨神での移動: `textures/item/stone_whale_call.png`、`textures/block/titan_waymark_{front,side,base,cap}.png`、`textures/gui/travel/chart.png`、`sounds/titan/travel/*.ogg` | `tools/gen/world/gen_titan_travel_assets.py` | 同じ物ができる (ogg はバイト列だけ毎回変わる)。ラフ 3 案と比較画像は `docs/review/titan_travel_roughs/`、採用は `ADOPTED_CALL` / `ADOPTED_MARK`。`--roughs` なら docs にだけ書く。画面の配置を変えたら `TravelMapScreen.java` と値をそろえる |
| 章の導き (鼓動守): `textures/item/heartbeat_ward.png` (32x32。鼓動守の 4 種は同じ絵)、`models/item/heartbeat_ward_<巨神>.json` | `tools/install/install_whale_road_assets.py` (鼓動守 A。元は `docs/review/ch1_roughs/icons/pulse_ward_a_32.png`) | 同じ物ができる。`tools/gen/story/gen_guide_placeholders.py` は仮の絵で上書きするので流さない (`--force` のときだけ書く) |
| 言伝ての板: `models/block/message_board.json`、`models/item/message_board.json`、`blockstates/message_board.json`、`textures/block/message_board_*.png` (32x32) | `tools/gen/story/gen_message_board.py` | 採用は既定で A。`--option B` などで別案に差し替えられる。ラフ 3 案と比較画像は `docs/review/board_roughs/`。`--roughs-only` なら docs にだけ書く |
| 二〜四章の土地のメイン (`docs/design/42` の 2 章): 新しい頼み `quest/ch2〜ch4/*.json`・足し書きの会話 `dialogue/ch2〜ch4/land_*.json`・日英の文 (`skyabyss_ch2〜ch4`・`skyabyss_story`)、既存の頼みの依頼主・始まり・報酬の経験値の直し | `python -X utf8 -I tools/gen/story/gen_land_mains.py` (`--check` で差分だけ数える) | 何度流しても同じ。手で直した頼みのキーも上書きするので、文を変えるときはスクリプトを直す。章のクエストの経験値の総量は自己テスト `xp table`・`xp budget` が見る |
| 序盤の構造物 (野営地・鐘の宿り・積み石・巨大な足跡・巨神の骨・骨の石板): `data/skyabyss/opening/{camp,shelter,cairn,footprint,ribs,slab}.json` (ブロックの配置・印・地形の整え方。ゲームの `opening/site/Blueprint` が読む) | `rough/opening_sites.py --install` (ラフ 3 案と比較画像は `docs/review/opening_site_roughs/`。採用は 野営地 A・宿り A・足跡 A・骨 B。`--option <場所>=<a\|b\|c>` で差し替え。`--install` なしなら docs にだけ書く) | 同じ物ができる (決定的)。配置の検査は `/skyabyss dev opening dump <種類> <番号>` で書き出して `tools/structure/check.py` |
| 岩鯨の背の島 (低ポリ案 C をブロックにした鯨、02 の 3.1 章): `data/skyabyss/titan_back/whale.bin` | `tools/gen/items/gen_titan_back_whale.py` (形は `tools/lib/lowpoly_whale_voxel.py` が案 C の近景メッシュから作る。`--fit` で部屋と殻の距離、`--preview` で上と横の色の地図)。構造の書き出しとメッシュの並べ描きは `tools/sheets/whale_back_c_views.py` | 同じ物ができる。変えたら配置の版 (`TitanBackLayout.LAYOUT_VERSION`) を上げる |
| 余燼の背の体 (低ポリ案 C「皮が岩になる火蜥蜴」をブロックにした火蜥蜴、13 の 3.2 章): `data/skyabyss/ember_back/body.bin` | `tools/gen/items/gen_ember_back_body.py` (形は `tools/lib/lowpoly_ember_voxel.py` が案 C の近景メッシュから作る。`--preview` で上・横・前の色の地図、`--cache` で `rough/_ember_back_body_cache.npz`)。メッシュとの並べ描きは `--cache` のあとで `tools/sheets/ember_back_c_views.py` | 同じ物ができる。変えたら配置の版 (`EmberBackLayout.LAYOUT_VERSION`) を上げる |

雷翼の背の鳥: `data/skyabyss/storm_back/bird.bin` は `python tools/gen/items/gen_back_shape.py bird [--preview]`。形・骨は `install_thunder_wing.build_grid()`、材料は低ポリ案 A の近景メッシュ (`tools/lib/lowpoly_thunder_voxel.py` が体積化。`recolor` で近いセルの材料を写す)。変えたら `StormBackLayout.LAYOUT_VERSION` を上げる。ブロックの鳥と案 A のメッシュの並べ描きは `tools/sheets/storm_back_a_views.py` (`SKYABYSS_DUMP=storm_back ./gradlew runServer` で書き出した `.sbd` を渡す)。

`rough/boss_v4.py`、`rough/sentinel_v4.py`、`rough/voxel.py`、`rough/build_gallery.py` は `src/` を読むだけで書かない。
`rough/` の `boss.py`、`stone_whale*.py`、`weapons.py`、`items_blocks*.py` は、今の入れる道具が部品として読む。

## 作り直しの元データ (`tools/sources/`)

ラフのうち、生成スクリプトが入力に使う物だけをここに残す。

| 場所 | 中身 | 使うスクリプト |
|---|---|---|
| `sources/weapons/<item>/voxels.npz` | 武器 3 種の採用案 (B) の立体 | `tools/gen/items/gen_weapon_models_v2.py` |
| `sources/weapons/<item>/old_icon.png` | 古い 16x16 アイコン (`SKYABYSS_COPY_OLD_ICONS=1` のときだけ使う) | `tools/gen/items/gen_weapon_models_v2.py` |
| `sources/heart/phaseN.{geo.json,tex.png,glow.png}` | 心臓 3 段階の採用案 (A) | `tools/install/install_heart_v4.py` |

確認用の絵 (`install_*`、`tools/gen/items/gen_weapon_models_v2.py` が書く) は `docs/review/previews/` に出る。git には入れない。

## UI のラフをマイクラの字で描く (`tools/rough/ui_rough_1130.py`)

字の素材は手で取り出す: `ascii.png` は `~/.gradle/caches/neoformruntime/artifacts/minecraft_1.21.1_client.jar` の `assets/minecraft/textures/font/`、unifont は `~/.gradle/caches/neoformruntime/assets/indexes/17.json` で `minecraft/font/unifont.zip` と `unifont_jp.zip` の hash を引き、`assets/objects/<頭 2 字>/<hash>` の zip から hex を出す（日本語は jp の字で上書きして一つの `.hex` に）。その二つを置いたフォルダを `--font` に渡す。

## ラフの片付け

採用が決まった要素のラフは、その都度片付ける。残すのは次の物だけ。

- 生成スクリプトが入力に使う物 (`tools/sources/` へ移す)
- ユーザーがまだ選んでいない案 (`docs/review/*_roughs/`)。選ばれたら、比較画像 1 枚と選定理由 (書類) だけ残し、ほかは消す
- 取り込みの道具 (`tools/install`・`tools/gen`) が今読む物 (選んだ案の出力)。見比べの絵・撮影の絵 (`sheet`・`preview`・`ingame`・`before`/`after` など) と、どの道具も読まない場所は消してよい

下の `_roughs/` を書くスクリプトは、どれも `docs/review` のラフを入力に読まない (`--install` も、その場で作った案を書き出す)。消したラフはスクリプトを動かせば作り直せるので、`tools/sources/` へ移した物はない。


生成元のないもの (今の `src/` が正本): 番兵 (`bone_sentinel`) と盾、`textures/item/3d/bone_spike_arrow.png`、`sounds/**/*.ogg`。

## 消えた内容を含む残りの生成物 (流す前に外す)

流すと消えた素材・場所を作り直す / 飛ぶので、次の箇所を外してから流す。
- `tools/gen/mobs/gen_anemone_art.py`: 光るイソギンチャクの品の絵 (`item_{a,b,c}`) は生きているが、灯りの台の絵 (`pedestal_*`・`anemone_bloom`) は消えた。台の部分を外す。
- `tools/shots/whale_fix2.txt`・`whale_scale.txt`・`whale_board.txt`・`storm_scale.txt`・`storm_scale2.txt`: 室内の場所 (東の翼・肋・眼・回路・炉など) へ飛ぶ行があれば外す。

## 止めてあるもの

| スクリプト | 上書きしてしまうもの | 代わり |
|---|---|---|
| `tools/gen/lumina/build.py` (lumina-sfx。置き場は `sounds/se/`) (音の部品として多くの生成が読む。単体で流すと) | `sounds/sky/*.ogg` | なし (今の src が正本) |
| `tools/gen/items/gen_gear_freedom_assets.py` の芯とルーンの絵 (欠片の絵はいつも書く) | あとで描き直して採用した芯・ルーンの絵 | なし (今の src が正本) |
| `tools/install/install_tide_gear.py`・`tools/install/install_storm_gear.py`・`tools/gen/items/gen_ember_items.py` (潮殻・雷翼・余燼の装備) | `models/item/<品>.json` と `textures/item/<品>.png` | 武器の模型は `tools/models/x32/` (look5)、持ち方は `tools/lib/weapon_display.py`。今のアイコンは後の取り込みで描き直した物 |
| `tools/install/install_armor_v2.py` (4 巨神の立体防具) | `geo/armor/<名前>_armor.geo.json` と、3D から描き直した防具のアイコン | 防具の模型は `tools/models/x32/` (look5 の `armor_pass.py`) |

装備と立体防具の 2 行 (4 本) には止めの仕掛けが無いので、流さない。

`tools/gen/items/gen_weapon_models_v2.py` も止めてある。武器 3 本の `models/item/{whalebone_greatsword,captain_pike,waterway_fang}.json` と
パレット `textures/item/3d/*.png` (16x16) の生成元で、`SKYABYSS_ALLOW_REGEN=1` を付ければ今と同じ物ができる。
古い 16x16 アイコンでの上書き (`write_icon`) は、さらに `SKYABYSS_COPY_OLD_ICONS=1` を付けたときだけ行う。

## ゲームの重さを測る (FPS・MSPT・区画の読み込み)

- 本番の jar で: `./gradlew jar` → `build/libs` の jar を `~/skyabyss_prod/client/mods` へ → `rm -rf ~/skyabyss_prod/client/saves/perf` → `python -X utf8 tools/dev/prod_client.py ~/skyabyss_prod/client --script tools/shots/perf_prod.txt --perf`（新しい大陸の世界・町・遠くへ跳ぶ・ボス 2・敵 24・技・HUD・地図・技の画面。約 4 分）。
- 結果は `~/skyabyss_prod/client/shots/perf_prod/shots.log` の `PERF` の行（ms/frame・fps・p99・最悪のフレーム・`mspt`（tick の頭から Post の尻まで）・`tiles`（作り込んだ地形の区画を読んだ数と ms）・描いた数）と `PERF world_create`（世界に入るまでの ms）。ゆれが大きいので 2 回流して見る。
- 台本の手順: `perf <tick> <名前>`、技を撃ちながらなら `perfstart` … `perfend <名前>`。`--perf` のときは、その間だけ Flight Recorder の記録 `perf_<名前>.jfr` を書き、台本の `cmd` は隠した開発用のコマンドも通す（`CommandGate.inside`。遊ぶ人の側は変わらない）。
- どこが重いか: `python -X utf8 -I tools/dev/jfr_top.py <perf_名前.jfr>` → スレッドの組（render・server・worker）ごとに self の上位と、この mod の関数の inclusive の上位、鍵の取り合いの待ち。
- 開発環境の区間ごとの計測は `dev/Prof`（`-Dskyabyss.prof=true` か `SKYABYSS_PROF=1`、台本の `prof`。見本 `tools/shots/perf_scene.txt`）。
- 分かった癖: `GuiGraphics.fill` は `drawManaged` の外だと 1 回ごとに描くので、画素を重ねる UI は `PlaceSkin.batch` で包む。サーバーの毎 tick・数秒ごとの仕事から `ContinentMap.surface` を大陸じゅうへ引くと、区画（xz で 1 つ 50 ms 前後）を開き直すので覚えておく。

## 自己テスト

- 自己テストのサーバーや撮影のゲームが動いている間は、`src/` を直してからビルドや次の撮影を始めない（資源の置き場 `build/resources` が書き直され、動いているゲームから lang などが一瞬消えて段が落ちる）。
`bash tools/dev/selftest_fresh.sh ["<段>"]` で新しい大陸のワールドに流す (全段で 20〜30 分。最後に `[selftest_fresh] SELFTEST PASSED / FAILED` のまとめを出し、落ちた段があれば終了コード 1。段の絞り方は下の「開発の速い回し方」)。この書類の `SKYABYSS_SELFTEST=1 … ./gradlew runServer` も、`bash tools/dev/mc_run.sh runServer` (枠を通す) で流す。
入口は `src/main/java/jp/revati/skyabyss/SelfTestRunner.java`。段を 1 tick に 1 つずつ流し、重い段のあとはサーバーが追いつくのを待つので、`max-tick-time` は既定の 60000 のままでよい。ログの `SELFTEST <名前> PASSED / FAILED` を見る (全部済むと `SELFTEST runner: all steps done`。サーバーは段が落ちても 0 で終わるので、合否は FAILED の行で数える)。`SELFTEST runner:` の行に段ごとの時間。

## 装備まわりの文と絵

- メッシュの穴・向き違いを直す (mesh_audit の open / wind): `bbpass.py prep <id> <work>` → `look5/fixmesh.py <work>/<id>_mesh.json`（面の向きをそろえる・ねじれた四角を直す・開いた輪に真ん中の頂点からの扇でふた）→ Blockbench で place_mesh → `bbpass.py done <id> <work> --edited`（足した面の UV は同じ頂点の元の面から）。並びの崩れた部品は作り直して `--rebuilt <名>`（例 `coil_rebuild.py`）。`bb_import.py` は書き出しのねじれた四角を周を回る並びにして取り込む。
- 箱の面の重なり・突き抜けを直す (model_check の気づき、12/14): `look5/fix_plan.py open <id> <work>`（正本の写しを Blockbench で開き、直しの一覧を出す。`--set 名.to.y=値` で手の直しも入れる）→ Blockbench の modify_cube（id は uuid）→ export_model で `<work>/in_<id>.bbmodel` へ上書き → `fix_plan.py apply <id> <work>`（決めた箱だけが動き、UV・絵・メッシュが元のままかを確かめて取り込む）。弓は続けて `fix_plan.py pulls <id>`。祠の 6 品は `*_parts.py` を直して `build_shrine.sh`。終わりに `fix_plan.py tidy --write`（画素の同じ絵を元へ戻し、look の UV を 4 桁に丸め、正本の絵の置き場所の覚え書きを元へ戻す）。
- 低ポリの敵・巨神のメッシュ (`lowpoly/<名前>.json`) の頂点を Blockbench で直す (12/14): `python -I tools/models/mob/lowpoly_bb.py out <名前> <直す骨,...> <出力.bbmodel> [見るだけの骨,...]` → `open` → move_mesh_vertices → export → `back <名前> <書き出し.bbmodel> <直す骨,...> <out の .map.json>`（頂点の位置だけを戻す。頂点の数が変わると止まる）。巨神の `lowpoly/<巨神>*.json` は入っているものが正本（10/20・11/08・12/14 に直接直した。`install_lowpoly_titans.py` で元のラフから入れ直すと消える）。心臓・ペットは正本が別（`*_hand*.bbmodel` → `lordmesh.py make`）なのでこの道具を使わない。
- ペットの設計と正本の差 (12/15): `python -I tools/models/mob/hand_table.py cmp <短い名> <正本.bbmodel>[,<置き換え>...]`（終わりの行が 0 なら同じ。今は 11 体とも 0）。Blockbench で動かした頂点は `... hand_table.py make <短い名> <mount の id> <正本,...>` が `tools/sources/mount_<id>_mesh/hand_1215.json` に書き、`<短い名>_gen.build()` がそれを読む（鱏 msr・山猫 msl は設計がそのまま正本と同じなので表なし）。設計から作り直しても手直しが残る。形を変えて頂点の数が変わった部品は build が止まる → 手直しをやり直して make で表を作り直す。表を初めて使う設計には `HAND = ...` と build の読み込み（`mwc_gen.py` と同じ形）を足す。 表は頂点の位置そのものを持つので、表のある部品の設計を変えたら `make` し直す（表に入れた「表なしの形の合計」と合わなければ、設計の `build()` が止まって知らせる）。
- 技・敵の攻撃の見た目 D の模型 (`look/d/`) は裏を切らずに描く 2D の板なので、mesh_audit は平らな塊と辺の 4 割以上が開いた板の塊を水密に数えない (`flat_ok`)。箱は今までどおり見る。
- 防具の模型 (一組 1 つ): Blockbench で群 8 つ (armorHead … armorLeftBoot) の下に箱を置いて書き出し → `tools/models/x32/look5/armor_pass.py prep|done` (色は `armor_palettes.py`、箱の名前の頭 b_/c_/k_/d_/g_ で素材)。下見 `tools/gen/pixel/armor_view_big.py` (`AV_SCALE`/`AV_CY` で引き)、ゲーム `armor_shots.py <組...>` → runShots、一覧 `armor_overview.py <撮影名> <出力>`。
  - 防具の一式を近くから撮る: `runShots -Pscript=tools/shots/armor_set_close.txt`（防具立てに一式、前・斜め前・横・斜め後ろ・後ろ。組の名前は台本の stone_whale を置き換える）。
  - 手で組むときの数値: `tools/models/x32/look5/armor_calc.py end|seg|mem`（節の継ぎ目・2 点を渡す棒・畝の間の板。数値を出すだけ）。八角の輪・円錐の壁は `armor_ring.py`、平面の円弧を棒の節でつなぐのは `armor_arc.py`、右の箱の並び（JSON）を左へ返すのは `armor_mirror.py`（どちらも place_cube に渡す数値を出すだけ）。見せる絵: `tools/gen/pixel/armor_sheet.py <出力> "<見出し>=<撮影の絵のフォルダ>:set|player" ...`。
  - 2D の絵の板: 名前に `pic_<絵>` を入れた厚み 0 の板（north の面だけ塗る。後ろへ向けるなら Y 180°）。絵は `tools/models/x32/look5/armor_pics.py` の PICS（banner・wisp・ring・orbit・chime・wing・radiance・halo）。名前を `_glow` で終えると光る。後光・背の絵・エピックの紋は `armor_pics_more.py`（PICS に足される）。塗りの絵の大きさは prep の出力（128/256/512）を見て、通しの create_texture はその大きさ・uv は 2 倍。
  - 背の 3D の飾りを絵の板に替える: 板だけを置いた Blockbench の書き出しを prep に足し、外す箱は `'-<正規表現>'`（外した名前を出す）。背の飾りの段は エピック = 小さな紋・ヒロイック = 大きな絵・神器 = 大きな絵＋頭の後ろの後光＋aura_glow。
  - 背に垂らす外套・裳裾は、上端を原点に X を**マイナス**に回す（Blockbench の X プラスは原点より下を -z へ倒すので、裾が体や脚の中へ入って見えなくなる）。外套の上の飾りも同じ原点・同じ回転で。
  - はみ出しの確かめ: `python -X utf8 -I tools/gen/pixel/armor_skin_cover.py <組の.bbmodel>`（立ち姿で体の表面から外へ光線を出し、どの板にも当たらない所を出す。0 が合格）。プレイヤーに着せた姿（待機・歩き・しゃがみ・見上げ／見下ろし）は `tools/shots/armor_player_check.txt`（item replace の 4 行を組に合わせる）。
  - Blockbench (MCP) で前の案に戻る: `trigger_action switch_tabs`（`confirmEvent {"shiftKey": true}` で 1 つ前のタブ）→ `get_project_info` で名前を確かめる。prep は raw を複数受け取るので、兜だけ・胴だけの raw に分けてよい（同じ名前の箱は不可）。
- `python tools/gen/items/gen_resonance_shards.py` : 巨神ごとの共鳴の欠片の絵 4 枚 (`textures/item/resonance_shard_<巨神>.png`。共通の欠片の色味を替える)。03 の 2.2節

### 上から落ちる影 (空の影・巨神の影。`client/sky/OverheadShadow`、設計書 06 の 2.4)

画素ごとに世界の位置で掛ける影の確かめ。台本 `tools/shots/overhead_shadow_pass.txt` (動かない空の影を `skypass` で置き、形を `skycircle` の円にして、影の下・屋根の下・木の下・戸口・影の縁を撮る) と `overhead_shadow_whale.txt` (家と木の上に岩鯨を浮かべる)。`_off` の台本は `overheadshadow off` = 昔の地面の板 (before)。台本の手順: `overheadshadow on|off`、`skypass <x> <z> <dirX> <dirZ>|off`、`skycircle <x> <z> <半径>|off`。同じ世界 (`overhead_shadow_pass`) を使い回す (`-PshotsName=osp`)。世界の新規作成は重くて固まることがあるので、固まったら java を PID で止めて、同じ台本をもう一度流す (2 回目は開くだけ)。比べの絵: `python tools/sheets/overhead_shadow_sheet.py <before の空の影> <after の空の影> <before の鯨> <after の鯨>` → `docs/review/previews/overhead_shadow_sheet.png`。岩鯨は `/summon` だと記録の個体と違って取り消されるので `skyabyss titan summon` で呼ぶ。

## 公式サイト (`site/`)

日本語だけの静的なサイト。見た目は「夜の空」（紺と金）。トップと 7 頁（世界と物語・戦いと職・冒険の場所・装備と成長・仲間と暮らし・はじめる・更新履歴）と wiki。前の版の頁の名前（play・titans・skills など）は、今の頁へ移す小さな頁にしてある。`site/` はそのまま GitHub Pages に載る（`.github/workflows/pages.yml`。main へ入ったときだけ。動かなければ `gh workflow run pages.yml --ref main`）。

- 頁を書き出す: `python -I tools/site/build.py`（`pages.py` がトップと 6 頁、`jobs.py` が職の切り替え、`changelog.py` が更新履歴、部品は `sitelib.py`）。新しい版を出したら `changelog.py` の `ver` の頭に足す。
- ゲームの中の絵: 元は `tools/sources/site/shots/<名>.webp`（幅 1600）→ `python -I tools/site/gen_site_shots.py` が `site/img/shot/<名>.webp`（1600 と 640 の `_s`）と共有用の `site/img/og.jpg`（`hero` から）を作る。撮り方は `tools/shots/site_showcase.txt`（都・大陸・月・雲海・塔）・`site_titans.txt`（四体の巨神をそれぞれの居場所 `data/skyabyss/continent/lairs.json` で）・`site_extra.txt`（土地の町・都の三人称・順路の部屋・深淵）。ほかの絵は各機能の確かめの撮影から選んだ。
- 職の立ち姿: `tools/shots/site_jobs.txt`（ライムの幕の前で、職ごとの防具と神器を持って正面から）→ `python -I tools/site/cut_job_renders.py`（幕を抜いて `tools/sources/site/jobs/<職>.png` と顔の `<職>_face.png`）→ `gen_site_shots.py` が `site/img/job/` へ。台本の `perspective front` は肩越しの視点の F5 の飛ばしに戻されない（`ShoulderCam.keepFront`）。
- wiki（`site/wiki.html` と `wiki-*.html` の 14 頁。武器・防具・装飾品・道具と素材・敵と主・技の木・クエスト・エンドコンテンツ・店・場所・乗り物・称号・記し・伝承の書）: `tools/site/wiki.py` がゲームの中身から作る。手で書かない。エンドコンテンツの頁だけは、設計書の表と `tools/site/endgame.py` の要約（手で書いた文）から作るので、エンドコンテンツの仕様を変えたら要約も直す。
  1. 品・生き物・技を書き出す: `bash tools/dev/mc_run.sh runShots -Pscript=tools/shots/wiki_dump.txt -PshotsName=wiki_dump`（台本の `wikidump`。`client/dev/WikiDump` が、品の説明の行を色つきで・生き物の基の属性・技の段ごとの効果の文を `run/shots/wiki_dump/shots/wiki_dump/wiki.json` に書く）
  2. `cp run/shots/wiki_dump/shots/wiki_dump/wiki.json tools/sources/site/wiki.json`（コミットする元）→ `python -I tools/site/build.py`
  - ほかの元は mod の JSON と lang（技の木・クエスト・店・湧き・伝承・進捗・大陸の見どころ）と、コードの表（`dungeon/Dungeon.java`・`mount/MountLook.java` を正規表現で読む）。品・敵・技・品を足したり数値を変えたりしたら 1 から流し直す。
  - 品の絵は `textures/item`（モデルの layer0）を `site/img/wiki/` へ写す。探す箱の索引は `site/js/wiki-search.json`、動きは `site/js/wiki.js`。体力と攻撃は画面と同じ 10 倍。置き物のブロック（`BlockItem`）と生き物の卵は載せない。
  - 敵の姿: `python -I tools/site/gen_mob_shots.py`（台本 `tools/shots/wiki_mobs.txt`。wiki の敵を一体ずつライムの幕の部屋に呼び、体の大きさでカメラの遠さを決めて斜めから）→ runShots → `python -I tools/site/cut_mob_shots.py`（縁からつながる幕だけ抜く。`tools/sources/site/mobs/`）→ `gen_site_shots.py`。
  - 主の技は設計書の表（`wiki.BOSS_MOVES` に書類と見出し）。見出しを変えたら、そこも直す。
  - 探す箱の読み（ひらがな）は、`pykakasi` が入っていれば build のときに付く（無ければ名前だけで探す）。
- 品の説明の行: lang に `<品の鍵>.desc`（灰色）・`.lore`（斜体）があれば、品のクラスが出していなくても名前の下に出る（`client/ItemDescTooltip`）。ただの Item で登録した素材や食べ物も、lang に書けば説明が出る。
- 技の動く絵: `site/img/skill_fx/<技>.webp`（職の欄に各職一本）。
- 頁の印 `site/img/favicon.png` は天の鍵の絵（`textures/item/sky_key.png`）の写し。
- 見る: `.claude/launch.json` の `site`（`python -m http.server 8765 --directory site`）。

### 技の見た目（動く絵）

- 試作 D の形を並べて置いて撮る: 技 `tools/shots/kit_all_line.txt`、敵の攻撃の形 `tools/shots/enemy_d_line.txt`（`bash tools/dev/mc_run.sh runShots -Pscript=<台本> -PshotsName=<名>`。`/skyabyss dev prop <種類> rise|fall …` で置く）。敵の本番の動き（落ちる途中・投げる途中を `cmd tick freeze`／`tick step` で止める）`tools/shots/enemy_d_move.txt`、範囲攻撃 `tools/shots/area_d.txt`。

- 撮り方: `python tools/gen/shots/gen_skill_fx_shots.py`（台本 `tools/shots/skill_fx.txt` と `tools/shots/skill_fx_clips.json` を書く）→ `bash tools/dev/mc_run.sh runShots -Pscript=tools/shots/skill_fx.txt -PshotsName=skill_fx`。一技を一本の録画（`record <技> <tick> <fps>`）で撮り、`run/shots/skill_fx/shots/skill_fx/<技>/0000.png …` に書く。録画の間は `/tick rate 5` で、論理時刻で 30 枚/秒ずつ撮る（台本の手順は止めない。終わるのを待つのは `recwait`）。撮りは 25 本で十数分。
- 撮る技は技の木 v3 の発動 30 本と、刻印の変化 8 本（盾殴り・骨振り・回し斬り・霧隠れ・火花散らし・足止めの矢・星屑・巡りの唄。`VARIANTS` の節を開発用の `skill nodeforce @s <節>` で取って元の技を撃つ）。一部だけ撮り直すときは技の名を引数に渡す（`tools/shots/skill_fx_some.txt` を書く）。
- 撮ったら、ログで全本が「置けた・狙った技を OK で撃てた」かを確かめる（`cast: OK`・`slot <技>`）。並べた絵だけでは、置けずに前の技を撃った本を見落とす。的が要る技（盾の踏み込み・呪いの印・骨振り）は `TARGET_BY_SKILL` で正面に置く。
- 試作 D の絵と置き場のスクリプト（`*_tiles.py`・`*_place.py`・`my18.py`・`kit35.py`・`mut12.py`・`to_geo.py`、README にはまり所）はリポジトリの外: `%LOCALAPPDATA%/Claude-Data/claude_pzs8sxrjxfjjc/side-session-notes/local_53b817f0-c573-42d2-a73d-4eeb19e4f58d/{deep_d,smith_d}/`。
- 技の変異の形 `ss_mu_*` 12 個は `rpg/skill/SkillProps.placeMutation` が置く。撮るのは `gen_skill_fx_shots.py --runes n_<節> ...`（節を並べるとそれだけ）。
- 刻印・変異の残り（木の rune と mutation の節で、名の変わらないもの 61 本）: `python -I tools/gen/shots/gen_skill_fx_shots.py --runes`（`tools/shots/skill_fx_runes.txt`、録画の名は `n_<節>`）。撃てなかったときは開発用の `skill cast` が理由の鍵を `[...]` で出す。
- 敵の攻撃: `python -I tools/gen/shots/gen_enemy_fx_shots.py [敵 ...]` → `SKYABYSS_PROP_LOG=1 bash tools/dev/mc_run.sh runShots -Pscript=tools/shots/enemy_fx.txt -PshotsName=enemy_fx`（引数を渡すと `enemy_fx_some.txt`）。実際の敵を北 10 マスに出して録画し、ログの `[prop] <形> by <敵>` で出た形を数える。光の柱・羽根・貝の棘は本来の場所で撮る `tools/shots/enemy_fx_places.txt`（雲海の島の座標へ先に移ってから主を呼ぶ。mod の敵に /damage は効かないので、体力は `data merge` で下げる）。
- 絵にする: `python tools/site/encode_skill_fx_clips.py`（幅 640・ループの動く webp を `site/img/skill_fx/<技>.webp`、当たりの瞬間の止めた絵を `<技>_poster.webp` に書く。目安 500 KB 以下、超えたら画質を下げる。ffmpeg は使わない）。録画の場所を変えるときは引数に渡す。

## 文字のはみ出しの検査 (`python tools/audit/check_text_fit.py`)

日本語・英語の画面・HUD の文を、字体の幅の表で箱 (幅・行数) と照らす。GUI 倍率 2・3・4 (1920x1080 の窓)。箱の登録簿 `BOXES` は画面のコードから写した値なので、画面の寸法を変えたらここも直す。知らせ (`Notice.*`) は Java のソースから経路を拾って、字幕 3 行・中央 2 行・札 3 行・アクションバー 1 行などに照らす。失敗が 1 件でもあれば終了コード 1。引数の `%s` は 2 字、名前が入る箇所は余裕を見て箱を決めてある。

## 敵の動きの検査と直し (12/22)

- 検査 3 本（どれも 1 分以内）: `python -X utf8 tools/audit/check_anim_loops.py [--fix]`（輪の終わりと始まりの跳び・ずらした鍵の途切れ）、`check_anim_jitter.py [--list]`（がくつき・回転の巻き戻し）、`check_strike_time.py`（ダメージの時刻と振りの速い所のずれ。光線・待機・出し直す技は数に出てよい）。
- 絵で見る: `python -X utf8 tools/sheets/anim_preview.py <出力.png> <敵>:<動き[@当たりの秒],…> … [--size 170] [--frames 8] [--view 80]`（80 = 真横、右が前。赤い字は地面に沈んだ量）。
- 直しの正本は `tools/gen/anim/swing_front.py` の `SPEC`（引数なしで全部。土台は `BASE` の版なので何度流しても同じ）。腕の x は、geo の `root` が `[0,180,0]` の体だけ + が前・上、それ以外は - が前・上（体・頭の前かがみは +）。
- ゲーム内で撮るとき: 雲の敵（`CloudMob`）は高さ 20 より下で消えるので高い台に置く。王・領主は `dev anim` では動かず `skyabyss abyss bossdo <技> 30` → `strike_<技>`。武器は右手の側（カメラを -X、向き -90）から見る。
- `bbpass.py done … --dropped <箱の名前,…>`: Blockbench で消した箱を取り込みで消してよいと伝える。

## 武器の動き (`tools/gen/items/gen_weapon_moves.py`・`tools/sheets/weapon_moves_sheet.py`)

- 武器ごとの動き (構え・連撃の各段のキーフレーム・当たる瞬間・ヒットストップ・画面の揺れ・軌跡・点検) は `src/main/resources/assets/skyabyss/weapon_moves/<品の id>.json`。**正は `tools/gen/items/gen_weapon_moves.py`** (直して `python tools/gen/items/gen_weapon_moves.py` で書き出す)。ゲームの読み込みは `weapon/MoveSet.java`、サーバーの「当たる tick」は `weapon/WeaponStrikes.java`
- 各段に `hit` の key が 1 つあり、その時刻 = 武器の `strike` (サーバーがダメージを入れる、振りの何割か)。自己テスト `SKYABYSS_SELFTEST=1 SKYABYSS_SELFTEST_ONLY="weapon" ./gradlew runServer` が、同期・連撃・釣り合い・預けたクリックの当たる tick を見る
- 一人称の連続の絵 `python tools/sheets/weapon_moves_sheet.py` → `docs/review/previews/weapon_moves_sheet.png`。ゲーム内の確認は `tools/shots/weapon_moves.txt` (台本の `swingstep <段>`・`inspectpose <0..1>` が使える)
- 画面の揺れは設定 `weaponShake`、軌跡は `weaponTrail`。点検のキーは `[` (`KeyDefaults.WEAPON_INSPECT`)

## 開発の速い回し方 (エージェント向け)

- **コミット前の確認**: `bash tools/dev/quick_check.sh` (compileJava + check_generators + check_text_fit + 階段の検査があれば。ゲームは起動しない。`--no-java` で Python の確認だけ)。生成物を手で書き直さない (`check_generators.py` がずれを見つける)。
- **ゲームの起動は必ず枠を通す**: `bash tools/dev/mc_run.sh runServer` / `runShots ...`。枠は `MC_SLOTS` 個 (既定 4)、空き物理メモリが `MC_SLOT_MB` (既定 3500) を切ると取らずに待つ (待つあいだ 30 秒おきに状況を出す)。`gradlew runServer` を直接叩かない。
- **自己テストの絞り方** `SKYABYSS_SELFTEST=1 SKYABYSS_SELFTEST_ONLY=<指定>[,<指定>…]`。指定は 名前の頭 (`"storm back"`) / `group:<タグ>` (`group:raid` `abyss` `ui` `story` `titan` `combat` `backs` `mobs` `world`) / `~<語>` (名前に含む。例 `~quest`)。合うものが無ければ段の一覧を出して止める。複数指定しても流れる順は全体の順。
- **段の名前の一覧**: `SKYABYSS_SELFTEST_LIST=1 ./gradlew --no-daemon --offline runServer` はワールドを読む前に `selftest_steps.txt` (run/ の中) と標準出力へ一覧とグループを出して終わる (枠は要らない。起動は数十秒)。
- **ワールドの雛形**: 背を建て済みの `run/world` を、同じソース (titan/ abyss/ story/ch5/ registry/ block/ data/ の中身) ごとに一度だけ作り、`mc_run.sh` が `run/world` が無いときに自動で写す。作るのは `bash tools/dev/world_template.sh make ["titan back (build)"]`、無効化は `SKYABYSS_NO_TEMPLATE=1`、キーは `... key`。対象のソースを変えると別の雛形になる (古い雛形で試して見落とさないため)。
- 自分が起動した java だけ PID で止める。`run/` の自分のワールドは終わったら消す。`gradlew --stop` は使わない。

