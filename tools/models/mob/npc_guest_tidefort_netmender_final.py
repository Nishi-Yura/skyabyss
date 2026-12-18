# -*- coding: utf-8 -*-
"""網繕いのフサ（npc_guest_tidefort_netmender）の箱の模型（12/02、手順 1 のラフ。組 npc12）。
  python -I tools/models/mob/npc_guest_tidefort_netmender_final.py <出力フォルダ>
潮垣の砦の集落の中年の女。空の鯨を追う船に乗った亭主を待ち、亭主の網を繕い終えるまで動かないと決めている。
形: 白の混じる黒髪をうなじで大きな丸髷にし、木の網針を簪のように横へ挿す（hairB）/ 穏やかな目尻の皺の顔 /
藍の絣の半纏を腿まで（打ち合わせの白い襟）・朱の襷が背で X に交わる・錆色の帯 / 縞のもんぺと草鞋 /
左手から膝まで垂れる繕いかけの網（透ける板、裾にコルクの浮き）と、右肩に畳んで掛けた網 / 右手に木の網針。
色: 藍と白の絣・朱の襷・錆色の帯・麻色の網と橙の浮き。光る所はない。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box  # noqa: E402
from ash_kit import draw  # noqa: E402
from npc_ember_kit import M, arm, legs, face_box, pair, pivots, run  # noqa: E402

NAME = 'npc_guest_tidefort_netmender'
PV = pivots(NAME)

MATS = {
    'ai': M('#101830', '#46609c', 'cloth', 0.3),
    'mp': M('#141c2a', '#5a6a80', 'cloth', 0.3),
    'wc': M('#8a8a84', '#f2efe4', 'plain', 0.2),
    'ob': M('#3a1608', '#b4602c', 'cloth', 0.3),
    'tk': M('#5a0c08', '#e0443a', 'plain', 0.2),
    'sk': M('#5e3826', '#d8a07c', 'plain', 0.2),
    'hr': M('#0c0c10', '#4a4a54', 'hair', 0.3),
    'st': M('#5a4418', '#d8c080', 'wood', 0.3),
    'wd': M('#3a2410', '#b08050', 'wood', 0.3),
    'nt': M('#4a3e28', '#c8b48a', 'plain', 0.2),
    'ck': M('#6a2a08', '#f0a050', 'plain', 0.2),
    'net': {'ramp': ['#3a3020'] * 8, 'pat': 'clear'},
}
P = {
    'h': '#1a1a22', 'H': '#8a8a94', 's': '#d8a07c', 'd': '#a8704e', 'e': '#1a1418', 'E': '#f0ece4',
    'l': '#2a2024', 'm': '#9a4438', 'r': '#e08870', 'w': '#f2efe4', 'i': '#2a3a6c', 'I': '#8aa0d0',
    'n': '#8a7650', 'N': '#d8c49a', 'c': '#f0a050', 't': '#e0443a',
}

FACE = [
    'hhhhhhhHhhhhhhhh',
    'hhhhhhhHhhhhhhhh',
    'hhhhhhhsshhhhhhh',
    'hhhhhhsssshhhhhh',
    'hhssssssssssssHh',
    'hsslllssssllllsh',
    'hssEesssssseEssh',
    'hsdEessddsseEdsh',
    'hssssssddssssssh',
    'hssrrssddssrrssh',
    'hssssssssssssssh',
    'hssdssmmmmssdssh',
    'hssssssssssssssh',
    'hssssssssssssssh',
    'ssssssssssssssss',
    'ssssssssssssssss',
]


def kasuri(x, y, w, h):
    """藍の絣（白い短い掠れの点を互い違いに）"""
    if (y % 4 == 1 and x % 6 in (1, 2)) or (y % 4 == 3 and x % 6 in (4, 5)):
        return 'I'
    return '.'


def jacket_front(x, y, w, h):
    # 打ち合わせ: 両肩の白い襟が胸の中ほどで V に合う（左前が上）
    c = x - w / 2 + 0.5
    if y < 11:
        if abs(c - (-4.6 + y * 0.5)) < 1.0 or abs(c - (4.6 - y * 0.5)) < 1.0:
            return 'w'
        if -4.6 + y * 0.5 < c < 4.6 - y * 0.5 and y < 9:
            return 's'
    return kasuri(x, y, w, h)


def model():
    hx, hy, hz = PV['prop_l']
    rx, ry, rz = PV['prop_r']
    b = legs('mp', 'st', boot_top=1.4)
    for x in b:
        if x.mat == 'mp':
            draw(x, 'north', lambda x_, y, w, h: 'i' if x_ % 3 == 0 else '.', P)
            draw(x, 'south', lambda x_, y, w, h: 'i' if x_ % 3 == 0 else '.', P)
    b += [Box('tie_l', 'legL', [-0.2, 1.4, -2.2], [4.1, 2.4, 2.1], 'wc')]
    # 半纏: 胴（打ち合わせの襟）・腿までの裾・帯
    torso = Box('torso', 'body', [-4.3, 11.6, -2.2], [4.3, 21.7, 2.2], 'ai')
    draw(torso, 'north', jacket_front, P)
    for f in ('east', 'west'):
        draw(torso, f, kasuri, P)
    # 背: 朱の襷が X に交わる
    draw(torso, 'south', lambda x, y, w, h: 't' if abs((x - w / 2 + 0.5) * h / w - (y - h / 2 + 0.5)) < 1.6
         or abs((x - w / 2 + 0.5) * h / w + (y - h / 2 + 0.5)) < 1.6 else kasuri(x, y, w, h), P)
    skirt = Box('skirt', 'hem', [-4.6, 7.4, -2.5], [4.6, 12.2, 2.5], 'ai')
    for f in ('south', 'east', 'west'):
        draw(skirt, f, kasuri, P)
    draw(skirt, 'north', lambda x, y, w, h: 'w' if x - w // 2 in (2, 3) else kasuri(x, y, w, h), P)
    b += [torso, skirt,
          Box('obi', 'body', [-4.6, 11.8, -2.5], [4.6, 14.4, 2.5], 'ob'),
          Box('obi_cord', 'body', [-4.7, 12.8, -2.6], [4.7, 13.4, 2.6], 'tk'),
          Box('obi_knot', 'body', [-1.6, 12.0, 2.4], [1.6, 14.6, 3.4], 'ob')]
    # 襷: 肩の上を渡る朱の紐（前は肩の端だけ見える）
    b.append(Box('tasuki_l', 'body', [2.2, 21.5, -2.4], [3.4, 22.0, 2.4], 'tk'))
    # 腕: 袖を襷でたくし上げ、肘から先は素の腕
    b += arm(PV, 'L', 'ai', 'sk', w=3.0, fore_mat='sk')
    b += arm(PV, 'R', 'ai', 'sk', w=3.0, fore_mat='sk')
    # 頭: 顔・髪・丸髷と網針の簪
    b.append(face_box(FACE, P))
    b += [Box('hair_top', 'head', [-4.3, 27.6, -4.3], [4.3, 29.9, 4.3], 'hr'),
          Box('hair_back', 'head', [-4.3, 22.8, 3.7], [4.3, 29.0, 4.4], 'hr'),
          Box('hair_side_l', 'head', [3.7, 23.6, -2.6], [4.4, 28.6, 4.3], 'hr'),
          Box('bun', 'hairB', [-2.6, 23.4, 4.0], [2.6, 28.2, 7.2], 'hr'),
          Box('bun_tie', 'hairB', [-1.8, 26.6, 3.9], [1.8, 27.4, 6.6], 'tk'),
          Box('needle', 'hairB', [-4.6, 26.0, 5.2], [4.6, 26.7, 5.9], 'wd'),
          Box('needle_eye_l', 'hairB', [3.6, 25.8, 5.0], [4.8, 26.9, 6.1], 'wd')]
    draw(b[-7], 'up', lambda x, y, w, h: 'H' if x == w // 2 else '.', P)
    # 左手から垂れる網（透ける板を前後 2 枚少しずらして厚みを見せる）と裾の浮き
    nx = hx + 0.8
    mesh = lambda x, y, w, h: 'N' if y == 0 else (' ' if 7 <= y <= 9 and 3 <= x <= 6 and (x + y) % 4 else ('n' if (x + y) % 4 == 0 or (x - y) % 4 == 0 else ' '))
    for i, dz in enumerate((0.0,)):
        nb = Box(f'net{i}', 'prop_l', [nx - 3.4, hy - 9.0, hz + dz - 0.05], [nx + 1.8, hy + 0.0, hz + dz + 0.05], 'net', rim=False)
        draw(nb, 'north', mesh, P)
        draw(nb, 'south', mesh, P)
        b.append(nb)
    b += [Box('net_top', 'prop_l', [nx - 2.6, hy - 0.6, hz - 0.8], [nx + 1.8, hy + 0.6, hz + 0.8], 'nt'),
          Box('net_cord_a', 'prop_l', [nx - 3.5, hy - 9.0, hz - 0.3], [nx - 3.2, hy, hz + 0.3], 'nt'),
          Box('net_cord_b', 'prop_l', [nx + 1.6, hy - 9.0, hz - 0.3], [nx + 1.9, hy, hz + 0.3], 'nt'),
          Box('float0', 'prop_l', [nx - 3.4, hy - 9.6, hz - 0.7], [nx - 2.2, hy - 8.4, hz + 0.7], 'ck'),
          Box('float1', 'prop_l', [nx + 0.4, hy - 9.6, hz - 0.7], [nx + 1.6, hy - 8.4, hz + 0.7], 'ck')]
    # 右肩に畳んで掛けた網（前と後ろへ垂れる）
    fold = lambda x, y, w, h: 'n' if (x + y) % 3 == 0 else ('N' if (x - y) % 3 == 0 else '.')
    sh = [Box('fold_top', 'body', [-4.6, 21.3, -2.7], [-1.8, 22.6, 2.7], 'nt'),
          Box('fold_front', 'body', [-4.4, 16.4, -2.9], [-2.0, 21.6, -2.2], 'nt'),
          Box('fold_back', 'body', [-4.4, 15.0, 2.2], [-2.0, 21.6, 2.9], 'nt'),
          Box('fold_float', 'body', [-3.8, 15.6, -3.3], [-2.6, 16.8, -2.6], 'ck'),
          Box('fold_float_b', 'body', [-3.8, 14.2, 2.6], [-2.6, 15.4, 3.3], 'ck')]
    for x in sh[:3]:
        for f in ('north', 'south', 'east', 'west', 'up'):
            draw(x, f, fold, P)
    b += sh
    # 右手の木の網針（平たい板、先が尖り、糸が巻いてある）
    cx = (PV['foreR'][0] + rx) / 2 - 0.6
    b += [Box('shuttle', 'prop_r', [cx - 0.3, ry - 3.6, rz - 2.6], [cx + 0.3, ry - 0.4, rz - 1.2], 'wd'),
          Box('shuttle_tip', 'prop_r', [cx - 0.25, ry - 0.6, rz - 2.3], [cx + 0.25, ry + 0.8, rz - 1.5], 'wd'),
          Box('shuttle_twine', 'prop_r', [cx - 0.45, ry - 3.0, rz - 2.5], [cx + 0.45, ry - 1.6, rz - 1.3], 'nt')]
    return pair(b, ('tie_l', 'tasuki_l', 'hair_side_l', 'needle_eye_l'))


if __name__ == '__main__':
    run(NAME, model(), MATS)
