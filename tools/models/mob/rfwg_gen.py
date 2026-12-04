# -*- coding: utf-8 -*-
"""淵の羽影 rift_wing のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/rfwg_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/rfwg_gen.py bb <案> <出力.bbmodel> [段]
モチーフ（rift_wing_final.py）: 月の淵の飛ぶ敵。漂って獲物のまわりを回り、線の予告のあと急降下して斬る。
前は -Z、左は -X。影の細い胴・前に左の欠けた銀の輪の仮面（真ん中に星の目一つ）・後ろへ流れる影の冠羽・
三日月の影の翼（前の縁は銀の骨 3 節、後ろの縁は三つに裂ける）・薄れる扇の尾・銀の鉤爪。
段（STAGE 0/1/2）で翼の裂け目が深くなり、星の割れ目が増える（絵）。
関節: 翼の根の玉（骨 wing_*）は胴の脇に埋める。頭と尾の根の玉も胴の中。
材質: sh 影の黒紺 / sv 銀 / mk 仮面の面（暗い）。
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
SKEL = json.loads((ROOT / 'tools/sources/rift_wing_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 22, 0)
PICK_V = 'D'
STAGE = 0
UX = np.array((1.0, 0.0, 0.0))
UZ = np.array((0.0, 0.0, 1.0))
TH = 0.45


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}
LEAD = [(-3.0, -1.6), (-11.0, -3.6), (-18.0, -2.2), (-24.0, 3.4)]
TRAIL = [(-3.0, 6.6), (-9.0, 7.8), (-15.0, 6.4), (-21.0, 4.6), (-24.0, 3.4)]
NOTCH = (-9.0, -14.0, -19.0)
DIH = math.radians(12.0)


def interp(pts, x):
    for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
        if x1 <= x <= x0:
            t = (x0 - x) / (x0 - x1)
            return z0 + (z1 - z0) * t
    return None


def wy(x):
    """翼の面の高さ（根もと x=-3 から先へ浅い V に上がる）。"""
    return 23.4 + max(0.0, -(x + 3.0)) * math.sin(DIH)


def torso(k):
    v = k['v']
    out = [K.blob('torso', 'body', 'sh', P(0, 22.4, -1.0), [3.2, 2.5, 5.6], 10, 5)]
    out.append(K.blob('ridge', 'body', 'sh', P(0, 24.4, -0.6), [1.1, 1.2, 4.4], 6, 3))
    # 銀の鉤爪 2 対（胴の下）
    for s in (1, -1):
        b = P(s * 1.4, 20.6, -1.6)
        knee = b + P(s * 0.4, -1.6, -0.8)
        out.append(K.tube('leg_' + ('r' if s > 0 else 'l'), 'body', 'sv', [b + P(0, 0.8, 0), b, knee], [0.55, 0.5, 0.4], 5))
        for j, a in enumerate((-0.7, 0.0, 0.7)):
            out.append(K.tube('claw%d_' % j + ('r' if s > 0 else 'l'), 'body', 'sv', [knee, knee + P(s * 0.3 + a * 0.6, -0.9, -0.9), knee + P(s * 0.3 + a * 0.8, -1.7, -0.2)], [0.3, 0.22, 0.0], 4, tip1=True))
    return out


def head(k):
    v = k['v']
    S = 1.0 if v == 'A' else (1.35 if v == 'D' else 1.2)
    hp = PIV['head']
    out = [K.blob('hk', 'head', 'sh', hp, [1.6, 1.6, 1.6], 7, 3)]
    out.append(K.blob('skull', 'head', 'sh', P(0, 23.0, -7.2), [2.5, 2.3, 2.9], 9, 4))
    # 仮面: 暗い面の板と、左上が欠けた銀の輪
    mc = P(0, 23.0, -9.7)
    out.append(K.blob('mask', 'head', 'mk', mc + P(0, 0, 0.3), [2.4 * S, 2.4 * S, 0.8], 10, 3))
    R = 2.7 * S
    ring = [mc + P(R * math.cos(math.radians(a)), R * math.sin(math.radians(a)), -0.3) for a in range(160, 160 + 300, 30)]
    out.append(K.tube('ring', 'head', 'sv', ring, 0.5, 4, phase=math.pi / 4, up=UZ))
    # 欠けた所から離れて浮く銀の欠片
    out.append(K.blob('ring_chip', 'head', 'sv', mc + P(-R * 1.2, R * 0.55, -0.6), [0.55, 0.45, 0.45], 4, 2))
    # 後ろへ流れる影の冠羽（平たい筒）
    nc = 3 if v == 'A' else 5
    for j in range(nc):
        o = (j - (nc - 1) / 2) * 0.9
        L = (5.5 - abs(o) * 1.2) * S
        b = P(o, 25.0, -7.6)
        out.append(K.tube('crest%d' % j, 'head', 'sh', [b, b + P(o * 0.5, 1.6, L * 0.5), b + P(o * 1.0, 2.2 * S, L)], [0.7, 0.5, 0.0], 4, flat=0.35, up=UX, tip1=True))
    return out


def wing(k, bone, s):
    v = k['v']
    st = k['st']
    W = 1.0 if v == 'A' else 1.08
    dn = (3.0, 4.4, 5.8)[st] + (1.2 if v == 'D' else 0.0)
    out = []
    pv = PIV[bone]
    out.append(K.blob('wroot_' + bone[-1], bone, 'sh', pv + P(s * 0.4, 0, 0), [1.6, 1.3, 1.9], 7, 3))
    xs = [-2.4, -5.0, -7.4, -9.0, -10.6, -12.4, -14.0, -15.6, -17.4, -19.0, -20.6, -22.4, -23.6]
    rings = []
    for x in xs:
        xx = max(x, -23.9)
        lf, tr = interp(LEAD, max(xx, -23.99) if xx < -3 else -3.0), interp(TRAIL, xx if xx < -3 else -3.0)
        for xn in NOTCH:
            d = abs(xx - xn)
            if d < 1.6:
                tr -= dn * (1 - d / 1.6)
        tr = max(tr, lf + 0.6)
        zm = (lf + tr) / 2
        y = wy(xx)
        X = s * -xx * W if s > 0 else xx * W
        rings.append([P(X, y, lf), P(X, y + TH, zm), P(X, y, tr), P(X, y - TH, zm)])
    out.append(K.loft('memb_' + bone[-1], bone, 'sh', rings, tip1=None))
    # 前の縁の銀の骨 3 節（節の間に小さな節の玉）
    pts = []
    for x, z in LEAD:
        X = (-x if s > 0 else x) * W
        pts.append(P(X, wy(x) + 0.25, z - 0.2))
    pts[0] = pv + P(s * 0.2, 0, -0.6)
    pts[-1] = pts[-1] + P(s * 1.4 * W, 0.6, 0.6)
    out.append(K.tube('bone_' + bone[-1], bone, 'sv', pts, [0.85, 0.7, 0.55, 0.0], 5, tip1=True))
    if v in ('C', 'D'):  # 骨の指 2 本（膜の上）
        for j, (x0, x1) in enumerate(((-11.0, -9.0), (-18.0, -15.0))):
            a = P((-x0 if s > 0 else x0) * W, wy(x0) + 0.3, interp(LEAD, x0))
            b = P((-x1 if s > 0 else x1) * W, wy(x1) + 0.3, interp(TRAIL, x1) - 1.6)
            out.append(K.tube('finger%d_' % j + bone[-1], bone, 'sv', [a, b], [0.35, 0.0], 4, tip1=True))
    if v == 'D':  # 裂け目から剥がれて後ろに浮く影の欠片（菱形）
        for j, xn in enumerate(NOTCH):
            X = (-xn if s > 0 else xn) * W
            tr = interp(TRAIL, xn)
            out.append(K.blob('shard%d_' % j + bone[-1], bone, 'sh', P(X, wy(xn) - 0.3 - 0.3 * j, tr + 1.2 + 0.4 * j), [1.2, 0.35, 1.9 - 0.3 * j], 4, 2))
    return out


def tail(k):
    v = k['v']
    tp = PIV['tail']
    out = [K.blob('tk', 'tail', 'sh', tp + P(0, 0.2, -0.4), [1.8, 1.5, 1.9], 7, 3)]
    tilt = math.tan(math.radians(12.0))
    rings = []
    for z in (4.6, 7.0, 9.5, 12.0, 14.6):
        half = 1.6 + (z - 6.0) * 0.42 if z > 6 else 1.6
        y = 22.0 - (z - 5.0) * tilt
        rings.append([P(-half, y, z), P(0, y + TH, z), P(half, y, z), P(0, y - TH, z)])
    out.append(K.loft('fan', 'tail', 'sh', rings))
    # 先は三つに裂ける
    L = 4.2 if v == 'A' else 5.4
    z0 = 14.2
    y0 = 22.0 - (z0 - 5.0) * tilt
    half = 1.6 + (z0 - 6.0) * 0.42
    for j, x in enumerate((-half * 0.72, 0.0, half * 0.72)):
        a = P(x, y0, z0)
        out.append(K.tube('prong%d' % j, 'tail', 'sh', [a, a + P(x * 0.25, -L * tilt, L * (0.8 if j == 1 else 1.0))], [0.9, 0.0], 4, flat=0.45, up=(0, 0, 1) if False else UZ, tip1=True))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    st = STAGE if st is None else st
    k = dict(v=v, st=st)
    return torso(k) + head(k) + wing(k, 'wing_l', -1) + wing(k, 'wing_r', 1) + tail(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 影の羽影（ラフ）', 'B': 'B 仮面を大きく、冠羽 5 枚、翼を少し広く', 'C': 'C B に翼の骨の指 2 本', 'D': 'D 大きな月の仮面・深い裂け目と浮く影の欠片・骨の指'}


def sil_sheet(out):
    views = [('前', 0, 5), ('上', 0, 80), ('斜め', -35, 25)]
    W, H = 300, 300
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('BD'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 5.2, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/rift_wing_mesh_sil_1204.png'))
    elif cmd == 'bb':
        st = int(sys.argv[4]) if len(sys.argv) > 4 else STAGE
        F = build(sys.argv[2], st)
        K.to_bb(F, skeleton(), sys.argv[3], name='rift_wing')
        print('parts', len(F), 'tris', tri_count(F))
