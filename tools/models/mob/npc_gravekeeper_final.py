# -*- coding: utf-8 -*-
"""墓守（npc_gravekeeper）の箱の模型（12/02、手順 1 のラフ。組 npc02）。
  python -I tools/models/mob/npc_gravekeeper_final.py <出力フォルダ>
都の西門の外、墓地の小屋の老人（doc 35。名のない墓に花・水・ろうそくを供える頼み）。骨は今の geo のまま。前は -Z。
形: 鍔の広い高い山の帽子（帯に白い花を両脇） / 肩を覆う短い肩掛け + すねまでの長い外套 / 背に垂れる長い白髪 /
白い太い眉・長い鼻・垂れた白い口ひげの痩せた老人 / 右手に鋤（前へ曲げた腕で縦に持つ）/ 左手に提げたろうそくの角灯。
色: 外套と帽子は炭の灰 / 襟巻きと帽子の帯は苔の緑 / 髪・眉・ひげは白 / 鋤は鉄と木 / 角灯は真鍮。光る所は角灯のろうそくだけ。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box  # noqa: E402
from npc02_kit import M, pair, mir, legs, arm, head_box, ears, pivots, draw, run  # noqa: E402

NAME = 'npc_gravekeeper'
PV = pivots(NAME)

MATS = {
    'co': M('#17181b', '#5c5e64'),
    'cp': M('#121316', '#4a4c53'),
    'sc': M('#1a2618', '#62804f'),
    'ht': M('#111113', '#46464c', noise=0.4),
    'hr': M('#7c7c80', '#f4f4f6', 'hair'),
    'sk': M('#5e4032', '#e2bc9c', 'plain', 0.2),
    'pn': M('#121214', '#3e3f44'),
    'bt': M('#0c0907', '#4a3a2c', 'leather', 0.6),
    'lt': M('#1e140c', '#7a5636', 'leather', 0.6),
    'br': M('#3e2a0c', '#f2d68a', 'metal', 0.4),
    'ir': M('#14161a', '#8a929c', 'metal', 0.4),
    'wd': M('#2a1a0e', '#9a6c42', 'wood'),
    'fl': M('#8c8a7a', '#fbfaf2', 'plain', 0.2),
    'lg': M('#8a3c08', '#ffe08a', 'plain', 0.2, glow=True),
}
SK = MATS['sk']['ramp']
HR = MATS['hr']['ramp']
P = {'s': SK[5], 'd': SK[3], 'D': SK[1], 'n': SK[7], 'W': HR[6], 'w': '#e8e4da', 'k': '#141418', 'm': '#3a1e18',
     'L': '#0e0f11', 'B': '#d8b860', 'F': '#fffbe0', 'c': '#d8ccb0', 'C': '#a89878'}

FACE = [
    'WWWWWWWWWWWWWWWW',
    'WWssssssssssssWW',
    'WssddddssddddssW',
    'WssssssssssssssW',
    'sWWWWWssssWWWWWs',
    'sWssssssssssssWs',
    'ssDkwsssssswkDss',
    'sddsssnddnsssdds',
    'ssssssnddnssssss',
    'sdssssnddnssssds',
    'sdsssWWddWWsssds',
    'sdssWWWWWWWWssds',
    'ssdWWWmmmmWWWdss',
    'ssWWssssssssWWss',
    'ssWsssddddsssWss',
    'ssssssssssssssss',
]


def model():
    b = [head_box(FACE, P)] + ears()
    # 白い髪: 両脇と、背へ長く垂れる後ろ髪（hairB）
    b += pair(Box('hair_side_l', 'head', [3.7, 21.6, 0.6], [4.4, 27.8, 4.4], 'hr'))
    b.append(Box('hair_back', 'hairB', [-3.8, 19.4, 3.0], [3.8, 27.8, 4.7], 'hr'))
    b.append(Box('hair_tuft', 'hairB', [-2.4, 18.0, 3.2], [2.4, 19.6, 4.5], 'hr'))
    # 帽子: 広い鍔・高い山・苔の帯・帯の白い花（両脇）
    b += [Box('brim', 'head', [-7.0, 28.2, -7.0], [7.0, 29.0, 7.0], 'ht'),
          Box('crown', 'head', [-4.4, 28.8, -4.4], [4.4, 33.8, 4.4], 'ht'),
          Box('band', 'head', [-4.55, 29.0, -4.55], [4.55, 30.3, 4.55], 'sc')]
    b += pair(Box('flower_l', 'head', [4.45, 29.3, -1.4], [5.1, 30.9, 0.2], 'fl'))
    b += pair(Box('leaf_l', 'head', [4.45, 29.0, 0.2], [4.9, 30.1, 1.4], 'sc'))
    # 胴: 外套（前の合わせと真鍮のボタン）・帯・襟巻き・肩掛け
    torso = Box('torso', 'body', [-4.0, 11.8, -2.2], [4.0, 21.7, 2.2], 'co')
    draw(torso, 'north', lambda x, y, w, h: 'L' if x == w // 2 else ('B' if x == w // 2 - 2 and y % 6 == 3 else '.'), P)
    b += [torso,
          Box('belt', 'body', [-4.2, 12.4, -2.5], [4.2, 13.6, 2.5], 'lt'),
          Box('buckle', 'body', [-0.9, 12.2, -2.75], [0.9, 13.8, -2.45], 'br'),
          Box('cape', 'body', [-7.6, 17.6, -3.0], [7.6, 22.0, 3.0], 'cp'),
          Box('scarf', 'body', [-3.6, 20.8, -3.2], [3.6, 22.8, 3.2], 'sc'),
          Box('scarf_end', 'body', [-2.8, 16.8, -3.5], [-1.2, 21.0, -2.9], 'sc'),
          Box('scarf_end_b', 'body', [1.2, 16.8, 2.9], [2.8, 21.0, 3.5], 'sc')]
    # 長い外套の裾（hem）: 2 段で裾が広がる。前の合わせの線
    up = Box('hem_up', 'hem', [-4.3, 7.2, -2.6], [4.3, 12.4, 2.6], 'co')
    lo = Box('hem_lo', 'hem', [-4.6, 2.4, -3.0], [4.6, 7.4, 3.0], 'co')
    for x in (up, lo):
        draw(x, 'north', lambda xx, y, w, h: 'L' if xx == w // 2 else '.', P)
    b += [up, lo]
    b += legs('pn', 'bt')
    # 腕: 右は前へ曲げて鋤、左は角灯を提げる
    b += arm(PV, 'r', 'co', 'sk', bent=True, cuff='cp', w=3.2)
    b += arm(PV, 'l', 'co', 'sk', cuff='cp', w=3.2)
    # 鋤（prop_r）: 縦の柄・T の握り・鉄の刃
    x0 = -5.7
    b += [Box('spade_shaft', 'prop_r', [x0 - 0.5, 5.4, -4.7], [x0 + 0.5, 20.4, -3.7], 'wd'),
          Box('spade_grip', 'prop_r', [x0 - 1.4, 20.0, -4.8], [x0 + 1.4, 20.9, -3.6], 'wd'),
          Box('spade_socket', 'prop_r', [x0 - 0.7, 4.5, -4.85], [x0 + 0.7, 6.0, -3.55], 'ir'),
          Box('spade_step', 'prop_r', [x0 - 1.9, 4.0, -4.6], [x0 + 1.9, 4.7, -3.8], 'ir'),
          Box('spade_blade', 'prop_r', [x0 - 1.6, 0.6, -4.5], [x0 + 1.6, 4.1, -4.0], 'ir'),
          Box('spade_tip', 'prop_r', [x0 - 0.9, 0.05, -4.45], [x0 + 0.9, 0.7, -4.05], 'ir')]
    # ろうそくの角灯（prop_l）: 真鍮の枠・光る硝子・中のろうそく
    cx, cz = 6.0, 0.1
    glass = Box('lamp_glass', 'prop_l', [cx - 1.0, 5.0, cz - 1.0], [cx + 1.0, 8.0, cz + 1.0], 'lg')
    candle = ['.FF.', '.FF.', '....', '.cc.', '.cc.', '.CC.']
    for f in ('north', 'south', 'east', 'west'):
        glass.art[f] = (candle, P, 'F')
    b += [glass,
          Box('lamp_base', 'prop_l', [cx - 1.25, 4.3, cz - 1.25], [cx + 1.25, 5.05, cz + 1.25], 'br'),
          Box('lamp_cap', 'prop_l', [cx - 1.35, 7.95, cz - 1.35], [cx + 1.35, 8.8, cz + 1.35], 'br'),
          Box('lamp_top', 'prop_l', [cx - 0.5, 8.8, cz - 0.5], [cx + 0.5, 9.5, cz + 0.5], 'br'),
          Box('lamp_ring', 'prop_l', [cx - 0.2, 9.4, cz - 0.2], [cx + 0.2, 10.4, cz + 0.2], 'ir')]
    for i, (dx, dz) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
        b.append(Box(f'lamp_post{i}', 'prop_l', [cx + dx * 1.05 - 0.25, 5.0, cz + dz * 1.05 - 0.25],
                     [cx + dx * 1.05 + 0.25, 8.0, cz + dz * 1.05 + 0.25], 'br'))
    return b


if __name__ == '__main__':
    run(NAME, model, MATS)
