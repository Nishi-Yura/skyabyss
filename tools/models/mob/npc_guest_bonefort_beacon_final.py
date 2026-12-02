# -*- coding: utf-8 -*-
"""狼煙番のトウジ（npc_guest_bonefort_beacon）の箱の模型（12/02、手順 1 のラフ。組 npc04）。
  python -I tools/models/mob/npc_guest_bonefort_beacon_final.py <出力フォルダ>
骨垣の砦村（岩鯨の北東）の狼煙番。晴れた晩に都へ三つの火を焚いて「無事」を送る、口数の少ない年配の男（gen_hamlet_folk.py 43 行）。前は -Z。
形: 肩を大きく覆い背で裾広がりになる藁の蓑 / 朱の鉢巻（後ろの端が髪の骨で揺れる）と刈った灰の髪 / 煤けた黒の短い上着に骨の留め具 /
背に三本の松明の束（三つの火）/ 左手に火の点いた松明を立てて持つ / 脚絆と草鞋。
色: 上着は煤の黒 / 蓑は藁 / 鉢巻と帯は朱 / 留め具は骨の白。光る所は左手の松明の火だけ。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from npc04_kit import Box, pairs, rod_x, run, draw  # noqa: E402
from ash_kit import rod_z  # noqa: E402

NAME = 'npc_guest_bonefort_beacon'

MATS = {
    'ct': {'ramp': ['#121214', '#18181b', '#1f1f23', '#27272b', '#303035', '#3a3a40', '#46464c', '#525259'], 'pat': 'cloth', 'noise': 0.4},
    'mn': {'ramp': ['#3a2c12', '#4c3a18', '#5e4a20', '#72592a', '#866a34', '#9a7c40', '#ae8e4e', '#c2a060'], 'pat': 'hair', 'noise': 0.5},
    'rd': {'ramp': ['#4a0e0a', '#62140e', '#7a1c12', '#922618', '#a8321e', '#bc4026', '#cc5030', '#da623c'], 'pat': 'cloth', 'noise': 0.3},
    'bn': {'ramp': ['#7c7464', '#90887a', '#a49c8e', '#b6afa2', '#c6c0b4', '#d4cfc4', '#e0dcd2', '#ecE9e0'.lower()], 'pat': 'plain', 'noise': 0.3},
    'lg': {'ramp': ['#3e3c38', '#4c4a45', '#5a5852', '#686660', '#76746e', '#84827c', '#92908a', '#a09e98'], 'pat': 'cloth', 'noise': 0.3},
    'sk': {'ramp': ['#5a3424', '#70422e', '#865239', '#9a6246', '#ac7354', '#bc8463', '#ca9573', '#d6a684'], 'pat': 'plain', 'noise': 0.3},
    'hr': {'ramp': ['#26252a', '#2f2e33', '#39383d', '#444348', '#504f54', '#5d5c61', '#6b6a6f', '#7a797e'], 'pat': 'hair', 'noise': 0.3},
    'wd': {'ramp': ['#2a1a0e', '#3a2514', '#4c311b', '#5e3e23', '#704b2b', '#835a35', '#976b40', '#ab7d4d'], 'pat': 'wood'},
    'ch': {'ramp': ['#0e0a08', '#160f0b', '#1e140e', '#281a12', '#3a1e12', '#5a2414', '#7a3018', '#9a3c1c'], 'pat': 'stone', 'noise': 0.6},
    'fl': {'ramp': ['#b8380c', '#d04c10', '#e26414', '#f07e1c', '#f89a2c', '#fcb444', '#fed064', '#ffe89a'], 'pat': 'plain', 'noise': 0.6, 'glow': True},
}

P = {'g': '#8a8886', 'k': '#141010', 'W': '#e8e2d4', 'd': '#865239', 'n': '#9a6246', 'm': '#3a1a14', 's': '#6a5e56',
     'c': '#2a2422', 'b': '#c6c0b4', 'y': '#c2a060', 'z': '#3a2c12'}

FACE = [
    '................',
    '................',
    '................',
    '................',
    '................',
    '..gggg....gggg..',
    '....gg....gg....',
    '..dWkd....dkWd..',
    '................',
    '.......nn.......',
    '...c..dnnd......',
    '.s..c.........s.',
    '.s...mmmmmm...s.',
    '.ss..m....m..ss.',
    '..ss.s.s.s.s.ss.',
    '...ssssssssss...',
]


def straw(x, y, w, h):
    """蓑の藁: 縦の筋（明るい筋・暗い筋）"""
    k = (x * 7 + (y // 3) * 3) % 5
    return 'y' if k == 0 else ('z' if k == 3 else '.')


def head():
    face = Box('head', 'head', [-4, 21.6, -4], [4, 29.6, 4], 'sk')
    face.art['north'] = (FACE, P, '')
    b = [face,
         Box('ear_l', 'head', [4.0, 24.4, -0.4], [4.6, 26.2, 1.0], 'sk'),
         Box('hair', 'head', [-4.3, 28.2, -4.3], [4.3, 29.9, 4.3], 'hr'),
         Box('hair_side_l', 'head', [3.8, 24.6, -1.4], [4.4, 28.2, 4.3], 'hr'),
         Box('hair_back', 'head', [-4.3, 23.2, 3.8], [4.3, 28.2, 4.4], 'hr'),
         # 朱の鉢巻と、後ろの結び・垂れる端
         Box('band', 'head', [-4.5, 26.8, -4.5], [4.5, 28.4, 4.5], 'rd'),
         Box('band_knot', 'hairB', [-1.2, 26.6, 4.2], [1.2, 28.6, 5.2], 'rd'),
         Box('band_tail_l', 'hairB', [0.2, 24.0, 4.4], [1.6, 27.4, 5.0], 'rd', rot=[0, 0, -14], pivot=[0.6, 27.4, 4.9]),
    ]
    return pairs(b, ('ear_l', 'hair_side_l', 'band_tail_l'))


def body():
    b = [
        Box('torso', 'body', [-4.4, 11.8, -2.4], [4.4, 21.6, 2.4], 'ct'),
        Box('collar', 'body', [-3.4, 20.6, -2.8], [3.4, 22.2, 2.8], 'ct'),
        Box('sash', 'body', [-4.6, 11.6, -2.7], [4.6, 13.4, 2.7], 'rd'),
        Box('coat_tail', 'hem', [-4.6, 7.4, -2.6], [4.6, 12.0, 2.6], 'ct'),
        # 骨の留め具（前に 2 つずつ）
        Box('toggle_a_l', 'body', [0.4, 18.0, -2.9], [2.2, 18.9, -2.3], 'bn'),
        Box('toggle_b_l', 'body', [0.4, 15.4, -2.9], [2.2, 16.3, -2.3], 'bn'),
        # 藁の蓑: 肩の段・背の段・腰から膝の段（下ほど広い）
        Box('mino_sh', 'body', [-7.2, 18.6, -3.0], [7.2, 22.6, 3.8], 'mn'),
        Box('mino_back', 'body', [-6.2, 12.4, 2.2], [6.2, 19.4, 4.6], 'mn'),
        Box('mino_lo', 'hem', [-6.8, 5.6, 2.6], [6.8, 12.8, 5.2], 'mn'),
        Box('mino_tie', 'body', [-3.6, 21.6, -3.2], [3.6, 22.6, -2.6], 'rd'),
        # 脚: 脚絆と草鞋
        Box('leg_l', 'legL', [0.1, 3.0, -2.0], [3.9, 11.8, 2.0], 'ct'),
        Box('gaiter_l', 'legL', [0.0, 1.0, -2.2], [4.0, 7.0, 2.2], 'lg'),
        Box('sandal_l', 'legL', [-0.2, 0, -2.8], [4.1, 1.2, 2.3], 'mn'),
        Box('sleeve_l', 'armL', [4.2, 15.4, -1.8], [7.2, 21.4, 1.8], 'ct'),
    ]
    by = {x.name: x for x in b}
    for n in ('mino_sh', 'mino_back', 'mino_lo'):
        for f in ('north', 'south', 'east', 'west'):
            draw(by[n], f, straw, P)
    draw(by['gaiter_l'], 'north', lambda x, y, w, h: 's' if y % 3 == 1 else '.', P)
    b = pairs(b, ('toggle_a_l', 'toggle_b_l', 'leg_l', 'gaiter_l', 'sandal_l', 'sleeve_l'))
    # 左手: 前下へ出し、松明を立てて持つ（火だけ光る）
    b += [
        rod_x('fore_l', 'foreL', (5.6, 16.4, -0.4), (5.6, 12.6, -4.2), 2.8, 2.8, 'ct'),
        Box('hand_l', 'foreL', [4.6, 11.2, -6.2], [7.4, 13.4, -3.6], 'sk'),
        Box('torch', 'prop_l', [5.8, 8.4, -5.6], [7.0, 19.4, -4.4], 'wd'),
        Box('torch_wrap', 'prop_l', [5.5, 17.8, -5.9], [7.3, 19.8, -4.1], 'ch'),
        Box('flame', 'prop_l', [5.2, 19.6, -6.2], [7.6, 22.6, -3.8], 'fl'),
        Box('flame_tip', 'prop_l', [5.7, 22.2, -5.7], [7.1, 24.4, -4.3], 'fl', rot=[0, 45, 0], pivot=[6.4, 23.3, -5.0]),
    ]
    # 右手: 下げる
    b += [
        Box('fore_r', 'foreR', [-7.0, 11.6, -1.5], [-4.2, 16.0, 1.5], 'ct'),
        Box('hand_r', 'foreR', [-7.1, 9.8, -1.6], [-4.1, 12.0, 1.6], 'sk'),
    ]
    # 背の三本の松明の束（三つの火。先は焦げて消えている）と縛る朱の紐
    for k, (bx, tx, ty) in enumerate(((-1.4, -4.2, 32.6), (0.0, 0.0, 34.0), (1.4, 4.2, 32.6))):
        b.append(rod_z(f'brand{k}', 'prop_back', (bx, 10.6, 7.4), (tx, ty, 7.4), 1.2, 1.2, 'wd'))
        b.append(Box(f'brand_head{k}', 'prop_back', [tx - 0.9, ty - 2.0, 6.5], [tx + 0.9, ty + 0.4, 8.3], 'ch'))
    b.append(Box('bundle_tie', 'prop_back', [-2.6, 14.6, 6.4], [2.6, 16.0, 8.4], 'rd'))
    b.append(Box('frame', 'prop_back', [-3.0, 9.6, 4.2], [3.0, 21.0, 7.0], 'wd'))
    b.append(Box('frame_bar', 'prop_back', [-3.4, 19.4, 4.0], [3.4, 20.8, 7.2], 'ch'))
    b.append(Box('bundle_tie2', 'prop_back', [-3.2, 22.0, 6.4], [3.2, 23.4, 8.4], 'rd'))
    return b


if __name__ == '__main__':
    run(NAME, head() + body(), MATS)
