# -*- coding: utf-8 -*-
"""双子のヨル（npc_guest_smokewatch_twin）の箱の模型（12/02、手順 1 のラフ。組 npc11）。
  python -I tools/models/mob/npc_guest_smokewatch_twin_final.py <出力フォルダ>
余燼の地の煙見の里の若者（台詞 guest_smokewatch_twin。双子の片割れを失い、片割れはいつも九百まで数えて眠った・柱の背丈の印）。前は -Z。
同じ里の煙読みのユウ（npc10）と同じ灰の色の組で、形は若く軽く: 頭の上に押し上げた煙見の眼鏡 / はねた短い黒髪 /
二色の首巻き（自分の橙と片割れの青を結び合わせ、背へ 2 本垂らす）/ 腰までの灰の頭巾付き上着（頭巾は背に下ろす）、裾に数え印の縦線 /
膝までの半ズボンと生成りの巻き脚絆 / 胸の前の左手に、数え玉を通した結び縄（九百を数える）。
顔は大きな目・下がり眉・そばかす・小さな口。色: 灰青の上着・余燼の橙・片割れの青・生成り。光る所はない。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, seg  # noqa: E402
from ash_kit import draw  # noqa: E402
from npc_ember_kit import M, arm, legs, face_box, pair, pivots, run  # noqa: E402

NAME = 'npc_guest_smokewatch_twin'
PV = pivots(NAME)

MATS = {
    'jk': M('#1c1e24', '#8a8e98', 'cloth', 0.3),     # 灰青の上着
    'or': M('#4a1404', '#f08a3a', 'cloth', 0.3),     # 余燼の橙
    'bl': M('#0e1a30', '#6a9ad0', 'cloth', 0.3),     # 片割れの青
    'pn': M('#1a140e', '#5a4a3a', 'cloth', 0.4),     # 半ズボン
    'wr': M('#5a5040', '#e4dcc4', 'cloth', 0.3),     # 巻き脚絆
    'bt': M('#100a06', '#4a3424', 'leather', 0.5),
    'lt': M('#1e120a', '#80583a', 'leather', 0.5),
    'br': M('#3a2408', '#d8a848', 'metal', 0.4),     # 眼鏡の真鍮
    'sk': M('#6a4030', '#e0aa88', 'plain', 0.2),
    'hr': M('#0c0c10', '#3a3a44', 'hair', 0.4),
    'cd': M('#3a2c18', '#c8a870', 'plain', 0.4),     # 結び縄
}

P = {'h': '#141418', 'H': '#2a2a32', 's': '#e0aa88', 'd': '#b07a5c', 'b': '#141418', 'w': '#f4f0e8', 'k': '#141018',
     'e': '#4a3424', 'f': '#c07a5a', 'm': '#8a3a30'}
FACE = [
    'hhhhhhhhhhhhhhhh',
    'hhhhHhhhhhhhHhhh',
    'hhhhhhhhhhhhhhhh',
    'hhssshssssshsshh',
    'hsbbssssssssbbsh',
    'hsssbbssssbbsssh',
    'sswkkessssekkwss',
    'ssdkksssssskkdss',
    'sssddssssssddsss',
    'ssfsfssssssfsfss',
    'ssssssssdsssssss',
    'ssssssssssssssss',
    'ssssssmmmmssssss',
    'sssssssddsssssss',
    'ssssssssssssssss',
    'ssssssssssssssss',
]


def tally(x, y, w, h):
    """裾の数え印: 縦 4 本を斜めの 1 本で束ねた組を並べる（下から 2〜6 画素）"""
    yy = h - 1 - y
    if not 2 <= yy <= 6:
        return '.'
    t = x % 10
    if t == 8 - 2 * (yy - 2) or t == 9 - 2 * (yy - 2):
        return '/'
    return 't' if t in (1, 3, 5, 7) else '.'


def model():
    b = legs('pn', 'bt', boot_top=1.8, pants_bot=7.2)
    wrap = Box('wrap_l', 'legL', [0.05, 1.6, -2.15], [3.85, 7.6, 2.15], 'wr')
    for f in ('north', 'south', 'east', 'west'):
        draw(wrap, f, lambda x, y, w, h: 'c' if (x + y) % 4 == 0 else '.', {'c': '#a89c80'})
    b += [wrap, Box('wrap_tie_l', 'legL', [-0.15, 6.8, -2.3], [4.05, 7.6, 2.3], 'or')]
    jacket = Box('jacket', 'body', [-4.4, 10.2, -2.4], [4.4, 21.6, 2.4], 'jk')
    tp = {'t': '#dcd4bc', '/': '#dcd4bc', 'o': '#b8b09a', 'O': '#a04414', 'k': '#2a2c34'}
    draw(jacket, 'north', lambda x, y, w, h: ('o' if x in (w // 2 - 1, w // 2) and y < h - 3 else
                                             ('k' if x in (w // 2 - 2, w // 2 + 1) else tally(x, y, w, h))), tp)
    for f in ('south', 'east', 'west'):
        draw(jacket, f, tally, tp)
    b += [jacket,
          Box('hood', 'body', [-3.6, 18.4, 2.2], [3.6, 22.2, 4.2], 'jk'),
          Box('hood_rim', 'body', [-3.7, 21.4, 2.1], [3.7, 22.4, 4.3], 'or'),
          Box('belt', 'body', [-4.6, 11.6, -2.6], [4.6, 12.6, 2.6], 'lt'),
          Box('pouch', 'body', [-4.9, 9.8, -1.4], [-4.3, 12.4, 1.4], 'lt')]
    # 二色の首巻き: 首は前から見て左が橙・右が青、背へ 2 本の尾
    scarf = Box('scarf', 'body', [-3.8, 19.8, -3.1], [3.8, 22.6, 3.1], 'or')
    for f in ('north', 'south', 'up'):
        draw(scarf, f, lambda x, y, w, h: 'b' if x >= w // 2 else '.', {'b': '#4a7ab0'})
    b += [scarf, Box('knot', 'body', [-1.2, 19.6, 2.8], [1.2, 21.6, 3.6], 'or'),
          Box('tail_or', 'body', [0.1, 12.6, 3.0], [1.9, 20.2, 3.5], 'or', rot=[-4, 0, -5], pivot=[1.0, 20.2, 3.2]),
          Box('tail_bl', 'body', [-1.9, 11.6, 3.0], [-0.1, 20.2, 3.5], 'bl', rot=[-4, 0, 5], pivot=[-1.0, 20.2, 3.2])]
    b += arm(PV, 'R', 'jk', 'sk', w=3.0, cuff='or')
    # 左腕: 肘から胸の前の手へ斜めに（受け口 prop_l は胸の前）
    hx, hy, hz = PV['prop_l']
    ex, ey, ez = PV['foreL']
    b += [x for x in arm(PV, 'L', 'jk', 'sk', w=3.0, hand=False) if x.name != 'fore_l']
    b += [seg('fore_l', 'foreL', [ex + 0.4, ey + 0.6, ez + 0.2], [hx + 0.4, hy + 0.2, hz + 0.8], 2.7, 2.7, 'jk'),
          seg('cuff_l', 'foreL', [hx + 0.9, hy + 0.3, hz + 1.9], [hx + 0.5, hy + 0.2, hz + 0.9], 2.9, 2.9, 'or'),
          Box('hand_l', 'prop_l', [hx - 1.2, hy - 1.4, hz - 1.0], [hx + 1.2, hy + 1.2, hz + 1.4], 'sk')]
    # 結び縄（左手から下へ垂れる。数え玉と結び目）
    cx = hx
    b.append(Box('cord', 'prop_l', [cx - 0.2, hy - 8.6, hz - 1.6], [cx + 0.2, hy - 1.2, hz - 1.2], 'cd'))
    for i in range(5):
        y0 = hy - 2.6 - i * 1.4
        m = 'or' if i % 2 == 0 else 'bl'
        b.append(Box(f'bead{i}', 'prop_l', [cx - 0.6, y0, hz - 2.0], [cx + 0.6, y0 + 0.9, hz - 0.8], m))
    b.append(Box('cord_tassel', 'prop_l', [cx - 0.5, hy - 10.0, hz - 1.9], [cx + 0.5, hy - 8.4, hz - 0.9], 'cd'))
    # 頭: 顔・はねた髪・押し上げた煙見の眼鏡
    b.append(face_box(FACE, P))
    b += [Box('hair_back', 'hairB', [-4.3, 23.0, 3.7], [4.3, 29.8, 4.5], 'hr'),
          Box('hair_side_l', 'head', [3.8, 24.4, -3.0], [4.4, 29.8, 4.3], 'hr'),
          Box('hair_top', 'head', [-4.4, 29.4, -4.4], [4.4, 30.2, 4.4], 'hr'),
          Box('tuft0', 'head', [-2.8, 29.8, -3.4], [0.4, 32.6, -0.2], 'hr', rot=[0, 0, 18], pivot=[-1, 30.6, -1.4]),
          Box('tuft1', 'head', [0.6, 29.8, -0.8], [3.6, 32.2, 2.4], 'hr', rot=[0, 0, -16], pivot=[1.8, 30.6, 1]),
          Box('tuft2', 'head', [-1.2, 30.4, 1.6], [1.4, 32.6, 4.0], 'hr', rot=[-14, 0, 0], pivot=[0, 30.6, 2.8]),
          Box('goggle_strap', 'head', [-4.5, 28.6, -4.5], [4.5, 29.6, 4.5], 'lt'),
          Box('goggle_l', 'head', [0.5, 28.2, -5.2], [3.5, 30.6, -4.3], 'br'),
          Box('goggle_bridge', 'head', [-0.6, 29.0, -4.9], [0.6, 29.6, -4.4], 'br')]
    lens = {'g': '#3a3a42', 'G': '#8a8a96'}
    draw(b[-2], 'north', lambda x, y, w, h: '.' if x in (0, w - 1) or y in (0, h - 1) else ('G' if (x, y) == (1, 1) else 'g'), lens)
    return pair(b, ('wrap_l', 'wrap_tie_l', 'hair_side_l', 'goggle_l'))


if __name__ == '__main__':
    run(NAME, model(), MATS)
