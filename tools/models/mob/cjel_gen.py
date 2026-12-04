# -*- coding: utf-8 -*-
"""洞の水母 cave_jelly のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/cjel_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/cjel_gen.py bb <案> <出力.bbmodel>
モチーフ（cave_jelly_final.py）: 潮の洞の道中の小さな軟体。床から少し浮いて漂い、寄ると光る糸を広げて痺れさせる。
縁の少し上がいちばん太く、上へすぼまって頂の高い兜形の傘（雷雲くらげの横に広いこぶの傘と影で分ける）・縦の筋（絵）・
傘の縁から下がる 8 枚の舌の房・中央の口の柄・十字に交わる 2 枚のひらひらの口腕・縁の内から垂れる 8 本の細い糸（四方の 4 本は床まで長く、
斜めの 4 本は短い。根は揺れ 40° でも抜けないよう傘へ深く）。光る所は糸の玉だけ。
骨は今の geo のまま（root > body > threads）。前は -Z。
材質: bl 傘（筋と内は絵）/ fr 縁の房と口腕 / th 糸 / gl 糸の玉。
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
SKEL = json.loads((ROOT / 'tools/sources/cave_jelly_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 15, 0)
PICK_V = 'D'
STAGE = 0


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


def bell(k):
    v = k['v']
    out = []
    if v == 'B':
        ys, rs = [13.6, 15.4, 18.0, 21.0, 23.6, 25.0], [5.6, 6.4, 6.2, 5.2, 3.2, 0.0]
    else:
        ys, rs = [13.6, 15.6, 18.4, 21.4, 24.2, 26.6, 28.0], [5.4, 6.0, 5.7, 5.0, 4.0, 2.6, 0.0]
    out.append(K.tube('bell', 'body', 'bl', [P(0, y, 0) for y in ys], rs, 10, tip1=True, phase=math.pi / 10))
    if v == 'C':  # 段の境の輪
        for i, (y, r) in enumerate(((18.4, 5.85), (21.4, 5.15), (24.2, 4.15))):
            out.append(K.tube('tier%d' % i, 'body', 'fr', [P(0, y - 0.35, 0), P(0, y + 0.35, 0)], [r, r], 10, phase=math.pi / 10))
    # 縁の舌の房（8 枚）
    for i in range(8):
        a = i * math.pi / 4 + math.pi / 8
        c, s = math.cos(a), math.sin(a)
        tl = 2.6 if i % 2 == 0 else 3.4
        out.append(K.tube('lap%d' % i, 'body', 'fr', [P(c * 5.0, 14.6, s * 5.0), P(c * 5.5, 13.0, s * 5.5), P(c * 5.3, 14.2 - tl, s * 5.3)], [1.25, 1.2, 0.35], 4, flat=0.3, up=(-s, 0, c), phase=math.pi / 4))
    # 口の柄と十字の口腕
    out.append(K.tube('manubrium', 'body', 'fr', [P(0, 15.0, 0), P(0, 12.0, 0), P(0, 10.4, 0)], [1.3, 1.0, 0.9], 6))
    ln = 1.0 if v != 'B' else 1.3
    for j, up in enumerate(((1, 0, 0), (0, 0, 1))):
        w = np.array(up, float)
        pts = [P(0, 11.4, 0), P(0, 11.4 - 2.2 * ln, 0) + w * 0.5, P(0, 11.4 - 4.4 * ln, 0) - w * 0.4, P(0, 11.4 - 6.0 * ln, 0) + w * 0.3]
        out.append(K.tube('oral%d' % j, 'body', 'fr', pts, [1.5, 1.8, 1.5, 0.0], 4, flat=0.14, up=up, tip1=True, phase=math.pi / 4))
    return out


def threads(k):
    out = []
    for i in range(8):
        a = i * math.pi / 4
        c, s = math.cos(a), math.sin(a)
        long_ = i % 2 == 0
        y1 = 3.2 if long_ else 9.0
        pts = [P(c * 2.8, 17.0, s * 2.8), P(c * 4.4, 13.6, s * 4.4), P(c * 4.6, (13.6 + y1) / 2, s * 4.6), P(c * 4.3, y1, s * 4.3)]
        out.append(K.tube('th%d' % i, 'threads', 'th', pts, [0.4, 0.26, 0.22, 0.18], 4))
        n = 3 if long_ else 1
        for j in range(n):
            t = (j + 1) / (n + 1)
            y = 13.0 + (y1 - 13.0) * t
            out.append(K.blob('bead%d_%d' % (i, j), 'threads', 'gl', P(c * 4.55, y, s * 4.55), [0.45, 0.5, 0.45], 4, 2))
        out.append(K.blob('tip%d' % i, 'threads', 'gl', P(c * 4.3, y1, s * 4.3), [0.5, 0.55, 0.5], 4, 2))
    return out

def bell_d(k):
    """D: helmet bell widest just above the rim, a broken stone stump on the crown, 12 flared lappets, 4 long ribbon arms"""
    out = []
    ys, rs = [13.2, 14.2, 16.2, 18.8, 21.4, 23.6, 25.2, 26.2], [6.4, 7.0, 6.9, 6.2, 5.0, 3.6, 2.0, 0.0]
    out.append(K.tube('bell', 'body', 'bl', [P(0, y, 0) for y in ys], rs, 12, tip1=True, phase=math.pi / 12))
    # crown: stump of cave stone (grew while it hung asleep from the ceiling)
    out.append(K.tube('stump', 'body', 'rk', [P(0, 24.6, 0), P(0.3, 27.0, 0.2), P(0.7, 28.4, 0.5)], [1.9, 1.3, 1.0], 6, phase=0.3))
    out.append(K.blob('crust0', 'body', 'rk', P(3.7, 21.6, -2.0), [1.2, 0.9, 1.1], 5, 3))
    out.append(K.blob('crust1', 'body', 'rk', P(-2.4, 23.4, 2.6), [1.0, 0.8, 1.0], 5, 3))
    for i in range(12):
        a = i * math.pi / 6 + math.pi / 12
        c, s = math.cos(a), math.sin(a)
        tl = 2.4 if i % 2 == 0 else 3.6
        out.append(K.tube('lap%d' % i, 'body', 'fr', [P(c * 6.0, 14.8, s * 6.0), P(c * 6.9, 13.0, s * 6.9), P(c * 7.4, 14.0 - tl, s * 7.4)],
                          [1.2, 1.1, 0.3], 4, flat=0.3, up=(-s, 0, c), phase=math.pi / 4))
    out.append(K.tube('manubrium', 'body', 'fr', [P(0, 15.0, 0), P(0, 11.6, 0), P(0, 10.0, 0)], [1.5, 1.2, 1.0], 6))
    for j in range(4):
        a = j * math.pi / 2 + math.pi / 4
        w = np.array([math.cos(a), 0, math.sin(a)])
        q = np.array([-math.sin(a), 0, math.cos(a)])
        pts = [P(0, 11.0, 0) + w * 0.5, P(0, 8.6, 0) + w * 1.4 + q * 0.6, P(0, 6.4, 0) + w * 2.0 - q * 0.6, P(0, 4.6, 0) + w * 2.4 + q * 0.5, P(0, 3.4, 0) + w * 2.6]
        out.append(K.tube('oral%d' % j, 'body', 'fr', pts, [1.3, 1.8, 1.6, 1.2, 0.0], 4, flat=0.16, up=tuple(w), tip1=True, phase=math.pi / 4))
    return out


def threads_d(k):
    out = []
    for i in range(8):
        a = i * math.pi / 4
        c, s = math.cos(a), math.sin(a)
        long_ = i % 2 == 0
        y1 = 2.4 if long_ else 8.4
        wq = 0.5 if long_ else 0.3
        pts = [P(c * 3.4, 17.2, s * 3.4), P(c * 5.6, 14.0, s * 5.6), P(c * 6.0 - s * wq, (14.0 + y1) / 2, s * 6.0 + c * wq), P(c * 5.6, y1, s * 5.6)]
        out.append(K.tube('th%d' % i, 'threads', 'th', pts, [0.55, 0.4, 0.32, 0.26], 4))
        n = 3 if long_ else 1
        for j in range(n):
            t = (j + 1) / (n + 1)
            y = 14.0 + (y1 - 14.0) * t
            out.append(K.blob('bead%d_%d' % (i, j), 'threads', 'gl', P(c * 5.95, y, s * 5.95), [0.55, 0.6, 0.55], 4, 2))
        out.append(K.blob('tip%d' % i, 'threads', 'gl', P(c * 5.6, y1, s * 5.6), [0.6, 0.65, 0.6], 4, 2))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    if v == 'D':
        return bell_d(k) + threads_d(k)
    return bell(k) + threads(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 頂の高い兜形の傘（ラフ）', 'B': 'B 低く広い傘・長い口腕', 'C': 'C 段の境に輪のある傘', 'D': 'D 縁の上が太い兜・頂に石の切り株・長い口腕 4 本'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', -35, 20)]
    W, H = 260, 300
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('CD'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 9.0, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/cave_jelly_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='cave_jelly')
        print('parts', len(F), 'tris', tri_count(F))
