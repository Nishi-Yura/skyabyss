# -*- coding: utf-8 -*-
"""灰の民の生き残り（npc_guest_ember_survivor）の箱の模型（12/02、手順 1 のラフ。組 npc06）。
  python -I tools/models/mob/npc_guest_ember_survivor_final.py <出力フォルダ>
灰の民は火を焚かず「預かる」。最後の火を返せずにいる年配の生き残り（町の客。doc なし、台詞 guest_ember_survivor）。
形: 灰色の深い頭巾から背へ長く垂れる尾 / 口と鼻を覆う灰の布 / 肩から肘まで広がる平たい肩掛け（遠目に横広の三角）/
すねまでの炭色の長衣に錆色の斜めの帯 / 左手に縄で提げた焼き物の火壺 / 右の前腕に火傷の包帯。
色: 灰の布・炭の長衣・錆の帯・素焼きの赤土。光る所は火壺の割れ目だけ（預かった火）。額に灰の民の指の跡。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box  # noqa: E402
from ash_kit import draw  # noqa: E402
from npc_ember_kit import M, arm, legs, face_box, pair, pivots, rod_x, run  # noqa: E402

NAME = 'npc_guest_ember_survivor'
PV = pivots(NAME)

MATS = {
    'cl': M('#3e3a36', '#bdb6aa'),            # 灰の布（頭巾・肩掛け・覆い）
    'rb': M('#17151a', '#4e4a50'),            # 炭の長衣
    'sa': M('#3e140c', '#b8583a'),            # 錆の帯
    'tc': M('#3a1a10', '#b8724a', 'stone', 0.6),  # 素焼きの火壺
    'sk': M('#5a3626', '#c89070', 'plain', 0.2),
    'bd': M('#6a6254', '#e6dcc6', 'cloth', 0.3),  # 包帯
    'bt': M('#140e0a', '#4e3a2a', 'leather', 0.5),
    'rp': M('#3a2a18', '#9a7a4e', 'plain', 0.4),  # 縄
}

P = {'h': '#4a4440', 's': '#b07a5c', 'S': '#c89070', 'd': '#7e5038', 'b': '#8a8680', 'w': '#d8d2c4', 'k': '#1e1814',
     'a': '#6e6a66', 'A': '#8e8a86', 'e': '#ff8a2a', 'E': '#ffd27a', 'r': '#3a1a10', 'R': '#5a2a18'}

FACE = [
    'hhhhhhhhhhhhhhhh',
    'hhhhhhhhhhhhhhhh',
    'hsssssaAAasssssh',
    'sssssaAssAasssss',
    'ssbbbbsaassbbbbs'[:16],
    'sddddddssddddddS'[:15] + 's',
    'sdwkkwdssdwkkwds',
    'sssddssssssddsss',
    'sssssssddsssssss',
    'ssssssdssdssssss',
] + ['ssssssssssssssss'] * 6


def pot_side(x, y, w, h):
    """火壺の脇: 素焼きの面に、上から下へ走る割れ目が光る（どの面も同じ形）"""
    if y == 0 or y == h - 1:
        return '.'
    c = w // 2 + (1 if y % 4 in (1, 2) else 0) - (1 if y > h * 0.6 else 0)
    if x == c and 1 < y < h - 1:
        return 'E' if y % 3 == 0 else 'e'
    if x == c + 1 and y in (3, 4):
        return 'e'
    if y == 2 and abs(x - w // 2) < w // 2 - 1 and x % 2 == 0:
        return 'R'   # 指の跡の点
    return '.'


def model():
    b = legs('rb', 'bt', boot_top=3.6)
    # 胴・帯・長衣（hem）
    torso = Box('torso', 'body', [-4.3, 11.8, -2.2], [4.3, 21.6, 2.2], 'rb')
    for f in ('north', 'south'):
        draw(torso, f, lambda x, y, w, h: 's' if abs((x if f == 'north' else w - 1 - x) - (w - 1) + y * 0.9) < 2.2 else '.',
             {'s': '#8a3a22'})
    b += [torso,
          Box('belt', 'body', [-4.5, 11.6, -2.5], [4.5, 12.8, 2.5], 'sa'),
          Box('robe_up', 'hem', [-4.5, 6.4, -2.5], [4.5, 12.0, 2.5], 'rb'),
          Box('robe_lo', 'hem', [-4.9, 3.0, -2.9], [4.9, 6.8, 2.9], 'rb'),
          Box('robe_rim', 'hem', [-5.0, 2.6, -3.0], [5.0, 3.4, 3.0], 'sa')]
    # 帯の垂れ（左前と右後ろ、表裏の両方）
    b += [Box('sash_tail_f', 'hem', [1.6, 5.0, -3.0], [3.0, 11.6, -2.5], 'sa'),
          Box('sash_tail_b', 'hem', [-3.0, 5.0, 2.5], [-1.6, 11.6, 3.0], 'sa')]
    # 平たい肩掛け（横広）と前後の垂れ
    b += [Box('mantle', 'body', [-5.4, 20.4, -2.8], [5.4, 22.6, 2.8], 'cl'),
          Box('mantle_wide', 'body', [-7.9, 18.0, -3.3], [7.9, 20.7, 3.3], 'cl'),
          Box('mantle_f', 'body', [-4.2, 15.6, -3.4], [4.2, 18.2, -2.4], 'cl'),
          Box('mantle_b', 'body', [-4.2, 15.0, 2.4], [4.2, 18.2, 3.4], 'cl')]
    # 腕（左は前へ火壺を提げる、右は包帯）
    b += arm(PV, 'L', 'rb', 'sk', w=2.9)
    b += arm(PV, 'R', 'rb', 'sk', w=2.9, fore_mat='bd')
    # 火壺: 縄の取っ手で手から下がる
    hx, hy, hz = PV['prop_l']
    cx = hx + 0.6 + (PV['foreL'][0] - hx) / 2
    pot = Box('pot', 'prop_l', [cx - 1.9, hy - 6.6, hz - 1.9], [cx + 1.9, hy - 2.8, hz + 1.9], 'tc')
    for f in ('north', 'south', 'east', 'west'):
        draw(pot, f, pot_side, P, 'eE')
    lid = Box('pot_lid', 'prop_l', [cx - 1.3, hy - 2.9, hz - 1.3], [cx + 1.3, hy - 2.0, hz + 1.3], 'tc')
    draw(lid, 'up', lambda x, y, w, h: 'e' if (x, y) in ((2, 2), (3, 2), (2, 3), (3, 3)) else '.', P, 'e')
    b += [pot, lid,
          Box('pot_foot', 'prop_l', [cx - 1.4, hy - 7.2, hz - 1.4], [cx + 1.4, hy - 6.5, hz + 1.4], 'tc'),
          Box('rope_a', 'prop_l', [cx - 1.5, hy - 2.2, hz - 0.2], [cx - 1.0, hy + 0.2, hz + 0.3], 'rp'),
          Box('rope_b', 'prop_l', [cx + 1.0, hy - 2.2, hz - 0.2], [cx + 1.5, hy + 0.2, hz + 0.3], 'rp')]
    # 頭: 顔・灰の覆い・深い頭巾・背へ垂れる尾
    b.append(face_box(FACE, P))
    b += [Box('veil', 'head', [-4.3, 21.3, -4.6], [4.3, 25.0, -3.9], 'cl'),
          Box('veil_neck', 'head', [-4.3, 20.6, -4.4], [4.3, 22.4, 4.4], 'cl'),
          Box('hood_top', 'head', [-4.7, 29.3, -4.6], [4.7, 30.8, 4.7], 'cl'),
          Box('hood_back', 'head', [-4.7, 21.4, 3.8], [4.7, 29.6, 4.8], 'cl'),
          Box('hood_side_l', 'head', [3.9, 21.4, -4.0], [4.7, 29.6, 4.0], 'cl'),
          Box('hood_rim_l', 'head', [3.6, 22.4, -4.9], [4.9, 30.0, -3.9], 'cl'),
          Box('hood_rim_top', 'head', [-4.9, 29.4, -4.9], [4.9, 30.8, -3.9], 'cl'),
          Box('hood_crown', 'head', [-3.4, 30.6, -2.6], [3.4, 31.8, 3.6], 'cl')]
    b += [rod_x('tail0', 'hairB', (0, 29.4, 4.0), (0, 24.0, 5.6), 3.4, 1.6, 'cl'),
          rod_x('tail1', 'hairB', (0, 24.6, 5.4), (0, 17.6, 5.8), 2.6, 1.4, 'cl'),
          Box('tail_tip', 'hairB', [-1.0, 16.4, 4.9], [1.0, 18.2, 6.5], 'sa')]
    return pair(b, ('hood_side_l', 'hood_rim_l'))


if __name__ == '__main__':
    run(NAME, model(), MATS)
