# -*- coding: utf-8 -*-
"""旅の番（npc_perch_keeper）の箱の模型（12/02、手順 1 のラフ。組 npc15）。
  python -I tools/models/mob/npc_perch_keeper_final.py <出力フォルダ>
都の西門の内「子の止まり木」の番の男（doc 35 の 23・162 行・doc 38）。巨神の子を止まり木から呼び、乗り物と笛を預かる。前は -Z。骨は今の geo のまま。
形: 耳当て付きの革の風帽と額に上げた風よけの眼鏡 / 首に巻いた空色の襟巻き（後ろへ垂れる）/ 膝までの両前の旅の外套 /
前へ上げた左手（厚い革の手袋）に頭より高い T 字の止まり木の竿 / 右手に角の呼び笛/ 背に斜めの海図の筒。
色: 外套は鉛色の青 / 襟巻きは空色 / 風帽・手袋・筒は飴色の革 / 眼鏡は真鍮。光る所はない。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, seg  # noqa: E402
from ash_kit import draw  # noqa: E402
from npc_ember_kit import pivots, mir, pair, M, legs, face_box, run, arm  # noqa: E402

NAME = 'npc_perch_keeper'
PV = pivots(NAME)

MATS = {
    'ct': M('#181c24', '#6c7a8c', 'cloth', 0.3),     # 外套（鉛色の青）
    'sc': M('#3a5468', '#e2f0f8', 'cloth', 0.3),     # 襟巻き（空色）
    'lt': M('#2a180c', '#c8945c', 'leather', 0.4),   # 飴色の革
    'br': M('#3a2608', '#f4d27a', 'metal', 0.4),     # 真鍮
    'gs': M('#1a2a30', '#9ad0e0', 'plain', 0.2),     # 眼鏡の硝子
    'wd': M('#24160a', '#9a7044', 'wood', 0.4),      # 竿
    'hn': M('#5a4c38', '#f4ead4', 'plain', 0.3),     # 角の笛
    'sk': M('#6a4028', '#e0a878', 'plain', 0.2),
    'pn': M('#14161c', '#4a4c56', 'cloth', 0.3),
    'bt': M('#100a06', '#4a3020', 'leather', 0.5),
}

P = {'h': '#8a6440', 'g': '#c8c8c4', 's': '#dca476', 'l': '#b07c52', 'b': '#8a8884', 'e': '#2a3640',
     'k': '#a0704c', 'n': '#c08c62', 'm': '#6a3a2a', 't': '#b89070'}

# 目を細めた日焼けの顔、灰色の揉み上げと眉、口の周りの無精髭（上の 4 行は風帽の下）
FACE = [
    'hhhhhhhhhhhhhhhh',
    'hhhhhhhhhhhhhhhh',
    'hhhhhhhhhhhhhhhh',
    'hh' + 's' * 12 + 'hh',
    'hg' + 'bbbb' + 'ssss' + 'bbbb' + 'gh',
    'hg' + 'ssss' + 'ssss' + 'ssss' + 'gh',
    'hg' + 'kees' + 'ssss' + 'seek' + 'gh',
    'hg' + 'lsss' + 'ssss' + 'sssl' + 'gh',
    'hg' + 'ssss' + 'snns' + 'ssss' + 'gh',
    'hg' + 'ssss' + 'nnnn' + 'ssss' + 'gh',
    'hg' + 'ksss' + 'ssss' + 'sssk' + 'gh',
    'gg' + 'sttt' + 'tttt' + 'ttts' + 'gg',
    'gg' + 'sttt' + 'mmmm' + 'ttts' + 'gg',
    'gg' + 'stts' + 'tttt' + 'stts' + 'gg',
    'ss' + 'ssst' + 'tttt' + 'tsss' + 'ss',
    's' * 16,
]


def head():
    b = [face_box(FACE, P)]
    # 革の風帽（頭を包む・頂の縫い目の帯・耳当て）と額の眼鏡
    b += [
        Box('cap', 'head', [-4.4, 26.4, -4.4], [4.4, 30.2, 4.4], 'lt'),
        Box('cap_back', 'head', [-4.4, 22.4, 2.6], [4.4, 26.6, 4.4], 'lt'),
        Box('cap_seam', 'head', [-0.7, 29.8, -4.6], [0.7, 30.8, 4.6], 'lt'),
        Box('flap_l', 'head', [4.0, 22.0, -2.4], [4.9, 27.0, 2.8], 'lt'),
        Box('goggle_band', 'head', [-4.6, 27.4, -4.6], [4.6, 28.4, 4.6], 'lt'),
        Box('goggle_l', 'head', [0.6, 27.0, -5.4], [3.2, 29.0, -4.4], 'br'),
        Box('lens_l', 'head', [1.0, 27.4, -5.6], [2.8, 28.6, -5.3], 'gs'),
    ]
    by = {x.name: x for x in b}
    draw(by['flap_l'], 'east', lambda x, y, w, h: 'w' if y in (0, h - 1) or x in (0, w - 1) else '.', {'w': '#f4e0b8'})
    draw(by['cap'], 'north', lambda x, y, w, h: 'w' if y == h - 1 else '.', {'w': '#f4e0b8'})
    return pair(b, ('flap_l', 'goggle_l', 'lens_l'))


def body():
    b = [
        Box('torso', 'body', [-4.2, 11.8, -2.2], [4.2, 21.7, 2.2], 'ct'),
        # 両前の打ち合わせ（左に重ね、真鍮の釦 2 列）
        Box('lapel', 'body', [-1.2, 12.4, -2.6], [3.6, 20.4, -2.1], 'ct'),
        # 襟巻き（首を一巻き・前の結び・後ろの垂れは体に付ける）
        Box('scarf', 'body', [-3.6, 19.6, -2.8], [3.6, 21.9, 2.8], 'sc'),
        Box('scarf_knot', 'body', [-2.2, 17.6, -3.2], [-0.4, 20.4, -2.6], 'sc'),
        Box('scarf_tail', 'body', [0.6, 13.6, 2.3], [2.8, 20.6, 3.0], 'sc', rot=[0, 0, -8], pivot=[1.6, 20.6, 2.6]),
        Box('belt', 'body', [-4.4, 11.4, -2.5], [4.4, 12.6, 2.5], 'lt'),
        Box('buckle', 'body', [-1.0, 11.2, -2.8], [1.0, 12.8, -2.4], 'br'),
        # 膝までの外套の裾（前後とも左右に割れ、脚の骨に付けて脚と一緒に振れる。脚が裾を突き抜けないように）
        Box('coat_l', 'legL', [0.0, 4.4, -2.6], [4.5, 11.8, 2.7], 'ct'),
        # 背の海図の筒（右の腰から左の肩へ斜め）と革の帯
        Box('chart_tube', 'prop_back', [-1.2, 10.0, 2.6], [1.2, 23.0, 5.0], 'lt', rot=[0, 0, 30], pivot=[0, 16.0, 3.8]),
        Box('chart_cap', 'prop_back', [-1.4, 22.6, 2.4], [1.4, 24.0, 5.2], 'br', rot=[0, 0, 30], pivot=[0, 16.0, 3.8]),
        Box('chart_cap2', 'prop_back', [-1.4, 9.0, 2.4], [1.4, 10.4, 5.2], 'br', rot=[0, 0, 30], pivot=[0, 16.0, 3.8]),
    ]
    by = {x.name: x for x in b}
    draw(by['lapel'], 'north', lambda x, y, w, h: 'o' if x in (1, w - 2) and y % 4 == 2 else ('R' if x == 0 else '.'),
         {'o': '#f4d27a', 'R': '#a8b8cc'})
    for nm in ('coat_l',):
        for f in ('north', 'south', 'east', 'west'):
            draw(by[nm], f, lambda x, y, w, h: 'T' if y >= h - 2 else '.', {'T': '#a8b8cc'})
    draw(by['scarf_tail'], 'south', lambda x, y, w, h: 'k' if y >= h - 2 else ('s' if y % 3 == 0 else '.'), {'k': '#3a5468', 's': '#bcd4e4'})
    b = pair(b, ('coat_l',))
    b += legs('pn', 'bt', boot_top=5.6)
    return b


def arms():
    # 左腕: 前へ上げた厚い革の手袋で、頭より高い T 字の止まり木の竿を立てて持つ（左腕は動きがほぼ無いので竿が揺れない）
    b = arm(PV, 'L', 'ct', 'lt', cuff=None, hand=False)
    hx, hy, hz = PV['prop_l']
    cx = (PV['foreL'][0] + hx) / 2 + 0.6
    b += [
        seg('gauntlet_l', 'foreL', [cx, hy + 0.2, hz + 3.4], [cx, hy + 0.3, hz + 0.6], 3.4, 3.4, 'lt'),
        Box('hand_l', 'prop_l', [cx - 1.3, hy - 1.4, hz - 1.4], [cx + 1.3, hy + 1.2, hz + 1.0], 'lt'),
        Box('pole', 'prop_l', [cx - 0.5, 0.4, hz - 0.5], [cx + 0.5, 32.0, hz + 0.5], 'wd'),
        Box('perch', 'prop_l', [cx - 3.2, 31.4, hz - 0.6], [cx + 3.2, 32.6, hz + 0.6], 'wd'),
        Box('perch_end_a', 'prop_l', [cx - 3.6, 31.0, hz - 0.8], [cx - 2.8, 33.0, hz + 0.8], 'lt'),
        Box('perch_end_b', 'prop_l', [cx + 2.8, 31.0, hz - 0.8], [cx + 3.6, 33.0, hz + 0.8], 'lt'),
        Box('perch_wrap', 'prop_l', [cx - 0.8, 30.4, hz - 0.8], [cx + 0.8, 31.6, hz + 0.8], 'lt'),
        Box('pole_foot', 'prop_l', [cx - 0.7, 0.0, hz - 0.7], [cx + 0.7, 1.0, hz + 0.7], 'br'),
    ]
    # 右腕: 下ろした手に角の呼び笛（話すときに腕が上がり、笛を差し出す形になる）
    b += arm(PV, 'R', 'ct', 'lt', cuff='lt')
    hx, hy, hz = PV['prop_r']
    cx = (PV['foreR'][0] + hx) / 2 - 0.6
    b += [
        seg('horn0', 'prop_r', [cx, hy - 0.6, hz + 0.4], [cx, hy - 0.2, hz - 2.6], 1.6, 1.6, 'hn'),
        seg('horn1', 'prop_r', [cx, hy - 0.3, hz - 2.4], [cx, hy + 1.4, hz - 4.0], 1.2, 1.2, 'hn'),
        Box('horn_band', 'prop_r', [cx - 0.9, hy - 1.4, hz - 1.8], [cx + 0.9, hy + 0.2, hz - 1.0], 'br'),
        Box('cord', 'prop_r', [cx - 0.2, hy - 3.6, hz - 0.2], [cx + 0.2, hy - 1.4, hz + 0.2], 'sc'),
    ]
    return b


def model():
    return head() + body() + arms()


if __name__ == '__main__':
    run(NAME, model(), MATS)
