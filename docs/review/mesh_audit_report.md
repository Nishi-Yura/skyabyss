# メッシュ監査 (tools/audit/mesh_audit.py が生成)

水密性・関節の隙間・裏面透けの数え上げ。`python tools/audit/mesh_audit.py` で作り直す。手で編集しない。

## 要約

- 調べたメッシュ: 1822 個 / 開いた辺の合計: **0** / 裏面透けの画素数の合計: **1211134**
- 逆法線の塊: 0 / 向きの食い違い: 0 / 多様体でない辺: 4330 / つぶれた三角形: 492
- 関節: detach 15 / shallow 15 / ok 1687 (うち pivot が親の外: 756)
- ブロックモデル: 87 個中、面の欠け・宙に浮く部品のあるもの 0

## ランキング (悪い順)

| # | メッシュ | 点 | 開いた辺 | 非多様体 | 向き違い | つぶれ | 逆 | 透け画素 | 関節 NG |
|---|---|---|---|---|---|---|---|---|---|
| 1 | look/d/prop_ss_echo_strike.json | 4286 | 0 | 0 | 0 | 0 | 0 | 85720 | 0 |
| 2 | look/d/prop_ss_whale_sweep.json | 3085 | 0 | 0 | 0 | 0 | 0 | 61712 | 0 |
| 3 | look/d/prop_ss_deep_echo.json | 2311 | 0 | 0 | 0 | 0 | 0 | 46220 | 0 |
| 4 | look/d/prop_ss_snare_shot.json | 2072 | 0 | 0 | 0 | 0 | 0 | 41449 | 0 |
| 5 | look/d/prop_ss_deep_pull.json | 1953 | 0 | 0 | 0 | 0 | 0 | 39068 | 0 |
| 6 | look/d/prop_ss_shield_rush.json | 1949 | 0 | 0 | 0 | 0 | 0 | 38991 | 0 |
| 7 | look/d/prop_ss_temper.json | 1795 | 0 | 0 | 0 | 0 | 0 | 35916 | 0 |
| 8 | look/d/prop_ss_frost_tide.json | 1720 | 0 | 0 | 0 | 0 | 0 | 34405 | 0 |
| 9 | look/d/prop_ss_thunder_bolt.json | 1693 | 0 | 0 | 0 | 0 | 0 | 33864 | 0 |
| 10 | look/d/prop_ss_ember_hammer.json | 1657 | 0 | 0 | 0 | 0 | 0 | 33145 | 0 |
| 11 | look/d/prop_ss_mist_veil.json | 1634 | 0 | 0 | 0 | 0 | 0 | 32691 | 0 |
| 12 | look/d/prop_ss_blink.json | 1618 | 0 | 0 | 0 | 0 | 0 | 32370 | 0 |
| 13 | look/d/prop_ss_wind_rend_fly.json | 1539 | 0 | 0 | 0 | 0 | 0 | 30784 | 0 |
| 14 | look/d/prop_ss_ember_orb.json | 1475 | 0 | 0 | 0 | 0 | 0 | 29506 | 0 |
| 15 | look/d/prop_ss_grave_bell_fall.json | 1452 | 0 | 0 | 0 | 0 | 0 | 29059 | 0 |
| 16 | look/d/prop_ss_lunge.json | 1316 | 0 | 0 | 0 | 0 | 0 | 26330 | 0 |
| 17 | look/d/prop_ss_sky_rain.json | 1294 | 0 | 0 | 0 | 0 | 0 | 25883 | 0 |
| 18 | look/d/prop_ss_cloud_pierce_fly.json | 1277 | 0 | 0 | 0 | 0 | 0 | 25553 | 0 |
| 19 | look/d/prop_ss_titan_cleave.json | 1239 | 0 | 0 | 0 | 0 | 0 | 24798 | 0 |
| 20 | look/d/prop_sk_hex_0.json | 1133 | 0 | 0 | 0 | 0 | 0 | 22662 | 0 |
| 21 | look/d/prop_ss_stardust.json | 1111 | 0 | 0 | 0 | 0 | 0 | 22238 | 0 |
| 22 | look/d/prop_ss_backstep.json | 1043 | 0 | 0 | 0 | 0 | 0 | 20861 | 0 |
| 23 | look/d/prop_sk_hex_1.json | 1014 | 0 | 0 | 0 | 0 | 0 | 20280 | 0 |
| 24 | look/d/prop_sk_hex_3.json | 982 | 0 | 0 | 0 | 0 | 0 | 19656 | 0 |
| 25 | look/d/prop_ss_ward_song.json | 979 | 0 | 0 | 0 | 0 | 0 | 19580 | 0 |
| 26 | look/d/prop_ss_cycle_song.json | 961 | 0 | 0 | 0 | 0 | 0 | 19227 | 0 |
| 27 | look/d/prop_sk_hex_4.json | 916 | 0 | 0 | 0 | 0 | 0 | 18333 | 0 |
| 28 | look/d/prop_ss_final_light.json | 893 | 0 | 0 | 0 | 0 | 0 | 17866 | 0 |
| 29 | look/d/prop_ss_shield_bash.json | 847 | 0 | 4 | 0 | 0 | 0 | 16708 | 0 |
| 30 | look/d/prop_ss_lamp_charm.json | 818 | 0 | 0 | 0 | 0 | 0 | 16363 | 0 |
| 31 | look/d/prop_ss_spin_cut.json | 812 | 0 | 6 | 0 | 0 | 0 | 15896 | 0 |
| 32 | look/d/prop_sk_el_wind.json | 799 | 0 | 0 | 0 | 0 | 0 | 15986 | 0 |
| 33 | look/d/prop_sk_hex_2.json | 768 | 0 | 0 | 0 | 0 | 0 | 15373 | 0 |
| 34 | look/d/prop_ss_bone_swing.json | 764 | 0 | 0 | 0 | 0 | 0 | 15280 | 0 |
| 35 | look/d/prop_sk_el_tide.json | 713 | 0 | 0 | 0 | 0 | 0 | 14266 | 0 |
| 36 | look/d/prop_ss_twin_fang.json | 698 | 0 | 0 | 0 | 0 | 0 | 13969 | 0 |
| 37 | look/d/prop_sk_ch_rewrite.json | 695 | 0 | 0 | 0 | 0 | 0 | 13908 | 0 |
| 38 | look/d/prop_ss_curse_mark.json | 682 | 0 | 0 | 0 | 0 | 0 | 13643 | 0 |
| 39 | look/d/prop_ss_ember_orb_fly.json | 660 | 0 | 0 | 0 | 0 | 0 | 13211 | 0 |
| 40 | look/d/prop_ss_rock_call.json | 649 | 0 | 0 | 0 | 0 | 0 | 12993 | 0 |
| 41 | look/d/prop_sk_mastery_3.json | 608 | 0 | 0 | 0 | 0 | 0 | 12172 | 0 |
| 42 | look/d/prop_ss_thunder_bolt_fly.json | 544 | 0 | 0 | 0 | 0 | 0 | 10892 | 0 |
| 43 | look/d/prop_sk_el_ash.json | 541 | 0 | 0 | 0 | 0 | 0 | 10827 | 0 |
| 44 | look/d/prop_sk_bolt_2.json | 516 | 0 | 0 | 0 | 0 | 0 | 10338 | 0 |
| 45 | look/d/prop_ss_sky_rain_fall.json | 426 | 0 | 0 | 0 | 0 | 0 | 8529 | 0 |
| 46 | look/d/prop_sk_bolt_3.json | 395 | 0 | 0 | 0 | 0 | 0 | 7905 | 0 |
| 47 | look/d/prop_sk_ch_secret.json | 385 | 0 | 0 | 0 | 0 | 0 | 7702 | 0 |
| 48 | look/d/prop_ss_bone_trap.json | 381 | 0 | 0 | 0 | 0 | 0 | 7628 | 0 |
| 49 | look/d/prop_ss_snare_shot_fly.json | 363 | 0 | 0 | 0 | 0 | 0 | 7263 | 0 |
| 50 | look/d/prop_sk_ch_rune.json | 347 | 0 | 0 | 0 | 0 | 0 | 6944 | 0 |
| 51 | items/abyss_storm_hammer/legend.json | 336 | 0 | 112 | 0 | 0 | 0 | 0 | 0 |
| 52 | look/d/prop_sk_mastery_5.json | 332 | 0 | 0 | 0 | 0 | 0 | 6658 | 0 |
| 53 | look/d/prop_sk_el_bone.json | 320 | 0 | 0 | 0 | 0 | 0 | 6418 | 0 |
| 54 | look/d/prop_sk_ch_mutation.json | 304 | 0 | 0 | 0 | 0 | 0 | 6096 | 0 |
| 55 | look/d/prop_ss_stardust_fall.json | 304 | 0 | 0 | 0 | 0 | 0 | 6098 | 0 |
| 56 | look/d/prop_sk_el_stone.json | 289 | 0 | 0 | 0 | 0 | 0 | 5793 | 0 |
| 57 | look/d/prop_sk_bolt_4.json | 282 | 0 | 0 | 0 | 0 | 0 | 5646 | 0 |
| 58 | pilgrim_moon.json | 276 | 0 | 92 | 0 | 0 | 0 | 1 | 0 |
| 59 | armor/peak_crossing/chestplate.json | 270 | 0 | 90 | 0 | 0 | 0 | 11 | 0 |
| 60 | look/d/prop_sk_bolt_1.json | 255 | 0 | 0 | 0 | 0 | 0 | 5109 | 0 |
| 61 | items/whale_dagger/rare.json | 240 | 0 | 80 | 0 | 0 | 0 | 0 | 0 |
| 62 | items/whalebone_greatsword/rare.json | 216 | 0 | 72 | 0 | 0 | 0 | 0 | 0 |
| 63 | look/d/prop_sk_bolt_0.json | 213 | 0 | 0 | 0 | 0 | 0 | 4277 | 0 |
| 64 | items/wild_ashrite_maul/legend.json | 204 | 0 | 68 | 0 | 0 | 0 | 0 | 0 |
| 65 | ash_trail.json | 192 | 0 | 64 | 0 | 0 | 0 | 0 | 0 |
| 66 | ash_trail_s1.json | 192 | 0 | 64 | 0 | 0 | 0 | 0 | 0 |
| 67 | items/storm_staff/rare.json | 192 | 0 | 64 | 0 | 0 | 0 | 0 | 0 |
| 68 | ash_trail_s2.json | 168 | 0 | 56 | 0 | 0 | 0 | 0 | 0 |
| 69 | items/abyss_storm_sword/legend.json | 147 | 0 | 49 | 0 | 0 | 0 | 0 | 0 |
| 70 | look/a/wild_calling_bow_pull2.json | 147 | 0 | 49 | 0 | 0 | 0 | 0 | 0 |
| 71 | items/storm_hammer/rare.json | 146 | 0 | 48 | 0 | 0 | 0 | 46 | 0 |
| 72 | items/abyss_storm_bell_staff/legend.json | 144 | 0 | 48 | 0 | 0 | 0 | 0 | 0 |
| 73 | items/abyss_storm_dagger/legend.json | 144 | 0 | 48 | 0 | 0 | 0 | 0 | 0 |
| 74 | items/abyss_storm_staff/legend.json | 144 | 0 | 48 | 0 | 0 | 0 | 0 | 0 |
| 75 | items/raiju_claw/legend.json | 144 | 0 | 48 | 0 | 0 | 0 | 0 | 0 |
| 76 | items/storm_bell_staff/rare.json | 144 | 0 | 48 | 0 | 0 | 0 | 0 | 0 |
| 77 | items/storm_dagger/rare.json | 144 | 0 | 48 | 0 | 0 | 0 | 0 | 0 |
| 78 | items/storm_sword/rare.json | 144 | 0 | 48 | 0 | 0 | 0 | 0 | 0 |
| 79 | items/warden_glaive/legend.json | 144 | 0 | 48 | 0 | 0 | 0 | 0 | 0 |
| 80 | items/waterway_fang/legend.json | 144 | 0 | 48 | 0 | 0 | 0 | 0 | 0 |
| 81 | items/whale_hammer/rare.json | 144 | 0 | 48 | 0 | 0 | 0 | 0 | 0 |
| 82 | items/whale_staff/rare.json | 144 | 0 | 48 | 0 | 0 | 0 | 3 | 0 |
| 83 | items/wild_effigy_totem/rare.json | 144 | 0 | 48 | 0 | 0 | 0 | 0 | 0 |
| 84 | look/a/wild_calling_bow.json | 144 | 0 | 48 | 0 | 0 | 0 | 0 | 0 |
| 85 | look/a/wild_calling_bow_pull0.json | 144 | 0 | 48 | 0 | 0 | 0 | 0 | 0 |
| 86 | look/a/wild_calling_bow_pull1.json | 144 | 0 | 48 | 0 | 0 | 0 | 0 | 0 |
| 87 | prop_ss_final_light.json | 144 | 0 | 48 | 0 | 0 | 0 | 0 | 0 |
| 88 | items/wild_scribe_staff/common.json | 122 | 0 | 31 | 0 | 0 | 0 | 583 | 0 |
| 89 | tower_moon.json | 114 | 0 | 38 | 0 | 0 | 0 | 0 | 0 |
| 90 | items/tower_clap_bell_staff/legend.json | 109 | 0 | 32 | 0 | 0 | 0 | 272 | 0 |
| 91 | king_ash_c1.json | 109 | 0 | 30 | 0 | 0 | 0 | 384 | 0 |
| 92 | king_ash_c2.json | 109 | 0 | 30 | 0 | 0 | 0 | 385 | 0 |
| 93 | king_ash_c0.json | 106 | 0 | 30 | 0 | 0 | 0 | 339 | 0 |
| 94 | fallen_plume.json | 105 | 0 | 24 | 0 | 0 | 0 | 675 | 0 |
| 95 | items/abyss_tide_bow/legend_pull2.json | 105 | 0 | 32 | 0 | 0 | 0 | 181 | 0 |
| 96 | items/abyss_tide_bow/legend.json | 104 | 0 | 32 | 0 | 0 | 0 | 175 | 0 |
| 97 | items/abyss_tide_bow/legend_pull0.json | 104 | 0 | 32 | 0 | 0 | 0 | 171 | 0 |
| 98 | items/abyss_tide_bow/legend_pull1.json | 104 | 0 | 32 | 0 | 0 | 0 | 174 | 0 |
| 99 | armor/wild_windweave/helmet.json | 96 | 0 | 32 | 0 | 0 | 0 | 0 | 0 |
| 100 | armor/wild_windweave/helmet_rare.json | 96 | 0 | 32 | 0 | 0 | 0 | 0 | 0 |
| 101 | items/abyss_toll_bell_staff/rare.json | 96 | 0 | 32 | 0 | 0 | 0 | 0 | 0 |
| 102 | armor/wild_sailcloth/boots.json | 90 | 0 | 30 | 0 | 0 | 0 | 0 | 0 |
| 103 | look/a/armor/tower_bridge/helmet.json | 90 | 0 | 30 | 0 | 8 | 0 | 0 | 0 |
| 104 | look/d/prop_ss_mu_tail.json | 84 | 0 | 28 | 0 | 0 | 0 | 0 | 0 |
| 105 | look/d/prop_ss_mu_whirl.json | 84 | 0 | 28 | 0 | 0 | 0 | 0 | 0 |
| 106 | shore_warden.json | 83 | 0 | 0 | 0 | 0 | 0 | 1669 | 0 |
| 107 | armor/wild_oilskin/helmet.json | 75 | 0 | 25 | 0 | 0 | 0 | 0 | 0 |
| 108 | items/wild_cloudhymn_bell_staff/legend.json | 75 | 0 | 24 | 0 | 0 | 0 | 74 | 0 |
| 109 | look/a/armor/thunder_wing/chestplate.json | 75 | 0 | 25 | 0 | 0 | 0 | 0 | 0 |
| 110 | items/abyss_ember_bell_staff/legend.json | 72 | 0 | 24 | 0 | 0 | 0 | 0 | 0 |
| 111 | items/thunder_wing_bow/rare.json | 72 | 0 | 24 | 0 | 4 | 0 | 1 | 0 |
| 112 | items/thunder_wing_bow/rare_pull0.json | 72 | 0 | 24 | 0 | 8 | 0 | 1 | 0 |
| 113 | items/thunder_wing_bow/rare_pull1.json | 72 | 0 | 24 | 0 | 4 | 0 | 0 | 0 |
| 114 | items/thunder_wing_bow/rare_pull2.json | 72 | 0 | 24 | 0 | 4 | 0 | 0 | 0 |
| 115 | king_salt_c2.json | 72 | 0 | 22 | 0 | 0 | 0 | 120 | 0 |
| 116 | look/a/armor/tower_halo/helmet.json | 72 | 0 | 24 | 0 | 8 | 0 | 0 | 0 |
| 117 | king_salt_c1.json | 71 | 0 | 22 | 0 | 0 | 0 | 110 | 0 |
| 118 | king_salt_c0.json | 70 | 0 | 22 | 0 | 0 | 0 | 97 | 0 |
| 119 | items/tower_balance_sword/legend.json | 69 | 0 | 23 | 0 | 0 | 0 | 0 | 0 |
| 120 | bone_bowman.json | 66 | 0 | 22 | 0 | 0 | 0 | 0 | 0 |
| 121 | bone_footman.json | 66 | 0 | 22 | 0 | 0 | 0 | 0 | 0 |
| 122 | bone_standard.json | 66 | 0 | 22 | 0 | 0 | 0 | 0 | 0 |
| 123 | look/a/armor/wild_cloudknight/chestplate.json | 66 | 0 | 22 | 0 | 8 | 0 | 0 | 0 |
| 124 | waning_blade.json | 63 | 0 | 21 | 0 | 0 | 0 | 0 | 0 |
| 125 | items/wild_scarecrow_bell_staff/common.json | 60 | 0 | 20 | 0 | 0 | 0 | 0 | 0 |
| 126 | look/a/armor/abyss_diver/helmet.json | 60 | 0 | 20 | 0 | 0 | 0 | 0 | 0 |
| 127 | look/a/armor/tower_scale/chestplate.json | 60 | 0 | 20 | 0 | 40 | 0 | 0 | 0 |
| 128 | look/d/prop_my_eye_arrow.json | 60 | 0 | 20 | 0 | 0 | 0 | 0 | 0 |
| 129 | look/a/armor/tower_scale/helmet.json | 57 | 0 | 19 | 0 | 8 | 0 | 0 | 0 |
| 130 | armor/tide_shell/leggings.json | 54 | 0 | 18 | 0 | 0 | 0 | 0 | 0 |
| 131 | armor/tide_shell/leggings_legend.json | 54 | 0 | 18 | 0 | 0 | 0 | 0 | 0 |
| 132 | armor/tide_shell/leggings_rare.json | 54 | 0 | 18 | 0 | 0 | 0 | 0 | 0 |
| 133 | look/d/prop_my_mist.json | 54 | 0 | 18 | 0 | 0 | 0 | 0 | 0 |
| 134 | stone_whale_heart_p1.json | 53 | 0 | 0 | 0 | 0 | 0 | 0 | 17 |
| 135 | items/wild_cloudhymn_slip/legend.json | 50 | 0 | 16 | 0 | 0 | 0 | 41 | 0 |
| 136 | armor/ash_walking/helmet.json | 48 | 0 | 16 | 0 | 0 | 0 | 0 | 0 |
| 137 | armor/tide_wader/chestplate.json | 48 | 0 | 16 | 0 | 0 | 0 | 0 | 0 |
| 138 | armor/tide_wader/helmet.json | 48 | 0 | 16 | 0 | 0 | 0 | 0 | 0 |
| 139 | armor/wayfarer/helmet.json | 48 | 0 | 16 | 0 | 0 | 0 | 0 | 0 |
| 140 | items/ember_staff/rare.json | 48 | 0 | 16 | 0 | 0 | 0 | 0 | 0 |
| 141 | items/moon_tide_staff/rare.json | 48 | 0 | 16 | 0 | 0 | 0 | 0 | 0 |
| 142 | items/wild_hermit_knife/rare.json | 48 | 0 | 16 | 0 | 0 | 0 | 0 | 0 |
| 143 | look/a/storm_gale_bow.json | 48 | 0 | 16 | 0 | 0 | 0 | 0 | 0 |
| 144 | look/a/storm_gale_bow_pull0.json | 48 | 0 | 16 | 0 | 0 | 0 | 0 | 0 |
| 145 | look/a/storm_gale_bow_pull1.json | 48 | 0 | 16 | 0 | 0 | 0 | 0 | 0 |
| 146 | look/a/storm_gale_bow_pull2.json | 48 | 0 | 16 | 0 | 0 | 0 | 0 | 0 |
| 147 | look/d/prop_ss_mu_frozen.json | 48 | 0 | 16 | 0 | 0 | 0 | 0 | 0 |
| 148 | lord_rib.json | 47 | 0 | 14 | 0 | 0 | 0 | 116 | 0 |
| 149 | king_shadow_c0.json | 44 | 0 | 14 | 0 | 0 | 0 | 45 | 0 |
| 150 | king_shadow_c1.json | 44 | 0 | 14 | 0 | 0 | 0 | 47 | 0 |
| 151 | king_shadow_c2.json | 44 | 0 | 14 | 0 | 0 | 0 | 47 | 0 |
| 152 | pilgrim_plume.json | 43 | 0 | 12 | 0 | 0 | 0 | 155 | 0 |
| 153 | look/a/armor/tower_halo/chestplate.json | 42 | 0 | 14 | 0 | 24 | 0 | 0 | 0 |
| 154 | look/a/shrine_staff.json | 42 | 0 | 14 | 0 | 0 | 0 | 0 | 0 |
| 155 | look/d/prop_ss_mu_cloud.json | 42 | 0 | 14 | 0 | 0 | 0 | 0 | 0 |
| 156 | items/wild_spark_dagger/rare.json | 39 | 0 | 13 | 0 | 0 | 0 | 0 | 0 |
| 157 | storyteller.json | 39 | 0 | 13 | 0 | 0 | 0 | 11 | 0 |
| 158 | elder_sentry.json | 36 | 0 | 12 | 0 | 0 | 0 | 0 | 0 |
| 159 | forge_giant.json | 36 | 0 | 12 | 0 | 0 | 0 | 0 | 0 |
| 160 | look/a/armor/wild_fortress/chestplate.json | 36 | 0 | 12 | 0 | 16 | 0 | 0 | 0 |
| 161 | look/a/prop_ss_deep_echo.json | 36 | 0 | 12 | 0 | 0 | 0 | 0 | 0 |
| 162 | look/a/wild_tidewatch_staff.json | 36 | 0 | 12 | 0 | 0 | 0 | 0 | 0 |
| 163 | look/d/prop_gx_ward.json | 36 | 0 | 12 | 0 | 0 | 0 | 0 | 0 |
| 164 | look/d/prop_lg_light_wave.json | 36 | 0 | 12 | 0 | 0 | 0 | 0 | 0 |
| 165 | look/d/prop_lg_whale_wave.json | 36 | 0 | 12 | 0 | 0 | 0 | 0 | 0 |
| 166 | look/d/prop_my_big_bell.json | 36 | 0 | 12 | 0 | 0 | 0 | 0 | 0 |
| 167 | look/d/prop_my_rewind.json | 36 | 0 | 12 | 0 | 0 | 0 | 0 | 0 |
| 168 | look/d/prop_ss_mu_meteor.json | 36 | 0 | 12 | 0 | 0 | 0 | 0 | 0 |
| 169 | look/d/prop_ss_mu_mine_burst.json | 36 | 0 | 12 | 0 | 0 | 0 | 0 | 0 |
| 170 | moon_scale.json | 36 | 0 | 12 | 0 | 0 | 0 | 0 | 0 |
| 171 | pilgrim_eye.json | 36 | 0 | 12 | 0 | 0 | 0 | 0 | 0 |
| 172 | push_stone.json | 36 | 0 | 12 | 0 | 0 | 0 | 0 | 0 |
| 173 | push_stone_s1.json | 36 | 0 | 12 | 0 | 0 | 0 | 0 | 0 |
| 174 | push_stone_s2.json | 36 | 0 | 12 | 0 | 0 | 0 | 0 | 0 |
| 175 | stone_whale_heart_p2.json | 36 | 0 | 0 | 0 | 0 | 0 | 25 | 11 |
| 176 | whalebone_captain.json | 36 | 0 | 12 | 0 | 0 | 0 | 0 | 0 |
| 177 | armor/thunder_wing/chestplate_legend.json | 33 | 0 | 8 | 0 | 0 | 0 | 188 | 0 |
| 178 | armor/thunder_wing/chestplate_rare.json | 30 | 0 | 8 | 0 | 0 | 0 | 121 | 0 |
| 179 | look/a/armor/abyss_diver/chestplate.json | 30 | 0 | 10 | 0 | 0 | 0 | 0 | 0 |
| 180 | look/d/prop_gx_cleaver.json | 30 | 0 | 10 | 0 | 0 | 0 | 0 | 0 |
| 181 | look/d/prop_gx_smash.json | 30 | 0 | 10 | 0 | 0 | 0 | 0 | 0 |
| 182 | look/d/prop_gx_thunder.json | 30 | 0 | 10 | 0 | 0 | 0 | 0 | 0 |
| 183 | look/d/prop_gx_tide.json | 30 | 0 | 10 | 0 | 0 | 0 | 0 | 0 |
| 184 | look/d/prop_lg_moon_fall.json | 30 | 0 | 10 | 0 | 0 | 0 | 0 | 0 |
| 185 | look/d/prop_lg_moon_wave.json | 30 | 0 | 10 | 0 | 0 | 0 | 0 | 0 |
| 186 | look/d/prop_lg_storm_wave.json | 30 | 0 | 10 | 0 | 0 | 0 | 0 | 0 |
| 187 | look/d/prop_lg_tide_wave.json | 30 | 0 | 10 | 0 | 0 | 0 | 0 | 0 |
| 188 | look/d/prop_lg_whale_fall.json | 30 | 0 | 10 | 0 | 0 | 0 | 0 | 0 |
| 189 | look/d/prop_my_chase_mark.json | 30 | 0 | 10 | 0 | 0 | 0 | 0 | 0 |
| 190 | look/d/prop_my_gaze.json | 30 | 0 | 10 | 0 | 0 | 0 | 0 | 0 |
| 191 | look/d/prop_my_new_moon.json | 30 | 0 | 10 | 0 | 0 | 0 | 0 | 0 |
| 192 | look/d/prop_my_pull.json | 30 | 0 | 10 | 0 | 0 | 0 | 0 | 0 |
| 193 | look/d/prop_my_silence.json | 30 | 0 | 10 | 0 | 0 | 0 | 0 | 0 |
| 194 | look/d/prop_my_sky_hand.json | 30 | 0 | 10 | 0 | 0 | 0 | 0 | 0 |
| 195 | look/d/prop_pa_brand_burst.json | 30 | 0 | 10 | 0 | 0 | 0 | 0 | 0 |
| 196 | look/d/prop_pa_ebb.json | 30 | 0 | 10 | 0 | 0 | 0 | 0 | 0 |
| 197 | look/d/prop_pa_quake.json | 30 | 0 | 10 | 0 | 0 | 0 | 1 | 0 |
| 198 | look/d/prop_tide_bubble.json | 30 | 0 | 10 | 0 | 0 | 0 | 0 | 0 |
| 199 | peak_fledgling.json | 30 | 0 | 10 | 0 | 0 | 0 | 0 | 0 |
| 200 | armor/thunder_wing/chestplate.json | 28 | 0 | 8 | 0 | 0 | 0 | 81 | 0 |
| 201 | items/divine_rewind_dagger/legend.json | 27 | 0 | 9 | 0 | 0 | 0 | 0 | 0 |
| 202 | look/a/armor/tower_bridge/chestplate.json | 27 | 0 | 9 | 0 | 32 | 0 | 0 | 0 |
| 203 | armor/ember/leggings.json | 24 | 0 | 8 | 0 | 0 | 0 | 0 | 0 |
| 204 | armor/ember/leggings_legend.json | 24 | 0 | 8 | 0 | 0 | 0 | 0 | 0 |
| 205 | armor/ember/leggings_rare.json | 24 | 0 | 8 | 0 | 0 | 0 | 0 | 0 |
| 206 | armor/stone_whale/leggings.json | 24 | 0 | 8 | 0 | 0 | 0 | 0 | 0 |
| 207 | armor/stone_whale/leggings_legend.json | 24 | 0 | 8 | 0 | 0 | 0 | 0 | 0 |
| 208 | armor/stone_whale/leggings_rare.json | 24 | 0 | 8 | 0 | 0 | 0 | 0 | 0 |
| 209 | armor/thunder_wing/boots.json | 24 | 0 | 8 | 0 | 0 | 0 | 0 | 0 |
| 210 | armor/thunder_wing/boots_legend.json | 24 | 0 | 8 | 0 | 0 | 0 | 0 | 0 |
| 211 | armor/thunder_wing/boots_rare.json | 24 | 0 | 8 | 0 | 0 | 0 | 0 | 0 |
| 212 | armor/thunder_wing/leggings_legend.json | 24 | 0 | 8 | 0 | 0 | 0 | 0 | 0 |
| 213 | armor/thunder_wing/leggings_rare.json | 24 | 0 | 8 | 0 | 0 | 0 | 0 | 0 |
| 214 | look/a/armor/tower_scale/boots.json | 24 | 0 | 8 | 0 | 0 | 0 | 0 | 0 |
| 215 | look/a/armor/tower_scale/leggings.json | 24 | 0 | 8 | 0 | 0 | 0 | 0 | 0 |
| 216 | look/a/moon_tide_staff.json | 24 | 0 | 8 | 0 | 0 | 0 | 0 | 0 |
| 217 | look/a/shrine_bell_staff.json | 24 | 0 | 8 | 0 | 0 | 0 | 0 | 0 |
| 218 | look/a/whale_rib_longbow.json | 24 | 0 | 8 | 0 | 0 | 0 | 0 | 0 |
| 219 | look/a/whale_rib_longbow_pull0.json | 24 | 0 | 8 | 0 | 0 | 0 | 0 | 0 |
| 220 | look/a/whale_rib_longbow_pull1.json | 24 | 0 | 8 | 0 | 0 | 0 | 0 | 0 |
| 221 | look/a/whale_rib_longbow_pull2.json | 24 | 0 | 8 | 0 | 0 | 0 | 0 | 0 |
| 222 | look/a/wild_loom_bell_staff.json | 24 | 0 | 8 | 0 | 0 | 0 | 0 | 0 |
| 223 | look/d/prop_gx_ash.json | 24 | 0 | 8 | 0 | 0 | 0 | 0 | 0 |
| 224 | look/d/prop_gx_fire.json | 24 | 0 | 8 | 0 | 0 | 0 | 0 | 0 |
| 225 | look/d/prop_gx_shadow.json | 24 | 0 | 8 | 0 | 0 | 0 | 0 | 0 |
| 226 | look/d/prop_gx_temper.json | 24 | 0 | 8 | 0 | 0 | 0 | 0 | 0 |
| 227 | look/d/prop_gx_trap.json | 24 | 0 | 8 | 0 | 0 | 0 | 0 | 0 |
| 228 | look/d/prop_ice_spike.json | 24 | 0 | 8 | 0 | 0 | 0 | 0 | 0 |
| 229 | look/d/prop_my_melt.json | 24 | 0 | 8 | 0 | 0 | 0 | 0 | 0 |
| 230 | look/d/prop_my_moth.json | 24 | 0 | 8 | 0 | 0 | 0 | 0 | 0 |
| 231 | look/d/prop_pa_curse.json | 24 | 0 | 8 | 0 | 0 | 0 | 0 | 0 |
| 232 | look/d/prop_pa_whirl.json | 24 | 0 | 8 | 0 | 0 | 0 | 0 | 0 |
| 233 | look/d/prop_ss_forge_stomp.json | 24 | 0 | 8 | 0 | 0 | 0 | 0 | 0 |
| 234 | look/d/prop_ss_spark_burst.json | 24 | 0 | 8 | 0 | 0 | 0 | 0 | 0 |
| 235 | look/d/prop_water_spout.json | 24 | 0 | 8 | 0 | 0 | 0 | 0 | 0 |
| 236 | look/d/prop_whirlwind.json | 24 | 0 | 8 | 0 | 0 | 0 | 0 | 0 |
| 237 | ash_lizard.json | 22 | 0 | 4 | 0 | 0 | 0 | 209 | 0 |
| 238 | look/d/prop_spore.json | 21 | 0 | 7 | 0 | 0 | 0 | 0 | 0 |
| 239 | armor/stone_whale/chestplate_legend.json | 18 | 0 | 6 | 0 | 0 | 0 | 0 | 0 |
| 240 | fort_warlord.json | 18 | 0 | 6 | 0 | 0 | 0 | 0 | 0 |
| 241 | items/storm_crystal_shard/rare.json | 18 | 0 | 6 | 0 | 0 | 0 | 0 | 0 |
| 242 | items/wild_banner_spear/rare.json | 18 | 0 | 6 | 0 | 0 | 0 | 0 | 0 |
| 243 | items/wild_lure_staff/rare.json | 18 | 0 | 6 | 0 | 0 | 0 | 0 | 0 |
| 244 | items/wild_mourning_bell_staff/rare.json | 18 | 0 | 6 | 0 | 0 | 0 | 0 | 0 |
| 245 | look/a/armor/moon_walker/chestplate.json | 18 | 0 | 6 | 0 | 0 | 0 | 0 | 0 |
| 246 | look/d/prop_bone_spike.json | 18 | 0 | 6 | 0 | 0 | 0 | 0 | 0 |
| 247 | look/d/prop_crystal_spike.json | 18 | 0 | 6 | 0 | 0 | 0 | 0 | 0 |
| 248 | look/d/prop_lava_pillar.json | 18 | 0 | 6 | 0 | 0 | 0 | 0 | 0 |
| 249 | look/d/prop_light_pillar.json | 18 | 0 | 6 | 0 | 0 | 0 | 0 | 0 |
| 250 | look/d/prop_shell_spike.json | 18 | 0 | 6 | 0 | 0 | 0 | 0 | 0 |
| 251 | look/d/prop_tentacle.json | 18 | 0 | 6 | 0 | 0 | 0 | 0 | 0 |
| 252 | moss_crawler.json | 18 | 0 | 6 | 0 | 0 | 0 | 0 | 0 |
| 253 | tower_master.json | 18 | 0 | 6 | 0 | 0 | 0 | 0 | 0 |
| 254 | armor/ironclad/chestplate.json | 16 | 0 | 0 | 0 | 0 | 0 | 320 | 0 |
| 255 | armor/stone_whale/chestplate_rare.json | 15 | 0 | 5 | 0 | 0 | 0 | 0 | 0 |
| 256 | armor/tide_shell/chestplate.json | 15 | 0 | 5 | 0 | 0 | 0 | 0 | 0 |
| 257 | armor/tide_shell/chestplate_legend.json | 15 | 0 | 5 | 0 | 0 | 0 | 0 | 0 |
| 258 | armor/tide_shell/chestplate_rare.json | 15 | 0 | 5 | 0 | 0 | 0 | 0 | 0 |
| 259 | look/a/wild_hanged_longbow.json | 15 | 0 | 5 | 0 | 0 | 0 | 0 | 0 |
| 260 | look/a/wild_hanged_longbow_pull0.json | 15 | 0 | 5 | 0 | 0 | 0 | 0 | 0 |
| 261 | look/a/wild_hanged_longbow_pull1.json | 15 | 0 | 5 | 0 | 0 | 0 | 0 | 0 |
| 262 | look/a/wild_hanged_longbow_pull2.json | 15 | 0 | 5 | 0 | 0 | 0 | 0 | 0 |
| 263 | look/a/wild_quarry_hammer.json | 15 | 0 | 5 | 0 | 0 | 0 | 0 | 0 |
| 264 | look/a/wild_saltcrystal_greatsword.json | 15 | 0 | 5 | 0 | 0 | 0 | 0 | 0 |
| 265 | look/a/wild_scarecrow_bell_staff.json | 15 | 0 | 5 | 0 | 0 | 0 | 0 | 0 |
| 266 | look/a/wild_scribe_staff.json | 15 | 0 | 5 | 0 | 0 | 0 | 0 | 0 |
| 267 | prop_sk_hex_2.json | 15 | 0 | 5 | 0 | 0 | 0 | 1 | 0 |
| 268 | prop_ss_mu_meteor_fall.json | 15 | 0 | 5 | 0 | 0 | 0 | 0 | 0 |
| 269 | prop_ss_stardust_fall.json | 15 | 0 | 5 | 0 | 0 | 0 | 0 | 0 |
| 270 | armor/wild_lurelight/chestplate.json | 14 | 0 | 4 | 0 | 0 | 0 | 54 | 0 |
| 271 | armor/wild_lurelight/chestplate_rare.json | 14 | 0 | 4 | 0 | 0 | 0 | 54 | 0 |
| 272 | armor/stone_whale/helmet.json | 12 | 0 | 4 | 0 | 0 | 0 | 15 | 0 |
| 273 | armor/stone_whale/helmet_legend.json | 12 | 0 | 4 | 0 | 0 | 0 | 13 | 0 |
| 274 | armor/stone_whale/helmet_rare.json | 12 | 0 | 4 | 0 | 0 | 0 | 15 | 0 |
| 275 | bone_gull.json | 12 | 0 | 4 | 0 | 0 | 0 | 0 | 0 |
| 276 | items/box_tower/common.json | 12 | 0 | 4 | 0 | 0 | 0 | 0 | 0 |
| 277 | items/whale_bell_staff/rare.json | 12 | 0 | 4 | 0 | 0 | 0 | 0 | 0 |
| 278 | items/wild_fortress_greatsword/rare.json | 12 | 0 | 4 | 0 | 0 | 0 | 1 | 0 |
| 279 | lightning_gleaner.json | 12 | 0 | 4 | 0 | 0 | 0 | 0 | 0 |
| 280 | look/a/armor/divine_mistwalker/leggings.json | 12 | 0 | 4 | 0 | 0 | 0 | 0 | 0 |
| 281 | look/a/armor/peak_crossing/chestplate.json | 12 | 0 | 4 | 0 | 0 | 0 | 0 | 0 |
| 282 | look/a/armor/stone_whale/helmet.json | 12 | 0 | 4 | 0 | 0 | 0 | 0 | 0 |
| 283 | look/a/armor/thunder_wing/helmet.json | 12 | 0 | 4 | 0 | 0 | 0 | 0 | 0 |
| 284 | look/a/armor/wild_fortress/helmet.json | 12 | 0 | 4 | 0 | 0 | 0 | 0 | 0 |
| 285 | look/a/armor/wild_saltplate/helmet.json | 12 | 0 | 4 | 0 | 0 | 0 | 0 | 0 |
| 286 | look/a/armor/wild_stargazer/helmet.json | 12 | 0 | 4 | 0 | 0 | 0 | 0 | 0 |
| 287 | look/a/ember_ash_knife.json | 12 | 0 | 4 | 0 | 0 | 0 | 0 | 0 |
| 288 | look/a/ember_war_axe.json | 12 | 0 | 4 | 0 | 0 | 0 | 0 | 0 |
| 289 | look/a/prop_ss_blink.json | 12 | 0 | 4 | 0 | 0 | 0 | 0 | 0 |
| 290 | look/a/prop_ss_shield_bash.json | 12 | 0 | 4 | 0 | 0 | 0 | 0 | 0 |
| 291 | look/a/prop_ss_temper.json | 12 | 0 | 4 | 0 | 0 | 0 | 0 | 0 |
| 292 | look/a/shrine_hammer.json | 12 | 0 | 4 | 0 | 0 | 0 | 0 | 0 |
| 293 | look/a/shrine_sword.json | 12 | 0 | 4 | 0 | 0 | 0 | 0 | 0 |
| 294 | look/a/storm_bell_staff.json | 12 | 0 | 4 | 0 | 0 | 0 | 0 | 0 |
| 295 | look/a/wild_cloudcleaver_greatsword.json | 12 | 0 | 4 | 0 | 0 | 0 | 0 | 0 |
| 296 | look/a/wild_peak_totem.json | 12 | 0 | 4 | 0 | 0 | 0 | 0 | 0 |
| 297 | look/d/prop_lightning.json | 12 | 0 | 4 | 0 | 0 | 0 | 0 | 0 |
| 298 | mist_bird.json | 12 | 0 | 4 | 0 | 0 | 0 | 0 | 0 |
| 299 | mist_bird_s1.json | 12 | 0 | 4 | 0 | 0 | 0 | 0 | 0 |
| 300 | mist_bird_s2.json | 12 | 0 | 4 | 0 | 0 | 0 | 0 | 0 |
| 301 | past_shadow.json | 12 | 0 | 4 | 0 | 0 | 0 | 0 | 0 |
| 302 | rewinder.json | 12 | 0 | 4 | 0 | 0 | 0 | 0 | 0 |
| 303 | thunder_supplicant.json | 12 | 0 | 4 | 0 | 0 | 0 | 0 | 0 |
| 304 | lava_toad.json | 11 | 0 | 2 | 0 | 0 | 0 | 114 | 0 |
| 305 | prop_my_silence.json | 11 | 0 | 0 | 0 | 0 | 0 | 234 | 0 |
| 306 | armor/divine_bellkeeper/chestplate.json | 9 | 0 | 3 | 0 | 0 | 0 | 0 | 0 |
| 307 | armor/divine_bellkeeper/chestplate_legend.json | 9 | 0 | 3 | 0 | 0 | 0 | 0 | 0 |
| 308 | items/wild_shell_bell_staff/common.json | 9 | 0 | 3 | 0 | 0 | 0 | 0 | 0 |
| 309 | look/a/abyss_lamp_sword.json | 9 | 0 | 3 | 0 | 0 | 0 | 0 | 0 |
| 310 | look/a/prop_ss_shield_rush.json | 9 | 0 | 3 | 0 | 0 | 0 | 0 | 0 |
| 311 | look/a/tower_moon_staff.json | 9 | 0 | 3 | 0 | 0 | 0 | 0 | 0 |
| 312 | abyss_lightning_idol_s2.json | 6 | 0 | 2 | 0 | 0 | 0 | 2 | 0 |
| 313 | abyss_lightning_idol_s3.json | 6 | 0 | 2 | 0 | 0 | 0 | 2 | 0 |
| 314 | armor/tide_shell/helmet_legend.json | 6 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| 315 | coral_thrall__socket_main.json | 6 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| 316 | elder_sentinel__socket_main.json | 6 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| 317 | items/wild_skylark_bow/legend.json | 6 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| 318 | items/wild_skylark_bow/legend_pull0.json | 6 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| 319 | items/wild_skylark_bow/legend_pull1.json | 6 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| 320 | items/wild_skylark_bow/legend_pull2.json | 6 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| 321 | lamp_eye.json | 6 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| 322 | look/a/armor/abyss_diver/boots.json | 6 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| 323 | look/a/armor/divine_mistwalker/helmet.json | 6 | 0 | 2 | 0 | 8 | 0 | 0 | 0 |
| 324 | look/a/armor/ember/helmet.json | 6 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| 325 | look/a/armor/moon_walker/boots.json | 6 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| 326 | look/a/armor/stone_whale/chestplate.json | 6 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| 327 | look/a/armor/thunder_wing/leggings.json | 6 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| 328 | look/a/armor/tide_shell/boots.json | 6 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| 329 | look/a/armor/tide_shell/chestplate.json | 6 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| 330 | look/a/armor/tide_shell/helmet.json | 6 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| 331 | look/a/armor/tide_wader/chestplate.json | 6 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| 332 | look/a/armor/wild_belfry/helmet.json | 6 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| 333 | look/a/armor/wild_deepwarden/chestplate.json | 6 | 0 | 2 | 0 | 8 | 0 | 0 | 0 |
| 334 | look/a/armor/wild_delver/helmet.json | 6 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| 335 | look/a/armor/wild_hanged/chestplate.json | 6 | 0 | 2 | 0 | 8 | 0 | 0 | 0 |
| 336 | look/a/armor/wild_sailcloth/chestplate.json | 6 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| 337 | look/a/prop_ss_wind_rend_fly.json | 6 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| 338 | ox_smith.json | 6 | 0 | 2 | 0 | 0 | 0 | 13 | 0 |
| 339 | rib_archer__socket_off.json | 6 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| 340 | sand_burrower.json | 6 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| 341 | temple_keeper.json | 6 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| 342 | tide_heart_p2.json | 6 | 0 | 0 | 0 | 0 | 0 | 121 | 0 |
| 343 | watcher.json | 6 | 0 | 0 | 0 | 0 | 0 | 137 | 0 |
| 344 | tide_heart_p1.json | 5 | 0 | 0 | 0 | 0 | 0 | 113 | 0 |
| 345 | tide_heart_p3.json | 5 | 0 | 0 | 0 | 0 | 0 | 119 | 0 |
| 346 | armor/wild_oilskin/chestplate.json | 4 | 0 | 0 | 0 | 0 | 0 | 97 | 0 |
| 347 | armor/stone_whale/chestplate.json | 3 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| 348 | armor/tide_shell/helmet.json | 3 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| 349 | armor/tide_shell/helmet_rare.json | 3 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| 350 | drift_hermit.json | 3 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| 351 | ember_keeper.json | 3 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| 352 | feral_dog.json | 3 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| 353 | items/abyss_fluke_bow/legend_pull2.json | 3 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| 354 | items/tide_shell_trident/rare.json | 3 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| 355 | items/wild_chain_greatsword/rare.json | 3 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| 356 | lamp_moth.json | 3 | 0 | 0 | 0 | 0 | 0 | 74 | 0 |
| 357 | look/a/abyss_fluke_bow_pull2.json | 3 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| 358 | look/a/armor/wayfarer/helmet.json | 3 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| 359 | look/a/armor/wild_deepwarden/helmet.json | 3 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| 360 | look/a/armor/wild_soot/helmet.json | 3 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| 361 | look/a/moon_waning_bow_pull2.json | 3 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| 362 | look/a/whale_bow_pull2.json | 3 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| 363 | look/a/wild_ashhook_bow_pull2.json | 3 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| 364 | look/a/wild_banner_spear.json | 3 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| 365 | look/a/wild_bonespike_bow_pull2.json | 3 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| 366 | look/a/wild_bonestring_bow_pull2.json | 3 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| 367 | look/a/wild_crow_bow_pull2.json | 3 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| 368 | look/a/wild_gull_bow_pull2.json | 3 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| 369 | look/a/wild_lantern_bow_pull2.json | 3 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| 370 | look/a/wild_nacre_bow_pull2.json | 3 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| 371 | look/a/wild_windcutter_bow_pull2.json | 3 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| 372 | lord_salt.json | 3 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| 373 | moon_core.json | 3 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| 374 | thunder_wing_mid.json | 3 | 0 | 0 | 0 | 0 | 0 | 65 | 0 |
| 375 | armor/wild_hanged/chestplate.json | 2 | 0 | 0 | 0 | 0 | 0 | 55 | 0 |
| 376 | armor/wild_hanged/chestplate_legend.json | 2 | 0 | 0 | 0 | 0 | 0 | 55 | 0 |
| 377 | armor/wild_windweave/boots.json | 2 | 0 | 0 | 0 | 0 | 0 | 52 | 0 |
| 378 | armor/wild_windweave/boots_rare.json | 2 | 0 | 0 | 0 | 0 | 0 | 52 | 0 |
| 379 | thunder_wing_far.json | 2 | 0 | 0 | 0 | 0 | 0 | 58 | 0 |
| 380 | armor/wild_soot/chestplate.json | 1 | 0 | 0 | 0 | 0 | 0 | 22 | 0 |
| 381 | armor/wild_soot/chestplate_rare.json | 1 | 0 | 0 | 0 | 0 | 0 | 22 | 0 |
| 382 | armor/wild_stargazer/helmet.json | 1 | 0 | 0 | 0 | 0 | 0 | 23 | 0 |
| 383 | armor/wild_stargazer/helmet_legend.json | 1 | 0 | 0 | 0 | 0 | 0 | 23 | 0 |
| 384 | ember_heart_p2.json | 1 | 0 | 0 | 0 | 0 | 0 | 8 | 1 |
| 385 | ember_titan_mid.json | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 1 |
| 386 | mirror_bearer.json | 1 | 0 | 0 | 0 | 0 | 0 | 23 | 0 |
| 387 | pit_foreman.json | 1 | 0 | 0 | 0 | 0 | 0 | 22 | 0 |
| 388 | stone_whale.json | 1 | 0 | 0 | 0 | 0 | 0 | 37 | 0 |
| 389 | storm_heart_p2.json | 1 | 0 | 0 | 0 | 0 | 0 | 29 | 0 |
| 390 | storm_heart_p3.json | 1 | 0 | 0 | 0 | 0 | 0 | 33 | 0 |

