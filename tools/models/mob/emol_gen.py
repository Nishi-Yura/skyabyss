# -*- coding: utf-8 -*-
"""熔背の土竜 ember_mole のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/emol_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/emol_gen.py bb <案> <出力.bbmodel>
モチーフ（ember_mole_final.py）: 灰炉の土地の逃げる獣（RareBeast）。見つかると逃げ、時々潜って離れた所から出る。前は -Z、左は +X。骨は今の geo のまま。
丸く低い胴の背に、少しずつ回した玄武岩の板を 3 枚重ねた甲（板の継ぎ目から下の熔けた層が見えて光る）・細く尖った桃色の鼻・
体の横へ張り出した大きな鋤の手（掌は外向き、白い大きな爪 4 本）・小さな後ろ足・短い尾。目は小さな暗い点。
材質: fr 煤の灰黒の毛 / sh 青みの玄武岩の甲 / mg 熔けた層（光る）/ pk 灰がかった桃色（鼻・掌・足裏）/ bn 骨の白の爪 / dk 目。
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
SKEL = json.loads((ROOT / 'tools/sources/ember_mole_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 4.5, -1)
PICK_V = 'E'
STAGE = 0


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def body(k):
    v = k['v']
    out = []
    out.append(K.blob('torso', 'body', 'fr', P(0, 5.0, 0.2), [3.9, 3.1, 5.4], 9, 5))
    out.append(K.blob('magma', 'body', 'mg', P(0, 8.0, 0.2), [2.8, 0.85, 4.5], 8, 3))
    plates = [((0, 8.4, -3.5), (3.7, 1.0, 2.2), (8, 3, 0)), ((0, 9.0, 0.3), (4.4, 1.15, 2.5), (-3, -9, 0)), ((0, 8.4, 4.0), (3.4, 1.0, 1.9), (-12, 5, 0))]
    if v == 'C':
        plates = [((0, 8.3, -3.9), (3.4, 0.95, 1.7), (8, 3, 0)), ((0, 8.9, -1.0), (4.2, 1.1, 1.9), (-2, -7, 0)), ((0, 8.9, 2.0), (4.2, 1.1, 1.9), (-5, 8, 0)), ((0, 8.3, 4.6), (3.2, 0.95, 1.6), (-12, 4, 0))]
    if v in ('D', 'E'):  # 背に立つ玄武岩の六角の柱の群れ（柱状節理）。柱の間の谷から熔けた層が見える
        plates = []
        cols = [(0.0, -1.2, 3.6, 0), (1.5, -0.4, 3.0, 8), (-1.5, -0.2, 2.8, -6), (0.8, 1.4, 2.6, 4), (-0.8, 1.6, 2.4, -10),
                (2.4, 1.2, 1.8, 14), (-2.4, 1.0, 1.9, -12), (0.0, -3.2, 2.2, 0), (1.4, -2.6, 1.6, 10), (-1.4, -2.8, 1.7, -8), (0.0, 3.4, 1.6, -4), (1.6, 3.4, 1.2, 12)]
        for i, (x, z, h, tilt) in enumerate(cols):
            base = P(x, 7.4 - 0.08 * x * x, z)
            top = base + P(math.sin(math.radians(tilt)) * h, h, -0.12 * h)
            out.append(K.tube('col%d' % i, 'body', 'sh', [base, top], [0.78, 0.78], 6, phase=0.3 * i))
    for i, (c, r, rot) in enumerate(plates):
        out.append(K.blob('plate%d' % i, 'body', 'sh', P(*c), list(r), 8, 3, rot=K.rot_m(*rot)))
        if v == 'B':  # 板の後ろの縁の尖り（左右と真ん中）
            for j, x in enumerate((-r[0] * 0.6, 0.0, r[0] * 0.6)):
                b = P(c[0] + x, c[1] + r[1] * 0.4, c[2] + r[2] * 0.45)
                out.append(K.tube('spike%d%d' % (i, j), 'body', 'sh', [b, b + P(x * 0.12, 1.0 if j == 1 else 0.7, 1.0)], [0.55, 0.0], 4, tip1=True))
    out.append(K.tube('tail', 'tail', 'fr', [P(0, 4.6, 4.6), PIV['tail'], P(0, 3.6, 8.0), P(0, 3.3, 9.4)], [0.85, 0.8, 0.55, 0.0], 5, tip1=True))
    return out


def head(k):
    v = k['v']
    out = []
    out.append(K.blob('skull', 'head', 'fr', P(0, 5.0, -6.4), [2.7, 2.1, 2.5], 8, 4))
    ln = 1.0 if v != 'C' else 1.25
    out.append(K.tube('snout', 'head', 'fr', [P(0, 4.9, -7.8), P(0, 4.6, -9.6 * ln)], [1.5, 1.0], 6))
    out.append(K.tube('nose', 'head', 'pk', [P(0, 4.6, -9.4 * ln), P(0, 4.4, -11.0 * ln), P(0, 4.3, -11.9 * ln)], [1.0, 0.6, 0.0], 6, tip1=True))
    for s in (-1, 1):
        out.append(K.blob('eye%d' % (s > 0), 'head', 'dk', P(s * 1.9, 5.7, -7.9), [0.3, 0.25, 0.25], 4, 2))
    return out


def legs(k):
    v = k['v']
    out = []
    cl = 1.3 if v in ('B', 'E') else 1.0
    hand = 1.35 if v == 'E' else 1.0
    for side, s in (('l', 1), ('r', -1)):
        a = PIV['leg_f' + side]
        lo = PIV['leg_f%s_lo' % side]
        out.append(K.tube('farm_' + side, 'leg_f' + side, 'fr', [a + P(-s * 1.2, 0.4, 0.3), a, lo + P(-s * 0.2, 0.2, 0)], [1.3, 1.25, 1.0], 6))
        pc = P(s * 4.6, 1.6, -7.2)
        out.append(K.tube('wrist_' + side, 'leg_f%s_lo' % side, 'fr', [lo + P(-s * 0.3, 0.3, 0.2), lo, pc + P(-s * 0.3, 0, 0.6)], [1.0, 1.05, 1.0], 6))
        out.append(K.blob('palm_' + side, 'leg_f%s_lo' % side, 'pk', pc, [0.85, 2.1 * hand, 2.2 * hand], 7, 4))
        for i, y in enumerate((2.9, 2.0, 1.1, 0.2)):
            b = P(s * 4.7, y, -8.6)
            out.append(K.tube('claw_%s%d' % (side, i), 'leg_f%s_lo' % side, 'bn', [b, b + P(s * 0.4, -0.2, -2.0 * cl), b + P(s * 0.5, -0.7, -2.9 * cl)], [0.42, 0.3, 0.0], 4, tip1=True))
        a = PIV['leg_b' + side]
        lo = PIV['leg_b%s_lo' % side]
        out.append(K.tube('thigh_' + side, 'leg_b' + side, 'fr', [a + P(-s * 0.8, 0.6, 0), a, lo + P(0, 0.2, 0)], [1.1, 1.0, 0.75], 5))
        out.append(K.blob('foot_' + side, 'leg_b%s_lo' % side, 'pk', P(s * 2.4, 0.5, 3.2), [0.9, 0.5, 1.5], 5, 3))
        out.append(K.tube('ankle_' + side, 'leg_b%s_lo' % side, 'fr', [lo + P(0, 0.3, 0), P(s * 2.4, 0.7, 3.4)], [0.7, 0.6], 5))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return body(k) + head(k) + legs(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'D': 'D 背に玄武岩の柱の群れ', 'E': 'E D + 大きな鋤の手', 'B': 'B 板 3 枚と尖り（前）'}


def sil_sheet(out):
    views = [('前', 0, 10), ('横', 90, 5), ('斜め', -35, 25)]
    W, H = 300, 220
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('DEB'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 12.0, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/ember_mole_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='ember_mole')
        print('parts', len(F), 'tris', tri_count(F))
