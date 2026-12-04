# -*- coding: utf-8 -*-
"""残月の剣守 waning_blade のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/wnbl_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/wnbl_gen.py bb <案> <出力.bbmodel>
モチーフ（waning_blade_final.py）: 下弦の淵の主。3 秒後ろを残像がなぞる剣士。前は -Z、左は -X。骨は今の geo のまま（刀は sword の骨）。
背の高い細身の鎧武者。顔のない銀の面に縦の一筋、頭の左に大きな下弦の半輪の前立て。三枚の板の肩当て（両肩）、膝下までの藍の垂れ。
左肩から背へ外套が垂れ、裾は裂けて星の欠片になって散る。右手に反りの深い三日月の刀（光る）、左の腰に空の鞘。
左右非対称: 前立て・外套・鞘は左だけ（刀は右）。
関節: 腕・腿は付け根の筒を胴の中から出す（玉を足さない）。前腕は上腕の端に重ねる。刀の柄は手の中。
材質: ar 藍の黒の鎧 / cb 藍の布 / sv 銀 / wr 柄巻きと帯 / bl 刀身（光る）。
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
SKEL = json.loads((ROOT / 'tools/sources/waning_blade_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 33, 0)
PICK_V = 'C'
STAGE = 0
UX = np.array((1.0, 0.0, 0.0))
UY = np.array((0.0, 1.0, 0.0))
UZ = np.array((0.0, 0.0, 1.0))


# 敵の武器（受け口の骨の形）は体と別のメッシュにする（lordmesh install → install_lowpoly.py --split。LowPolyGeoRenderer の OwnWeaponLayer が描く）
SPLIT = ('sword',)


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


def tf(pts, rot=None, pivot=None):
    if rot is None:
        return pts
    R = K.rot_m(*rot)
    pv = np.asarray(pivot, float)
    return [pv + R @ (np.asarray(p) - pv) for p in pts]


def er(y, cx, cz, rx, rz, n=8, rot=22.5):
    return [P(cx + rx * math.sin(math.radians(rot + 360.0 * i / n)), y, cz - rz * math.cos(math.radians(rot + 360.0 * i / n))) for i in range(n)]


def slab(name, bone, mat, x0, x1, y0, y1, z, t, flare=0.0, rot=None, pivot=None, zig=0.0):
    """板（前後の厚み t）。下ほど外（flare は下端で -Z/+Z へ出る量）。zig で下の縁を波に"""
    rings = []
    for j, x in enumerate((x0, x0 + (x1 - x0) * 0.5, x1)):
        dz = math.copysign(1, z) if z else -1.0
        bot = y0 + (zig if j == 1 else 0.0)
        rings.append([P(x, y1, z - t / 2), P(x, y1, z + t / 2), P(x, bot, z + t / 2 + dz * flare), P(x, bot, z - t / 2 + dz * flare)])
    return K.loft(name, bone, mat, [tf(r, rot, pivot) for r in rings])


def body(k):
    v = k['v']
    out = [K.loft('hips', 'body', 'ar', [er(23.4, 0, 0, 4.4, 2.8), er(26.4, 0, 0, 4.9, 3.0), er(29.2, 0, 0, 4.3, 2.7)])]
    out.append(K.loft('belt', 'body', 'wr', [er(26.4, 0, 0, 5.2, 3.3), er(28.2, 0, 0, 5.2, 3.3)]))
    L = 9.0 if v == 'A' else 8.0
    for nm, x0, x1, z, fl in (('tasset_fl', -4.8, -0.2, -3.3, 1.8), ('tasset_fr', 0.2, 4.8, -3.3, 1.8), ('tasset_bl', -4.8, -0.2, 3.3, 1.6), ('tasset_br', 0.2, 4.8, 3.3, 1.6)):
        out.append(slab(nm, 'body', 'cb', x0, x1, L, 27.0, z, 0.7, fl, zig=-0.8))
    for nm, s in (('tasset_sl', -1), ('tasset_sr', 1)):
        out.append(K.loft(nm, 'body', 'cb', [tf([P(s * 4.7, y, -2.8), P(s * 4.7, y, 2.8), P(s * 5.4, y, 2.8), P(s * 5.4, y, -2.8)], (0, 0, -7 * s), (s * 5.0, 27.0, 0))
                                            for y in (27.0, 18.0, 11.0)]))
    # 空の鞘（左の腰から後ろ下へ）
    out.append(K.tube('scabbard', 'body', 'wr', [P(-5.4, 25.6, -2.2), P(-6.6, 18.5, 3.8), P(-7.4, 12.8, 9.2)], [1.1, 1.0, 0.9], 6, flat=0.7, up=UX))
    out.append(K.tube('scab_mouth', 'body', 'sv', [P(-5.3, 26.4, -2.8), P(-5.6, 24.6, -1.2)], [1.4, 1.4], 6, flat=0.75, up=UX))
    out.append(K.tube('scab_tip', 'body', 'sv', [P(-7.3, 13.8, 8.4), P(-7.5, 12.4, 9.8)], [1.2, 0.8], 6, flat=0.75, up=UX))
    for s, nm in ((-1, 'l'), (1, 'r')):   # 腿の付け根（腰の中から）
        out.append(K.tube('hipjoint_' + nm, 'body', 'ar', [P(s * 2.2, 27.5, 0), P(s * 3.4, 24.0, -0.2)], [2.2, 2.1], 6))
    return out


def chest(k):
    out = [K.loft('waist', 'chest', 'ar', [er(28.6, 0, 0, 3.8, 2.5), er(32.6, 0, 0.1, 4.1, 2.7)])]
    out.append(K.loft('torso', 'chest', 'ar', [er(32.0, 0, 0.1, 4.4, 2.8), er(36.0, 0, 0.1, 5.0, 3.0), er(41.0, 0, 0.2, 6.0, 3.2), er(44.6, 0, 0.3, 6.2, 3.0), er(46.4, 0, 0.3, 3.6, 2.6)]))
    out.append(K.loft('breast', 'chest', 'ar', [[P(x, y, -3.2 - b) for x, b in ((-4.6, 0.0), (-2.0, 0.7), (0.0, 0.9), (2.0, 0.7), (4.6, 0.0))] +
                                              [P(x, y, -1.6) for x in (4.6, -4.6)] for y in (34.4, 39.4, 43.8)]))
    out.append(K.loft('collar', 'chest', 'ar', [er(43.6, 0, 0.2, 3.6, 3.1), er(46.8, 0, 0.2, 3.3, 2.9)]))
    return out


def head(k):
    v = k['v']
    out = [K.tube('neck', 'head', 'ar', [P(0, 44.6, 0.2), P(0, 47.4, 0.1)], [1.9, 1.9], 6)]
    out.append(K.loft('helm', 'head', 'ar', [er(46.4, 0, 0.1, 3.4, 3.4), er(50.0, 0, 0.1, 3.7, 3.8), er(53.4, 0, 0.1, 3.3, 3.4), er(55.2, 0, 0.2, 2.2, 2.4)],
                      tip1=P(0, 55.8, 0.3)))
    out.append(K.tube('ridge', 'head', 'sv', [P(0, 50.5, -3.9), P(0, 54.8, -2.3), P(0, 56.0, 0.4), P(0, 54.8, 3.2), P(0, 51.0, 3.9)], 0.45, 4, flat=1.6, up=UX))
    for s, nm in ((-1, 'l'), (1, 'r')):   # 錣（首の左右と後ろの段の板）
        for j in range(2):
            y = 49.4 - j * 2.2
            out.append(K.loft('shikoro%d_%s' % (j, nm), 'head', 'ar',
                              [[P(s * (3.3 + j * 0.5 + 0.9 * f), y - 2.4 * f, z * (1.0 + 0.15 * f)) for z in (-2.2, 3.8)] +
                               [P(s * (3.3 + j * 0.5 + 0.9 * f) + s * 0.5, y - 2.4 * f, z * (1.0 + 0.15 * f)) for z in (3.8, -2.2)] for f in (0.0, 1.0)]))
    out.append(K.loft('face', 'head', 'sv', [[P(x, y, -3.4 - 0.7 * (1 - abs(x) / 3.0)) for x in (-2.9, -1.2, 0.0, 1.2, 2.9)] + [P(2.6, y, -2.6), P(-2.6, y, -2.6)]
                                            for y in (46.4, 49.5, 52.6)]))
    # 下弦の半輪の前立て（頭の左）
    S = 1.0 if v == 'A' else 1.2
    arc = [(-3.0, 49.0), (-6.6, 51.0), (-8.4, 55.0), (-8.2, 59.4), (-6.2, 63.0), (-3.2, 65.2)]
    pts = [P(x * S + 3.0 * (S - 1), 49.0 + (y - 49.0) * S, 0.2) for x, y in arc]
    w = [1.0, 1.6, 2.0, 1.8, 1.2, 0.0]
    T = [K._unit(pts[min(i + 1, 5)] - pts[max(i - 1, 0)]) for i in range(6)]
    out.append(K.tube('crest', 'head', 'sv', pts, [x * S for x in w], 4, flat=0.6 / (2.0 * S), up=np.cross(UZ, T[0]), tip1=True, phase=0.0))
    return out


def arms(k):
    v = k['v']
    out = []
    PS = 1.0 if v == 'A' else 1.18
    for s, nm in ((-1, 'l'), (1, 'r')):
        bone, fore = 'arm_' + nm, 'fore_' + nm
        for j in range(3):
            x0, x1 = s * (5.8 + j * 0.2), s * (11.4 - j * 0.5) * PS
            y = 45.2 - j * 2.2
            rot, pv = (0, 0, -s * (16 + j * 8)), (s * 6.2, 44.6 - j * 2.2, 0)
            out.append(K.loft('paul%d_%s' % (j, nm), bone, 'ar', [tf([P(x, y, -3.4 * PS), P(x, y, 3.4 * PS), P(x, y - 1.8, 3.4 * PS), P(x, y - 1.8, -3.4 * PS)], rot, pv)
                                                               for x in (x0, (x0 + x1) / 2, x1)]))
        out.append(K.tube('upper_' + nm, bone, 'ar', [P(s * 4.6, 43.6, 0), P(s * 8.0, 42.0, 0), P(s * 8.7, 33.6, 0)], [1.9, 1.7, 1.5], 6))
        out.append(K.tube('fore_' + nm, fore, 'ar', [P(s * 9.0, 35.6, 0.2 * s), P(s * 10.2, 30.0, 0), P(s * 10.3, 24.6, 0)], [1.55, 1.6, 1.4], 6))
        out.append(K.tube('vamb_' + nm, fore, 'ar', [P(s * 10.1, 31.8, 0), P(s * 10.2, 26.8, 0)], [2.1, 1.9], 6, phase=0.4))
        out.append(K.loft('hand_' + nm, fore, 'ar', [er(y, s * 10.3, -0.6, 1.5, 2.4, 6) for y in (25.3, 23.2, 21.4)]))
    return out


def legs(k):
    out = []
    for s, nm in ((-1, 'l'), (1, 'r')):
        leg, shin = 'leg_' + nm, 'shin_' + nm
        out.append(K.tube('thigh_' + nm, leg, 'ar', [P(s * 3.0, 27.6, 0), P(s * 3.4, 20.0, 0), P(s * 3.6, 13.6, -0.4)], [2.1, 2.0, 1.7], 6))
        out.append(K.loft('knee_' + nm, leg, 'ar', [[P(s * 3.4 + x, y, z) for x, z in ((-2.2, -2.0), (0.0, -3.4), (2.2, -2.0), (1.8, -1.0), (-1.8, -1.0))] for y in (12.4, 14.6, 16.2)]))
        out.append(K.tube('greave_' + nm, shin, 'ar', [P(s * 3.6, 15.0, -0.4), P(s * 3.6, 8.0, -0.3), P(s * 3.6, 2.0, -0.2)], [1.6, 1.9, 1.5], 6, phase=0.4))
        out.append(K.loft('foot_' + nm, shin, 'ar', [[P(s * 3.6 + x, y, z) for x, y in ((-2.0, 0.0), (2.0, 0.0), (1.6, 2.4), (-1.6, 2.4))] for z in (2.4, -1.0, -4.6)]))
        out.append(K.tube('toe_' + nm, shin, 'sv', [P(s * 3.6, 1.0, -4.0), P(s * 3.6, 0.6, -7.0)], [1.4, 0.0], 4, flat=0.6, up=UX, tip1=True))
    return out


def cape(k):
    v = k['v']
    out = [K.loft('cape_sh', 'cape', 'cb', [tf([P(x, 45.4, -2.6), P(x, 45.4, 3.8), P(x, 41.0, 4.2), P(x, 41.0, -2.8)], (0, 0, 12), (-5.0, 44.0, 0)) for x in (-10.0, -6.8, -3.4)])]
    bot = 16.0 if v == 'A' else 13.0
    xs = (-10.4, -7.4, -4.2, -1.0, 1.8)
    rows = []
    for y in (45.0, 32.0, bot):
        f = (45.0 - y) / (45.0 - bot)
        rows.append([P(x - 0.6 * f, y + (((i * 3) % 4) - 1.5) * 1.2 * (y == bot), 4.2 + 1.8 * f + (0.6 * math.sin(i * 1.7) if y < 45 else 0)) for i, x in enumerate(xs)])
    # 縦の帯として 2 つの面（表裏）の閉じた板
    for i in range(len(xs) - 1):
        cols = [[r[i], r[i + 1], r[i + 1] + P(0, 0, 0.7), r[i] + P(0, 0, 0.7)] for r in rows]
        out.append(K.loft('cape%d' % i, 'cape', 'cb', cols))
    # 裂けた裾から散る星の欠片
    n = 5 if v == 'A' else 8
    for j in range(n):
        x = -10.0 + 11.0 * ((j * 0.618) % 1.0)
        y = bot - 2.0 - 1.6 * j * (12.0 / n)
        c = P(x, y, 6.6 + 0.6 * j * (6.0 / n))
        s = 0.9 - 0.06 * j
        out.append(K.blob('star%d' % j, 'cape', 'sv', c, [s, s * 1.5, s * 0.5], 4, 2, rot=K.rot_m(rz=15 * j)))
    return out


def sword(k):
    v = k['v']
    out = [K.tube('grip', 'sword', 'wr', [P(10.4, 23.2, 1.3), P(10.4, 23.2, -4.6)], 0.62, 6)]
    out.append(K.blob('tsuba', 'sword', 'sv', P(10.4, 23.2, -4.85), [1.6, 1.7, 0.4], 8, 3))
    blade = [(23.0, -4.8), (22.2, -10.5), (22.4, -16.4), (24.0, -21.8), (27.0, -26.0), (30.6, -28.4)]
    if v != 'A':
        blade = blade[:-1] + [(27.4, -26.4), (31.8, -29.6)]
    pts = [P(10.4, y, z) for y, z in blade]
    n = len(pts)
    w = [1.5 - 0.8 * i / (n - 1) for i in range(n)]
    w[-1] = 0.0
    T0 = K._unit(pts[1] - pts[0])
    out.append(K.tube('blade', 'sword', 'bl', pts, w, 4, flat=0.3 / 1.5, up=np.cross(UX, T0), tip1=True, phase=0.0))
    return out


def halo(k):
    """C だけ: 背に浮く欠けた銀の下弦の輪（胸の骨）"""
    if k['v'] != 'C':
        return []
    c = P(0, 47.0, 7.2)
    pts = [c + P(13.0 * math.cos(math.radians(a)), 13.0 * math.sin(math.radians(a)), 0) for a in range(-160, 41, 20)]
    T0 = K._unit(pts[1] - pts[0])
    out = [K.tube('halo', 'chest', 'sv', pts, [0.0] + [0.7 + 1.0 * math.sin(math.pi * i / (len(pts) - 1)) for i in range(1, len(pts) - 1)] + [0.0], 4,
                  flat=0.5, up=UZ, tip0=True, tip1=True)]
    out.append(K.tube('halo_stem', 'chest', 'ar', [P(0, 43.0, 2.0), P(0, 40.0, 7.0), P(-2.0, 34.0, 7.2)], [0.6, 0.6, 0.5], 4))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return body(k) + chest(k) + head(k) + arms(k) + legs(k) + cape(k) + sword(k) + halo(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 残月の剣守（ラフ）', 'B': 'B 前立て・肩当て・刀を大きく、外套を長く・星を増やす', 'C': 'C B に背の欠けた下弦の輪'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', -35, 12)]
    W, H = 300, 340
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('ABC'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 4.4, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/waning_blade_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='waning_blade')
        print('parts', len(F), 'tris', tri_count(F))
