# -*- coding: utf-8 -*-
"""鐘聞きのオトメ（npc_guest_bellwatch_crone）の箱の模型（12/02、手順 1 のラフ。組 npc04）。
  python -I tools/models/mob/npc_guest_bellwatch_crone_final.py <出力フォルダ>
鐘見の里（都の大鐘がいちばん遠くまで届く所）の老婆。目を閉じて鐘の音を数える。夫は岩鯨の背に登ったきり（gen_hamlet_folk.py 108 行）。前は -Z。
形: 背の丸い小柄な老婆（背に肩掛けの瘤、頭は少し前）/ 豆絞りの手拭いを姉さん被り、額の上に結び目 / 後ろに白い髷と真鍮の簪 /
小豆色の長着の裾が広がり、藍の前掛けに鐘の白抜き / 左手に数え玉の紐（木の玉 8 つと真鍮の 9 つめ）/ 右手に曲がった杖。語り部（青い尖り頭巾）とは頭も色も離す。
色: 長着は小豆 / 手拭いと前掛けは藍 / 肩掛けは生成り / 帯は芥子。光る所は無し。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from npc04_kit import Box, mir, pairs, rod_x, run, stamp, draw  # noqa: E402

NAME = 'npc_guest_bellwatch_crone'

MATS = {
    'kt': {'ramp': ['#26141a', '#331b21', '#42232a', '#522c33', '#62363c', '#734247', '#854f53', '#985e60'], 'pat': 'cloth', 'noise': 0.3},
    'sc': {'ramp': ['#121a30', '#18223c', '#1f2b4a', '#273558', '#304066', '#3a4c76', '#465a86', '#536a98'], 'pat': 'cloth', 'noise': 0.3},
    'sw': {'ramp': ['#6a6252', '#7c7462', '#8e8672', '#a09882', '#b2aa94', '#c2bba6', '#d0cab6', '#ded9c6'], 'pat': 'cloth', 'noise': 0.4},
    'ob': {'ramp': ['#4a3410', '#5e4416', '#74561c', '#8a6824', '#a07a2e', '#b48c3a', '#c69e4a', '#d6b060'], 'pat': 'cloth', 'noise': 0.3},
    'sk': {'ramp': ['#6e4a3a', '#825844', '#96674f', '#a8775c', '#b88769', '#c69878', '#d4a988', '#e0b998'], 'pat': 'plain', 'noise': 0.2},
    'hr': {'ramp': ['#8c8a88', '#a09e9c', '#b2b0ae', '#c2c0be', '#d0cecc', '#dcdad8', '#e8e6e4', '#f4f2f0'], 'pat': 'hair', 'noise': 0.3},
    'wd': {'ramp': ['#2a1a0e', '#3a2514', '#4c311b', '#5e3e23', '#704b2b', '#835a35', '#976b40', '#ab7d4d'], 'pat': 'wood'},
    'br': {'ramp': ['#4a2e0c', '#6a4412', '#8c5c1a', '#ac7624', '#c8923a', '#dcae54', '#ecc874', '#f8e2a0'], 'pat': 'metal', 'noise': 0.3},
    'tb': {'ramp': ['#7e786c', '#928c80', '#a6a094', '#b8b2a6', '#c8c3b8', '#d6d2c8', '#e2dfd6', '#eeece4'], 'pat': 'plain', 'noise': 0.2},
}

P = {'h': '#eeece8', 'k': '#2a1a16', 'd': '#96674f', 'n': '#a8775c', 'm': '#5e2e2a', 'r': '#c88070',
     'W': '#d8d0bc', 'y': '#c69e4a'}

FACE = [
    '................',
    '................',
    '................',
    '...dddd..dddd...',
    '................',
    '..hhhh....hhhh..',
    '.h............h.',
    '..kkkk....kkkk..',
    '..d..d....d..d..',
    '.......nn.......',
    '.rr...dnnd...rr.',
    '.rr..........rr.',
    '......mmmm......',
    '.....d....d.....',
    '................',
    '......dddd......',
]

BELL = [
    '...W...',
    '..WWW..',
    '.WWWWW.',
    '.WWWWW.',
    '.WWWWW.',
    'WWWWWWW',
    '...W...',
]


def dots(x, y, w, h):
    """豆絞り（藍に白の豆の点）"""
    return 'W' if (x % 4 == 1 and y % 4 == 1) or (x % 4 == 3 and y % 4 == 3) else '.'


def head():
    face = Box('head', 'head', [-4, 21.2, -4.6], [4, 29.2, 3.4], 'sk')
    face.art['north'] = (FACE, P, '')
    b = [face,
         Box('ear_l', 'head', [3.9, 24.0, -1.0], [4.5, 25.8, 0.4], 'sk'),
         Box('lock_l', 'head', [3.8, 21.8, -3.8], [4.6, 24.4, -1.2], 'hr'),
         # 手拭いの姉さん被り
         Box('scarf_top', 'head', [-4.4, 28.0, -5.0], [4.4, 29.8, 3.9], 'sc'),
         Box('scarf_back', 'head', [-4.4, 23.0, 3.0], [4.4, 29.8, 3.9], 'sc'),
         Box('scarf_side_l', 'head', [3.9, 24.0, -4.4], [4.5, 29.8, 3.6], 'sc'),
         Box('knot', 'head', [-1.0, 29.4, -4.6], [1.0, 30.8, -2.6], 'sc'),
         Box('knot_l', 'head', [0.8, 29.6, -4.4], [3.4, 30.6, -2.8], 'sc', rot=[0, 0, -22], pivot=[0.8, 30.1, -3.6]),
         # 白い髷と真鍮の簪（後ろの髪の骨で揺れる）
         Box('bun', 'hairB', [-2.2, 24.4, 3.4], [2.2, 28.6, 6.8], 'hr'),
         Box('pin', 'hairB', [-3.6, 26.8, 4.8], [3.6, 27.6, 5.6], 'br'),
         Box('pin_bead_l', 'hairB', [3.4, 26.6, 4.6], [4.4, 27.8, 5.8], 'br'),
         ]
    for x in b:
        if x.mat == 'sc':
            for f in ('north', 'south', 'east', 'west', 'up'):
                draw(x, f, dots, P)
    return pairs(b, ('ear_l', 'lock_l', 'scarf_side_l', 'knot_l', 'pin_bead_l'))


def body():
    b = [
        Box('torso', 'body', [-4.0, 11.8, -2.4], [4.0, 21.0, 2.4], 'kt'),
        # 丸い背: 肩掛けが背で盛り上がる
        Box('hump', 'body', [-3.6, 14.8, 2.0], [3.6, 21.0, 5.2], 'sw'),
        Box('shawl', 'body', [-4.6, 18.4, -2.8], [4.6, 21.6, 5.4], 'sw'),
        Box('hump_top', 'body', [-3.0, 21.4, 1.6], [3.0, 22.4, 4.6], 'sw'),
        Box('shawl_front', 'body', [-2.6, 15.6, -3.0], [2.6, 18.6, -2.4], 'sw'),
        Box('shawl_tip', 'body', [-1.4, 14.2, -3.1], [1.4, 15.8, -2.5], 'sw'),
        # 帯と後ろの結び
        Box('obi', 'body', [-4.2, 11.2, -2.8], [4.2, 13.4, 2.8], 'ob'),
        Box('obi_knot', 'body', [-1.8, 11.0, 2.6], [1.8, 13.8, 3.8], 'ob'),
        # 長着の裾（広がる）と藍の前掛け
        Box('hem_up', 'hem', [-4.2, 6.0, -2.9], [4.2, 12.0, 2.9], 'kt'),
        Box('hem_lo', 'hem', [-4.7, 1.0, -3.4], [4.7, 6.4, 3.4], 'kt'),
        Box('apron', 'hem', [-3.2, 2.4, -3.8], [3.2, 11.6, -2.8], 'sc'),
        Box('apron_tie', 'hem', [-3.3, 10.8, -3.9], [3.3, 11.8, -2.7], 'ob'),
        # 足袋と下駄
        Box('sock_l', 'legL', [0.6, 0.6, -2.4], [3.0, 3.2, 1.0], 'tb'),
        Box('sole_l', 'legL', [0.4, 0, -2.8], [3.2, 0.8, 1.2], 'wd'),
        # 腕: 袖と垂れた袂
        Box('sleeve_l', 'armL', [3.9, 15.4, -1.8], [6.7, 21.0, 1.8], 'kt'),
        Box('sleeve_bag_l', 'armL', [4.0, 13.4, 0.0], [6.6, 16.0, 2.6], 'kt'),
    ]
    by = {x.name: x for x in b}
    stamp(by['apron'], 'north', BELL, P, y0=4)
    draw(by['hem_lo'], 'north', lambda x, y, w, h: 'y' if y == h - 3 else '.', P)
    b = pairs(b, ('sock_l', 'sole_l', 'sleeve_l', 'sleeve_bag_l'))
    # 左手: 肘から前下へ、数え玉の紐を下げる
    b += [
        rod_x('fore_l', 'foreL', (5.3, 16.4, -0.4), (5.3, 12.6, -4.2), 2.6, 2.6, 'kt'),
        Box('hand_l', 'foreL', [4.1, 11.2, -5.6], [6.5, 13.2, -3.6], 'sk'),
        Box('cord_top', 'prop_l', [4.9, 10.0, -4.9], [5.7, 11.6, -4.1], 'ob'),
    ]
    for k in range(8):
        dx = 0.15 if k % 2 else -0.15
        y = 10.0 - (k + 1) * 0.85
        b.append(Box(f'bead{k}', 'prop_l', [4.8 + dx, y, -5.0], [5.8 + dx, y + 1.0, -4.0], 'wd'))
    b += [
        Box('bead9', 'prop_l', [4.6, 2.0, -5.2], [6.0, 3.4, -3.8], 'br'),
    ]
    # 右手: 下げて、曲がった杖を突く
    b += [
        rod_x('fore_r', 'foreR', (-5.0, 16.4, -0.2), (-5.0, 12.2, -2.2), 2.6, 2.6, 'kt'),
        Box('hand_r', 'foreR', [-6.2, 10.6, -3.4], [-3.8, 12.6, -1.2], 'sk'),
        Box('cane', 'prop_r', [-5.6, 0, -2.9], [-4.4, 13.0, -1.7], 'wd'),
        Box('cane_crook', 'prop_r', [-5.7, 12.6, -4.8], [-4.3, 14.0, -1.6], 'wd'),
        Box('cane_drop', 'prop_r', [-5.6, 11.4, -4.8], [-4.4, 12.8, -3.6], 'wd'),
    ]
    return b


if __name__ == '__main__':
    run(NAME, head() + body(), MATS)
