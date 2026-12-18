# -*- coding: utf-8 -*-
"""汐守の灯台守（npc_guest_tide_lightkeeper）の箱の模型（12/02、手順 1 のラフ。組 npc12）。
  python -I tools/models/mob/npc_guest_tide_lightkeeper_final.py <出力フォルダ>
汐守の町の灯台を守る老人。「灯台の火は、島から戻る者のため」。窓にろうそくを立てる（頼み「潮は読める。待て」）。
形: 黒い庇と真鍮の徽章の灯台守の制帽（上が平たく張る）/ 白い太眉・八の字の白い口髭・短い顎髭の老いた顔 /
脛まで届く海松色の長い上着（前が割れ、真鍮の釦 1 列と高い立ち襟）/ 左手に背より高い真鍮の点灯竿（先に鉤と火の点いた芯の小籠）/
腰の左右に白いろうそくの束、前に鍵の輪。水夫（毛糸帽・長い白髭・紺の外套）と光の里の見習い（雨帽子・角灯）とは頭と道具で分ける。
色: 海松色の上着・黒の帽子と長靴・真鍮・白い髪と髭・白いろうそく。光る所は点灯竿の先の火だけ。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box  # noqa: E402
from ash_kit import draw  # noqa: E402
from npc_ember_kit import M, arm, legs, face_box, pair, pivots, run  # noqa: E402

NAME = 'npc_guest_tide_lightkeeper'
PV = pivots(NAME)

MATS = {
    'ct': M('#0e1e1c', '#4c7468', 'cloth', 0.3),
    'ck': M('#0a0c10', '#3a4050', 'leather', 0.3),
    'vs': M('#040406', '#30343c', 'metal', 0.2),
    'br': M('#4a2e0c', '#f0c860', 'metal', 0.3),
    'pn': M('#101216', '#40444e', 'cloth', 0.3),
    'bt': M('#08080a', '#383440', 'leather', 0.4),
    'sk': M('#5a3626', '#d49a78', 'plain', 0.2),
    'wh': M('#6e6e74', '#f4f2ec', 'hair', 0.3),
    'cd': M('#8a8070', '#fcf6e4', 'plain', 0.2),
    'lt': M('#1e120a', '#7a5434', 'leather', 0.4),
    'fl': M('#c04010', '#fff2a0', 'plain', 0.1, glow=True),
}
P = {
    'w': '#f4f2ec', 'W': '#c8c6c0', 's': '#d09878', 'd': '#a06c50', 'e': '#1a1a20', 'E': '#e8eef0',
    'l': '#8a5a44', 'm': '#5a2a20', 'r': '#c87a68', 'b': '#e8c050', 'B': '#7a5418', 'k': '#0c1414',
}

FACE = [
    'ssssssssssssssss',
    'ssssssssssssssss',
    'wssdssssssssdssw',
    'wwwwwwssssswwwww',
    'wWWWWsssssssWWWw',
    'wsEesssddssseEsw',
    'wssdsssddsssdssw',
    'wdsssssddssssdsw',
    'wssrrssddssrrssw',
    'wssWwwwwwwwwwWsw',
    'wsWwwwwddwwwwwWw',
    'wWwwssmmmmsswwWw',
    'wWwwwwwwwwwwwwWw',
    'swwwwwwwwwwwwwws',
    'ssWwwwwwwwwwwWss',
    'sssWWwwwwwwWWsss',
]


def coat_front(x, y, w, h):
    c = x - w // 2
    if c in (-1, 0):
        return 'k'
    if c == 2 and y % 4 == 1 and y < h - 2:
        return 'b'
    if c == 3 and y % 4 == 1 and y < h - 2:
        return 'B'
    return '.'


def model():
    hx, hy, hz = PV['prop_l']
    b = legs('pn', 'bt', boot_top=4.6)
    # 長い上着: 胴・立ち襟・前の割れ目と真鍮の釦・帯
    torso = Box('torso', 'body', [-4.4, 11.6, -2.3], [4.4, 21.7, 2.3], 'ct')
    draw(torso, 'north', coat_front, P)
    draw(torso, 'south', lambda x, y, w, h: 'k' if x - w // 2 in (-1, 0) and y > h - 6 else '.', P)
    b += [torso,
          Box('collar', 'body', [-3.6, 20.8, -2.8], [3.6, 23.0, 2.7], 'ct'),
          Box('collar_in', 'body', [-2.6, 21.4, -2.9], [2.6, 22.4, -2.7], 'ck'),
          Box('belt', 'body', [-4.6, 12.4, -2.6], [4.6, 13.6, 2.6], 'lt'),
          Box('buckle', 'body', [-1.0, 12.2, -2.9], [1.0, 13.8, -2.5], 'br')]
    skirt = Box('skirt', 'hem', [-4.7, 4.6, -2.6], [4.7, 12.4, 2.6], 'ct')
    draw(skirt, 'north', lambda x, y, w, h: 'k' if x - w // 2 in (-1, 0) else ('k' if y == h - 1 else '.'), P)
    for f in ('south', 'east', 'west'):
        draw(skirt, f, lambda x, y, w, h: 'k' if y == h - 1 else ('k' if f == 'south' and x - w // 2 in (-1, 0) and y > 4 else '.'), P)
    b.append(skirt)
    # 腕（袖口は黒の折り返し）。左手は前へ出して点灯竿を持つ
    b += arm(PV, 'L', 'ct', 'sk', w=3.0, cuff='ck')
    b += arm(PV, 'R', 'ct', 'sk', w=3.0, cuff='ck')
    # 肩の真鍮の小さな肩章（左右）
    b.append(Box('epaulet_l', 'armL', [4.2, 21.2, -1.6], [7.0, 22.2, 1.8], 'br'))
    # 頭: 顔・白い髪（両脇と後ろ）・制帽
    b.append(face_box(FACE, P))
    b += [Box('hair_side_l', 'head', [3.7, 22.4, 0.6], [4.5, 28.2, 4.3], 'wh'),
          Box('whisker_l', 'head', [3.7, 22.0, -2.4], [4.4, 25.4, 0.8], 'wh'),
          Box('hair_back', 'hairB', [-4.3, 22.4, 3.7], [4.3, 26.8, 4.5], 'wh'),
          Box('cap_band', 'head', [-4.5, 28.0, -4.5], [4.5, 29.4, 4.5], 'vs'),
          Box('cap_crown', 'head', [-4.4, 29.2, -4.4], [4.4, 30.6, 4.4], 'ck'),
          Box('cap_top', 'head', [-4.6, 30.4, -5.0], [4.6, 31.6, 4.6], 'ck'),
          Box('visor', 'head', [-4.0, 27.8, -6.6], [4.0, 28.5, -4.2], 'vs', rot=[-14, 0, 0], pivot=[0, 28.2, -4.4]),
          Box('badge', 'head', [-1.0, 29.0, -4.8], [1.0, 30.8, -4.4], 'br')]
    # 左手の点灯竿（受け口 prop_l。竿は縦、先に鉤と火の小籠）
    cx = PV['prop_l'][0] + 1.7
    hy = hy + 2.4  # 火の籠を帽子より上へ（頭が回っても当たらない）
    b += [Box('pole', 'prop_l', [cx - 0.5, hy - 13.4, hz - 0.5], [cx + 0.5, hy + 19.0, hz + 0.5], 'br'),
          Box('pole_grip', 'prop_l', [cx - 0.7, hy - 4.0, hz - 0.7], [cx + 0.7, hy + 0.4, hz + 0.7], 'lt'),
          Box('pole_foot', 'prop_l', [cx - 0.7, hy - 14.0, hz - 0.7], [cx + 0.7, hy - 13.0, hz + 0.7], 'vs'),
          Box('cage_base', 'prop_l', [cx - 1.3, hy + 18.6, hz - 1.3], [cx + 1.3, hy + 19.4, hz + 1.3], 'br'),
          Box('cage_post_a', 'prop_l', [cx - 1.3, hy + 19.2, hz - 1.3], [cx - 0.8, hy + 21.4, hz - 0.8], 'br'),
          Box('cage_post_b', 'prop_l', [cx + 0.8, hy + 19.2, hz + 0.8], [cx + 1.3, hy + 21.4, hz + 1.3], 'br'),
          Box('cage_post_c', 'prop_l', [cx + 0.8, hy + 19.2, hz - 1.3], [cx + 1.3, hy + 21.4, hz - 0.8], 'br'),
          Box('cage_post_d', 'prop_l', [cx - 1.3, hy + 19.2, hz + 0.8], [cx - 0.8, hy + 21.4, hz + 1.3], 'br'),
          Box('cage_cap', 'prop_l', [cx - 1.5, hy + 21.2, hz - 1.5], [cx + 1.5, hy + 22.0, hz + 1.5], 'br'),
          Box('flame', 'prop_l', [cx - 0.6, hy + 19.4, hz - 0.6], [cx + 0.6, hy + 21.0, hz + 0.6], 'fl'),
          Box('hook0', 'prop_l', [cx - 0.35, hy + 15.6, hz - 2.6], [cx + 0.35, hy + 16.3, hz - 0.4], 'br'),
          Box('hook1', 'prop_l', [cx - 0.35, hy + 14.2, hz - 2.6], [cx + 0.35, hy + 16.3, hz - 1.9], 'br')]
    # 腰の左右に白いろうそくの束（麻紐で縛る）と前の鍵の輪
    for i, dz in enumerate((0.9, 2.0, 3.1)):
        b.append(Box(f'candle{i}_l', 'body', [4.5, 7.6 + (i % 2) * 0.6, dz - 0.45], [5.4, 12.6 + (i % 2) * 0.6, dz + 0.45], 'cd'))
    b += [Box('candle_tie_l', 'body', [4.3, 10.4, 0.3], [5.6, 11.2, 3.7], 'lt'),
          Box('keyring', 'body', [2.0, 10.2, -2.9], [3.4, 12.4, -2.5], 'br'),
          Box('key', 'body', [2.4, 8.6, -2.85], [3.0, 10.4, -2.55], 'br')]
    names = ('epaulet_l', 'hair_side_l', 'whisker_l', 'candle0_l', 'candle1_l', 'candle2_l', 'candle_tie_l')
    return pair(b, names)


if __name__ == '__main__':
    run(NAME, model(), MATS)