## 骨ごとの詳細 (上位 25 個)

### look/d/prop_ss_echo_strike.json

| 骨 | 三角形 | 開いた辺 | 輪 | 非多様体 | 向き違い | つぶれ | 逆 | 透け | 付け根 |
|---|---|---|---|---|---|---|---|---|---|
| root | 196 | 0 | 0 | 0 | 0 | 0 | 0 | 85720 | - |

### look/d/prop_ss_whale_sweep.json

| 骨 | 三角形 | 開いた辺 | 輪 | 非多様体 | 向き違い | つぶれ | 逆 | 透け | 付け根 |
|---|---|---|---|---|---|---|---|---|---|
| root | 520 | 0 | 0 | 0 | 0 | 0 | 0 | 61712 | - |

### look/d/prop_ss_deep_echo.json

| 骨 | 三角形 | 開いた辺 | 輪 | 非多様体 | 向き違い | つぶれ | 逆 | 透け | 付け根 |
|---|---|---|---|---|---|---|---|---|---|
| root | 304 | 0 | 0 | 0 | 0 | 0 | 0 | 46220 | - |

### look/d/prop_ss_snare_shot.json

| 骨 | 三角形 | 開いた辺 | 輪 | 非多様体 | 向き違い | つぶれ | 逆 | 透け | 付け根 |
|---|---|---|---|---|---|---|---|---|---|
| root | 358 | 0 | 0 | 0 | 0 | 0 | 0 | 41449 | - |

