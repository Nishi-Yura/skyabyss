# -*- coding: utf-8 -*-
"""煙読みのユウ（npc_guest_smokewatch_reader）の箱の模型（12/02、手順 1 のラフ。組 npc10）。
  python -I tools/models/mob/npc_guest_smokewatch_reader_final.py <出力フォルダ>
余燼の北の煙見の里（hamlet_e_n）の老人。朝いちばんに煙を上げ、その曲がり方でその日を決める（town/hamlet_smokewatch_reader）。
形: 肩より広い三段の編み笠（顎紐）/ 細い目と灰の山羊髭 / 腰丈の半纏（前に黒い襟の帯）と黄土の帯・結びの垂れ（左右）/
脛に巻いた脚絆 / 左手に三本の鎖で吊るした煙壺（蓋の穴から煙の筋が立つ）。背に朝の焚き付けの小枝の束。
色: 煤けた灰青の半纏・黄土の帯・藁の笠・灰の髪と髭・黒い鉄の煙壺。光る所は煙壺の蓋の穴の熾火だけ。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box  # noqa: E402
from npc10_kit import M, pair, arm, legs, rod3, head, run, pivots, draw  # noqa: E402

NAME = 'npc_guest_smokewatch_reader'

MATS = {
    'sk': M('#4a2a18', '#d29a6c', 'plain', 0.2),
    'jk': M('#1e2228', '#6e7888', 'cloth', 0.3),
    'ck': M('#121214', '#3e3c40', 'cloth', 0.3),
    'ob': M('#4a3412', '#d4a450', 'cloth', 0.3),
    'st': M('#4a3816', '#e0c27c', 'wood', 0.3),
    'gh': M('#5a5854', '#d8d6d0', 'hair', 0.3),
    'pn': M('#2a2622', '#7a7064', 'cloth', 0.3),
    'wr': M('#4a4236', '#c8bca2', 'cloth', 0.3),
    'bt': M('#1a140e', '#5e4a36', 'leather', 0.4),
    'ir': M('#0e0e10', '#5a5a60', 'metal', 0.3),
    'tw': M('#2e2014', '#8a6a44', 'wood', 0.3),
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}
P = {
    'g': '#a8a6a0', 'G': '#e0deda', 's': '#cc9468', 'd': '#9a6a48', 'e': '#1a1410', 'b': '#8a8884', 'n': '#b07a54',
    'm': '#6a3a28', 'q': '#2a2e36', 'Q': '#8a94a4', 'o': '#8a6a2a', 'O': '#f0cc7a', 'w': '#8a7e66', 'k': '#1a1a1c',
    'f': '#ff9a3a', 'F': '#ffe08a', 'x': '#c8c4bc', 'X': '#f4f2ee', 'W': '#f0eee8', 'y': '#8a8884', 't': '#a07c48', 'T': '#5e4428',
}

FACE = [
    'gggggggggggggggg',
    'gggggggggggggggg',
    'gggsssssssssssgg',
    'ggsssddssddsssgg',
    'gssssssssssssssg',
    'gsbbbbssssbbbbsg',
    'gssWesssssseWssg',
    'gsdssssssssssdsg',
    'gssssssnnssssssg',
    'gsdssssnnssssdsg',
    'gssssbmmmmbssssg',
    'gsssssbbbbsssssg',
    'gssssssGGssssssg',
    'gssssssGGssssssg',
    'ggsssssbbsssssgg',
    'ggsssssbbsssssgg',
]


def model():
    pv = pivots(NAME)
    b = [head(FACE, P)]
    # 灰の短髪（脇と後ろ）・山羊髭（顎の下へ垂れる）
    b += [Box('hair_back', 'head', [-4.3, 22.6, 2.4], [4.3, 28.8, 4.4], 'gh')]
    b += pair(Box('hair_side_l', 'head', [3.7, 23.0, -2.6], [4.5, 28.6, 2.6], 'gh'))
    b += [Box('goatee', 'head', [-1.1, 19.6, -4.5], [1.1, 22.2, -3.5], 'gh')]
    # 三段の編み笠: 広い縁・中の段・頂き・つまみ。顎紐は左右
    brim = Box('kasa_brim', 'head', [-7.6, 28.6, -7.6], [7.6, 29.6, 7.6], 'st')
    rad = lambda x, y, w, h: 'T' if (x == w // 2 or y == h // 2 or x == y or x == w - 1 - y) else ('t' if min(x, y, w - 1 - x, h - 1 - y) % 4 == 0 else '.')
    draw(brim, 'up', rad, P)
    draw(brim, 'down', lambda x, y, w, h: 'T' if min(x, y, w - 1 - x, h - 1 - y) % 3 == 0 else '.', P)
    for f in ('north', 'south', 'east', 'west'):
        draw(brim, f, lambda x, y, w, h: 'T' if y == h - 1 else '.', P)
    mid = Box('kasa_mid', 'head', [-5.2, 29.4, -5.2], [5.2, 30.8, 5.2], 'st')
    draw(mid, 'up', rad, P)
    top = Box('kasa_top', 'head', [-2.9, 30.6, -2.9], [2.9, 32.0, 2.9], 'st')
    draw(top, 'up', rad, P)
    b += [brim, mid, top, Box('kasa_knob', 'head', [-0.8, 31.8, -0.8], [0.8, 32.8, 0.8], 'tw')]
    b += pair(rod3('chin_cord_l', 'head', (3.9, 28.8, -1.0), (1.2, 21.4, -3.6), 0.5, 0.5, 'ck'))
    # 半纏: 胴・前に黒い襟の帯（両脇から斜めに）・黄土の帯と結びの垂れ（左右）
    jk = Box('jacket', 'body', [-4.3, 11.4, -2.3], [4.3, 21.8, 2.3], 'jk')
    for f in ('south', 'east', 'west'):
        draw(jk, f, lambda x, y, w, h: 'q' if (x + y) % 6 == 0 else '.', P)
    draw(jk, 'south', lambda x, y, w, h: 'Q' if 4 <= y <= 9 and abs(x - w // 2) <= 4 and (abs(x - w // 2) == 4 or y in (4, 9)) else ('q' if (x + y) % 6 == 0 else '.'), P)
    b.append(jk)
    eri = rod3('eri_l', 'body', (0.2, 13.4, -2.5), (3.0, 21.9, -2.5), 1.6, 0.5, 'ck')
    b += pair(eri)
    b += [Box('eri_back', 'body', [-3.0, 20.6, -2.0], [3.0, 22.2, 2.6], 'ck')]
    obi = Box('obi', 'body', [-4.5, 12.4, -2.6], [4.5, 14.4, 2.6], 'ob')
    for f in ('north', 'south', 'east', 'west'):
        draw(obi, f, lambda x, y, w, h: 'o' if y == 1 or (x * 2 + y) % 7 == 0 else '.', P)
    b.append(obi)
    b += pair(rod3('obi_tail_l', 'body', (2.2, 13.0, -2.75), (2.9, 9.6, -2.95), 1.2, 0.4, 'ob'))
    b.append(Box('obi_knot', 'body', [1.2, 12.2, -3.1], [3.2, 14.6, -2.5], 'ob'))
    b.append(Box('obi_knot_m', 'body', [-3.2, 12.2, -3.1], [-1.2, 14.6, -2.5], 'ob'))
    # 腰丈の裾（hem）
    sk = Box('jacket_skirt', 'hem', [-4.5, 8.6, -2.5], [4.5, 11.8, 2.5], 'jk')
    for f in ('north', 'south', 'east', 'west'):
        draw(sk, f, lambda x, y, w, h: 'k' if y == h - 1 else ('q' if (x + y) % 6 == 0 else '.'), P)
    draw(sk, 'north', lambda x, y, w, h: 'k' if y == h - 1 or x in (w // 2 - 1, w // 2) else '.', P)
    b.append(sk)
    # 脚: ゆるい股引・脛の脚絆（紐の線）・草鞋のような低い靴
    b += legs('pn', 'bt', boot_top=2.2)
    wrap = Box('kyahan_l', 'legL', [-0.05, 1.8, -2.1], [4.05, 7.0, 2.1], 'wr')
    for f in ('north', 'south', 'east', 'west'):
        draw(wrap, f, lambda x, y, w, h: 'w' if y % 3 == 1 else '.', P)
    b += pair(wrap)
    # 腕: 半纏の広い袖口（袖口は黒い縁）・手
    b += arm(pv, 'L', 'jk', 'ck', 'sk', w=3.2)
    b += arm(pv, 'R', 'jk', 'ck', 'sk', w=3.2)
    # 背の焚き付けの小枝の束（縄で 2 か所縛る）
    twig = Box('twigs', 'body', [-3.6, 15.4, 2.2], [3.6, 19.2, 5.2], 'tw')
    for f in ('north', 'south', 'up', 'down'):
        draw(twig, f, lambda x, y, w, h: 'T' if y % 2 == 0 else ('t' if (x + y) % 5 == 0 else '.'), P)
    for f in ('east', 'west'):
        draw(twig, f, lambda x, y, w, h: 'T' if (x + y) % 2 == 0 else 't', P)
    b.append(twig)
    b += pair(Box('twig_tie_l', 'body', [1.4, 15.0, 2.0], [2.2, 19.6, 5.5], 'wr'))
    b += pair(rod3('twig_strap_l', 'body', (2.8, 21.8, -2.45), (2.8, 15.8, -2.45), 1.0, 0.3, 'wr'))
    # 左手の煙壺（受け口 prop_l）: 三本の鎖・蓋・壺・熾火の穴（四面）・立ちのぼる煙の筋（十字の透ける板）
    hx, hy, hz = pv['prop_l']
    cx, cz = hx + 0.3, hz - 0.2
    py0, py1 = hy - 6.2, hy - 3.6
    for i, (ox, oz) in enumerate(((-1.4, -1.0), (1.4, -1.0), (0.0, 1.5))):
        b.append(rod3(f'chain{i}', 'prop_l', (cx + ox, py1 + 0.6, cz + oz), (hx, hy - 0.2, hz), 0.35, 0.35, 'ir'))
    lid = Box('pot_lid', 'prop_l', [cx - 2.2, py1 - 0.2, cz - 2.2], [cx + 2.2, py1 + 0.8, cz + 2.2], 'ir')
    pot = Box('pot', 'prop_l', [cx - 2.6, py0, cz - 2.6], [cx + 2.6, py1, cz + 2.6], 'ir')
    vent = lambda x, y, w, h: ('F' if (x // 2) % 2 == 0 else 'f') if y in (1, 2) and x % 3 != 2 else ('k' if y == h - 1 else '.')
    for f in ('north', 'south', 'east', 'west'):
        draw(pot, f, vent, P, 'fF')
    b += [pot, lid, Box('pot_foot', 'prop_l', [cx - 1.3, py0 - 0.6, cz - 1.3], [cx + 1.3, py0 + 0.2, cz + 1.3], 'ir')]
    wisp = ['...X..', '....X.', '...XX.', '..XX..', '.XX...', '.XX...', '..XXx.', '...XX.', '...XX.', '..XX..', '.XXx..', '.XX...']
    s1 = Box('smoke_z', 'prop_l', [cx - 1.5, py1 + 0.8, cz], [cx + 1.5, py1 + 9.6, cz], 'cl', rim=False)
    s2 = Box('smoke_x', 'prop_l', [cx, py1 + 0.8, cz - 1.5], [cx, py1 + 9.6, cz + 1.5], 'cl', rim=False)
    for s_, fs in ((s1, ('north', 'south')), (s2, ('east', 'west'))):
        for f in fs:
            s_.art[f] = (wisp, P, '')
    b += [s1, s2]
    return b


if __name__ == '__main__':
    run(NAME, model(), MATS)
