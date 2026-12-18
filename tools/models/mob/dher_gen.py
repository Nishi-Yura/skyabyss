# -*- coding: utf-8 -*-
"""宿借り drift_hermit のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/dher_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/dher_gen.py bb <案> <出力.bbmodel>
モチーフ（drift_hermit_final.py）: 潮の土地の浜の小さな宿借り。敵意なし。人が近いと殻に潜り、叩くと拾い物（小真珠）を一度だけ吐く。前は -Z。
殻は白っぽい流木の丸太の切れ端を横倒しに背負う（前に暗い口、後ろに年輪、上に折れた枝の切り株が斜めに突き出る）。
その前の下から珊瑚色の小さな蟹: 左の鋏だけ大きく、細い目の柄 2 本、脚は左右 2 本ずつ外へ開いて節で折れる。
光る所は流木の節穴の奥の小真珠（左右の両面）。骨は今の geo のまま（claw_l・leg_l* は -X）。
材質: wd 流木 / dk 口と節穴 / cr 珊瑚の橙の蟹 / wt 目の先と鋏の先 / pl 小真珠。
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
SKEL = json.loads((ROOT / 'tools/sources/drift_hermit_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 3.6, 1.0)
PICK_V = 'D'
STAGE = 0


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def shell(k):
    v = k['v']
    out = []
    ln = 6.2 if v != 'C' else 5.0
    r = 2.6 if v != 'C' else 3.0
    z0, z1 = -0.8, -0.8 + ln
    if v == 'D':  # 節くれた丸い流木（10 角・少し反る・太さがふぞろい）、口の樹皮の縁、後ろは裂けた木っ端
        zs_ = [z0 + ln * f for f in (0.0, 0.25, 0.5, 0.75, 1.0)]
        out.append(K.tube('log', 'shell', 'wd', [P(0.0, 4.7 + 0.25 * math.sin(math.pi * f), z) for f, z in zip((0, 0.25, 0.5, 0.75, 1.0), zs_)],
                          [r * 1.06, r * 0.97, r * 1.07, r * 0.98, r * 0.9], 10, phase=0.1))
        rim = [P(r * 1.02 * math.cos(2 * math.pi * j / 10), 4.7 + r * 1.02 * math.sin(2 * math.pi * j / 10), z0 + 0.15) for j in range(10)]
        out.append(K.tube('rim', 'shell', 'wd', rim + [rim[0] + P(0, 0.01, 0)], 0.36, 3))
        for j, a in enumerate((20, 85, 150, 215, 290)):
            t = math.radians(a)
            b0 = P(r * 0.8 * math.cos(t), 4.7 + 0.1 + r * 0.8 * math.sin(t), z1 - 0.4)
            out.append(K.tube('splint%d' % j, 'shell', 'wd', [b0, b0 + P(0.3 * math.cos(t), 0.3 * math.sin(t), 1.2 + 0.6 * (j % 2))], [0.55, 0.0], 4, tip1=True))
    else:
        out.append(K.tube('log', 'shell', 'wd', [P(0, 4.7, z0), P(0, 4.8, (z0 + z1) / 2), P(0, 4.7, z1)], [r, r * 1.04, r * 0.96], 7, phase=0.2))
    out.append(K.blob('mouth', 'shell', 'dk', P(0, 4.5, z0 - 0.05), [r * 0.72, r * 0.7, 0.4], 7, 3))
    for s in (-1, 1):  # 節穴と、その奥の小真珠
        c = P(s * (r - 0.05), 4.9, z0 + ln * 0.62)
        out.append(K.blob('knot%d' % (s > 0), 'shell', 'dk', c, [0.35, 0.75, 0.7], 5, 3))
        out.append(K.blob('pearl%d' % (s > 0), 'shell', 'pl', c + P(s * 0.12, 0, 0), [0.3, 0.42, 0.42], 5, 3))
    stumps = [(P(0.6, 4.7 + r - 0.6, z0 + ln * 0.45), P(1.8, 4.7 + r + 2.4, z0 + ln * 0.62), 0.8)]
    if v in 'BD':
        stumps[0] = (stumps[0][0], P(2.2, 4.7 + r + 3.4, z0 + ln * 0.7), 0.95)
        for i, (x, z) in enumerate(((-1.4, 0.3), (-0.6, 0.75), (1.6, 0.85))):
            out.append(K.tube('barn%d' % i, 'shell', 'wt', [P(x, 4.7 + math.sqrt(max(0.1, r * r - x * x)) - 0.25, z0 + ln * z), P(x * 1.05, 4.7 + math.sqrt(max(0.1, r * r - x * x)) + 0.3, z0 + ln * z)], [0.42, 0.3], 5))
    if v == 'C':
        stumps.append((P(-0.8, 4.7 + r - 0.6, z0 + ln * 0.7), P(-2.0, 4.7 + r + 1.6, z0 + ln * 0.85), 0.6))
    for i, (a, b, w) in enumerate(stumps):
        out.append(K.tube('stump%d' % i, 'shell', 'wd', [a, b], [w, w * 0.8], 5))
    if v == 'D':  # 切り株の先の折れた小枝の股
        a, b, w = stumps[0]
        tip = a + (b - a) * 0.92
        out.append(K.tube('twig0', 'shell', 'wd', [tip, tip + P(1.2, 1.0, -0.6)], [0.4, 0.0], 4, tip1=True))
        out.append(K.tube('twig1', 'shell', 'wd', [tip, tip + P(-0.6, 1.4, 0.8)], [0.35, 0.0], 4, tip1=True))
    return out


def crab(k):
    out = []
    out.append(K.blob('torso', 'body', 'cr', P(0, 3.0, -1.0), [1.7, 1.05, 1.8], 7, 4))
    h = PIV['head']
    out.append(K.blob('face', 'head', 'cr', h + P(0, -0.2, -0.2), [1.1, 0.7, 0.8], 6, 3))
    for s in (-1, 1):
        b = h + P(s * 0.45, 0.2, -0.3)
        t = h + P(s * 0.8, 2.0, -0.8)
        out.append(K.tube('stalk%d' % (s > 0), 'head', 'cr', [b, t], [0.2, 0.17], 4))
        out.append(K.blob('eye%d' % (s > 0), 'head', 'wt', t + P(0, 0.2, 0), [0.3, 0.3, 0.3], 4, 2))
    # 鋏: 左（-X）だけ大きい
    for bone, s, big in (('claw_l', -1, 1.0), ('claw_r', 1, 0.55)):
        a = PIV[bone]
        el = a + P(s * 0.8, 0.2, -0.9)
        hand = a + P(s * 1.0 * (0.8 + big * 0.4), 0.3, -1.4 - big * 0.4)
        out.append(K.tube(bone + '_arm', bone, 'cr', [a + P(-s * 0.4, 0, 0.4), el, hand], [0.42, 0.38, 0.4], 5))
        out.append(K.blob(bone + '_palm', bone, 'cr', hand + P(0, 0, -0.5 * big), [0.9 * big + 0.25, 0.75 * big + 0.2, 1.1 * big + 0.3], 6, 3))
        tip = hand + P(s * 0.1, 0.25, -(1.0 + 1.1 * big))
        out.append(K.tube(bone + '_dact', bone, 'wt', [hand + P(0, 0.3, -0.6 * big), tip], [0.4 * big + 0.12, 0.0], 4, tip1=True))
        out.append(K.tube(bone + '_poll', bone, 'wt', [hand + P(0, -0.3, -0.6 * big), tip + P(0, -0.6 * big, 0.4)], [0.3 * big + 0.1, 0.0], 4, tip1=True))
    for bone in ('leg_l1', 'leg_l2', 'leg_r1', 'leg_r2'):
        a = PIV[bone]
        s = -1 if '_l' in bone else 1
        kn = a + P(s * 2.0, 1.2, -0.3 if bone.endswith('1') else 0.3)
        f = a + P(s * 3.4, -2.5, -0.6 if bone.endswith('1') else 0.7)
        out.append(K.tube(bone + '_a', bone, 'cr', [a + P(-s * 1.6, 0.3, 0.9), a, kn], [0.6, 0.42, 0.25], 4))
        out.append(K.tube(bone + '_b', bone, 'cr', [kn, f], [0.25, 0.0], 4, tip1=True))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return shell(k) + crab(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 流木の丸太（ラフ）', 'B': 'B 長い枝の切り株と藤壺', 'C': 'C 太く短い丸太と切り株 2 本', 'D': 'D 節くれた丸い流木・口の樹皮の縁・後ろの裂けた木っ端・切り株の小枝'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', -35, 20)]
    W, H = 260, 220
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('BD'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 16.0, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/drift_hermit_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='drift_hermit')
        print('parts', len(F), 'tris', tri_count(F))
