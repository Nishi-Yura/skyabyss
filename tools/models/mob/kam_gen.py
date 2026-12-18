# -*- coding: utf-8 -*-
"""灰の王 king_ash のメッシュの出発点（12/04、docs/STYLE.md 第 3・5 章。見本は骨の王 kbm_gen.py）。

  python -I tools/models/mob/kam_gen.py sil [<出力.png>]          # シルエット 3 案（単色・前・横・後ろ、プレイヤーと並べる）
  python -I tools/models/mob/kam_gen.py bb <案> <出力.bbmodel>     # 出発点を Blockbench（free）へ。開くのは kam.py open
モチーフ（15_high_poly の「灰の王 = 炉」と 12/03 の箱の版から残すもの）: 鋳鉄の釜の胴と帯と鋲、正面のアーチの焚き口（格子と燠）、
横の光る通気口、背の炉と煙突、背から扇に開く煤の帯 12 本（sw_rag0〜11）、大きな拳、煤の長衣、目は不揃いの裂け目。
骨の名前と支点は今の geo（tools/sources/king_ash_mesh/skeleton_1204.json の c0）と同じ。座標は geo と同じ（1/16 ブロック、y 上、前 = -Z）。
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
SKEL = json.loads((ROOT / 'tools/sources/king_ash_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
RAG_Y, RAG_Z = 49.8258, 8.2518


def skeleton(c=0):
    return SKEL['c%d' % c]['bones']


def P(*a):
    return np.array(a, float)


def ring(cx, y, cz, rx, rz, n=10, ph=0.0, squash_front=0.0):
    """楕円の輪。squash_front > 0 で前（-Z）を平らに寄せる。"""
    out = []
    for j in range(n):
        a = 2 * math.pi * j / n + ph
        z = math.cos(a) * rz
        if z < 0:
            z *= (1 - squash_front)
        out.append(P(cx + math.sin(a) * rx, y, cz + z))
    return out


def loop_tube(name, bone, mat, cx, y, cz, rx, rz, r, n=14, sides=4, front_gap=None):
    """輪の帯（閉じた環）。front_gap=(a0,a1) 度 の範囲は抜く（焚き口の前など）→ 開いた弧。"""
    pts = []
    for j in range(n + 1):
        a = 2 * math.pi * j / n
        deg = (math.degrees(a) + 360) % 360
        if front_gap and front_gap[0] < deg < front_gap[1]:
            continue
        pts.append(P(cx + math.sin(a) * rx, y, cz + math.cos(a) * rz))
    if front_gap:
        # 抜いた所から始まるよう並べ替える
        k = next(i for i in range(1, len(pts)) if np.linalg.norm(pts[i] - pts[i - 1]) > 2 * max(rx, rz) * math.sin(math.pi / n) * 1.5)
        pts = pts[k:] + pts[1:k]
    return K.tube(name, bone, mat, pts, r, sides, phase=math.pi / 4)


def shell(name, bone, mat, a0, a1, rows, n=8, thick=0.7, hem=None):
    """前後に分けた長衣の殻（閉じた板）。rows = [(y, rx, rz, cz)]、a0〜a1 は角度（度、0 = 後ろ +Z、90 = +X）。"""
    rings = []
    for r_, (y, rx, rz, cz) in enumerate(rows):
        outer, inner = [], []
        for j in range(n):
            a = math.radians(a0 + (a1 - a0) * j / (n - 1))
            yy = y + (hem(j) if hem is not None and r_ == len(rows) - 1 else 0.0)
            ox, oz = math.sin(a) * rx, cz + math.cos(a) * rz
            ix, iz = math.sin(a) * (rx - thick), cz + math.cos(a) * (rz - thick)
            outer.append(P(ox, yy, oz))
            inner.append(P(ix, yy, iz))
        rings.append(outer + inner[::-1])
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
    # 縦の端（a0 と a1 の切り口）
    R = len(rings)
    for e in (0, nn - 1):
        for r_ in range(R - 1):
            o0, o1 = r_ * m + e, (r_ + 1) * m + e
            i0, i1 = r_ * m + (m - 1 - e), (r_ + 1) * m + (m - 1 - e)
            q = [o0, o1, i1, i0] if e == 0 else [o0, i0, i1, o1]
            p.F.append(q[::-1] if flip else q)
    return p


# ---------------------------------------------------------------------- 部品
def kettle(k):
    """胴の釜（chest）: 鋳鉄の樽。k = 案ごとの寸法 dict。"""
    cy, h, w, d, cz = k['cy'], k['h'], k['w'], k['d'], k['cz']
    prof = [(-0.50, 0.66), (-0.40, 0.86), (-0.18, 1.0), (0.10, 1.02), (0.32, 0.92), (0.46, 0.70), (0.50, 0.46)]
    rings = [ring(0, cy + t * h, cz, w * s, d * s, 12, math.pi / 12, 0.18) for t, s in prof]
    out = [K.loft('kettle', 'chest', 'ir', rings)]
    for i, t in enumerate((-0.30, 0.22)):
        s = np.interp(t, [p[0] for p in prof], [p[1] for p in prof])
        out.append(loop_tube('band%d' % i, 'chest', 'cu', 0, cy + t * h, cz, w * s + 0.15, d * s * 0.95 + 0.15, 0.55, 16, 4,
                             front_gap=(150, 210) if i == 0 else None))
        for j in range(10):
            a = 2 * math.pi * (j + 0.5) / 10
            if i == 0 and 150 < math.degrees(a) < 210:
                continue
            c = P(math.sin(a) * (w * s + 0.55), cy + t * h, cz + math.cos(a) * (d * s * 0.95 + 0.55))
            out.append(K.blob('rv%d_%d' % (i, j), 'chest', 'ir', c, [0.42, 0.42, 0.42], 4, 3))
    return out


def firebox(k):
    """正面のアーチの焚き口: 暗い穴（sk）+ 奥の燠（gl）+ 縦の格子 3 本 + アーチの枠（cu）。"""
    cy, cz, d = k['cy'], k['cz'], k['d']
    zf = cz - d * 0.82 * 1.0
    y0, y1, hw = cy - 0.30 * k['h'], cy + 0.05 * k['h'], 2.6
    out = [K.blob('fb_hole', 'chest', 'sk', P(0, (y0 + y1) / 2, zf + 0.9), [hw, (y1 - y0) / 2 + 0.3, 1.2], 8, 5)]
    out.append(K.blob('core', 'chest', 'gl', P(0, (y0 + y1) / 2 - 0.6, zf - 0.1), [hw * 0.82, (y1 - y0) / 2 - 0.5, 0.7], 6, 4))
    for i, x in enumerate((-1.3, 0.0, 1.3)):
        out.append(K.tube('fb_bar%d' % i, 'chest', 'ir', [P(x, y0 - 0.2, zf - 0.45), P(x, y1 + 0.4, zf - 0.45)], 0.34, 4, phase=math.pi / 4))
    arch = [P(-hw - 0.3, y0 - 0.5, zf - 0.2)] + [P(-math.cos(a) * (hw + 0.3), y1 - 1.2 + math.sin(a) * 2.2, zf - 0.35)
                                                   for a in np.linspace(0, math.pi, 7)] + [P(hw + 0.3, y0 - 0.5, zf - 0.2)]
    out.append(K.tube('fb_arch', 'chest', 'cu', arch, 0.6, 4, phase=math.pi / 4))
    out.append(K.tube('fb_sill', 'chest', 'cu', [P(-hw - 0.8, y0 - 0.7, zf - 0.1), P(hw + 0.8, y0 - 0.7, zf - 0.1)], 0.65, 4, phase=math.pi / 4))
    return out


def vents(k):
    """横の光る通気口（左右に 3 本の横の裂け目 + 上の庇）。"""
    out = []
    cy, w, cz = k['cy'], k['w'], k['cz']
    for s in (-1, 1):
        x = s * (w * 1.0 - 0.1)
        for i in range(3):
            y = cy + 0.06 * k['h'] - i * 1.3
            out.append(K.tube('vent%d_%d' % (s > 0, i), 'chest', 'gl', [P(x, y, cz - 1.6), P(x, y, cz + 1.6)], 0.32, 4, flat=0.5))
        out.append(K.tube('vhood%d' % (s > 0), 'chest', 'cu', [P(x + s * 0.4, cy + 0.06 * k['h'] + 1.1, cz - 2.2),
                                                              P(x + s * 0.4, cy + 0.06 * k['h'] + 1.1, cz + 2.2)], 0.5, 4, flat=0.45))
    return out


def back_furnace(k):
    """背の炉（chest）: 背の瘤 + 3 本の煙突（縁・中の火）+ 煤の帯の付け根の横木（sw_rag の支点の並び）。"""
    cy, d, cz, h = k['cy'], k['d'], k['cz'], k['h']
    out = [K.blob('hump', 'chest', 'ir', P(0, cy + 0.12 * h, cz + d * 0.9), [5.0, 5.6, 3.0], 8, 5)]
    tops = []
    for i, (x, lean, ln) in enumerate(((-3.8, -0.6, 8.0), (0.2, 0.0, 10.0), (3.9, 0.5, 6.5))):
        b = P(x, cy + 0.12 * h + 2.0, cz + d * 0.9 + 1.2)
        t = b + P(lean * 3.0, ln, 2.2 + 0.3 * abs(x))
        tops.append(t)
        out.append(K.tube('chim%d' % i, 'chest', 'ir', [b, (b + t) / 2 + P(0, 0, 0.4), t], [1.75, 1.55, 1.45], 6, phase=math.pi / 6))
        d_ = K._unit(t - b)
        out.append(K.tube('chimr%d' % i, 'chest', 'cu', [t - d_ * 0.7, t + d_ * 0.5], 2.05, 6, phase=math.pi / 6))
        out.append(K.tube('chimf%d' % i, 'chest', 'gl', [t + d_ * 0.2, t + d_ * 0.62], 1.3, 6, phase=math.pi / 6))
    # 横木: 煙突の途中を通る鉄の軛（帯の支点の高さ）
    yoke = [P(-10.4, RAG_Y - 0.6, RAG_Z - 0.4), P(-5.0, RAG_Y + 0.2, RAG_Z), P(0, RAG_Y + 0.5, RAG_Z + 0.1),
            P(5.0, RAG_Y + 0.2, RAG_Z), P(9.2, RAG_Y - 0.6, RAG_Z - 0.4)]
    out.append(K.tube('yoke', 'chest', 'cu', yoke, 1.8, 6, phase=math.pi / 6))  # v4（12/05）: 外套を吊る太い鉄の棒
    for i, x in enumerate((-6.5, 6.0)):  # 横木を背へ留める斜めの支柱
        out.append(K.tube('strut%d' % i, 'chest', 'ir', [P(x * 0.45, cy + 0.2 * h, cz + d * 0.8), P(x, RAG_Y - 0.4, RAG_Z)], 0.55, 4))
    return out


def rags(k):
    """煤の帯 12 本（sw_rag0〜11）: 横木から扇に開く、先細りでよじれた布の刃。長短は不揃い、7 番は裂けて短い。"""
    out = []
    piv = {b['name']: P(*b['pivot']) for b in skeleton(0)}
    lens = [12, 18, 15, 21, 10, 14, 13, 19, 9, 20, 16, 11]
    for i in range(12):
        p0 = piv['sw_rag%d' % i]
        # v2: 左右 2 枚の翼（0〜5 が左、6〜11 が右）。頭の上は空け、間隔と長さを不揃いに
        wing = [-112, -96, -83, -66, -52, -38, 36, 50, 63, 81, 94, 110]
        u = wing[i] / 112.0
        a = math.radians(wing[i])
        ln = lens[i] * k.get('rag', 1.0)
        droop = 0.30 * abs(u) ** 1.5  # 外の帯の先は煤の重さで垂れる
        pts, rr = [], []
        for j in range(7):
            t = j / 6
            r = ln * t
            r = r - 1.4 * (1 - t)  # 付け根は軛の中から（根元を 1.4 沈める）
            pts.append(p0 + P(math.sin(a) * r, math.cos(a) * r - droop * ln * t * t, 0.8 * t + 3.2 * t * t))
            rr.append([1.35, 1.6, 1.5, 1.25, 0.95, 0.55, 0.0][j])
        out.append(K.tube('rag%d' % i, 'sw_rag%d' % i, 'cl', pts, rr, 4, flat=0.28, phase=math.pi / 4, tip1=True,
                          up=(math.cos(a), -math.sin(a), 0.0), twist=0.6 * (1 if i % 2 else -1)))  # 幅は扇の面の中（前から見て広い）
    return out


def rags_v3(k):
    """v3: 煤の翼を垂れる煤の外套に。軛から肩の外へ下がり、外の帯ほど先が前（-z）へ巻く。先は燠の色。"""
    out = []
    piv = {b['name']: P(*b['pivot']) for b in skeleton(0)}
    wing = [-122, -134, -146, -157, -166, 20, -26, 163, 152, 141, 130, 118]  # 5・6 は上へ立つ煙の筋（上の縁の直線を崩す）
    lens = [17, 24, 20, 27, 22, 16, 12, 21, 28, 19, 23, 16]
    for i in range(12):
        p0 = piv['sw_rag%d' % i]
        a = math.radians(wing[i])
        u = (180 - abs(wing[i])) / 62.0  # 1 = 外へ張る帯、0 = 背に垂れる帯
        ln = lens[i] * k.get('rag', 1.0)
        pts, rr = [], []
        for j in range(7):
            t = j / 6
            r = ln * t - 1.4 * (1 - t)
            out_ = math.sin(a) * r * (1.0 + 0.25 * t * u)
            up_ = math.cos(a) * r
            fz = 1.2 * t - (2.0 + 4.0 * u) * t ** 2.0  # 外の帯ほど先が前へ巻いて体を包む
            if abs(wing[i]) < 90:
                fz = 0.8 * t + 3.5 * t ** 2.0  # 煙の筋は後ろへ流れる
            pts.append(p0 + P(out_, up_, fz))
            rr.append([1.6, 2.2, 2.3, 2.1, 1.7, 1.0, 0.0][j])
        out.append(K.tube('rag%d' % i, 'sw_rag%d' % i, 'cl', pts, rr, 4, flat=0.3, phase=math.pi / 4, tip1=True,
                          up=(math.cos(a), -math.sin(a), 0.0), twist=0.5 * (1 if i % 2 else -1)))
    return out


def rags_v4(k):
    """v4: 外の帯 10 本を背と肩から真下へ垂れる外套に（扇に開かず、隣と重なる幅広の布）。内の 2 本（5・6）は v3 の煙の V のまま。"""
    out = []
    piv = {b['name']: P(*b['pivot']) for b in skeleton(0)}
    wing = [-150, -158, -165, -171, -176, 20, -26, 175, 170, 164, 157, 149]
    lens = [24, 31, 27, 34, 29, 16, 12, 28, 35, 26, 32, 23]
    wide = [2.9, 3.2, 3.3, 3.4, 3.2, 2.3, 2.3, 3.2, 3.4, 3.3, 3.2, 2.9]
    for i in range(12):
        p0 = piv['sw_rag%d' % i]
        a = math.radians(wing[i])
        ln = lens[i] * k.get('rag', 1.0)
        smoke = abs(wing[i]) < 90
        u = (180 - abs(wing[i])) / 30.0  # 1 = 肩の外の帯、0 = 背の真ん中
        pts, rr = [], []
        for j in range(7):
            t = j / 6
            r = ln * t - (1.4 if smoke else 0.2) * (1 - t)  # 外套の根元は軛の芯に
            if smoke:
                pts.append(p0 + P(math.sin(a) * r * (1.0 + 0.25 * t), math.cos(a) * r, 0.8 * t + 3.5 * t ** 2.0))
                rr.append([1.6, 2.2, 2.3, 2.1, 1.7, 1.0, 0.0][j])
                continue
            out_ = math.sin(a) * r + math.copysign(1.0 * u * t, math.sin(a))  # 肩の外を少しふくらむ
            up_ = math.cos(a) * r
            fz = 2.4 * t - (0.6 + 2.6 * u) * t ** 2.0  # 背から離れて垂れ、肩の外の帯は裾が前へ少し寄る
            pts.append(p0 + P(out_, up_, fz))
            rr.append(wide[i] / 2.3 * [0.5, 2.0, 2.3, 2.3, 2.15, 1.8, 1.2][j])  # 根元は細く（隣の帯の根と重ねない）
        out.append(K.tube('rag%d' % i, 'sw_rag%d' % i, 'cl', pts, rr, 4, flat=0.22 if not smoke else 0.3, phase=math.pi / 4, tip1=smoke,
                          up=(math.cos(a), -math.sin(a), 0.0), twist=(0.25 if not smoke else 0.5) * (1 if i % 2 else -1)))
    return out


def arm_v3(s, k):
    """v3: 肩当て = 外へ反る板 3 枚の段（丸い塊をやめる）、肘の鉄板、籠手 = 3 段の板。"""
    a, f = ('arm_l', 'fore_l') if s < 0 else ('arm_r', 'fore_r')
    sh = P(s * 8.4, 37.0, 0.6)
    el = P(s * 9.6, 29.4, 0.4)
    out = [K.tube(a + '_up', a, 'ir', [sh, (sh + el) / 2 + P(s * 0.4, 0, 0), el], [2.4, 2.1, 1.9], 6, phase=math.pi / 6)]
    for i in range(3):
        y = 40.6 - 1.9 * i
        x0 = s * (7.2 + 0.6 * i)
        pts = [P(x0, y + 0.6, 0.6), P(x0 + s * 3.0, y + 0.2, 0.6), P(x0 + s * 5.4, y - 1.6 - 0.4 * i, 0.6)]
        out.append(K.tube('%s_pd%d' % (a, i), a, 'ir' if i != 1 else 'ir2', pts, [4.6 - 0.6 * i, 4.4 - 0.6 * i, 3.6 - 0.5 * i], 8,
                          flat=0.24, phase=0.0, up=(0, 0, 1)))
    out.append(K.tube(a + '_pdr', a, 'cu', [P(s * 7.0, 41.4, 0.6), P(s * 10.4, 41.0, 0.6), P(s * 12.9, 39.0, 0.6)],
                      [4.9, 4.7, 3.9], 8, flat=0.08, up=(0, 0, 1)))
    wr = P(s * 10.4, 20.8 + k.get('arm_drop', 0.0), -0.6)
    out.append(K.tube(f + '_fa', f, 'ir', [el + P(0, -0.4, 0), wr + P(0, 1.2, 0)], [1.7, 2.3], 6, phase=math.pi / 6))
    for j in range(3):  # 籠手の板: 手首へ向けて太る 3 段（上の段が下の段に被さる）
        t0 = 0.30 + 0.22 * j
        c0 = el + (wr - el) * t0
        c1 = el + (wr - el) * (t0 + 0.2)
        out.append(K.tube('%s_br%d' % (f, j), f, 'ir2' if j % 2 else 'ir', [c0, c1], [2.05 + 0.3 * j, 2.4 + 0.3 * j], 6, phase=math.pi / 6))
    out.append(K.tube(f + '_cuff', f, 'cu', [wr + P(0, 2.4, 0), wr + P(0, 1.1, 0)], 2.75, 6, phase=math.pi / 6))
    # 肘の鉄板: 肘の外と後ろを覆う尖った板
    out.append(K.tube(f + '_elb', f, 'ir2', [el + P(-s * 0.4, 1.6, 0.6), el + P(s * 0.9, -0.3, 1.4), el + P(s * 1.6, -2.4, 2.6)],
                      [2.3, 2.2, 0.0], 6, flat=0.4, up=(s, 0, -1), tip1=True))
    fc = wr + P(0, -2.6, -0.4)
    out.append(K.blob(f + '_fist', f, 'ir', fc, [3.4, 3.6, 3.3], 8, 4, rot=K.rot_m(0, 22.5, 0),
                      fn=lambda p, d: p + P(0, 0, -0.5) * max(0, -d[2]) + P(0, 0.9, 0) * max(0, d[1]) - P(0, 0.4, 0) * max(0, -d[1])))
    for j in range(4):
        x = (-1.5 + j) * 1.25
        out.append(K.blob('%s_kn%d' % (f, j), f, 'ir2', fc + P(x, -0.6 + 0.25 * abs(j - 1.5), -3.0), [0.8, 0.95, 0.75], 5, 3))
    out.append(K.tube(f + '_th', f, 'ir2', [fc + P(-s * 2.6, 0.6, -0.8), fc + P(-s * 2.2, -0.8, -2.6)], [0.9, 0.7], 5))
    return out


def head_parts(k):
    """頭: 前へ突き出た鋳鉄の覆面（目鼻のない面に、傾いた縦の裂け目 1 つ + 小さな穴 1 つ、口は焚き口の格子）+ 頭巾の煤布。"""
    hy, hz = k['hy'], k['hz']
    out = [K.blob('mask', 'head', 'ir', P(0, hy, hz), [3.3, 3.7, 3.4], 8, 5,
                  fn=lambda p, d: p + P(0, 0, -0.9) * max(0, -d[2]) * max(0, 1 - abs(d[1])) - P(0, 0.6, 0) * max(0, -d[1]))]
    # v2: 布の頭巾をやめ、頭そのものを小さな炉の兜に（上が平らで後ろへ張る鋳鉄の釜。縁は銅）
    out.append(K.blob('hood', 'head', 'ir2', P(0, hy + 1.2, hz + 1.4), [3.9, 3.4, 4.0], 10, 5,
                      fn=lambda p, d: p + P(0, -1.0, 0) * max(0, d[1]) ** 3 + P(0, 0.4, 1.2) * max(0, d[2]) * max(0, d[1])))
    out.append(loop_tube('helm_rim', 'head', 'cu', 0, hy + 2.6, hz + 1.4, 3.7, 3.8, 0.45, 14, 4))
    out.append(K.blob('eyeL_s', 'head', 'sk', P(-1.35, hy + 0.5, hz - 3.6), [0.65, 1.6, 0.5], 6, 4, rot=K.rot_m(0, 0, -18)))
    out.append(K.blob('eyeL', 'head', 'gl', P(-1.4, hy + 0.3, hz - 3.95), [0.28, 1.15, 0.25], 4, 3, rot=K.rot_m(0, 0, -18)))
    out.append(K.blob('eyeR_s', 'head', 'sk', P(1.55, hy + 1.2, hz - 3.45), [0.55, 0.55, 0.45], 6, 4))
    out.append(K.blob('eyeR', 'head', 'gl', P(1.55, hy + 1.2, hz - 3.78), [0.24, 0.24, 0.2], 4, 3))
    for i, y in enumerate((hy - 1.6, hy - 2.4)):
        out.append(K.tube('grill%d' % i, 'head', 'cu', [P(-1.5, y, hz - 3.1 + i * 0.25), P(1.3, y - 0.2, hz - 3.15 + i * 0.25)], 0.3, 4, flat=0.6))
    # 冠（crown）: 頭の上の小さな煙突 + 左右に折れた角の 2 本（左は長く右は短い）
    cy0 = hy + 3.0
    out.append(K.tube('cr_stack', 'crown', 'ir', [P(0.3, cy0, hz + 0.8), P(0.5, cy0 + 4.2, hz + 1.2)], [1.0, 0.85], 6, phase=math.pi / 6))
    out.append(K.tube('cr_rim', 'crown', 'cu', [P(0.5, cy0 + 3.8, hz + 1.18), P(0.52, cy0 + 4.7, hz + 1.25)], 1.25, 6, phase=math.pi / 6))
    out.append(K.tube('cr_fire', 'crown', 'gl', [P(0.52, cy0 + 4.4, hz + 1.24), P(0.53, cy0 + 4.85, hz + 1.25)], 0.7, 6, phase=math.pi / 6))
    for s, ln in ((-1, 5.5), (1, 3.0)):
        b = P(s * 2.6, cy0 - 0.4, hz + 0.6)
        out.append(K.tube('cr_horn%d' % (s > 0), 'crown', 'ir', [b, b + P(s * 2.0, ln * 0.6, 0.6), b + P(s * 3.0, ln, 1.6)],
                          [0.75, 0.55, 0.0 if s < 0 else 0.4], 5, tip1=s < 0, phase=math.pi / 5))
    return out


def arm(s, k):
    a, f = ('arm_l', 'fore_l') if s < 0 else ('arm_r', 'fore_r')
    sh = P(s * 8.4, 37.0, 0.6)
    el = P(s * 9.6, 29.4, 0.4)
    out = [K.tube(a + '_up', a, 'ir', [sh, (sh + el) / 2 + P(s * 0.4, 0, 0), el], [2.4, 2.1, 1.9], 6, phase=math.pi / 6)]
    # 肩当て: 大きな鉄の殻（3 枚を重ねて外へ反る）
    for i in range(3):
        c = P(s * (9.4 + 0.5 * i), 39.2 - 1.6 * i, 0.6)
        out.append(K.blob('%s_pd%d' % (a, i), a, 'ir' if i != 1 else 'ir2', c, [4.4 - 0.5 * i, 2.0, 4.6 - 0.5 * i], 8, 4,
                          fn=lambda p, d, s=s: p + P(s * 0.9, 0, 0) * max(0, -d[1]) + P(0, -1.2, 0) * abs(d[0]) * (1 if d[0] * s > 0 else 0)))
    out.append(loop_tube(a + '_pdr', a, 'cu', s * 9.6, 37.2, 0.6, 4.4, 4.5, 0.42, 14, 4))
    wr = P(s * 10.4, 20.8 + k.get('arm_drop', 0.0), -0.6)
    out.append(K.tube(f + '_fa', f, 'ir', [el + P(0, -0.4, 0), wr + P(0, 1.2, 0)], [1.7, 2.3], 6, phase=math.pi / 6))
    out.append(K.tube(f + '_cuff', f, 'cu', [wr + P(0, 2.4, 0), wr + P(0, 1.1, 0)], 2.55, 6, phase=math.pi / 6))
    out.append(K.blob(f + '_elb', f, 'ir2', el + P(s * 0.2, -0.2, 0.5), [2.0, 1.9, 1.9], 6, 4))
    # 拳: 八角の塊 + 前の拳頭 4 つ + 親指
    fc = wr + P(0, -2.6, -0.4)
    out.append(K.blob(f + '_fist', f, 'ir', fc, [3.4, 3.6, 3.3], 8, 4, rot=K.rot_m(0, 22.5, 0),
                      fn=lambda p, d: p + P(0, 0, -0.5) * max(0, -d[2]) + P(0, 0.9, 0) * max(0, d[1]) - P(0, 0.4, 0) * max(0, -d[1])))
    for j in range(4):
        x = (-1.5 + j) * 1.25
        out.append(K.blob('%s_kn%d' % (f, j), f, 'ir2', fc + P(x, -0.6 + 0.25 * abs(j - 1.5), -3.0), [0.8, 0.95, 0.75], 5, 3))
    out.append(K.tube(f + '_th', f, 'ir2', [fc + P(-s * 2.6, 0.6, -0.8), fc + P(-s * 2.2, -0.8, -2.6)], [0.9, 0.7], 5))
    return out


def lower(k):
    """腰の帯（body）+ 長衣（robe_f / robe_b、前を開けた裂けた裾）+ 鉄の沓（leg_l / leg_r）。"""
    out = [K.blob('waist', 'body', 'ir2', P(0, 22.6, 1.0), [5.4, 3.0, 4.4], 10, 4)]
    out.append(loop_tube('belt', 'body', 'cu', 0, 23.2, 1.0, 5.7, 4.7, 0.7, 16, 4))
    rows_f = [(23.6, 4.3, 3.3, 1.0), (16.0, 7.0, 5.6, 1.0), (8.0, 8.4, 6.6, 1.0), (0.4, 9.6, 7.4, 1.0)]
    rows_b = [(23.6, 4.3, 3.3, 1.0), (16.0, 7.2, 6.0, 1.3), (8.0, 8.8, 7.2, 1.6), (0.0, 10.2, 8.4, 2.0)]
    hf = [1.8, 0.2, 1.2, 0.0, 2.2]
    hb = [1.0, 2.4, 0.2, 1.6, 0.0, 2.8, 0.6, 1.8, 0.2, 2.0, 1.2]
    for s in (-1, 1):  # 前は左右に分けて中央を開ける（沓と腰の帯が見える）
        a0, a1 = (100, 168) if s > 0 else (192, 260)
        out.append(shell('robe_f%d' % (s > 0), 'robe_f', 'cl', a0, a1, rows_f, 5, 0.8, hem=lambda j, s=s: hf[(j + (s > 0)) % 5]))
    out.append(shell('robe_b0', 'robe_b', 'cl', -100, 100, rows_b, 11, 0.8, hem=lambda j: hb[j]))
    for s, lg in ((-1, 'leg_l'), (1, 'leg_r')):
        out.append(K.tube(lg + '_sh', lg, 'ir2', [P(s * 3.2, 22.0, 0.8), P(s * 3.4, 18.0, 0.4), P(s * 3.6, 4.0, -0.2)], [1.7, 1.6, 1.8], 6, phase=math.pi / 6))
        out.append(K.blob(lg + '_boot', lg, 'ir', P(s * 3.7, 1.8, -1.6), [2.3, 1.9, 3.3], 8, 4,
                          fn=lambda p, d: p - P(0, 0.9, 0) * max(0, -d[1])))
    return out


# ---------------------------------------------------------------------- 3 案
DIMS = {
    'A': dict(cy=33.0, h=16.0, w=7.2, d=5.8, cz=1.0, hy=42.2, hz=-2.6),   # 炉の巨躯: 樽の胴・低く沈んだ頭・地まで届く衣
    'B': dict(cy=33.5, h=13.0, w=5.4, d=4.6, cz=1.0, hy=45.6, hz=-0.6, rag=1.25),  # 煙の僧: 細い胴・高い頭・長い帯
    'C': dict(cy=32.0, h=17.5, w=8.4, d=7.0, cz=2.0, hy=41.6, hz=-3.8, arm_drop=-12.0, rag=0.8),  # 窯の獣: 前屈み・拳を地に
}


def build(v='A'):
    k = DIMS[v]
    F = kettle(k) + firebox(k) + vents(k) + back_furnace(k) + rags(k) + head_parts(k) + arm(-1, k) + arm(1, k) + lower(k)
    if v == 'C':
        R = K.rot_m(24, 0, 0)
        piv = P(0, 27, 1.08)
        for p in F:
            if p.bone in ('chest', 'head', 'crown') or p.bone.startswith('sw_rag'):
                p.V = (p.V - piv) @ R.T + piv
    return F


def tri_count(F):
    return sum(len(f) - 2 for p in F for f in p.F)


def sil_sheet(out):
    views = [('前', 0, 0), ('横', 90, 0), ('後ろ', 180, 0)]
    W, H = 300, 380
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 18)
    names = {'A': 'A 炉の巨躯（樽の胴・沈んだ頭・地までの衣）', 'B': 'B 煙の僧（細い胴・高い頭・長い帯）', 'C': 'C 窯の獣（前屈み・拳を地に）'}
    res = []
    for r, v in enumerate('ABC'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形   前 / 横 / 後ろ（左の青はプレイヤー）' % (names[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            im = K.render(F, yaw, pit, (W, H), 5.0, (0, 30, 0), flat=(214, 206, 190))
            pl = K.render([], 0, 0, (W, H), 5.0, (0, 30, 0), bg=(0, 0, 0, 0), extra=[(p, (90, 130, 200)) for p in K.player_box(-24)])
            im.alpha_composite(pl)
            sheet.paste(im, (i * W, y + 30))
        res.append((v, tri_count(F)))
    sheet.save(out)
    print(out, res)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/king_ash_mesh_sil_1204.png'))
    elif cmd == 'bb-rags':
        F = rags(DIMS['A'])
        K.to_bb(F, skeleton(0), sys.argv[2], name='king_ash_rags')
        print('parts', len(F), 'tris', tri_count(F))
    elif cmd == 'bb-lower':
        F = lower(DIMS['A'])
        K.to_bb(F, skeleton(0), sys.argv[2], name='king_ash_lower')
        print('parts', len(F), 'tris', tri_count(F))
    elif cmd == 'bb-v2':
        F = head_parts(DIMS['A']) + rags(DIMS['A'])
        K.to_bb(F, skeleton(0), sys.argv[2], name='king_ash_v2')
        print('parts', len(F), 'tris', tri_count(F))
    elif cmd == 'bb-v3':
        F = rags_v3(DIMS['A']) + arm_v3(-1, DIMS['A']) + arm_v3(1, DIMS['A'])
        K.to_bb(F, skeleton(0), sys.argv[2], name='king_ash_v3')
        print('parts', len(F), 'tris', tri_count(F))
    elif cmd == 'bb-v4':
        F = rags_v4(DIMS['A'])
        K.to_bb(F, skeleton(0), sys.argv[2], name='king_ash_v4')
        print('parts', len(F), 'tris', tri_count(F))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(0), sys.argv[3], name='king_ash_' + sys.argv[2])
        print('parts', len(F), 'tris', tri_count(F))