### look/d/prop_ss_deep_pull.json

| 骨 | 三角形 | 開いた辺 | 輪 | 非多様体 | 向き違い | つぶれ | 逆 | 透け | 付け根 |
|---|---|---|---|---|---|---|---|---|---|
| root | 228 | 0 | 0 | 0 | 0 | 0 | 0 | 39068 | - |

### look/d/prop_ss_shield_rush.json

| 骨 | 三角形 | 開いた辺 | 輪 | 非多様体 | 向き違い | つぶれ | 逆 | 透け | 付け根 |
|---|---|---|---|---|---|---|---|---|---|
| root | 386 | 0 | 0 | 0 | 0 | 0 | 0 | 38991 | - |

### look/d/prop_ss_temper.json

| 骨 | 三角形 | 開いた辺 | 輪 | 非多様体 | 向き違い | つぶれ | 逆 | 透け | 付け根 |
|---|---|---|---|---|---|---|---|---|---|
| root | 368 | 0 | 0 | 0 | 0 | 0 | 0 | 35916 | - |

### look/d/prop_ss_frost_tide.json

| 骨 | 三角形 | 開いた辺 | 輪 | 非多様体 | 向き違い | つぶれ | 逆 | 透け | 付け根 |
|---|---|---|---|---|---|---|---|---|---|
| root | 484 | 0 | 0 | 0 | 0 | 0 | 0 | 34405 | - |

