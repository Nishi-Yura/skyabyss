# -*- coding: utf-8 -*-
"""隊長トウヤ（npc_survivor_ash）の箱の模型（12/02、手順 1 のラフ。組 npc16）。
  python -I tools/models/mob/npc_survivor_ash_final.py <出力フォルダ>
淵の灰の層の野営に残った探掘隊の隊長（doc 36。心臓の手前の主の間まで案内する）。肩幅の広い年配の男、厳しい顔。
形: 灰色の短い刈り髪・眉から頬への古傷・無精髭 / 左肩だけの大きな鉄の肩当て（隊長の印）/ 右肩に担いだ鶴嘴（頭は背の後ろ）/
胸を斜めに渡る巻いた縄 / 腿までの灰の野外上着と紅の腰帯（両脇に垂れ）/ 背に横に巻いた寝具。
色: 灰をかぶった灰色の上着・紅の腰帯と襟巻き・鉄・麻縄の黄土。光る所は無し。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, seg  # noqa: E402
from ash_kit import draw  # noqa: E402
from npc_ember_kit import M, arm, legs, face_box, pair, pivots, rod_x, run  # noqa: E402

NAME = 'npc_survivor_ash'
PV = pivots(NAME)

MATS = {
    'sk': M('#5a3420', '#c88a62', 'plain', 0.2),
    'hr': M('#4a4848', '#d0ccc6', 'hair', 0.3),
    'ct': M('#22201e', '#9a948a'),
    'rd': M('#3a0a0a', '#c84a3a'),
    'pn': M('#161414', '#585250'),
    'bt': M('#0e0a08', '#4a3626', 'leather', 0.5),
    'lt': M('#22160e', '#7a5a3a', 'leather', 0.5),
    'ir': M('#16181c', '#a2a8b2', 'metal', 0.4),
    'wd': M('#2a1a0e', '#8a6038', 'wood', 0.5),
    'rp': M('#5a4422', '#d8b878', 'cloth', 0.3),
    'bd': M('#2a2a22', '#7a7a62', 'cloth', 0.3),
}

P = {'s': '#c08460', 'd': '#8a5638', 'h': '#b8b4ae', 'k': '#2a2420', 'w': '#e8e2d8', 'e': '#3a3430',
     'x': '#e0a888', 'X': '#7a3e2e', 'm': '#5a2a1e', 't': '#a07656', 'n': '#a46a4a'}

FACE = [
    'hhhhhhhhhhhhhhhh',
    'hhhhhhhhhhhhhhhh',
    'hhhhhhhhhhhhhhhh',
    'hsssssssssssssXh',
    'sssssssssssssXss',
    'skkkkssssskkkXks',
    'kkkkkssssskkXkks',
    'sweeksssssskeXws',
    'sdddsssnnsssddXs',
    'sssssssnnssssxXs',
    'ssssssdnndssxsss',
    'tsssssssssssssst',
    'tststmmmmmmststt',
    'ststsssssssststs',
    'tstststststststt',
    'dtdtdtdtdtdtdtdt',
]


def model():
    b = legs('pn', 'bt', boot_top=5.6)
    b += [Box('boot_cuff_l', 'legL', [-0.4, 4.8, -2.6], [4.3, 6.0, 2.5], 'bt')]
    # 胴: 灰の上着・襟巻き（頭より下）・紅の腰帯
    torso = Box('torso', 'body', [-4.6, 11.8, -2.5], [4.6, 21.4, 2.5], 'ct')
    draw(torso, 'north', lambda x, y, w, h: 'k' if x == w // 2 and y > 3 else ('b' if x in (w // 2 - 2, w // 2 + 1) and y % 4 == 2 and y > 3 else '.'),
         {'k': '#1a1816', 'b': '#c8c4bc'})
    b += [torso,
          Box('scarf', 'body', [-4.4, 20.0, -2.9], [4.4, 21.6, 2.9], 'rd'),
          Box('sash', 'body', [-4.8, 11.2, -2.8], [4.8, 13.2, 2.8], 'rd'),
          Box('sash_knot', 'body', [3.6, 10.8, -3.2], [5.2, 13.0, -1.6], 'rd'),
          rod_x('sash_tail_l', 'hem', (4.6, 11.4, -2.6), (4.8, 6.6, -3.2), 1.2, 0.5, 'rd')]
    # 腿までの上着の裾（hem。前は重ねて閉じる）
    sk = Box('skirt', 'hem', [-4.7, 6.4, -2.8], [4.7, 11.8, 2.8], 'ct')
    draw(sk, 'north', lambda x, y, w, h: 'k' if x == w // 2 + 2 else ('b' if y == h - 1 else '.'), {'k': '#1a1816', 'b': '#c8c4bc'})
    b.append(sk)
    # 胸を斜めに渡る巻いた縄（右肩から左腰へ。前と後ろ）と左腰の束
    b += [seg('rope_f', 'body', (-3.4, 21.0, -2.8), (3.6, 13.4, -2.8), 1.3, 1.0, 'rp'),
          seg('rope_b', 'body', (-3.4, 21.0, 2.8), (3.6, 13.4, 2.8), 1.3, 1.0, 'rp'),
          Box('rope_coil', 'body', [3.8, 12.0, -2.0], [5.6, 15.6, 2.0], 'rp')]
    # 腕: 左は下ろす。右は肩の前で鶴嘴の柄を握る（手は頭から外へ離す）
    b += arm(PV, 'L', 'ct', 'lt', w=3.4, fore_mat='ct', cuff='lt')
    ex, ey, ez = PV['foreR']
    hx, hy, hz = PV['prop_r']
    hx2 = -6.8
    b += [Box('upper_r', 'armR', [-7.9, ey - 1.0, -1.8], [-4.5, 21.8, 1.8], 'ct'),
          seg('fore_r', 'foreR', (-6.6, ey - 0.4, ez + 0.6), (hx2, hy - 0.8, hz + 0.8), 3.2, 3.2, 'ct'),
          seg('cuff_r', 'foreR', (hx2, hy - 1.8, hz + 1.6), (hx2, hy - 0.4, hz + 0.4), 3.5, 3.5, 'lt'),
          Box('hand_r', 'prop_r', [hx2 - 1.3, hy - 1.2, hz - 1.3], [hx2 + 1.3, hy + 1.2, hz + 1.3], 'lt')]
    # 左肩の大きな鉄の肩当て（2 枚重ね）
    b += [Box('pauldron', 'armL', [4.0, 19.8, -2.8], [6.4, 21.6, 2.8], 'ir'),
          Box('pauldron_top', 'armL', [6.2, 19.8, -2.8], [8.6, 22.8, 2.8], 'ir'),
          Box('pauldron_lo', 'armL', [5.4, 18.0, -2.6], [8.9, 20.2, 2.6], 'ir'),
          Box('pauldron_rim', 'armL', [8.4, 18.2, -2.9], [9.1, 22.4, 2.9], 'lt')]
    # 鶴嘴: 柄は手から肩の上を通って後ろ上へ、頭は背の後ろで上下に
    d = (0.0, 0.5, 1.0)
    a = (hx2, hy - 1.75, hz - 3.5)
    e = (hx2, hy + 5.2, hz + 10.4)
    b += [seg('pick_shaft', 'prop_r', a, e, 1.1, 1.1, 'wd'),
          seg('pick_head_up', 'prop_r', (hx2, e[1] - 0.4, e[2] + 0.2), (hx2, e[1] + 5.4, e[2] - 2.8), 1.6, 1.6, 'ir'),
          seg('pick_head_dn', 'prop_r', (hx2, e[1] + 0.4, e[2] - 0.2), (hx2, e[1] - 4.6, e[2] + 2.3), 1.6, 1.6, 'ir'),
          Box('pick_socket', 'prop_r', [hx2 - 1.1, e[1] - 1.3, e[2] - 1.3], [hx2 + 1.1, e[1] + 1.3, e[2] + 1.3], 'ir')]
    # 背の寝具（頭の下で止める）と紐
    pb = PV['prop_back']
    b += [Box('bedroll', 'prop_back', [-4.4, 18.4, 2.4], [4.4, 21.2, 5.4], 'bd'),
          Box('bed_strap_l', 'prop_back', [2.4, 18.2, 2.2], [3.2, 21.4, 5.6], 'lt'),
          Box('bed_end_l', 'prop_back', [4.2, 18.6, 2.6], [4.7, 21.0, 5.2], 'rp')]
    # 頭: 灰色の刈り髪
    b.append(face_box(FACE, P))
    b += [Box('hair_top', 'head', [-4.25, 28.8, -4.25], [4.25, 30.0, 4.25], 'hr'),
          Box('hair_side_l', 'head', [3.8, 25.6, -2.0], [4.3, 28.6, 4.3], 'hr'),
          Box('hair_back', 'hairB', [-4.3, 23.6, 3.8], [4.3, 28.6, 4.3], 'hr')]
    return pair(b, ('hair_side_l', 'bed_strap_l', 'bed_end_l', 'sash_tail_l'))


if __name__ == '__main__':
    run(NAME, model(), MATS)
