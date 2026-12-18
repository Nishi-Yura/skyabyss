# -*- coding: utf-8 -*-
"""黒石の甲殻 basalt_scorpion のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/bscp_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/bscp_gen.py bb <案> <出力.bbmodel>
モチーフ（basalt_scorpion_final.py）: 灰の荒野の黒石の板の大きな蠍。鋏を閉じて前を塞ぎ、尾の熾の針で突く。
前（頭胸）を高く、腹の板は後ろへ段で下がる。盾のように厚く大きな鋏、高く弓なりの 4 節の尾、前へ垂れる毒の袋と針、膝の高い 6 本の脚。
前は -Z。骨は今の geo のまま（tail の子が sting）。光る所は針だけ。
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
SKEL = json.loads((ROOT / 'tools/sources/basalt_scorpion_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 8, 0)
PICK_V = 'B'
STAGE = 0


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


def body(k):
    v = k['v']
    out = []
    # 頭胸（高い）と腹の下
    out.append(K.tube('thorax', 'body', 'bs', [P(0, 6.0, -7.0), P(0, 6.4, -3.6), P(0, 6.0, 0.8)], [4.6, 5.4, 5.0], 6, flat=0.55, up=(1, 0, 0), phase=math.pi / 6))
    out.append(K.tube('belly', 'body', 'rs', [P(0, 4.0, -5.0), P(0, 3.8, 2.0), P(0, 4.0, 9.0)], [3.0, 3.2, 2.4], 6, flat=0.5, up=(1, 0, 0), phase=math.pi / 6))
    # 腹の板: 後ろへ段で下がる瓦（六角の板）
    for i, (z, hw, top) in enumerate(((0.8, 5.0, 8.2), (3.8, 4.6, 7.4), (6.8, 4.0, 6.6), (9.4, 3.2, 5.8))):
        out.append(K.tube('plate%d' % i, 'body', 'bs', [P(0, top - 3.6, z), P(0, top - 0.6, z + 1.2), P(0, top, z + 2.6)], [hw * 0.92, hw, hw * 0.8], 6, flat=0.48, up=(1, 0, 0), phase=math.pi / 6))
    if v == 'B':  # 背に立つ六角の柱（玄武岩の柱状節理）
        for i, (x, z, h) in enumerate(((-1.8, -4.4, 4.2), (1.6, -3.4, 5.6), (-0.2, -1.4, 3.4), (2.6, 0.4, 2.8), (-2.6, 1.0, 3.0))):
            out.append(K.tube('col%d' % i, 'body', 'bt', [P(x, 8.0, z), P(x, 8.0 + h, z)], [1.1, 1.1], 6, phase=math.pi / 6))
    else:
        out.append(K.tube('thorax_cap', 'body', 'bt', [P(0, 9.4, -6.0), P(0, 10.0, -3.4), P(0, 9.6, -0.2)], [3.0, 3.8, 3.2], 6, flat=0.4, up=(1, 0, 0), phase=math.pi / 6))
    return out


def head(k):
    out = []
    out.append(K.tube('face', 'head', 'bs', [P(0, 5.6, -5.4), P(0, 5.8, -8.2), P(0, 5.4, -9.6)], [3.6, 3.4, 2.6], 6, flat=0.62, up=(1, 0, 0), phase=math.pi / 6))
    out.append(K.tube('brow', 'head', 'bt', [P(0, 7.6, -5.6), P(0, 8.2, -9.4)], [3.4, 3.0], 6, flat=0.35, up=(1, 0, 0), phase=math.pi / 6))
    out.append(K.blob('eye_mound', 'head', 'bs', P(0, 8.8, -7.4), [1.4, 0.9, 1.2], 5, 3))
    for i, (x, y, z) in enumerate(((0.6, 9.4, -8.0), (-0.6, 9.4, -8.0), (2.2, 7.2, -9.6), (-2.2, 7.2, -9.6))):
        out.append(K.blob('eye%d' % i, 'head', 'dk', P(x, y, z), [0.35, 0.35, 0.3], 4, 2))
    for s in (-1, 1):
        out.append(K.tube('mand%d' % (s > 0), 'head', 'bn', [P(s * 1.2, 4.4, -9.0), P(s * 1.0, 4.0, -10.8), P(s * 0.3, 3.6, -11.4)], [0.7, 0.5, 0.0], 4, tip1=True))
    return out


def claw(k, s):
    v = k['v']
    bone = 'claw_l' if s > 0 else 'claw_r'
    g = 1.25 if v in ('B', 'C') else 1.0
    out = []
    out.append(K.tube(bone + '_arm', bone, 'bs', [P(s * 3.6, 5.4, -4.6), P(s * 5.0, 5.8, -7.0), P(s * 6.6, 6.4, -8.8)], [1.6, 1.5, 1.6], 6))
    out.append(K.blob(bone + '_joint', bone, 'rs', P(s * 5.0, 5.8, -7.4), [1.5, 1.4, 1.5], 5, 3))
    # 盾のような掌（厚く大きい。外が広く平ら）
    hc = P(s * 7.2, 6.6, -11.0)
    out.append(K.tube(bone + '_hand', bone, 'bt', [hc + P(0, 0, 2.6), hc + P(0, 0.2, 0.2), hc + P(0, 0, -2.0)], [2.6 * g, 3.4 * g, 2.6 * g], 6, flat=0.8, up=(0, 1, 0), phase=math.pi / 6))
    # 外の指（太く、内へ曲がる）と内の指（細い）。閉じると先が真ん中で合う
    out.append(K.tube(bone + '_fo', bone, 'bt', [hc + P(s * 1.0, -0.6, -1.6), hc + P(s * 0.6, -0.8, -4.6), hc + P(-s * 1.0, -0.6, -6.8), hc + P(-s * 2.2, -0.4, -7.4)], [1.6 * g, 1.4 * g, 1.0 * g, 0.0], 5, flat=0.6, up=(0, 1, 0), tip1=True))
    out.append(K.tube(bone + '_fi', bone, 'bn', [hc + P(-s * 1.4, 1.2, -1.6), hc + P(-s * 1.8, 1.4, -4.4), hc + P(-s * 1.2, 1.2, -6.0)], [1.1 * g, 0.9 * g, 0.0], 5, flat=0.6, up=(0, 1, 0), tip1=True))
    return out


LEGS = (('1', -2.6, (7.2, 8.6, -2.0), (9.0, -4.4)), ('2', 0.4, (7.8, 9.2, 0.0), (9.6, 0.6)), ('3', 3.4, (7.0, 8.2, 2.2), (8.8, 5.0)))


def legs(k):
    out = []
    for s in (1, -1):
        for n, z, (kx, ky, kdz), (fx, fdz) in LEGS:
            bone = 'leg_%s%s' % ('l' if s > 0 else 'r', n)
            a, kn = P(s * 3.0, 5.0, z), P(s * kx, ky, z + kdz)
            f = P(s * fx, 1.4, z + fdz)
            tip = P(s * (fx + 0.6), -0.2, z + fdz * 1.15)
            out.append(K.tube(bone + '_fe', bone, 'bs', [a, kn], [1.0, 0.85], 5))
            out.append(K.blob(bone + '_kn', bone, 'rs', kn, [0.85, 0.85, 0.85], 4, 2))
            out.append(K.tube(bone + '_ti', bone, 'bt', [kn, f, tip], [0.8, 0.55, 0.0], 5, tip1=True))
    return out


TAIL = (P(0, 6.0, 7.0), P(0, 9.2, 11.4), P(0, 12.8, 13.0), P(0, 16.2, 12.0), P(0, 17.6, 9.0))
TW = (2.4, 2.1, 1.85, 1.6)


def tail(k):
    out = []
    for i in range(4):
        a, c = TAIL[i], TAIL[i + 1]
        dv = (c - a) / np.linalg.norm(c - a)
        out.append(K.tube('tail%d' % i, 'tail', 'bs', [a - dv * 0.4, (a + c) / 2, c + dv * 0.5], [TW[i] * 0.86, TW[i], TW[i] * 0.86], 6, flat=0.8, up=(1, 0, 0), phase=math.pi / 6))
        out.append(K.tube('tail%dj' % i, 'tail', 'rs', [c - dv * 0.3, c + dv * 0.5], [TW[i] * 0.78, TW[i] * 0.72], 6, phase=math.pi / 6))
    # 毒の袋（錆の赤、上に黒石の板）と熾の針
    out.append(K.tube('vesicle', 'sting', 'rs', [P(0, 17.8, 9.6), P(0, 17.0, 7.6), P(0, 15.6, 5.6)], [2.0, 2.4, 1.6], 6))
    out.append(K.tube('vesicle_cap', 'sting', 'bt', [P(0, 19.0, 9.2), P(0, 18.6, 7.6), P(0, 17.2, 6.2)], [1.2, 1.6, 0.8], 6, flat=0.5, up=(1, 0, 0)))
    out.append(K.tube('needle', 'sting', 'em', [P(0, 15.8, 6.2), P(0, 14.0, 4.6), P(0, 12.2, 3.6)], [1.0, 0.6, 0.0], 5, tip1=True))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return body(k) + head(k) + claw(k, 1) + claw(k, -1) + legs(k) + tail(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 瓦の板・平らな背（ラフ）', 'B': 'B 背に立つ六角の柱', 'C': 'C 盾の鋏をさらに大きく'}


def sil_sheet(out):
    views = [('前', 0, 10), ('横', 90, 5), ('斜め', -35, 25)]
    W, H = 300, 260
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('ABC'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 7.0, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/basalt_scorpion_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='basalt_scorpion')
        print('parts', len(F), 'tris', tri_count(F))
