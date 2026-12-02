# -*- coding: utf-8 -*-
"""渡し守（npc_guest_island_ferryman）の箱の模型（12/02、手順 1 のラフ。組 npc08）。
  python -I tools/models/mob/npc_guest_island_ferryman_final.py <出力フォルダ>
はじまりの島の船着き場で、島の道を済ませた人だけを鐘の都へ漕ぐ老いた渡し守（doc 40・IslandTrail。「漕いでいるのが誰か、は聞かないでくれ」）。前は -Z。
形: 深い頭巾（顔は奥に引っ込み、上が影）と、背へ垂れる頭巾の尾 / 胸まで届く白い長い髭 / 苔色の長い外套に、裾の擦り切れた暗い肩掛け /
腰にしめ縄のような撚った縄の帯 / 右手に刃を上にした櫂、首に祠の紙垂（「祠の匂いがする」）、刃に朱の輪。
色: 苔の暗い緑灰 / 白い髭 / 古い灰の木 / 藁の縄 / 紙垂の白と朱。光る所はない（謎は頭巾の影で出す）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, seg  # noqa: E402
from ferry_kit import pivots, pair, mat, fill, grid, forearm, save  # noqa: E402

NAME = 'npc_guest_island_ferryman'
PV = pivots(NAME)

MATS = {
    'sk': mat('#4e3426', '#d2a684', noise=0.3),
    'ck': mat('#162019', '#5c7262', 'cloth', 0.3),
    'cp': mat('#101412', '#3e4a42', 'cloth', 0.3),
    'bd': mat('#8e8a80', '#f4f2ea', 'hair', 0.3),
    'rp': mat('#5a4420', '#dcc480', 'plain', 0.3),
    'oa': mat('#2e2a26', '#aca494', 'wood', 0.4),
    'bt': mat('#100c0a', '#4e3c2c', 'leather', 0.6),
    'sd': {'ramp': ['#ffffff'] * 8, 'pat': 'clear'},
}

P = {
    'D': '#121614', 'd': '#5e4232', 's': '#b88a6a', 'n': '#a07454', 'N': '#7e5440', 'W': '#ece8de', 'h': '#a8a49a',
    'e': '#0e0e0e', 'E': '#c8dada', 'w': '#f6f4ec', 'r': '#b4402a', 'R': '#7a2618', 'k': '#3e4a42', 'y': '#ece0a8',
    'Y': '#8c7a3a', 'p': '#7a8c6e', 'q': '#262c26',
}

FACE = [
    'DDDDDDDDDDDDDDDD',
    'DDDDDDDDDDDDDDDD',
    'DDDDDDDDDDDDDDDD',
    'dddddddddddddddd',
    'ssWWWWWssWWWWWss',
    'sssseEssssEessss',
    'sssdddsnnsdddsss',
    'ssssssNnnNssssss',
    'sssWWWWWWWWWWsss',
    'ssWWWWWWWWWWWWss',
    'sWWWWWhhhhWWWWWs',
    'WWWWWWWWWWWWWWWW',
    'WhWWWhWWWWhWWWhW',
    'WWWhWWWWhWWWhWWW',
    'WhWWWWhWWWWhWWWW',
    'WWWhWWWWWhWWWhWW',
]


def strands(w, h):
    return grid(w, h, lambda x, y: 'h' if (x * 3 + y // 2) % 5 == 0 else '.')


def patch(x, y, x0, y0, w=6, h=6):
    """継ぎ当て: 明るい四角に縫い目の点"""
    if not (x0 <= x < x0 + w and y0 <= y < y0 + h):
        return '.'
    if x in (x0, x0 + w - 1) or y in (y0, y0 + h - 1):
        return 'q' if (x + y) % 2 == 0 else 'p'
    return 'p'


def head():
    hd = Box('head', 'head', [-4, 21.6, -4], [4, 29.6, 4], 'sk')
    fill(hd, 'north', FACE, P)
    b = [hd]
    # 深い頭巾: 上・両脇・後ろの殻と、前へ張り出す暗い口の縁
    b += [Box('hood_top', 'head', [-4.8, 29.5, -4.6], [4.8, 30.9, 4.8], 'ck'),
          Box('hood_back', 'head', [-4.0, 21.0, 3.9], [4.0, 29.6, 4.8], 'ck'),
          Box('hood_peak', 'head', [-2.8, 30.6, -2.0], [2.8, 31.8, 4.6], 'ck'),
          Box('hood_rim_top', 'head', [-4.9, 28.4, -5.4], [4.9, 30.4, -4.3], 'cp')]
    b += pair(Box('hood_side_l', 'head', [3.95, 21.0, -4.6], [4.8, 29.6, 4.8], 'ck'))
    b += pair(Box('hood_rim_l', 'head', [3.6, 20.8, -5.4], [4.9, 28.6, -4.3], 'cp'))
    # 背へ垂れる頭巾の尾（hairB で揺れる）
    b += [Box('hood_tail', 'hairB', [-3.0, 21.0, 4.4], [3.0, 28.4, 5.6], 'cp'),
          Box('hood_tail2', 'hairB', [-1.8, 17.6, 4.6], [1.8, 21.4, 5.5], 'cp'),
          Box('hood_tail3', 'hairB', [-0.8, 15.8, 4.7], [0.8, 17.8, 5.4], 'cp')]
    # 長い白い髭（三段に細る）
    for name, frm, to in (('beard0', [-3.2, 19.4, -4.7], [3.2, 22.0, -3.6]),
                          ('beard1', [-2.4, 16.6, -4.5], [2.4, 19.8, -3.5]),
                          ('beard2', [-1.3, 14.6, -4.3], [1.3, 17.0, -3.4])):
        bx = Box(name, 'head', frm, to, 'bd')
        w = round((to[0] - frm[0]) * 2)
        h = round((to[1] - frm[1]) * 2)
        fill(bx, 'north', strands(w, h), P)
        b.append(bx)
    return b


def body():
    b = []
    # 外套の胴と、裾の擦り切れた暗い肩掛け・留め具
    b.append(Box('torso', 'body', [-4.2, 11.8, -2.6], [4.2, 21.6, 2.6], 'ck'))
    cape = Box('capelet', 'body', [-5.0, 16.6, -3.0], [5.0, 21.9, 3.0], 'cp')

    def tatter(w):
        return grid(w, 11, lambda x, y: ('k' if y >= 8 and (x * 7) % 5 < 2 + (y - 8) else '.'))
    fill(cape, 'north', tatter(20), P)
    fill(cape, 'south', tatter(20), P)
    fill(cape, 'east', tatter(12), P)
    fill(cape, 'west', tatter(12), P)
    b.append(cape)
    b.append(Box('clasp', 'body', [-1.0, 19.8, -3.4], [1.0, 21.4, -2.9], 'oa'))
    # 撚った縄の帯（斜めの縞）と、前の結び目・垂れ
    belt = Box('belt', 'body', [-4.45, 12.6, -2.85], [4.45, 14.0, 2.85], 'rp')
    twist = lambda x, y: 'Y' if (x + y) % 3 == 0 else '.'
    for f in ('north', 'south'):
        fill(belt, f, grid(18, 3, twist), P)
    for f in ('east', 'west'):
        fill(belt, f, grid(11, 3, twist), P)
    b.append(belt)
    b += [Box('belt_knot', 'body', [-2.2, 12.2, -3.3], [-0.4, 14.4, -2.7], 'rp'),
          Box('belt_tail', 'body', [-1.9, 9.4, -3.2], [-1.0, 12.4, -2.8], 'rp'),
          Box('belt_knot_b', 'body', [0.4, 12.2, 2.7], [2.2, 14.4, 3.3], 'rp')]
    # 長い外套の裾（hem で揺れる）: 前の合わせの暗い線と、擦り切れた下の縁
    skirt = Box('skirt', 'hem', [-4.6, 4.4, -2.9], [4.6, 12.2, 3.0], 'ck')
    fill(skirt, 'north', grid(18, 16, lambda x, y: 'k' if x in (8, 9) else patch(x, y, 2, 6)), P)
    fill(skirt, 'south', grid(18, 16, lambda x, y: patch(x, y, 10, 3)), P)
    flare = Box('skirt_lo', 'hem', [-5.0, 1.0, -3.3], [5.0, 4.8, 3.4], 'ck')

    def ragged(w, split):
        return grid(w, 8, lambda x, y: ('D' if y >= 6 and (x * 5) % 7 < 3 + (y - 6) * 2 else ('k' if split and x in (w // 2 - 1, w // 2) else '.')))
    fill(flare, 'north', ragged(20, True), P)
    fill(flare, 'south', ragged(20, False), P)
    fill(flare, 'east', ragged(13, False), P)
    fill(flare, 'west', ragged(13, False), P)
    b += [skirt, flare]
    # 靴先だけ裾から出る
    b += pair(Box('boot_l', 'legL', [0.4, 0.0, -3.9], [3.5, 1.6, 1.2], 'bt'))
    # 袖（外套の広い袖）・前腕（袖のまま）・老いた手
    for side, sgn in (('l', 1), ('r', -1)):
        arm = 'armL' if sgn > 0 else 'armR'
        fore = 'foreL' if sgn > 0 else 'foreR'
        prop = PV['prop_l'] if sgn > 0 else PV['prop_r']
        x0, x1 = sorted((sgn * 4.0, sgn * 7.4))
        b.append(Box(f'sleeve_{side}', arm, [x0, 15.4, -2.3], [x1, 21.6, 2.3], 'ck'))
        b.append(forearm(f'fore_{side}', fore, PV[fore], prop, 3.0, 'ck', over=1.4))
        px, py, pz = prop
        b.append(Box(f'hand_{side}', fore, [px - 1.3, py - 1.2, pz - 1.2], [px + 1.3, py + 1.2, pz + 1.2], 'sk'))
    # 右手の櫂: 少し外へ傾けて頭巾を避け、刃を上に。刃の両面に朱の輪、首に紙垂
    px, py, pz = PV['prop_r']
    dx = -0.12
    at = lambda y: [px + dx * (y - py), y, pz]
    b.append(seg('oar_shaft', 'prop_r', at(1.0), at(27.5), 1.2, 1.2, 'oa'))
    b.append(seg('oar_grip', 'prop_r', at(0.0), at(2.2), 1.8, 1.8, 'oa'))
    blade = seg('oar_blade', 'prop_r', at(26.0), at(35.0), 3.2, 0.8, 'oa')
    ring = grid(18, 6, lambda x, y: 'r' if ((x - 8.5) ** 2 / 9 + (y - 2.5) ** 2 / 4 > 1.1 and (x - 8.5) ** 2 / 25 + (y - 2.5) ** 2 / 9 < 1.0) else '.')
    fill(blade, 'north', ring, P)
    fill(blade, 'south', ring, P)
    b.append(blade)
    b.append(seg('oar_tip', 'prop_r', at(34.8), at(36.0), 2.0, 0.6, 'oa'))
    b.append(seg('oar_tie', 'prop_r', at(24.2), at(25.4), 1.6, 1.6, 'rp'))
    shide = ['www.', 'www.', '.www', '.www', 'www.', 'www.', '.www', '.www', 'www.', 'www.']
    for side, sgn in (('l', 1), ('r', -1)):
        cx = at(24.8)[0] + sgn * 1.4
        s = Box(f'shide_{side}', 'prop_r', [cx - 0.7, 19.8, pz - 0.05], [cx + 0.7, 24.8, pz + 0.05], 'sd')
        art = shide if sgn > 0 else [ln[::-1] for ln in shide]
        fill(s, 'north', art, P)
        fill(s, 'south', [ln[::-1] for ln in art], P)
        b.append(s)
    return b


def model():
    return head() + body()


if __name__ == '__main__':
    print(save(NAME, model(), MATS, sys.argv[1]))
