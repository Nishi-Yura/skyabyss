# -*- coding: utf-8 -*-
"""骨の王 king_bone のメッシュの出発点（12/04、docs/STYLE.md 第 3・5 章）。

  python -I tools/models/mob/kbm_gen.py sil            # シルエット 3 案の一覧（単色・前・横・後ろ、プレイヤーと並べる）
  python -I tools/models/mob/kbm_gen.py bb <案> <出力.bbmodel>   # 出発点を Blockbench（free）へ。開くのは kbm.py open
骨の名前と支点は今の geo（tools/sources/king_bone_mesh/skeleton_1204.json の c0）と同じ。扇は sw_rib0〜7、支点は扇の中心。
座標は geo と同じ（1/16 ブロック、y 上、前 = -Z）。
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
SKEL = json.loads((ROOT / 'tools/sources/king_bone_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
FAN = np.array([0.0, 38.0, 8.5])
FAN_ANG = [-77 + 22 * i for i in range(8)]  # 度、+ が +X 側（今のアニメ kb_anim.sgn と同じ向き）


def skeleton(c=0):
    return SKEL['c%d' % c]['bones']


def P(*a):
    return np.array(a, float)


# ---------------------------------------------------------------------- 骨の部品
def vertebrae(prefix, bone, pts, r0, r1, gap=0.45, proc=True, mat='bn', every=1, discs=0):
    """折れ線に沿った椎骨（六角の短い筒 + 後ろへの棘突起）。半径は r0 → r1。"""
    pts = np.asarray(pts, float)
    seg = np.linalg.norm(np.diff(pts, axis=0), axis=1)
    L = np.concatenate([[0], np.cumsum(seg)])
    out = []
    n = max(2, int(L[-1] / (2 * max(r0, r1) * 0.55 + gap)))
    step = L[-1] / n
    for i in range(n):
        s0, s1 = i * step + gap / 2, (i + 1) * step - gap / 2
        a, b = np.interp(s0, L, pts[:, 0]), np.interp(s1, L, pts[:, 0])
        p0 = np.array([np.interp(s0, L, pts[:, k]) for k in range(3)])
        p1 = np.array([np.interp(s1, L, pts[:, k]) for k in range(3)])
        t = (s0 + s1) / 2 / L[-1]
        r = r0 + (r1 - r0) * t
        mid = (p0 + p1) / 2
        out.append(K.tube('%s_v%d' % (prefix, i), bone, mat, [p0, mid, p1], [r * 0.85, r, r * 0.85], 6, phase=math.pi / 6))
        if i < discs and i < n - 1:  # 継ぎ目の光る円板（背骨の線に沿う光の 1 系統）
            sg = (i + 1) * step
            q0 = np.array([np.interp(sg - gap * 0.7, L, pts[:, k]) for k in range(3)])
            q1 = np.array([np.interp(sg + gap * 0.7, L, pts[:, k]) for k in range(3)])
            out.append(K.tube('%s_d%d' % (prefix, i), bone, 'gl', [q0, q1], r * 0.72, 6, phase=math.pi / 6))
        if proc and i % every == 0:
            d = K._unit(p1 - p0)
            back = K._unit(np.cross(d, [1, 0, 0])) * (1 if np.cross(d, [1, 0, 0])[2] > 0 else -1)
            out.append(K.tube('%s_p%d' % (prefix, i), bone, mat, [mid, mid + back * (r * 1.9) - d * r * 0.5], [r * 0.45, 0], 4, tip1=True))
    return out


def rib(name, bone, s, y0, w, d, zc, droop, r=0.55, mat='bn', end=0.82):
    """背骨から前へ回る横向きの弧。s = ±1（左右）。φ: 0 = 背、π = 前。"""
    ph = np.linspace(0.12, math.pi * end, 7)
    pts = [P(s * w * math.sin(f), y0 - droop * (f / math.pi) ** 1.4, zc + d * math.cos(f)) for f in ph]
    rr = [r * (1.0 - 0.35 * i / 6) for i in range(7)]
    return K.tube(name, bone, mat, pts, rr, 4, flat=0.55, phase=math.pi / 4, tip1=False)


def claw_hand(pre, bone, s, wrist, mat='bn', size=1.0, spread=1.0):
    """浮く骨の手: 掌（平たい塊）+ 長い 4 本の指（3 節・先は鉤）+ 親指。手首から下へ垂れる。"""
    w = np.asarray(wrist, float)
    k = size
    out = [K.blob(pre + '_palm', bone, mat, w + P(0, -1.6 * k, -0.4 * k), [1.9 * k, 2.0 * k, 0.8 * k], 6, 4)]
    for j in range(4):
        x = (-1.5 + j) * 0.95 * k * spread
        base = w + P(s * x * 0.9, -3.2 * k, -0.4 * k)
        ln = (3.2 + (0.9 if j in (1, 2) else 0)) * k
        bend = -0.5 * k
        pts = [base, base + P(s * x * 0.25, -ln * 0.45, bend), base + P(s * x * 0.45, -ln * 0.85, bend * 2.6),
               base + P(s * x * 0.5, -ln * 1.05, bend * 4.6)]
        out.append(K.tube('%s_f%d' % (pre, j), bone, mat, pts, [0.45 * k, 0.4 * k, 0.32 * k, 0.0], 4, tip1=True, phase=math.pi / 4))
    tb = w + P(-s * 1.8 * k, -1.4 * k, -0.9 * k)
    out.append(K.tube(pre + '_thumb', bone, mat, [tb, tb + P(-s * 1.4 * k, -1.6 * k, -0.9 * k), tb + P(-s * 1.2 * k, -3.0 * k, -2.0 * k)],
                      [0.45 * k, 0.36 * k, 0.0], 4, tip1=True, phase=math.pi / 4))
    return out


def arm(s, mat='bn'):
    """浮く腕: 上腕の骨（肩から離れて浮く）と、前腕の二本の骨 + 手。s = -1 が arm_l（geo の -X）。"""
    a, f = ('arm_l', 'fore_l') if s < 0 else ('arm_r', 'fore_r')
    sh = P(s * 10.2, 36.6, 0.6)
    el = P(s * 10.8, 30.2, 0.4)
    out = [K.tube(a + '_hum', a, mat, [sh, (sh + el) / 2 + P(s * 0.3, 0, 0), el], [1.3, 0.95, 1.2], 6, phase=math.pi / 6)]
    out.append(K.blob(a + '_head', a, mat, sh + P(0, 0.4, 0), [1.8, 1.7, 1.7], 6, 4))
    wr = P(s * 11.4, 22.8, -2.2)
    e2 = el + P(0, -1.2, -0.2)
    out.append(K.tube(f + '_rad', f, mat, [e2 + P(s * 0.7, 0, -0.6), wr + P(s * 0.6, 0, -0.4)], [0.75, 0.6], 5))
    out.append(K.tube(f + '_uln', f, mat, [e2 + P(-s * 0.5, 0.4, 0.6), wr + P(-s * 0.6, 0, 0.4)], [0.95, 0.55], 5))
    out.append(K.blob(f + '_elb', f, mat, e2 + P(0, 0.3, 0.3), [1.45, 1.3, 1.3], 6, 4))
    out += claw_hand(f + '_h', f, s, wr, mat, size=1.4)
    return out


def skull(mat='bn'):
    """獣の頭蓋: 丸い脳函・長い鼻づら（先細り）・開いた下あご・眉の張り・頬骨・巻いた角・不揃いの目の窪み。"""
    out = []
    out.append(K.blob('sk_cran', 'head', mat, P(0, 45.2, 0.6), [3.5, 3.3, 4.0], 8, 5,
                      fn=lambda p, d: p + P(0, 0, 0.6) * max(0, d[2]) - P(0, 0.5, 0) * max(0, -d[1])))
    # 鼻づら: 六角の輪を先細りに（横に広く・上は平ら）
    rings = []
    for i, t in enumerate(np.linspace(0, 1, 5)):
        z = -1.2 - 6.4 * t
        y = 44.4 - 1.4 * t - 0.5 * t * t
        w = 3.0 * (1 - 0.45 * t)
        h = 2.5 * (1 - 0.40 * t)
        rings.append([P(w * 0.55, y + h * 0.55, z), P(w, y, z), P(w * 0.8, y - h * 0.6, z),
                      P(-w * 0.8, y - h * 0.6, z), P(-w, y, z), P(-w * 0.55, y + h * 0.55, z)])
    out.append(K.loft('sk_snout', 'head', mat, rings, tip1=P(0, 42.4, -8.3)))
    # 下あご（開いて下へ）: V の二本の枝 + 前のつなぎ
    for s in (-1, 1):
        out.append(K.tube('sk_jaw%d' % (s > 0), 'head', mat, [P(s * 2.7, 43.0, -0.6), P(s * 2.3, 41.0, -3.4), P(s * 1.2, 39.8, -6.4)],
                          [0.85, 0.7, 0.6], 4, flat=0.6, phase=math.pi / 4))
    out.append(K.tube('sk_chin', 'head', mat, [P(-1.3, 39.8, -6.4), P(1.3, 39.8, -6.4)], 0.65, 4, phase=math.pi / 4))
    # 歯: 上 2・下 3（不揃い）
    for i, (x, z, ln) in enumerate([(-1.4, -6.4, 1.7), (1.2, -4.6, 1.2)]):
        out.append(K.tube('sk_tu%d' % i, 'head', mat, [P(x, 42.4, z), P(x * 1.05, 42.4 - ln, z - 0.2)], [0.35, 0], 4, tip1=True))
    for i, (x, z, ln) in enumerate([(-0.9, -6.0, 1.3), (1.3, -5.2, 1.0), (1.8, -3.4, 0.7)]):
        out.append(K.tube('sk_tl%d' % i, 'head', mat, [P(x, 40.2, z), P(x, 40.2 + ln, z + 0.2)], [0.32, 0], 4, tip1=True))
    # 眉の張りと頬骨
    for s in (-1, 1):
        out.append(K.tube('sk_brow%d' % (s > 0), 'head', mat, [P(s * 0.6, 46.4, -2.2), P(s * 2.6, 46.0, -2.4), P(s * 3.8, 45.0, -1.2)],
                          [0.7, 0.8, 0.5], 4, phase=math.pi / 4))
        out.append(K.tube('sk_cheek%d' % (s > 0), 'head', mat, [P(s * 3.0, 43.4, -3.4), P(s * 3.6, 43.2, -1.0), P(s * 3.3, 44.0, 1.2)],
                          [0.6, 0.7, 0.5], 4, phase=math.pi / 4))
    # 目の窪み（暗い）: 左 = 傾いた縦の裂け目、右 = 小さな丸
    out.append(K.blob('sk_sockL', 'head', 'sk', P(-2.0, 44.7, -2.6), [0.8, 1.5, 0.7], 6, 4, rot=K.rot_m(0, 0, -20)))
    out.append(K.blob('sk_sockR', 'head', 'sk', P(2.1, 45.0, -2.5), [0.8, 0.8, 0.6], 6, 4))
    out.append(K.blob('sk_eyeL', 'head', 'gl', P(-2.05, 44.3, -3.05), [0.35, 0.7, 0.3], 4, 3, rot=K.rot_m(0, 0, -20)))
    out.append(K.blob('sk_eyeR', 'head', 'gl', P(2.15, 45.0, -2.95), [0.3, 0.3, 0.25], 4, 3))
    return out


def horns(mat='bn'):
    out = []
    for s in (-1, 1):
        pts = []
        for i in range(7):
            t = i / 6
            a = math.radians(-30 + 250 * t)
            r = 3.6 * (1 - 0.35 * t)
            pts.append(P(s * (3.4 + 2.2 * t), 47.0 + math.sin(a) * r * 0.9, 1.6 + math.cos(a) * r - 1.0))
        if s > 0:  # 右の角は折れて短い
            pts = pts[:4]
        out.append(K.tube('hn%d' % (s > 0), 'head', mat, pts, [1.05 - 0.13 * i for i in range(len(pts) - 1)] + [0.0 if s < 0 else 0.45], 6,
                          tip1=s < 0, phase=math.pi / 6))
    return out


def crown_spikes(n=5, ln=4.0, mat='bn'):
    out = []
    for i in range(n):
        a = math.radians(-50 + 100 * i / (n - 1))
        base = P(math.sin(a) * 2.2, 47.6, 1.4 + math.cos(a) * 0.6)
        l = ln * (1.25 if i == n // 2 else (0.8 if i % 2 else 1.0))
        tip = base + P(math.sin(a) * l * 0.5, l, l * 0.45)
        out.append(K.tube('cr%d' % i, 'crown', mat, [base, base * 0.5 + tip * 0.5 + P(0, 0, 0.4), tip], [0.6, 0.4, 0.0], 4, tip1=True))
    return out


def fan(count=8, long_=21.0, short=14.5, mat='bn', skip=()):
    """背の肋の扇: 扇の中心から放射する先細りの湾曲した骨。長短を交互、4 番は折れ、1 番は内へ曲がる。"""
    out = []
    for i in range(count):
        if i in skip:
            continue
        a = math.radians(FAN_ANG[i])
        ln = long_ if i % 2 == 0 else short
        if i == 4:
            ln *= 0.55
        pts = []
        for j in range(6):
            t = j / 5
            r = 7.5 + (ln - 7.5) * t
            aa = a + (0.18 * t * t if i == 1 else 0.0) * (1 if a < 0 else -1) + 0.22 * t * t * (1 if a > 0 else -1)
            pts.append(FAN + P(math.sin(aa) * r, math.cos(aa) * r, 1.2 + 2.6 * t * t))
        rr = [1.55, 1.4, 1.2, 0.95, 0.6, 0.0 if i != 4 else 0.55]
        out.append(K.tube('fan%d' % i, 'sw_rib%d' % i, mat, pts, rr, 5, tip1=i != 4, phase=math.pi / 5))
        # 根元の節（扇の中心側の暗い節）
        out.append(K.blob('fanj%d' % i, 'sw_rib%d' % i, 'bd', pts[0], [1.1, 1.1, 1.1], 5, 3))
    # 4 番の折れた先の欠片（離れて浮く）
    a = math.radians(FAN_ANG[4])
    p0 = FAN + P(math.sin(a) * 13.5, math.cos(a) * 13.5, 4.0)
    out.append(K.tube('fan4_frag', 'sw_rib4', mat, [p0, p0 + P(math.sin(a) * 3.5, math.cos(a) * 3.5, 1.0)], [0.4, 0.0], 5, tip1=True))
    return out


def ribcage(levels=7, mat='bn'):
    out = []
    for k in range(levels):
        y = 38.2 - k * 1.55
        mid = 1 - abs(k - 2.6) / 4.5
        w = 4.6 + 2.0 * mid
        d = 3.4 + 1.1 * mid
        for s in (-1, 1):
            out.append(rib('rib%d_%d' % (k, s > 0), 'chest', s, y, w + 0.4, d + 0.3, 1.2, 2.2 + 0.25 * k, r=0.84 - 0.04 * k))
    # 鎖骨と肩甲（肩の線）
    for s in (-1, 1):
        out.append(K.tube('clav%d' % (s > 0), 'chest', mat, [P(s * 0.8, 39.0, -1.8), P(s * 4.5, 39.6, -0.6), P(s * 7.6, 39.2, 1.2)],
                          [0.8, 0.85, 0.95], 5))
        out.append(K.loft('scap%d' % (s > 0), 'chest', 'bn', [
            [P(s * 2.2, 38.8, 4.2), P(s * 5.8, 39.2, 3.2), P(s * 5.6, 39.2, 2.4), P(s * 2.2, 38.8, 3.4)],
            [P(s * 2.6, 36.0, 4.6), P(s * 5.0, 35.6, 4.0), P(s * 4.8, 35.6, 3.2), P(s * 2.6, 36.0, 3.8)],
            [P(s * 3.0, 33.6, 4.6), P(s * 3.6, 33.4, 4.4), P(s * 3.5, 33.4, 3.8), P(s * 3.0, 33.6, 3.9)]]))
    # 胸骨（短い）と核
    out.append(K.tube('stern', 'chest', mat, [P(0, 38.6, -2.7), P(0, 34.2, -3.3)], [0.8, 0.6], 4, flat=0.5, phase=math.pi / 4))
    out.append(K.blob('core', 'chest', 'gl', P(0, 32.6, 0.8), [1.1, 1.4, 1.1], 6, 4))
    return out


def spine_upper(mat='bn'):
    return vertebrae('spU', 'chest', [P(0, 27.0, 2.6), P(0, 31, 3.6), P(0, 35, 3.8), P(0, 38.6, 2.8), P(0, 41.4, 0.8)], 1.5, 1.2, discs=20)


def pelvis(mat='bn'):
    out = []
    for s in (-1, 1):
        out.append(K.loft('ilium%d' % (s > 0), 'body', mat, [
            [P(s * 1.0, 24.0, 3.0), P(s * 4.4, 25.0, 1.8), P(s * 4.2, 24.8, 1.1), P(s * 1.0, 24.0, 2.3)],
            [P(s * 1.0, 22.4, 2.8), P(s * 4.8, 22.6, 0.6), P(s * 4.5, 22.6, -0.1), P(s * 1.0, 22.4, 2.0)],
            [P(s * 1.0, 20.6, 2.2), P(s * 2.8, 20.2, 0.2), P(s * 2.6, 20.2, -0.4), P(s * 1.0, 20.6, 1.5)]]))
    return out


# ---------------------------------------------------------------------- 布
def drape(name, bone, mat, top, bottom, width_top, width_bot, depth, n=9, hem=None, thick=0.6, z0=None, around=0.9):
    """背に垂れる布（三日月の断面を下へ伸ばした閉じた板）。hem(i) で裾の長さを列ごとに変える（裂けた裾）。"""
    rings = []
    rows = 6
    for r_ in range(rows):
        t = r_ / (rows - 1)
        y = top[1] + (bottom[1] - top[1]) * t
        cz = top[2] + (bottom[2] - top[2]) * t
        w = width_top + (width_bot - width_top) * t
        outer, inner = [], []
        for j in range(n):
            a = -around + 2 * around * j / (n - 1)
            yy = y
            if hem is not None and r_ == rows - 1:
                yy = y + hem(j)
            x = top[0] + (bottom[0] - top[0]) * t + math.sin(a) * w
            z = cz + (1 - math.cos(a)) * -depth
            outer.append(P(x, yy, z + thick / 2))
            inner.append(P(x, yy, z - thick / 2))
        rings.append(outer + inner[::-1])
    # 端は表と裏を結ぶ帯で塞ぐ（重心への扇だと三日月の内側に膜が張る）
    p = K.loft(name, bone, mat, rings, cap0=None, cap1=None)
    m = len(rings[0])
    nn = m // 2
    flip = p.F[0] != [0, 1, m + 1, m]
    b = (len(rings) - 1) * m
    for j in range(nn - 1):
        top = [j + 1, j, m - 1 - j, m - 2 - j]
        bot = [b + j, b + j + 1, b + m - 2 - j, b + m - 1 - j]
        p.F.append(top[::-1] if flip else top)
        p.F.append(bot[::-1] if flip else bot)
    return p


# ---------------------------------------------------------------------- 3 案
def tail_coil(mat='bn'):
    pts = [P(0, 21.0, 2.2), P(1.2, 17.5, 1.2), P(-0.8, 13.5, -0.4), P(0.6, 9.5, 0.2)]
    for i in range(14):
        a = math.radians(-90 + 360 * 1.5 * i / 13)
        r = 8.0 - 5.0 * i / 13
        pts.append(P(math.cos(a) * r, 3.2 - 2.0 * i / 13, math.sin(a) * r + 0.5))
    out = vertebrae('tail', 'body', pts, 1.7, 0.6, gap=0.4, every=2, discs=5)
    return out


def head_scale(F, k=1.35):
    piv = P(0, 41.0, 0.0)
    for p in F:
        if p.bone in ('head', 'crown'):
            p.V = (p.V - piv) * k + piv
    return F


def build(variant):
    F = []
    F += head_scale(skull() + horns() + crown_spikes(*((3, 3.0) if variant == 'A' else (5, 5.0) if variant == 'B' else (3, 2.5))))
    F += spine_upper() + ribcage() + arm(-1) + arm(1)
    if variant == 'A':  # 背骨の蛇王: 脚なし、背骨が尾になって地を巻く。背にだけ裂けた黒い布。扇 8 本
        F += pelvis() + tail_coil()
        F += fan()
        for k, (x0, ln) in enumerate(((-4.4, 21.0), (0.2, 31.0), (4.6, 15.0))):  # 肩甲から垂れる裂けた布 3 枚（前から背骨が見える）
            F.append(drape('cape%d' % k, 'chest', 'cl', P(x0, 38.8, 5.2), P(x0 * 1.6, 38.8 - ln, 6.4 + ln * 0.18), 2.6, 3.6, 0.7, n=5,
                           hem=lambda j, k=k: [1.5, 0.0, 2.6, 0.4, 1.8][(j + k) % 5], around=0.7))
    elif variant == 'B':  # 肋の裳裾: 腰から裾へ広がる長い肋の籠の中に黒い布の鐘。骨の棘の冠。扇は 4 本
        F += pelvis()
        F += fan(skip=(0, 2, 5, 7), long_=17.0)
        rings = []
        for i, t in enumerate(np.linspace(0, 1, 6)):
            y = 22.0 - 21.4 * t
            r = 4.6 + 7.0 * t ** 1.3
            rings.append([P(math.cos(a) * r, y + (0 if i < 5 else [0, 1.6, 0.4, 2.2, 0.8, 0, 1.4, 0.2, 1.8, 0.6][j]),
                            math.sin(a) * r + 0.6) for j, a in enumerate(np.linspace(0, 2 * math.pi, 10, endpoint=False))])
        F.append(K.loft('skirt', 'body', 'cl', rings))
        for j in range(12):
            a = 2 * math.pi * (j + 0.5) / 12
            bone = 'robe_f' if math.sin(a) < 0 else 'robe_b'
            pts = [P(math.cos(a) * (5.2 + 7.6 * t ** 1.25), 22.6 - 22.0 * t + 1.4 * math.sin(math.pi * t), math.sin(a) * (5.2 + 7.6 * t ** 1.25) + 0.6)
                   for t in np.linspace(0, 1, 6)]
            F.append(K.tube('srib%d' % j, bone, 'bn', pts, [0.7, 0.65, 0.6, 0.5, 0.4, 0.0], 4, tip1=True, phase=math.pi / 4))
        F.append(K.tube('belt', 'body', 'rd', [P(math.cos(a) * 5.4, 22.4, math.sin(a) * 5.4 + 0.6) for a in np.linspace(0, 2 * math.pi, 13)], 0.7, 4))
    else:  # C 屈む骸獣: 骨の二本脚で屈み、長い腕を地へ垂らす。扇は背の棘の列。布は肩から背を覆う
        for s, lg in ((-1, 'leg_l'), (1, 'leg_r')):
            F.append(K.tube(lg + '_th', lg, 'bn', [P(s * 3.4, 21.0, 0.0), P(s * 5.0, 14.0, -4.0)], [1.2, 0.9], 6))
            F.append(K.tube(lg + '_sh', lg, 'bn', [P(s * 5.0, 14.0, -4.0), P(s * 5.2, 7.0, 2.0)], [0.9, 0.7], 6))
            F.append(K.tube(lg + '_ft', lg, 'bn', [P(s * 5.2, 7.0, 2.0), P(s * 5.4, 0.6, 0.0), P(s * 5.6, 0.4, -4.4)], [0.7, 0.6, 0.0], 5, tip1=True))
        F += pelvis() + vertebrae('spT', 'body', [P(0, 22, 2.4), P(0, 18, 5), P(0, 15, 9), P(0, 13, 14)], 1.0, 0.4, every=2)
        F += fan(skip=(0, 7), long_=13.0, short=9.0)
        F.append(drape('cape', 'chest', 'cl', P(0, 40.4, 3.0), P(0, 16.0, 9.0), 8.6, 10.0, 3.4,
                       hem=lambda j: [2.0, 0.5, 3.5, 1.0, 0.0, 1.5, 4.0, 0.5, 2.0][j]))
    return F


def adds_1204():
    """kbm1 のあとに足す部品（Blockbench の直しを残すため別の .bbmodel）。
    腰の背骨（body。骨盤から胸の背骨の下へ食い込む）・首の骨（head。胸の背骨の上と頭蓋に食い込む）・
    周 1（c1x_）: 尾の背の棘・冠の棘 2 本・下あごの牙。周 2（c2x_）: 前へ曲がる二つ目の角・肩甲の棘・扇の根元の欠片。"""
    F = []
    F += vertebrae('spL', 'body', [P(0, 20.4, 2.4), P(0, 24.0, 2.9), P(0, 28.2, 2.7)], 1.65, 1.5, discs=4)
    F += head_scale(vertebrae('spN', 'head', [P(0, 40.0, 1.6), P(0, 41.6, 1.4), P(0, 43.4, 1.0)], 1.0, 0.9, proc=False))
    # 周 1
    for i, (y, z) in enumerate(((17.5, 3.2), (13.6, 1.6), (9.6, 2.2))):
        F.append(K.tube('c1x_tsp%d' % i, 'body', 'bn', [P(0, y, z), P(0, y + 0.8, z + 2.6)], [0.5, 0.0], 4, tip1=True))
    F += [p for p in head_scale([K.tube('c1x_cr%d' % k, 'crown', 'bn', [P(s * 2.8, 47.2, 0.4), P(s * 4.4, 50.4, 2.4)], [0.5, 0.0], 4, tip1=True)
                                 for k, s in enumerate((-1, 1))])]
    F += head_scale([K.tube('c1x_tusk', 'head', 'bn', [P(-2.0, 40.6, -3.2), P(-2.4, 43.0, -3.8)], [0.45, 0.0], 4, tip1=True)])
    # 周 2
    for s in (-1, 1):
        F += head_scale([K.tube('c2x_hn%d' % (s > 0), 'head', 'bn', [P(s * 3.0, 45.0, -1.0), P(s * 4.6, 46.2, -3.2), P(s * 4.4, 48.2, -4.6)],
                                [0.6, 0.4, 0.0], 5, tip1=True)])
        F.append(K.tube('c2x_ssp%d' % (s > 0), 'chest', 'bn', [P(s * 4.6, 38.8, 3.6), P(s * 6.6, 42.4, 5.4)], [0.55, 0.0], 4, tip1=True))
    return F


def cloak_1204():
    """v3（12/04）: 背の裂けた外套 1 枚（肩から地へ。骨の後ろに暗い地を作る）。前は開けて背骨と肋を見せる。"""
    tears = [4.5, 1.0, 3.0, 0.0, 4.5, 2.0, 0.5, 4.0, 1.5, 5.0, 2.5]  # 段の間 6.7 より浅く
    return [drape('cloak', 'chest', 'cl', P(0, 39.6, 5.0), P(0, 6.0, 9.0), 6.4, 10.5, 3.2, n=11,
                  hem=lambda j: tears[j], around=1.2, thick=0.8)]


def collar_1204():
    """v4（12/04）: 頭の後ろに立つ裂けた襟（外套と同じ布）。淡い輪や空の前で頭蓋を暗い地に乗せる。"""
    tips = [3.5, 0.6, 2.4, 1.0, 4.0, 1.6, 3.6, 0.4, 2.8, 0.9, 3.2]
    return [drape('collar', 'chest', 'cl', P(0, 38.6, 5.4), P(0, 51.5, 9.6), 6.0, 9.5, 3.0, n=11,
                  hem=lambda j: tips[j], around=1.2, thick=0.7)]


def lean_c(F):
    """C 案だけ: 胸から上を前へ倒す（支点はそのまま。形だけの確かめ用）。"""
    R = K.rot_m(28, 0, 0)
    piv = P(0, 27, 1.08)
    for p in F:
        if p.bone not in ('body', 'leg_l', 'leg_r', 'robe_f', 'robe_b', 'root'):
            p.V = (p.V - piv) @ R.T + piv
    return F


def tri_count(F):
    return sum(len(f) - 2 for p in F for f in p.F)


def sil_sheet(out):
    views = [('前', 0, 0), ('横', 90, 0), ('後ろ', 180, 0)]
    rows = []
    for v in 'ABC':
        F = build(v)
        if v == 'C':
            F = lean_c(F)
        row = []
        for _, yaw, pit in views:
            im = K.render(F, yaw, pit, (300, 380), 5.2, (0, 29, 0), flat=(214, 206, 190))
            pl = K.render([], 0, 0, (300, 380), 5.2, (0, 29, 0), bg=(0, 0, 0, 0), extra=[(p, (90, 130, 200)) for p in K.player_box(-24)])
            im.alpha_composite(pl)
            row.append(im)
        rows.append((v, tri_count(F), row))
    W = 300 * 3
    sheet = Image.new('RGBA', (W, 380 * 3 + 30 * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    try:
        from PIL import ImageFont
        font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 18)
    except Exception:
        font = None
    names = {'A': 'A 背骨の蛇王（尾で地を巻く・扇 8 本）', 'B': 'B 肋の裳裾（肋の籠の裾・棘の冠）', 'C': 'C 屈む骸獣（二本脚・長い腕）'}
    for r, (v, tc, row) in enumerate(rows):
        y = r * 410
        d.text((8, y + 4), '%s  %d 三角形   前 / 横 / 後ろ（左の青はプレイヤー）' % (names[v], tc), fill=(230, 230, 230), font=font)
        for i, im in enumerate(row):
            sheet.paste(im, (i * 300, y + 30))
    sheet.save(out)
    print(out, [(v, tc) for v, tc, _ in rows])


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/king_bone_mesh_sil_1204.png'))
    elif cmd == 'bb-add':
        F = adds_1204()
        K.to_bb(F, skeleton(0), sys.argv[2], name='king_bone_add')
        print('parts', len(F), 'tris', tri_count(F))
    elif cmd == 'bb-collar':
        F = collar_1204()
        K.to_bb(F, skeleton(0), sys.argv[2], name='king_bone_collar')
        print('parts', len(F), 'tris', tri_count(F))
    elif cmd == 'bb-cloak':
        F = cloak_1204()
        K.to_bb(F, skeleton(0), sys.argv[2], name='king_bone_cloak')
        print('parts', len(F), 'tris', tri_count(F))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(0), sys.argv[3], name='king_bone_' + sys.argv[2])
        print('parts', len(F), 'tris', tri_count(F))
