# -*- coding: utf-8 -*-
"""前のループの自分・四人目「鏡の写し手」（npc_guest_moon_past4）の箱の模型（12/02、手順 1 のラフ。組 npc10）。
  python -I tools/models/mob/npc_guest_moon_past4_final.py <出力フォルダ>
月の新月の谷の野営に立つ、前の巻き戻りの主人公（doc 46 の 306・329 行）。最初の夜に鏡で核に自分を映した人。
形: 帽子も頭巾もない白い長い髪（背の中ほどまで垂れ、肩の前にも房。肩より下は body に付ける）/ 高い襟の短い肩掛け / 膝までの旅の上衣（裾の縁が点々と薄れる）/
左手で胸の前に掲げた割れた手鏡（表は硝子、裏は銀に三日月の彫り）。荷は腰の小袋だけ（一人目の大荷・二人目の背の枠と分ける）。
色: 青白く褪せた灰青の旅装（肩掛けは淡く、ズボンは濃く）・薄紫がかった白い髪・白い肌・銀の鏡。光る所は鏡の割れ目だけ（核を映した光が残る）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box  # noqa: E402
from npc10_kit import M, pair, arm, legs, head, run, pivots, draw  # noqa: E402

NAME = 'npc_guest_moon_past4'

MATS = {
    'sk': M('#7a6c74', '#f6ece8', 'plain', 0.2),
    'hr': M('#6c7090', '#f6f4ff', 'hair', 0.3),
    'tu': M('#2c3450', '#9caace', 'cloth', 0.3),
    'cp': M('#3a4468', '#b4c0de', 'cloth', 0.3),
    'pn': M('#181c2c', '#545c7a', 'cloth', 0.3),
    'lt': M('#3c3840', '#b4aaa6', 'leather', 0.4),
    'sv': M('#343a4c', '#f4f8ff', 'metal', 0.3),
    'gs': M('#2c4060', '#cfe8ff', 'plain', 0.1),
}
P = {
    'h': '#e8ecf6', 'H': '#ffffff', 'g': '#a8b0c8', 's': '#e8d8d4', 'd': '#c8b4b4', 'b': '#c8ccdc', 'W': '#f4f6fa',
    'e': '#5a7aa8', 'm': '#b88888', 'o': '#6a7494', 'O': '#9aa6c8', 'f': '#dfe6f6', 'F': '#ffffff', 'v': '#7a86a8',
    'c': '#9ad8ff', 'C': '#ffffff', 'k': '#3a4664', 'n': '#8a96b8', 'q': '#5c6480',
}

FACE = [
    'hhhhhhhhhhhhhhhh',
    'hhhhhhhhhhhhhhhh',
    'hhhHHhhhhhhHHhhh',
    'hhhhhhhgghhhhhhh',
    'hhhssssssssssshh',
    'hhsbbbssssbbbshh',
    'hhsWesssssseWshh',
    'hhssddssssddsshh',
    'hhsssssddssssshh',
    'hhsssssssssssshh',
    'hhssssmmmmsssshh',
    'hhsssssssssssshh',
    'hgssssssssssssgh',
    'hgssssssssssssgh',
    'hgssssssssssssgh',
    'hgssssssssssssgh',
]


def fade(x, y, w, h):
    """裾が薄れて消えかける: 下の 4 行を、ずらした点で白く抜く"""
    if y == h - 1:
        return 'f' if (x * 5) % 7 < 4 else '.'
    if y == h - 2 and (x * 5) % 7 < 2:
        return 'v'
    return '.'


def model():
    pv = pivots(NAME)
    b = [head(FACE, P)]
    # 髪: 頭の上と後ろ・顔の両脇に垂れる房・背の中ほどまでの長い髪（hairB）
    b += [Box('hair_top', 'head', [-4.3, 29.2, -4.3], [4.3, 30.0, 4.3], 'hr'),
          Box('hair_back', 'head', [-4.4, 20.8, 2.4], [4.4, 30.0, 4.6], 'hr')]
    top = b[-2]
    for f in ('south', 'east', 'west'):
        draw(b[-1], f, lambda x, y, w, h: 'g' if x % 5 == 2 and y > 1 else '.', P)
    draw(top, 'up', lambda x, y, w, h: 'g' if x == w // 2 else ('H' if (x + y) % 5 == 0 else '.'), P)
    lock = Box('lock_l', 'head', [3.5, 24.0, -4.5], [4.6, 29.8, 0.6], 'hr')
    draw(lock, 'north', lambda x, y, w, h: 'g' if x == 0 else '.', P)
    # 肩の前へ垂れる房（胸まで。体と一緒に動くよう body に付ける）
    front = Box('lock_front_l', 'body', [2.6, 16.2, -3.9], [4.6, 24.6, -2.3], 'hr')
    draw(front, 'north', lambda x, y, w, h: 'g' if x == 1 else ('H' if y >= h - 2 and x % 2 == 0 else '.'), P)
    b += pair(lock, front)
    tail0 = Box('hair_long0', 'body', [-4.0, 16.4, 2.9], [4.0, 22.0, 4.7], 'hr')
    tail1 = Box('hair_long1', 'body', [-3.4, 12.4, 3.2], [3.4, 16.8, 4.4], 'hr')
    for t in (tail0, tail1):
        draw(t, 'south', lambda x, y, w, h: 'g' if x % 4 == 1 else ('H' if x % 4 == 3 and y < 3 else '.'), P)
    draw(tail1, 'south', lambda x, y, w, h: 'g' if x % 4 == 1 else ('H' if y >= h - 2 and x % 2 == 0 else '.'), P)
    b += [tail0, tail1,
          Box('hair_tie', 'body', [-2.2, 16.2, 3.0], [2.2, 17.2, 4.9], 'sv')]
    # 上衣: 胴・前の打ち合わせ・帯と小袋（左右）
    tun = Box('tunic', 'body', [-4.2, 11.6, -2.1], [4.2, 21.8, 2.1], 'tu')
    draw(tun, 'north', lambda x, y, w, h: 'q' if x == w // 2 + 1 else ('O' if x == w // 2 + 2 else '.'), P)
    b += [tun, Box('belt', 'body', [-4.4, 12.2, -2.4], [4.4, 13.4, 2.4], 'lt'),
          Box('buckle', 'body', [-0.8, 12.0, -2.7], [0.8, 13.6, -2.3], 'sv')]
    pouch = Box('pouch_l', 'body', [3.2, 10.6, -1.6], [5.0, 13.0, 1.2], 'lt')
    draw(pouch, 'east', lambda x, y, w, h: 'n' if y == 1 else '.', P)
    b += pair(pouch)
    # 膝までの裾（hem）。前に割れ目、下は薄れる
    skirt = Box('skirt', 'hem', [-4.5, 5.2, -2.4], [4.5, 11.8, 2.4], 'tu')
    for f in ('south', 'east', 'west'):
        draw(skirt, f, fade, P)
    draw(skirt, 'north', lambda x, y, w, h: 'k' if x in (w // 2, w // 2 + 1) and y > 2 else fade(x, y, w, h), P)
    b.append(skirt)
    # 高い襟の短い肩掛け（前で銀の留め金）
    cape = Box('capelet', 'body', [-5.1, 17.4, -2.8], [5.1, 22.3, 3.0], 'cp')
    for f in ('north', 'south', 'east', 'west'):
        draw(cape, f, lambda x, y, w, h: 'H' if y == 0 else ('O' if y == h - 2 else ('k' if y == h - 1 else '.')), P)
    collar = Box('collar', 'body', [-4.0, 21.4, -3.0], [4.0, 23.6, 2.6], 'cp')
    draw(collar, 'north', lambda x, y, w, h: 'H' if y == 0 else ('v' if y == h - 1 else '.'), P)
    b += [cape, collar, Box('clasp', 'body', [-0.9, 19.6, -3.2], [0.9, 21.4, -2.6], 'sv')]
    # 脚: 褪せたズボン・脛の巻き布・白っぽい革の靴
    b += legs('pn', 'lt', boot_top=3.4)
    wrap = Box('wrap_l', 'legL', [0.0, 3.0, -2.05], [4.0, 5.6, 2.05], 'cp')
    draw(wrap, 'north', lambda x, y, w, h: 'v' if (x + y) % 4 == 0 else '.', P)
    b += pair(wrap)
    # 腕: 左は胸の前へ（手鏡）、右は下ろす
    b += arm(pv, 'L', 'tu', 'cp', 'sk')
    b += arm(pv, 'R', 'tu', 'cp', 'sk')
    # 手鏡（受け口 prop_l）: 柄・銀の縁・割れた硝子（表）・裏の三日月
    hx, hy, hz = pv['prop_l']
    b.append(Box('mir_handle', 'prop_l', [hx - 0.45, hy - 0.6, hz - 1.4], [hx + 0.45, hy + 2.8, hz - 0.5], 'sv'))
    fr = Box('mir_frame', 'prop_l', [hx - 2.5, hy + 2.4, hz - 1.4], [hx + 2.5, hy + 8.4, hz - 0.5], 'sv')
    moon = ['..........', '...kkkk...', '..kk...k..', '.kk.......', '.k........', '.k........', '.k........', '.kk.......', '..kk...k..', '...kkkk...', '..........', '..........']
    fr.art['south'] = (moon, P, '')
    b.append(fr)
    gl = Box('mir_glass', 'prop_l', [hx - 2.0, hy + 2.9, hz - 1.65], [hx + 2.0, hy + 7.9, hz - 1.3], 'gs')
    crack = ['F...Cc..', '.f..cC.f', '...cc...', '..cCc...', '.cc.Ccc.', 'cc...cCc', '..f..c..', '.f..c...', '...fc..f', 'f..c...F']
    gl.art['north'] = (crack, P, 'cC')
    b.append(gl)
    return b


if __name__ == '__main__':
    run(NAME, model(), MATS)
