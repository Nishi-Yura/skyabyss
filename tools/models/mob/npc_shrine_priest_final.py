# -*- coding: utf-8 -*-
"""社の祭司（npc_shrine_priest）の箱の模型（12/02、手順 1 のラフ。組 npc15）。
  python -I tools/models/mob/npc_shrine_priest_final.py <出力フォルダ>
都の西の「四巨神の社」の祭司（doc 35 の 163・263 行）。転生の台座と周回の誓いを預かり、物静かに話す。前は -Z。骨は今の geo のまま。
形: 後ろへ傾いた高い黒の烏帽子 / くるぶしまでの白い上衣と、裾から出る臙脂の袴（脚の箱は無く足先だけ。語り部と同じ）/
肩から垂れる幅広の袖 / 胸と背に四巨神の四つの菱を描いた前垂れ / 右手で前へ差し出す紙垂の祓い串 / 左手の数珠。
色: 上衣は生成りの白 / 袴と襟は臙脂 / 帯と前垂れは砂色 / 烏帽子は黒漆 / 四つの菱は四巨神の色（藍・苔・朱・金）。光る所はない。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, seg  # noqa: E402
from ash_kit import draw  # noqa: E402
from npc_ember_kit import pivots, mir, pair, M, face_box, run, arm  # noqa: E402

NAME = 'npc_shrine_priest'
PV = pivots(NAME)

MATS = {
    'wh': M('#7a7464', '#fbf8ec', 'cloth', 0.3),     # 白い上衣
    'hk': M('#260c0e', '#9a4a48', 'cloth', 0.3),     # 臙脂の袴
    'sd': M('#5a4a34', '#e0cca8', 'cloth', 0.3),     # 砂色の帯・前垂れ
    'eb': M('#060608', '#4a4a58', 'metal', 0.3),     # 黒漆の烏帽子
    'pp': M('#9a9a96', '#ffffff', 'plain', 0.1),     # 紙垂
    'wd': M('#3a2410', '#c09a64', 'wood', 0.4),
    'bd': M('#1a0e0a', '#7a4a38', 'plain', 0.3),     # 数珠
    'sk': M('#7a5040', '#f6d4b8', 'plain', 0.2),
    'hr': M('#0c0a0a', '#3a3434', 'hair', 0.3),
    'bt': M('#1a1410', '#6a5a48', 'leather', 0.4),   # 浅沓
}

P = {'h': '#1c1818', 's': '#f2cfb2', 'l': '#cfa688', 'b': '#2a2222', 'e': '#2a2020', 'n': '#d8b294',
     'm': '#a05a50', 'g': '#4a3a36'}

# 伏せた目・細い眉・穏やかな口・顎の小さな髭（上の 2 行は烏帽子の下）
FACE = [
    'hhhhhhhhhhhhhhhh',
    'hhhhhhhhhhhhhhhh',
    'hh' + 's' * 12 + 'hh',
    'hs' + 's' * 12 + 'sh',
    'hs' + 'sbbbs' + 'ss' + 'sbbbs' + 'sh',
    'hs' + 's' * 12 + 'sh',
    'hs' + 'seeel' + 'ss' + 'leees' + 'sh',
    'hs' + 's' * 12 + 'sh',
    'hs' + 'sssss' + 'nn' + 'sssss' + 'sh',
    'h' + 's' * 6 + 'nn' + 's' * 6 + 'h',
    's' * 16,
    's' * 5 + 'lmmmml' + 's' * 5,
    's' * 16,
    's' * 6 + 'gggg' + 's' * 6,
    's' * 7 + 'gg' + 's' * 7,
    's' * 16,
]

# 四巨神の四つの菱（藍・苔・朱・金）。前垂れの面に縦へ並べる
MARK = {'1': '#3a5ab0', '2': '#5a8a3a', '3': '#d0502a', '4': '#e8b840', 'k': '#5a4a34', 'R': '#fff4dc'}


def head():
    b = [face_box(FACE, P)]
    b += [
        Box('hair_back', 'head', [-4.3, 22.2, 3.6], [4.3, 28.4, 4.4], 'hr'),
        Box('hair_l', 'head', [3.8, 24.0, -2.2], [4.3, 28.4, 3.8], 'hr'),
        # 烏帽子: 頭と同じ幅の台と、横に薄く前後に深い山を 3 節、後ろへ反らせて細らせる
        Box('cap_base', 'head', [-4.05, 27.6, -4.05], [4.05, 30.0, 4.05], 'eb'),
        Box('cap_a', 'head', [-2.4, 29.4, -3.2], [2.4, 33.0, 3.8], 'eb', rot=[-16, 0, 0], pivot=[0, 29.6, 0]),
        Box('cap_b', 'head', [-1.9, 32.6, -2.4], [1.9, 35.8, 3.0], 'eb', rot=[-26, 0, 0], pivot=[0, 29.6, 0]),
        Box('cap_c', 'head', [-1.4, 35.4, -1.4], [1.4, 37.6, 2.0], 'eb', rot=[-38, 0, 0], pivot=[0, 29.6, 0]),
        Box('cap_fold', 'head', [-2.0, 33.6, -3.0], [2.0, 34.8, -1.6], 'eb', rot=[-26, 0, 0], pivot=[0, 29.6, 0]),
        Box('cord_l', 'head', [4.0, 22.0, -1.0], [4.5, 27.8, -0.2], 'pp'),
    ]
    by = {x.name: x for x in b}
    for nm in ('cap_a', 'cap_b'):
      for f in ('north', 'south', 'east', 'west'):
        draw(by[nm], f, lambda x, y, w, h: 'R' if x in (0, w - 1) else '.', {'R': '#7a7a8c'})
    return pair(b, ('hair_l', 'cord_l'))


def stole(face):
    def fn(x, y, w, h):
        if x in (0, w - 1):
            return 'R'
        cx, step = w // 2, h // 4
        k = y // step
        dy = y - (k * step + step // 2)
        if k < 4 and abs(x - cx) + abs(dy) <= 1 and abs(x - cx) <= 1:
            return str(k + 1)
        return '.'
    return fn


def body():
    b = [
        Box('torso', 'body', [-4.2, 11.8, -2.2], [4.2, 21.7, 2.2], 'wh'),
        # 臙脂の襟（前で V に合わせる）
        Box('collar', 'body', [-3.0, 19.6, -2.6], [3.0, 22.0, 2.6], 'hk'),
        Box('sash', 'body', [-4.5, 11.2, -2.6], [4.5, 13.2, 2.6], 'sd'),
        # 胸と背の前垂れ（四つの菱）
        Box('stole_f', 'body', [-1.4, 7.0, -3.0], [1.4, 19.8, -2.5], 'sd'),
        Box('stole_b', 'body', [-1.4, 7.0, 2.5], [1.4, 19.8, 3.0], 'sd'),
        # くるぶしまでの裾: 臙脂の袴（下ほど広がる）と白い上衣の前後の身頃（hem で揺れる）
        Box('hakama', 'hem', [-4.4, 4.2, -2.5], [4.4, 11.6, 2.5], 'hk'),
        Box('hakama_lo', 'hem', [-4.9, 0.6, -3.0], [4.9, 4.6, 3.0], 'hk'),
        Box('robe_f_l', 'hem', [0.4, 3.0, -2.9], [4.7, 11.8, -2.3], 'wh'),
        Box('robe_back', 'hem', [-4.7, 1.6, 2.3], [4.7, 11.8, 2.9], 'wh'),
        Box('robe_side_l', 'hem', [4.3, 3.0, -2.6], [4.8, 11.8, 2.6], 'wh'),
    ]
    by = {x.name: x for x in b}
    draw(by['collar'], 'north', lambda x, y, w, h: 'w' if abs(x - (w - 1) / 2) < (h - y) * 0.9 - 1 else '.', {'w': '#fbf8ec'})
    draw(by['stole_f'], 'north', stole('north'), MARK)
    draw(by['stole_b'], 'south', stole('south'), MARK)
    for nm, f in (('robe_f_l', 'north'), ('robe_back', 'south'), ('hakama_lo', 'north'), ('hakama_lo', 'south')):
        draw(by[nm], f, lambda x, y, w, h: 'T' if y >= h - 1 else '.', {'T': '#e0cca8'})
    b = pair(b, ('robe_f_l', 'robe_side_l'))
    # 足先だけ（脚の箱は無い。歩くと裾から前後へ出る）
    ft = Box('foot_l', 'legL', [0.3, 0.0, -3.6], [3.5, 1.4, 1.0], 'bt')
    b += [ft, mir(ft, 'foot_r')]
    return b


def arms():
    # 左腕: 下ろした手に数珠。肩から垂れる幅広の袖
    b = arm(PV, 'L', 'wh', 'sk', w=3.2)
    hx, hy, hz = PV['prop_l']
    cx = (PV['foreL'][0] + hx) / 2 + 0.6
    b += [
        Box('wide_sleeve_l', 'foreL', [cx - 1.9, 9.6, hz - 1.4], [cx + 1.9, 16.4, hz + 4.2], 'wh'),
        Box('sleeve_trim_l', 'foreL', [cx - 2.0, 9.4, hz - 1.5], [cx + 2.0, 10.4, hz + 4.3], 'hk'),
        Box('beads', 'prop_l', [cx - 0.5, hy - 4.2, hz - 1.0], [cx + 0.5, hy - 1.2, hz + 0.2], 'bd'),
        Box('bead_tassel', 'prop_l', [cx - 0.4, hy - 5.6, hz - 0.8], [cx + 0.4, hy - 4.2, hz], 'sd'),
    ]
    # 右腕: 前へ曲げて祓い串を差し出す。袖は前腕から下へ垂れる
    b += arm(PV, 'R', 'wh', 'sk', w=3.2)
    hx, hy, hz = PV['prop_r']
    ex, ey, ez = PV['foreR']
    cx = (ex + hx) / 2 - 0.6
    b += [
        Box('wide_sleeve_r', 'foreR', [cx - 1.9, 9.8, hz + 0.4], [cx + 1.9, 15.6, ez + 1.6], 'wh'),
        Box('sleeve_trim_r', 'foreR', [cx - 2.0, 9.6, hz + 0.3], [cx + 2.0, 10.6, ez + 1.7], 'hk'),
        # 祓い串: 手から前上へ傾く柄と、先に下がる紙垂（左右 2 枚ずつ、ジグザグは絵で）
        seg('wand', 'prop_r', [cx, hy - 1.6, hz + 0.8], [cx, hy + 12.4, hz - 3.6], 0.9, 0.9, 'wd'),
    ]
    tx, ty, tz = cx, hy + 12.4, hz - 3.6
    for i, (dx, dz, ln) in enumerate(((-1.3, -0.2, 6.0), (1.3, -0.2, 6.6), (-1.0, 0.9, 5.2), (1.0, 0.9, 5.6))):
        p = Box(f'shide{i}', 'prop_r', [tx + dx - 0.8, ty - ln, tz + dz - 0.15], [tx + dx + 0.8, ty - 0.2, tz + dz + 0.15], 'pp')
        for f in ('north', 'south'):
            draw(p, f, lambda x, y, w, h: 'k' if (y // 2) % 2 == x % 2 and y > 0 else '.', {'k': '#bcbcb8'})
        b.append(p)
    b.append(Box('wand_tie', 'prop_r', [tx - 0.7, ty - 1.0, tz - 0.7], [tx + 0.7, ty + 0.2, tz + 0.7], 'hk'))
    return b


def model():
    return head() + body() + arms()


if __name__ == '__main__':
    run(NAME, model(), MATS)
