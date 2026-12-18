# -*- coding: utf-8 -*-
"""酔いどれ（npc_drunkard）の箱の模型（12/02、手順 1 のラフ。組 npc02）。
  python -I tools/models/mob/npc_drunkard_final.py <出力フォルダ>
都の酒場「深い杯」の地下にいる男（doc 35。蜂蜜の瓶と引き換えに「底の空」の話をする。ひっく）。骨は今の geo のまま。前は -Z。
形: 先が右へ折れて垂れる編み帽（先に毛玉） / 前を開けた長い上着（裾は膝まで、背は高い襟） / ベルトに乗る丸い腹 /
赤い鼻と頬・半分閉じた目・無精ひげ / 右手に蜂蜜酒の琥珀の瓶（首を握る）/ 左手に木の杯。
色: 上着は褪せた葡萄酒の赤 / 帽子は黄土の毛糸 / 肌着は汚れた生成り / 瓶は琥珀。光る所はない。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box  # noqa: E402
from npc02_kit import M, pair, legs, arm, head_box, ears, pivots, draw, rod_z, run  # noqa: E402

NAME = 'npc_drunkard'
PV = pivots(NAME)

MATS = {
    'co': M('#2a0e12', '#9a4048'),
    'cl': M('#3a161a', '#b85a5e'),
    'sh': M('#3a3226', '#b8a888'),
    'cp': M('#4a320c', '#e0b450', noise=0.4),
    'pm': M('#7a7060', '#f6f0de', 'hair', 0.4),
    'hr': M('#1e1812', '#6e5c48', 'hair'),
    'sk': M('#5a3426', '#e2ac88', 'plain', 0.2),
    'pn': M('#18140f', '#5a4e40'),
    'bt': M('#0e0a08', '#4e3a2a', 'leather', 0.6),
    'lt': M('#1a110a', '#6e4a2c', 'leather', 0.6),
    'br': M('#3e2a0c', '#e8c878', 'metal', 0.4),
    'ir': M('#14161a', '#7a828c', 'metal', 0.4),
    'wd': M('#2a1a0e', '#a8784a', 'wood'),
    'gb': M('#4a2004', '#ffcc66', 'plain', 0.2),
    'lb': M('#6a6048', '#f4ecd0', 'plain', 0.1),
}
SK = MATS['sk']['ramp']
P = {'s': SK[5], 'd': SK[3], 'h': MATS['hr']['ramp'][4], 'b': '#3a2c20', 'w': '#ece6d6', 'k': '#16120e',
     'r': '#d27a6a', 'R': '#c8443c', 'm': '#4a1a16', 't': '#9a7a64', 'T': '#7a604e',
     'L': MATS['sh']['ramp'][2], 'B': '#8a7a5a', 'Y': '#ffe8a0', 'o': '#5a2a08', 'K': '#240a0e', 'C': '#c89a4a'}

FACE = [
    'hhhhhhhhhhhhhhhh',
    'hhhshhhhhhhhshhh',
    'hsssshhsssshsssh',
    'ssssssssssssssss',
    'ssbbbsssssbbbsss',
    'sddddsssssddddss',
    'swwkksssssskkwws',
    'ssddssssssssddss',
    'ssrrssRRRRssrrss',
    'srrrsdRRRRdsrrrs',
    'ssssssddddssssss',
    'ttsssssssssssstt',
    'tttsmmmmmmmsttts',
    'tttttssssssttttt',
    'tttttttttttttttt',
    'tTttTttTttTttTtt',
]


def model():
    b = [head_box(FACE, P)] + ears()
    # 髪: 帽子の下からはみ出る脇と後ろ
    b += pair(Box('hair_side_l', 'head', [3.75, 23.8, -0.2], [4.45, 28.0, 4.4], 'hr'))
    b.append(Box('hair_back', 'hairB', [-4.3, 22.8, 3.7], [4.3, 28.0, 4.6], 'hr'))
    # 編み帽: 丸い山と折り返し、先は右（-X）へ折れて脇に垂れ、毛玉
    b += [Box('cap', 'head', [-4.4, 27.8, -4.4], [4.4, 30.9, 4.4], 'cp'),
          Box('cap_roll', 'head', [-4.65, 27.5, -4.65], [4.65, 28.7, 4.65], 'cp'),
          rod_z('cap_fold', 'head', (0.6, 30.5, 0.4), (-4.6, 29.9, 0.4), 5.2, 2.4, 'cp'),
          rod_z('cap_hang', 'head', (-4.4, 30.5, 0.6), (-5.8, 24.6, 0.6), 3.4, 1.8, 'cp'),
          Box('pompom', 'head', [-7.3, 21.9, -0.8], [-4.5, 24.9, 2.0], 'pm')]
    # 胴: 肌着（前の釦）・丸い腹・腹の下に沈むベルト
    torso = Box('torso', 'body', [-4.4, 11.8, -2.2], [4.4, 21.7, 2.2], 'sh')
    draw(torso, 'north', lambda x, y, w, h: 'B' if x == w // 2 and y % 5 == 1 else ('L' if x % 4 == 1 else '.'), P)
    belly = Box('belly', 'body', [-3.2, 12.6, -3.4], [3.2, 17.2, -2.0], 'sh')
    draw(belly, 'north', lambda x, y, w, h: 'B' if x == w // 2 and y % 5 == 2 else ('L' if x % 4 == 1 else '.'), P)
    b += [torso, belly,
          draw(Box('belly2', 'body', [-2.4, 13.2, -4.0], [2.4, 16.6, -3.3], 'sh'), 'north', lambda x, y, w, h: 'L' if x % 4 == 1 else '.', P),
          Box('belt', 'body', [-4.6, 11.6, -3.1], [4.6, 12.8, 2.5], 'lt'),
          Box('buckle', 'body', [0.6, 11.4, -3.35], [2.4, 13.0, -3.0], 'br')]
    # 上着: 背・脇・開いた前身頃・明るい折り襟・立てた後ろ襟
    b += [Box('coat_back', 'body', [-4.75, 11.8, 1.9], [4.75, 21.9, 2.9], 'co'),
          Box('collar', 'body', [-4.8, 20.6, 0.4], [4.8, 23.2, 3.1], 'co')]
    b += pair(Box('coat_side_l', 'body', [4.2, 11.8, -2.6], [4.75, 21.9, 2.0], 'co'))
    b += pair(Box('coat_front_l', 'body', [3.0, 12.0, -2.9], [4.75, 21.9, -2.2], 'co'))
    b += pair(Box('lapel_l', 'body', [2.0, 17.6, -3.15], [3.6, 21.9, -2.6], 'cl'))
    # 上着の裾（hem）: 背・脇・前、前に物入れの蓋
    tb = Box('tail_back', 'hem', [-4.75, 4.6, 1.9], [4.75, 12.0, 2.9], 'co')
    draw(tb, 'south', lambda x, y, w, h: 'K' if x == w // 2 else '.', P)
    b.append(tb)
    for x in b:
        if x.name == 'coat_back':
            draw(x, 'south', lambda xx, y, w, h: 'K' if xx == w // 2 and y > h // 2 else ('C' if y == h - 4 and abs(xx - w // 2) in (3, 4) else '.'), P)
    b += pair(Box('tail_side_l', 'hem', [4.2, 5.0, -2.6], [4.75, 12.0, 2.0], 'co'))
    b += pair(Box('tail_front_l', 'hem', [2.6, 5.6, -3.0], [4.75, 12.0, -2.3], 'co'))
    b += pair(Box('pocket_l', 'hem', [2.8, 9.0, -3.2], [4.6, 9.9, -2.9], 'cl'))
    b += legs('pn', 'bt')
    # 腕（両方まっすぐ）
    b += arm(PV, 'r', 'co', 'sk', cuff='cl')
    b += arm(PV, 'l', 'co', 'sk', cuff='cl')
    # 右手: 蜂蜜酒の瓶（首を握る）
    x0, z0 = -6.2, 0.1
    body = Box('bottle', 'prop_r', [x0 - 1.0, 4.4, z0 - 1.0], [x0 + 1.0, 9.2, z0 + 1.0], 'gb')
    draw(body, 'north', lambda x, y, w, h: 'Y' if x == 1 and 0 < y < h - 2 else '.', P)
    lab = Box('label', 'prop_r', [x0 - 1.05, 5.6, z0 - 1.05], [x0 + 1.05, 7.6, z0 + 1.05], 'lb')
    for f in ('north', 'south'):
        draw(lab, f, lambda x, y, w, h: 'o' if (x, y) in ((1, 1), (2, 1), (1, 2), (2, 2)) else '.', P)
    b += [body, lab,
          Box('bottle_sh', 'prop_r', [x0 - 0.7, 9.1, z0 - 0.7], [x0 + 0.7, 9.9, z0 + 0.7], 'gb'),
          Box('bottle_neck', 'prop_r', [x0 - 0.4, 9.8, z0 - 0.4], [x0 + 0.4, 12.6, z0 + 0.4], 'gb'),
          Box('cork', 'prop_r', [x0 - 0.45, 12.5, z0 - 0.45], [x0 + 0.45, 13.3, z0 + 0.45], 'wd')]
    # 左手: 木の杯（取っ手を握り、杯は手の前）
    x1 = 6.2
    b += [Box('mug', 'prop_l', [x1 - 1.1, 8.0, -3.6], [x1 + 1.1, 11.6, -1.4], 'wd'),
          Box('mug_band0', 'prop_l', [x1 - 1.2, 8.4, -3.7], [x1 + 1.2, 9.0, -1.3], 'ir'),
          Box('mug_band1', 'prop_l', [x1 - 1.2, 10.6, -3.7], [x1 + 1.2, 11.2, -1.3], 'ir'),
          Box('mug_handle', 'prop_l', [x1 - 0.3, 8.8, -1.5], [x1 + 0.3, 11.0, -0.6], 'wd')]
    return b


if __name__ == '__main__':
    run(NAME, model, MATS)
