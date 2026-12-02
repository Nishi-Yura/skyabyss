# -*- coding: utf-8 -*-
"""子だくさんの母（npc_guest_mother）の箱の模型（12/02、手順 1 のラフ。組 npc10）。
  python -I tools/models/mob/npc_guest_mother_final.py <出力フォルダ>
町の家（quest_house_5）に来る客。雷の夜に子どもたちが窓の外を数える、ランタンを三つ頼む母（town/ch3_lanterns）。
形: 後ろで結んだ頭巾（結び目から 2 本の垂れ）と額の髪 / 足首までの裾広がりの長い衣と、胸当て付きの前掛け（大きな物入れ）/
袖をまくった腕で、胸の前に一番下の子をくるんだおくるみを抱く（受け口 prop_r。両手が胸の前で寄る今の geo に合わせる）。
色: 煉瓦の赤の衣・生成りの前掛け・若草の頭巾・栗色の髪・おくるみは生成りに空色の縞。光る所はなし。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box  # noqa: E402
from npc10_kit import M, pair, arm, rod3, head, run, pivots, draw  # noqa: E402

NAME = 'npc_guest_mother'

MATS = {
    'sk': M('#6a3a26', '#f0c4a0', 'plain', 0.2),
    'dr': M('#3a1612', '#b45c46', 'cloth', 0.3),
    'ap': M('#6a6250', '#f4ecd8', 'cloth', 0.2),
    'sc': M('#22301a', '#94aa66', 'cloth', 0.3),
    'hr': M('#22140c', '#7a4a2c', 'hair', 0.3),
    'bt': M('#1a120c', '#6a4a34', 'leather', 0.4),
    'bl': M('#6a6450', '#f6f1e2', 'cloth', 0.2),
    'bs': M('#8a5a48', '#ffd8c4', 'plain', 0.1),
}
P = {
    'c': '#6e8450', 'C': '#b0c47e', 'h': '#5a3420', 'H': '#7a4a2c', 's': '#ecbc98', 'd': '#cc9a7a', 'b': '#5a3420',
    'W': '#f6f2ea', 'e': '#4a2e1e', 'r': '#e89a86', 'L': '#a04a40', 'm': '#c45a50',
    'a': '#a89c80', 'A': '#d8ccb0', 'k': '#2a1410', 'y': '#8ab8dc', 'Y': '#c8e2f4', 'p': '#a06050', 'n': '#ffe0cc',
    'q': '#6a2a20', 'Q': '#d47a60',
}

FACE = [
    'cccccccccccccccc',
    'cccccccccccccccc',
    'CCCCCCCCCCCCCCCC',
    'hhhhhhhHHhhhhhhh',
    'hhhsssssssssshhh',
    'hsbbbssssssbbbsh',
    'hsWeesssssseeWsh',
    'hssddssssssddssh',
    'hsrrsssddsssrrsh',
    'hssssssssssssssh',
    'hssssLmmmmLssssh',
    'hssssssLLssssssh',
    'hssssssssssssssh',
    'hssssssssssssssh',
    'hhsssssssssssshh',
    'hhsssssssssssshh',
]


def model():
    pv = pivots(NAME)
    b = [head(FACE, P)]
    # 頭巾: 頭の上と後ろを包み、後ろの結び目（hairB）から 2 本の垂れ。耳の脇に髪
    sc = Box('scarf', 'head', [-4.5, 27.2, -4.5], [4.5, 30.3, 4.5], 'sc')
    draw(sc, 'up', lambda x, y, w, h: 'c' if (x * 2 + y) % 6 == 0 else '.', P)
    for f in ('north', 'east', 'west'):
        draw(sc, f, lambda x, y, w, h: 'C' if y == h - 1 else ('c' if (x + y) % 6 == 0 else '.'), P)
    b += [sc, Box('scarf_back', 'head', [-4.5, 23.4, 1.6], [4.5, 27.6, 4.5], 'sc')]
    b += pair(Box('hair_side_l', 'head', [3.6, 22.6, -3.6], [4.5, 27.4, 1.8], 'hr'))
    b += [Box('knot', 'hairB', [-1.6, 24.4, 4.2], [1.6, 26.8, 5.8], 'sc')]
    tail = rod3('tail_l', 'hairB', (0.6, 25.2, 4.9), (2.4, 20.6, 5.6), 1.8, 0.6, 'sc')
    b += pair(tail)
    # 衣: 胴（襟ぐりに生成りの襟）・前掛けの胸当てと腰紐・後ろの蝶結び
    tor = Box('torso', 'body', [-4.2, 11.6, -2.1], [4.2, 21.8, 2.1], 'dr')
    b += [tor, Box('collar', 'body', [-2.6, 20.6, -2.4], [2.6, 22.0, -1.8], 'ap')]
    bib = Box('bib', 'body', [-2.9, 13.0, -2.5], [2.9, 19.2, -2.0], 'ap')
    draw(bib, 'north', lambda x, y, w, h: 'a' if x in (0, w - 1) or y == 0 else '.', P)
    band = Box('waist', 'body', [-4.4, 12.4, -2.4], [4.4, 13.6, 2.4], 'ap')
    b += [bib, band]
    b += pair(Box('bib_strap_l', 'body', [2.0, 19.0, -2.4], [3.0, 21.9, 2.3], 'ap'))
    b += pair(rod3('bow_l', 'body', (0.2, 13.0, 2.6), (2.6, 14.4, 2.8), 1.6, 0.6, 'ap'),
              rod3('bowtail_l', 'body', (0.4, 12.8, 2.6), (1.4, 10.0, 2.9), 1.2, 0.5, 'ap'))
    b.append(Box('bow_knot', 'body', [-0.7, 12.4, 2.3], [0.7, 13.8, 3.1], 'ap'))
    # 足首までの裾広がりの長い衣（hem）・前掛けの裾（大きな物入れ）
    up = Box('skirt_up', 'hem', [-4.4, 6.4, -2.4], [4.4, 11.9, 2.4], 'dr')
    lo = Box('skirt_lo', 'hem', [-5.0, 0.6, -2.9], [5.0, 6.8, 2.9], 'dr')
    for f in ('north', 'south', 'east', 'west'):
        draw(lo, f, lambda x, y, w, h: 'Q' if y == h - 3 else ('q' if y >= h - 2 else ('q' if x % 4 == 0 and y > 2 else '.')), P)
        draw(up, f, lambda x, y, w, h: 'q' if x % 4 == 0 and y > 4 else '.', P)
    apron = Box('apron', 'hem', [-3.6, 2.2, -3.3], [3.6, 12.2, -2.3], 'ap')
    draw(apron, 'north', lambda x, y, w, h: 'a' if (y == 6 and 1 < x < w - 2) or (x in (2, w - 3) and 6 <= y <= 11) or (y == 11 and 1 < x < w - 2)
         else ('A' if y == h - 1 else '.'), P)
    b += [up, lo, apron]
    # 脚（長い裾の下）と靴のつま先
    for s, bone in ((1, 'legL'), (-1, 'legR')):
        x0, x1 = (0.2, 3.8) if s > 0 else (-3.8, -0.2)
        t = 'l' if s > 0 else 'r'
        b += [Box(f'leg_{t}', bone, [x0, 3.0, -1.8], [x1, 11.9, 1.8], 'dr'),
              Box(f'boot_{t}', bone, [x0 - 0.2, 0, -3.6], [x1 + 0.2, 3.2, 2.0], 'bt')]
    # 腕: 衣の袖を肘までまくる（上腕は衣、前腕は肌、肘にまくった袖の輪）
    for side in ('L', 'R'):
        t = side.lower()
        arms = arm(pv, side, 'sk', None, None, w=3.0, upper_mat='dr')
        ex, ey, ez = pv['fore' + side]
        b += arms
        b.append(Box(f'roll_{t}', 'arm' + side, [ex - 1.75, ey - 1.0, ez / 2 - 1.85], [ex + 1.75, ey + 0.6, ez / 2 + 1.85], 'ap'))
    # おくるみ（受け口 prop_r。両腕の上に横たえる）: 生成りの布に空色の縞・左の端に赤子の顔と頭巾
    bun = Box('bundle', 'prop_r', [-2.6, 15.2, -7.4], [4.4, 19.6, -2.2], 'bl')
    stripe = lambda x, y, w, h: 'y' if (x + y) % 7 == 0 else ('Y' if (x + y) % 7 == 1 else ('a' if y == h - 1 else '.'))
    for f in ('north', 'south', 'up'):
        draw(bun, f, stripe, P)
    b.append(bun)
    bh = Box('baby_hood', 'prop_r', [-5.4, 16.0, -7.2], [-2.2, 20.8, -2.6], 'bl')
    draw(bh, 'west', lambda x, y, w, h: 'y' if x in (0, w - 1) or y == 0 else '.', P)
    b.append(bh)
    bf = Box('baby_face', 'prop_r', [-4.9, 16.6, -7.7], [-2.7, 19.6, -7.0], 'bs')
    bf.art['north'] = (['....', '.p.p', '....', 'n..n', '..r.', '....'], P, '')
    b.append(bf)
    for t, x0 in (('l', 1.0), ('r', -2.2)):
        b.append(Box(f'hand_{t}', 'prop_' + t, [x0, 15.4, -8.0], [x0 + 2.2, 18.0, -6.6], 'sk'))
    return b


if __name__ == '__main__':
    run(NAME, model(), MATS)
