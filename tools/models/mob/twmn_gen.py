# -*- coding: utf-8 -*-
"""落ちる月 tower_moon のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/twmn_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/twmn_gen.py bb <案> <出力.bbmodel>
モチーフ（tower_moon_final.py）: 塔の主が体力 50% と 20% で呼ぶ月。前は -Z。骨は今の geo のまま（moon・chains・clock。どれも root の子）。
生成りの白い月の岩が 2 枚の平面で 3 つに割れ、割れ目の奥に紫の力の芯が光り、紫の糸が割れ目を縫い留める（塔の砕けた欠片の主題）。
割れた小さな欠片が外へ浮く（右下の前・左上の後ろ）。前に浮く金の時計（三本の針）、上へ伸びる二本の金の鎖。
材質: mn 月の岩 / pf 紫の力（光る）/ gd 古い金 / dl 時計の文字盤。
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
SKEL = json.loads((ROOT / 'tools/sources/tower_moon_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 44, 0)
PICK_V = 'C'
STAGE = 0
UX = np.array((1.0, 0.0, 0.0))
UY = np.array((0.0, 1.0, 0.0))
UZ = np.array((0.0, 0.0, 1.0))
CEN = np.array((0.0, 36.0, 0.0))
R = 16.0
N1 = K._unit(np.array((0.75, -0.55, -0.25)))    # 右下の前を割る面
N2 = K._unit(np.array((-0.6, 0.72, 0.25)))      # 左上を割る面
O1, O2 = 4.0, 5.0                               # 面の中心からの距離


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


def clip(p, n, o, keep_neg):
    """p を n・(p-CEN) <= o（keep_neg）または >= o の側へ押し込む"""
    dd = np.dot(p - CEN, n) - o
    if keep_neg and dd > 0:
        return p - n * dd
    if not keep_neg and dd < 0:
        return p - n * dd
    return p


def piece(name, which, v):
    three = v != 'A'
    gap = 1.6 if v == 'A' else 3.0

    def fn(p, d):
        if which == 'main':
            p = clip(p, N1, O1, True)
            if three:
                p = clip(p, N2, O2, True)
            return p
        if which == 'lr':
            return clip(p, N1, O1, False) + N1 * gap
        p = clip(p, N2, O2, False)
        p = clip(p, N1, O1, True)
        return p + N2 * gap
    return K.blob(name, 'moon', 'mn', CEN, [R, R, R], 16, 10, fn=fn)


def moon(k):
    v = k['v']
    out = [piece('moon_main', 'main', v), piece('moon_lr', 'lr', v)]
    if v != 'A':
        out.append(piece('moon_ul', 'ul', v))
    out.append(K.blob('force', 'moon', 'pf', CEN, [13.0, 13.0, 13.0], 10, 6))
    if v != 'A':   # 割れ目を縫い留める紫の糸
        for j, (n, o, a0) in enumerate(((N1, O1, 0.0), (N1, O1, 2.1), (N1, O1, 4.2), (N2, O2, 0.8), (N2, O2, 3.0))):
            t = np.cross(n, UZ if abs(n[2]) < 0.9 else UX)
            t = K._unit(t)
            b = np.cross(n, t)
            rr = math.sqrt(max(1.0, R * R - o * o)) * 0.86
            c = CEN + n * o + (t * math.cos(a0) + b * math.sin(a0)) * rr
            out.append(K.tube('thread%d' % j, 'moon', 'pf', [c - n * 1.8, c + n * 1.2, c + n * 3.4], [0.5, 0.42, 0.5], 4))
    chips = [('chip_a', (16.0, 20.0, -13.0), (4.0, 3.2, 3.4), (18, -24, 30)), ('chip_b', (-15.0, 53.0, 9.5), (3.0, 2.6, 2.8), (-22, 30, -15)),
             ('chip_c', (19.8, 19.0, 3.0), (1.6, 1.4, 1.6), (30, 12, 40))]
    if v != 'A':
        chips = [(n, c, tuple(s * 1.3 for s in sz), r) for n, c, sz, r in chips] + [('chip_d', (-20.0, 44.0, -6.0), (1.8, 1.5, 1.6), (10, 40, 20))]
    for nm, c, s, r in chips:
        out.append(K.blob(nm, 'moon', 'mn', P(*c), list(s), 5, 3, rot=K.rot_m(*r)))
    return out


def circle(c, r, n, a0=0.0, z=0.0):
    pts = []
    for i in range(n + 1):
        t = math.radians(a0 + 360.0 * i / n)
        pts.append(c + P(r * math.sin(t), r * math.cos(t), z))
    pts[-1] = pts[0] + (pts[1] - pts[0]) * 0.001
    return pts


def clock(k):
    v = k['v']
    zc = -20.2
    c = P(0, 36.0, zc)
    out = [K.tube('clock_ring', 'clock', 'gd', circle(c, 9.0, 16), [1.1] * 17, 6, flat=0.9, up=UZ)]
    disc = [c + P(8.4 * math.sin(2 * math.pi * i / 16), 8.4 * math.cos(2 * math.pi * i / 16), 0) for i in range(16)]
    out.append(K.loft('dial', 'clock', 'dl', [[p + P(0, 0, -0.5) for p in disc], [p + P(0, 0, 0.7) for p in disc]]))
    for j, (ang, ln, wd) in enumerate(((-90, 0.62, 0.55), (20, 0.48, 0.7), (140, 0.36, 0.85))):
        t = math.radians(ang)
        d = P(math.cos(t), math.sin(t), 0)
        out.append(K.tube('hand%d' % j, 'clock', 'gd', [c + P(0, 0, -0.9) - d * 1.2, c + P(0, 0, -1.0) + d * 9.0 * ln, c + P(0, 0, -1.0) + d * 9.0 * (ln + 0.08)],
                          [wd, wd * 0.8, 0.0], 4, flat=0.5, up=UZ, tip1=True))
    out.append(K.blob('pin', 'clock', 'gd', c + P(0, 0, -1.0), [1.2, 1.2, 0.8], 6, 3))
    if v == 'C':   # 縁の 12 の棘（長短）
        for j in range(12):
            t = math.radians(j * 30)
            d = P(math.sin(t), math.cos(t), 0)
            ln = 3.0 if j % 3 == 0 else 1.6
            out.append(K.tube('spike%d' % j, 'clock', 'gd', [c + d * 9.4, c + d * (10.0 + ln)], [0.8 if j % 3 == 0 else 0.55, 0.0], 4, tip1=True, up=UZ))
    return out


def chains(k):
    out = []
    for side, x in (('l', -2.6), ('r', 2.6)):
        y, i = 49.6, 0
        while y < 78.0:
            zc = -4.4 - (y - 50.6) * 0.03
            p, q = P(x, y, zc), P(x, y + 3.9, zc)
            up = UZ if i % 2 == 0 else UX
            # 輪: 縦長の平たい楕円の環（6 点の輪を細い筒で）
            ring = [p + (q - p) * 0.5 + P(0, 2.0 * math.cos(2 * math.pi * j / 6), 0) + (UX if i % 2 == 0 else UZ) * 1.1 * math.sin(2 * math.pi * j / 6) for j in range(7)]
            ring[-1] = ring[0] + (ring[1] - ring[0]) * 0.001
            out.append(K.tube('link_%s%d' % (side, i), 'chains', 'gd', ring, 0.42, 4, up=up))
            y += 3.2
            i += 1
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return moon(k) + clock(k) + chains(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 落ちる月（ラフ・2 つに割れる）', 'B': 'B 3 つに割れ、紫の糸で縫い留め・欠片を大きく', 'C': 'C B に時計の縁の棘'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', -35, 15)]
    W, H = 300, 340
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('ABC'):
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
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/tower_moon_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='tower_moon')
        print('parts', len(F), 'tris', tri_count(F))