### look/d/prop_ss_thunder_bolt.json

| 骨 | 三角形 | 開いた辺 | 輪 | 非多様体 | 向き違い | つぶれ | 逆 | 透け | 付け根 |
|---|---|---|---|---|---|---|---|---|---|
| root | 172 | 0 | 0 | 0 | 0 | 0 | 0 | 33864 | - |

### look/d/prop_ss_ember_hammer.json

| 骨 | 三角形 | 開いた辺 | 輪 | 非多様体 | 向き違い | つぶれ | 逆 | 透け | 付け根 |
|---|---|---|---|---|---|---|---|---|---|
| root | 302 | 0 | 0 | 0 | 0 | 0 | 0 | 33145 | - |

### look/d/prop_ss_mist_veil.json

| 骨 | 三角形 | 開いた辺 | 輪 | 非多様体 | 向き違い | つぶれ | 逆 | 透け | 付け根 |
|---|---|---|---|---|---|---|---|---|---|
| root | 86 | 0 | 0 | 0 | 0 | 0 | 0 | 32691 | - |

### look/d/prop_ss_blink.json

| 骨 | 三角形 | 開いた辺 | 輪 | 非多様体 | 向き違い | つぶれ | 逆 | 透け | 付け根 |
|---|---|---|---|---|---|---|---|---|---|
| root | 72 | 0 | 0 | 0 | 0 | 0 | 0 | 32370 | - |

