# -*- coding: utf-8 -*-
"""青石掘りのイワオ（npc_guest_bellwatch_miner）の箱の模型（12/02、手順 1 のラフ。組 npc04）。
  python -I tools/models/mob/npc_guest_bellwatch_miner_final.py <出力フォルダ>
鐘見の里（岩鯨の北西）の坑夫。青石 = 岩鯨の涙と信じ、壁が濡れているうちは掘らない頑固な中年（gen_hamlet_folk.py 140 行）。前は -Z。
形: 肩幅の広いずんぐり / 丸い革の坑夫帽に前の鍔と消えた蝋燭立て / 胸まで届く黒灰の濃い髭 / 両肩に厚い革の肩当て /
背に斜めに掛けた鶴嘴（鉄の頭は右の腰の後ろ、頭が回っても当たらない高さ） / 左手は前へ出して掌に青石を載せる / 右手は下げて革手袋 / 膝当てと鉄の先の長靴。
色: 上着は煤けた青灰 / 革は焦げ茶 / ズボンは暗い土色 / 鉄の灰。光る所は掌の青石だけ（中で何かが泳ぐ淡い水色）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from npc04_kit import Box, mir, pairs, rod_x, run, stamp  # noqa: E402
from ash_kit import rod_z  # noqa: E402

NAME = 'npc_guest_bellwatch_miner'

MATS = {
    'jk': {'ramp': ['#16191e', '#1e2229', '#272c34', '#31373f', '#3c434c', '#48505a', '#555e69', '#636d79'], 'pat': 'cloth', 'noise': 0.4},
    'lt': {'ramp': ['#16110d', '#1f1812', '#292018', '#33291f', '#3e3227', '#4a3c30', '#57473a', '#655344'], 'pat': 'leather', 'noise': 0.6},
    'pn': {'ramp': ['#1e1a14', '#28231b', '#332d23', '#3e372b', '#4a4134', '#564c3d', '#635847', '#706452'], 'pat': 'cloth', 'noise': 0.4},
    'bt': {'ramp': ['#0e0a08', '#16100c', '#1f1711', '#291f17', '#34281d', '#403124', '#4d3b2c', '#5b4635'], 'pat': 'leather', 'noise': 0.6},
    'ir': {'ramp': ['#16181c', '#20242a', '#2c3139', '#3a4049', '#4a515c', '#5c6470', '#717a86', '#8a939e'], 'pat': 'metal', 'noise': 0.4},
    'wd': {'ramp': ['#2a1a0e', '#3a2514', '#4c311b', '#5e3e23', '#704b2b', '#835a35', '#976b40', '#ab7d4d'], 'pat': 'wood'},
    'sk': {'ramp': ['#5a3424', '#74442e', '#8e573a', '#a66a48', '#bb7e58', '#cc926a', '#daa67e', '#e6ba94'], 'pat': 'plain', 'noise': 0.3, 'bias': 0.3},
    'hr': {'ramp': ['#121214', '#1a1a1d', '#232326', '#2d2d31', '#38383c', '#444448', '#525256', '#626266'], 'pat': 'hair', 'noise': 0.3},
    'wx': {'ramp': ['#7a7058', '#8e846a', '#a2987c', '#b6ac90', '#c8c0a4', '#d8d2b8', '#e6e2cc', '#f2f0e0'], 'pat': 'plain', 'noise': 0.2},
    'bs': {'ramp': ['#0a3c4a', '#0e5262', '#14687a', '#1e8294', '#2e9cae', '#4ab8c8', '#74d4e0', '#b4f2f8'], 'pat': 'crystal', 'noise': 0.2, 'glow': True},
}

P = {'k': '#101014', 'W': '#ece6d8', 'b': '#1a1a1d', 'B': '#3a3a3e', 'n': '#a66a48', 'd': '#8e573a', 'm': '#2a1410',
     'g': '#8a8a90', 'r': '#b0604a', 'x': '#6e3e2c', 'j': '#16191e'}

# 顔の前の面（16×16。上 4 行は帽子、下 8 行は髭が隠す）。厳しい太い眉・小さい目・団子鼻・頬に古い傷
FACE = [
    '................',
    '................',
    '................',
    'dddddddddddddddd',
    '.bbbbbb..bbbbbb.',
    '..bbbb....bbbb..',
    '..dWkk....kkWd..',
    '.......nn.......',
    '......dnnd....x.',
    '.......dd....x..',
    '................',
    '................',
    '................',
    '................',
    '................',
    '................',
]
# 髭の前の面（17×8）: 口ひげ・口・灰の筋
BEARD = [
    '.BBBBBB.....BBBBBB.'[:17],
    'BBgBBBBBBBBBBBBgBB'[:17],
    'BBgBBBmmmmmBBBBgB'[:17],
    'BBgBBBBmmmBBBBBgB'[:17],
    'BBBgBBBBBBBBBBgBB'[:17],
    'BBBgBBBBBBBBBBgBB'[:17],
    '.BBBBBBBBBBBBBBB.'[:17],
    '..BBBBBBBBBBBBB..'[:17],
]


def head():
    face = Box('head', 'head', [-4, 21.6, -4], [4, 29.6, 4], 'sk')
    face.art['north'] = (FACE, P, '')
    beard = Box('beard', 'head', [-4.2, 20.6, -4.6], [4.2, 24.6, -3.4], 'hr')
    beard.art['north'] = ([r.replace('B', '.') for r in BEARD], P, '')
    b = [face, beard,
         Box('beard_chin', 'head', [-3.0, 18.8, -4.8], [3.0, 20.8, -3.0], 'hr'),
         Box('beard_side_l', 'head', [3.6, 21.6, -3.8], [4.3, 26.0, 0.4], 'hr'),
         Box('ear_l', 'head', [4.0, 24.6, -0.4], [4.7, 26.4, 1.0], 'sk'),
         Box('hair_back', 'hairB', [-4.3, 22.4, 3.4], [4.3, 27.8, 4.4], 'hr'),
         # 丸い革の坑夫帽: 鉢・頂・前の鍔・鉄の蝋燭立てと消えた蝋燭
         Box('cap', 'head', [-4.5, 28.2, -4.5], [4.5, 30.4, 4.5], 'lt'),
         Box('cap_top', 'head', [-3.6, 30.2, -3.6], [3.6, 31.8, 3.6], 'lt'),
         Box('cap_band', 'head', [-4.6, 28.0, -4.6], [4.6, 28.9, 4.6], 'ir'),
         Box('brim', 'head', [-4.3, 28.1, -6.6], [4.3, 28.8, -4.4], 'lt'),
         Box('candle_plate', 'head', [-1.1, 28.8, -5.2], [1.1, 30.6, -4.4], 'ir'),
         Box('candle', 'head', [-0.6, 30.8, -5.3], [0.6, 33.0, -4.1], 'wx'),
         ]
    return pairs(b, ('beard_side_l', 'ear_l'))


def body():
    b = [
        Box('torso', 'body', [-4.6, 11.8, -2.4], [4.6, 21.8, 2.4], 'jk'),
        Box('belt', 'body', [-4.8, 11.6, -2.7], [4.8, 13.6, 2.7], 'lt'),
        # 上着の裾（腰の下まで。前の合わせは暗い線）
        Box('jk_tail', 'hem', [-4.8, 8.6, -2.6], [4.8, 12.0, 2.6], 'jk'),
        Box('buckle', 'body', [-1.1, 11.8, -3.0], [1.1, 13.4, -2.6], 'ir'),
        Box('collar', 'body', [-3.6, 20.8, -2.8], [3.6, 22.2, 2.8], 'lt'),
        # 吊り紐（前と後ろ）
        Box('brace_l', 'body', [1.4, 13.4, -2.7], [2.6, 21.0, -2.3], 'lt'),
        Box('brace_bk_l', 'body', [1.4, 13.4, 2.3], [2.6, 21.0, 2.7], 'lt'),
        # 腰の袋（両脇）
        Box('pouch_l', 'body', [4.4, 9.6, -1.8], [5.8, 12.6, 1.6], 'lt'),
        # 両肩の厚い革の肩当て（鉄の鋲の帯）
        Box('pad_l', 'armL', [4.2, 20.2, -2.5], [8.4, 22.2, 2.5], 'lt'),
        Box('pad_rim_l', 'armL', [4.3, 19.6, -2.6], [8.5, 20.4, 2.6], 'ir'),
        Box('sleeve_l', 'armL', [4.8, 15.4, -1.9], [8.0, 21.0, 1.9], 'jk'),
        # 脚: ズボン・膝当て・鉄の先の長靴
        Box('leg_l', 'legL', [0.1, 3.6, -2.0], [3.9, 11.8, 2.0], 'pn'),
        Box('knee_l', 'legL', [0.0, 5.6, -2.5], [4.0, 8.4, -1.7], 'lt'),
        Box('boot_l', 'legL', [-0.2, 0, -2.6], [4.1, 4.4, 2.3], 'bt'),
        Box('toe_l', 'legL', [-0.1, 0, -3.1], [4.0, 1.8, -2.4], 'ir'),
        Box('boot_cuff_l', 'legL', [-0.3, 3.6, -2.7], [4.2, 4.6, 2.4], 'lt'),
    ]
    seam = lambda x, y, w, h: 'j' if x in (w // 2 - 1, w // 2) else '.'
    from ash_kit import draw
    draw(b[0], 'north', seam, P)
    draw(b[2], 'north', seam, P)
    b = pairs(b, ('brace_l', 'brace_bk_l', 'pouch_l', 'pad_l', 'pad_rim_l', 'sleeve_l', 'leg_l', 'knee_l', 'boot_l', 'toe_l', 'boot_cuff_l'))
    # 左手: 肘から前へ（まくった袖の腕）、掌の上に青石
    b += [
        rod_x('fore_l', 'foreL', (5.2, 16.6, -0.4), (5.2, 15.0, -5.2), 3.0, 3.0, 'sk'),
        rod_x('cuff_l', 'foreL', (5.2, 16.6, -0.4), (5.2, 16.2, -1.8), 3.3, 3.3, 'jk'),
        Box('hand_l', 'foreL', [2.2, 13.8, -7.4], [5.6, 15.8, -4.6], 'sk'),
        Box('stone', 'prop_l', [1.4, 15.2, -7.4], [4.6, 18.6, -4.4], 'bs'),
        Box('stone_tip', 'prop_l', [2.2, 18.0, -6.8], [4.0, 20.4, -5.0], 'bs', rot=[0, 0, 18], pivot=[3.0, 17.6, -5.9]),
    ]
    # 右手: 下げた腕に革手袋
    b += [
        Box('fore_r', 'foreR', [-7.8, 11.6, -1.6], [-5.0, 16.0, 1.6], 'sk'),
        Box('cuff_r', 'foreR', [-8.0, 14.6, -1.8], [-4.8, 16.0, 1.8], 'jk'),
        Box('glove_r', 'foreR', [-8.1, 9.6, -1.9], [-4.7, 12.4, 1.9], 'lt'),
    ]
    # 背の鶴嘴: 斜めの柄と、上の端の左右へ反る鉄の頭
    b += [
        rod_z('pick_shaft', 'prop_back', (6.0, 21.4, 2.9), (-3.4, 11.8, 2.9), 1.4, 1.4, 'wd'),
        rod_z('pick_a', 'prop_back', (-3.4, 11.8, 2.9), (-6.8, 15.0, 2.9), 1.6, 1.8, 'ir'),
        rod_z('pick_b', 'prop_back', (-3.4, 11.8, 2.9), (-1.2, 9.6, 2.9), 1.6, 1.8, 'ir'),
        Box('pick_band', 'prop_back', [-4.4, 10.8, 1.9], [-2.4, 12.8, 3.9], 'lt'),
    ]
    return b


if __name__ == '__main__':
    run(NAME, head() + body(), MATS)
