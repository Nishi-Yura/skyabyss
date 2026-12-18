# -*- coding: utf-8 -*-
"""町の案内人（npc_guest_town_guide）の箱の模型（12/02、手順 1 のラフ。組 npc12）。
  python -I tools/models/mob/npc_guest_town_guide_final.py <出力フォルダ>
都と四つの町（鯨見・汐守・風待・灰炉）の案内人がみな使う体（RegionFolk: town_guide_* → town_guide）。だから土地の色を持たせない。
行き先を選ぶと足もとから施設の戸まで灯りがともる（「灯りで案内」）。噂も教える気さくな若者。
形: 小さな円筒の案内帽（金の帯と前の丸い徽章、顎紐）/ 栗色の短い髪とうなじの短い結い髪（hairB）/ 笑った若い顔 /
腿までの生成りの上着に金の釦・紅の高い襟の短い肩掛け（金の縁）/ 胸を斜めに渡る負い紐と左の腰の後ろ寄りの革の鞄（巻いた地図 2 本が覗く）/
右手に先が前へ曲がる案内の杖、曲がりの先に小さな角灯を吊る / 膝までの茶の長靴。
色: 生成り・紅・金・茶の革。光る所は杖の角灯だけ（案内の灯り）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, seg  # noqa: E402
from ash_kit import draw  # noqa: E402
from npc_ember_kit import M, arm, legs, face_box, pair, pivots, run  # noqa: E402

NAME = 'npc_guest_town_guide'
PV = pivots(NAME)

MATS = {
    'cr': M('#6a6050', '#f2eadc', 'cloth', 0.2),
    'rd': M('#3a0810', '#c8343c', 'cloth', 0.3),
    'gd': M('#5a3a08', '#f4d060', 'metal', 0.3),
    'pn': M('#1a1410', '#5a4a3a', 'cloth', 0.3),
    'bt': M('#1a0e06', '#8a5a34', 'leather', 0.4),
    'lt': M('#2a1608', '#a8703c', 'leather', 0.4),
    'sk': M('#6a4030', '#ecb894', 'plain', 0.2),
    'hr': M('#1e0e06', '#8a4a24', 'hair', 0.3),
    'wd': M('#2a1a0c', '#9a6a3a', 'wood', 0.4),
    'pp': M('#7a6a48', '#f8ecc8', 'plain', 0.2),
    'ir': M('#101214', '#5a6068', 'metal', 0.3),
    'fl': M('#c05010', '#fff4b0', 'plain', 0.1, glow=True),
}
P = {
    'h': '#4a2410', 'H': '#8a4a24', 's': '#ecb894', 'd': '#c08a68', 'e': '#1a1418', 'E': '#f4f0ea',
    'i': '#3a7a8a', 'l': '#5a2a14', 'm': '#8a3028', 'M': '#f4f0ea', 'r': '#f0907a', 'g': '#f4d060',
    'G': '#8a6018', 'R': '#7a1820', 'b': '#c8343c',
}

FACE = [
    'hhhhhhhhhhhhhhhh',
    'hhhhhhhhhhhhhhhh',
    'hhhhhhhhhhhhhhhh',
    'hhhHhhhhhhhHhhhh',
    'hhhhhhhhhhhhhhhh',
    'hshhhhssshhhhhsh',
    'hsslllssssslllsh',
    'hssEiessssseiEsh',
    'hssEiessssseiEsh',
    'hssssssddssssssh',
    'hsrrsssddsssrrsh',
    'hssssssssssssssh',
    'hssmMMMMMMMMmssh',
    'hsssmmmmmmmmsssh',
    'ssssssssssssssss',
    'ssssssssssssssss',
]


def model():
    rx, ry, rz = PV['prop_r']
    b = legs('pn', 'bt', boot_top=6.0)
    b += [Box('boot_cuff_l', 'legL', [-0.4, 5.4, -2.6], [4.3, 6.6, 2.5], 'lt')]
    # 生成りの上着（金の釦 2 列）と腿までの裾・帯
    torso = Box('torso', 'body', [-4.3, 11.6, -2.2], [4.3, 21.7, 2.2], 'cr')
    draw(torso, 'north', lambda x, y, w, h: 'g' if x - w // 2 in (-3, 2) and y % 4 == 2 and y > 3 else
         ('d' if x - w // 2 in (-1, 0) and y > 3 else '.'), {'g': '#f4d060', 'd': '#c8bca8'})
    skirt = Box('skirt', 'hem', [-4.6, 7.2, -2.5], [4.6, 12.2, 2.5], 'cr')
    for f in ('north', 'south', 'east', 'west'):
        draw(skirt, f, lambda x, y, w, h: 'b' if y == h - 2 else ('d' if f == 'north' and x - w // 2 in (-1, 0) else '.'),
             {'b': '#c8343c', 'd': '#c8bca8'})
    b += [torso, skirt,
          Box('belt', 'body', [-4.5, 11.8, -2.5], [4.5, 13.0, 2.5], 'lt'),
          Box('buckle', 'body', [-0.9, 11.6, -2.8], [0.9, 13.2, -2.4], 'gd')]
    # 紅の短い肩掛け（高い襟、金の縁）。前は胸の上で留める
    cape = Box('cape', 'body', [-5.6, 17.4, -2.9], [5.6, 22.2, 2.9], 'rd')
    trim = lambda x, y, w, h: 'g' if y == h - 1 else '.'
    for f in ('north', 'south', 'east', 'west'):
        draw(cape, f, trim, {'g': '#f4d060'})
    b += [cape,
          Box('cape_collar', 'body', [-3.8, 21.8, -3.0], [3.8, 23.4, 2.4], 'rd'),
          Box('clasp', 'body', [-0.8, 20.4, -3.3], [0.8, 22.0, -2.8], 'gd')]
    # 腕（袖は生成り、袖口は紅）
    b += arm(PV, 'L', 'cr', 'sk', w=3.0, cuff='rd')
    b += arm(PV, 'R', 'cr', 'sk', w=3.0, cuff='rd')
    # 胸を斜めに渡る負い紐（右肩 → 左の腰）と左の腰の鞄、覗く地図 2 本
    b += [seg('strap_f', 'body', [-3.2, 17.6, -3.05], [3.6, 11.4, -3.05], 1.2, 0.3, 'lt'),
          seg('strap_b', 'body', [-3.2, 17.6, 3.05], [3.6, 11.4, 3.05], 1.2, 0.3, 'lt'),
          Box('bag', 'body', [4.3, 7.8, 0.4], [6.1, 12.0, 4.6], 'lt'),
          Box('bag_flap', 'body', [4.2, 10.6, 0.3], [6.2, 12.2, 4.7], 'bt'),
          Box('bag_clasp', 'body', [6.1, 10.4, 2.1], [6.4, 11.4, 2.9], 'gd'),
          Box('map0', 'body', [4.6, 11.8, 1.4], [5.6, 15.4, 2.4], 'pp', rot=[-10, 0, 0], pivot=[5.1, 12.0, 1.9]),
          Box('map1', 'body', [4.7, 11.8, 3.0], [5.5, 14.6, 3.8], 'pp', rot=[12, 0, 0], pivot=[5.1, 12.0, 3.4])]
    # 頭: 顔・髪・結い髪・円筒の案内帽
    b.append(face_box(FACE, P))
    b += [Box('hair_top', 'head', [-4.3, 27.4, -4.3], [4.3, 29.9, 4.3], 'hr'),
          Box('hair_back', 'head', [-4.3, 22.4, 3.7], [4.3, 29.2, 4.4], 'hr'),
          Box('hair_side_l', 'head', [3.7, 23.0, -3.4], [4.5, 29.2, 4.3], 'hr'),
          Box('tail', 'hairB', [-1.2, 22.4, 4.2], [1.2, 26.2, 5.8], 'hr', rot=[-12, 0, 0], pivot=[0, 26.0, 4.6]),
          Box('tail_tie', 'hairB', [-1.4, 25.6, 4.0], [1.4, 26.6, 5.4], 'rd'),
          Box('cap', 'head', [-3.2, 29.6, -3.6], [3.2, 32.8, 2.6], 'rd'),
          Box('cap_band', 'head', [-3.3, 29.6, -3.7], [3.3, 30.4, 2.7], 'gd'),
          Box('cap_top', 'head', [-3.0, 32.6, -3.4], [3.0, 33.0, 2.4], 'rd'),
          Box('cap_badge', 'head', [-0.9, 30.6, -3.95], [0.9, 32.2, -3.6], 'gd'),
          Box('chin_strap_l', 'head', [3.95, 22.6, -1.4], [4.45, 29.8, -0.6], 'gd')]
    # 右手の案内の杖（受け口 prop_r。先が前へ曲がり、角灯を吊る）
    cx = (PV['foreR'][0] + rx) / 2 - 0.6
    top = ry + 17.0
    b += [Box('staff', 'prop_r', [cx - 0.5, ry - 9.0, rz - 0.5], [cx + 0.5, top, rz + 0.5], 'wd'),
          Box('staff_foot', 'prop_r', [cx - 0.7, ry - 9.6, rz - 0.7], [cx + 0.7, ry - 8.6, rz + 0.7], 'gd'),
          seg('crook0', 'prop_r', [cx, top - 0.4, rz], [cx, top + 1.8, rz - 2.0], 1.0, 1.0, 'wd'),
          seg('crook1', 'prop_r', [cx, top + 1.6, rz - 1.8], [cx, top + 1.0, rz - 4.2], 1.0, 1.0, 'wd'),
          Box('chain', 'prop_r', [cx - 0.2, top - 1.6, rz - 4.2], [cx + 0.2, top + 0.8, rz - 3.8], 'ir'),
          Box('lamp_cap', 'prop_r', [cx - 1.6, top - 2.2, rz - 5.6], [cx + 1.6, top - 1.4, rz - 2.4], 'gd'),
          Box('lamp', 'prop_r', [cx - 1.3, top - 5.4, rz - 5.3], [cx + 1.3, top - 2.2, rz - 2.7], 'fl'),
          Box('lamp_base', 'prop_r', [cx - 1.6, top - 6.0, rz - 5.6], [cx + 1.6, top - 5.2, rz - 2.4], 'gd')]
    lamp = b[-2]
    for f in ('north', 'south', 'east', 'west'):
        draw(lamp, f, lambda x, y, w, h: 'G' if x in (0, w - 1) else '.', P)
    return pair(b, ('boot_cuff_l', 'hair_side_l', 'chin_strap_l'))


if __name__ == '__main__':
    run(NAME, model(), MATS)