### look/d/prop_ss_wind_rend_fly.json

| 骨 | 三角形 | 開いた辺 | 輪 | 非多様体 | 向き違い | つぶれ | 逆 | 透け | 付け根 |
|---|---|---|---|---|---|---|---|---|---|
| root | 150 | 0 | 0 | 0 | 0 | 0 | 0 | 30784 | - |

### look/d/prop_ss_ember_orb.json

| 骨 | 三角形 | 開いた辺 | 輪 | 非多様体 | 向き違い | つぶれ | 逆 | 透け | 付け根 |
|---|---|---|---|---|---|---|---|---|---|
| root | 196 | 0 | 0 | 0 | 0 | 0 | 0 | 29506 | - |

### look/d/prop_ss_grave_bell_fall.json

| 骨 | 三角形 | 開いた辺 | 輪 | 非多様体 | 向き違い | つぶれ | 逆 | 透け | 付け根 |
|---|---|---|---|---|---|---|---|---|---|
| root | 414 | 0 | 0 | 0 | 0 | 0 | 0 | 29059 | - |

### look/d/prop_ss_lunge.json

| 骨 | 三角形 | 開いた辺 | 輪 | 非多様体 | 向き違い | つぶれ | 逆 | 透け | 付け根 |
|---|---|---|---|---|---|---|---|---|---|
| root | 234 | 0 | 0 | 0 | 0 | 0 | 0 | 26330 | - |

