# -*- coding: utf-8 -*-
"""熔岩の大蛇 lava_wyrm のメッシュの出発点（12/04 夜、docs/STYLE.md。道具は lordmesh.py）。

  python -I tools/models/mob/lwyrm_gen.py sil [<出力.png>]        # シルエット 3 案（頭と襟巻の作りが違う 3 つ）
  python -I tools/models/mob/lwyrm_gen.py bb <案> <出力.bbmodel>
モチーフ（LavaWyrm.java）: 黒石の鱗の大蛇。鱗の継ぎ目と喉が熾で光る。とぐろから首をもたげ、襟巻を広げて吠える、熔岩を吐く。
骨の名前と支点は今の geo と同じ（前 = -Z、右 = -X）。とぐろは body → seg1 → seg2 → seg3 → seg4 の順に上から見て時計回りに巻き、尾は内へ。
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
SKEL = json.loads((ROOT / 'tools/sources/lava_wyrm_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 22, 0)
PICK_V = 'A'


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}
CEN = P(1.0, 0.0, 2.5)  # とぐろの中心（上から見て）


def coil_pt(ang_deg, rad, y):
    a = math.radians(ang_deg)
    return CEN + P(math.sin(a) * rad, y, math.cos(a) * rad)


def _ang(p):
    return math.degrees(math.atan2(p[0] - CEN[0], p[2] - CEN[2]))


# とぐろの区切り: (骨, 角度, 半径, 太さ)。角度は減っていく向きに巻く
def coil_keys():
    ks = [('body', 205.0, 15.0, 6.6)]
    a_prev = 205.0
    for nm, r in (('seg1', 6.2), ('seg2', 5.6), ('seg3', 5.0), ('seg4', 4.2)):
        a = _ang(PIV[nm])
        while a > a_prev:
            a -= 360.0
        ks.append((nm, a, float(np.hypot(PIV[nm][0] - CEN[0], PIV[nm][2] - CEN[2])), r))
        a_prev = a
    return ks


def coil(k):
    out = []
    ks = coil_keys()
    ks2 = ks + [('tip', ks[-1][1] - 120.0, 12.5, 2.4)]
    lift = {'seg2': (0.0, 3.0), 'seg3': (3.0, 10.0), 'seg4': (10.0, 15.0)}  # tail climbs onto the coil, a second smaller ring
    for i in range(len(ks2) - 1):
        nm, a0, r0, t0 = ks2[i]
        _, a1, r1, t1 = ks2[i + 1]
        pts, rad = [], []
        steps = 5
        back = 9.0 if i > 0 else 0.0  # 子の節は親の中へ 9° 差し込む（回しても離れない）
        for j in range(steps + 1):
            u = j / steps
            a = (a0 + back) * (1 - u) + a1 * u if j == 0 else a0 * (1 - u) + a1 * u
            rr = r0 * (1 - u) + r1 * u
            th = t0 * (1 - u) + t1 * u
            l0, l1 = lift.get(nm, (0.0, 0.0))
            y = max(th, 0.6) * 0.92 + l0 + (l1 - l0) * u  # 尾は内側で上がって 2 段めの輪になる
            pts.append(coil_pt(a, rr, y))
            rad.append(max(th, 0.0) * 1.0)
        out.append(K.tube(nm + '_c', nm, 'rk', pts, rad, 9, flat=0.94, up=(0, 1, 0)))
        if nm == 'seg4':  # 尾の先は立ち上がって黒曜の刃の鰭（炎の形）
            e = pts[-1]
            o = K._unit(P(e[0] - CEN[0], 0, e[2] - CEN[2]))
            up = [e + P(0, -0.6, 0), e + P(0, 5.0, 0) + o * 1.0, e + P(0, 10.4, 0) + o * 0.4, e + P(0, 15.0, 0) - o * 1.8]
            out.append(K.tube('tailup', nm, 'rk', up, [2.5, 2.0, 1.4, 0.0], 8, tip1=True))
            for q, (hgt, ln) in enumerate(((3.4, 5.4), (7.6, 7.0), (11.8, 5.0))):
                b0 = e + P(0, hgt, 0) + o * 0.6
                out.append(K.tube('tailfin%d' % q, nm, 'ob', [b0 - o * 0.4, b0 + o * ln * 0.6 + P(0, ln * 0.5, 0), b0 + o * ln + P(0, ln * 1.1, 0)], [1.3, 0.8, 0.0], 4, flat=0.35, up=(0, 1, 0), tip1=True))
        # 背の板（とぐろの上の鱗の大板）と背の棘
        for j in range(1, steps + (0 if nm != 'seg4' else -1)):
            u = j / steps
            a = a0 * (1 - u) + a1 * u
            rr = r0 * (1 - u) + r1 * u
            th = t0 * (1 - u) + t1 * u
            if th < 1.2:
                continue
            l0, l1 = lift.get(nm, (0.0, 0.0))
            y = th * 0.92 + l0 + (l1 - l0) * u
            c = coil_pt(a, rr, y + th * 0.62)
            tang = coil_pt(a - 5, rr, y) - coil_pt(a + 5, rr, y)
            yaw = math.degrees(math.atan2(tang[0], tang[2]))
            out.append(K.blob('%s_pl%d' % (nm, j), nm, 'rk', c, [th * 0.95, th * 0.42, th * 0.62], 6, 3, rot=K.rot_m(0, yaw, 0)))
            if k['v'] != 'B':
                out.append(K.tube('%s_sp%d' % (nm, j), nm, 'ob', [c, c + P(0, th * 0.55 + 1.2, 0) + K._unit(tang) * -th * 0.35], [th * 0.28, 0.0], 4, tip1=True))
    return out


# ---- 首 ------------------------------------------------------------------
def neck(k):
    v = k['v']
    out = []
    n1, n2, h = PIV['neck'], PIV['neck2'], PIV['head']
    p1 = [P(0, 4.0, -11.0), P(0, 8.0, -13.5), P(0, 14.0, -16.5), P(0, 21.0, -17.5), P(0, 27.0, -15.5)]
    out.append(K.tube('neck_t', 'neck', 'rk', p1, [8.0, 7.8, 7.4, 6.9, 6.4], 10, flat=0.85))
    p2 = [P(0, 25.0, -15.2), P(0, 28.0, -14.6), P(0, 34.0, -12.4), P(0, 40.0, -12.6), P(0, 44.4, -15.6)]
    out.append(K.tube('neck2_t', 'neck2', 'rk', p2, [6.6, 6.4, 5.9, 5.4, 4.9], 10, flat=0.85))
    # 喉の帯（腹板: 熾が透ける、前を向く）
    for nm, base, pts in (('neck', n1, p1), ('neck2', n2, p2)):
        off = 5.6 if nm == 'neck' else 4.4
        tp = [q + P(0, 0, -off) for q in pts]
        out.append(K.tube('%s_throat' % nm, nm, 'th', tp, [3.8, 3.8, 3.5, 3.1, 2.8] if nm == 'neck' else [3.0, 3.0, 2.8, 2.5, 2.0], 6, flat=0.4, up=(1, 0, 0)))
    # 首の後ろの稜（板の列）
    for nm, pts, t in (('neck', p1, 7.4), ('neck2', p2, 5.8)):
        for j in range(1, len(pts)):
            q = pts[j] + P(0, 0, t * 0.8)
            out.append(K.tube('%s_ridge%d' % (nm, j), nm, 'ob', [q - P(0, 0, 1.6), q + P(0, 0.8, t * 0.55 + (1.4 if v == 'A' else 0.8))], [1.3, 0.0], 4, tip1=True))
    return out


# ---- 頭と襟巻 -------------------------------------------------------------
def head(k):
    v = k['v']
    out = []
    h, j = PIV['head'], PIV['jaw']
    if v == 'A':  # 黒曜の楔の頭: 平たく長い楔、後ろへ反る黒曜の刃の角 2 本と小角 2 本、目は細い熾の切れ目
        out.append(K.tube('skull', 'head', 'rk', [h + P(0, 0.6, 3.2), h + P(0, 1.2, -1.0), h + P(0, 0.6, -6.0), h + P(0, -0.4, -11.0), h + P(0, -0.8, -13.4)],
                          [5.4, 6.2, 5.4, 3.8, 2.0], 8, flat=0.62, up=(1, 0, 0)))
        out.append(K.blob('brow', 'head', 'ob', h + P(0, 3.4, -3.6), [5.2, 1.8, 4.2], 6, 3))
        for s in (-1, 1):
            out.append(K.tube('horn%d' % (s > 0), 'head', 'ob', [h + P(s * 3.2, 3.0, -1.2), h + P(s * 5.2, 5.8, 4.0), h + P(s * 6.2, 8.0, 10.6), h + P(s * 5.6, 11.4, 14.8)],
                              [1.9, 1.6, 1.1, 0.0], 5, flat=0.5, up=(0, 1, 0), tip1=True))
            out.append(K.tube('hornb%d' % (s > 0), 'head', 'ob', [h + P(s * 3.4, 0.2, 0.4), h + P(s * 5.6, 0.6, 4.4)], [0.9, 0.0], 4, tip1=True))
            out.append(K.tube('eye%d' % (s > 0), 'head', 'gl', [h + P(s * 4.2, 2.0, -5.0), h + P(s * 3.7, 2.4, -7.4)], [0.55, 0.4], 4))
    elif v == 'B':  # 火口の頭: 前へ開く短い円錐（口が火口の縁）、縁に石の歯
        out.append(K.tube('skull', 'head', 'rk', [h + P(0, 0.4, 3.0), h + P(0, 1.0, -1.6), h + P(0, 0.8, -6.4), h + P(0, 0.4, -9.0)], [4.2, 5.0, 5.4, 5.6], 9, flat=0.9))
        out.append(K.blob('crater', 'head', 'th', h + P(0, 0.4, -8.8), [4.2, 4.2, 1.2], 9, 3, rot=K.rot_m(90, 0, 0)))
        for i in range(7):
            a = 2 * math.pi * i / 7 + 0.3
            q = h + P(math.sin(a) * 5.0, 0.4 + math.cos(a) * 5.0, -9.0)
            out.append(K.tube('rim%d' % i, 'head', 'ob', [q + P(0, 0, 1.4), q + P(math.sin(a) * 0.8, math.cos(a) * 0.8, -2.4 - i % 2 * 1.2)], [1.0, 0.0], 4, tip1=True))
    else:  # C 玄武の柱の頭: 六角柱を束ねた角張った頭、柱の先が後ろへ突き出る
        for i, (dx, dy, ln, r) in enumerate(((0.0, 1.0, 14.0, 2.6), (2.6, 0.0, 12.0, 2.2), (-2.6, 0.0, 12.4, 2.2), (1.4, 3.0, 11.0, 1.9), (-1.4, 3.0, 10.2, 1.9), (0.0, -1.8, 11.4, 2.0))):
            out.append(K.tube('col%d' % i, 'head', 'rk', [h + P(dx, dy, 4.0 + (14.0 - ln) * 0.2 + i % 3), h + P(dx, dy, 4.0 - ln)], [r, r], 6, phase=0.5))
        for s in (-1, 1):
            out.append(K.tube('eye%d' % (s > 0), 'head', 'gl', [h + P(s * 4.0, 1.2, -5.0), h + P(s * 4.0, 1.2, -6.6)], [0.5, 0.4], 4))
    # 下顎（どの案も）: 細い楔、喉の熾の溝、歯
    out.append(K.tube('jaw_t', 'jaw', 'rk', [j + P(0, 0.2, 2.0), j + P(0, -1.2, -3.0), j + P(0, -1.0, -8.6), j + P(0, -0.4, -10.6)], [3.8, 4.0, 2.8, 1.3], 8, flat=0.6, up=(1, 0, 0)))
    out.append(K.tube('tongue', 'jaw', 'th', [j + P(0, 0.4, 0.6), j + P(0, 0.4, -6.4)], [1.6, 0.8], 5, flat=0.5, up=(1, 0, 0)))
    for i, z in enumerate((-3.0, -6.0, -8.6)):
        for s in (-1, 1):
            out.append(K.tube('tooth%d%d' % (i, s > 0), 'jaw', 'bn', [j + P(s * (2.5 - i * 0.5), -0.2, z), j + P(s * (2.3 - i * 0.5), 2.2, z - 0.4)], [0.6, 0.0], 4, tip1=True))
    if v != 'B':
        for i, z in enumerate((-4.0, -7.4, -10.4)):
            for s in (-1, 1):
                out.append(K.tube('utooth%d%d' % (i, s > 0), 'head', 'bn', [h + P(s * (3.0 - i * 0.6), -2.0, z), h + P(s * (2.8 - i * 0.6), -4.6, z - 0.3)], [0.6, 0.0], 4, tip1=True))
    return out


def frills(k):
    v = k['v']
    out = []
    for nm, s in (('frill_l', 1), ('frill_r', -1)):
        f = PIV[nm]
        if v == 'A':  # 黒曜の刃の扇: 5 本の刃を膜でつなぐ（膜は熾が透ける）
            tips = []
            for i in range(5):
                a = math.radians(-50 + i * 30)
                ln = (13.0, 17.0, 19.0, 16.0, 11.0)[i]
                d = P(s * math.cos(a) * 0.82, math.sin(a) * 0.9 + 0.25, 0.55)
                d = d / np.linalg.norm(d)
                tip = f + d * ln
                tips.append(tip)
                out.append(K.tube('%s_rib%d' % (nm, i), nm, 'ob', [f - d * 1.6, f + d * ln * 0.55, tip], [0.9, 0.7, 0.0], 4, tip1=True))
            rows = []
            pts9 = []
            for i, t in enumerate(tips):  # 刃の先と、刃の間の内へ引いた縁（蝙蝠の翼のような波の縁）
                pts9.append(t - f)
                if i < 4:
                    pts9.append(((tips[i] - f) + (tips[i + 1] - f)) * 0.5 * 0.62)
            for u in (0.2, 0.6, 0.92):
                rows.append([f + q * u for q in pts9])
            front = rows
            back = [[q + P(0, 0, 0.7) for q in r] for r in rows[::-1]]
            out.append(K.loft('%s_web' % nm, nm, 'th', [list(c) for c in zip(*(front + back))]))
        elif v == 'B':  # 玄武の柱の扇: 長さの違う六角柱 4 本
            for i, (ln, a) in enumerate(((8.0, -20.0), (12.0, 10.0), (10.0, 38.0), (6.0, 62.0))):
                aa = math.radians(a)
                d = P(s * math.cos(aa), math.sin(aa), 0.4)
                d = d / np.linalg.norm(d)
                out.append(K.tube('%s_col%d' % (nm, i), nm, 'rk', [f - d * 1.4, f + d * ln], [1.4, 1.4], 6))
                out.append(K.blob('%s_cap%d' % (nm, i), nm, 'th', f + d * ln, [1.2, 1.2, 1.2], 6, 3))
        else:  # C 皮の帆: 一枚の大きな皮の帆、縁が裂ける
            pts = [f + P(s * 1.0, -6.0, 0.6), f + P(s * 8.0, -4.0, 1.6), f + P(s * 11.0, 3.0, 2.2), f + P(s * 7.0, 10.0, 1.8), f + P(s * 1.0, 6.0, 0.6)]
            out.append(K.tube('%s_sail' % nm, nm, 'th', [f, (pts[1] + pts[2] + pts[3]) / 3], [2.0, 6.0], 6, flat=0.15, up=(0, 0, 1)))
    return out


def build(v=None):
    v = v or PICK_V
    k = dict(v=v)
    return coil(k) + neck(k) + head(k) + frills(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 黒曜の楔の頭と刃の扇の襟巻（膜は熾が透ける）',
         'B': 'B 火口の頭（口が火口の縁）と玄武の柱の襟巻',
         'C': 'C 玄武の柱を束ねた頭と皮の帆の襟巻'}


def sil_sheet(out):
    views = [('前', 0, 0), ('横', 90, 0), ('後ろ斜め', 150, 20)]
    W, H = 380, 320
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    res = []
    for r, v in enumerate('ABC'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            im = K.render(F, yaw, pit, (W, H), 4.2, VIEW_C, flat=(200, 190, 180))
            pl = K.render([], yaw, pit, (W, H), 4.2, VIEW_C, bg=(0, 0, 0, 0), extra=[(p, (90, 130, 200)) for p in K.player_box(-26, -10)])
            im.alpha_composite(pl)
            sheet.paste(im, (i * W, y + 30))
        res.append((v, tri_count(F)))
    sheet.save(out)
    print(out, res)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/lava_wyrm_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='lava_wyrm_' + sys.argv[2])
        print('parts', len(F), 'tris', tri_count(F))
