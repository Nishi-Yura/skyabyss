# -*- coding: utf-8 -*-
"""灰を運ぶ弟子（npc_guest_ash_apprentice）の箱の模型（12/02、手順 1 のラフ。組 npc03）。
  python -I tools/models/mob/npc_guest_ash_apprentice_final.py <出力フォルダ>
町のクエスト「灰の弟子」（doc 35 §3.5、家 7）の限定の人。余燼の山の冷めない灰を袋に詰めて運んできた鍛冶場の若い弟子（「おれ」）。前は -Z、骨は今の geo のまま。
形: 灰をかぶって先の白んだ逆立つ黒髪と、後ろへ垂れる錆色の鉢巻 / 頬に煤 / 半袖の炭色の上着に、胸から膝までの焦げ跡の革の前掛け /
左の前腕だけ大きな革の籠手、右の前腕は布を巻く / 右手に提げた口を縛った灰の袋 / 背に斜めの負い紐で灰すくいの角の鋤（刃は左肩の上、頭の回る輪の外）/ 先に鉄を当てた長靴。
色: 上着は炭色 / 前掛けと籠手は焦げ茶の革 / 鉢巻と袋の縛り紐は錆の赤 / 袋は煤けた麻 / 鋤は黒い鉄。光る所は袋の焼け穴からのぞく灰の熾（前後左右）（台詞「灰は温かい。ゆっくり脈を打つ」）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box  # noqa: E402
from ash_kit import draw, rod_x, rod_z, ramp  # noqa: E402
from npc03_kit import pair, head_art, run  # noqa: E402

MATS = {
    'sh': {'ramp': ['#141416', '#1b1b1e', '#232327', '#2c2c31', '#36363c', '#414148', '#4d4d55', '#5a5a63'], 'pat': 'cloth', 'noise': 0.3},
    'ap': {'ramp': ['#1e110a', '#2a170d', '#371f11', '#452716', '#53301b', '#623a21', '#724428', '#834f30'], 'pat': 'leather', 'noise': 0.5},
    'gl': {'ramp': ['#3a2414', '#4c301a', '#5e3c21', '#704929', '#835732', '#96663c', '#a87647', '#b88754'], 'pat': 'leather', 'noise': 0.5},
    'pn': {'ramp': ['#1a1612', '#221d18', '#2b251f', '#352e27', '#40372f', '#4b4137', '#574b40', '#63564a'], 'pat': 'cloth'},
    'bt': {'ramp': ['#0e0a08', '#16100c', '#1f1711', '#291f17', '#34281d', '#403124', '#4d3b2c', '#5b4635'], 'pat': 'leather', 'noise': 0.6},
    'sk': {'ramp': ['#6a4230', '#7e503a', '#925e44', '#a46d50', '#b47c5c', '#c28b6a', '#d09a78', '#dcaa88'], 'pat': 'plain', 'noise': 0.2},
    'hr': {'ramp': ['#0c0b0c', '#131113', '#1a171a', '#221e21', '#2a2529', '#332d31', '#3d363a', '#474044'], 'pat': 'hair', 'noise': 0.3},
    'rb': {'ramp': ['#3a100a', '#4e160c', '#641e10', '#7a2814', '#8e321a', '#a03e20', '#b04a28', '#be5832'], 'pat': 'cloth', 'noise': 0.3},
    'sa': {'ramp': ['#2e2a26', '#3a3530', '#47413b', '#554e46', '#635b52', '#72695f', '#82786c', '#92887a'], 'pat': 'cloth', 'noise': 0.5},
    'ir': {'ramp': ramp('#121316', '#6a6e76'), 'pat': 'metal', 'noise': 0.4},
    'wd': {'ramp': ['#24160c', '#321f12', '#412918', '#50331e', '#603e25', '#71492d', '#835536', '#966240'], 'pat': 'wood'},
}

P = {
    'h': '#221e21', 'g': '#8a8488', 's': '#b47c5c', 'd': '#925e44', 'n': '#925e44', 'a': '#4a4446', 'W': '#ece6dc',
    'k': '#120e0c', 'b': '#131113', 'm': '#5e3226', 'E': '#ffb040', 'e': '#e0561a', 'c': '#2e2a26', 'C': '#92887a',
    'x': '#120a06', 'r': '#a03e20',
}

FACE = [
    'hghhhghhhhghhhgh',
    'hhhhhhhhhhhhhhhh',
    'hhhhhhhhhhhhhhhh',
    'hhhhhhhhhhhhhhhh',
    'hhhhhhhhhhhhhhhh',
    'hhhhhhhhhhhhhhhh',
    'hshhshhsshhshhsh',
    'ssbbbbssssbbbbss',
    'ssWkkWssssWkkWss',
    'sssddssssssddsss',
    'saassssnnsssssss',
    'sassssssssssssss',
    'ssssssssssssssss',
    'sssssmmmmmmsssss',
    'ssssssssssssssss',
    'dssssssssssssssd',
]


def side(zf, y):
    if y <= 6:
        return 'g' if y == 0 and zf % 3 == 0 else 'h'
    if 4 <= zf <= 5 and y <= 9:
        return 'h'
    if 6 <= zf <= 7 and 8 <= y <= 10:
        return 'd'
    if zf >= 10 and y <= 11:
        return 'h'
    return 's'


BACK = [('hghh' * 4) if y == 0 else 'h' * 16 for y in range(12)] + ['dddddddddddddddd'] + ['s' * 16] * 3


def head():
    hd = Box('head', 'head', [-4, 21.6, -4], [4, 29.6, 4], 'sk')
    head_art(hd, P, FACE, side, BACK, 'h')
    b = [hd]
    # 逆立つ髪の房（先が灰で白む）
    for k, (x, z, rx, rz) in enumerate(((-2.6, -2.4, 22, 18), (0.0, -2.8, 28, 0), (2.6, -2.2, 20, -20),
                                        (-1.8, 0.8, -12, 22), (1.6, 0.6, -10, -16), (0.0, 2.6, -30, 4))):
        sp = Box(f'spike{k}', 'head', [x - 1.2, 28.8, z - 1.2], [x + 1.2, 31.8, z + 1.2], 'hr', rot=[rx, 0, rz], pivot=[x, 29.2, z])
        for f in ('north', 'south', 'east', 'west'):
            draw(sp, f, lambda xx, y, w, h: 'g' if y == 0 and xx % 2 == 0 else '.', P)
        draw(sp, 'up', lambda xx, y, w, h: 'g', P)
        b.append(sp)
    # 錆色の鉢巻と、後ろの結び目から垂れる 2 本の端（hairB）
    b += [
        Box('band', 'head', [-4.3, 26.6, -4.3], [4.3, 27.8, 4.3], 'rb'),
        Box('knot', 'hairB', [-1.1, 26.0, 4.0], [1.1, 28.2, 5.0], 'rb'),
        rod_x('tail_a', 'hairB', (-0.6, 26.6, 4.6), (-0.6, 22.4, 6.6), 1.0, 0.4, 'rb'),
        rod_x('tail_b', 'hairB', (0.7, 26.6, 4.6), (0.7, 23.2, 7.2), 1.0, 0.4, 'rb'),
    ]
    return b


def body():
    tor = Box('torso', 'body', [-4.2, 11.8, -2.2], [4.2, 21.6, 2.2], 'sh')
    bib = Box('bib', 'body', [-3.2, 13.4, -2.7], [3.2, 20.2, -2.1], 'ap')
    draw(bib, 'north', lambda x, y, w, h: 'x' if (x, y) in ((2, 4), (3, 4), (3, 5), (9, 9), (10, 9), (10, 10)) else '.', P)
    b = [tor, bib,
         Box('belt', 'body', [-4.4, 12.0, -2.5], [4.4, 13.2, 2.5], 'ap'),
         Box('buckle', 'body', [-0.9, 11.9, -2.8], [0.9, 13.3, -2.5], 'ir')]
    b += pair([Box('strap_l', 'body', [2.0, 19.6, -2.5], [3.0, 21.9, 2.5], 'ap')], ('strap_l',))
    # 背の交差の負い紐
    b += [rod_z('cross_b', 'body', (-3.4, 21.2, 2.5), (3.6, 12.6, 2.5), 0.4, 1.0, 'ap')]
    # 前掛け（膝まで。裾は焦げて黒い）
    apr = Box('apron', 'hem', [-3.6, 4.4, -2.9], [3.6, 12.0, -2.2], 'ap')
    draw(apr, 'north', lambda x, y, w, h: 'x' if y >= h - 2 and (x + y) % 3 else '.', P)
    b.append(apr)
    # 脚と先に鉄を当てた長靴
    b += pair([
        Box('leg_l', 'legL', [0.2, 4.0, -1.8], [3.8, 11.8, 1.8], 'pn'),
        Box('boot_l', 'legL', [0.0, 0.0, -2.4], [4.0, 4.6, 2.0], 'bt'),
        Box('toe_l', 'legL', [0.0, 0.0, -2.7], [4.0, 1.6, -1.6], 'ir'),
    ], ('leg_l', 'boot_l', 'toe_l'))
    return b


def arms():
    b = pair([
        Box('sleeve_l', 'armL', [4.2, 17.6, -1.7], [7.2, 21.6, 1.7], 'sh'),
        Box('upper_l', 'armL', [4.4, 15.6, -1.4], [7.0, 17.8, 1.4], 'sk'),
    ], ('sleeve_l', 'upper_l'))
    # 左: 大きな革の籠手
    b += [
        Box('gaunt_l', 'foreL', [4.0, 10.6, -1.8], [7.6, 14.6, 1.8], 'gl'),
        Box('gaunt_cuff_l', 'foreL', [3.8, 14.2, -2.1], [7.8, 15.9, 2.1], 'gl'),
        Box('gaunt_hand_l', 'foreL', [4.3, 9.0, -1.5], [7.3, 10.8, 1.5], 'gl'),
    ]
    # 右: 布を巻いた前腕と、袋の口を握る手
    b += [
        Box('fore_r', 'foreR', [-7.1, 11.6, -1.4], [-4.4, 15.8, 1.4], 'sk'),
        Box('wrap_r', 'foreR', [-7.2, 12.2, -1.5], [-4.3, 14.0, 1.5], 'sa'),
        Box('hand_r', 'foreR', [-6.8, 9.8, -2.6], [-4.4, 12.0, -0.4], 'sk'),
    ]
    return b


def sack():
    """右手に提げた灰の袋（prop_r）。焼け穴と縛った口に熾の光（前後左右とも）"""
    a = Box('sack', 'prop_r', [-8.4, 3.8, -4.7], [-4.0, 9.6, -0.3], 'sa')
    s2 = Box('sack_b', 'prop_r', [-7.8, 3.2, -4.1], [-4.6, 10.2, -0.9], 'sa')

    def holes(x, y, w, h):
        for (px, py) in ((w // 3, h // 2), (2 * w // 3, h - 4)):
            if (x, y) == (px, py) or (x, y) == (px + 1, py):
                return 'E'
            if (x, y) in ((px, py + 1), (px + 2, py), (px - 1, py - 1)):
                return 'e'
            if (x, y) in ((px + 1, py + 1), (px, py - 1), (px + 2, py - 1), (px - 1, py)):
                return 'c'
        return 'c' if y == 0 else '.'
    for f in ('north', 'south', 'east', 'west'):
        draw(a, f, holes, P, 'Ee')
    mouth = Box('sack_mouth', 'prop_r', [-6.6, 9.8, -3.2], [-5.0, 11.2, -1.6], 'sa')
    draw(mouth, 'up', lambda x, y, w, h: 'E' if (x + y) % 2 else 'e', P, 'Ee')
    top = Box('sack_top', 'prop_r', [-7.6, 9.2, -4.0], [-4.8, 10.2, -1.0], 'sa')
    return [a, s2, top, mouth,
            Box('sack_tie', 'prop_r', [-6.8, 9.6, -3.4], [-4.8, 10.3, -1.4], 'rb')]


def scoop(x, y, w, h):
    """鋤の刃の面: 内側は暗く、底に灰が残る"""
    if 1 <= x < w - 1 and 1 <= y < h - 1:
        return 'g' if y >= h - 3 and (x + y) % 2 == 0 else 'k'
    return '.'


def shovel():
    """背の灰すくいの鋤（prop_back）: 柄は右の腰から左の肩へ、角の刃は左の肩の上"""
    return [
        rod_z('shaft', 'prop_back', (-2.8, 6.8, 2.9), (7.2, 22.8, 2.9), 1.0, 1.0, 'wd'),
        Box('grip', 'prop_back', [-4.2, 5.8, 2.3], [-1.2, 7.0, 3.5], 'wd'),
        draw(draw(Box('blade', 'prop_back', [5.8, 22.4, 2.5], [9.4, 28.0, 3.3], 'ir'), 'south', scoop, P), 'north', scoop, P),
        Box('blade_lip', 'prop_back', [5.6, 27.4, 2.1], [9.6, 28.2, 3.7], 'ir'),
        Box('blade_side_l', 'prop_back', [9.2, 22.4, 2.1], [9.8, 27.6, 3.7], 'ir'),
        Box('blade_side_r', 'prop_back', [5.6, 22.4, 2.1], [6.2, 27.6, 3.7], 'ir'),
    ]


def model():
    return head() + body() + arms() + sack() + shovel()


if __name__ == '__main__':
    run('guest_ash_apprentice', model(), MATS)
