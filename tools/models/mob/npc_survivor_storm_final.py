# -*- coding: utf-8 -*-
"""薬師シズ（npc_survivor_storm）の箱の模型（12/02、手順 1 のラフ。組 npc17）。
  python -I tools/models/mob/npc_survivor_storm_final.py <出力フォルダ>
前の探掘隊の生き残り。深淵の雷の層の野営で、戸の奥の影を案じている物静かな若い薬師の女（doc 36 の 8 章）。
形: 頭より広い平たい菅笠と顎の紐（遠目の円盤）/ 肩から肘まで広がる蓑（藁の肩掛け、背は腰まで）/ 赤い襷を掛けた藍の着物 /
足首までの深緑の袴（脚の箱を消して草履の足先だけ）、裾に稲妻の織り模様 / 結い上げた黒髪と簪 / 左手に紐で提げた瓢箪、右手に薬草の束。
色: 藍の着物・深緑の袴・藁の黄土・襷の赤。光る所はなし（町の薬師の緑の頭巾・眼鏡・小瓶の帯・光る瓶とは分ける）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box  # noqa: E402
from ash_kit import draw  # noqa: E402
from npc_ember_kit import M, arm, face_box, mir, pair, pivots, run  # noqa: E402

NAME = 'npc_survivor_storm'
PV = pivots(NAME)

MATS = {
    'ki': M('#141a34', '#5a6ea8'),                # 藍の着物
    'hk': M('#101c16', '#4e6e5c'),                # 深緑の袴
    'st': M('#3e2e10', '#d8c070', 'wood', 0.5),   # 藁（蓑・笠）
    'rd': M('#4a0e0e', '#d04a3a'),                # 襷の赤
    'sk': M('#7a5444', '#f0cdb4', 'plain', 0.2),
    'hr': M('#0c0a10', '#3e3848', 'hair', 0.4),
    'gd': M('#4a2a0e', '#e0a050', 'plain', 0.4),  # 瓢箪
    'lf': M('#14301a', '#6aa060', 'plain', 0.4),  # 薬草
    'ft': M('#6a6a66', '#f2f0ea', 'plain', 0.2),  # 足袋
    'zr': M('#2a1e10', '#8a6a40', 'wood', 0.4),   # 草履
}

P = {'h': '#16121c', 'H': '#2e2836', 's': '#ecc8ae', 'd': '#c89a80', 'k': '#16121c', 'e': '#3a5a8a', 'w': '#fafafa',
     'b': '#2a2230', 'm': '#b0504a', 'p': '#f0a8a0', 'y': '#e8d878', 'Y': '#a89838', 'S': '#7a6020', 'r': '#c03a30'}


def sym(left):
    assert len(left) == 8, left
    return left + left[::-1]


FACE = [
    sym('hhhhhhhh'),
    sym('hhhhhhhh'),
    sym('hhhhhhhh'),
    sym('hhhhhhhH'),
    sym('hhhhhhss'),      # 真ん中で分けた前髪
    sym('hhhsssss'),
    sym('hsbbbsss'),      # 細く柔らかい眉
    sym('hsssssss'),
    sym('hskkkkss'),      # 切れ長の目（まつげ）
    sym('hswekkss'),
    sym('hsssssss'),
    sym('hspsssss'),      # 頬の紅
    sym('hssssssd'),
    sym('hssssssm'),      # 小さな口
    sym('hsssssss'),
    sym('hdssssss'),
]


def straw(x, y, w, h):
    """蓑: 縦に垂れる藁の筋、下の縁はぎざぎざに暗い"""
    if y >= h - 1 - (x % 3 == 0) - (x % 5 == 2):
        return 'S'
    if x % 3 == 1:
        return 'Y'
    if y % 4 == 0 and x % 2 == 0:
        return 'y'
    return '.'


def kasa_weave(x, y, w, h):
    """笠の面: 編み目の同心の輪"""
    c = (w - 1) / 2
    r = max(abs(x - c), abs(y - c))
    if int(r) % 3 == 0:
        return 'Y'
    return '.'


def bolt(x, y, w, h):
    """袴の裾の稲妻の織り（裾から 2〜5 画素の帯にジグザグ）"""
    yy = h - 1 - y
    if 1 <= yy <= 5:
        z = 3 - abs((x % 6) - 3)            # 0..3 のジグザグ
        if yy - 1 == z or yy - 2 == z:
            return 'y'
    return '.'


def tasuki(f):
    """襷: 胸と背に X 字に交わる赤い紐"""
    def fn(x, y, w, h):
        d1 = abs(x - y * (w - 1) / (h - 1))
        d2 = abs((w - 1 - x) - y * (w - 1) / (h - 1))
        return 'r' if min(d1, d2) < 1.0 else '.'
    return fn


def model():
    b = []
    # 足先だけ（袴が足首まで）
    ft = Box('foot_l', 'legL', [0.3, 0.6, -3.4], [3.3, 1.8, 1.0], 'ft')
    zr = Box('zori_l', 'legL', [0.1, 0.0, -3.6], [3.5, 0.7, 1.2], 'zr')
    b += [ft, mir(ft, 'foot_r', 'legR'), zr, mir(zr, 'zori_r', 'legR')]
    # 着物の胴と襷・帯
    torso = Box('torso', 'body', [-4.0, 11.8, -2.1], [4.0, 21.6, 2.1], 'ki')
    for f in ('north', 'south'):
        draw(torso, f, tasuki(f), P)
    b += [torso,
          Box('collar', 'body', [-1.6, 17.6, -2.4], [1.6, 21.7, -2.0], 'ft'),
          Box('obi', 'body', [-4.3, 11.4, -2.4], [4.3, 13.6, 2.4], 'rd'),
          Box('obi_knot', 'body', [-1.4, 11.6, 2.3], [1.4, 13.4, 3.4], 'rd')]
    # 袴（hem）: 上は細く、裾で広がる
    up = Box('hakama_up', 'hem', [-4.3, 6.0, -2.5], [4.3, 11.8, 2.5], 'hk')
    lo = Box('hakama_lo', 'hem', [-5.0, 0.9, -3.0], [5.0, 6.4, 3.0], 'hk')
    for f in ('north', 'south', 'east', 'west'):
        draw(lo, f, bolt, P)
    b += [up, lo,
          Box('pleat_f', 'hem', [-0.4, 1.0, -3.2], [0.4, 11.4, -2.4], 'hk'),
          Box('pleat_b', 'hem', [-0.4, 1.0, 2.4], [0.4, 11.4, 3.2], 'hk')]
    # 蓑: 肩から肘まで広がり、背は腰まで
    mino = Box('mino', 'body', [-6.0, 17.2, -3.0], [6.0, 21.2, 3.2], 'st')
    top = Box('mino_top', 'body', [-4.8, 20.8, -2.7], [4.8, 22.4, 2.9], 'st')
    back = Box('mino_back', 'body', [-5.2, 12.6, 2.2], [5.2, 17.6, 3.4], 'st')
    for x in (mino, back):
        for f in ('north', 'south', 'east', 'west'):
            draw(x, f, straw, P)
    b += [mino, top, back]
    # 腕（袖は藍、手は白い）
    b += arm(PV, 'L', 'ki', 'sk', w=2.7, cuff='ft')
    b += arm(PV, 'R', 'ki', 'sk', w=2.7, cuff='ft')
    # 左手: 紐で提げた瓢箪
    hx, hy, hz = PV['prop_l']
    cx = (PV['foreL'][0] + hx) / 2 + 0.6
    b += [Box('gourd_cord', 'prop_l', [cx - 0.25, hy - 2.8, hz - 0.25], [cx + 0.25, hy - 0.4, hz + 0.25], 'rd'),
          Box('gourd_top', 'prop_l', [cx - 1.0, hy - 4.8, hz - 1.0], [cx + 1.0, hy - 2.6, hz + 1.0], 'gd'),
          Box('gourd_waist', 'prop_l', [cx - 0.7, hy - 5.2, hz - 0.7], [cx + 0.7, hy - 4.6, hz + 0.7], 'rd'),
          Box('gourd_bot', 'prop_l', [cx - 1.6, hy - 8.4, hz - 1.6], [cx + 1.6, hy - 5.0, hz + 1.6], 'gd')]
    # 右手: 薬草の束（茎を握り、葉が上へ開く。葉は 2 枚の板を十字に）
    rx, ry, rz = PV['prop_r']
    qx = (PV['foreR'][0] + rx) / 2 - 0.6
    b += [Box('herb_stem', 'prop_r', [qx - 0.5, ry - 2.6, rz - 0.5], [qx + 0.5, ry + 2.6, rz + 0.5], 'lf'),
          Box('herb_tie', 'prop_r', [qx - 0.7, ry + 1.2, rz - 0.7], [qx + 0.7, ry + 1.8, rz + 0.7], 'rd'),
          Box('herb_leaf_a', 'prop_r', [qx - 1.8, ry + 2.4, rz - 0.3], [qx + 1.8, ry + 5.4, rz + 0.3], 'lf'),
          Box('herb_leaf_b', 'prop_r', [qx - 0.3, ry + 2.4, rz - 1.8], [qx + 0.3, ry + 5.4, rz + 1.8], 'lf')]
    # 頭: 顔・結い髪と簪・菅笠と顎紐
    b.append(face_box(FACE, P, mat='hr'))
    b += [Box('bun', 'head', [-1.8, 24.6, 3.8], [1.8, 28.0, 5.8], 'hr'),
          Box('pin_l', 'head', [1.6, 26.6, 4.4], [3.4, 27.0, 4.8], 'rd'),
          Box('side_l', 'head', [3.8, 22.2, -3.4], [4.5, 27.2, 1.0], 'hr'),
          Box('cord_l', 'head', [3.9, 21.4, -2.6], [4.4, 29.0, -2.0], 'rd')]
    k1 = Box('kasa_brim', 'head', [-8.0, 29.0, -8.0], [8.0, 29.8, 8.0], 'st')
    k2 = Box('kasa_2', 'head', [-5.6, 29.7, -5.6], [5.6, 30.9, 5.6], 'st')
    k3 = Box('kasa_3', 'head', [-3.2, 30.8, -3.2], [3.2, 32.0, 3.2], 'st')
    k4 = Box('kasa_tip', 'head', [-1.0, 31.9, -1.0], [1.0, 32.8, 1.0], 'rd')
    for x in (k1, k2, k3):
        draw(x, 'up', kasa_weave, P)
        draw(x, 'down', kasa_weave, P)
    b += [k1, k2, k3, k4,
          Box('kasa_ring', 'head', [-4.4, 28.6, -4.4], [4.4, 29.1, 4.4], 'st')]
    return pair(b, ('pin_l', 'side_l', 'cord_l'))


if __name__ == '__main__':
    run(NAME, model(), MATS)
