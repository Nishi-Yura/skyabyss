# -*- coding: utf-8 -*-
"""灰の這い跡 ash_trail のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/atrl_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/atrl_gen.py bb <案> <出力.bbmodel> [形 0|1|2]
モチーフ（ash_trail_final.py）: 淵の灰の層の敵。光の中でだけ姿が出て、外では床の灰の手形（骨 prints）だけ残る。遅れて飛びつく。
「手だけの這い」: 低く小さな炭の体（胸が高く腰が下がる）、肘を背より高く突き上げた長い 2 本の腕と床に指を広げた大きな手、
低く前へ出た灰白の割れた仮面（目は暗い穴）、後ろの短い 4 本の脚、背に灰の欠片の列、尻から灰の尾。前は -Z。骨は今の geo のまま。
形（geo の名前）: 0 = ash_trail / 1 = ash_trail_s1（歪み: 暗く、光る割れ目）/ 2 = ash_trail_s2（崩れ: 仮面の欠片と背の欠片が浮く、左手の指が 1 本ない）。
手形は床に貼る薄い板（厚さ 0.08）。光の外でも描かれる。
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
SKEL = json.loads((ROOT / 'tools/sources/ash_trail_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 3, -1)
PICK_V = 'A'
STAGE = 0
PRINTS = [(2.4, -11, -8), (-2.6, -6, 10), (1.6, 0.6, 4), (-1.8, 3.4, -6), (2.8, 6, -12), (-2.2, 9.6, 8)]  # (x, z, 向き°) 箱と同じ所


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def body(k):
    v, st = k['v'], k['st']
    out = []
    out.append(K.tube('torso', 'body', 'co', [P(0, 3.7, -3.6), P(0, 3.9, -0.8), P(0, 3.3, 3.0), P(0, 2.6, 6.2), P(0, 2.2, 7.8)], [2.3, 2.7, 2.4, 1.8, 1.1], 7, flat=0.72, up=(1, 0, 0)))
    n = 5 if v != 'C' else 7
    for i in range(n):
        z = -1.8 + i * (7.0 / (n - 1))
        y = 4.4 + 2.4 * 0.72 - 0.2 - (z + 1.8) * 0.17
        h = 2.2 - abs(i - 1.5) * 0.25 if v != 'B' else 1.4
        off = P(0.6, 1.4, 0.4) if (st >= 2 and i == 2) else P(0, 0, 0)
        b = P(0.2 * (-1) ** i, y - 0.6, z) + off
        if v == 'B':  # 二列の低い欠片
            for s in (-1, 1):
                bb = b + P(s * 0.9, 0, 0)
                out.append(K.tube('shard%d%s' % (i, 'lr'[s > 0]), 'body', 'cl', [bb, bb + P(s * 0.8, h, 0.6)], [0.55, 0.0], 4, tip1=True, phase=0.4 * i))
        else:
            out.append(K.tube('shard%d' % i, 'body', 'cl', [b, b + P(0, h, 0.9)], [0.6, 0.0], 4, tip1=True, phase=0.4 * i))
    out.append(K.tube('tail', 'body', 'cl', [P(0, 2.4, 7.4), P(0.4, 2.0, 10.0), P(-0.2, 1.5, 12.4), P(0.3, 1.1, 14.0)], [1.0, 0.8, 0.5, 0.0], 5, flat=0.45, up=(0, 1, 0), tip1=True))
    # 仮面
    h = PIV['head']
    off = P(-0.4, 0.9, -0.8) if st >= 2 else P(0, 0, 0)
    out.append(K.blob('skull', 'head', 'co', h + P(0, 0.8, -0.8), [1.6, 1.4, 1.6], 6, 4))
    out.append(K.tube('neck', 'head', 'co', [h + P(0, 0.7, -0.6), h + P(0, 1.1, 1.6)], [1.2, 1.3], 6))  # 胴へ深く差す
    out.append(K.tube('mask', 'head', 'cl', [h + P(0, 0.9, -1.4), h + P(0, 1.0, -2.6)], [1.9, 1.7], 6, flat=0.85, up=(1, 0, 0), phase=math.pi / 6))
    out.append(K.tube('mask_chip', 'head', 'cl', [h + P(-1.0, 2.0, -2.0) + off, h + P(-0.2, 2.6, -2.2) + off], [0.6, 0.4], 4, phase=SQ))  # 崩れで浮く欠片
    for s in (-1, 1):
        out.append(K.blob('eye%d' % (s > 0), 'head', 'dk', h + P(s * 0.75, 1.3, -2.75), [0.45, 0.5, 0.3], 5, 3))
    return out


SQ = math.pi / 4


def arms(k):
    v, st = k['v'], k['st']
    out = []
    for bone in ('arm_l', 'arm_r'):
        a = PIV[bone]
        s = 1 if a[0] > 0 else -1
        sh = a + P(s * 0.3, 0.8, -0.2)
        el = P(s * 5.4, 7.8, -3.2)
        wr = P(s * 5.6, 0.9, -8.0)
        out.append(K.tube(bone + '_up', bone, 'co', [sh, el], [0.8, 0.6], 5))
        out.append(K.tube(bone + '_fore', bone, 'co', [el, wr], [0.6, 0.65], 5))
        if v == 'B':  # 前腕の欠片
            out.append(K.tube(bone + '_spur', bone, 'cl', [el + P(0, -0.4, 0), el + P(s * 0.4, 1.6, 1.0)], [0.4, 0.0], 4, tip1=True))
        palm = P(s * 5.7, 0.55, -8.9)
        out.append(K.blob(bone + '_palm', bone, 'co', palm, [1.6, 0.55, 1.5], 6, 3))
        nf = 4 - (1 if (st >= 2 and bone == 'arm_l') else 0)
        for i in range(nf):
            ang = math.radians((-30 + i * 20) * s)
            d = P(math.sin(ang), 0, -math.cos(ang))
            f0 = palm + d * 0.9 + P(0, 0.1, 0)
            f1 = f0 + d * 1.6 + P(0, 0.35, 0)
            f2 = f1 + d * 1.3 + P(0, -0.4, 0)
            out.append(K.tube('%s_f%d' % (bone, i), bone, 'co', [f0, f1, f2], [0.32, 0.28, 0.22], 4, phase=SQ))
            out.append(K.tube('%s_c%d' % (bone, i), bone, 'cl', [f2, f2 + d * 0.8 + P(0, -0.25, 0)], [0.22, 0.0], 4, phase=SQ, tip1=True))
        th = palm + P(-s * 1.2, 0.1, 0.2)
        out.append(K.tube(bone + '_th', bone, 'co', [th + P(s * 0.4, 0, 0), th + P(-s * 0.8, 0.2, -0.8), th + P(-s * 1.2, 0.0, -1.6)], [0.3, 0.26, 0.0], 4, phase=SQ, tip1=True))
    for leg in ('leg_l1', 'leg_r1', 'leg_l2', 'leg_r2'):
        c = PIV[leg]
        s = 1 if c[0] > 0 else -1
        kn = c + P(s * 1.8, 1.4, 0.4)
        ft = P(c[0] + s * 2.4, 0.3, c[2] + 0.9)
        out.append(K.tube(leg + '_up', leg, 'co', [c + P(-s * 0.9, 1.6, 0), c + P(s * 0.4, 1.0, 0.2), kn], [0.6, 0.55, 0.45], 5))
        out.append(K.tube(leg + '_lo', leg, 'co', [kn, ft], [0.45, 0.35], 5))
        out.append(K.tube(leg + '_ft', leg, 'cl', [ft + P(-s * 0.2, 0, 0.3), ft + P(s * 0.3, -0.1, -0.7)], [0.35, 0.0], 4, tip1=True, phase=SQ))
    return out


def prints(k):
    out = []
    for i, (x, z, rot) in enumerate(PRINTS):
        big = i in (0, 1, 4, 5)
        r = 1.5 if big else 1.0
        c = P(x, 0.06, z)
        a = math.radians(rot)
        R = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])
        out.append(K.tube('print%d' % i, 'prints', 'pr', [c + P(0, -0.04, 0), c + P(0, 0.04, 0)], [r, r], 6))
        for j in range(4):
            fx = (j - 1.5) * 0.55 * r
            p0 = c + R @ P(fx, 0, -r * 0.8)
            p1 = c + R @ P(fx * 1.2, 0, -r * 1.9)
            out.append(K.tube('print%d_f%d' % (i, j), 'prints', 'pr', [p0, p1], [0.22 * r, 0.16 * r], 4, flat=0.25, up=(1, 0, 0), phase=SQ))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=STAGE if st is None else st)
    return body(k) + arms(k) + prints(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 背の欠片一列・長い尾', 'B': 'B 欠片二列・前腕の棘', 'C': 'C 欠片七本の高い背'}


def sil_sheet(out):
    views = [('前', 0, 10), ('横', 90, 8), ('斜め', -35, 25), ('形 2', -35, 25)]
    W, H = 260, 220
    sheet = Image.new('RGBA', (W * 4, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('ABC'):
        y = r * (H + 30)
        F = build(v, 0)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(build(v, 2) if i == 3 else F, yaw, pit, (W, H), 9.0, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/ash_trail_mesh_sil_1204.png'))
    elif cmd == 'bb':
        st = int(sys.argv[4]) if len(sys.argv) > 4 else 0
        F = build(sys.argv[2], st)
        K.to_bb(F, skeleton(), sys.argv[3], name='ash_trail' + ('_s%d' % st if st else ''))
        print('parts', len(F), 'tris', tri_count(F))
