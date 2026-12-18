# -*- coding: utf-8 -*-
"""鍛冶師（npc_smith）の箱の模型（12/02、手順 1 のラフ。組 npc16）。
  python -I tools/models/mob/npc_smith_final.py <出力フォルダ>
町の鍛冶場の係（attendant_smith。品を打つ・見る・粉）。働き盛りの男。砦鍛冶タタラ（白髭・鉢巻・禿げ頭）とは別の形。
形: 革の帽子に銅の縁の遮光眼鏡を上げて載せる / 黒い四角い髭 / 藍の作業着の袖をまくった太い腕、左は肘までの革の籠手 /
胸から腿までの黄土の革の前掛け（裾が二つに割れる）/ 腰の両脇に火箸と鑢を差す / 右手に柄の長い鍛冶槌を頭を下にして提げる。
色: 日焼けの肌・黒髪と黒髭・藍の作業着・黄土の革・炭色のズボン・銅の鋲。光る所は無し（町の中。火は炉にある）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, seg  # noqa: E402
from ash_kit import draw  # noqa: E402
from npc_ember_kit import M, arm, legs, face_box, pair, pivots, rod_x, run  # noqa: E402

NAME = 'npc_smith'
PV = pivots(NAME)

MATS = {
    'sk': M('#5e3420', '#d09068', 'plain', 0.2),
    'hr': M('#0c0a0a', '#3e3430', 'hair', 0.3),
    'sh': M('#141c30', '#4a5e86'),
    'ap': M('#3a2410', '#c09458', 'leather', 0.5),
    'gv': M('#1e120a', '#6a4428', 'leather', 0.6),
    'cp': M('#1a100a', '#6e4a30', 'leather', 0.5),
    'pn': M('#121214', '#4a464a'),
    'bt': M('#0c0806', '#3e2c1e', 'leather', 0.5),
    'cu': M('#4a1c0a', '#e8955a', 'metal', 0.4),
    'gl': M('#202a28', '#7ea8a0', 'plain', 0.2),
    'ir': M('#121418', '#7a828e', 'metal', 0.4),
    'wd': M('#2a1a0e', '#9a6c40', 'wood', 0.5),
}

P = {'s': '#c08058', 'd': '#8e5436', 'n': '#a86a46', 'k': '#141010', 'w': '#ece6dc', 'e': '#3a2a1e',
     'm': '#4a2014', 'B': '#1c1614', 'b': '#3a302c', 'r': '#a05c3e', 'S': '#d8a07a'}

FACE = [
    'kkkkkkkkkkkkkkkk',
    'kkkkkkkkkkkkkkkk',
    'kkkkkkkkkkkkkkkk',
    'kkkkkkkkkkkkkkkk',
    'kSssssssssssssSk',
    'ssssssssssssssss',
    'skkkksssssskkkks',
    'swweksssssskewws',
    'sdddssssssssddds',
    'ssssssnddnssssss',
    'ssssssdnndssssss',
    'BBssssssssssssBB',
    'BBBssssssssssBBB',
    'BBBBBBBBBBBBBBBB',
    'BBBBBBBBBBBBBBBB',
    'BBBBBBBBBBBBBBBB',
]


def beard_face(x, y, w, h):
    """四角い黒髭の前: 上 2 行が口髭、真ん中に口、下の縁を少し明るく（形を読ませる）"""
    mid = w / 2 - 0.5
    if y <= 1:
        return 'B' if abs(x - mid) > 1.2 else 'k'
    if y == 2 and abs(x - mid) <= 2.6:
        return 'm'
    if y == h - 1:
        return 'b'
    if (x + y) % 4 == 0:
        return 'k'
    return '.'


def model():
    b = legs('pn', 'bt', boot_top=5.2)
    b += [Box('torso', 'body', [-4.4, 11.8, -2.3], [4.4, 21.6, 2.3], 'sh'),
          Box('collar', 'body', [-3.0, 20.8, -2.6], [3.0, 21.8, 2.6], 'sh'),
          Box('belt', 'body', [-4.6, 11.4, -2.6], [4.6, 12.8, 2.6], 'gv'),
          Box('buckle', 'body', [-1.0, 11.2, -2.9], [1.0, 13.0, -2.4], 'cu')]
    # 黄土の前掛け: 胸当て（銅の鋲）・首紐・腰から腿の二つに割れた裾（hem）
    bib = Box('bib', 'body', [-3.4, 12.6, -2.9], [3.4, 20.0, -2.3], 'ap')
    draw(bib, 'north', lambda x, y, w, h: 'c' if (x in (1, w - 2) and y in (1, h - 2)) else
         ('p' if 4 <= x <= w - 5 and 6 <= y <= 9 else ('q' if 4 <= x <= w - 5 and y == 5 else '.')),
         {'c': '#f0a868', 'p': '#7a5630', 'q': '#e0bc80'})
    b += [bib,
          Box('neck_l', 'body', [1.8, 19.6, -2.8], [2.8, 21.9, 2.5], 'ap'),
          Box('tie_back', 'body', [-4.5, 12.8, 2.3], [4.5, 13.6, 2.8], 'ap'),
          Box('tie_knot', 'body', [-1.0, 12.4, 2.5], [1.0, 14.0, 3.2], 'ap'),
          rod_x('tie_end_l', 'hem', (0.5, 12.6, 2.9), (0.9, 8.6, 3.4), 0.8, 0.4, 'ap'),
          rod_x('tie_end_r', 'hem', (-0.5, 12.6, 2.9), (-0.9, 9.4, 3.3), 0.8, 0.4, 'ap')]
    flap = Box('apron', 'hem', [-4.0, 5.0, -3.0], [4.0, 11.8, -2.4], 'ap')
    draw(flap, 'north', lambda x, y, w, h: 'k' if x in (7, 8) and y > 5 else
         ('q' if y == h - 1 or (x in (0, w - 1) and y % 2 == 0) else ('p' if 2 <= x <= 5 and 3 <= y <= 6 else '.')),
         {'q': '#e0bc80', 'k': '#2a180a', 'p': '#7a5630'})
    b.append(flap)
    # 袖をまくった太い腕。左は肘までの革の籠手
    b += arm(PV, 'R', 'sh', 'sk', w=3.4, upper_bot=17.6, fore_mat='sk')
    b += arm(PV, 'L', 'sh', 'gv', w=3.4, upper_bot=17.6, fore_mat='gv', cuff='gv')
    b += [Box('roll_r', 'armR', [-7.6, 16.8, -1.8], [-4.2, 18.0, 2.4], 'sh'),
          Box('roll_l', 'armL', [4.2, 16.8, -1.8], [7.6, 18.0, 2.4], 'sh')]
    # 腰の両脇の道具: 左に火箸、右に鑢（革の輪に差す）
    b += [Box('loop_l', 'body', [4.3, 11.0, -1.2], [5.2, 13.0, 1.2], 'gv'),
          rod_x('tong_a', 'body', (4.9, 12.4, -0.4), (4.9, 5.6, -1.4), 0.5, 0.5, 'ir'),
          rod_x('tong_b', 'body', (4.9, 12.4, 0.5), (4.9, 5.6, 1.2), 0.5, 0.5, 'ir'),
          Box('loop_r', 'body', [-5.2, 11.0, -1.2], [-4.3, 13.0, 1.2], 'gv'),
          Box('file_grip', 'body', [-5.2, 12.6, -0.6], [-4.4, 14.6, 0.6], 'wd'),
          Box('file', 'body', [-5.1, 6.8, -0.5], [-4.6, 12.8, 0.5], 'ir')]
    # 柄の長い鍛冶槌（右手。頭を下にして提げる。頭は前後に打面と細い先）
    hx, hy, hz = PV['prop_r']
    cx = (PV['foreR'][0] + hx) / 2 - 0.6
    b += [Box('ham_grip', 'prop_r', [cx - 0.6, hy - 7.4, hz - 0.6], [cx + 0.6, hy + 1.6, hz + 0.6], 'wd'),
          Box('ham_head', 'prop_r', [cx - 1.4, hy - 10.4, hz - 2.6], [cx + 1.4, hy - 7.2, hz + 1.8], 'ir'),
          Box('ham_face', 'prop_r', [cx - 1.7, hy - 10.6, hz - 3.4], [cx + 1.7, hy - 7.0, hz - 2.4], 'ir'),
          Box('ham_peen', 'prop_r', [cx - 0.6, hy - 9.8, hz + 1.6], [cx + 0.6, hy - 7.8, hz + 3.6], 'ir'),
          Box('ham_band', 'prop_r', [cx - 0.8, hy - 7.6, hz - 0.8], [cx + 0.8, hy - 6.8, hz + 0.8], 'cu')]
    # 頭: 黒髪・四角い黒髭・革の帽子と上げた遮光眼鏡
    b.append(face_box(FACE, P))
    beard = Box('beard', 'head', [-4.3, 21.8, -4.7], [4.3, 23.8, -3.7], 'hr')
    draw(beard, 'north', beard_face, P)
    b += [beard,
          Box('beard_tip', 'head', [-2.0, 20.6, -4.6], [2.0, 22.0, -3.6], 'hr'),
          Box('beard_side_l', 'head', [3.7, 21.2, -4.4], [4.4, 25.2, -0.8], 'hr'),
          Box('hair_side_l', 'head', [3.8, 24.4, -0.8], [4.4, 27.2, 4.2], 'hr'),
          Box('hair_back', 'hairB', [-4.4, 23.0, 3.7], [4.4, 27.2, 4.4], 'hr'),
          Box('cap', 'head', [-4.5, 27.6, -4.5], [4.5, 30.2, 4.5], 'cp'),
          Box('cap_top', 'head', [-3.6, 30.0, -3.6], [3.6, 30.8, 3.6], 'cp'),
          Box('cap_seam', 'head', [-0.4, 29.8, -4.7], [0.4, 31.0, 4.7], 'gv'),
          Box('flap_l', 'head', [4.2, 24.6, -2.0], [4.9, 27.6, 1.6], 'cp'),
          Box('strap', 'head', [-4.8, 28.0, -4.8], [4.8, 29.0, 4.8], 'gv')]
    lens = Box('lens_l', 'head', [0.5, 27.8, -5.6], [3.5, 30.2, -4.6], 'cu')
    draw(lens, 'north', lambda x, y, w, h: 'g' if 0 < x < w - 1 and 0 < y < h - 1 else '.',
         {'g': '#8ec0b4'})
    lens.art['north'] = ([ln if i not in (1,) else ln[:2] + 'G' * 2 + ln[4:] for i, ln in enumerate(lens.art['north'][0])],
                         {'g': '#6a9890', 'G': '#d8f0e8'}, '')
    b += [lens, Box('bridge', 'head', [-0.6, 28.6, -5.3], [0.6, 29.4, -4.7], 'cu')]
    return pair(b, ('neck_l', 'beard_side_l', 'hair_side_l', 'flap_l', 'lens_l'))


if __name__ == '__main__':
    run(NAME, model(), MATS)
