# -*- coding: utf-8 -*-
"""塔守（npc_tower_keeper）の箱の模型（12/02、手順 1 のラフ。組 npc17）。
  python -I tools/models/mob/npc_tower_keeper_final.py <出力フォルダ>
都の広場の塔の受付（doc 35・54）。「天と淵のあいだに架かった橋の、こちらの端の番」をする白い髭の老人。
形: 顔を囲む白い頭巾と金の額帯 / 白い長い髭 / 肩を覆う白い短い肩掛けと金の留め金 / 前の開いた白い長衣の下に足首までの暗い紫の裾（脚の箱を消して足先だけ）/
広い袖 / 左手に掲げた金の天秤 / 背の後ろに、紫の力で浮く塔のかけら 3 つ（塔の武器と同じ「砕けて浮く」主題）。
色: 白・金・暗い紫・石の灰。光る所は浮くかけらの継ぎ目の紫だけ（塔の力）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box  # noqa: E402
from ash_kit import draw  # noqa: E402
from npc_ember_kit import M, arm, face_box, mir, pair, pivots, run  # noqa: E402

NAME = 'npc_tower_keeper'
PV = pivots(NAME)

MATS = {
    'wh': M('#5a5650', '#f4f0e6'),                 # 白い長衣・頭巾
    'pu': M('#120e1c', '#4e4266'),                 # 暗い紫の裾
    'gd': M('#5a3c10', '#f6d47a', 'metal', 0.4),   # 金
    'sk': M('#6a4a3a', '#e8c0a4', 'plain', 0.2),
    'bd': M('#8a8680', '#ffffff', 'hair', 0.3),    # 白い髭・髪
    'ts': M('#16141e', '#5e5a70', 'stone', 0.6),   # 塔の石
    'bt': M('#0e0c12', '#3a3444', 'leather', 0.4),
}

P = {'h': '#d8d4cc', 'H': '#f4f2ec', 's': '#e8c0a4', 'd': '#b88a70', 'D': '#9a6c54', 'k': '#2a1e2e', 'i': '#9a78d0',
     'w': '#fafafa', 'W': '#cfcac0', 'm': '#8a5a4a', 'g': '#f6d47a', 'G': '#a07828', 'v': '#c070ff', 'V': '#f0c8ff',
     'x': '#0e0c14'}


def sym(left):
    assert len(left) == 8, left
    return left + left[::-1]


FACE = [
    sym('hhhhhhhh'),
    sym('hhhhhhhh'),
    sym('hhhhhhhh'),
    sym('hhhhhhhh'),
    sym('hssdssss'),      # 額のしわ
    sym('hsWWWsss'),      # 白い垂れ眉
    sym('hssssWss'),
    sym('hsdkidss'),      # 細い老いた目（紫の瞳）
    sym('hsdsssds'),
    sym('hssssssd'),
    sym('hsssssDd'),
    sym('hWWWWWWs'),      # 口髭
    sym('hWHWWWWW'),
    sym('hWWWHWmm'),
    sym('hWWHWWWW'),
    sym('hWWWWHWW'),
]


def seams(x, y, w, h):
    """塔のかけら: 縁の明るい線と、斜めに走る紫の光る継ぎ目"""
    if abs(x - (w - 1) * 0.35 - y * 0.4) < 0.7 or (y == h // 2 and x > w // 2):
        return 'V' if (x + y) % 3 == 0 else 'v'
    if x in (0, w - 1) or y in (0, h - 1):
        return 'W'
    if (x // 2 + y) % 4 == 0:
        return 'x'
    return '.'


def model():
    b = []
    # 足先だけ（裾が足首まで）
    ft = Box('foot_l', 'legL', [0.3, 0.0, -3.6], [3.4, 1.6, 1.0], 'bt')
    b += [ft, mir(ft, 'foot_r', 'legR')]
    # 胴: 白い衣、斜めの金の帯
    torso = Box('torso', 'body', [-4.2, 11.8, -2.3], [4.2, 21.6, 2.3], 'wh')
    for f in ('north', 'south'):
        draw(torso, f, lambda x, y, w, h, f=f: 'g' if abs((x if f == 'north' else w - 1 - x) - y * 0.8 - 1) < 1.2 else '.', P)
    b += [torso,
          Box('belt', 'body', [-4.4, 11.4, -2.6], [4.4, 12.8, 2.6], 'gd')]
    # 裾（hem）: 暗い紫の長い裾 + 前の開いた白い長衣
    b += [Box('skirt_up', 'hem', [-4.2, 6.0, -2.4], [4.2, 11.8, 2.4], 'pu'),
          Box('skirt_lo', 'hem', [-4.8, 0.6, -2.9], [4.8, 6.4, 2.9], 'pu'),
          Box('coat_l', 'hem', [2.2, 2.6, -3.1], [5.0, 11.8, 3.1], 'wh'),
          Box('coat_back', 'hem', [-5.0, 2.6, 1.0], [5.0, 11.8, 3.2], 'wh'),
          Box('coat_rim_l', 'hem', [2.1, 2.2, -3.2], [5.1, 3.0, 3.2], 'gd'),
          Box('coat_edge_l', 'hem', [2.0, 2.2, -3.3], [2.7, 11.8, -2.9], 'gd')]
    # 肩掛けと留め金・後ろの高い襟
    b += [Box('mantle', 'body', [-5.4, 17.2, -2.9], [5.4, 20.6, 3.1], 'pu'),
          Box('mantle_top', 'body', [-4.6, 20.4, -2.7], [4.6, 21.8, 2.9], 'pu'),
          Box('mantle_rim', 'body', [-5.5, 16.8, -3.0], [5.5, 17.6, 3.2], 'gd'),
          Box('clasp', 'body', [-1.2, 18.2, -3.3], [1.2, 20.2, -2.8], 'gd'),
          Box('collar_back', 'body', [-4.4, 21.4, 2.2], [4.4, 23.4, 3.0], 'gd')]
    # 広い袖
    b += arm(PV, 'L', 'wh', 'sk', w=3.4, cuff='gd')
    b += arm(PV, 'R', 'wh', 'sk', w=3.4, cuff='gd')
    # 左手: 掲げた金の天秤
    lx, ly, lz = PV['prop_l']
    cx = (PV['foreL'][0] + lx) / 2 + 0.6
    b += [Box('bal_post', 'prop_l', [cx - 0.4, ly + 0.8, lz - 0.4], [cx + 0.4, ly + 5.6, lz + 0.4], 'gd'),
          Box('bal_top', 'prop_l', [cx - 0.7, ly + 5.4, lz - 0.7], [cx + 0.7, ly + 6.4, lz + 0.7], 'gd'),
          Box('bal_beam', 'prop_l', [cx - 3.6, ly + 4.8, lz - 0.35], [cx + 3.6, ly + 5.5, lz + 0.35], 'gd')]
    for k, s in enumerate((-1, 1)):
        px = cx + s * 3.2
        b += [Box(f'bal_cord{k}', 'prop_l', [px - 0.2, ly + 2.0, lz - 0.2], [px + 0.2, ly + 4.9, lz + 0.2], 'gd'),
              Box(f'bal_pan{k}', 'prop_l', [px - 1.3, ly + 1.5, lz - 1.3], [px + 1.3, ly + 2.1, lz + 1.3], 'gd')]
    # 背の後ろに浮く塔のかけら（体から離して浮かせる。頭が回っても当たらないよう z 6.4 より後ろ）
    shards = [Box('shard_big', 'prop_back', [-2.6, 18.4, 6.0], [1.8, 25.2, 9.8], 'ts', rot=[0, 0, 10], pivot=[-0.4, 21.8, 7.9]),
              Box('shard_top', 'prop_back', [-0.8, 26.4, 6.2], [2.6, 30.0, 9.2], 'ts', rot=[0, 0, -18], pivot=[0.9, 27.9, 7.7]),
              Box('shard_low', 'prop_back', [1.6, 13.6, 4.6], [4.8, 17.2, 7.6], 'ts', rot=[0, 0, 24], pivot=[3.2, 15.4, 6.1])]
    for x in shards:
        for f in ('north', 'south', 'east', 'west', 'up', 'down'):
            draw(x, f, seams, P, 'vV')
    b += shards
    # 頭: 顔・白い頭巾と金の額帯・髭
    b.append(face_box(FACE, P, mat='bd'))
    b += [Box('hood_top', 'head', [-4.6, 29.2, -4.6], [4.6, 30.8, 4.8], 'wh'),
          Box('hood_back', 'head', [-4.6, 21.6, 3.8], [4.6, 29.6, 4.9], 'wh'),
          Box('hood_side_l', 'head', [3.8, 21.6, -3.8], [4.7, 29.6, 4.0], 'wh'),
          Box('hood_rim_l', 'head', [3.6, 22.0, -4.8], [4.8, 29.8, -3.8], 'gd'),
          Box('hood_rim_top', 'head', [-4.8, 28.6, -4.8], [4.8, 29.8, -3.8], 'gd'),
          Box('hood_peak', 'head', [-2.4, 30.6, -1.6], [2.4, 32.4, 4.4], 'wh'),
          Box('beard', 'head', [-2.6, 19.6, -4.4], [2.6, 22.4, -3.6], 'bd'),
          Box('beard_tip', 'head', [-1.4, 18.4, -4.3], [1.4, 19.8, -3.7], 'bd')]
    return pair(b, ('coat_l', 'coat_rim_l', 'coat_edge_l', 'hood_side_l', 'hood_rim_l'))


if __name__ == '__main__':
    run(NAME, model(), MATS)
