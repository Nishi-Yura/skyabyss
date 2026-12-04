# -*- coding: utf-8 -*-
"""逆さ歩き ceiling_walker のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/cwalk_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/cwalk_gen.py bb <案> <出力.bbmodel>
モチーフ（ceiling_walker_final.py）: 深淵だけの者（逆さの人）。天井を逆さに歩き、見られている間は止まり、目を離すと落ちてくる。
骨の並び: 頭が下（y 1〜7）、脚が上（y 18〜29）、腕の付け根は上の腰（y 21）。この並びのまま「逆さの人」にする:
上へ伸びる細い脚と長い素足・腰の骨盤から上へ逆に垂れる裂けた布・肋の浮いた細い胴・細い首の下に逆さの頭（顔も逆さ。口が上）・
腰の左右から肘を外へ張って床まで届く長い腕と、床につく大きな白い手（長い爪）。遠目に蜘蛛のような影。
光る所は両手の甲の目だけ（見る者を見返す赤い目）。前は -Z、arm_l は +X 側。骨は今の geo のまま（root > body > head / arm_l / arm_r、root > leg_l / leg_r）。
材質: sk 死んだ青灰の肌 / bn 手足の骨の白 / cw 爪 / cl 濃い藍の布 / dk 口と眼窩 / wt 歯 / gl 手の甲の目。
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
SKEL = json.loads((ROOT / 'tools/sources/ceiling_walker_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 14, 0)
PICK_V = 'B'
STAGE = 0
UX = (1, 0, 0)
UZ = (0, 0, 1)


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


def torso(k):
    v = k['v']
    out = []
    out.append(K.tube('pelvis', 'body', 'sk', [P(-4.0, 20.8, 0.0), P(0, 21.4, 0.2), P(4.0, 20.8, 0.0)], [1.4, 1.8, 1.4], 6, flat=0.7, up=(0, 1, 0)))
    out.append(K.tube('waist', 'body', 'sk', [P(0, 20.0, 0.2), P(0, 17.6, 0.0), P(0, 15.2, -0.1)], [2.4, 1.7, 2.1], 7, flat=0.7, up=UX))
    out.append(K.blob('chest', 'body', 'sk', P(0, 12.0, -0.2), [2.8, 3.5, 1.9], 8, 4))
    out.append(K.tube('spine', 'body', 'bn', [P(0, 8.6, 1.7), P(0, 14.0, 2.0), P(0, 20.6, 1.6)], [0.55, 0.6, 0.55], 5))
    out.append(K.tube('neck', 'body', 'sk', [P(0, 9.4, 0.0), P(0, 7.0, -0.2)], [1.1, 0.95], 6))
    # 腰から上へ逆に垂れる裂けた布（前と後ろ）
    long_ = 1.0 if v != 'C' else 1.5
    for side, z in (('f', -1.9), ('b', 1.9)):
        out.append(K.tube('cloth_' + side, 'body', 'cl', [P(0, 20.4, z), P(0, 22.6, z * 1.1)], [3.6, 3.4], 4, flat=0.1, up=UX, phase=math.pi / 4))
        tongues = ((-1.8, 2.8), (0.0, 4.2), (1.8, 2.2)) if v != 'C' else ((-2.2, 3.4), (-0.8, 5.0), (0.6, 2.8), (2.0, 4.4))
        for i, (x, ln) in enumerate(tongues):
            b = P(x, 22.2, z * 1.1)
            out.append(K.tube('cloth_%s%d' % (side, i), 'body', 'cl', [b, b + P(x * 0.1, ln * long_, z * 0.15)], [1.0, 0.0], 4, flat=0.3, up=UX, tip1=True, phase=math.pi / 4))
    return out


def head(k):
    out = []
    c = P(0, 3.4, -0.4)
    out.append(K.blob('skull', 'head', 'sk', c, [2.7, 2.9, 2.7], 8, 4))
    out.append(K.tube('neckh', 'head', 'sk', [c + P(0, 2.0, 0.2), P(0, 7.6, -0.1)], [1.2, 1.0], 6))
    # 逆さの顔: 口が上（首の近く）、目が下
    out.append(K.tube('mouth', 'head', 'dk', [c + P(-1.7, 1.5, -2.3), c + P(0, 1.9, -2.6), c + P(1.7, 1.5, -2.3)], [0.5, 0.65, 0.5], 4, flat=0.5, up=(0, 1, 0)))
    for j, x in enumerate((-1.2, -0.4, 0.4, 1.2)):
        out.append(K.tube('tooth%d' % j, 'head', 'wt', [c + P(x, 2.3, -2.45), c + P(x, 1.5, -2.7)], [0.22, 0.0], 3, tip1=True))
    for s in (-1, 1):
        out.append(K.blob('sock%d' % (s > 0), 'head', 'dk', c + P(s * 1.1, -0.9, -2.3), [0.6, 0.45, 0.4], 4, 2))
    return out


def arms(k):
    v = k['v']
    out = []
    for bone in ('arm_l', 'arm_r'):
        s = 1 if bone == 'arm_l' else -1
        sd = '_l' if s > 0 else '_r'
        el = P(s * (8.4 if v != 'B' else 10.2), 12.8 if v != 'B' else 16.0, 1.6)
        wr = P(s * 5.6, 1.8, -2.2)
        out.append(K.tube('upper' + sd, bone, 'bn', [P(s * 2.2, 20.8, 0.0), P(s * 4.4, 20.6, 0.2), el], [0.95, 0.85, 0.7], 6))
        out.append(K.tube('fore' + sd, bone, 'bn', [el, (el + wr) / 2 + P(s * 0.4, 0, 0), wr], [0.72, 0.62, 0.6], 6))
        # 床につく大きな白い手と長い爪、甲の目
        out.append(K.tube('palm' + sd, bone, 'bn', [P(s * 5.4, 1.2, -0.6), P(s * 5.2, 0.8, -2.6), P(s * 5.1, 0.7, -4.2)], [1.9, 2.4, 2.2], 6, flat=0.36, up=UX))
        for j, dx in enumerate((-1.6, -0.55, 0.55, 1.6)):
            b = P(s * 5.1 + dx, 0.7, -4.0)
            t = b + P(dx * 0.4, -0.2, -2.4)
            out.append(K.tube('fing%d' % j + sd, bone, 'bn', [b, t], [0.36, 0.3], 4))
            out.append(K.tube('claw%d' % j + sd, bone, 'cw', [t, t + P(dx * 0.1, -0.45, -1.9)], [0.34, 0.0], 4, tip1=True))
        out.append(K.tube('thumb' + sd, bone, 'bn', [P(s * 5.4 - s * 1.6, 0.9, -1.8), P(s * 5.4 - s * 3.2, 0.5, -2.6)], [0.4, 0.3], 4))
        out.append(K.blob('handeye' + sd, bone, 'gl', P(s * 5.2, 1.75, -2.4), [0.85, 0.5, 1.0], 6, 3))
    return out


def legs(k):
    out = []
    for bone in ('leg_l', 'leg_r'):
        s = 1 if bone == 'leg_l' else -1
        sd = '_l' if s > 0 else '_r'
        hip = P(s * 1.8, 18.6, 0.0)
        kn = P(s * 3.6, 23.6, -1.6)
        an = P(s * 3.9, 28.0, -1.4)
        out.append(K.tube('thigh' + sd, bone, 'bn', [hip + P(-s * 0.6, -0.6, 0), kn], [0.9, 0.72], 6))
        out.append(K.tube('shin' + sd, bone, 'bn', [kn, an], [0.7, 0.55], 6))
        out.append(K.tube('foot' + sd, bone, 'bn', [an + P(0, 0.2, 1.6), an + P(0, 0.3, -1.0), an + P(0, 0.2, -3.0)], [0.75, 0.95, 0.7], 6, flat=0.45, up=UX))
        for j, dx in enumerate((-0.5, 0.0, 0.5)):
            b = an + P(dx, 0.2, -2.8)
            out.append(K.tube('toe%d' % j + sd, bone, 'bn', [b, b + P(dx * 0.3, 0.1, -1.0)], [0.26, 0.18], 4))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return torso(k) + head(k) + arms(k) + legs(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 肘を外へ張る長い腕（ラフ）', 'B': 'B 肘を高く張る蜘蛛の腕', 'C': 'C 長く裂けた布の舌'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', -35, 15)]
    W, H = 280, 300
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('ABC'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 8.4, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/ceiling_walker_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='ceiling_walker')
        print('parts', len(F), 'tris', tri_count(F))
