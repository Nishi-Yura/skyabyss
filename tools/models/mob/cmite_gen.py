# -*- coding: utf-8 -*-
"""熾り蟲 cinder_mite のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/cmite_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/cmite_gen.py bb <案> <出力.bbmodel>
モチーフ（cinder_mite_final.py）: 四章の灰の土地の小さな群れの虫。いちばん熱いもの（温石・人）へ寄り、触れて焼く。
小さな胸と頭・白い大あご 2 本の上に、後ろへ持ち上げた大きな丸い炭の腹（骨 tail。胴より大きい）。6 本の細い脚は膝を高く上げて外へ開く
（前は前へ・後ろは後ろへ）。燠虫（cinder_roller）の長い団子虫とは、小さな胸 + 大きな丸い腹の「壺」の影で見分ける。
光る所は腹の炭の割れ目（熾の橙と芯の黄）だけ。前は -Z、左（leg_l*）は -X。骨は今の geo のまま。
材質: sb 煤の黒（節と縁の錆は絵）/ cl 炭の腹（割れ目は絵で光る）/ wt 大あご。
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
SKEL = json.loads((ROOT / 'tools/sources/cinder_mite_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 2.4, 1.0)
PICK_V = 'D'
STAGE = 0
UX = (1, 0, 0)


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def body(k):
    v = k['v']
    out = []
    out.append(K.blob('thorax', 'body', 'sb', P(0, 1.9, -0.3), [1.4, 1.2, 2.2], 7, 4))
    # 頭と白い大あご
    c = P(0, 1.85, -3.1)
    out.append(K.blob('headb', 'head', 'sb', c, [1.1, 0.85, 1.0], 6, 3))
    out.append(K.tube('neckh', 'head', 'sb', [c + P(0, 0.1, 0.6), P(0, 2.0, -1.6)], [0.75, 0.8], 5))
    for s in (-1, 1):
        sd = 'l' if s < 0 else 'r'
        out.append(K.tube('mand_' + sd, 'head', 'wt', [c + P(s * 0.6, -0.35, -0.7), c + P(s * 0.95, -0.55, -1.7), c + P(s * 0.25, -0.65, -2.5)], [0.3, 0.24, 0.0], 4, tip1=True))
        out.append(K.blob('eye_' + sd, 'head', 'sb', c + P(s * 0.85, 0.35, -0.5), [0.28, 0.28, 0.28], 4, 2))
    # 持ち上げた大きな丸い炭の腹
    big = 1.15 if v in ('B', 'D') else 1.0
    lift = 0.8 if v in ('B', 'D') else 0.0
    t = P(0, 3.0 + lift, 3.6)
    out.append(K.tube('petiole', 'tail', 'sb', [P(0, 2.0, 0.6), P(0, 2.5 + lift * 0.5, 1.6)], [0.7, 0.8], 6))
    out.append(K.blob('abdomen', 'tail', 'cl', t, [2.9 * big, 2.4 * big, 2.9 * big], 9, 5))
    if v == 'C':  # 腹の節の輪
        for i, dz in enumerate((-1.2, 0.0, 1.2)):
            r = math.sqrt(max(0.1, 1 - (dz / 2.9) ** 2))
            out.append(K.tube('ring%d' % i, 'tail', 'sb', [t + P(0, 0, dz - 0.15), t + P(0, 0, dz + 0.15)], [2.95 * r, 2.95 * r], 9, flat=2.45 / 2.95, up=(0, 1, 0)))
    if v == 'D':  # 腹の上で剥がれかけた炭の殻 4 枚（割れ目から熾が見える）と、胸の背の小さな棘 2 本
        for i, (a, el, r) in enumerate(((0.3, 0.75, 1.3), (2.0, 0.65, 1.1), (3.6, 0.8, 1.2), (5.0, 0.55, 1.0))):
            dvec = P(math.cos(a) * math.cos(el), math.sin(el), math.sin(a) * math.cos(el))
            q = t + dvec * P(2.9 * big, 2.4 * big, 2.9 * big) * 0.97
            rx = -math.degrees(math.atan2(dvec[2], dvec[1])) * 0.6
            rz = math.degrees(math.atan2(dvec[0], dvec[1])) * 0.6
            out.append(K.blob('flake%d' % i, 'tail', 'cl', q, [r, 0.38, r * 0.85], 5, 2, rot=K.rot_m(rx + 10, a * 20, rz)))
        for s in (-1, 1):
            out.append(K.tube('tspike_' + ('l' if s < 0 else 'r'), 'body', 'sb', [P(s * 0.5, 2.8, -0.6), P(s * 0.9, 3.9, 0.2)], [0.3, 0.0], 4, tip1=True))
    if v == 'B':  # 腹の口の縁の棘（壺の口）
        for i in range(5):
            a = i * 2 * math.pi / 5
            b = t + P(math.cos(a) * 1.4, 2.0 * big, math.sin(a) * 1.4 + 0.6)
            out.append(K.tube('rim%d' % i, 'tail', 'sb', [b - P(0, 0.6, 0), b + P(math.cos(a) * 0.4, 0.9, math.sin(a) * 0.4)], [0.35, 0.0], 4, tip1=True))
    return out


def legs(k):
    v = k['v']
    out = []
    spec = {1: (P(1.2, 1.6, -1.2), P(3.0, 3.6, -2.4), P(4.0, 0.25, -3.9)),
            2: (P(1.3, 1.5, -0.2), P(3.6, 3.7, 0.4), P(4.9, 0.25, 1.4)),
            3: (P(1.2, 1.5, 0.6), P(3.0, 3.6, 3.0), P(4.0, 0.25, 6.1))}
    for side in ('l', 'r'):
        s = -1 if side == 'l' else 1
        for i in (1, 2, 3):
            a, kn, f = (q * P(s, 1, 1) for q in spec[i])
            if v == 'C' and i == 1:
                kn = kn + P(0, 0.4, -0.6)
                f = f + P(0, 0, -1.0)
            bone = 'leg_%s%d' % (side, i)
            pv = PIV[bone]
            out.append(K.tube(bone + '_fem', bone, 'sb', [P(s * 0.5, 2.3, pv[2] + 2.0), pv, kn], [0.9, 0.5, 0.28], 5))
            out.append(K.tube(bone + '_tib', bone, 'sb', [kn, f], [0.27, 0.12], 5))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return body(k) + legs(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 丸い炭の腹（ラフ）', 'B': 'B 高く持ち上げた大きな壺の腹と口の棘', 'C': 'C 節の輪の腹・長い前脚', 'D': 'D 壺の腹に剥がれかけた炭の殻・継ぎ目の熾・胸の棘'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', -35, 25)]
    W, H = 260, 220
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('BD'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 18.0, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/cinder_mite_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='cinder_mite')
        print('parts', len(F), 'tris', tri_count(F))
