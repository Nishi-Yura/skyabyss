# -*- coding: utf-8 -*-
"""野盗 bandit のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/bndt_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/bndt_gen.py bb <案> <出力.bbmodel>
モチーフ（bandit_final.py・ラフ A「垂れ頭巾」）: 街道の野盗。後ろへ長く垂れる布の頭巾と、目の下を覆う覆面（後ろで結ぶ）、
継ぎの当たった胴着、縄の帯、帯の下の破れた裾、左の膝だけの当て布、右手に刃こぼれした鉈、肩掛け。前は -Z。骨は今の geo のまま。
鉈は骨 weapon（右の前腕の先）に付ける（あとで敵の武器を分けるときに外しやすいよう、部品は weapon の骨だけに置く）。
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
SKEL = json.loads((ROOT / 'tools/sources/bandit_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 16, 0)
PICK_V = 'D'
STAGE = 0


# 敵の武器（受け口の骨の形）は体と別のメッシュにする（lordmesh install → install_lowpoly.py --split。LowPolyGeoRenderer の OwnWeaponLayer が描く）
SPLIT = ('weapon',)


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def body(k):
    v = k['v']
    out = []
    out.append(K.tube('torso', 'body', 'tn', [P(0, 12.4, 0.2), P(0, 16, 0.3), P(0, 20.5, 0.4), P(0, 23.6, 0.2)], [3.6, 3.7, 4.4, 3.6], 7, flat=0.62, up=(1, 0, 0), phase=math.pi / 7))
    out.append(K.tube('belt', 'body', 'rp', [P(0, 12.6, 0.2), P(0, 13.8, 0.2)], [4.0, 4.0], 8, flat=0.66, up=(1, 0, 0)))
    out.append(K.tube('knot', 'body', 'rp', [P(1.6, 13.2, -2.6), P(2.2, 11.6, -2.9), P(2.0, 9.8, -2.8)], [0.5, 0.4, 0.3], 4))  # 帯の結びの垂れ
    if v == 'D':  # 破れた裾は長さの違う短冊に裂け、背に千切れた外套の短冊 4 本（膝まで）
        for j, (x, ln, z) in enumerate(((-2.4, 4.6, -2.3), (0.0, 3.2, -2.5), (2.3, 5.4, -2.3), (-2.4, 5.0, 2.7), (0.2, 6.2, 2.9), (2.5, 3.8, 2.7))):
            zz = z + (0.5 if z > 0 else -0.5)
            out.append(K.tube('rag%d' % j, 'body', 'tn', [P(x, 13.0, z), P(x * 1.05, 13.0 - ln * 0.55, zz), P(x * 1.1, 13.0 - ln, zz * 1.05)], [1.35, 1.3, 0.0], 4,
                              flat=0.22, up=(1, 0, 0), tip1=True))
        for j, (x, ln, tw) in enumerate(((-2.8, 13.0, -0.4), (-0.9, 15.4, 0.3), (1.0, 12.2, 0.5), (2.9, 14.6, -0.3))):
            out.append(K.tube('cape%d' % j, 'body', 'cl', [P(x * 0.9, 23.2, 2.6), P(x, 18.0, 3.6 + tw), P(x * 1.1, 23.2 - ln * 0.8, 4.4), P(x * 1.15, 23.2 - ln, 4.6 + tw)],
                              [1.9, 1.8, 1.4, 0.0], 4, flat=0.2, up=(1, 0, 0), tip1=True))
    # 帯の下の破れた裾（前後 2 枚）
    for nm, z, w in (() if v == 'D' else (('skirt_f', -2.0, 3.6), ('skirt_b', 2.4, 3.8))):
        out.append(K.tube(nm, 'body', 'tn', [P(0, 13.0, z), P(0, 10.6, z + (0.4 if z > 0 else -0.4)), P(0, 8.6, z + (0.7 if z > 0 else -0.7))], [w, w * 1.05, w * 0.9], 6, flat=0.16, up=(1, 0, 0)))
    # 肩掛け（左肩から右の腰へ斜め）
    out.append(K.tube('sash', 'body', 'cl', [P(4.0, 23.4, -0.4), P(1.0, 20.0, -2.9), P(-2.2, 16.0, -2.9), P(-3.8, 13.4, -1.4)], [1.1, 1.2, 1.2, 1.0], 5, flat=0.4, up=(0, 0, 1)))
    if v == 'C':  # 毛皮の肩
        out.append(K.blob('fur', 'body', 'fr', P(0, 23.6, 0.4), [6.2, 2.2, 3.8], 8, 4))
    return out


def head(k):
    v = k['v']
    out = []
    h = PIV['head']
    out.append(K.tube('neck', 'head', 'sk', [h + P(0, -1.8, 0.2), h + P(0, 1.8, 0)], [1.7, 1.6], 6))  # 胴へ差す首
    out.append(K.blob('face', 'head', 'sk', h + P(0, 3.6, -0.4), [2.9, 3.2, 3.0], 7, 4))
    # 垂れ頭巾: 頭を包み、後ろへ長く垂れる
    out.append(K.blob('hood', 'head', 'cl', h + P(0, 4.6, 0.4), [3.5, 3.7, 3.6], 7, 4))
    out.append(K.tube('hood_tail', 'head', 'cl', [h + P(0, 6.0, 2.4), h + P(0, 4.2, 4.8), h + P(0.4, 1.0, 6.0), h + P(0.8, -2.8, 6.4)], [2.4, 2.0, 1.4, 0.0], 6, tip1=True))
    out.append(K.tube('hood_rim', 'head', 'cl', [h + P(-3.0, 1.6, -2.6), h + P(-2.0, 6.4, -3.3), h + P(2.0, 6.4, -3.3), h + P(3.0, 1.6, -2.6)], [0.7, 0.75, 0.75, 0.7], 5))  # 顔の開きの縁
    out.append(K.tube('mask', 'head', 'ms', [h + P(-2.7, 2.6, -1.8), h + P(-1.6, 2.4, -3.2), h + P(1.6, 2.4, -3.2), h + P(2.7, 2.6, -1.8)], [1.3, 1.4, 1.4, 1.3], 5))  # 目の下の覆面
    out.append(K.tube('mask_knot', 'head', 'ms', [h + P(0, 3.2, 3.4), h + P(0.6, 2.0, 4.6), h + P(1.0, 0.6, 4.4)], [0.6, 0.45, 0.0], 4, tip1=True))
    for s in (-1, 1):
        out.append(K.blob('eye%d' % (s > 0), 'head', 'dk', h + P(s * 1.1, 4.4, -3.0), [0.5, 0.35, 0.3], 5, 3))
    if v == 'B':  # 笠
        out.append(K.tube('hat', 'head', 'st', [h + P(0, 7.6, 0), h + P(0, 8.4, 0), h + P(0, 10.6, 0)], [7.2, 6.4, 0.6], 10))
    return out


def limbs(k):
    out = []
    for arm, fore in (('left_arm', 'left_forearm'), ('right_arm', 'right_forearm')):
        a, f = PIV[arm], PIV[fore]
        s = 1 if a[0] > 0 else -1
        out.append(K.blob(arm + '_sh', arm, 'tn', a + P(-s * 0.4, 0.6, 0), [2.0, 1.8, 2.0], 6, 3))
        out.append(K.tube(arm + '_up', arm, 'cl', [a + P(-s * 0.3, 0.4, 0), f], [1.5, 1.35], 6))
        hand = f + P(s * 0.2, -5.4, -0.4)
        out.append(K.tube(fore + '_lo', fore, 'cl', [f + P(0, 0.8, 0), f + P(0, -3.6, -0.2)], [1.35, 1.5], 6))  # 袖口のほつれは絵で
        out.append(K.tube(fore + '_wrap', fore, 'rp', [f + P(0, -3.6, -0.2), f + P(0, -4.6, -0.3)], [1.2, 1.15], 6))
        out.append(K.blob(fore + '_hand', fore, 'sk', hand, [1.2, 1.3, 1.2], 6, 3))
    for leg in ('leg_l', 'leg_r'):
        l = PIV[leg]
        s = 1 if l[0] > 0 else -1
        kn = l + P(s * 0.1, -5.6, -0.3)
        out.append(K.tube(leg + '_up', leg, 'tr', [l + P(0, 1.4, 0), kn], [1.9, 1.6], 6))
        out.append(K.tube(leg + '_lo', leg, 'tr', [kn, P(l[0] + s * 0.1, 2.6, 0)], [1.6, 1.45], 6))
        out.append(K.tube(leg + '_boot', leg, 'bt', [P(l[0] + s * 0.1, 3.4, 0.2), P(l[0] + s * 0.1, 0.6, 0)], [1.6, 1.8], 6))
        out.append(K.blob(leg + '_toe', leg, 'bt', P(l[0] + s * 0.1, 0.9, -1.6), [1.6, 0.9, 1.4], 6, 3))
        if s > 0:  # 左の膝だけの当て布
            out.append(K.tube('knee_patch', leg, 'tn', [kn + P(0, 0.9, -0.9), kn + P(0, -0.9, -1.0)], [1.4, 1.4], 4, flat=0.4, up=(1, 0, 0), phase=math.pi / 4))
    # 鉈（骨 weapon）: 革巻きの柄、前へ伸びて先が広い刃、峰と刃こぼれ
    w = PIV['weapon']
    out.append(K.tube('grip', 'weapon', 'le', [w + P(0, 0, 2.0), w + P(0, 0, -2.4)], [0.65, 0.6], 6))
    out.append(K.tube('blade', 'weapon', 'mt', [w + P(0, -0.2, -2.6), w + P(0, -0.4, -9.0), w + P(0, -0.9, -14.6), w + P(0, -0.2, -15.6)], [1.1, 1.5, 1.9, 0.0], 4, flat=0.16, up=(0, 1, 0), phase=math.pi / 2, tip1=True))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=1)
    return body(k) + head(k) + limbs(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 垂れ頭巾（選ばれたラフ）', 'B': 'B 頭巾の上に笠', 'C': 'C 毛皮の肩', 'D': 'D A に裂けた裾の短冊と背の千切れた外套 4 本'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', -35, 15)]
    W, H = 280, 300
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('AD'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 7.4, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/bandit_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='bandit')
        print('parts', len(F), 'tris', tri_count(F))
