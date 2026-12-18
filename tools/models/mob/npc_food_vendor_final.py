# -*- coding: utf-8 -*-
"""食べ物屋（npc_food_vendor）の箱の模型（12/02、手順 1 のラフ。組 npc02）。
  python -I tools/models/mob/npc_food_vendor_final.py <出力フォルダ>
都の市の食料屋（doc 35。固焼き・麦のパン・干し魚・蜂蜜を売り、魚を買い取る。釣りの番付も）。骨は今の geo のまま。前は -Z。
形: 太った体と前へ出た腹 / 膨らんだ白い料理帽 / 立体の太い口ひげと二重顎 / 腕まくり /
膝までの白い前掛け（裾に青い二本線）/ 背に編み籠（パン 2 つと長いパンが突き出る、籠の両脇に干し魚）/ 前へ出した左手に干し魚の連。
色: 苔の青緑の格子の肌着（同じ組の酔いどれの赤と分ける） / 生成りの前掛けと帽子 / 籠は麦わらの黄土 / パンは焼き色 / 魚は青みの銀。光る所はない。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box  # noqa: E402
from npc02_kit import M, pair, legs, arm, head_box, ears, pivots, draw, run  # noqa: E402

NAME = 'npc_food_vendor'
PV = pivots(NAME)

MATS = {
    'sh': M('#142a26', '#5e9a84'),
    'sc': M('#1c3a32', '#8cc4aa'),
    'ap': M('#5e5646', '#f6f0e0'),
    'cp': M('#6e685a', '#fcfaf2', noise=0.4),
    'hr': M('#140e0a', '#5a4030', 'hair'),
    'sk': M('#5e3020', '#eaa888', 'plain', 0.2),
    'pn': M('#16130f', '#4e4438'),
    'bt': M('#0e0a08', '#4e3a2a', 'leather', 0.6),
    'lt': M('#1a110a', '#6e4a2c', 'leather', 0.6),
    'wk': M('#4a3014', '#dcae64', 'wood', 0.4),
    'wd': M('#2a1a0e', '#9a6c42', 'wood'),
    'bd': M('#4a2208', '#eeb060', 'plain', 0.4),
    'fi': M('#24323e', '#d0dee6', 'metal', 0.3),
    'cd': M('#3a2a18', '#b09068', 'plain', 0.2),
}
SK = MATS['sk']['ramp']
HR = MATS['hr']['ramp']
P = {'s': SK[5], 'd': SK[3], 'n': SK[7], 'r': '#e07a6a', 'b': HR[3], 'w': '#f0ece2', 'k': '#16120e', 'm': '#4a1a16',
     'h': HR[4], 'L': MATS['sh']['ramp'][2], 'S': '#2a4a7a', 'Q': '#c8a070', 'q': '#7a5428', 'E': '#101418', 'G': '#8a9aa6',
     'c': '#fff0c8'}

FACE = [
    'hhhhhhhhhhhhhhhh',
    'hhhhhhhhhhhhhhhh',
    'hssssssssssssssh',
    'ssssssssssssssss',
    'ssbbbbssssbbbbss',
    'ssssssssssssssss',
    'sswkksssssskkwss',
    'ssssssddddssssss',
    'srrsssdnndsssrrs',
    'srrssddnnddssrrs',
    'ssssssssssssssss',
    'ssssssssssssssss',
    'sssssmmmmmmsssss',
    'sdssssssssssssds',
    'ssddddddddddddss',
    'ssssssssssssssss',
]


def model():
    b = [head_box(FACE, P)] + ears()
    # 髪（帽子の下の脇と後ろ）
    b += pair(Box('hair_side_l', 'head', [3.75, 22.8, -0.2], [4.45, 28.0, 4.4], 'hr'))
    b.append(Box('hair_back', 'hairB', [-4.3, 22.6, 3.7], [4.3, 28.0, 4.6], 'hr'))
    # 立体の太い口ひげ（端が垂れる）
    b.append(Box('mustache', 'head', [-2.8, 23.6, -4.6], [2.8, 24.8, -3.9], 'hr'))
    b += pair(Box('mustache_end_l', 'head', [2.2, 22.6, -4.5], [3.6, 24.4, -3.9], 'hr'))
    # 膨らんだ料理帽: 帯・膨らみ・上
    b += [Box('cap_band', 'head', [-4.4, 27.6, -4.4], [4.4, 29.0, 4.4], 'cp'),
          Box('cap_puff', 'head', [-5.3, 28.8, -5.3], [5.3, 32.0, 5.3], 'cp'),
          Box('cap_top', 'head', [-4.0, 31.8, -4.0], [4.0, 33.0, 4.0], 'cp')]
    # 胴: 肌着（格子の線）・腹・前掛けの胸当てと紐・籠の負い紐
    torso = Box('torso', 'body', [-5.0, 11.8, -2.6], [5.0, 21.7, 2.6], 'sh')
    for f in ('north', 'south', 'east', 'west'):
        draw(torso, f, lambda x, y, w, h: 'L' if x % 5 == 2 or y % 5 == 2 else '.', P)
    bib = Box('bib', 'body', [-3.2, 14.0, -3.7], [3.2, 20.6, -2.5], 'ap')
    b += [torso, bib,
          Box('belly', 'body', [-3.8, 12.2, -3.5], [3.8, 18.0, -2.4], 'sh'),
          Box('apron_tie', 'body', [-5.1, 12.4, -3.0], [5.1, 13.4, 2.8], 'ap')]
    b += pair(Box('bib_strap_l', 'body', [2.2, 20.4, -3.1], [3.0, 22.0, -2.4], 'ap'))
    b += pair(Box('strap_l', 'body', [3.4, 14.0, -2.95], [4.6, 21.9, -2.55], 'lt'))
    b += pair(Box('strap_top_l', 'body', [3.4, 21.6, -2.95], [4.6, 22.2, 2.9], 'lt'))
    # 前掛けの裾（hem）: 膝まで、裾に青い二本線、真ん中に物入れ
    skirt = Box('apron', 'hem', [-4.2, 3.6, -3.6], [4.2, 12.4, -2.9], 'ap')
    draw(skirt, 'north', lambda x, y, w, h: 'S' if y in (h - 3, h - 5) else '.', P)
    b += [skirt, Box('apron_pocket', 'hem', [-2.0, 7.6, -3.8], [2.0, 9.8, -3.5], 'ap')]
    b += legs('pn', 'bt', w=(-0.1, 3.95))
    # 腕まくり: 上腕は肌着、肘に巻いた袖、前腕と手は素肌。左は前へ曲げて干し魚を提げる
    b += arm(PV, 'r', 'sh', 'sk', fore='sk', w=3.4)
    b += arm(PV, 'l', 'sh', 'sk', fore='sk', w=3.4, bent=True)
    b += pair(Box('roll_l', 'armL', [5.0, 15.2, -1.7], [8.6, 16.8, 1.9], 'sc'))
    # 左手の干し魚の連（prop_l）: 紐と、頭を上にした魚 3 尾
    cx, cz = 6.8, -4.4
    b.append(Box('fish_cord', 'prop_l', [cx - 0.2, 3.0, cz - 0.2], [cx + 0.2, 12.6, cz + 0.2], 'cd'))
    for i, top in enumerate((11.4, 7.8, 4.2)):
        rk = dict(rot=[0, 0, (10, -10, 8)[i]], pivot=[cx, top, cz])
        fb = Box(f'fish{i}', 'prop_l', [cx - 1.1, top - 2.8, cz - 0.4], [cx + 1.1, top - 0.8, cz + 0.4], 'fi', **rk)
        hd = Box(f'fish_head{i}', 'prop_l', [cx - 0.7, top - 1.0, cz - 0.3], [cx + 0.7, top, cz + 0.3], 'fi', **rk)
        for f in ('north', 'south'):
            draw(fb, f, (lambda x, y, w, h: 'E' if (y, x) == (0, 1) else ('G' if x == 3 and 0 < y < h - 1 else '.')) if f == 'north' else
                 (lambda x, y, w, h: 'E' if (y, x) == (0, w - 2) else ('G' if x == w - 4 and 0 < y < h - 1 else '.')), P)
        b += [fb, hd, Box(f'fish_tail{i}', 'prop_l', [cx - 1.5, top - 3.5, cz - 0.3], [cx + 1.5, top - 2.7, cz + 0.3], 'fi', **rk)]
    # 背の編み籠（prop_back）: 籠と縁、パン 2 つと長いパン、両脇に干し魚
    bk = Box('basket', 'prop_back', [-4.0, 11.4, 2.7], [4.0, 20.4, 8.4], 'wk')
    for f in ('south', 'east', 'west'):
        draw(bk, f, lambda x, y, w, h: 'q' if (x + y) % 4 == 0 or (x - y) % 4 == 0 else '.', P)
    b += [bk,
          Box('basket_rim', 'prop_back', [-4.3, 19.9, 2.4], [4.3, 21.1, 8.7], 'wd'),
          Box('loaf0', 'prop_back', [-4.8, 19.2, 3.8], [-1.8, 25.8, 6.6], 'bd', rot=[0, 0, -18], pivot=[-3.3, 20.0, 5.2]),
          Box('loaf1', 'prop_back', [-0.8, 19.2, 5.8], [2.4, 24.2, 8.2], 'bd', rot=[0, 0, -8], pivot=[0.8, 20.0, 7.0]),
          Box('baguette', 'prop_back', [2.4, 18.8, 3.4], [4.2, 30.4, 5.2], 'bd', rot=[0, 0, 16], pivot=[3.3, 20.0, 4.3])]
    for x in b[-3:]:
        draw(x, 'north', lambda xx, y, w, h: 'c' if y % 4 == 1 and 0 < xx < w - 1 else '.', P)
        draw(x, 'south', lambda xx, y, w, h: 'c' if y % 4 == 1 and 0 < xx < w - 1 else '.', P)
    side = Box('dried_l', 'prop_back', [4.0, 12.6, 4.4], [4.6, 17.6, 6.6], 'fi')
    for f in ('east', 'west'):
        draw(side, f, lambda x, y, w, h: 'E' if (y, x) == (1, 1) else ('G' if x == 2 and 1 < y < h - 2 else '.'), P)
    b += pair(side)
    return b


if __name__ == '__main__':
    run(NAME, model, MATS)
