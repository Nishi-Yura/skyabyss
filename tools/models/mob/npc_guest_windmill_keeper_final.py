# -*- coding: utf-8 -*-
"""風車番のカザミ（npc_guest_windmill_keeper）の箱の模型（12/02、手順 1 のラフ。組 npc13）。
  python -I tools/models/mob/npc_guest_windmill_keeper_final.py <出力フォルダ>
雷翼の地の風車の里の風車番。雷で焦げた羽を建て直し、軸に銅の糸を巻く（台詞 guest_windmill_keeper・クエスト hamlet_windmill_keeper）。
形: がっしりした肩 / 鳥打帽に真鍮の風よけ眼鏡、もみあげと無精髭 / 生成りのシャツの袖をまくり、苔色の胴着と短い粉よけの前掛け /
背に風車の羽（長い桁に格子の帆）を斜めに負い、左肩の上へ大きく張り出す / 右手に銅の糸の糸巻き、左手に大きなスパナ。
色: 苔色・生成り・銅。光る所はない。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box  # noqa: E402
from npc13_kit import M, arm, legs, head, run, pivots, draw, rod3, seg, sym, mir  # noqa: E402

NAME = 'npc_guest_windmill_keeper'
PV = pivots(NAME)

MATS = {
    've': M('#1a2410', '#7a9050', 'cloth'),
    'sh': M('#5a5446', '#eae2cc', 'cloth', 0.3),
    'cp': M('#22200e', '#7a7448', 'cloth'),
    'ap': M('#6a6452', '#f4efe2', 'cloth', 0.3),
    'nk': M('#3e140a', '#d0663a', 'cloth'),
    'pn': M('#1e1a16', '#6a5e52', 'cloth'),
    'bt': M('#100a06', '#4e3826', 'leather', 0.5),
    'lt': M('#1e120a', '#7a5434', 'leather', 0.5),
    'sk': M('#6a4030', '#dca484', 'plain', 0.2),
    'cu': M('#4a1e0c', '#f0a060', 'metal', 0.5),
    'br': M('#4a2e0c', '#f0cc7a', 'metal', 0.4),
    'gl': M('#0e1a22', '#6aa0b8', 'metal', 0.3),
    'wd': M('#2a1a0e', '#a07444', 'wood', 0.5),
    'sv': M('#6a6250', '#ece4ca', 'cloth', 0.3),
    'ir': M('#1e2228', '#a8b0bc', 'metal', 0.4),
}

P = {'h': '#3a2416', 's': '#d49a7a', 'b': '#2a1810', 'k': '#1a1010', 'K': '#4a5a3a', 'w': '#f4f0e8',
     'l': '#a86a50', 'd': '#b07a5c', 'g': '#a87a64', 'm': '#6a2a22'}

FACE = sym([
    'hhhhhhhh',
    'hhhhhhhh',
    'hhhhhhhh',
    'hhhhhhhh',
    'hhhhhhhh',
    'hsbbbbss',
    'hsssssss',
    'hskkkkss',
    'hskwKkss',
    'hsslssss',
    'hhsssssd',
    'hhssssdd',
    'hhgsssss',
    'hhggsmmm',
    'hhgggggg',
    'hggggggg',
])


def model():
    b = legs('pn', 'bt', boot_top=4.2, boot_wide=0.2)
    b += [Box('boot_cuff_l', 'legL', [-0.4, 3.6, -2.7], [4.4, 4.6, 2.4], 'lt'),
          Box('knee_l', 'legL', [0.3, 6.2, -2.2], [3.7, 8.4, -1.8], 'lt')]
    # 胴: シャツの上に苔色の胴着（前が開いて生成りが縦に見える）・帯・短い前掛け
    torso = Box('torso', 'body', [-4.6, 11.6, -2.3], [4.6, 21.8, 2.3], 've')
    draw(torso, 'north', lambda x, y, w, h: 's' if abs(2 * x - w + 1) <= 3 else ('e' if abs(2 * x - w + 1) == 5 else '.'),
         {'s': '#e2d8bc', 'e': '#3a4a22'})
    b += [torso,
          Box('button_l', 'body', [1.6, 15.4, -2.6], [2.4, 16.2, -2.2], 'br'),
          Box('button2_l', 'body', [1.6, 18.0, -2.6], [2.4, 18.8, -2.2], 'br'),
          Box('belt', 'body', [-4.8, 12.2, -2.6], [4.8, 13.6, 2.6], 'lt'),
          Box('buckle', 'body', [-1.0, 12.1, -2.9], [1.0, 13.7, -2.5], 'cu'),
          Box('neck', 'body', [-4.4, 20.2, -2.8], [4.4, 22.2, 2.8], 'nk'),
          Box('neck_knot', 'body', [-1.4, 17.8, -3.2], [1.4, 20.4, -2.6], 'nk')]
    apron = Box('apron', 'hem', [-3.6, 8.2, -3.3], [3.6, 12.2, -2.8], 'ap')
    draw(apron, 'north', lambda x, y, w, h: 'd' if (x * 5 + y * 7) % 13 == 0 else ('r' if y == 1 else '.'),
         {'d': '#c8bea4', 'r': '#b06a3a'})
    b += [apron, Box('coat_hem', 'hem', [-4.7, 10.0, -2.6], [4.7, 12.2, 2.6], 've')]
    # 腕: まくったシャツ（上腕は生成り・前腕は肌）
    b += arm(PV, 'L', 'sh', 'sh', 'sk', w=3.4, ux=6.0, fore_mat='sk', cuff_len=0.1)
    b += arm(PV, 'R', 'sh', 'sh', 'sk', w=3.4, ux=-6.1, fore_mat='sk', cuff_len=0.1)
    b += [Box('roll_l', 'armL', [4.1, 15.0, -2.0], [7.9, 16.6, 1.8], 'sh')]
    # 右手: 銅の糸の糸巻き（横向きの軸、木の鍔）と垂れた糸
    rx, ry, rz = PV['prop_r']
    b += [Box('coil', 'prop_r', [rx - 1.7, ry - 2.6, rz - 3.6], [rx + 1.7, ry + 0.4, rz - 0.6], 'cu'),
          Box('flange_a', 'prop_r', [rx - 2.3, ry - 3.0, rz - 4.0], [rx - 1.6, ry + 0.8, rz - 0.2], 'wd'),
          Box('flange_b', 'prop_r', [rx + 1.6, ry - 3.0, rz - 4.0], [rx + 2.3, ry + 0.8, rz - 0.2], 'wd'),
          rod3('wire', 'prop_r', (rx + 0.4, ry - 2.4, rz - 3.4), (rx + 1.0, ry - 6.4, rz - 3.0), 0.4, 0.4, 'cu')]
    coil = b[-4]
    for f in ('north', 'south', 'up', 'down'):
        draw(coil, f, lambda x, y, w, h: 'a' if x % 2 == 0 else '.', {'a': '#8a3e18'})
    # 左手: 大きなスパナ（下へ）
    lx, ly, lz = PV['prop_l']
    b += [rod3('wrench', 'prop_l', (lx + 0.2, ly + 0.8, lz), (lx + 0.2, ly - 6.4, lz - 0.6), 1.2, 0.6, 'ir'),
          Box('wrench_jaw', 'prop_l', [lx - 0.5, ly - 8.0, lz - 2.2], [lx + 0.9, ly - 6.2, lz + 1.0], 'ir'),
          Box('wrench_gap', 'prop_l', [lx - 0.6, ly - 8.1, lz - 1.0], [lx + 1.0, ly - 7.0, lz - 0.2], 'pn')]
    # 背の風車の羽: 右の腰から左の肩の上へ斜めの長い桁、外側に格子の帆
    a, e = (-4.6, 7.0, 6.2), (8.6, 30.0, 6.2)
    b.append(seg('spar', 'prop_back', a, e, 1.4, 1.4, 'wd'))
    d = [(e[i] - a[i]) for i in range(2)]
    ln = (d[0] ** 2 + d[1] ** 2) ** 0.5
    ux, uy = d[0] / ln, d[1] / ln
    nx, ny = uy, -ux  # 桁から外（+X・下）へ
    p0 = (a[0] + ux * ln * 0.38 + nx * 3.4, a[1] + uy * ln * 0.38 + ny * 3.4, 6.2)
    p1 = (a[0] + ux * ln * 1.0 + nx * 3.4, a[1] + uy * ln * 1.0 + ny * 3.4, 6.2)
    sail = seg('sail', 'prop_back', p0, p1, 5.6, 0.5, 'sv')
    for f in ('north', 'south'):
        draw(sail, f, lambda x, y, w, h: 'g' if (x % 6 == 0 or y in (0, h - 1) or y == h // 2) else ('c' if x % 12 == 3 and y > h // 2 else '.'),
             {'g': '#6a4a2a', 'c': '#3a2a1e'})
    b.append(sail)
    for k, t in enumerate((0.42, 0.7, 0.98)):
        q0 = (a[0] + ux * ln * t, a[1] + uy * ln * t, 6.2)
        q1 = (q0[0] + nx * 6.2, q0[1] + ny * 6.2, 6.2)
        b.append(seg(f'rib{k}', 'prop_back', q0, q1, 0.8, 1.0, 'wd'))
    b += [Box('strap_l', 'body', [1.8, 13.0, -2.7], [2.8, 22.0, 2.7], 'lt'),
          seg('spar_tie', 'prop_back', (-1.2, 12.6, 4.2), (-0.4, 13.8, 4.2), 2.4, 4.4, 'lt')]
    # 頭: 顔・鳥打帽（前のつば）・真鍮の風よけ眼鏡・もみあげ・後ろ髪
    b.append(head(FACE, P))
    b += [Box('cap', 'head', [-4.5, 27.4, -4.4], [4.5, 30.0, 4.5], 'cp'),
          Box('cap_top', 'head', [-4.3, 29.8, -5.0], [4.3, 30.8, 3.8], 'cp'),
          Box('brim', 'head', [-4.3, 27.2, -6.6], [4.3, 27.9, -4.2], 'cp'),
          Box('goggle_band', 'head', [-4.6, 28.4, -4.6], [4.6, 29.2, 4.6], 'lt'),
          Box('goggle_l', 'head', [0.6, 28.0, -5.2], [3.4, 29.8, -4.4], 'br'),
          Box('lens_l', 'head', [1.1, 28.4, -5.4], [2.9, 29.4, -5.0], 'gl'),
          Box('burn_l', 'head', [3.7, 22.6, -3.0], [4.4, 27.6, -0.6], 'pn'),
          Box('hair_back', 'head', [-4.3, 23.2, 3.7], [4.3, 27.6, 4.4], 'pn')]
    out = list(b)
    for x in b:
        if x.name in ('boot_cuff_l', 'knee_l', 'button_l', 'button2_l', 'roll_l', 'strap_l', 'goggle_l', 'lens_l', 'burn_l'):
            out.append(mir(x))
    return out


if __name__ == '__main__':
    run(NAME, model(), MATS)
