# -*- coding: utf-8 -*-
"""前のループの自分・三人目「砂時計の数え手」（npc_guest_moon_past3）の箱の模型（12/02、手順 1 のラフ。組 npc09）。
  python -I tools/models/mob/npc_guest_moon_past3_final.py <出力フォルダ>
月の満月の野の野営に立つ、二人目より前の巻き戻りの主人公（doc 46 の 234・244 行）。灰歩きの旅装が月の光で白く褪せた姿。
形: 荷も頭巾もない細身。灰の短い髪に星の刺繍の目隠し（結びの垂れは hairB で背へ）、顔は口元だけ見える /
首を厚く巻いた襟巻き / 足首まで届き裾で広がる長い外套（二段）と幅広の袖 / 左手に月の砂時計を立てて持つ。
色: 暖かい骨の白の外套（四人目の青白と離す）・灰茶の襟巻き・淡い金の縁と星・藍の目隠し。光る所は砂時計の中の月の砂。
砂時計は doc 46 の 234 行では「腰」、244 行（作りの記述）では「左手」。244 行に従い左手（受け口 prop_l）に置いた。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box  # noqa: E402
from ash_kit import draw, rod_x  # noqa: E402
from npc09_kit import M, mir, pair, arms, legs, run, head  # noqa: E402

NAME = 'npc_guest_moon_past3'

MATS = {
    'sk': M('#5e3a28', '#d8a684', 'plain', 0.2),
    'hr': M('#1e1a16', '#8a8274', 'hair', 0.3),
    'cw': M('#5e564a', '#f6f0e2', 'cloth', 0.25),
    'sc': M('#2e2a26', '#a89e90', 'cloth', 0.3),
    'gd': M('#5a4216', '#f2d68a', 'metal', 0.3),
    'bf': M('#0e1226', '#4a5694', 'cloth', 0.2),
    'pn': M('#1a1816', '#5a5650', 'cloth', 0.3),
    'lt': M('#1a120c', '#6a5240', 'leather', 0.4),
    'wd': M('#1a120c', '#7a5a3a', 'wood', 0.3),
    'gs': M('#4a6a8a', '#e0f0fa', 'plain', 0.1),
}
P = {
    'h': '#3a342e', 'H': '#6a6258', 's': '#c8967a', 'd': '#a07458', 'm': '#8a4a3a', 'M': '#6a3428',
    'y': '#f2d68a', 'Y': '#fff4c0', 'o': '#3a3228', 'g': '#d8e8ff', 'G': '#ffffff', 'c': '#a8c8f0', 'f': '#2a2018',
    'u': '#b8ae9c',
}

FACE = [
    'hhhhhhhhhhhhhhhh',
    'hhhhhhhhhhhhhhhh',
    'hhhHhhhhhhhHhhhh',
    'hsshhhhsshhhhssh',
    'hssssssssssssssh',
    'ssssssssssssssss',
    'ssssssssssssssss',
    'ssssssssssssssss',
    'ssssssssssssssss',
    'ssssssssssssssss',
    'ssssssssdsssssss',
    'sssssssssssssssss'[:16],
    'sssssssmmsssssss',
    'ssssssssssssssss',
    'ssdsssssssssssds',
    'ssssssssssssssss',
]


def stars(x, y, w, h):
    """目隠しの星の刺繍（4 単位ごと、中の行に十字）"""
    k = x % 8
    if y == h // 2 and k in (2, 3, 4):
        return 'y'
    if k == 3 and y in (h // 2 - 1, h // 2 + 1):
        return 'y'
    return '.'


def trim(rows):
    def fn(x, y, w, h):
        if y in rows(h):
            return 'Y' if x % 6 == 2 else 'y'
        return '.'
    return fn


def model():
    b = [head(FACE, P)]
    # 灰の短い髪（ぼさぼさの前髪を脇の面に）
    b += [Box('hair_top', 'head', [-4.3, 27.0, -4.3], [4.3, 30.2, 4.3], 'hr'),
          Box('hair_back', 'head', [-4.3, 21.8, 3.7], [4.3, 27.2, 4.5], 'hr'),
          Box('fringe_l', 'head', [0.6, 26.4, -4.5], [3.4, 27.6, -4.0], 'hr', rot=[0, 0, -8], pivot=[2, 27, -4.2]),
          Box('fringe_r', 'head', [-3.0, 26.6, -4.5], [-0.6, 27.6, -4.0], 'hr', rot=[0, 0, 10], pivot=[-1.8, 27, -4.2])]
    b += pair(Box('hair_side_l', 'head', [3.7, 23.0, -2.0], [4.5, 27.4, 4.3], 'hr'),
              Box('tuft_l', 'head', [1.2, 29.4, -2.6], [3.8, 31.0, 1.4], 'hr', rot=[0, 0, -18], pivot=[2.4, 29.8, 0]),
              Box('tuft_side_l', 'head', [3.6, 26.8, -1.0], [5.2, 29.6, 3.4], 'hr', rot=[0, 0, -14], pivot=[4.2, 28, 1]))
    b += [Box('tuft_back', 'head', [-2.2, 29.2, 0.6], [2.0, 30.8, 4.4], 'hr', rot=[16, 0, 4], pivot=[0, 29.6, 2.4])]
    # 星の刺繍の目隠し（頭を一周）と、背へ垂れる結びの端 2 本
    bf = Box('blindfold', 'head', [-4.5, 24.6, -4.6], [4.5, 27.0, 4.6], 'bf')
    for f in ('north', 'east', 'west'):
        draw(bf, f, stars, P)
    b += [bf, Box('bf_knot', 'hairB', [-1.2, 24.4, 4.4], [1.2, 26.8, 5.4], 'bf'),
          rod_x('bf_tail_l', 'hairB', (0.8, 25.0, 4.9), (1.6, 19.6, 6.2), 1.4, 0.4, 'bf'),
          rod_x('bf_tail_r', 'hairB', (-0.8, 25.0, 4.9), (-1.6, 18.4, 5.8), 1.4, 0.4, 'bf')]
    # 胴と、首を厚く巻いた襟巻き（前に結びの垂れ、左右の両方に）
    tor = Box('torso', 'body', [-4.1, 11.6, -2.1], [4.1, 21.8, 2.1], 'cw')
    draw(tor, 'north', lambda x, y, w, h: 'u' if x in (w // 2 - 1, w // 2 + 1) else ('y' if x == w // 2 and y % 3 == 1 else '.'), P)
    b += [tor, Box('scarf', 'body', [-4.8, 19.4, -3.0], [4.8, 22.8, 3.0], 'sc'),
          Box('scarf_up', 'body', [-4.3, 22.2, -2.6], [4.3, 23.4, 2.6], 'sc')]
    b += pair(Box('scarf_end_l', 'body', [1.0, 15.2, -3.4], [2.6, 19.8, -2.6], 'sc'))
    b += [Box('sash', 'body', [-4.3, 11.8, -2.4], [4.3, 13.0, 2.4], 'gd')]
    # 足首まで届く外套の裾（二段で広がる。縁に淡い金の線）
    up = Box('coat_hem', 'hem', [-4.6, 4.6, -2.6], [4.6, 11.9, 2.6], 'cw')
    lo = Box('coat_flare', 'hem', [-5.2, 0.8, -3.1], [5.2, 5.0, 3.1], 'cw')
    for f in ('north', 'south', 'east', 'west'):
        draw(lo, f, trim(lambda h: (h - 2,)), P)
    draw(up, 'north', lambda x, y, w, h: 'u' if x == w // 2 else '.', P)
    draw(lo, 'north', lambda x, y, w, h: 'u' if x == w // 2 else trim(lambda hh: (hh - 2,))(x, y, w, h), P)
    b += [up, lo]
    # 脚（裾の下）と靴
    b += legs('pn', 'lt', boot_top=2.4)
    # 幅広の袖・淡い金の袖口・手
    b += arms('cw', 'gd', 'sk', wide=0.6)
    # 左手の月の砂時計（受け口 prop_l）: 上下の木の板・4 本の柱・硝子の上下の玉と首。下の玉に光る砂
    b += [Box('hg_top', 'prop_l', [4.1, 14.8, -7.4], [7.3, 15.7, -4.2], 'wd'),
          Box('hg_bot', 'prop_l', [4.1, 8.8, -7.4], [7.3, 9.7, -4.2], 'wd'),
          Box('hg_cap', 'prop_l', [5.1, 15.6, -6.4], [6.3, 16.2, -5.2], 'gd')]
    for i, (px, pz) in enumerate(((4.3, -7.2), (6.6, -7.2), (4.3, -4.9), (6.6, -4.9))):
        b.append(Box(f'hg_post{i}', 'prop_l', [px, 9.6, pz], [px + 0.5, 14.9, pz + 0.5], 'gd'))
    hu = Box('hg_up', 'prop_l', [4.8, 12.8, -6.7], [6.6, 14.8, -4.9], 'gs')
    hn = Box('hg_neck', 'prop_l', [5.4, 12.0, -6.1], [6.0, 12.9, -5.5], 'gs')
    hl = Box('hg_low', 'prop_l', [4.8, 9.7, -6.7], [6.6, 12.1, -4.9], 'gs')
    sand = lambda x, y, w, h: ('g' if (x + y) % 3 else 'G') if y >= h - 3 else ('c' if x == w // 2 else '.')
    for f in ('north', 'south', 'east', 'west'):
        draw(hl, f, sand, P, 'gGc')
        draw(hu, f, lambda x, y, w, h: 'g' if y == h - 1 and 0 < x < w - 1 else '.', P, 'g')
        draw(hn, f, lambda x, y, w, h: 'c', P, 'c')
    b += [hu, hn, hl]
    return b


if __name__ == '__main__':
    run(NAME, model(), MATS)
