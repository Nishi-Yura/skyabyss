# 防具 25 組の見直し（2026-11-30 夜〜、マイクラなし）
道具: armor_view.py --parts（部位アップ）、scratchpad の kit.py（右の箱→左へ返し・塗りの下見）→ Blockbench place_cube → export docs/review/armor_look5/<組>_1130b_fix_src.bbmodel → prep(HEAD の正本 + fix) → Blockbench 通し → done
- moon_walker: 脚（帯の巻き・後ろの垂れ 2・銀の膝当て・横の紐と光る星）、靴（前後に開く履き口・外の帯 2・後ろの帯 2・かかとと三日月の拍車・すねの稜と帯）。turn 14→14、肌は顔だけ。※前の三日月 U 字は並ぶと笑顔に見えたので不採用
- divine_lampkeeper: 靴（反ったつま先と光る灯・金の足首輪・外側のかかとの羽 2 枚・かかとの金板と稜）。※かかとの光る 2 点は目に見えたので稜に替えた
- tower_halo: 靴（足首を巡る割れた金の光輪 4 片と光の火花・浮かぶ石 2 つ・足首の石の帯）。※後ろの火花が中央で並んで目に見えたので外側へ
- wild_lampkeeper: 脚（前の金の縁・腰の両脇の小さな灯・後ろの縫い目と房）、靴（外側の留め金・かかとの金・前後に開く履き口）。※前の留め金は目に見えたので外側へ
- wild_fortress: 兜の格子の奥の光を暗い芯に（骨色の歯に見えた）、顔の下の鋲 2 つを外す、膝の光る点 4 つを外し膝の突起を真鍮に（目に見えた）
- divine_bellkeeper: 兜ののぞき穴の光る目 2 つと頬の鋲 2 つを外す（のぞき穴は暗いまま）
- wild_soot: 兜の光る目 2 つを外す（暗い煤よけの帯だけ）
- wild_ramfleece: 膝の鉤を暗い色から骨色に（前から見て目の点に見えた）。兜は羊の頭の意匠なので残す
- wild_hanged: 兜の四角い目 2 つと光・縫った口を外し、頭巾の前の垂れ（目元を隠す）と影・縫い目・ほつれ・右の当て布
- wild_ashleather: 兜の顔（目の穴・光る目・鼻）を外し、羽板 2 枚の覆いと左右の縁・面の締め紐
- abyss_diver: 脚の後ろ（ゴムの尻当てと縁・後ろの締め紐）、靴の後ろ（かかとの鉛の錘と帯・後ろの足首の帯と留め金）
- wild_deepwarden: 脚（前の腿の草摺と縁・後ろの膝裏の板と縁と稜）、靴（かかと当てと縁と稜）。※草摺の鋲は膝の菱と組んで顔に見えたので外した。兜は切妻の屋根と扉で輪郭があるので直しなし
- wild_oldsoldier: 脚の後ろ（佩楯を結ぶ斜めの紐 2 本と結び目と垂れ）、靴の後ろ（脛当ての紐 2 本と結び目と垂れ）。兜・胴は 11/29 のまま
- divine_mistwalker: 脚の後ろ（流れる霧の布 2 本ずつと先の金・後ろの留め帯）
- wild_stargazer: 脚の後ろ（裳の後ろの板と金の縁・星の紋と光）、靴の後ろ（金のかかと・後ろの光る菱）
- tower_scale: 脚（石の継ぎ目に紫の光の割れ目・膝の前と後ろに浮く石と光）、靴（前の横の割れ目・後ろの縦の割れ目・外と後ろに浮く石）。背の輪は触っていない
- wild_cloudknight: 脚の後ろ（膝裏の板と金の縁と稜・後ろの金の翼）
- wild_saltplate: 靴の後ろ（足首の帯・かかとの塩の結晶 3 本）
- 追い直し: wild_ashleather 羽板の間で肌 8 点が見えた → 暗い裏板 d_slatback を足し羽板 3 枚の細い溝に（肌 0）。wild_hanged 影の帯 d_flapshade（全幅の暗い帯）を外し垂れを下げ、ほつれを紫→布色（紫の 2 点が目に見えた）。wild_ramfleece 兜の描いた目 d_eye_r/l も外した（覆う兜に顔を描かない）
## prep の引数（正本は HEAD、fix src は docs/review/armor_look5/<組>_1130b_fix_src.bbmodel）
- wild_fortress: 'g_eye=d_eye' 'd_ks_r=b_ks_r' 'd_ks_l=b_ks_l' '-^g_kn_' '-^b_rv[45]$'（fix src なし）
- divine_bellkeeper: '-^armorHead:g_eye_[rl]$' '-^b_dot[01]$'（fix src なし）
- wild_soot: '-^armorHead:g_eye_[rl]$'（fix src なし）
- wild_ramfleece: '-^k_kh_[rl]$' '-^armorHead:d_eye_[rl]$'（fix src なし。膝の鉤は骨色にしてもゲームで目の点に見えたので外した）
- wild_hanged: '-^armorHead:[dg]_eye_[rl]$' '-^b_mouth$' '-^b_ms[012]$' 'k_flapfray_a=c_flapfray_a' 'k_flapfray_b=c_flapfray_b'
- wild_ashleather: '-^armorHead:g_eye_[rl]$' '-^c_mask_nose$' '-^c_mask_m$' '-^c_mask_s[rl]$' '-^k_mask_strap$'（締め紐は頭を回すと胸に当たったので外した）
- ほかは fix src を足すだけ
## 見ただけ・直しなし（25 組のうち 7 組）
- wild_delver: 手本（承認済み）。ember: 11/29 の兜 v3・明るさで決まった形。stone_whale: v7 承認の方向。tide_shell: 亀甲の胸が承認済み、脚・靴も殻の板がある。thunder_wing: 前後とも翼の板と雷の筋がある。tower_bridge: 長い裳と金の帯、靴に紫の紐、兜は輪郭あり。sky_stone: 胴だけの組（鱗の縞）。
- 兜は枠を広げた部位アップで全 25 組を見直し、輪郭はどれも組ごとに違っていた（頭上の飾りが前の枠で切れていた）
## 武器
- 台帳 craft: none 167・bb 6 を look5 に（全品が <シリーズ>_bold.py にあり .bbmodel は 11/18 以降）。祠 6 と鯨の鎚を polished。gear_manifest.py の凡例に look5 を足した
- 足した 2 品（bbpass.py prep → Blockbench で既存の塗りの UV を使って箱を足す → done --edited）: wild_mirror_dagger（三日月の内に浮く光る星と真珠の欠片 3）、wild_snuffer_dagger（熱い鐘の口から落ちる火の粉 3・もう一方の鐘の先から上る煙 3）
- 低めと見たが手を入れていない（11/21 にユーザーが案を選び Blockbench で手入れ済み。作り直すと手入れが消える）: ヒロイック wild_prism_staff・wild_cloudveil_claw・wild_starbell_totem・wild_mimic_heart_staff・wild_lampeater_hammer、エピック wild_twin_spear。マイクラで確かめるときに判断してもらう
- 追い直し（ゲームで確かめたあと）: 三日月の短剣の星は柄頭の光（ほぼ白）の画素を使っていてゲームで白く見えた → 濃い金の画素 (uv 4,10) に替えた。火消しの短剣の火の粉を大きく (0.9→1.4 ほか)。wild_ramfleece の膝の鉤を外した
- 上の 6 品に飾りを足した（同じ手順。元の部品とメッシュの面・UV は変えていない）: 虹の杖＝前後二重の弧（float_arc 12、結晶と合わせて七本。白い欠片と混ざったので外へ広げ、芯と同じ濃い青の光にした）、雲隠れの爪＝根元の雲の輪・両脇に浮く雲（灰の箱に見えたので、白い画素 uv 112,12 で平たい底＋盛り上がりの形に作り直し、底だけ暗い銀）、星鈴＝上に星の冠（芯が光る）・梁の両端の留め、心杖＝帯 2・錠・脚 4 と爪・浮く心臓（光る）、顎鎚＝鮟鱇の竿と提灯（光る）・背の棘・胸びれ・後ろの棘、双頭の槍＝金の二股の翼（先に紫の光る石）・下の二股・柄の輪 2。前後の絵は docs/review/gear_1130_offline/weapons6_before_after.png、撮影の台本は tools/shots/gear_1130c.txt
- bbpass.py done: --edited でもメッシュの頂点は先に位置で対応を取り、動かしたときだけ並び順で取るようにした（虹の杖は書き出しで頂点の並びが変わり、並び順だと面が見つからなかった）
