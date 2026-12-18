# -*- coding: utf-8 -*-
"""年寄りの船乗り（npc_guest_sailor）の箱の模型（12/02、手順 1 のラフ。組 npc10）。
  python -I tools/models/mob/npc_guest_sailor_final.py <出力フォルダ>
町の家（quest_house_2）に来る客。島が寄った晩に腰の羅針盤をなくし、潮の引く日を書き残したい老水夫（town/ch2_sailor）。
形: 縁を折り返した毛糸の水夫帽 / 胸まで届く白い髭と太い眉 / 樽のような胴に腿までの紺の厚い外套（両前の真鍮の釦・広い襟）/
首に赤い襟巻き / 背に立てた帆布の水夫袋（胸を斜めに渡る負い紐）/ 左手に巻いた太い綱の輪。
色: 紺の外套・青緑の帽子・白い髭・赤い襟巻き・生成りの帆布・麻の綱・真鍮。光る所はなし。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box  # noqa: E402
from npc10_kit import M, pair, arm, legs, rod3, head, run, pivots, draw  # noqa: E402

NAME = 'npc_guest_sailor'

MATS = {
    'sk': M('#4e2a1c', '#d8986e', 'plain', 0.2),
    'co': M('#10162a', '#4a5a86', 'cloth', 0.3),
    'cp': M('#132c34', '#5a9096', 'cloth', 0.3),
    'bd': M('#7a7874', '#ffffff', 'hair', 0.3),
    'sf': M('#4a1410', '#d0503c', 'cloth', 0.3),
    'pn': M('#222228', '#7a7a86', 'cloth', 0.3),
    'bt': M('#140f0c', '#5a4434', 'leather', 0.4),
    'cv': M('#5a5242', '#e6dcc2', 'cloth', 0.3),
    'rp': M('#4a3418', '#e0bc80', 'wood', 0.3),
    'br': M('#4a3008', '#f4d070', 'metal', 0.2),
}
P = {
    'c': '#1e4048', 'C': '#4a7c82', 'w': '#e8e6e2', 'W': '#ffffff', 's': '#d0926a', 'd': '#a46a4c', 'e': '#1a1a22',
    'n': '#b87656', 'N': '#e0a684', 'B': '#f2f0ec', 'b': '#bcbab6', 'm': '#6a3a30',
    'q': '#283458', 'Q': '#7080aa', 'k': '#6a5a40', 'K': '#a89870', 'r': '#7a5a2c', 'R': '#f0d090', 'y': '#c8a040',
}

FACE = [
    'cccccccccccccccc',
    'cccccccccccccccc',
    'CcCcCcCcCcCcCcCc',
    'CcCcCcCcCcCcCcCc',
    'wwsssssssssssssw',
    'wsBBBBssssBBBBsw',
    'wsdWesssssseWdsw',
    'wsssddssssddsssw',
    'wsssssnNNnsssssw',
    'wssBBBBBBBBBBssw',
    'wBBBBBBmmBBBBBBw',
    'BBBbBBBBBBBBbBBB',
    'BBBBBBbBBbBBBBBB',
    'BbBBBBBBBBBBBBbB',
    'BBBBbBBBBBBbBBBB',
    'BBBBBBBbbBBBBBBB',
]


def model():
    pv = pivots(NAME)
    b = [head(FACE, P)]
    # 水夫帽（畝の縦線）と折り返しの縁・耳の脇と後ろの白い短髪
    cap = Box('cap', 'head', [-4.4, 27.4, -4.4], [4.4, 30.8, 4.4], 'cp')
    for f in ('north', 'south', 'east', 'west'):
        draw(cap, f, lambda x, y, w, h: 'c' if x % 2 else '.', P)
    draw(cap, 'up', lambda x, y, w, h: 'c' if min(x, y, w - 1 - x, h - 1 - y) % 3 == 1 else '.', P)
    brim = Box('cap_brim', 'head', [-4.7, 26.9, -4.7], [4.7, 28.5, 4.7], 'cp')
    for f in ('north', 'south', 'east', 'west'):
        draw(brim, f, lambda x, y, w, h: 'C' if x % 2 == 0 else 'c', P)
    b += [cap, brim, Box('hair_back', 'head', [-4.3, 22.4, 2.4], [4.3, 27.2, 4.4], 'bd')]
    b += pair(Box('burn_l', 'head', [3.7, 21.4, -4.2], [4.5, 27.2, 2.6], 'bd'))
    # 胸まで届く髭（顎の下へ張り出す）と太い眉の庇
    beard = Box('beard', 'head', [-3.6, 19.4, -4.6], [3.6, 22.0, -1.8], 'bd')
    draw(beard, 'north', lambda x, y, w, h: 'b' if (x * 3 + y) % 5 == 0 else '.', P)
    b += [beard, Box('beard_tip', 'head', [-2.2, 18.4, -4.4], [2.2, 19.8, -2.4], 'bd')]
    b += pair(Box('brow_l', 'head', [0.6, 26.6, -4.5], [3.4, 27.3, -3.9], 'bd'))
    # 樽のような胴と紺の外套（両前の真鍮の釦・広い襟）・赤い襟巻き
    coat = Box('coat', 'body', [-4.8, 11.4, -2.6], [4.8, 21.8, 2.6], 'co')
    draw(coat, 'north', lambda x, y, w, h: 'q' if x == w // 2 + 2 else ('y' if x in (4, w - 5) and y % 5 == 3 else '.'), P)
    lap = rod3('lapel_l', 'body', (0.6, 20.8, -2.75), (3.6, 15.6, -2.75), 1.6, 0.4, 'co')
    b += [coat] + pair(lap)
    b += [Box('scarf', 'body', [-4.2, 20.4, -3.1], [4.2, 22.6, 2.8], 'sf'),
          Box('scarf_knot', 'body', [-1.2, 19.2, -3.4], [1.2, 21.2, -2.6], 'sf')]
    b += pair(rod3('scarf_tail_l', 'body', (0.6, 19.6, -3.2), (1.6, 16.0, -3.1), 1.4, 0.4, 'sf'))
    b += [Box('belt', 'body', [-5.0, 12.2, -2.8], [5.0, 13.4, 2.8], 'bt'),
          Box('buckle', 'body', [-0.9, 12.0, -3.1], [0.9, 13.6, -2.7], 'br')]
    skirt = Box('coat_skirt', 'hem', [-5.0, 7.6, -2.8], [5.0, 11.8, 2.8], 'co')
    draw(skirt, 'north', lambda x, y, w, h: 'q' if x == w // 2 + 2 else ('Q' if y == h - 1 else '.'), P)
    for f in ('south', 'east', 'west'):
        draw(skirt, f, lambda x, y, w, h: 'q' if (f == 'south' and x == w // 2) else ('Q' if y == h - 1 else '.'), P)
    b.append(skirt)
    # 脚: 太いズボン・折り返し・短い長靴
    b += legs('pn', 'bt', boot_top=3.4, boot_wide=0.2, pants_wide=0.3)
    b += pair(Box('cuff_roll_l', 'legL', [-0.1, 3.2, -2.25], [4.3, 4.6, 2.25], 'pn'))
    # 腕: 外套の太い袖・手
    b += arm(pv, 'L', 'co', 'co', 'sk', w=3.4)
    b += arm(pv, 'R', 'co', 'co', 'sk', w=3.4)
    # 背の水夫袋（帆布・口を絞った綱・縛り紐）と胸を斜めに渡る負い紐
    bag = Box('duffel', 'body', [-3.0, 11.6, 2.4], [3.0, 23.0, 6.6], 'cv')
    for f in ('south', 'east', 'west'):
        draw(bag, f, lambda x, y, w, h: 'k' if y in (4, 5, h - 6) else ('K' if y == 6 else '.'), P)
    b += [bag, Box('duffel_neck', 'body', [-2.0, 22.8, 3.2], [2.0, 24.4, 5.8], 'cv'),
          Box('duffel_tie', 'body', [-2.3, 22.2, 2.9], [2.3, 23.0, 6.1], 'rp'),
          rod3('sling_f', 'body', (3.8, 21.6, -2.75), (-3.6, 12.8, -2.75), 1.2, 0.4, 'rp'),
          rod3('sling_b', 'body', (3.8, 21.6, 2.6), (-2.6, 13.4, 6.7), 1.2, 0.4, 'rp')]
    # 左手に巻いた綱の輪（受け口 prop_l。縦の輪を横から見せる）
    hx, hy, hz = pv['prop_l']
    cx, cy, cz = hx + 0.4, hy - 3.0, hz + 0.6
    R, t = 2.8, 1.2
    ring = [Box('coil_top', 'prop_l', [cx - 0.8, cy + R - t, cz - R], [cx + 0.8, cy + R, cz + R], 'rp'),
            Box('coil_bot', 'prop_l', [cx - 0.8, cy - R, cz - R], [cx + 0.8, cy - R + t, cz + R], 'rp'),
            Box('coil_front', 'prop_l', [cx - 0.8, cy - R + 0.3, cz - R], [cx + 0.8, cy + R - 0.3, cz - R + t], 'rp'),
            Box('coil_back', 'prop_l', [cx - 0.8, cy - R + 0.3, cz + R - t], [cx + 0.8, cy + R - 0.3, cz + R], 'rp')]
    for r in ring:
        for f in ('north', 'south', 'east', 'west', 'up', 'down'):
            draw(r, f, lambda x, y, w, h: 'R' if (x + y) % 3 == 0 else ('r' if (x + y) % 3 == 2 else '.'), P)
    b += ring
    return b


if __name__ == '__main__':
    run(NAME, model(), MATS)
