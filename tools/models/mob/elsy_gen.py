# -*- coding: utf-8 -*-
"""老いた歩哨 elder_sentry のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/elsy_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/elsy_gen.py bb <案> <出力.bbmodel>
モチーフ（elder_sentry_final.py）: 一章の割れ殻の洞の主。洞の奥で立ち続けて苔と茸に覆われた古い骨の歩哨。前は -Z、左は +X。骨は今の geo のまま。
細く背の高い猫背。頭骨から大きな棚の茸が生えて広い笠になり、笠の前から苔の幕が顔へ垂れる（sw_moss_head）。
左肩は前、右肩は背に苔の房と光る小さな茸（sw_moss_*_arm）。背に破れた苔の外套。左手の盾は割れた大きな二枚貝の殻。右手に苔むした骨の棍。前腕に蔦。
関節: 腕・腿は付け根の筒を胴の中から。苔の房は肩の筒に重ねる。幕の根は笠の下に差す。棍の柄は手の中。
材質: bn 湿った灰の骨 / mo 苔 / fu 茸の笠 / gl 光る茸のひだ / sh 殻 / vn 蔦 / dk 眼窩。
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
SKEL = json.loads((ROOT / 'tools/sources/elder_sentry_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 19, 0)
PICK_V = 'C'
STAGE = 0
UX = np.array((1.0, 0.0, 0.0))
UY = np.array((0.0, 1.0, 0.0))
UZ = np.array((0.0, 0.0, 1.0))


# 敵の武器（受け口の骨の形）は体と別のメッシュにする（lordmesh install → install_lowpoly.py --split。LowPolyGeoRenderer の OwnWeaponLayer が描く）
SPLIT = ('shield', 'socket_main')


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


def er(y, cx, cz, rx, rz, n=8, rot=22.5, wob=None):
    out = []
    for i in range(n):
        t = math.radians(rot + 360.0 * i / n)
        k = 1.0 + (wob[i % len(wob)] if wob else 0.0)
        out.append(P(cx + rx * k * math.sin(t), y, cz - rz * k * math.cos(t)))
    return out


def body(k):
    v = k['v']
    out = [K.loft('pelvis', 'body', 'bn', [er(10.6, 0, 0.1, 3.6, 2.3), er(13.4, 0, 0.1, 3.7, 2.4)])]
    out.append(K.tube('spine', 'body', 'bn', [P(0, 12.6, 0.8), P(0, 15.4, 1.4), P(0, 17.6, 1.2)], [1.1, 1.0, 1.0], 6))
    out.append(K.loft('ribs', 'body', 'bn', [tf(er(y, 0, 0.0, rx, rz), (24, 0, 0), (0, 16.4, 1.0)) for y, rx, rz in ((16.4, 3.4, 2.4), (19.6, 4.4, 2.9), (23.0, 4.2, 2.8), (24.6, 3.0, 2.2))]))
    out.append(K.loft('vine_belt', 'body', 'vn', [er(12.8, 0, 0.1, 3.9, 2.6), er(14.0, 0, 0.1, 3.9, 2.6)]))
    out.append(K.loft('back_moss', 'body', 'mo', [tf(er(y, 0, 3.4, rx, rz, 8, 22.5, [0.1, -0.08, 0.06, -0.1]), (24, 0, 0), (0, 19.0, 2.0)) for y, rx, rz in ((18.8, 3.4, 1.6), (22.0, 4.2, 2.0), (25.6, 3.0, 1.4))]))
    # 破れた苔の外套（背の帯 4 枚、裾はぎざぎざ）
    xs = (-5.0, -2.5, 0.0, 2.5, 5.0)
    bot = 5.0 if v == 'A' else 3.6
    for i in range(4):
        cols = []
        for y in (21.0, 13.0, bot + (1.8 if i % 2 else 0.0)):
            f = (21.0 - y) / (21.0 - bot)
            z = 4.6 + 2.6 * f
            a, b = P(xs[i], y, z), P(xs[i + 1], y, z)
            cols.append([a, b, b + P(0, 0, 0.5), a + P(0, 0, 0.5)])
        out.append(K.loft('cloak%d' % i, 'body', 'mo', cols))
    for s, nm in ((1, 'l'), (-1, 'r')):
        out.append(K.tube('hip_' + nm, 'body', 'bn', [P(s * 1.0, 12.6, 0), P(s * 2.3, 10.8, -0.1)], [1.3, 1.3], 6))
    return out


def head(k):
    v = k['v']
    out = [K.tube('neck', 'head', 'bn', [P(0, 21.8, 1.0), P(0, 23.6, 0.4), P(0, 26.0, -1.2), P(0, 27.4, -2.0)], [1.5, 1.3, 1.1, 1.1], 6)]
    out.append(K.loft('skull', 'head', 'bn', [[P(x, y, z) for x, y in ((-2.8, 26.4), (2.8, 26.4), (2.9, 29.2), (2.4, 31.6), (-2.4, 31.6), (-2.9, 29.2))] for z in (0.6, -2.6, -5.6)]))
    out.append(K.blob('cavity', 'head', 'dk', P(0, 29.2, -5.4), [2.0, 0.7, 0.5], 6, 3))
    out.append(K.loft('jaw', 'head', 'bn', [tf([P(x, y, z) for x, y in ((-2.4, 24.4), (2.4, 24.4), (2.4, 26.2), (-2.4, 26.2))], (-14, 0, 0), (0, 26.2, -0.6)) for z in (-0.6, -5.4)]))
    out.append(K.tube('cap_stem', 'head', 'fu', [P(0, 30.8, -1.6), P(0, 33.6, -1.6)], [2.1, 2.2], 7))
    # 広い棚の笠（前へ張り出し、少し右へ傾く）
    W = 1.0 if v == 'A' else 1.15
    rings = [er(33.0, 0.0, -1.8, 7.6 * W, 7.6 * W, 12, 0, [0.0, 0.06, -0.05, 0.04, 0.08, -0.03]),
             er(34.4, 0.0, -1.8, 8.4 * W, 8.2 * W, 12, 0, [0.0, 0.06, -0.05, 0.04, 0.08, -0.03]),
             er(35.8, 0.3, -1.6, 6.2 * W, 6.0 * W, 12, 0), er(37.2, 0.5, -1.4, 3.0 * W, 2.8 * W, 12, 0)]
    out.append(K.loft('cap', 'head', 'fu', [tf(r, (0, 0, -6), (0, 34, -1.6)) for r in rings]))
    out.append(K.loft('gills', 'head', 'gl', [tf(er(y, 0.0, -1.8, r * W, r * W, 12, 0), (0, 0, -6), (0, 34, -1.6)) for y, r in ((32.7, 7.2), (33.2, 7.7))]))
    out.append(K.blob('cap_tuft', 'head', 'mo', P(0.6, 37.4, -1.4), [1.8, 0.7, 1.6], 6, 3))
    if v != 'A':   # 笠の上に小さな茸の群れ
        for j, (x, z, s) in enumerate(((-4.6, 1.8, 1.2), (3.8, -5.6, 1.0), (-2.4, -6.4, 0.8))):
            y = 35.4 - 0.1 * abs(x)
            out.append(K.tube('kid%d_st' % j, 'head', 'bn', [P(x, y - 0.6, z), P(x, y + s * 0.9, z)], [s * 0.3, s * 0.25], 5))
            out.append(K.blob('kid%d_cp' % j, 'head', 'gl', P(x, y + s * 1.0, z), [s * 0.75, s * 0.4, s * 0.75], 6, 3))
    return out


def veil(k):
    out = [K.tube('veil_root', 'sw_moss_head', 'mo', [P(-4.8, 33.0, -8.0), P(0, 32.8, -8.8), P(4.2, 33.0, -8.0)], [0.9, 1.0, 0.9], 5, flat=0.7, up=UY)]
    for j, x in enumerate(np.linspace(-4.2, 3.6, 7)):
        L = 4.6 + 1.6 * math.sin(j * 1.7) + (0.8 if j % 2 else 0.0)
        top = P(x, 33.0, -8.7)
        out.append(K.tube('veil%d' % j, 'sw_moss_head', 'mo', [top, top + P(0, -L * 0.5, -0.2), top + P(0.2, -L, -0.1)], [0.55, 0.45, 0.0], 4, flat=0.5, up=UZ, tip1=True))
    return out


def shoulders(k):
    out = []
    for s, nm, bone, zc, zh in ((1, 'l', 'sw_moss_left_arm', -1.6, -4.8), (-1, 'r', 'sw_moss_right_arm', 1.6, 4.8)):
        out.append(K.blob('moss_' + nm, bone, 'mo', P(s * 6.2, 23.2, zc), [2.8, 1.5, 3.2], 7, 3))
        for j, x in enumerate((s * 4.6, s * 6.2, s * 7.8)):
            top = P(x, 22.6, zh * 0.9)
            L = 5.2 + 1.4 * j % 2
            out.append(K.tube('hang_%s%d' % (nm, j), bone, 'mo', [top, top + P(0, -L * 0.5, zh * 0.05), top + P(0, -L, zh * 0.08)], [0.6, 0.5, 0.0], 4, tip1=True))
        for j, (dx, dz, sz) in enumerate(((0.6, 1.0, 2.2), (-1.2, -1.2, 1.4))):
            x, z = s * 6.2 + s * dx, zc + s * dz
            out.append(K.tube('shr_%s%d_st' % (nm, j), bone, 'bn', [P(x, 23.6, z), P(x, 24.4 + sz * 0.6, z)], [sz * 0.25, sz * 0.2], 5))
            out.append(K.blob('shr_%s%d_cp' % (nm, j), bone, 'gl', P(x, 24.4 + sz * 0.7, z), [sz * 0.6, sz * 0.3, sz * 0.6], 6, 3))
    return out


def arms(k):
    v = k['v']
    out = []
    for s, nm, arm, fa in ((1, 'l', 'left_arm', 'left_forearm'), (-1, 'r', 'right_arm', 'right_forearm')):
        cx = s * 6.2
        out.append(K.tube('humerus_' + nm, arm, 'bn', [P(s * 1.6, 23.4, 0.6), P(s * 3.2, 23.0, 0), P(cx, 21.6, 0), P(cx, 16.6, 0)], [1.3, 1.1, 1.1, 1.0], 6))
        out.append(K.tube('ulna_' + nm, fa, 'bn', [P(cx, 17.4, 0), P(cx, 13.4, 0), P(cx, 10.6, 0)], [1.0, 0.95, 0.9], 6, phase=0.3))
        for j, y in enumerate((14.4, 12.0)):
            out.append(K.tube('vine_%s%d' % (nm, j), fa, 'vn', [P(cx, y + 0.4, 0), P(cx, y - 0.4, 0)], [1.3, 1.3], 6, phase=0.5 * j))
        out.append(K.loft('hand_' + nm, fa, 'bn', [er(y, cx, 0, 1.2, 1.5, 6) for y in (10.9, 9.6, 8.4)]))
    # 棍（右手）
    C = 1.0 if v == 'A' else 1.2
    out.append(K.tube('club', 'socket_main', 'bn', [P(-6.2, 10.6, -0.3), P(-6.4, 6.6, -1.4), P(-6.6, 3.0, -2.6)], [0.75, 0.8, 0.95], 6))
    out.append(K.loft('club_head', 'socket_main', 'bn', [tf(er(y, -6.6, -2.8, r * C, r * C, 7, 0, [0.12, -0.1, 0.08, -0.12, 0.1, -0.06, 0.04]), (18, 0, 0), (-6.6, 3.0, -2.6))
                                                          for y, r in ((4.2, 1.2), (2.4, 1.9), (0.6, 1.4))]))
    out.append(K.blob('club_moss', 'socket_main', 'mo', P(-6.6, 3.6, -3.4), [1.7 * C, 0.8, 1.5 * C], 6, 3))
    out.append(K.tube('club_wrap', 'socket_main', 'vn', [P(-6.2, 9.6, -0.6), P(-6.3, 8.4, -1.0)], [1.1, 1.1], 6))
    return out


def shield(k):
    v = k['v']
    out = []
    x0, x1 = 8.6, 10.2
    S = 1.0 if v == 'A' else 1.1
    # 二枚貝の殻: 蝶番（上）から下へ広がる丸い扇。外（+X）へ膨らむ
    hinge = P(9.4, 19.4, 0)
    arcs = []
    for j in range(9):
        a = math.radians(-70 + 140 * j / 8)
        arc = []
        for f in (0.08, 0.35, 0.65, 1.0):
            rr = (2.0 + 15.0 * f) * S
            bulge = 1.0 * math.sin(math.pi * min(1.0, f + 0.1))
            c = hinge + P(0, -rr * math.cos(a) * 0.95, rr * math.sin(a) * 0.48)
            arc += [c + P(0.8 + bulge, 0, 0)]
        arcs.append(arc)
    cols = []
    for j in range(9):
        outer = arcs[j]
        inner = [p + P(-1.0, 0, 0) for p in outer]
        cols.append(outer + inner[::-1])
    out.append(K.loft('shell', 'shield', 'sh', cols))
    out.append(K.blob('sh_hinge', 'shield', 'sh', hinge + P(0.4, 0, 0), [1.4, 0.9, 2.0], 6, 3))
    out.append(K.tube('sh_grip', 'shield', 'vn', [P(6.6, 10.3, 0), P(x0 + 0.6, 10.3, 0)], 0.75, 6))
    if v == 'C':   # 殻の外の藤壺と苔
        for j, (y, z, r) in enumerate(((14.0, -3.2, 0.8), (9.0, 3.6, 0.7), (6.4, -1.0, 0.6))):
            out.append(K.tube('sh_barn%d' % j, 'shield', 'sh', [P(10.2, y, z), P(11.2, y, z)], [r, r * 0.7], 6))
        out.append(K.blob('sh_moss', 'shield', 'mo', P(10.6, 17.6, -0.6), [0.9, 1.0, 2.2], 6, 3))
    return out


def legs(k):
    out = []
    for s, nm in ((1, 'l'), (-1, 'r')):
        bone = 'leg_' + nm
        cx = s * 2.3
        out.append(K.tube('femur_' + nm, bone, 'bn', [P(cx, 11.8, 0), P(cx, 8.6, 0), P(cx, 5.8, -0.1)], [1.15, 1.05, 1.0], 6))
        out.append(K.blob('knee_' + nm, bone, 'bn', P(cx, 5.9, -0.6), [1.5, 1.0, 1.3], 6, 3))
        out.append(K.tube('tibia_' + nm, bone, 'bn', [P(cx, 6.2, 0), P(cx, 1.2, 0)], [1.0, 0.95], 6))
        out.append(K.loft('foot_' + nm, bone, 'bn', [[P(cx + x, y, z) for x, y in ((-1.6, 0.0), (1.6, 0.0), (1.4, 1.4), (-1.4, 1.4))] for z in (1.4, -1.0, -3.6)]))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return body(k) + head(k) + veil(k) + shoulders(k) + arms(k) + shield(k) + legs(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 老いた歩哨（ラフ）', 'B': 'B 笠・棍・殻を大きく、笠に小さな茸', 'C': 'C B に殻の藤壺と苔'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', -35, 12)]
    W, H = 300, 300
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('ABC'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 6.6, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/elder_sentry_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='elder_sentry')
        print('parts', len(F), 'tris', tri_count(F))
