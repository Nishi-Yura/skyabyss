# -*- coding: utf-8 -*-
"""測量士ハヤセ（npc_survivor_salt）の箱の模型（12/02、手順 1 のラフ。組 npc17）。
  python -I tools/models/mob/npc_survivor_salt_final.py <出力フォルダ>
前の探掘隊の生き残り。深淵の塩の層の野営に残り、割れた地図を抱えている痩せた測量士（doc 36 の 8 章）。
形: 日除けの垂れ布の付いた砂色の帽子（後ろと横へ垂れる）/ 丸い眼鏡と困った眉 / 右手で地に立てた三脚と真鍮の測り器（遠目の影の主役）/
左手に胸の前で抱える割れた地図の板 / 膝までの青灰の外套、裾に塩がこびりつく / 胸を斜めに渡る革帯と腰の手帳。
色: 外套は藍がかった青（灰の隊長トウヤの灰と赤から離す）、帯は革、帽子の鉢巻は煉瓦色、帽子と襟巻は砂色、三脚は木と真鍮、裾の塩は白。光る所はなし。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, seg  # noqa: E402
from ash_kit import draw  # noqa: E402
from npc_ember_kit import M, arm, legs, face_box, pair, pivots, rod_x, run  # noqa: E402

NAME = 'npc_survivor_salt'
PV = pivots(NAME)

MATS = {
    'co': M('#142036', '#6a8cc0'),               # 青灰の外套
    'sa': M('#4a1a10', '#b8604a'),               # 煉瓦色の帯
    'sc': M('#5a4a34', '#e2d4b0'),               # 砂色の帽子・襟巻
    'sk': M('#6a4028', '#d8a47c', 'plain', 0.2),
    'hr': M('#3a200e', '#a0663a', 'hair', 0.5),
    'tr': M('#1a1c22', '#5a5e6a'),
    'bt': M('#140e0a', '#5a4434', 'leather', 0.5),
    'lt': M('#2a1a0e', '#8a6038', 'leather', 0.5),
    'wd': M('#2a1a0c', '#9a7044', 'wood', 0.5),
    'br': M('#4a3010', '#f0c870', 'metal', 0.4),
    'pp': M('#6a6048', '#efe6cc', 'plain', 0.2),  # 地図の紙
    'sl': M('#8a9296', '#ffffff', 'stone', 0.5),  # 塩のこびりつき
}

P = {'h': '#5a3418', 'H': '#7e4e2a', 's': '#c89470', 'd': '#9a6a4a', 'g': '#3a2416', 'L': '#e8f4f8', 'k': '#1e1814',
     'b': '#4a2a14', 'm': '#7a3e30', 'w': '#f4f6f6', 'W': '#d6dcde', 'r': '#7a2e22', 'R': '#a84a36', 'i': '#3a4a6a',
     'c': '#6a5a3a', 'x': '#2a1a10'}


def sym(left):
    """左 8 字から左右対称の 16 字"""
    assert len(left) == 8, left
    return left + left[::-1]


FACE = [
    sym('hhhhhhhh'),
    sym('hhhhhhhh'),
    sym('hhhhhhhh'),
    sym('hHhhHhhH'),
    sym('hssHssss'),
    sym('ssssssbb'),      # 困った眉: 内側が上がる
    sym('sbbbbbss'),
    sym('sggggggs'),
    'sgLkLLggggLLkLgs',   # 丸い眼鏡と真ん中の橋
    sym('sggggggs'),
    sym('ssssssds'),
    sym('sssssssd'),
    sym('ssssssss'),
    sym('sssssmmm'),
    sym('ssssmsss'),
    sym('dsssssss'),
]


def crust(x, y, w, h):
    """裾の塩: 下の縁から上へ、白い塊がでこぼこに這い上がる（決まった形、乱数なし）"""
    top = h - 2 - (2 if x % 5 in (1, 2) else 0) - (1 if x % 7 == 4 else 0)
    if y >= top:
        return 'w' if (x + y) % 3 else 'W'
    return '.'


def bando(f):
    """胸を斜めに渡る革帯（前は左肩から右腰、背は逆）"""
    def fn(x, y, w, h):
        xx = x if f == 'north' else w - 1 - x
        d = xx - (w - 1) + y * 0.85
        if abs(d) < 1.3:
            return 'x'
        if abs(d) < 1.9:
            return 'c'
        return '.'
    return fn


def map_art(x, y, w, h):
    """割れた地図: 紙に青い等高線と赤い道、斜めの割れ目"""
    if abs(x - y * 1.1 - 1) < 0.6:
        return 'x'                               # 割れ目
    if x in (0, w - 1) or y in (0, h - 1):
        return 'c'
    if (x * 2 + y * 3) % 7 == 0 and 1 < x < w - 2:
        return 'i'
    if y == h // 2 + (x % 3 == 0) and x > 3:
        return 'r'
    return '.'


def model():
    b = legs('tr', 'bt', boot_top=4.0)
    torso = Box('torso', 'body', [-4.2, 11.8, -2.2], [4.2, 21.6, 2.2], 'co')
    for f in ('north', 'south'):
        draw(torso, f, bando(f), P)
    b += [torso,
          Box('belt', 'body', [-4.4, 11.6, -2.5], [4.4, 12.8, 2.5], 'lt'),
          Box('coat_lo', 'hem', [-4.5, 5.2, -2.6], [4.5, 12.0, 2.6], 'co'),
          Box('coat_rim', 'hem', [-4.6, 4.6, -2.7], [4.6, 5.6, 2.7], 'sl')]
    lo = b[-2]
    for f in ('north', 'south', 'east', 'west'):
        draw(lo, f, crust, P)
    # 前の合わせ（外套の前が割れる）と帯の結び
    b += [Box('placket', 'hem', [-0.5, 5.0, -2.9], [0.5, 12.0, -2.5], 'sa'),
          Box('book', 'body', [3.4, 9.6, -1.6], [4.9, 12.6, 1.4], 'lt'),
          Box('book_b', 'body', [-4.9, 9.6, -1.4], [-3.4, 12.6, 1.6], 'lt')]
    # 襟巻（首に巻き、前と後ろへ端を垂らす）
    b += [Box('scarf', 'body', [-4.4, 20.4, -2.7], [4.4, 22.0, 2.7], 'sc'),
          Box('scarf_tail_f', 'body', [1.4, 15.6, -2.9], [3.0, 20.6, -2.3], 'sc'),
          Box('scarf_tail_b', 'body', [-3.0, 16.4, 2.3], [-1.4, 20.6, 2.9], 'sc')]
    # 腕
    b += arm(PV, 'L', 'co', 'sk', w=2.8, cuff='sc')
    b += arm(PV, 'R', 'co', 'sk', w=2.8, cuff='sc')
    # 右手: 地に立てた三脚と真鍮の測り器
    rx, ry, rz = PV['prop_r']
    cx = (PV['foreR'][0] + rx) / 2 - 0.6
    top = (cx, ry + 1.4, rz)
    b += [Box('inst', 'prop_r', [cx - 1.3, ry + 1.2, rz - 1.3], [cx + 1.3, ry + 2.8, rz + 1.3], 'br'),
          Box('scope', 'prop_r', [cx - 0.7, ry + 2.7, rz - 3.4], [cx + 0.7, ry + 4.1, rz + 2.0], 'br'),
          Box('scope_cap', 'prop_r', [cx - 0.9, ry + 2.5, rz - 3.9], [cx + 0.9, ry + 4.3, rz - 3.3], 'wd'),
          Box('inst_dial', 'prop_r', [cx - 1.0, ry + 4.0, rz - 0.4], [cx + 1.0, ry + 4.6, rz + 1.0], 'wd')]
    for k, foot in enumerate(((cx - 3.0, 0.0, rz - 3.0), (cx + 2.2, 0.0, rz - 3.4), (cx - 1.8, 0.0, rz + 3.6))):
        b.append(seg(f'tri{k}', 'prop_r', list(top), list(foot), 0.9, 0.9, 'wd'))
        b.append(Box(f'tri_foot{k}', 'prop_r', [foot[0] - 0.6, 0.0, foot[2] - 0.6], [foot[0] + 0.6, 0.9, foot[2] + 0.6], 'br'))
    # 左手: 胸の前で抱える割れた地図の板（奥の縁を上げて読む）
    lx, ly, lz = PV['prop_l']
    rb = dict(rot=[-62, 0, 0], pivot=[lx, ly + 0.9, lz + 1.0])
    board = Box('board', 'prop_l', [lx - 6.0, ly + 0.6, lz - 5.0], [lx + 1.6, ly + 1.2, lz + 1.0], 'wd', **rb)
    paper = Box('map', 'prop_l', [lx - 5.6, ly + 0.2, lz - 4.6], [lx + 1.2, ly + 1.6, lz + 0.6], 'pp', **rb)
    for f in ('up', 'down'):
        draw(paper, f, map_art, P)
    clip = Box('clip', 'prop_l', [lx - 3.0, ly + 0.0, lz + 0.0], [lx - 1.4, ly + 1.8, lz + 1.2], 'br', **rb)
    b += [board, paper, clip]
    # 頭: 顔・髪・日除けの帽子（垂れ布は頭の幅の内）
    b.append(face_box(FACE, P, mat='hr'))
    b += [Box('cap', 'head', [-4.4, 28.2, -4.4], [4.4, 31.2, 4.4], 'sc'),
          Box('cap_crown', 'head', [-3.6, 31.0, -3.6], [3.6, 31.8, 3.6], 'sc'),
          Box('cap_band', 'head', [-4.5, 28.2, -4.5], [4.5, 29.0, 4.5], 'sa'),
          Box('cap_bill', 'head', [-4.3, 28.2, -6.6], [4.3, 28.9, -4.4], 'sc'),
          Box('flap_back', 'head', [-4.6, 23.2, 4.2], [4.6, 28.6, 4.9], 'sc'),
          Box('flap_l', 'head', [4.2, 24.2, -0.6], [4.9, 28.6, 4.9], 'sc')]
    return pair(b, ('flap_l',))


if __name__ == '__main__':
    run(NAME, model(), MATS)
