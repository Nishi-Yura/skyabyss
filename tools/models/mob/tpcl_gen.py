# -*- coding: utf-8 -*-
"""潮だまり貝 tidepool_clam のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/tpcl_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/tpcl_gen.py bb <案> <出力.bbmodel>
モチーフ（tidepool_clam_final.py）: 潮の地上の敵。浜に伏せた大きな二枚貝で、近づくと殻を開けて真珠の光で誘い、挟む。前は -Z、左は -X。
骨は今の geo のまま（lid は後ろ z 5.6 の蝶番で前の縁が上がる。pearl は前の縁の内側）。
低く広い下の殻（2 段の縁）・3 段に盛り上がる上の殻（てっぺんの蝶番の瘤）・両の殻の前の縁に波打つ歯（閉じると噛み合う）・
殻の内に青緑の身（外套膜）・前の縁の真ん中に光る真珠・殻の上に藤壺と海藻。
関節: 蓋の蝶番の瘤は下の殻の蝶番の瘤と重ねる。真珠の台は身の中。
材質: sh 灰青の殻 / ed 生成りの縁と歯 / ml 青緑の身 / bc 藤壺 / sw 海藻 / gl 真珠（光る）。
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
SKEL = json.loads((ROOT / 'tools/sources/tidepool_clam_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 3.6, -0.5)
PICK_V = 'D'
STAGE = 0
UX = np.array((1.0, 0.0, 0.0))
UY = np.array((0.0, 1.0, 0.0))
UZ = np.array((0.0, 0.0, 1.0))
N = 20


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


SCAL = 0.0  # D: 縁を放射の肋で波打たせる（帆立の縁）


def ring_pt(y, r, t, cz=-0.6):
    back = max(0.0, math.cos(t))
    rr = r * (1.0 - 0.32 * back ** 2)
    return P(rr * math.sin(t), y, cz + rr * math.cos(t))


def fan(y, r, teeth=0.0, phase=0, cz=-0.6):
    """扇の形（後ろの蝶番ほど細い）の輪。teeth で前の縁を上下に波打たせる"""
    out = []
    for i in range(N):
        t = 2 * math.pi * i / N
        back = max(0.0, math.cos(t))          # +Z（後ろ）ほど 1
        rr = r * (1.0 - 0.32 * back ** 2) * (1.0 + SCAL * (1.0 - back) * math.cos(9 * (t - math.pi)))
        yy = y + (teeth * (1 if (i + phase) % 2 else -1) * (1.0 - back) if teeth else 0.0)
        out.append(P(rr * math.sin(t), yy, cz + rr * math.cos(t)))
    return out


def body(k):
    global SCAL
    v = k['v']
    T = {'A': 0.35, 'D': 0.75}.get(v, 0.5)
    SCAL = 0.0
    out = [K.loft('shell_lo', 'body', 'sh', [fan(0.2, 5.4), fan(1.4, 6.6), fan(2.4, 7.0), fan(3.2, 7.1), fan(3.7, 7.0, T, 0)])]
    out.append(K.loft('rim_lo', 'body', 'ed', [fan(2.2, 7.25), fan(2.7, 7.3)]))
    out.append(K.blob('mantle', 'body', 'ml', P(0, 3.4, -0.6), [6.0, 0.9, 5.8], 10, 3))
    out.append(K.blob('hinge_lo', 'body', 'sh', P(0, 3.5, 4.4), [2.6, 1.6, 1.7], 7, 3))
    return out


def lid(k):
    global SCAL
    v = k['v']
    T = {'A': 0.35, 'D': 0.75}.get(v, 0.5)
    H = {'A': 1.0, 'D': 0.7}.get(v, 1.2)
    SCAL = 0.0
    out = [K.loft('shell_up', 'lid', 'sh', [fan(3.75, 7.0, T, 1), fan(4.3, 7.0), fan(5.0 * 1.0 + 0.2 * H, 6.2), fan(5.6 + 0.4 * H, 5.0), fan(6.3 + 0.7 * H, 3.4), fan(6.8 + 0.9 * H, 1.4)])]
    out.append(K.loft('tier1', 'lid', 'ed', [fan(4.4, 7.1), fan(4.8, 6.9)]))
    out.append(K.loft('tier2', 'lid', 'sh', [fan(5.1 + 0.3 * H, 6.1), fan(5.5 + 0.35 * H, 5.6)]))
    out.append(K.blob('hinge_up', 'lid', 'sh', P(0, 3.8, 4.6), [2.3, 1.5, 1.6], 7, 3))
    out.append(K.blob('umbo', 'lid', 'sh', P(0, 6.4 + 0.8 * H, 2.4), [1.8, 0.8, 1.7], 9, 4))
    if v == 'D':  # 帆立の放射の肋（殻の頂から前の縁へ 9 本）と蝶番の両の耳
        rings = [(4.3, 7.0), (5.0 + 0.2 * H, 6.2), (5.6 + 0.4 * H, 5.0), (6.3 + 0.7 * H, 3.4)]
        for j in range(9):
            t = math.pi + math.radians(-112 + 28 * j)
            pts = [ring_pt(y + 0.12, r * f, t) for (y, r), f in zip(rings, (0.96, 0.99, 1.0, 1.0))]
            out.append(K.tube('rib%d' % j, 'lid', 'ed' if j % 2 == 0 else 'sh', pts, [0.62, 0.55, 0.45, 0.3], 4))
        for sx in (-1, 1):
            out.append(K.loft('ear%s' % ('l' if sx < 0 else 'r'), 'lid', 'sh', [[P(sx * 1.2, 4.0, 4.0), P(sx * 4.2, 4.2, 3.6), P(sx * 4.6, 4.2, 5.8), P(sx * 1.2, 4.0, 6.2)],
                                                                           [P(sx * 1.2, 5.0, 4.2), P(sx * 3.8, 4.7, 3.9), P(sx * 4.2, 4.7, 5.6), P(sx * 1.2, 5.0, 6.0)]]))
    barn = [(-2.6, 6.0, 0.8, 0.8), (2.0, 6.2, -1.4, 0.65), (3.6, 5.2, 2.6, 0.55)]
    if v == 'C':
        barn += [(-4.2, 5.0, -2.4, 0.6), (0.4, 6.9, -0.4, 0.5)]
    for j, (x, y, z, r) in enumerate(barn):
        c = P(x, y + (0.4 * H if v != 'A' else 0.0), z)
        out.append(K.tube('barn%d' % j, 'lid', 'bc', [c + P(0, -r * 0.8, 0), c + P(0, r * 0.6, 0)], [r, r * 0.7], 6))
    weeds = [(-5.6, 4.6, 2.4, -1), (5.2, 4.8, -2.8, 1)]
    if v == 'C':
        weeds += [(-3.0, 5.6, -4.6, -1)]
    for j, (x, y, z, s) in enumerate(weeds):
        b = P(x, y, z)
        out.append(K.tube('weed%d' % j, 'lid', 'sw', [b + P(-s * 0.6, 0.6, 0), b + P(s * 0.8, -0.6, 0.2), b + P(s * 1.2, -2.0, 0.6), b + P(s * 0.9, -3.0, 0.4)],
                          [0.6, 0.55, 0.45, 0.0], 4, flat=0.25, up=UZ, tip1=True))
    return out


def pearl(k):
    v = k['v']
    R = 1.0 if v == 'A' else 1.2
    pv = PIV['pearl']
    return [K.blob('cushion', 'pearl', 'ml', P(0, 3.6, -5.3), [1.8, 0.6, 1.2], 7, 3),
            K.blob('pearl', 'pearl', 'gl', P(0, 4.0 + 0.2 * R, -5.4), [R, R, R], 8, 4)]


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return body(k) + lid(k) + pearl(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 潮だまり貝（ラフ）', 'B': 'B 上の殻の段と歯・真珠を大きく', 'C': 'C B に藤壺と海藻を増やす', 'D': 'D 帆立: 放射の肋 9 本・波打つ縁・大きな歯・蝶番の耳・低い上の殻'}


def sil_sheet(out):
    views = [('前', 0, 12), ('横', 90, 8), ('斜め上', -35, 35)]
    W, H = 300, 220
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('CD'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 17.0, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/tidepool_clam_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='tidepool_clam')
        print('parts', len(F), 'tris', tri_count(F))
