# -*- coding: utf-8 -*-
"""灰の渦 ash_whirl のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/awhl_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/awhl_gen.py bb <案> <出力.bbmodel>
モチーフ（ash_whirl_final.py）: 灰の荒野の夜の敵。宙に浮く割れた素焼きの壺（灰の壺の精）から灰の渦が立つ。近づくと回り、灰を吹き上げる。
骨: spin（渦の柱）> ring0（壺・下）/ core（壺の口の熾）/ ring1（中の帯）/ ring2（上の広い帯）/ mask（上の前の素焼きの面）。前は -Z。
形: 下ぶくれの八角の壺（口が欠ける）→ 口から上へ広がりながらねじれる灰の柱 → 上で大きく開く渦。逆さの円錐の影。
渦の帯は柱の中から外へ巻き出す腕にする（骨が回っても柱から離れない）。面も灰の筋で柱につなぐ。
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
SKEL = json.loads((ROOT / 'tools/sources/ash_whirl_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 14, 0)
PICK_V = 'A'
STAGE = 0


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


def arm(name, bone, y0, y1, r0, r1, a0, turns, w0, w1, n=14, mat='as'):
    """柱の中（半径 r0）から外（r1）へ巻き出す灰の帯。帯は平たい（上下に薄い）。"""
    pts, rr = [], []
    for i in range(n + 1):
        t = i / n
        a = a0 + t * turns * 2 * math.pi
        r = r0 + (r1 - r0) * (t ** 0.8)
        pts.append(P(math.cos(a) * r, y0 + (y1 - y0) * t, math.sin(a) * r))
        rr.append(w0 + (w1 - w0) * t)
    rr[-1] = 0.0
    return K.tube(name, bone, mat, pts, rr, 5, flat=0.32, up=(0, 1, 0), tip1=True)


def build(v=None, st=None):
    v = v or PICK_V
    out = []
    # 壺（八角・下ぶくれ・口の縁）
    out.append(K.tube('pot', 'ring0', 'tc', [P(0, 0.8, 0), P(0, 2.6, 0), P(0, 6.2, 0), P(0, 9.6, 0), P(0, 11.4, 0)], [2.2, 4.0, 4.3, 3.0, 2.0], 8, phase=math.pi / 8))
    out.append(K.tube('lip', 'ring0', 'tc', [P(0, 11.2, 0), P(0, 12.4, 0)], [2.6, 2.4], 8, phase=math.pi / 8))
    out.append(K.tube('mouth', 'ring0', 'dk', [P(0, 12.2, 0), P(0, 12.5, 0)], [1.8, 1.8], 8, phase=math.pi / 8))
    out.append(K.tube('chip', 'ring0', 'tc', [P(2.2, 13.4, -1.2), P(2.6, 14.4, -1.6)], [0.6, 0.4], 4, phase=0.3))  # 欠けて浮く口の破片
    out.append(K.blob('ember', 'core', 'gl', P(0, 12.3, 0), [1.6, 1.0, 1.6], 6, 3))
    # 渦の柱（ねじれて広がる）
    out.append(K.tube('column', 'spin', 'as', [P(0, 10.5, 0), P(0, 14, 0), P(0, 18, 0), P(0, 22, 0), P(0, 25, 0)], [0.9, 2.0, 2.8, 3.6, 3.0], 6, twist=0.35))
    if v == 'A':  # 巻き出す腕: 中 2 本、上 3 本
        for i in range(2):
            out.append(arm('band1_%d' % i, 'ring1', 13.6, 18.6, 1.0, 6.0, i * math.pi, 0.7, 1.2, 0.9))
        for i in range(3):
            out.append(arm('band2_%d' % i, 'ring2', 18.6, 27.5, 1.4, 10.0, i * 2 * math.pi / 3 + 0.4, 0.8, 1.8, 1.3, n=18))
    elif v == 'B':  # 平たい輪の板（間を柱が通る）
        for nm, bone, y, r in (('band1', 'ring1', 16.0, 4.4), ('band2', 'ring2', 23.0, 7.0)):
            out.append(K.tube(nm, bone, 'as', [P(0, y - 0.4, 0), P(0, y + 0.4, 0)], [r, r * 0.95], 10, phase=0.2))
    else:  # 太い腕が 2 本ずつ
        for i in range(2):
            out.append(arm('band1_%d' % i, 'ring1', 13.5, 18.5, 1.0, 5.0, i * math.pi + 0.8, 0.5, 1.6, 1.2))
            out.append(arm('band2_%d' % i, 'ring2', 19.0, 27.0, 1.4, 8.0, i * math.pi + 2.0, 0.5, 2.2, 1.6))
    # 素焼きの面（上の前）と、柱へつなぐ灰の筋
    m = P(0, 24.2, -8.6)
    out.append(K.tube('mask', 'mask', 'tc', [m + P(0, 0, 0.6), m + P(0, 0, -0.6)], [2.7, 2.5], 7, phase=math.pi / 7, flat=1.15, up=(1, 0, 0)))
    for s in (-1, 1):
        out.append(K.blob('eye%d' % (s > 0), 'mask', 'dk', m + P(s * 1.0, 0.7, -0.75), [0.55, 0.45, 0.3], 5, 3))
    out.append(K.blob('mouth_hole', 'mask', 'dk', m + P(0, -1.1, -0.75), [0.9, 0.35, 0.3], 5, 3))
    out.append(K.tube('mask_strand', 'mask', 'as', [m + P(0, 0.2, 0.8), P(0, 24.0, -4.6), P(0, 23.6, -0.6)], [1.0, 0.9, 0.8], 5))
    return out


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 柱から巻き出す腕（中 2・上 3）', 'B': 'B 平たい輪の板 2 枚', 'C': 'C 太い腕 2 本ずつ'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', -35, 25)]
    W, H = 300, 300
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('ABC'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 8.0, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/ash_whirl_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='ash_whirl')
        print('parts', len(F), 'tris', tri_count(F))
