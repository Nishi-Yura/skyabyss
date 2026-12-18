# -*- coding: utf-8 -*-
"""余燼の心臓 ember_heart_p1〜p3 のメッシュの出発点（12/07。docs/STYLE.md・docs/design/13 の 8.2。道具は lordmesh.py）。

  python -I tools/models/mob/emh_gen.py sil [<出力.png>]           # 段 1 のシルエット 3 案（前・横）
  python -I tools/models/mob/emh_gen.py bb <段 1-3> <出力.bbmodel>  # Blockbench へ
  python -I tools/models/mob/lordmesh.py ember_heart_p1 make <書き出し.bbmodel> <作業>
モチーフ（13 の 8.2）: 段 1 黒い玄武岩の殻に光る割れ目、中で心臓が燃える / 段 2 殻の上が熔け、白熱した心臓がむき出し、下へ熔岩が垂れる /
  段 3 白い灰の殻に穴、中に小さく暗い残り火、火の粉が少し上る。
つながり: 殻の板は球面のボロノイで 1 度だけ割り、どの段も同じ板（同じ名前・同じ形）。段 2 は上の板が無くなり縁の板が垂れる、段 3 は同じ板が灰になって縮み、いくつか抜けて穴になる。
骨の名前と支点は今の geo のまま（全部の骨の支点は (0, 16, 0)）。cinders は Y の周りを回るので、軸の近くに置く。
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.spatial import SphericalVoronoi

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
GEO = ROOT / 'src/main/resources/assets/skyabyss/geo/entity'
VIEW_C = (0, 17, 0)
STAGE = 1
VAR = 'B'


def P(*a):
    return np.array(a, float)


def _geo(stage):
    d = json.loads((GEO / ('ember_heart_p%d_lowpoly.geo.json' % stage)).read_text(encoding='utf-8'))
    return d['minecraft:geometry'][0]['bones']


def skeleton(stage=None):
    return [{'name': b['name'], 'parent': b.get('parent'), 'pivot': [float(x) for x in b.get('pivot', [0, 0, 0])]} for b in _geo(stage or STAGE)]


def _h(i, j, s=0):
    x = math.sin(i * 12.9898 + j * 78.233 + s * 37.719) * 43758.5453
    return (x - math.floor(x)) * 2 - 1


HC = P(0.0, 16.0, 0.0)      # 心臓の中心（emh_paint.HC と同じ）
SQ = P(1.0, 1.08, 0.96)     # 殻の球のつぶし（少し縦長）
# 案: (板の数, 内の半径, 外の半径, 尖りの数の割合)
VARS = {'A': (18, 9.0, 11.6, 0.0), 'B': (26, 9.2, 11.4, 0.26), 'C': (40, 9.4, 11.0, 0.5)}
RI = 9.2   # emh_paint が割れ目の熱を塗る半径（VARS['B'] の内）


def heartify(p):
    """球を心臓の形へ: 下は細って尖り、上の真ん中は 2 房の間で凹む、横は少し広い。"""
    q = np.asarray(p, float) - HC
    x, y, z = q
    if y < 0:
        s = 1.0 - 0.36 * min(1.0, -y / 12.0) ** 1.4
        x, z, y = x * s, z * s, y * 1.14
    else:
        y = y - 2.0 * math.exp(-(x / 3.2) ** 2) * min(1.0, y / 11.0)
    return HC + P(x * 1.08, y, z)


def _seeds(n):
    """板の種: 前（-Z）に 1 つ（段 1 はここを抜いて核を見せる）、あとはフィボナッチの球に決まった揺らぎ。"""
    pts = [P(0, 0, -1)]
    ga = math.pi * (3 - math.sqrt(5))
    for i in range(n - 1):
        y = 1 - 2 * (i + 0.5) / (n - 1)
        r = math.sqrt(max(0.0, 1 - y * y))
        a = i * ga + 0.9
        p = P(r * math.cos(a), y, r * math.sin(a)) + 0.12 * P(_h(i, 1), _h(i, 2), _h(i, 3))
        p = p / np.linalg.norm(p)
        if np.dot(p, P(0, 0, -1)) > 0.8:   # 前の種に近すぎるものは横へずらす
            p = K._unit(p + P(0.9 if p[0] >= 0 else -0.9, 0, 0))
        pts.append(p)
    return np.array(pts)


def plates_layout(v=None):
    """球面ボロノイの板（向き、角の点の並び）。どの段も同じ。"""
    n = VARS[v or VAR][0]
    S = _seeds(n)
    sv = SphericalVoronoi(S, 1.0, np.zeros(3))
    sv.sort_vertices_of_regions()
    out = []
    for i, reg in enumerate(sv.regions):
        out.append((i, S[i], np.array(sv.vertices[reg])))
    return out


def plate(name, bone, mat, c, poly, ri, ro, gap=0.84, spike=0.0, sag=0.0, seed=0):
    """殻の板: 内の輪（割れ目の底）→ 外の面の輪 → 面取りの輪 → 盛り上がった頂。spike > 0 は頂を尖らせる。sag は下へ垂らす。"""
    cc = K._unit(np.mean(poly, 0))
    def ring(shrink, r, lift=0.0):
        pts = []
        for j, q in enumerate(poly):
            d = K._unit(cc + (q - cc) * shrink)
            rr = r + lift + 0.25 * _h(j, seed, 4)
            p = HC + d * rr * SQ
            if sag:
                p = p + P(0, -sag * (0.6 + 0.4 * max(0.0, -np.dot(q - cc, P(0, 1, 0)) * 3)), 0)
            pts.append(heartify(p))
        return pts
    rings = [ring(gap, ri - 0.4), ring(gap * 0.97, ro), ring(gap * 0.72, ro + 0.55)]
    tip = HC + cc * (ro + 0.9 + 0.3 * _h(seed, 7) + spike) * SQ + (P(0, -sag * 1.2, 0) if sag else 0)
    return K.loft(name, bone, mat, rings, tip1=heartify(tip))


def shell(stage, v=None):
    n, ri, ro, sp = VARS[v or VAR]
    out = []
    lay = plates_layout(v)
    for i, c, poly in lay:
        up = c[1]
        nm = 'pl%02d' % i
        spike = (2.2 + 1.0 * abs(_h(i, 5))) if abs(_h(i, 9)) < sp else 0.0
        if stage == 1:
            if i == 0:
                continue   # 前の板を抜いて核を見せる
            out.append(plate(nm, 'crust', 'ba', c, poly, ri, ro, spike=spike, seed=i))
        elif stage == 2:
            if up > 0.3 or i == 0:
                continue   # 上の殻は熔け落ちた
            sag = 1.6 if up > -0.25 else 0.0   # 縁の板は熔けて垂れる
            out.append(plate(nm, 'crust', 'ba', c, poly, ri - 1.0, ro, spike=spike * 0.6, sag=sag, seed=i))   # 根を白熱の心臓に沈める
            if sag:
                # 縁の板の下の端から熔岩が垂れる（drips）
                low = min(poly, key=lambda q: q[1])
                b0 = HC + K._unit(c + (low - c) * 0.7) * (ro + 0.2) * SQ + P(0, -sag, 0)
                L = 2.6 + 1.6 * abs(_h(i, 11))
                out.append(K.tube('drip%02d' % i, 'drips', 'gl', [HC + K._unit(b0 - HC) * 7.0, b0, b0 + P(0.2 * _h(i, 12), -L * 0.55, 0), b0 + P(0, -L, 0)], [0.6, 0.75, 0.5, 0.0], 5, tip1=True))   # 根は心臓の中から
        else:
            if i == 0 or abs(_h(i, 13)) < 0.22:
                continue   # 灰の殻の穴
            out.append(plate(nm, 'ash_shell', 'as', c, poly, ri - 0.6, ro - 0.8, gap=0.74, spike=spike * 0.35, seed=i))
    return out


def heart_parts(stage):
    out = []
    def fn(p, d):
        return heartify(p) + d * 0.3 * _h(int(round(d[0] * 3)), int(round(d[1] * 3)), int(round(d[2] * 3)))
    core = HC + P(0, 0.4, -9.6)
    if stage == 1:
        # 割れ目の底の熔けた内（crust_glow）。板の間からだけ見える
        out.append(K.blob('molten', 'crust_glow', 'gl', HC, [9.5 * SQ[0], 9.5 * SQ[1], 9.5 * SQ[2]], 14, 9, fn=fn))
        out.append(K.blob('heart', 'heart', 'fl', HC, [7.2, 7.8, 7.0], 12, 8, fn=fn))
    elif stage == 2:
        # 白熱した心臓がむき出し（上の殻の抜けた所いっぱい）。黒い焦げの筋が這う（heart_crust）
        out.append(K.blob('heart', 'heart', 'hot', HC + P(0, 0.6, 0), [9.0, 9.6, 8.8], 14, 9, fn=fn))
        for j, a in enumerate((40.0, 160.0, 280.0)):
            pts = []
            for i in range(6):
                t = i / 5
                ang = math.radians(a + 22 * math.sin(t * 3.1 + j))
                lat = math.radians(80 - t * 95)
                pts.append(HC + P(0, 0.6, 0) + P(math.cos(lat) * math.cos(ang) * 9.1, math.sin(lat) * 9.7, math.cos(lat) * math.sin(ang) * 8.9))
            out.append(K.tube('crust%d' % j, 'heart_crust', 'ch', pts, [0.3, 0.5, 0.55, 0.5, 0.35, 0.2], 5))
        core = HC + P(0, 0.6, -9.4)
    else:
        # 灰の殻の中に小さく暗い残り火
        out.append(K.blob('heart', 'heart', 'fl', HC, [8.4, 9.0, 8.2], 10, 7, fn=fn))   # 焦げた心臓（灰の板の根が沈む大きさ）。残り火は核だけ
        core = HC + P(0, 0.2, -8.4)
        # 焦げた心臓の割れ目に残る火（heart_vein、くすんだ赤）: 核から外へ折れながら細る 5 本（のっぺりした焦げの面を割る）
        for j, a in enumerate((25.0, 100.0, 160.0, 215.0, 300.0)):
            pts = []
            for i, (rr, da) in enumerate(((2.2, 0.0), (4.2, 18.0 if j % 2 else -18.0), (6.2, 6.0 if j % 2 else -6.0), (7.6, 22.0 if j % 2 else -22.0))):
                ang = math.radians(a + da)
                x, y = math.cos(ang) * rr, math.sin(ang) * rr * 1.05
                zz = -math.sqrt(max(0.3, 1 - (x / 8.6) ** 2 - (y / 9.2) ** 2)) * 8.35
                pts.append(heartify(HC + P(x, y + 0.2, zz)))
            out.append(K.tube('ember%d' % j, 'heart_vein', 'gl', pts, [0.42, 0.36, 0.26, 0.0], 4, tip1=True))
    # 核: 銅の座の輪（core_ring）と熔けた核（core_eye）。段 3 は小さく暗い
    s = {1: 1.0, 2: 1.15, 3: 0.55}[stage]
    core = heartify(core)
    ring = [core + P(math.cos(a) * 2.5 * s, math.sin(a) * 2.9 * s, 0.25 * math.sin(3 * a)) for a in np.linspace(0, 2 * math.pi, 13)[:-1]]
    out.append(K.tube('core_ring', 'core_ring', 'cu', ring + [ring[0]], 0.55 * s, 5))
    out.append(K.blob('core_eye', 'core_eye', 'gl' if stage < 3 else 'em', core + P(0, 0, -0.2), [1.6 * s, 2.1 * s, 1.1 * s], 8, 5))
    # 大動脈の切り株（vessel）: 上へ 3 本。銅（段 3 は灰）
    for k, a in enumerate((70.0, 190.0, 310.0)):
        ar = math.radians(a)
        b0 = HC + P(math.cos(ar) * 2.4, 6.0 if stage < 3 else 3.6, math.sin(ar) * 2.2 + 0.6)
        top = b0 + P(math.cos(ar) * 2.2, 11.5 if stage < 3 else 11.0, math.sin(ar) * 1.8)   # 殻を突き抜けて上へ
        mid = (b0 + top) / 2 + P(math.cos(ar) * 1.2, 0.6, math.sin(ar) * 1.0)   # 外へ反る
        mat = 'cu' if stage < 3 else 'as'
        out.append(K.tube('vessel%d' % k, 'vessel', mat, [b0, mid, top], [1.55, 1.3, 1.15], 7))
        out.append(K.tube('vlip%d' % k, 'vessel', mat, [top - K._unit(top - mid) * 0.5, top + K._unit(top - mid) * 0.5], [1.55, 1.45], 7))   # 切り口の縁
    # 火の粉（cinders）: 上へ。段 1 は 4、段 2 は 6、段 3 は 3
    for k in range({1: 4, 2: 6, 3: 6}[stage]):
        ar = math.radians(k * 137.5)
        c = HC + P(math.cos(ar) * (1.5 + 0.6 * k), 14.0 + 2.6 * k + 1.2 * _h(k, 21), math.sin(ar) * (1.5 + 0.6 * k))
        r = 0.85 - 0.07 * k
        out.append(K.blob('spark%d' % k, 'cinders', 'gl', c, [r, r * 1.5, r], 4, 3))
    # 段 2 の落ちる熔岩の滴（drops）・段 3 の灰の垂れ（ash_drips）
    if stage == 2:
        for k in range(4):
            ar = math.radians(45 + k * 90)
            c = HC + P(math.cos(ar) * 5.5, -12.5 - 1.5 * k, math.sin(ar) * 5.5)
            out.append(K.blob('drop%d' % k, 'drops', 'gl', c, [0.6, 0.9, 0.6], 5, 3))
    if stage == 3:
        for k, a in enumerate((30.0, 150.0, 270.0)):
            ar = math.radians(a)
            b0 = HC + P(math.cos(ar) * 4.5, -9.2, math.sin(ar) * 4.5)
            out.append(K.tube('ashdrip%d' % k, 'ash_drips', 'as', [b0, b0 + P(0, -1.6, 0), b0 + P(0.2, -3.0, 0)], [0.8, 0.55, 0.0], 5, tip1=True))
    return out


def _on(d, r, sag=0.0):
    return heartify(HC + K._unit(d) * r * SQ + P(0, -sag, 0))


def smalls(stage, v=None):
    """12/15 second-size shapes. Stage 1: columnar basalt on every plate (a stepped cluster of 5-sided columns on one
    corner), cooled lava bridges over some cracks. Stage 2: the same columns half molten on the plates that are left,
    slag rafts and thick folds of lava on the white-hot heart. Stage 3: crumbled columns of ash, char ridges and more
    dying embers on the sides and the back of the burnt heart (the back was empty)."""
    n, ri, ro, sp = VARS[v or VAR]
    out = []
    lay = plates_layout(v)
    kept = []
    for i, c, poly in lay:
        up = c[1]
        if i == 0:
            continue
        sag = 0.0
        if stage == 2:
            if up > 0.3:
                continue
            sag = 1.6 if up > -0.25 else 0.0   # same droop as shell()
        if stage == 3 and abs(_h(i, 13)) < 0.22:
            continue
        kept.append((i, c, poly))
        cc = K._unit(np.mean(poly, 0))
        j0 = int((_h(i, 31) + 1) * 0.5 * len(poly)) % len(poly)
        q = poly[j0]
        q2 = poly[(j0 + 1) % len(poly)]
        mat, bone = (('ba', 'crust') if stage < 3 else ('as', 'ash_shell'))
        r0 = (ro if stage < 3 else ro - 0.8)
        gap = 0.84 if stage < 3 else 0.74
        cols = 3 if len(poly) >= 5 else 2
        for k in range(cols):
            t = (0.2, 0.5, 0.36)[k]
            e = q + (q2 - q) * (0.15 + 0.3 * k)
            d = K._unit(cc + (e - cc) * gap * (0.86 - t * 0.5))
            hgt = (1.9, 1.2, 0.7)[k] * (0.8 + 0.3 * abs(_h(i, k, 32))) * (1.0 if stage == 1 else 0.7 if stage == 2 else 0.55)
            rad = (0.95, 0.8, 0.7)[k] * (1.0 + 0.15 * _h(i, k, 33))
            lean = K._unit(d + (cc - d) * 0.0 + P(0, 0.12, 0) * _h(i, k, 34))
            b = _on(d, r0 - 0.7, sag)
            t1 = _on(d, r0 + 0.3 + hgt, sag) + (lean - K._unit(d)) * hgt
            if stage == 3:   # ash columns have crumbled to a slanted stump
                out.append(K.tube('col%02d_%d' % (i, k), bone, mat, [b, (b + t1) / 2, t1], [rad, rad * 0.85, rad * 0.35], 5))
            else:
                out.append(K.tube('col%02d_%d' % (i, k), bone, mat, [b, t1], [rad, rad * 0.9], 5))
    if stage == 1:   # bridges: strands of cooled lava across the cracks between two neighbours (sunk into both)
        done = 0
        for a in range(len(kept)):
            for b in range(a + 1, len(kept)):
                ia, ca, _ = kept[a]
                ib, cb, _ = kept[b]
                if done >= 9 or np.dot(ca, cb) < 0.80 or abs(_h(ia, ib, 35)) > 0.34 or min(ca[2], cb[2]) < -0.55:
                    continue
                m = K._unit(ca + cb)
                side = K._unit(np.cross(m, ca - cb)) * (0.25 * _h(ia, ib, 36))
                pts = [_on(ca + (m - ca) * 0.45 + side, ro + 0.25), _on(m + side * 1.6, ro + 0.05), _on(cb + (m - cb) * 0.45 + side, ro + 0.25)]
                out.append(K.tube('bridge%02d_%02d' % (ia, ib), 'crust', 'ba', pts, [0.42, 0.3, 0.42], 4))
                done += 1
    if stage == 2:
        C2 = HC + P(0, 0.6, 0)
        R2 = P(9.0, 9.6, 8.8)

        def on2(d, out_=0.0):
            d = K._unit(d)
            t = 1.0 / math.sqrt(sum((d[i] / R2[i]) ** 2 for i in range(3)))
            return heartify(C2 + d * (t + out_))
        # folds of lava: thick ropes that run down from the crown between the vessel stumps (same white-hot skin)
        for j, a in enumerate((10.0, 130.0, 250.0, 320.0)):
            pts = []
            for i in range(6):
                t = i / 5
                ang = math.radians(a + 26 * math.sin(t * 2.6 + j * 1.3))
                lat = math.radians(74 - t * (62 + 10 * (j % 2)))
                pts.append(on2(P(math.cos(lat) * math.cos(ang), math.sin(lat), math.cos(lat) * math.sin(ang)), 0.3))
            out.append(K.tube('fold%d' % j, 'heart', 'gl', pts, [0.55, 0.9, 1.05, 0.95, 0.7, 0.4], 5, flat=0.75))   # cooler orange on the white-hot skin, or the folds do not read
        # slag rafts: dark crust floating on the melt, upper half only, never on the core
        for j, (a, la, sz) in enumerate(((35.0, 52.0, 2.6), (95.0, 30.0, 2.0), (150.0, 58.0, 3.0), (205.0, 36.0, 2.2), (232.0, 62.0, 2.4), (318.0, 58.0, 2.1), (345.0, 30.0, 1.8))):
            ang, lat = math.radians(a), math.radians(la)
            d = P(math.cos(lat) * math.cos(ang), math.sin(lat), math.cos(lat) * math.sin(ang))
            u = K._unit(np.cross(d, P(0, 1, 0)))
            w = np.cross(d, u)
            ring0, ring1 = [], []
            for k in range(6):
                th = 2 * math.pi * k / 6 + j
                rr = sz * (0.8 + 0.35 * _h(j, k, 37))
                ring0.append(on2(d + (u * math.cos(th) + w * math.sin(th)) * rr / 9.0, -1.4))   # deep root: the joint audit wants the raft sunk into the heart
                ring1.append(on2(d + (u * math.cos(th) + w * math.sin(th)) * rr * 0.8 / 9.0, 0.7))
            out.append(K.loft('raft%d' % j, 'heart', 'ch', [ring0, ring1]))   # on the heart bone: as a child of heart_crust the joint audit calls it shallow
    if stage == 3:
        R3 = P(8.4, 9.0, 8.2)

        def on3(d, out_=0.0):
            d = K._unit(d)
            t = 1.0 / math.sqrt(sum((d[i] / R3[i]) ** 2 for i in range(3)))
            return heartify(HC + d * (t + out_))
        # char ridges: the burnt muscle stands out in dry cords (sides and back)
        for j, a in enumerate((35.0, 80.0, 125.0, 170.0, 215.0, 260.0)):
            pts = []
            for i in range(5):
                t = i / 4
                ang = math.radians(a + 18 * math.sin(t * 2.4 + j))
                lat = math.radians(60 - t * 105)
                pts.append(on3(P(math.cos(lat) * math.cos(ang), math.sin(lat), math.cos(lat) * math.sin(ang)), -0.2))
            out.append(K.tube('char%d' % j, 'heart', 'fl', pts, [0.45, 0.75, 0.85, 0.7, 0.4], 4, flat=0.7))
        # dying embers on the sides and the back: short broken lines between the ridges
        for j, (a, la) in enumerate(((58.0, 20.0), (102.0, -15.0), (148.0, 28.0), (192.0, -5.0), (238.0, 18.0), (282.0, -22.0))):
            pts = []
            for i in range(5):
                ang = math.radians(a + (9.0 if i % 2 else -9.0))
                lat = math.radians(la + 22 - i * 11)
                pts.append(on3(P(math.cos(lat) * math.cos(ang), math.sin(lat), math.cos(lat) * math.sin(ang)), 0.05))
            out.append(K.tube('emberb%d' % j, 'heart_vein', 'gl', pts, [0.3, 0.46, 0.4, 0.28, 0.0], 4, tip1=True))
    return out


def front2(stage):
    """12/17 stage 2 add-on: the front of the white-hot heart was one plain pale face round the eye ring. Two folds of
    lava curl round both sides of the eye from the shoulders and pool below it, and a scatter of half-cooled blisters
    sits on the lower front (darker orange, never on the eye). New names: added after the hand-edited parts."""
    out = []
    if stage != 2:
        return out
    C2, R2 = HC + P(0, 0.6, 0), P(9.0, 9.6, 8.8)

    def on2(d, out_=0.0):
        d = K._unit(d)
        t = 1.0 / math.sqrt(sum((d[i] / R2[i]) ** 2 for i in range(3)))
        return heartify(C2 + d * (t + out_))
    for j, sd in enumerate((-1, 1)):
        pts = []
        for i in range(7):
            t = i / 6
            ang = math.radians(270 + sd * (52 - 34 * t))   # from the shoulder in towards under the eye
            lat = math.radians(48 - t * 78)
            pts.append(on2(P(math.cos(lat) * math.cos(ang), math.sin(lat), math.cos(lat) * math.sin(ang)), 0.25))
        out.append(K.tube('ffold%d' % j, 'heart', 'gl', pts, [0.5, 0.85, 1.0, 1.05, 0.95, 0.75, 0.45], 5, flat=0.75))
    for j, (a, la, r) in enumerate(((246, -18, 0.9), (262, -36, 1.1), (284, -26, 0.8), (296, -44, 0.95), (276, -52, 0.7), (232, -40, 0.75))):
        ang, lat = math.radians(a), math.radians(la)
        c = on2(P(math.cos(lat) * math.cos(ang), math.sin(lat), math.cos(lat) * math.sin(ang)), -0.2)
        out.append(K.blob('blister%d' % j, 'heart', 'ch', c, [r, r * 0.8, r], 6, 3))
    return out


def front3(stage):
    """12/18 stage 2 add-on: the upper front above the eye ring was still one wide pale face. Three cooled crust scabs
    (dark, flattened against the surface, uneven sizes) sit on it, joined to the ring and to each other by thin dark
    cracks, so the pale reads as lava between cooling skins. New names: added after front2's hand edit."""
    out = []
    if stage != 2:
        return out
    C2, R2 = HC + P(0, 0.6, 0), P(9.0, 9.6, 8.8)

    def on2(a, la, out_=0.0):
        a, la = math.radians(a), math.radians(la)
        d = K._unit(P(math.cos(la) * math.cos(a), math.sin(la), math.cos(la) * math.sin(a)))
        t = 1.0 / math.sqrt(sum((d[i] / R2[i]) ** 2 for i in range(3)))
        return heartify(C2 + d * (t + out_))
    scabs = ((244, 34, 2.8, 2.0), (298, 36, 2.6, 1.9), (270, 56, 2.4, 1.6), (226, 24, 1.6, 1.3))   # (経, 緯, 幅, 高さ)
    for j, (a, la, rw, rh) in enumerate(scabs):
        c = on2(a, la, 0.85)
        n = K._unit(c - heartify(C2))
        # 面に沿って平たい: 法線の向きは薄く
        thin = 1.1
        rx = rw * (1 - abs(n[0]) * (1 - thin / rw))
        ry = rh * (1 - abs(n[1]) * (1 - thin / rh))
        rz = max(thin, rw * (1 - abs(n[2])))
        out.append(K.blob('scab%d' % j, 'heart', 'ch', c, [rx, ry, rz], 7, 4))
    # かさぶたをつなぐ細い割れ（輪の上 → かさぶた → かさぶた）
    cracks = (((256, 14), (248, 24), (244, 34)), ((284, 16), (294, 26), (298, 36)), ((244, 34), (256, 48), (270, 56)),
              ((298, 36), (286, 48), (270, 56)), ((244, 34), (232, 28), (226, 24)), ((270, 56), (266, 68), (258, 76)))
    for j, ps in enumerate(cracks):
        pts = [on2(a, la, 0.45) for a, la in ps]
        out.append(K.tube('scrack%d' % j, 'heart', 'ch', pts, [0.3, 0.42, 0.28], 4))
    return out


