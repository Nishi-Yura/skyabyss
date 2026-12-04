# -*- coding: utf-8 -*-
"""月の欠片の盾 core_shard のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/cshd_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/cshd_gen.py bb <案> <出力.bbmodel>
モチーフ（core_shard_final.py）: 六章の主「月の核」のまわりを回る盾（mob/CoreShard、前 -Z が核を向く内の面）。骨は shard 1 本のまま。
前から見て一目で三日月と分かる、立った「C」の岩（膨らみは -X、角は +X へ反る）。帯は真ん中が太く角へ細る。
外（+Z、人の見る側）は月の砂の岩肌に玄武岩の瘤とクレーターの輪（絵）。内（-Z、核の側）は一回り小さな銀の鏡の板。
角の先から欠けた小石が 3 つずつ離れて浮く。光る所は鏡に刻んだ星の点と線（淡い金。核の側だけ）。
材質: rk 月の砂の灰 / bs 玄武岩の青黒 / mr 銀の鏡。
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
SKEL = json.loads((ROOT / 'tools/sources/core_shard_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 24, 0)
PICK_V = 'D'
STAGE = 0
CX, CY, R = 2.4, 24.0, 7.6     # 三日月の弧の中心と半径
A0, A1 = 62.0, 298.0           # 角の先の角度（度。180 が -X の膨らみ）


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


def arc(t, r=R, z=0.0):
    a = math.radians(A0 + (A1 - A0) * t)
    return P(CX + r * math.cos(a), CY + r * math.sin(a), z)


def width(t, mid):
    return 0.35 + (mid - 0.35) * math.sin(math.pi * t) ** 0.8


def build_parts(v):
    out = []
    n = 17 if v == 'D' else 13
    ts = [i / (n - 1) for i in range(n)]
    mid = {'C': 3.4, 'D': 3.3}.get(v, 2.9)
    # 岩の帯（Z に厚く、外の縁へ少し膨らむ）
    pts = [arc(t) for t in ts]
    rad = [width(t, mid) for t in ts]
    band = K.tube('band', 'shard', 'rk', pts, rad, 6)
    band.V[:, 2] *= 0.68  # Z に薄く（盾の板）
    out.append(band)
    # 内の銀の鏡（核の側 -Z、一回り小さい）
    mpts = [arc(t, R - 0.1, -1.3) for t in ts[1:-1]]
    mrad = [width(t, mid) * 0.78 for t in ts[1:-1]]
    mirror = K.tube('mirror', 'shard', 'mr', mpts, mrad, 6)
    mirror.V[:, 2] = -1.3 + (mirror.V[:, 2] + 1.3) * 0.16
    if v == 'D':  # 帯が厚いので、鏡は帯の内の面の上に沿わせる（埋もれない）
        ang = np.degrees(np.arctan2(mirror.V[:, 1] - CY, mirror.V[:, 0] - CX))
        tt = np.clip((ang % 360 - A0 % 360) / (A1 - A0), 0, 1) if A1 > A0 else np.clip((ang - A0) / (A1 - A0), 0, 1)
        wz = np.array([width(float(x), mid) for x in tt]) * 0.68
        mirror.V[:, 2] = mirror.V[:, 2] + 1.3 - wz + 0.12
    out.append(mirror)
    # 外の玄武岩の瘤
    lumps = ((0.3, 0.8, 1.0), (0.48, 1.2, 1.3), (0.62, 0.9, 0.9), (0.4, 1.5, 0.7), (0.7, 1.4, 0.8))
    if v == 'D':
        lumps = ((0.36, 1.2, 0.8), (0.66, 1.0, 0.9), (0.15, 0.8, 0.6), (0.86, 0.8, 0.6))
    if v == 'C':
        lumps = lumps + ((0.22, 1.2, 1.2), (0.55, 2.0, 1.5), (0.8, 1.3, 1.0))
    for i, (t, off, r) in enumerate(lumps):
        c = arc(t, R - 0.3 * (i % 2), 1.7 + 0.15 * off)
        out.append(K.blob('lump%d' % i, 'shard', 'bs', c, [r * 0.75, r * 0.7, r * 0.55], 6, 3))
    if v == 'D':  # 盾の枠: 外（+Z）の面の両縁に玄武岩の縁取り、真ん中に大きなクレーター、膨らみの縁に重なる板の欠け
        for nm2, k2 in (('rim_o', 0.78), ('rim_i', -0.78)):
            rp = [arc(t, R + k2 * width(t, mid), 1.05 * min(1.0, 0.4 + width(t, mid) / mid)) for t in ts[1:-1]]
            rr = [0.22 + 0.3 * math.sin(math.pi * t) for t in ts[1:-1]]
            out.append(K.tube(nm2, 'shard', 'bs', rp, rr, 5))
        out.append(K.blob('crater', 'shard', 'rk', arc(0.5, R + 0.2, 1.45), [1.9, 1.9, 0.55], 8, 3))
        out.append(K.blob('crater2', 'shard', 'rk', arc(0.27, R - 0.3, 1.25), [1.0, 1.0, 0.4], 6, 3))
        for i, t in enumerate((0.24, 0.42, 0.6, 0.76)):
            b = arc(t, R + width(t, mid) * 0.6)
            d = b - P(CX, CY, 0)
            d = d / np.linalg.norm(d)
            tg = arc(t + 0.05) - arc(t - 0.05)
            tg = tg / np.linalg.norm(tg)
            ln = 3.8 + 1.2 * math.sin(i * 2.1) ** 2
            out.append(K.tube('plate%d' % i, 'shard', 'bs', [b - d * 0.8, b + d * ln * 0.5 - tg * 0.7, b + d * ln - tg * 2.0], [1.5, 1.0, 0.0], 4, tip1=True))
    if v == 'B':  # 外の縁（膨らみ側）のぎざぎざの欠け
        for i, t in enumerate((0.2, 0.33, 0.45, 0.57, 0.69, 0.8)):
            b = arc(t, R + width(t, mid) * 0.7)
            d = b - P(CX, CY, 0)
            d = d / np.linalg.norm(d)
            ln = 2.2 + 1.2 * math.sin(i * 2.3) ** 2
            out.append(K.tube('jag%d' % i, 'shard', 'rk', [b - d * 0.9, b + d * ln + P(0, 0, 0.2 * (i % 2))], [1.05, 0.0], 4, tip1=True))
    # 角の先から離れて浮く小石（3 つずつ）
    for end, t, sgn in (('a', 0.0, -1), ('b', 1.0, 1)):
        tip = arc(t)
        d = arc(t) - arc(t - sgn * 0.06)
        d = d / np.linalg.norm(d)
        for j in range(3):
            c = tip + d * (1.3 + 1.2 * j) + P(0.3 * math.sin(j * 1.7), 0, 0.3 * math.cos(j * 2.1))
            r = 0.55 - 0.12 * j
            out.append(K.blob('peb%s%d' % (end, j), 'shard', 'rk' if j % 2 == 0 else 'bs', c, [r, r * 0.85, r * 0.9], 5, 3))
    return out


def build(v=None, st=None):
    return build_parts(v or PICK_V)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A なめらかな三日月（ラフ）', 'B': 'B 膨らみの縁がぎざぎざに欠けた三日月', 'C': 'C 太い帯と大きな玄武岩の瘤', 'D': 'D 玄武岩の縁取りの盾・大きなクレーター・重なる板の欠け'}


def sil_sheet(out):
    views = [('外（+Z）', 180, 5), ('横', 90, 5), ('斜め', 145, 15)]
    W, H = 260, 260
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('BD'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 10.0, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/core_shard_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='core_shard')
        print('parts', len(F), 'tris', tri_count(F))
