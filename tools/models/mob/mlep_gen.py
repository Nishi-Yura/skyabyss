# -*- coding: utf-8 -*-
"""月跳ね moon_leaper のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/mlep_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/mlep_gen.py bb <案> <出力.bbmodel>
モチーフ（moon_leaper_final.py）: 上弦の崖の敵。岩の跳び虫（飛蝗）。長い後ろ脚で崖から崖へ跳び、上から落ちる。近くは短い鎌の前腕で斬る。
前は -Z、左は -X。前が上がった玄武岩の胸の鞍（銀の縁）・後ろへ下がる節の腹・背より高く折れた後ろ脚（太い腿に矢筈の模様、細い脛に白い棘）・
縦長の顔に左右の複眼と白い大あご・胸から下りる中脚・前の短い鎌の前腕（白い刃）・頭から後ろへ反る長い触角（先に光る星）。
材質: bs 青みの玄武岩 / bd 暗い玄武岩 / bl 月の砂の生成り（刃・棘・大あご）/ sv 銀 / st 触角の先の星（淡い金、光る）。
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
SKEL = json.loads((ROOT / 'tools/sources/moon_leaper_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 9, 1)
PICK_V = 'C'
STAGE = 0
UX = (1, 0, 0)


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def body(k):
    v = k['v']
    out = []
    out.append(K.blob('thorax', 'body', 'bs', P(0, 7.6, -2.6), [3.6, 3.4, 3.8], 10, 5))
    out.append(K.blob('saddle', 'body', 'bd', P(0, 10.6, -2.8), [4.3, 1.3, 4.5], 10, 4))
    if v == 'B':  # 鞍の前の 2 本の角
        for s in (-1, 1):
            out.append(K.tube('horn%d' % (s > 0), 'body', 'sv', [P(s * 2.6, 10.8, -5.6), P(s * 3.2, 12.0, -7.8), P(s * 3.0, 13.4, -9.0)], [0.7, 0.45, 0.0], 5, tip1=True))
    out.append(K.tube('abdomen', 'body', 'bs', [P(0, 7.6, 0.4), P(0, 7.2, 3.2), P(0, 6.5, 6.4), P(0, 5.7, 9.4), P(0, 5.0, 12.0)], [3.3, 3.2, 2.9, 2.3, 1.1], 8))
    out.append(K.tube('ovi', 'body', 'bl', [P(0, 5.0, 11.6), P(0, 4.6, 13.0), P(0, 4.6, 14.4)], [0.6, 0.45, 0.0], 4, flat=0.5, up=(0, 1, 0), tip1=True))
    if v == 'C':  # たたんだ前翅（背の上に長い板）
        for s in (-1, 1):
            out.append(K.tube('wing%d' % (s > 0), 'body', 'bd', [P(s * 1.2, 10.6, -0.6), P(s * 1.6, 10.2, 5.0), P(s * 1.4, 8.4, 11.6)], [1.6, 1.8, 0.0], 5, flat=0.2, up=UX, tip1=True))
    for s in (-1, 1):
        sd = '_l' if s < 0 else '_r'
        out.append(K.tube('mid' + sd, 'body', 'bd', [P(s * 2.6, 6.6, -1.6), P(s * 6.4, 4.8, -1.6), P(s * 7.6, 0.8, -1.8), P(s * 8.4, 0.3, -3.0)], [0.75, 0.6, 0.5, 0.3], 5))
    return out


def head(k):
    v = k['v']
    out = []
    out.append(K.tube('neck', 'head', 'bs', [P(0, 8.4, -5.4), P(0, 9.4, -7.2)], [1.8, 1.9], 7))
    out.append(K.blob('face', 'head', 'bs', P(0, 10.0, -8.6), [2.7, 3.6, 2.3], 8, 5))
    out.append(K.blob('cap', 'head', 'bd', P(0, 12.6, -7.6), [2.6, 1.2, 2.4], 8, 3))
    for s in (-1, 1):
        sd = '_l' if s < 0 else '_r'
        out.append(K.blob('eye' + sd, 'head', 'bd', P(s * 2.5, 11.2, -8.8), [1.1, 1.6, 1.4], 6, 4))
        out.append(K.tube('mand' + sd, 'head', 'bl', [P(s * 1.3, 7.4, -9.4), P(s * 1.0, 6.4, -10.4), P(s * 0.2, 6.0, -10.9)], [0.55, 0.4, 0.0], 4, tip1=True))
        tip = P(s * 2.6, 19.8 if v == 'B' else 19.0, -3.0 if v == 'B' else -4.0)
        out.append(K.tube('ant' + sd, 'head', 'bd', [P(s * 1.2, 12.4, -8.8), P(s * 2.2, 15.6, -10.4), P(s * 2.6, 17.8, -8.2), tip], [0.4, 0.32, 0.26, 0.2], 4))
        out.append(K.blob('star' + sd, 'head', 'st', tip + P(0, 0.4, 0.2), [0.6, 0.6, 0.6], 6, 3))
        for d in (P(0, 1, 0), P(0, -1, 0), P(1, 0, 0), P(-1, 0, 0)):
            out.append(K.tube('spk%s%d%d' % (sd, int(d[0] + 1), int(d[1] + 1)), 'head', 'st', [tip + P(0, 0.4, 0.2) + d * 0.4, tip + P(0, 0.4, 0.2) + d * 1.3], [0.3, 0.0], 4, tip1=True))
    return out


def legs(k):
    out = []
    for bone in ('leg_l', 'leg_r'):
        s = -1 if PIV[bone][0] < 0 else 1
        sd = '_l' if s < 0 else '_r'
        kn = P(s * 4.6, 16.4, 9.8)
        out.append(K.tube('femur' + sd, bone, 'bs', [P(s * 2.0, 7.4, 2.4), P(s * 3.4, 9.6, 4.2), P(s * 4.2, 12.6, 6.8), kn], [1.3, 2.3, 2.0, 1.1], 7))
        out.append(K.blob('knee' + sd, bone, 'bd', kn, [1.3, 1.3, 1.3], 6, 3))
        ft = P(s * 6.2, 1.0, 4.8)
        out.append(K.tube('tibia' + sd, bone, 'bd', [kn + P(s * 0.4, 0, 0.2), P(s * 5.6, 8.8, 7.6), ft], [0.75, 0.65, 0.55], 5))
        for j in range(4):  # 脛の後ろの白い棘
            t = 0.2 + j * 0.18
            p = kn + (ft - kn) * t
            out.append(K.tube('spine%d%s' % (j, sd), bone, 'bl', [p + P(0, 0, 0.2), p + P(0, 0.9, 1.3)], [0.32, 0.0], 4, tip1=True))
        out.append(K.tube('foot' + sd, bone, 'bd', [P(s * 6.2, 0.7, 5.4), P(s * 6.3, 0.55, 3.0), P(s * 6.4, 0.5, 1.2)], [0.7, 0.6, 0.45], 5, flat=0.6, up=UX))
        out.append(K.tube('claw' + sd, bone, 'bl', [P(s * 6.4, 0.5, 1.6), P(s * 6.4, 0.3, -0.2)], [0.4, 0.0], 4, tip1=True))
    return out


def arms(k):
    out = []
    for bone in ('arm_l', 'arm_r'):
        s = -1 if PIV[bone][0] < 0 else 1
        sd = '_l' if s < 0 else '_r'
        el = P(s * 3.2, 3.8, -8.2)
        out.append(K.tube('uarm' + sd, bone, 'bd', [P(s * 1.8, 7.0, -4.0), P(s * 2.8, 5.4, -6.4), el], [0.8, 0.75, 0.7], 5))
        out.append(K.blob('elbow' + sd, bone, 'bs', el, [0.95, 0.95, 0.95], 6, 3))
        out.append(K.tube('blade' + sd, bone, 'bl', [el + P(0, -0.2, 0.3), P(s * 3.2, 6.8, -9.4), P(s * 3.2, 8.8, -10.2), P(s * 3.2, 8.2, -11.4), P(s * 3.2, 6.8, -11.8)], [0.6, 0.8, 0.7, 0.5, 0.0], 5, flat=0.35, up=UX, tip1=True))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return body(k) + head(k) + legs(k) + arms(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 岩の跳び虫（ラフ）', 'B': 'B 鞍の前の銀の角・長い触角', 'C': 'C たたんだ前翅'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', -35, 15)]
    W, H = 300, 240
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('ABC'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 7.0, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/moon_leaper_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='moon_leaper')
        print('parts', len(F), 'tris', tri_count(F))