### look/d/prop_ss_sky_rain.json

| 骨 | 三角形 | 開いた辺 | 輪 | 非多様体 | 向き違い | つぶれ | 逆 | 透け | 付け根 |
|---|---|---|---|---|---|---|---|---|---|
| root | 370 | 0 | 0 | 0 | 0 | 0 | 0 | 25883 | - |

### look/d/prop_ss_cloud_pierce_fly.json

| 骨 | 三角形 | 開いた辺 | 輪 | 非多様体 | 向き違い | つぶれ | 逆 | 透け | 付け根 |
|---|---|---|---|---|---|---|---|---|---|
| root | 144 | 0 | 0 | 0 | 0 | 0 | 0 | 25553 | - |

### look/d/prop_ss_titan_cleave.json

| 骨 | 三角形 | 開いた辺 | 輪 | 非多様体 | 向き違い | つぶれ | 逆 | 透け | 付け根 |
|---|---|---|---|---|---|---|---|---|---|
| root | 384 | 0 | 0 | 0 | 0 | 0 | 0 | 24798 | - |

### look/d/prop_sk_hex_0.json

| 骨 | 三角形 | 開いた辺 | 輪 | 非多様体 | 向き違い | つぶれ | 逆 | 透け | 付け根 |
|---|---|---|---|---|---|---|---|---|---|
| root | 152 | 0 | 0 | 0 | 0 | 0 | 0 | 22662 | - |

