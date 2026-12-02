# -*- coding: utf-8 -*-
"""砦鍛冶のタタラ（npc_guest_emberfort_smith）の箱の模型（12/02、手順 1 のラフ。組 npc06）。
  python -I tools/models/mob/npc_guest_emberfort_smith_final.py <出力フォルダ>
余燼の砦の年寄りの鍛冶。地の割れ目から借りた火で炉を焚く（町の客。台詞 guest_emberfort_smith、「わし」）。
形: 禿げ頭に白い鉢巻（後ろで結んで尾が垂れる）/ 胸まで届く太い白髭 / 太い素の腕（左は革の長手袋）/
胸から脛までの厚い革の前掛け / 右手に頭を下にして提げた大槌 / 左手の火箸に焼けた鉄の塊。
色: 赤銅の肌・白髭・焦げ茶の前掛け・煤の黒の胴着・砦の土色のズボン。光る所は火箸の先の焼けた鉄だけ（借りた火）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box  # noqa: E402
from ash_kit import draw  # noqa: E402
from npc_ember_kit import M, arm, legs, face_box, pair, pivots, rod_x, run  # noqa: E402

NAME = 'npc_guest_emberfort_smith'
PV = pivots(NAME)

MATS = {
    'sk': M('#5a2e1e', '#c8845e', 'plain', 0.2),
    'hr': M('#6a6862', '#f0eee6', 'hair', 0.3),
    'ap': M('#1a0f08', '#6e4a2e', 'leather', 0.6),
    'sh': M('#121012', '#46404a'),
    'pn': M('#2e1c12', '#8a5e40'),
    'bt': M('#0c0806', '#3e2c1e', 'leather', 0.5),
    'cw': M('#7a7268', '#f2ece0', 'cloth', 0.3),
    'ir': M('#121418', '#6e7682', 'metal', 0.4),
    'wd': M('#2a1a0e', '#8a6038', 'wood', 0.5),
    'ig': M('#c03008', '#ffd27a', 'plain', 0.3, glow=True),
}

P = {'s': '#b8744e', 'd': '#8a4e32', 'h': '#e6e2d8', 'H': '#f6f4ee', 'w': '#e8e0d0', 'k': '#140e0a', 'r': '#a8603e',
     'm': '#3a1a10', 'g': '#a8a49c'}

FACE = [
    'ssssssssssssssss',
    'ssssssssssssssss',
    'ssssssssssssssss',
    'ssssssssssssssss',
    'ssssssssssssssss',
    'sdsssdsssssdsssd'[:16],
    'shhhhhsssshhhhhs',
    'sswkkdssssdkkwss',
    'sdsssssddsssssds',
    'ssssssrddrssssss',
] + ['ssssssssssssssss'] * 6


def beard_face(x, y, w, h):
    """髭の前: 上 2 行が口髭（明るい）、真ん中に口の影、下へ房の筋"""
    mid = w // 2
    if y <= 1:
        return 'H' if abs(x - mid) > 1 or y == 0 else 'h'
    if y == 2 and abs(x - mid) <= 2:
        return 'm'
    if y >= 3 and x % 3 == 1:
        return 'g'
    return '.'


def model():
    b = legs('pn', 'bt', boot_top=4.4, wide=0.3)
    b += [Box('torso', 'body', [-4.7, 11.8, -2.5], [4.7, 21.6, 2.5], 'sh'),
          Box('belt', 'body', [-4.9, 11.4, -2.7], [4.9, 12.8, 2.7], 'ap')]
    # 厚い前掛け: 胸当て・肩紐・腰から脛まで（hem）
    bib = Box('bib', 'body', [-3.6, 12.6, -3.0], [3.6, 20.4, -2.4], 'ap')
    draw(bib, 'north', lambda x, y, w, h: 'b' if (x in (1, w - 2) and y % 2 == 0) else ('k' if (x, y) in ((5, 6), (9, 4), (10, 5)) else '.'),
         {'b': '#a07a52', 'k': '#0e0806'})
    b += [bib,
          Box('strap_l', 'body', [2.2, 19.8, -2.9], [3.4, 21.9, 2.8], 'ap'),
          Box('apron', 'hem', [-3.9, 2.6, -3.1], [3.9, 12.0, -2.5], 'ap'),
          Box('apron_hem', 'hem', [-4.0, 2.0, -3.2], [4.0, 2.8, -2.4], 'ap')]
    b[-2].art['north'] = ([''.join('b' if x in (1, 15) and y % 2 == 0 else ('k' if (x - y // 3) % 7 == 0 and 4 < y < 15 else '.') for x in range(16)) for y in range(19)],
                          {'b': '#a07a52', 'k': '#120a06'}, '')
    # 太い素の腕: 袖なし。左は革の長手袋
    b += arm(PV, 'R', 'sk', 'sk', w=3.4)
    b += arm(PV, 'L', 'sk', 'ap', w=3.4, fore_mat='ap')
    b += [Box('shoulder_l', 'armL', [4.2, 19.6, -2.0], [8.0, 22.2, 2.4], 'sh'),
          Box('shoulder_r', 'armR', [-8.0, 19.6, -2.0], [-4.2, 22.2, 2.4], 'sh')]
    # 大槌（右手。頭を下にして提げる）
    hx, hy, hz = PV['prop_r']
    cx = (PV['foreR'][0] + hx) / 2 - 0.6
    b += [Box('ham_grip', 'prop_r', [cx - 0.6, hy - 2.6, hz - 0.6], [cx + 0.6, hy + 6.4, hz + 0.6], 'wd'),
          Box('ham_head', 'prop_r', [cx - 1.6, hy + 6.0, hz - 3.0], [cx + 1.6, hy + 9.2, hz + 2.6], 'ir'),
          Box('ham_face_f', 'prop_r', [cx - 1.8, hy + 5.8, hz - 3.6], [cx + 1.8, hy + 9.4, hz - 2.8], 'ir'),
          Box('ham_face_b', 'prop_r', [cx - 1.8, hy + 5.8, hz + 2.2], [cx + 1.8, hy + 9.4, hz + 3.0], 'ir'),
          Box('ham_wedge', 'prop_r', [cx - 0.8, hy + 9.0, hz - 0.8], [cx + 0.8, hy + 9.8, hz + 0.8], 'wd'),
          Box('ham_pommel', 'prop_r', [cx - 0.8, hy - 3.4, hz - 0.8], [cx + 0.8, hy - 2.4, hz + 0.8], 'ir')]
    # 火箸と焼けた鉄（左手。先を前下へ）
    lx, ly, lz = PV['prop_l']
    cl = (PV['foreL'][0] + lx) / 2 + 0.6
    b += [rod_x('tong_a', 'prop_l', (cl - 0.5, ly + 0.4, lz), (cl - 0.5, ly - 3.6, lz - 6.4), 0.6, 0.6, 'ir'),
          rod_x('tong_b', 'prop_l', (cl + 0.5, ly + 0.4, lz), (cl + 0.5, ly - 3.6, lz - 6.4), 0.6, 0.6, 'ir'),
          Box('ingot', 'prop_l', [cl - 1.4, ly - 5.0, lz - 8.6], [cl + 1.4, ly - 3.0, lz - 5.4], 'ig')]
    # 頭: 禿げ頭・白い鉢巻・脇と後ろの白髪・太い髭
    b.append(face_box(FACE, P))
    beard = Box('beard', 'head', [-4.2, 18.6, -4.8], [4.2, 24.0, -3.6], 'hr')
    draw(beard, 'north', beard_face, P)
    b += [beard,
          Box('beard_low', 'head', [-3.0, 15.8, -4.6], [3.0, 18.8, -3.4], 'hr'),
          Box('beard_tip', 'head', [-1.6, 14.6, -4.4], [1.6, 16.0, -3.4], 'hr'),
          Box('beard_side_l', 'head', [3.6, 20.4, -4.4], [4.4, 24.6, -0.6], 'hr'),
          Box('hair_side_l', 'head', [3.8, 23.4, 0.8], [4.5, 26.6, 4.2], 'hr'),
          Box('hair_back', 'hairB', [-4.4, 23.4, 3.7], [4.4, 26.6, 4.5], 'hr'),
          Box('band', 'head', [-4.4, 26.6, -4.4], [4.4, 28.0, 4.4], 'cw'),
          Box('knot', 'hairB', [-1.2, 26.0, 4.2], [1.2, 28.4, 5.4], 'cw'),
          rod_x('band_tail_a', 'hairB', (-0.6, 26.4, 4.9), (-0.6, 22.4, 6.4), 1.0, 0.4, 'cw'),
          rod_x('band_tail_b', 'hairB', (0.6, 26.4, 4.9), (0.6, 23.4, 6.0), 1.0, 0.4, 'cw')]
    return pair(b, ('strap_l', 'beard_side_l', 'hair_side_l'))


if __name__ == '__main__':
    run(NAME, model(), MATS)
