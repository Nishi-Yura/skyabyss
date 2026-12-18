# -*- coding: utf-8 -*-
"""前のループの自分・一人目「長く留まった旅人」（npc_guest_moon_past1）の箱の模型（12/02、手順 1 のラフ。組 npc09）。
  python -I tools/models/mob/npc_guest_moon_past1_final.py <出力フォルダ>
月の新月の谷の野営に立つ、前の巻き戻りの主人公（doc 46 の 106・117 行）。初めの旅装が月の砂で色あせた姿。
形: 後ろへ垂れる先の尖った頭巾（先は hairB）/ 口布で顔は目だけ / 脛まで届く裾の長い外套と肩の短い肩掛け /
背の荷（body の骨）: 柔らかい背嚢の上に、肩より広く横に巻いた寝具、どちらにも月の砂が積もる / 左手に吊るした星の角灯。
色: 褪せた灰青の頭巾と肩掛け・褪せた砂色の外套（初めの旅装 = 革の胴着の系統、doc 40 の 41 行）・生成りの口布・褪せた革・褪せた赤の寝具・銀の月の砂。光る所は星の角灯だけ（青白い硝子に星）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box  # noqa: E402
from ash_kit import draw, rod_x  # noqa: E402
from npc09_kit import M, mir, pair, arms, legs, run, head  # noqa: E402

NAME = 'npc_guest_moon_past1'

MATS = {
    'sk': M('#5e3a28', '#d8a684', 'plain', 0.2),
    'co': M('#1c2434', '#7a8aa4', 'cloth', 0.3),
    'cb': M('#3a3428', '#b8ae96', 'cloth', 0.3),
    'ln': M('#5e584a', '#e4dcc6', 'cloth', 0.2),
    'lt': M('#1e1612', '#7e6a58', 'leather', 0.4),
    'pn': M('#16181e', '#5a5e6a', 'cloth', 0.3),
    'bd': M('#2e1616', '#a46a62', 'cloth', 0.3),
    'ms': M('#6a6a88', '#f2f0fc', 'plain', 0.6),
    'ir': M('#101216', '#5a606c', 'metal', 0.3),
    'gs': M('#5a8ab0', '#e8f6ff', 'plain', 0.1),
}
P = {
    'd': '#7a5440', 's': '#c8967a', 'S': '#d8a684', 'l': '#2a2420', 'W': '#e8e4dc', 'e': '#1c2430', 'b': '#5a7890',
    'o': '#2a2418', 'O': '#3a4250', 'M': '#e6e4f6', 'm': '#a8a8c8', 'k': '#5e584a', 'K': '#efe8d4', 'r': '#5a2c28',
    'f': '#14161a', 'g': '#bfe6ff', 'G': '#ffffff', 'y': '#8ad0ff', 'n': '#b89a5a',
}

FACE = [
    'dddddddddddddddd',
    'dddddddddddddddd',
    'dddddddddddddddd',
    'dddddddddddddddd',
    'ddssssssssssssdd',
    'dslllsssssslllsd',
    'dsWebssssssbeWsd',
    'dsddsssssssddssd',
    'dssssssddssssssd',
    'ssssssssssssssss',
    'ssssssssssssssss',
    'ssssssssssssssss',
    'ssssssssssssssss',
    'ssssssssssssssss',
    'ssssssssssssssss',
    'ssssssssssssssss',
]


def fray(x, y, w, h):
    """裾のすり切れ（下 3 行をぎざぎざに暗く、いちばん下に砂）"""
    if y == h - 1:
        return 'm' if x % 3 else 'M'
    if y >= h - 3 and (x * 7 + y) % 5 < 2:
        return 'o'
    return '.'


def model():
    b = [head(FACE, P)]
    # 頭巾: 後ろ・上・両脇・額へ張り出す縁。先は hairB で後ろへ垂れる
    b += [Box('hood_back', 'head', [-4.6, 21.2, 1.6], [4.6, 30.4, 4.8], 'co'),
          Box('hood_top', 'head', [-4.6, 29.4, -4.8], [4.6, 30.8, 4.8], 'co'),
          Box('hood_rim', 'head', [-4.8, 27.9, -5.2], [4.8, 30.2, -4.0], 'co')]
    b += pair(Box('hood_side_l', 'head', [3.9, 21.2, -4.6], [4.8, 30.4, 4.8], 'co'))
    b += [rod_x('hood_tip0', 'hairB', (0, 29.4, 3.6), (0, 25.6, 5.8), 5.0, 2.6, 'co'),
          rod_x('hood_tip1', 'hairB', (0, 26.2, 5.6), (0, 22.4, 6.6), 3.0, 1.8, 'co')]
    # 口布（鼻から下を覆い、両脇を回る。結び目の垂れは後ろ）
    cloth = Box('mouth', 'head', [-4.3, 21.2, -4.5], [4.3, 25.2, -3.8], 'ln')
    draw(cloth, 'north', lambda x, y, w, h: 'k' if y in (2, 5) and 0 < x < w - 1 else '.', P)
    b += [cloth, Box('mouth_knot', 'head', [-1.2, 22.6, 4.6], [1.2, 24.6, 5.4], 'ln')]
    b += pair(Box('mouth_side_l', 'head', [3.7, 21.2, -4.0], [4.5, 25.2, 1.8], 'ln'))
    # 外套: 胴・肩掛け（上の面に砂）・帯・脛まで届く裾
    coat = Box('coat', 'body', [-4.4, 11.4, -2.4], [4.4, 21.8, 2.4], 'cb')
    draw(coat, 'north', lambda x, y, w, h: 'o' if x == w // 2 else ('n' if x == w // 2 - 2 and y % 5 == 2 else '.'), P)
    mant = Box('mantle', 'body', [-5.2, 18.4, -2.9], [5.2, 22.4, 2.9], 'co')
    draw(mant, 'up', lambda x, y, w, h: 'M' if (x + y) % 4 else 'm', P)
    for f in ('north', 'south', 'east', 'west'):
        draw(mant, f, lambda x, y, w, h: 'm' if y == 0 else ('o' if y == h - 1 else '.'), P)
    b += [coat, mant, Box('belt', 'body', [-4.6, 12.0, -2.7], [4.6, 13.4, 2.7], 'lt'),
          Box('buckle', 'body', [-0.8, 11.8, -3.0], [0.8, 13.6, -2.6], 'ir')]
    skirt = Box('skirt', 'hem', [-4.7, 3.0, -2.7], [4.7, 11.8, 2.7], 'cb')
    for f in ('south', 'east', 'west'):
        draw(skirt, f, fray, P)
    draw(skirt, 'north', lambda x, y, w, h: 'o' if x in (w // 2, w // 2 + 1) else fray(x, y, w, h), P)
    b.append(skirt)
    # 脚: 暗いズボン・脛に巻いた布・褪せた革の靴
    b += legs('pn', 'lt', boot_top=3.0)
    wrap = Box('wrap_l', 'legL', [0.0, 2.6, -2.05], [4.0, 6.0, 2.05], 'ln')
    draw(wrap, 'north', lambda x, y, w, h: 'k' if (x + y) % 4 == 0 else '.', P)
    b += pair(wrap)
    # 腕: 外套の袖・褪せた革の手袋
    b += arms('cb', 'lt', 'lt')
    # 背の荷: 柔らかい背嚢・横に巻いた寝具・その上と背嚢の肩に月の砂・縛り紐
    pack = Box('pack', 'body', [-3.4, 10.6, 2.3], [3.4, 18.8, 6.4], 'lt')
    draw(pack, 'south', lambda x, y, w, h: 'k' if y == 3 and 1 < x < w - 2 else ('M' if y == 0 else '.'), P)
    roll = Box('bedroll', 'body', [-5.4, 18.6, 3.2], [5.4, 22.0, 6.8], 'bd')
    rl = lambda x, y, w, h: 'r' if (x + y) % 5 == 0 else '.'
    draw(roll, 'south', rl, P)
    draw(roll, 'north', rl, P)
    swirl = ['.rrrrr.', 'r.....r', 'r.rrr.r', 'r.r.r.r', 'r..r..r', '.rrrrr.']
    draw(roll, 'east', lambda x, y, w, h: swirl[y % 6][x % 7] if x < 7 else '.', P)
    draw(roll, 'west', lambda x, y, w, h: swirl[y % 6][x % 7] if x < 7 else '.', P)
    sand = Box('sand_roll', 'body', [-5.0, 21.8, 3.6], [4.8, 22.6, 6.6], 'ms')
    b += [pack, roll, sand, Box('sand_heap', 'body', [-3.0, 22.4, 4.4], [1.4, 23.2, 6.4], 'ms'), Box('sand_pack', 'body', [-3.0, 18.6, 5.6], [3.0, 19.1, 6.6], 'ms')]
    tie = Box('tie_l', 'body', [2.6, 18.4, 3.0], [3.4, 22.3, 7.0], 'lt')
    strap = Box('strap_l', 'body', [1.8, 13.4, -2.75], [3.0, 22.5, -2.45], 'lt')
    b += pair(tie, strap)
    # 左手に吊るす星の角灯（受け口 prop_l）: 吊り手・笠・硝子（星）・台
    b += [Box('lan_bail', 'prop_l', [5.2, 8.6, -5.5], [6.2, 10.8, -4.5], 'ir'),
          Box('lan_cap', 'prop_l', [4.2, 7.8, -6.5], [7.2, 8.9, -3.5], 'ir'),
          Box('lan_top', 'prop_l', [5.0, 8.8, -5.7], [6.4, 9.4, -4.3], 'ir'),
          Box('lan_base', 'prop_l', [4.2, 3.3, -6.5], [7.2, 4.3, -3.5], 'ir')]
    gl = Box('lan_glass', 'prop_l', [4.5, 4.2, -6.2], [6.9, 7.9, -3.8], 'gs')
    star = ['fffff', 'f.g.f', 'fgGgf', 'gGGGg', 'fgGgf', 'f.g.f', 'fffff']
    for f in ('north', 'south', 'east', 'west'):
        draw(gl, f, lambda x, y, w, h: star[min(6, y)][min(4, x)], P, 'gGy')
    b.append(gl)
    return b


if __name__ == '__main__':
    run(NAME, model(), MATS)
