# -*- coding: utf-8 -*-
"""宿の主（npc_innkeeper）の箱の模型（12/02、手順 1 のラフ。組 npc14）。
  python -I tools/models/mob/npc_innkeeper_final.py <出力フォルダ>
都の鐘の宿と土地の町の旅の宿の主。寝台を貸し、噂話ならいくらでもある（attendant_innkeeper）。前は -Z。骨は今の geo のまま。
形: 禿げた頭と横・後ろの髪、大きな垂れた口髭と顎鬚 / 突き出た腹と葡萄酒色の胴着、腕まくりの白い袖 /
胸から脛までの生成りの前掛け（胸当てに宿の鐘の印、背で結んだ紐）/ 左手で胸の前に掲げた泡の立つ大ジョッキ / 右手に提げた鍵の輪。
色: 胴着は葡萄酒の赤 / 袖と前掛けは生成り / ズボンは茶 / 髪と髭は白混じりの栗色 / ジョッキは木と鉄の箍。光る所はない。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, seg  # noqa: E402
from ash_kit import draw  # noqa: E402
from npc_ember_kit import M, pivots, arm, legs, face_box, pair, run  # noqa: E402

NAME = 'npc_innkeeper'

MATS = {
    'ws': M('#2e0e12', '#c0585a', 'cloth', 0.3),     # 葡萄酒色の胴着
    'sh': M('#6e665a', '#f8f0e0', 'cloth', 0.3),     # 白い袖
    'ap': M('#7a7058', '#fcf4dc', 'cloth', 0.2),     # 生成りの前掛け
    'pn': M('#1e140c', '#7a5638', 'cloth', 0.3),     # 茶のズボン
    'bt': M('#100a08', '#5a3e2c', 'leather', 0.5),
    'sk': M('#7a4a38', '#f6c4a0', 'plain', 0.2),
    'hr': M('#2a1a10', '#b49a84', 'hair', 0.5),      # 白混じりの栗色
    'wd': M('#2a180a', '#a8743e', 'wood', 0.4),
    'ir': M('#121216', '#7a7a86', 'metal', 0.5),
    'fm': M('#a89c84', '#ffffff', 'plain', 0.2),     # 泡
    'br': M('#3a2006', '#e8b850', 'metal', 0.4),     # 真鍮の鍵
}

P = {'s': '#f2c0a0', 'l': '#c88e70', 'w': '#f4f4ee', 'e': '#2a1a10', 'b': '#7a6050', 'n': '#e08a78',
     'N': '#c86a5a', 'm': '#5a2a20', 'u': '#9a8070', 'U': '#6a5040', 'r': '#f0988a', 'h': '#6a5040'}

FACE = [
    'ssssssssssssssss',
    'ssssssssssssssss',
    'slsssssssssssssl',
    'ssssssssssssssss',
    'hssssssssssssssh',
    'hsbbbbssssbbbbsh',
    'hssssssssssssssh',
    'hsswessssssewssh',
    'hssssssssssssssh',
    'hrrssssnnssssrrh',
    'hsssssnNNnsssssh',
    'hsuuuuuuuuuuuush',
    'huuUuuussuuuUuuh',
    'huusssmmmmsssuuh',
    'huuuuuuuuuuuuuuh',
    'uuuuuuuuuuuuuuuu',
]

SIDE = ('hair_side_l', 'stache_end_l', 'roll_l', 'tie_l')

BELL = [  # 宿の鐘の印（1 字 = 1 画素）
    '...rr...',
    '..rrrr..',
    '..rrrr..',
    '.rrrrrr.',
    'rrrrrrrr',
    '...rr...',
]


def model():
    pv = pivots(NAME)
    b = [face_box(FACE, P)]
    b += [
        # 禿げた頭の横と後ろの髪、垂れた口髭の端と顎鬚
        Box('hair_side_l', 'head', [3.6, 22.6, -2.2], [4.5, 26.8, 4.0], 'hr'),
        Box('hair_back', 'head', [-4.5, 22.4, 3.6], [4.5, 26.8, 4.5], 'hr'),
        Box('stache', 'head', [-3.4, 24.0, -4.5], [3.4, 25.0, -3.9], 'hr'),
        Box('stache_end_l', 'head', [2.6, 22.4, -4.5], [3.8, 24.4, -3.9], 'hr'),
        Box('beard', 'head', [-2.6, 21.0, -4.4], [2.6, 22.8, -3.0], 'hr'),
        # 胴着・突き出た腹・腕まくりの白い袖の襟元
        Box('torso', 'body', [-4.3, 11.6, -2.1], [4.3, 21.6, 2.1], 'ws'),
        Box('belly', 'body', [-3.8, 12.2, -3.9], [3.8, 18.8, -1.9], 'ws'),
        Box('belly_top', 'body', [-3.4, 18.6, -3.2], [3.4, 19.8, -1.9], 'ws'),
        Box('collar', 'body', [-2.2, 20.6, -2.4], [2.2, 21.8, -1.9], 'sh'),
        # 前掛け: 胸当て（腹に載る）・腰の紐・背の結び目・脛までの下（hem で揺れる）
        Box('bib', 'body', [-2.9, 13.0, -4.15], [2.9, 19.0, -3.8], 'ap'),
        Box('waist_tie', 'body', [-4.5, 12.0, -4.2], [4.5, 13.0, 2.4], 'ap'),
        Box('bow', 'body', [-1.8, 11.4, 2.3], [1.8, 13.6, 3.1], 'ap'),
        Box('tie_l', 'body', [0.4, 9.0, 2.4], [1.2, 11.6, 2.9], 'ap'),
        Box('neck_strap_l', 'body', [2.0, 18.8, -3.9], [2.8, 20.8, -2.0], 'ap'),
        Box('neck_strap_r', 'body', [-2.8, 18.8, -3.9], [-2.0, 20.8, -2.0], 'ap'),
        Box('apron', 'hem', [-3.9, 4.8, -3.8], [3.9, 12.4, -2.8], 'ap'),
    ]
    by = {x.name: x for x in b}

    def bell(x, y, w, h):
        ox, oy = (w - 8) // 2, 3
        return 'r' if 0 <= y - oy < 6 and 0 <= x - ox < 8 and BELL[y - oy][x - ox] == 'r' else '.'
    draw(by['apron'], 'north', bell, {'r': '#8a2a2e'})
    draw(by['bow'], 'south', lambda x, y, w, h: 'k' if x == w // 2 else '.', {'k': '#b8ac90'})
    # 胴着の前の打ち合わせのボタン（胸当ての脇から見える）
    draw(by['torso'], 'south', lambda x, y, w, h: 'k' if x == w // 2 and y > 2 else '.', {'k': '#4a1418'})
    # 右腕: 腕まくり（上は白い袖、前腕は肌）、提げた鍵の輪
    b += arm(pv, 'R', 'sh', 'sk', fore_mat='sk', cuff=None)
    rx, ry, rz = pv['prop_r']
    sx = (pv['foreR'][0] + rx) / 2 - 0.6
    b += [Box('roll_r', 'foreR', [sx - 1.7, 14.6, -1.6], [sx + 1.7, 16.2, 1.8], 'sh')]
    b += [
        Box('ring_top', 'prop_r', [sx - 1.6, ry - 1.9, rz - 0.3], [sx + 1.6, ry - 1.3, rz + 0.3], 'ir'),
        Box('ring_a', 'prop_r', [sx - 1.6, ry - 4.4, rz - 0.3], [sx - 1.0, ry - 1.3, rz + 0.3], 'ir'),
        Box('ring_b', 'prop_r', [sx + 1.0, ry - 4.4, rz - 0.3], [sx + 1.6, ry - 1.3, rz + 0.3], 'ir'),
        Box('ring_bot', 'prop_r', [sx - 1.6, ry - 4.4, rz - 0.3], [sx + 1.6, ry - 3.8, rz + 0.3], 'ir'),
    ]
    for k, (dx, ln) in enumerate(((-1.0, 3.6), (0.1, 4.6), (1.1, 3.0))):
        b += [Box(f'key{k}', 'prop_r', [sx + dx - 0.3, ry - 4.2 - ln, rz - 0.25], [sx + dx + 0.3, ry - 3.9, rz + 0.25], 'br'),
              Box(f'bit{k}', 'prop_r', [sx + dx - 0.3, ry - 4.2 - ln, rz - 1.1], [sx + dx + 0.3, ry - 3.4 - ln, rz - 0.2], 'br')]
    # 左腕: 上は白い袖、前腕（肌）は肘から胸の前の受け口へ。手は受け口の中でジョッキの取っ手を握る
    hx, hy, hz = pv['prop_l']
    b += [
        Box('upper_l', 'armL', [4.3, 15.0, -1.4], [7.5, 21.8, 1.6], 'sh'),
        Box('roll_l2', 'armL', [4.1, 15.0, -1.6], [7.7, 16.4, 1.8], 'sh'),
        seg('fore_l', 'foreL', [5.8, 16.0, -0.4], [hx + 0.8, hy + 0.2, hz + 1.2], 2.9, 2.9, 'sk'),
        Box('hand_l', 'prop_l', [hx - 1.2, hy - 1.2, hz - 1.1], [hx + 1.2, hy + 1.0, hz + 1.1], 'sk'),
        # 大ジョッキ（手の内側、胸の真ん中の前）: 胴・箍 2 本・泡・取っ手
        Box('mug', 'prop_l', [hx - 5.0, hy - 2.6, hz - 1.6], [hx - 1.6, hy + 2.6, hz + 1.6], 'wd'),
        Box('hoop_a', 'prop_l', [hx - 5.15, hy - 2.0, hz - 1.75], [hx - 1.45, hy - 1.3, hz + 1.75], 'ir'),
        Box('hoop_b', 'prop_l', [hx - 5.15, hy + 1.4, hz - 1.75], [hx - 1.45, hy + 2.1, hz + 1.75], 'ir'),
        Box('foam', 'prop_l', [hx - 5.2, hy + 2.4, hz - 1.8], [hx - 1.4, hy + 3.4, hz + 1.8], 'fm'),
        Box('foam_top', 'prop_l', [hx - 4.4, hy + 3.2, hz - 1.0], [hx - 2.4, hy + 3.9, hz + 1.0], 'fm'),
        Box('handle', 'prop_l', [hx - 1.7, hy - 1.6, hz - 0.4], [hx - 0.6, hy + 1.6, hz + 0.4], 'wd'),
    ]
    b += legs('pn', 'bt', boot_top=3.4)
    out = pair(b, SIDE)
    for nm, pb in (('hand_l', 'prop_l'), ('hand_r', 'prop_r')):
        h = next(x for x in out if x.name == nm)
        c = [(h.frm[i] + h.to[i]) / 2 for i in range(3)]
        d = sum((c[i] - pv[pb][i]) ** 2 for i in range(3)) ** 0.5
        assert d < 1.5, (nm, c, pv[pb], d)
    return out


if __name__ == '__main__':
    run(NAME, model(), MATS)
