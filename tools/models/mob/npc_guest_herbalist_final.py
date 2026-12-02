# -*- coding: utf-8 -*-
"""薬草摘みの老婆（npc_guest_herbalist）の箱の模型（12/02、手順 1 のラフ。組 npc07）。
  python -I tools/models/mob/npc_guest_herbalist_final.py <出力フォルダ>
南の通りの薬草の家の老婆。鍋をかき回す腕はもうなく、誰かの煮た薬を見たがる（町の頼み ch4_herbs）。前は -Z。骨は今の geo のまま。
形: 少し前へ出た頭と丸い背（肩掛けの瘤）/ 顎の下で結んだ頭巾と後ろの髷の膨らみ / 編みの肩掛け / くるぶしまでの長い裾と前掛け /
左腕を前に曲げて提げた籠（摘んだ草が上へ出る）/ 右手の曲がった杖 / 腰の両脇に吊るした干し草の束。
色: 裾は苔の緑 / 頭巾は薄紫（乾かした花の色） / 肩掛けは焦げ茶 / 前掛けは生成り / 籠は麦わらの黄土 / 草は明るい緑。光る所はない。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box  # noqa: E402
from ash_kit import draw, rod_x  # noqa: E402
from npc07_kit import pair, mat, face, write  # noqa: E402

MATS = {
    'dr': mat('#1a2414', '#7a9060', 'cloth', 0.3),      # 苔の緑の裾
    'kc': mat('#2e1e30', '#c4a0c4', 'cloth', 0.3),      # 頭巾（薄紫）
    'sw': mat('#24160e', '#8a6446', 'cloth', 0.3),      # 肩掛け
    'ap': mat('#6a6050', '#f0e8d4', 'cloth', 0.3),      # 前掛け
    'bs': mat('#4a3410', '#e8c070', 'wood', 0.3),       # 籠
    'gr': mat('#0e2a0c', '#8ad060', 'plain', 0.3),      # 摘んだ草
    'dh': mat('#2a2410', '#a89a50', 'hair', 0.3),       # 干し草
    'sk': mat('#7a5240', '#ecc4a8', 'plain', 0.2),
    'hr': mat('#6a6a6a', '#f0f0ee', 'hair', 0.3),       # 白髪
    'wd': mat('#24160a', '#8a6236', 'wood', 0.4),
    'bt': mat('#140c08', '#5c4030', 'leather', 0.5),
}

P = {'s': '#e0b498', 'l': '#b8886c', 'g': '#d8d8d4', 'b': '#f0f0ec', 'e': '#3a4a30', 'n': '#c49478',
     'r': '#e09a88', 'm': '#8a4a3a'}

FACE = [
    'gggggggggggggggg',
    'gggggggggggggggg',
    'gggssssssssssggg',
    'gssssssssssssssg',
    'ssllllssssllllss',
    'ssssssssssssssss',
    'sbbbssssssssbbbs',
    'ssleesssssseelss',
    'slssssssssssssls',
    'sssssssnnsssssss',
    'srrsssnnnnsssrrs',
    'sslsssssssssslss',
    'ssssmssssssmssss',
    'sssssmmmmmmsssss',
    'ssssssssssssssss',
    'ssssssllllssssss',
]

DZ = -0.6  # 頭を少し前へ（丸い背）


def hd(x0, y0, z0, x1, y1, z1):
    return [x0, y0, z0 + DZ], [x1, y1, z1 + DZ]


def weave_fn(x, y, w, h):
    """籠の編み目（2 段ごとにずらした縦の筋）"""
    return 'k' if (x + (y // 2) * 2) % 4 == 0 else ('K' if y % 2 == 1 and x % 4 == 2 else '.')


WV = {'k': '#6a4a14', 'K': '#f0d080'}


def model():
    head = Box('head', 'head', *hd(-4, 21.6, -4, 4, 29.6, 4), 'sk')
    head.art['north'] = face(FACE, P)
    b = [
        head,
        # 頭巾: 頭の上と後ろ・両脇・額の折り返し・顎の下の結び目と垂れ・後ろの髷の膨らみ
        Box('kerchief', 'head', *hd(-4.4, 27.4, -4.3, 4.4, 30.4, 4.4), 'kc'),
        Box('kc_back', 'head', *hd(-4.4, 22.4, 3.6, 4.4, 27.6, 4.5), 'kc'),
        Box('kc_side_l', 'head', *hd(3.7, 21.8, -3.4, 4.45, 27.6, 4.4), 'kc'),
        Box('kc_fold', 'head', *hd(-4.6, 28.0, -4.7, 4.6, 29.0, -4.2), 'kc'),
        Box('knot', 'head', *hd(-1.2, 20.6, -4.6, 1.2, 22.0, -3.2), 'kc'),
        Box('knot_tail_l', 'head', *hd(0.2, 18.8, -4.4, 1.4, 20.8, -3.6), 'kc'),
        Box('chin_band_l', 'head', *hd(2.6, 21.0, -4.2, 4.0, 22.0, -2.8), 'kc'),
        Box('bun', 'hairB', *hd(-2.2, 25.0, 4.2, 2.2, 29.0, 6.6), 'kc'),
        Box('hair_l', 'head', *hd(3.6, 24.0, -3.6, 4.1, 27.6, -1.0), 'hr'),
        # 肩掛け（丸い背の瘤）と前の結び
        Box('shawl', 'body', [-5.0, 17.0, -2.6], [5.0, 21.8, 2.8], 'sw'),
        Box('hump', 'body', [-3.8, 16.6, 2.4], [3.8, 21.6, 4.0], 'sw'),
        Box('shawl_point', 'body', [-1.8, 15.0, -2.8], [1.8, 17.4, -2.3], 'sw'),
        # 胴・前掛け・長い裾（hem で揺れる、裾は広がる）
        Box('torso', 'body', [-4.1, 11.8, -2.1], [4.1, 21.4, 2.1], 'dr'),
        Box('bodice', 'body', [-2.8, 12.6, -2.45], [2.8, 16.6, -2.05], 'ap'),
        Box('sash', 'body', [-4.3, 11.8, -2.4], [4.3, 13.0, 2.4], 'sw'),
        Box('skirt', 'hem', [-4.5, 3.0, -2.7], [4.5, 12.2, 2.7], 'dr'),
        Box('skirt_lo', 'hem', [-4.9, 0.6, -3.1], [4.9, 3.4, 3.1], 'dr'),
        Box('apron', 'hem', [-3.2, 2.2, -3.25], [3.2, 12.0, -2.6], 'ap'),
        # 腰に吊るした干し草の束（左右）
        Box('herb_tie_l', 'body', [3.6, 11.4, -1.0], [5.0, 12.4, 0.6], 'sw'),
        Box('herb_l', 'body', [3.7, 7.4, -1.2], [4.9, 11.6, 0.8], 'dh'),
        # 腕: 袖・右の手
        Box('sleeve_l', 'armL', [4.1, 15.5, -1.5], [7.1, 21.6, 1.5], 'dr'),
        # 足: 裾から出る靴先
        Box('shoe_l', 'legL', [0.4, 0, -3.6], [3.4, 1.4, 1.2], 'bt'),
        Box('leg_l', 'legL', [0.6, 1.2, -1.4], [3.2, 6.0, 1.4], 'bt'),
    ]
    by = {x.name: x for x in b}
    draw(by['skirt_lo'], 'north', lambda x, y, w, h: 'k' if y == 1 else '.', {'k': '#c8c070'})
    draw(by['skirt_lo'], 'south', lambda x, y, w, h: 'k' if y == 1 else '.', {'k': '#c8c070'})
    draw(by['herb_l'], 'north', lambda x, y, w, h: 'k' if x % 2 == 0 and y > 1 else '.', {'k': '#5a7a2a'})
    b = pair(b)
    # 右腕はまっすぐ、手に曲がった杖（握りが前腕へ入る）
    b += [
        Box('fore_right', 'foreR', [-6.95, 10.3, -1.3], [-4.25, 15.6, 1.3], 'dr'),
        Box('hand_r', 'foreR', [-6.8, 9.6, -1.2], [-4.4, 10.6, 1.2], 'sk'),
        Box('cane_grip', 'prop_r', [-6.1, 9.4, -3.6], [-5.1, 10.6, 0.2], 'wd'),
        Box('cane_hook', 'prop_r', [-6.1, 10.4, -3.6], [-5.1, 11.8, -2.6], 'wd'),
        Box('cane', 'prop_r', [-6.1, 0.0, -3.6], [-5.1, 9.6, -2.6], 'wd'),
    ]
    # 左腕は前へ曲げて籠を提げる（籠の取っ手が前腕にかかる）
    hx = 5.6
    b += [
        rod_x('fore_left', 'foreL', (hx, 16.4, -0.3), (hx, 12.4, -4.3), 2.7, 2.7, 'dr'),
        Box('hand_l', 'foreL', [hx - 1.2, 11.2, -5.4], [hx + 1.2, 12.8, -3.8], 'sk'),
        Box('basket', 'prop_l', [hx - 2.6, 6.6, -7.0], [hx + 2.6, 10.0, -2.2], 'bs'),
        Box('basket_rim', 'prop_l', [hx - 2.8, 9.6, -7.2], [hx + 2.8, 10.4, -2.0], 'bs'),
        Box('handle_a', 'prop_l', [hx - 2.4, 10.2, -3.4], [hx - 1.8, 14.2, -2.6], 'bs'),
        Box('handle_b', 'prop_l', [hx + 1.8, 10.2, -3.4], [hx + 2.4, 14.2, -2.6], 'bs'),
        Box('handle_top', 'prop_l', [hx - 2.4, 13.6, -3.4], [hx + 2.4, 14.2, -2.6], 'bs'),
        # 籠から出る摘んだ草（小さな束を高さ違いで）
        Box('leaf0', 'prop_l', [hx - 2.0, 9.8, -6.4], [hx - 0.6, 12.6, -5.0], 'gr'),
        Box('leaf1', 'prop_l', [hx + 0.4, 9.8, -6.6], [hx + 2.0, 11.8, -5.2], 'gr'),
        Box('leaf2', 'prop_l', [hx - 0.8, 9.8, -4.6], [hx + 0.8, 12.4, -3.6], 'gr'),
        Box('flower', 'prop_l', [hx - 1.8, 12.4, -6.2], [hx - 0.8, 13.2, -5.2], 'ap'),
    ]
    by = {x.name: x for x in b}
    for f in ('north', 'south', 'east', 'west'):
        draw(by['basket'], f, weave_fn, WV)
    return b


if __name__ == '__main__':
    write('npc_guest_herbalist', model(), MATS, sys.argv)