### look/d/prop_ss_stardust.json

| 骨 | 三角形 | 開いた辺 | 輪 | 非多様体 | 向き違い | つぶれ | 逆 | 透け | 付け根 |
|---|---|---|---|---|---|---|---|---|---|
| root | 260 | 0 | 0 | 0 | 0 | 0 | 0 | 22238 | - |

### look/d/prop_ss_backstep.json

| 骨 | 三角形 | 開いた辺 | 輪 | 非多様体 | 向き違い | つぶれ | 逆 | 透け | 付け根 |
|---|---|---|---|---|---|---|---|---|---|
| root | 434 | 0 | 0 | 0 | 0 | 0 | 0 | 20861 | - |

### look/d/prop_sk_hex_1.json

| 骨 | 三角形 | 開いた辺 | 輪 | 非多様体 | 向き違い | つぶれ | 逆 | 透け | 付け根 |
|---|---|---|---|---|---|---|---|---|---|
| root | 106 | 0 | 0 | 0 | 0 | 0 | 0 | 20280 | - |

### look/d/prop_sk_hex_3.json

| 骨 | 三角形 | 開いた辺 | 輪 | 非多様体 | 向き違い | つぶれ | 逆 | 透け | 付け根 |
|---|---|---|---|---|---|---|---|---|---|
| root | 162 | 0 | 0 | 0 | 0 | 0 | 0 | 19656 | - |

### look/d/prop_ss_ward_song.json

| 骨 | 三角形 | 開いた辺 | 輪 | 非多様体 | 向き違い | つぶれ | 逆 | 透け | 付け根 |
|---|---|---|---|---|---|---|---|---|---|
| root | 534 | 0 | 0 | 0 | 0 | 0 | 0 | 19580 | - |

## キューブの geo (低ポリが無いときの戻り先・防具・武器の元モデル)

5 個を、外から撃った光線の最初の当たりが裏面かどうかで検査 (tools/fix_geo_face_sides.holes)。透けあり 0 個。

## ブロックモデル

面の欠け・宙に浮く部品なし。
