# -*- coding: utf-8 -*-
"""月の核 moon_core のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/mcor_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/mcor_gen.py bb <案> <出力.bbmodel>
モチーフ（moon_core_final.py）: 六章の月の主。核の間の真ん中に浮き、欠片の盾・巻き戻し・満月落としを使う。前は -Z、左は -X。
背の銀の三日月と星屑は PaperCutLayer が足すので作らない。
光の珠を螺鈿の殻の板が包む（板の継ぎ目から光が漏れる）・前に三日月の目と時計の針（骨 eye）・
傾きの違う三つの銀の輪（水平 ring_a・縦 ring_b・横 ring_c。輪 c は欠けて破片が浮く。輪は 2 本の軸で珠に留める）・
上下の銀の軸・目の下から垂れる光の根 7 本。左右非対称: 左上の板が剥がれて浮く・右の板に光る裂け目。
材質: nc 深い藍の螺鈿の殻 / sv 銀 / ey 目の闇 / lt 珠と根の先の光（光る）/ nd 根（藍の筋）。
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
SKEL = json.loads((ROOT / 'tools/sources/moon_core_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 36, 0)
PICK_V = 'B'
STAGE = 0
C = np.array([0.0, 40.0, 0.0])
R = 7.0


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


def U(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def _perp(d):
    a = P(0, 1, 0) if abs(d[1]) < 0.9 else P(1, 0, 0)
    u = U(np.cross(d, a))
    return u, np.cross(d, u)


def cap(name, bone, mat, d, ang, r_in, r_out, n=10, c=C, rot=0.0):
    """中心 c、向き d の球の板（角の半径 ang 度、内 r_in・外 r_out の厚み）。内は平ら。"""
    d = U(d)
    u, w = _perp(d)
    a = math.radians(ang)

    def ring(t, r):
        return [c + (d * math.cos(t) + (u * math.cos(2 * math.pi * j / n + rot) + w * math.sin(2 * math.pi * j / n + rot)) * math.sin(t)) * r for j in range(n)]
    rings = [ring(a, r_in), ring(a, r_out), ring(a * 0.66, r_out * 1.02), ring(a * 0.33, r_out * 1.04)]
    return K.loft(name, bone, mat, rings, tip1=c + d * r_out * 1.05)


def torus(name, bone, mat, c, u, v, r, rs, n=24, m=5, skip=(), flat=0.7):
    """輪（u・v の面、半径 r、太さ rs）。skip の区間は欠ける（欠けた輪は端を閉じた弧の筒にする）。"""
    u, v = U(u), U(v)
    nrm = U(np.cross(u, v))
    if not skip:
        V, F = [], []
        for i in range(n):
            t = 2 * math.pi * i / n
            e = u * math.cos(t) + v * math.sin(t)
            for j in range(m):
                s = 2 * math.pi * j / m
                V.append(c + e * (r + rs * math.cos(s)) + nrm * rs * flat * math.sin(s))
        for i in range(n):
            for j in range(m):
                a, b = i * m + j, i * m + (j + 1) % m
                a2, b2 = ((i + 1) % n) * m + j, ((i + 1) % n) * m + (j + 1) % m
                F.append([a, b, b2, a2])
        return [K.Part(name, bone, mat, V, F).orient()]
    out = []
    runs, cur = [], []
    for i in range(n + 1):
        if (i % n) in skip:
            if cur:
                runs.append(cur)
            cur = []
        else:
            cur.append(i)
    if cur:
        runs.append(cur)
    if len(runs) > 1 and runs[0][0] == 0 and runs[-1][-1] == n:
        runs[0] = runs[-1][:-1] + runs[0]
        runs.pop()
    for k, run in enumerate(runs):
        pts = [c + (u * math.cos(2 * math.pi * i / n) + v * math.sin(2 * math.pi * i / n)) * r for i in run]
        out.append(K.tube('%s%d' % (name, k), bone, mat, pts, rs, m, flat=flat, up=tuple(nrm)))
    return out


RINGS = {  # 骨・半径・面の 2 本の向き・欠け・軸の向き
    'ring_a': (14.2, P(1, 0, 0), U(P(0, math.sin(math.radians(12)), math.cos(math.radians(12)))), ()),
    'ring_b': (16.0, U(P(math.cos(math.radians(35)), 0, -math.sin(math.radians(35)))), P(0, 1, 0), ()),
    'ring_c': (15.0, U(P(math.sin(math.radians(35)), 0, math.cos(math.radians(35)))), P(0, 1, 0), (5, 6, 7)),
}


def shell(k):
    v = k['v']
    out = [K.blob('orb', 'core', 'lt', C, [6.4, 6.4, 6.4], 12, 7)]
    if v == 'A':
        dirs = [P(1, 0, 0), P(0, 1, 0), P(0, -1, 0), P(0, 0, 1), P(-1, -0.55, 0)]
        for i, d in enumerate(dirs):
            out.append(cap('pl%d' % i, 'core', 'nc', d, 40, 5.8, R + 1.4, 10))
    else:
        # 花びらの板: 上下の帽子と、上の段 5 枚・下の段 5 枚（前の真ん中は目なので空ける）
        dirs = [('top', P(0, 1, 0), 30), ('bot', P(0, -1, 0), 30)]
        for i in range(5):
            a = math.radians(36 + i * 72)
            dirs.append(('up%d' % i, U(P(math.sin(a), 0.55, -math.cos(a))), 31))
            b = math.radians(i * 72)
            dirs.append(('lo%d' % i, U(P(math.sin(b), -0.55, -math.cos(b))), 31))
        for nm, d, ang in dirs:
            if d[2] < -0.75:  # 目の所
                continue
            if nm == 'up3':  # 左上は剥がれて浮く（下で別に置く）
                continue
            out.append(cap('pl_' + nm, 'core', 'nc', d, ang, 5.8, R + 1.4, 9))
    # 剥がれて浮く左上の板（殻から 3 離れて少し傾く）
    d = U(P(-0.95, 0.55, -0.31)) if v != 'A' else U(P(-1, 0.6, 0))
    out.append(cap('pl_float', 'core', 'nc', d, 28, R + 2.6, R + 4.0, 9, c=C + d * 0.4))
    if v == 'C':  # 剥がれた板の欠片がもう 2 枚
        for j, dd in enumerate((P(-0.7, 0.9, -0.1), P(-1.0, 0.2, 0.4))):
            dd = U(dd)
            out.append(cap('pl_bit%d' % j, 'core', 'nc', dd, 12, R + 4.2, R + 5.0, 6, c=C + dd * 0.4))
    return out


def eye(k):
    out = []
    cy = C[1]
    out.append(K.loft('iris', 'eye', 'ey', [[P(math.cos(2 * math.pi * j / 16) * 5.0, cy + math.sin(2 * math.pi * j / 16) * 5.0, z) for j in range(16)] for z in (-5.6, -9.8)]))
    rim = [P(math.cos(2 * math.pi * j / 16) * 5.4, cy + math.sin(2 * math.pi * j / 16) * 5.4, -9.4) for j in range(17)]
    out.append(K.tube('rim', 'eye', 'sv', rim, 0.6, 5, flat=1.0, up=(0, 0, 1)))
    zf = -10.2
    out.append(K.tube('hand_long', 'eye', 'sv', [P(0, cy - 0.8, zf), P(0, cy + 4.4, zf)], [0.45, 0.0], 4, flat=0.5, up=(1, 0, 0), tip1=True))
    out.append(K.tube('hand_short', 'eye', 'sv', [P(-0.3, cy + 0.2, zf), P(2.6, cy - 1.6, zf)], [0.55, 0.0], 4, flat=0.5, up=(0.5, 0.8, 0), tip1=True))
    out.append(K.blob('pin', 'eye', 'sv', P(0, cy, -10.0), [0.9, 0.9, 0.6], 6, 3))
    return out


ROOT_ENDS = [(4.2, 19.4, 1.4), (2.2, 19.0, 2.6), (-2.6, 19.2, 2.0), (-3.8, 20.2, -0.4),
             (-2.4, 21.4, -4.6), (0.4, 20.0, -6.0), (3.4, 21.0, -3.6)]


def nerves(k):
    v = k['v']
    out = []
    for i, end in enumerate(ROOT_ENDS):
        # 根の骨は core の子（eye の子だと時計の目と一緒に回る）。付け根は珠の中、x の重なる組は z でずらす
        pv = PIV['sw_nerve%d' % i]
        a = P(pv[0] * 0.8, 38.0, -4.3 if i == 0 else (-3.6 if i <= 3 else -5.0))
        e = P(*end)
        if v == 'C':
            e = e + P(e[0] * 0.25, -2.0, e[2] * 0.25)
        mid = P((a[0] + e[0]) * 0.65, (a[1] + e[1]) / 2 + 1.6, (a[2] + e[2]) / 2)
        out.append(K.tube('nerve%d' % i, 'sw_nerve%d' % i, 'nd', [a, a + P(0, -2.2, 0.4), mid, e + P(0, 1.2, 0)], [0.5, 0.48, 0.4, 0.3], 5))
        out.append(K.blob('bud%d' % i, 'sw_nerve%d' % i, 'lt', e + P(0, 0.4, 0), [0.75, 1.0, 0.75], 6, 3))
    return out


def rings(k):
    v = k['v']
    out = []
    for bone, (r, u, w, skip) in RINGS.items():
        out += torus(bone[-1] + 'ring', bone, 'sv', C, u, w, r, 0.75, 32, 5, skip=tuple(s * 2 + q for s in skip for q in (0, 1)) if skip else ())
        # 2 本の軸（輪から珠の中へ。真ん中までは通さない）
        for s in (-1, 1):
            out.append(K.tube('%saxle%d' % (bone[-1], s > 0), bone, 'sv', [C + u * s * 3.2, C + u * s * (r - 0.3)], [0.42, 0.42], 5))
            out.append(K.blob('%sknob%d' % (bone[-1], s > 0), bone, 'sv', C + u * s * r, [0.95, 0.95, 0.95], 6, 3))
    # 輪 c の欠けた所に浮く破片
    r, u, w, skip = RINGS['ring_c']
    nb = 3 if v == 'C' else 2
    for j in range(nb):
        t = 2 * math.pi * (5.4 + j * 0.8) / 16
        e = u * math.cos(t) + w * math.sin(t)
        c = C + e * (r + 2.2 + j * 1.3)
        tg = -u * math.sin(t) + w * math.cos(t)
        out.append(K.tube('rc_bit%d' % j, 'ring_c', 'sv', [c - tg * 0.9, c + tg * 0.9], [0.7, 0.6], 4))
    return out


def spires(k):
    out = []
    top = C[1] + R + 1.0
    out.append(K.tube('st_collar', 'spire_t', 'sv', [P(0, top - 1.6, 0), P(0, top + 1.2, 0)], [2.4, 2.0], 8))
    out.append(K.tube('st_shaft', 'spire_t', 'sv', [P(0, top + 1.0, 0), P(0, top + 4.0, 0), P(0, top + 4.6, 0), P(0, top + 5.2, 0), P(0, top + 5.8, 0), P(0, top + 11.6, 0)], [1.0, 0.9, 1.8, 1.8, 0.8, 0.0], 6, tip1=True))
    bot = C[1] - R - 1.0
    out.append(K.tube('sb_collar', 'spire_b', 'sv', [P(0, bot + 1.6, 0), P(0, bot - 1.2, 0)], [2.4, 2.0], 8))
    out.append(K.tube('sb_shaft', 'spire_b', 'sv', [P(0, bot - 1.0, 0), P(0, bot - 4.6, 0), P(0, bot - 5.2, 0), P(0, bot - 5.8, 0), P(0, bot - 6.4, 0), P(0, bot - 14.2, 0)], [1.2, 1.1, 2.0, 2.0, 1.0, 0.0], 6, tip1=True))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return shell(k) + eye(k) + rings(k) + spires(k) + nerves(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 六面の板の殻（ラフ）', 'B': 'B 花びらの板の殻', 'C': 'C 花びら・剥がれた欠片・長い根'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', -35, 20)]
    W, H = 300, 300
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('ABC'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 6.0, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/moon_core_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='moon_core')
        print('parts', len(F), 'tris', tri_count(F))
