# 敵の模型の総点検 12/23

見方: `python -X utf8 tools/sheets/foe_sheet.py <出す所>`（220 体）と `mesh_audit`（点検の前 10 件 → 直した後 0 件）。印: [ ] まだ / [x] 直した / [-] 見て問題なし。

結果（12/23）: 見比べ `docs/review/foe_1223_before_after.png`（左が前、右が後）、ゲーム内 `docs/review/foe_1223_ingame_*.jpg`。

## A. 形の壊れ（検査で出たもの）
- [x] shore_warden 頭: 裏が透ける 2.87%
- [x] waning_blade 右腕: 付け根が離れる
- [x] ember_heart_p2 殻: 付け根が浅い
- [x] king_ash c0〜c2 裾: 裏が透ける 0.3%
- [x] lamp_moth 羽: 裏が透ける 0.5%
- [x] pilgrim_plume 手: 裏が透ける 0.2%
- [x] ash_lizard 脚: 裏が透ける 0.25%
- [x] watcher: 420 面・人形のまま（作り直し）。外套が透ける

## B. 見て変なもの
- [x] ember_keeper: 顔の黒い板が頭巾から前へ飛び出す（真横で円盤に見える）
- [x] ember_mole: 前足が立てた円盤に爪
- [x] storm_ram: 顔が黒い板で目が無い・胴が無地の灰色
- [x] shade_strider: 膝に白い玉（関節に玉を足さない決まり）
- [x] bone_sentinel: 面が無地、盾が板
- [x] lamp_eater: 口が前へ貼った板に見える
- [x] cliff_creeper・drift_hermit・ash_dragger・soot_child・moss_dead・scorched_warden・elder_sentry・thunder_supplicant・bone_lancer: 広い面が 1 色

## C. ほかより明らかに粗い（形から作り直し）
- [x] abyss_ の 9 種 × 3 段: bone_flute / bone_picker / charged_moth / lightning_idol / rib_guard / salt_husk / scorched_bird / tide_hands / white_shell_keeper

## D. 肌の塗りが古い（面ごとに 1 色。`skinkit` を使っていない絵）
- [x] 一覧は `python -X utf8 tools/models/mob/foe_src.py list`

## E. 段 1 が段 0 と同じ形（色だけ違う）
- [x] ash_striker_s1 / dust_crawler_s1 / ash_trail_s1 / soot_child_s1 / mist_bird_s1 / shell_hare_s1 / rift_wing_s1・s2

## 直した後の覚え
- 検査の除外を 3 つ足した（`mesh_audit.py`）: ember_heart_p2 の殻と見る者のちぎれは浮く飾り、潮の手の腕は水面の線でなく付け根だけを見る。
- 三角形の数は STYLE.md の目安 1,500 を超える体がある（深淵の大きい体で 2,000〜2,800。雷羊 2,698）。
- 動き: 帯電の蛾の気づき・焦げ鳥の仕草の羽ばたきを半分の速さに、淵の心臓の番の狂乱の引っかかりを 1 か所直した（`check_anim_jitter.py` 3 → 0）。
- ゲーム内の撮影で見つけた不具合: 淵の心臓の番は闇では心臓（錠）だけが見える決まりなのに、手の鍵も見えていた。`WardenRenderer` の隠す骨に `socket_main` を足して直した。
- 数（git の前の版と比べた）: 形が変わった体 73（＋骨の衛兵の盾）、塗りだけ 80、変えていない 66。ゲーム内の一覧は 204 体（巨神 4・心臓 12 は入れていない）。
