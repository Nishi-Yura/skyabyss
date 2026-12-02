# -*- coding: utf-8 -*-
"""鐘打ちのハル（npc_guest_whale_lookout）の箱の模型（12/02、手順 1 のラフ。組 npc13）。
  python -I tools/models/mob/npc_guest_whale_lookout_final.py <出力フォルダ>
岩鯨の町の鐘打ちの少年。岩鯨が見えたら鐘を鳴らす。見張りのイサナに憧れている（台詞 guest_whale_lookout・クエスト whale_watch）。
形: 毛糸の帽子（耳当てと大きな玉）/ 空色の綿入れの上着、短い裾 / 半ズボンに縞の長靴下 /
背に木の枠で負う真鍮の鐘（枠の柱が頭の両脇に立つ）/ 左手で布を巻いた撞木を振り上げ、右手におやつの包み。
色: 空色・生成り・真鍮・茜の差し色。光る所はない。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box  # noqa: E402
from npc13_kit import M, arm, legs, head, run, pivots, draw, rod3, sym, mir  # noqa: E402

NAME = 'npc_guest_whale_lookout'
PV = pivots(NAME)

MATS = {
    'jk': M('#12304c', '#78b4d8', 'cloth'),
    'cp': M('#5a5242', '#f0e8d2', 'cloth', 0.3),
    'rd': M('#3e0e0c', '#d0543e', 'cloth'),
    'pn': M('#24160c', '#7a5636', 'cloth'),
    'so': M('#5a5242', '#ece2c8', 'cloth', 0.3),
    'bt': M('#100a06', '#4e3826', 'leather', 0.5),
    'lt': M('#1e120a', '#7a5434', 'leather', 0.5),
    'sk': M('#6a4030', '#e8b494', 'plain', 0.2),
    'br': M('#4a2e0c', '#f2d07a', 'metal', 0.4),
    'wd': M('#2a1a0e', '#a07444', 'wood', 0.5),
}

P = {'h': '#5a3218', 's': '#e2ae8c', 'b': '#5a3218', 'k': '#1a1010', 'K': '#3a6a8a', 'w': '#f8f4ec',
     'f': '#c07a5a', 'd': '#c08868', 'm': '#7a2e28', 'r': '#e08a7a'}

FACE = sym([
    'hhhhhhhh',
    'hhhhhhhh',
    'hhhhhhhh',
    'hhhhhhhh',
    'hhhshhhs',
    'hsssssss',
    'hssbbsss',
    'hskkkkss',
    'hskwKKss',
    'hskKKKss',
    'hrfsfssd',
    'hsssssss',
    'hssssmmm',
    'hsssssmm',
    'ssssssss',
    'ssssssss',
])


def model():
    b = legs('pn', 'bt', boot_top=2.8)
    b += [Box('sock_l', 'legL', [-0.15, 2.6, -2.15], [4.05, 7.6, 2.05], 'so'),
          Box('short_l', 'legL', [-0.25, 7.4, -2.25], [4.15, 11.9, 2.25], 'pn')]
    for x in b[-2:-1]:
        for f in ('north', 'south', 'east', 'west'):
            draw(x, f, lambda x_, y, w, h: 'r' if y % 4 == 1 else '.', {'r': '#c04a36'})
    # 綿入れの上着: 胴・前の合わせ（真鍮の留め 3 つ）・帯・短い裾
    torso = Box('torso', 'body', [-4.4, 11.6, -2.4], [4.4, 21.8, 2.4], 'jk')
    draw(torso, 'north', lambda x, y, w, h: 'q' if y % 5 == 4 else ('e' if x in (w // 2 - 1, w // 2) else '.'),
         {'q': '#2a5a80', 'e': '#204a6c'})
    b += [torso,
          Box('belt', 'body', [-4.6, 12.6, -2.7], [4.6, 13.8, 2.7], 'lt'),
          Box('coat_hem', 'hem', [-4.7, 9.6, -3.0], [4.7, 12.2, 3.0], 'jk'),
          Box('scarf', 'body', [-4.6, 20.0, -2.9], [4.6, 22.2, 2.9], 'rd'),
          Box('scarf_end_l', 'body', [1.4, 16.4, -3.2], [3.0, 20.2, -2.6], 'rd')]
    for k, y in enumerate((14.6, 16.8, 19.0)):
        b.append(Box(f'toggle{k}', 'body', [-0.5, y, -2.8], [0.5, y + 0.8, -2.3], 'br'))
    # 帯に下げた小さな鈴（左右）
    b += [Box('charm_l', 'body', [3.6, 10.8, -1.4], [5.0, 12.6, 0.0], 'br'),
          Box('charm_cord_l', 'body', [4.0, 12.4, -1.0], [4.6, 13.0, -0.4], 'rd')]
    # 腕: 左は撞木を振り上げる、右はおやつの包み
    b += arm(PV, 'L', 'jk', 'rd', 'sk', w=3.0, ux=5.4)
    b += arm(PV, 'R', 'jk', 'rd', 'sk', w=3.0, ux=-5.5)
    hx, hy, hz = PV['prop_l']
    b += [rod3('stick', 'prop_l', (hx + 0.2, hy - 0.8, hz + 0.2), (hx + 0.6, hy + 7.6, hz - 1.2), 1.0, 1.0, 'wd'),
          Box('stick_pad', 'prop_l', [hx - 2.0, hy + 7.0, hz - 2.6], [hx + 3.2, hy + 9.6, hz + 0.2], 'rd'),
          Box('stick_pad_tie', 'prop_l', [hx + 0.1, hy + 6.8, hz - 2.8], [hx + 1.1, hy + 9.8, hz + 0.4], 'cp')]
    rx, ry, rz = PV['prop_r']
    b += [Box('snack', 'prop_r', [rx - 1.3, ry - 3.8, rz - 1.4], [rx + 1.1, ry - 1.4, rz + 1.0], 'cp'),
          Box('snack_knot', 'prop_r', [rx - 0.7, ry - 1.6, rz - 0.8], [rx + 0.5, ry - 0.2, rz + 0.4], 'rd')]
    # 背の鐘: 背負い板・柱 2 本（頭の脇に立つ）・横木・真鍮の鐘
    b += [Box('board', 'prop_back', [-3.4, 12.4, 2.2], [3.4, 18.0, 3.4], 'wd'),
          Box('strap_l', 'body', [1.8, 13.0, -2.7], [2.8, 22.0, 2.7], 'lt'),
          # 柱は頭が回っても当たらない所（頭の角の回る半径 6.4 の外）に立てる
          Box('post_l', 'prop_back', [4.6, 12.0, 4.8], [5.8, 25.0, 6.0], 'wd'),
          Box('post_cap_l', 'prop_back', [4.5, 24.8, 4.7], [5.9, 26.0, 6.1], 'br'),
          Box('foot', 'prop_back', [-5.8, 12.0, 2.4], [5.8, 13.2, 6.0], 'wd'),
          Box('beam', 'prop_back', [-5.8, 20.0, 4.8], [5.8, 21.2, 5.8], 'wd'),
          Box('bell_crown', 'prop_back', [-0.8, 19.6, 4.9], [0.8, 20.6, 5.9], 'br'),
          Box('bell_top', 'prop_back', [-1.6, 18.6, 4.2], [1.6, 19.8, 6.6], 'br'),
          Box('bell', 'prop_back', [-2.2, 15.4, 3.7], [2.2, 18.8, 7.1], 'br'),
          Box('bell_lip', 'prop_back', [-3.0, 14.2, 3.1], [3.0, 15.6, 7.7], 'br'),
          Box('bell_tongue', 'prop_back', [-0.5, 13.2, 5.1], [0.5, 14.4, 5.7], 'wd')]
    bell = b[-3]
    for f in ('south', 'east', 'west'):
        draw(bell, f, lambda x, y, w, h: 'l' if y == 2 else '.', {'l': '#8a5a18'})
    # 頭: 顔・毛糸の帽子（縞・耳当て・大きな玉）
    b.append(head(FACE, P))
    cap = Box('cap', 'head', [-4.4, 27.2, -4.4], [4.4, 30.6, 4.4], 'cp')
    for f in ('north', 'south', 'east', 'west'):
        draw(cap, f, lambda x, y, w, h: 'r' if y in (2, 3) else ('k' if y >= h - 2 else '.'), {'r': '#c04a36', 'k': '#d8cdb0'})
    b += [cap,
          Box('cap_top', 'head', [-3.4, 30.4, -3.4], [3.4, 31.4, 3.4], 'cp'),
          Box('pompom', 'head', [-1.6, 31.2, -1.6], [1.6, 33.6, 1.6], 'rd'),
          Box('flap_l', 'head', [3.9, 23.6, -1.8], [4.7, 27.4, 1.6], 'cp'),
          Box('flap_tie_l', 'head', [4.0, 22.4, -0.6], [4.6, 23.8, 0.2], 'rd'),
          Box('hair_back', 'head', [-4.2, 23.6, 3.7], [4.2, 27.4, 4.4], 'pn')]
    out = list(b)
    for x in b:
        if x.name in ('sock_l', 'short_l', 'scarf_end_l', 'charm_l', 'charm_cord_l', 'strap_l', 'post_l', 'post_cap_l',
                      'flap_l', 'flap_tie_l'):
            out.append(mir(x))
    return out


if __name__ == '__main__':
    run(NAME, model(), MATS)
