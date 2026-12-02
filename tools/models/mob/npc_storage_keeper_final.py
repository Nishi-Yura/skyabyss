# -*- coding: utf-8 -*-
"""預かり番（npc_storage_keeper）の箱の模型（12/02、手順 1 のラフ。組 npc16）。
  python -I tools/models/mob/npc_storage_keeper_final.py <出力フォルダ>
町の預かり所の係（attendant_storage_keeper。預けた品の箱を出し入れする）。小太りで丁寧な中年の男。髭は無し。
形: 平らな頂の高い筒の帽子（真鍮の帯）/ 丸い眼鏡・ふっくらした頬 / 膝までの緑の上着（前は開き、芥子色の胴着と腹が出る）/
両手で前に抱える木箱（鉄の角金・荷札）/ 腰の左に大きな鍵の輪、右に帳面の袋。
色: 深い緑の上着と帽子・芥子色の胴着・生成りのシャツ・木箱の明るい木と鉄。光る所は無し。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, seg  # noqa: E402
from ash_kit import draw  # noqa: E402
from npc_ember_kit import M, legs, face_box, pair, pivots, rod_x, run  # noqa: E402

NAME = 'npc_storage_keeper'
PV = pivots(NAME)

MATS = {
    'sk': M('#6a3e26', '#e0a880', 'plain', 0.2),
    'hr': M('#3a2a20', '#8a7058', 'hair', 0.3),
    'ct': M('#240c0e', '#9a4e46'),
    'ht': M('#0c0a0c', '#4e4852', 'cloth', 0.3),
    'vs': M('#4a3008', '#d8a840'),
    'sh': M('#6e6650', '#eee4c8', 'cloth', 0.3),
    'pn': M('#1a1614', '#5a504a'),
    'bt': M('#120c08', '#5a3e28', 'leather', 0.5),
    'br': M('#4a3008', '#f0cc6a', 'metal', 0.4),
    'ir': M('#14161a', '#7a828e', 'metal', 0.4),
    'wd': M('#4a2e14', '#d8a868', 'wood', 0.5),
    'lt': M('#2a1a0e', '#8a6038', 'leather', 0.5),
    'pp': M('#8a7a5a', '#f4ead0', 'plain', 0.2),
}

P = {'s': '#d49c74', 'S': '#e6b48c', 'd': '#a8704c', 'h': '#6a5444', 'k': '#2a1c14', 'w': '#f2ece0', 'e': '#3a2a1e',
     'o': '#e0b850', 'O': '#8a6a20', 'c': '#e08a78', 'm': '#8a4a3a', 'g': '#b8d0d0'}

FACE = [
    'hhhhhhhhhhhhhhhh',
    'hhhhhhhhhhhhhhhh',
    'hhsssssssssssshh',
    'hssssssssssssssh',
    'ssssssssssssssss',
    'sskkksssssskkkss',
    'sooooooOOoooooos',
    'soweegossogeewos',
    'soooooossoooooos',
    'sccssssddssssccs',
    'sccsssdssdsssccs',
    'sssssmssssmsssss',
    'ssssssmmmmssssss',
    'dssssssssssssssd',
    'ddssssssssssssdd',
    'dddssssssssssddd',
]


def hold_arm(side, sleeve, cuff, skin):
    """肩の下の上腕は縦、肘から受け口の手へ斜めの前腕（seg。x も寄る）、手は受け口の支点に"""
    s = 1 if side == 'L' else -1
    ex, ey, ez = PV['fore' + side]
    hx, hy, hz = PV['prop_' + side.lower()]
    ax = 6.0 * s
    b = [Box(f'upper_{side.lower()}', 'arm' + side, [min(4.3 * s, 7.7 * s), ey - 1.0, -1.7], [max(4.3 * s, 7.7 * s), 21.8, 1.9], sleeve)]
    b.append(seg(f'fore_{side.lower()}', 'fore' + side, (ax, ey + 1.0, ez + 0.6), (hx + 0.6 * s, hy + 0.6, hz + 0.6), 3.0, 3.0, sleeve))
    b.append(seg(f'cuff_{side.lower()}', 'fore' + side, (hx + 1.6 * s, hy + 1.6, hz + 1.8), (hx + 0.8 * s, hy + 0.8, hz + 0.8), 3.3, 3.3, cuff))
    b.append(Box(f'hand_{side.lower()}', 'prop_' + side.lower(), [hx - 1.3, hy - 1.4, hz - 1.4], [hx + 1.3, hy + 1.0, hz + 1.2], skin))
    return b


def crate_side(x, y, w, h):
    """箱の面: 外周に鉄の角金、内に板の継ぎ目（横線）"""
    if (x < 2 or x >= w - 2) and (y < 2 or y >= h - 2):
        return 'i'
    if x == 0 or x == w - 1 or y == 0 or y == h - 1:
        return 'b'
    if y % 4 == 3:
        return 'k'
    return '.'


def model():
    b = legs('pn', 'bt', boot_top=3.2)
    # 太めの胴: 上着の胴（前の真ん中は胴着とシャツ）と、前へ出る腹
    torso = Box('torso', 'body', [-4.5, 11.8, -2.4], [4.5, 21.6, 2.4], 'ct')
    draw(torso, 'north', lambda x, y, w, h: ('w' if y < 4 and 6 <= x <= 11 else ('v' if 5 <= x <= 12 else '.')),
         {'w': '#eee4c8', 'v': '#c8982e'})
    belly = Box('belly', 'body', [-3.4, 12.2, -3.4], [3.4, 18.2, -2.2], 'vs')
    draw(belly, 'north', lambda x, y, w, h: 'o' if x in (w // 2 - 1, w // 2) and y % 4 == 1 else ('e' if x in (0, w - 1) else '.'),
         {'o': '#f8e08a', 'e': '#8a6418'})
    b += [torso, belly,
          Box('lapel_l', 'body', [2.0, 16.0, -2.9], [3.6, 21.6, -2.3], 'ct'),
          Box('collar', 'body', [-3.6, 20.6, -2.8], [3.6, 22.0, 2.8], 'ct'),
          Box('belt', 'body', [-4.7, 11.4, -2.7], [4.7, 12.6, 2.7], 'lt')]
    # 膝までの上着の裾（hem。前は開く）
    b += [Box('skirt_back', 'hem', [-4.6, 4.2, 1.6], [4.6, 12.0, 2.8], 'ct'),
          Box('skirt_l', 'hem', [3.6, 4.2, -2.8], [4.6, 12.0, 2.8], 'ct'),
          Box('skirt_fl', 'hem', [1.4, 4.2, -2.9], [4.6, 12.0, -2.2], 'ct'),
          Box('skirt_vent', 'hem', [-0.5, 4.2, 2.7], [0.5, 9.0, 3.0], 'pn')]
    # 腕: 両手で前に箱を抱える
    b += hold_arm('L', 'ct', 'sh', 'sk')
    b += hold_arm('R', 'ct', 'sh', 'sk')
    # 木箱（右手の受け口。両手は箱の下）
    hx, hy, hz = PV['prop_r']
    cr = Box('crate', 'prop_r', [-4.3, hy + 0.4, hz - 5.4], [4.3, hy + 6.4, hz + 1.6], 'wd')
    for f in ('north', 'south', 'east', 'west', 'up'):
        draw(cr, f, crate_side, {'i': '#5a6270', 'b': '#f0c890', 'k': '#5a3818'})
    tag = Box('tag', 'prop_r', [0.6, hy + 1.6, hz - 5.8], [3.2, hy + 3.4, hz - 5.3], 'pp')
    draw(tag, 'north', lambda x, y, w, h: 'k' if y in (1, 2) and 1 <= x <= w - 2 and x % 2 else '.', {'k': '#4a3a2a'})
    b += [cr, tag,
          Box('rope', 'prop_r', [-0.6, hy + 0.2, hz - 5.6], [0.6, hy + 6.6, hz + 1.8], 'lt')]
    # 腰の左に鍵の輪、右に帳面の袋
    b += [Box('ring_top', 'body', [4.6, 10.0, -1.6], [5.2, 10.6, 1.6], 'ir'),
          Box('ring_bot', 'body', [4.6, 7.4, -1.6], [5.2, 8.0, 1.6], 'ir'),
          Box('ring_f', 'body', [4.6, 7.4, -1.6], [5.2, 10.6, -1.0], 'ir'),
          Box('ring_b', 'body', [4.6, 7.4, 1.0], [5.2, 10.6, 1.6], 'ir'),
          Box('ring_hook', 'body', [4.5, 10.4, -0.4], [5.1, 12.2, 0.4], 'br'),
          Box('key_a', 'body', [4.9, 5.0, -1.4], [5.5, 7.8, -0.6], 'br'),
          Box('key_b', 'body', [4.9, 5.6, 0.6], [5.5, 7.8, 1.4], 'br'),
          Box('key_c', 'body', [5.0, 4.6, -0.3], [5.6, 7.6, 0.3], 'ir'),
          Box('book_bag', 'body', [-5.6, 7.6, -1.8], [-4.4, 11.6, 1.8], 'lt'),
          Box('book', 'body', [-5.4, 10.8, -1.4], [-4.6, 12.6, 1.4], 'pp')]
    # 頭: 高い筒の帽子・丸眼鏡・短い髪
    b.append(face_box(FACE, P))
    b += [Box('hair_side_l', 'head', [3.8, 25.6, 0.8], [4.4, 28.4, 4.2], 'hr'),
          Box('hair_back', 'hairB', [-4.4, 24.0, 3.7], [4.4, 28.4, 4.4], 'hr'),
          Box('ear_l', 'head', [3.9, 24.8, -0.4], [4.5, 25.8, 0.6], 'sk'),
          Box('hat_brim', 'head', [-4.5, 28.2, -4.5], [4.5, 29.2, 4.5], 'ht'),
          Box('hat', 'head', [-3.4, 29.0, -3.4], [3.4, 33.4, 3.4], 'ht'),
          Box('hat_band', 'head', [-3.6, 29.2, -3.6], [3.6, 30.0, 3.6], 'br'),
          Box('hat_top', 'head', [-3.0, 33.2, -3.0], [3.0, 33.8, 3.0], 'ht')]
    return pair(b, ('lapel_l', 'skirt_l', 'skirt_fl', 'hair_side_l', 'ear_l'))


if __name__ == '__main__':
    run(NAME, model(), MATS)
