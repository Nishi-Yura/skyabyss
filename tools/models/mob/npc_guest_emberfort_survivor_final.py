# -*- coding: utf-8 -*-
"""灰見のシノ（npc_guest_emberfort_survivor）の箱の模型（12/02、手順 1 のラフ。組 npc06）。
  python -I tools/models/mob/npc_guest_emberfort_survivor_final.py <出力フォルダ>
灰見砦の見張りだった若い娘。あの晩も空を見ていた生き残り（町の客。台詞 guest_emberfort_survivor）。
形: 頭巾なしの黒茶の髪、高い一本の結い髪が背へ垂れる / 空色の長い襟巻き、二本の端が背で腰まで流れる /
砂色の短い外套（前が割れた裾）と革帯 / 右手に真鍮の遠眼鏡 / 背に砦から持ち出した鉄帯の小箱 / 細い脚に巻いた長靴。
灰の民の生き残り（頭巾と肩掛けの横広の影）とは逆に、縦に細く、背へ流れる線で見分ける。顔は若い大きな目・頬の灰の汚れ。
色: 砂の外套・空色の襟巻き・黒茶の髪・真鍮。光る所はない。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box  # noqa: E402
from ash_kit import draw  # noqa: E402
from npc_ember_kit import M, arm, legs, face_box, pair, pivots, rod_x, run  # noqa: E402

NAME = 'npc_guest_emberfort_survivor'
PV = pivots(NAME)

MATS = {
    'co': M('#3e301c', '#c8ae7c'),
    'sc': M('#18243a', '#7c9ab8'),
    'hr': M('#120a08', '#5a3622', 'hair', 0.4),
    'pn': M('#18161a', '#4e4a52'),
    'bt': M('#100a06', '#4e3826', 'leather', 0.5),
    'lt': M('#1e120a', '#7a5434', 'leather', 0.5),
    'sk': M('#6a4030', '#e0aa88', 'plain', 0.2),
    'br': M('#4a2e0c', '#f0cc7a', 'metal', 0.4),
    'wd': M('#2a1a0e', '#8a6038', 'wood', 0.5),
    'ir': M('#121418', '#6e7682', 'metal', 0.4),
}

P = {'h': '#2a1810', 's': '#d09a7a', 'b': '#3a2016', 'k': '#1a1010', 'K': '#5a7a9a', 'w': '#f4f0e8',
     'a': '#8a7a70', 'd': '#b07a5c', 'm': '#8a3e32'}

FACE = [
    'hhhhhhhhhhhhhhhh',
    'hhhhhhhhhhhhhhhh',
    'hhhhhhhhhhhhhhhh',
    'hhhhhhhhhhhhhhhh',
    'hhshhshhhhshhshh',
    'ssssssssssssssss',
    'ssbbbssssssbbbss',
    'sskkkkssssskkkks'[:15] + 's',
    'sskKwksssskwKkss',
    'sskKKksssskKKkss',
    'sssssssssssaaass',
    'sssssssdssssssss',
    'ssssssssssssssss',
    'ssssssmmmmssssss',
    'ssssssssssssssss',
    'ssssssssssssssss',
]


def model():
    b = legs('pn', 'bt', boot_top=7.0)
    b += [Box('wrap_l', 'legL', [-0.3, 4.4, -2.5], [4.2, 5.2, 2.4], 'lt'),
          Box('cuff_boot_l', 'legL', [-0.4, 6.6, -2.6], [4.3, 7.6, 2.5], 'lt')]
    # 外套: 胴・前の合わせ・帯・割れた裾（前は左右 2 枚、後ろは 1 枚）
    torso = Box('torso', 'body', [-4.3, 11.8, -2.2], [4.3, 21.6, 2.2], 'co')
    draw(torso, 'north', lambda x, y, w, h: 'l' if x == w // 2 - 1 + (1 if y < 6 else 0) else ('n' if x in (5, 12) and y % 4 == 1 else '.'),
         {'l': '#5a4428', 'n': '#2a2018'})
    b += [torso,
          Box('belt', 'body', [-4.5, 12.4, -2.5], [4.5, 13.8, 2.5], 'lt'),
          Box('buckle', 'body', [-0.9, 12.5, -2.8], [0.9, 13.7, -2.4], 'br'),
          Box('pouch_l', 'body', [3.0, 10.6, -2.8], [4.8, 13.2, -0.8], 'lt'),
          Box('coat_f_l', 'hem', [0.3, 6.0, -2.6], [4.6, 12.0, 0.2], 'co'),
          Box('coat_back', 'hem', [-4.6, 6.0, 0.0], [4.6, 12.0, 2.6], 'co')]
    # 背の小箱を負う紐（前の 2 本と肩）
    b += [Box('strap_l', 'body', [1.8, 13.8, -2.5], [2.8, 21.7, 2.5], 'lt')]
    # 腕: 右は前で遠眼鏡、左は脇に
    b += arm(PV, 'R', 'co', 'sk', w=2.8, cuff='lt')
    b += arm(PV, 'L', 'co', 'sk', w=2.8, cuff='lt')
    # 遠眼鏡（真鍮の 3 段、前上へ向ける）
    hx, hy, hz = PV['prop_r']
    cx = (PV['foreR'][0] + hx) / 2 - 0.6
    b += [rod_x('scope0', 'prop_r', (cx, hy - 0.4, hz + 1.6), (cx, hy + 0.9, hz - 2.6), 1.8, 1.8, 'br'),
          rod_x('scope1', 'prop_r', (cx, hy + 0.8, hz - 2.4), (cx, hy + 1.8, hz - 5.4), 1.4, 1.4, 'br'),
          rod_x('scope2', 'prop_r', (cx, hy + 1.7, hz - 5.2), (cx, hy + 2.4, hz - 7.4), 1.0, 1.0, 'br'),
          rod_x('scope_ring', 'prop_r', (cx, hy + 0.6, hz - 1.6), (cx, hy + 0.9, hz - 2.6), 2.0, 2.0, 'lt')]
    # 背の小箱（鉄の帯と錠）
    box = Box('chest', 'prop_back', [-3.2, 12.2, 2.4], [3.2, 18.2, 6.0], 'wd')
    b += [box,
          Box('chest_band_t', 'prop_back', [-3.3, 17.0, 2.3], [3.3, 17.8, 6.1], 'ir'),
          Box('chest_band_b', 'prop_back', [-3.3, 12.8, 2.3], [3.3, 13.6, 6.1], 'ir'),
          Box('chest_lock', 'prop_back', [-0.8, 14.4, 5.9], [0.8, 16.2, 6.4], 'br')]
    # 襟巻き: 首の巻きと、背へ流れる 2 本の端
    b += [Box('scarf', 'body', [-4.7, 19.6, -3.3], [4.7, 22.8, 3.3], 'sc'),
          Box('scarf_knot', 'body', [-3.0, 18.8, -3.7], [-0.6, 20.6, -2.9], 'sc'),
          rod_x('scarf_front', 'body', (-1.8, 19.4, -3.3), (-1.8, 14.2, -3.6), 1.8, 0.6, 'sc'),
          rod_x('scarf_tail_a', 'body', (-4.0, 21.0, 3.0), (-4.0, 12.6, 7.6), 2.2, 0.6, 'sc'),
          rod_x('scarf_tail_b', 'body', (4.0, 21.0, 3.0), (4.0, 14.6, 7.0), 1.8, 0.6, 'sc')]
    for t in b[-3:]:
        for f in ('north', 'south'):
            draw(t, f, lambda x, y, w, h: 'f' if y >= h - 2 and x % 2 == 0 else ('d' if y == h - 3 else '.'),
                 {'f': '#c8d6e4', 'd': '#18243a'})
    # 頭: 顔・前髪・脇と後ろの髪・高い結い髪
    b.append(face_box(FACE, P))
    b += [Box('hair_top', 'head', [-4.3, 28.6, -4.3], [4.3, 30.0, 4.5], 'hr'),
          Box('fringe', 'head', [-4.4, 27.6, -4.5], [4.4, 29.4, -3.9], 'hr'),
          Box('hair_side_l', 'head', [3.8, 22.6, -3.0], [4.5, 29.0, 4.4], 'hr'),
          Box('hair_back', 'head', [-4.4, 23.0, 3.8], [4.4, 29.0, 4.5], 'hr'),
          Box('tie', 'hairB', [-1.2, 27.6, 4.2], [1.2, 29.4, 5.6], 'sc'),
          rod_x('tail0', 'hairB', (0, 29.0, 5.2), (0, 21.6, 7.4), 2.6, 2.2, 'hr'),
          rod_x('tail1', 'hairB', (0, 22.2, 7.2), (0, 15.6, 6.8), 2.0, 1.8, 'hr')]
    return pair(b, ('wrap_l', 'cuff_boot_l', 'pouch_l', 'coat_f_l', 'strap_l', 'hair_side_l'))


if __name__ == '__main__':
    run(NAME, model(), MATS)
