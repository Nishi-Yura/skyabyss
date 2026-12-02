# -*- coding: utf-8 -*-
"""写字生のセツ（npc_guest_bonefort_scribe）の箱の模型（12/02、手順 1 のラフ。組 npc04）。
  python -I tools/models/mob/npc_guest_bonefort_scribe_final.py <出力フォルダ>
骨垣の砦村（岩鯨の北東）に身を寄せる若い写字生。写本の僧院で巨神の名を写していたが、最後の一つが書けなかった（gen_hamlet_folk.py 76 行）。前は -Z。
形: 足首まで届く細い長衣に大きく垂れる袂 / 黒髪の切り揃えた前髪と横髪、背に腰まで届く一本の三つ編み（後ろの髪の骨で揺れる）/
丸い眼鏡（顔の絵）/ 左腕で胸の前に大きな帳面を抱える / 右手に筆。
色: 長衣は浅葱鼠 / 襟・帳面の紙は生成り / 帯・髪・帳面の表紙は墨 / 差し色は朱（帯締め・三つ編みの紐・筆の房）。光る所は無し。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from npc04_kit import Box, pairs, rod_x, run, draw, stamp  # noqa: E402

NAME = 'npc_guest_bonefort_scribe'

MATS = {
    'rb': {'ramp': ['#18221f', '#1f2b28', '#273532', '#30403c', '#3a4c47', '#465953', '#536760', '#62766e'], 'pat': 'cloth', 'noise': 0.3},
    'cr': {'ramp': ['#7a725e', '#8e8670', '#a29a84', '#b4ad98', '#c6c0aa', '#d4cfbc', '#e2ddcc', '#eeeadc'], 'pat': 'plain', 'noise': 0.3},
    'ik': {'ramp': ['#0c0c10', '#121218', '#18181f', '#1f1f27', '#27272f', '#2f2f38', '#383842', '#42424d'], 'pat': 'cloth', 'noise': 0.3},
    'hr': {'ramp': ['#0e0d10', '#141317', '#1b191e', '#222026', '#2a272e', '#332f37', '#3c3841', '#46414b'], 'pat': 'hair', 'noise': 0.3},
    'vm': {'ramp': ['#4a100a', '#64180e', '#7e2214', '#982e1a', '#b03c22', '#c44c2c', '#d45e38', '#e27246'], 'pat': 'plain', 'noise': 0.3},
    'sk': {'ramp': ['#7a4e3a', '#8e5e46', '#a26e54', '#b48062', '#c49272', '#d2a482', '#deb594', '#e8c4a4'], 'pat': 'plain', 'noise': 0.2},
    'lb': {'ramp': ['#1e120c', '#2a1810', '#381f14', '#46271a', '#553020', '#653a27', '#76452f', '#885138'], 'pat': 'leather', 'noise': 0.5},
    'wd': {'ramp': ['#2a1a0e', '#3a2514', '#4c311b', '#5e3e23', '#704b2b', '#835a35', '#976b40', '#ab7d4d'], 'pat': 'wood'},
}

P = {'g': '#3a2418', 'k': '#141016', 'W': '#f4f0e6', 'd': '#a26e54', 'm': '#8a3a30', 'r': '#e09a86', 'c': '#e2ddcc',
     'v': '#c44c2c', 'i': '#18181f', 'l': '#8e8670', 'h': '#4a4652'}

FACE = [
    '................',
    '................',
    '................',
    '................',
    '................',
    '................',
    '.gggggg..gggggg.',
    '.g.Wk.gggg.kW.g.',
    '.g.kk.g..g.kk.g.',
    '.gggggg..gggggg.',
    '................',
    '.r.....dd.....r.',
    '................',
    '.......mm.......',
    '................',
    '................',
]


def head():
    face = Box('head', 'head', [-4, 21.6, -4], [4, 29.6, 4], 'sk')
    face.art['north'] = (FACE, P, '')
    b = [face,
         Box('hair', 'head', [-4.3, 28.2, -4.3], [4.3, 29.9, 4.3], 'hr'),
         Box('bangs', 'head', [-4.3, 26.8, -4.5], [4.3, 28.2, -3.9], 'hr'),
         Box('side_l', 'head', [3.8, 20.2, -4.3], [4.6, 28.2, 4.3], 'hr'),
         Box('hair_back', 'head', [-4.3, 21.6, 3.8], [4.3, 28.2, 4.6], 'hr'),
         # 背の一本の三つ編み（節を左右へ少しずらす）と朱の紐。頭は相手へ 70° まで回るので、首より下は胴の骨に付ける
         Box('braid0', 'body', [-1.2, 19.2, 2.0], [1.2, 22.4, 3.8], 'hr'),
         Box('braid1', 'body', [-0.9, 16.2, 2.3], [1.3, 19.6, 4.0], 'hr'),
         Box('braid2', 'body', [-1.2, 13.4, 2.3], [0.8, 16.6, 3.9], 'hr'),
         Box('braid_tie', 'body', [-1.2, 12.4, 2.2], [1.0, 13.8, 4.0], 'vm'),
         Box('braid_tip', 'body', [-0.9, 10.6, 2.3], [0.7, 12.6, 3.7], 'hr'),
    ]
    draw(b[1], 'north', lambda xx, yy, w, h: 'h' if yy == 1 and xx % 3 else '.', P)
    draw(b[1], 'east', lambda xx, yy, w, h: 'h' if yy == 1 and xx % 3 else '.', P)
    draw(b[1], 'west', lambda xx, yy, w, h: 'h' if yy == 1 and xx % 3 else '.', P)
    for x in b[5:8]:
        for f in ('south', 'east', 'west'):
            draw(x, f, lambda xx, yy, w, h: 'i' if (xx + yy) % 4 == 0 else '.', P)
    return pairs(b, ('side_l',))


def body():
    b = [
        Box('torso', 'body', [-3.9, 11.8, -2.2], [3.9, 21.6, 2.2], 'rb'),
        Box('collar', 'body', [-3.0, 20.6, -2.5], [3.0, 22.0, 2.5], 'cr'),
        Box('obi', 'body', [-4.1, 12.0, -2.6], [4.1, 15.0, 2.6], 'ik'),
        # 足首まで届く長衣（裾は少し広がる）
        Box('robe', 'hem', [-4.3, 2.2, -2.9], [4.3, 12.2, 2.9], 'rb'),
        Box('robe_lo', 'hem', [-4.7, 0.6, -3.3], [4.7, 3.0, 3.3], 'rb'),
        Box('shoe_l', 'legL', [0.5, 0, -3.0], [3.3, 1.2, 1.2], 'ik'),
        # 腕: 袖と大きく垂れた袂
        Box('sleeve_l', 'armL', [3.8, 15.4, -1.8], [6.6, 21.4, 1.8], 'rb'),
        Box('sleeve_bag_l', 'armL', [3.9, 10.6, -0.6], [6.7, 16.2, 3.0], 'rb'),
        Box('sleeve_rim_l', 'armL', [3.8, 10.0, -0.7], [6.8, 10.8, 3.1], 'cr'),
    ]
    by = {x.name: x for x in b}
    # 襟の合わせ（生成りの V）・帯締めの朱の線・裾の生成りの線・前の合わせ
    draw(by['torso'], 'north', lambda x, y, w, h: 'c' if abs(abs(x - (w - 1) / 2) - (8 - y) * 0.8) < 0.8 and y < 9 else '.', P)
    draw(by['obi'], 'north', lambda x, y, w, h: 'v' if y == h // 2 else '.', P)
    draw(by['obi'], 'south', lambda x, y, w, h: 'v' if y == h // 2 else '.', P)
    draw(by['robe'], 'north', lambda x, y, w, h: 'i' if x == w // 2 + 2 else '.', P)
    draw(by['robe_lo'], 'north', lambda x, y, w, h: 'c' if y == 1 else ('i' if x == w // 2 + 2 else '.'), P)
    b = pairs(b, ('shoe_l', 'sleeve_l', 'sleeve_bag_l', 'sleeve_rim_l'))
    # 左腕: 胸の前へ曲げ、大きな帳面を立てて抱える
    b += [
        rod_x('fore_l', 'foreL', (4.8, 16.4, -0.6), (4.8, 14.8, -5.2), 2.6, 2.6, 'rb'),
        Box('hand_l', 'foreL', [2.8, 13.4, -6.6], [5.4, 15.4, -4.4], 'sk'),
        Box('book_cover', 'prop_l', [-1.2, 13.0, -6.6], [4.4, 21.0, -5.8], 'lb', rot=[0, 0, 10], pivot=[1.6, 13.6, -5.3]),
        Box('book_pages', 'prop_l', [-1.0, 13.2, -5.9], [4.2, 20.8, -4.4], 'cr', rot=[0, 0, 10], pivot=[1.6, 13.6, -5.3]),
        Box('book_back', 'prop_l', [-1.2, 13.0, -4.6], [4.4, 21.0, -4.0], 'lb', rot=[0, 0, 10], pivot=[1.6, 13.6, -5.3]),
        Box('book_spine', 'prop_l', [3.8, 12.8, -6.8], [4.8, 21.2, -3.8], 'lb', rot=[0, 0, 10], pivot=[1.6, 13.6, -5.3]),
    ]
    by = {x.name: x for x in b}
    # 表紙の題の札（白いまま）と朱の綴じ糸
    stamp(by['book_cover'], 'north', ['cccccc', 'cllllc', 'cccccc', 'cllllc', 'cccccc'], P, y0=2)
    draw(by['book_spine'], 'north', lambda x, y, w, h: 'v' if y % 4 == 1 else '.', P)
    draw(by['book_pages'], 'west', lambda x, y, w, h: 'l' if y % 2 == 0 else '.', P)
    draw(by['book_pages'], 'up', lambda x, y, w, h: 'l' if x % 2 == 0 else '.', P)
    # 右手: 下げて筆を持つ
    b += [
        rod_x('fore_r', 'foreR', (-4.9, 16.4, -0.2), (-4.9, 12.2, -2.2), 2.6, 2.6, 'rb'),
        Box('hand_r', 'foreR', [-6.1, 10.6, -3.4], [-3.7, 12.6, -1.2], 'sk'),
        rod_x('brush', 'prop_r', (-4.9, 13.8, -1.6), (-4.9, 8.4, -4.6), 0.8, 0.8, 'wd'),
        rod_x('brush_tip', 'prop_r', (-4.9, 8.9, -4.3), (-4.9, 7.0, -5.4), 1.2, 1.2, 'ik'),
        Box('brush_tassel', 'prop_r', [-5.3, 13.4, -1.8], [-4.5, 14.8, -1.0], 'vm'),
    ]
    return b


if __name__ == '__main__':
    run(NAME, head() + body(), MATS)