def _build_base(v=None, stage=None):
    stage = stage or STAGE
    return heart_parts(stage) + shell(stage, v)


def build(v=None, stage=None):
    """The start shape with the 12/15 add-on parts (the canonical .bbmodel lists hold the hand-edited copies)."""
    stage = stage or STAGE
    return _build_base(v, stage) + smalls(stage, v)


def tri_count(F):
    return sum(len(p.tris()) for p in F)


def sil_sheet(out):
    tiles = []
    for v in 'ABC':
        F = build(v, 1)
        row = [K.render(F, yaw, 6, (300, 360), 7.0, VIEW_C, bg=(235, 235, 235, 255), flat=(30, 30, 34)) for yaw in (0, 90)]
        tiles.append(('%s  %d 三角' % (v, tri_count(F)), row))
    sheet = Image.new('RGBA', (610 * 3, 400), (250, 250, 250, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 18)
    for i, (nm, row) in enumerate(tiles):
        d.text((i * 610 + 6, 4), nm, fill=(20, 20, 20), font=font)
        for j, im in enumerate(row):
            sheet.paste(im, (i * 610 + j * 300, 34))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/heart_pet_up/emh_sil_1207.png'))
    elif cmd == 'bb':
        STAGE = int(sys.argv[2])
        F = _build_base(None, STAGE)   # base only: the add-ons come from the hand-edited part files
        K.to_bb(F, skeleton(STAGE), sys.argv[3], name='ember_heart_p%d' % STAGE)
        print('parts', len(F), 'tris', tri_count(F))
    elif cmd == 'part':   # add-on parts of one stage: part <stage> <function> <out>
        STAGE = int(sys.argv[2])
        K.to_bb(globals()[sys.argv[3]](STAGE), skeleton(STAGE), sys.argv[4], name='ember_heart_p%d_%s' % (STAGE, sys.argv[3]))
