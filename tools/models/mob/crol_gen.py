# -*- coding: utf-8 -*-
"""燠虫 cinder_roller のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/crol_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/crol_gen.py bb <案> <出力.bbmodel>
モチーフ（cinder_roller_final.py）: 余燼の土地の大きな団子虫。ふだんは歩き、人を見ると丸まってまっすぐ転がって来る。
壁にぶつかると目を回して開き、腹が光る。9 節の低く幅の広い殻。各節は丸い天板で、後ろの縁を少し持ち上げて瓦のように重ねる。
頭（seg8）は +Z、尾（seg0）は -Z（root が Y 180°）。左は +X（leg*_l）。骨は今の geo のまま。
光る所は腹の帯（熾の橙）だけ（開いて腹を見せたときに見える）。天板の後ろの自由な縁は錆の赤の線（絵）。
材質: sh 玄武岩の殻（腹は絵で光る）/ mb 節の間の暗い膜 / dk 脚と触角 / rs 錆の瘤と縁。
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
SKEL = json.loads((ROOT / 'tools/sources/cinder_roller_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 2.4, 0.5)
PICK_V = 'D'
STAGE = 0

SCALE = [0.62, 0.8, 0.9, 1.0, 1.0, 1.0, 0.9, 0.8, 0.66]


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def _flat_bottom(y0):
    def fn(p, d):
        q = p.copy()
        if q[1] < y0:
            q[1] = y0
        return q
    return fn


def shell(k):
    v = k['v']
    out = []
    wide = 1.0 if v != 'C' else 1.12
    for i in range(9):
        s = SCALE[i]
        z = PIV['seg%d' % i][2]
        c = P(0, 1.0, z + 0.2)
        hh = 4.0 if v == 'D' else 3.3  # D は高い丸屋根（丸まると玉になる団子虫らしく）
        r = [4.4 * s * wide, hh * (0.55 + 0.45 * s), 1.75 if v != 'D' else 1.85]
        out.append(K.blob('plate%d' % i, 'seg%d' % i, 'sh', c, r, 10 if v != 'D' else 9, 5 if v != 'D' else 4, fn=_flat_bottom(0.55), rot=K.rot_m(14 if v == 'D' else 9, 0, 0)))
        if i < 8:
            mz = PIV['mem%d' % i][2]
            mh = 2.9 if v == 'D' else 2.2
            out.append(K.blob('memb%d' % i, 'mem%d' % i, 'mb', P(0, 1.3, mz), [3.6 * s * wide, mh * (0.55 + 0.45 * s), 0.9], 8 if v != 'D' else 6, 4 if v != 'D' else 3, fn=_flat_bottom(0.6)))
        if v == 'B' and 1 <= i <= 7:  # 背の筋の錆の瘤と、脇の下へ反る縁の爪
            top = 1.0 + 3.3 * (0.55 + 0.45 * s)
            out.append(K.blob('knob%d' % i, 'seg%d' % i, 'rs', P(0, top - 0.15, z - 0.4), [0.55, 0.45, 0.6], 5, 3))
            for sd in (-1, 1):
                b = P(sd * 3.9 * s, 1.3, z - 0.3)
                out.append(K.tube('spur%d%s' % (i, 'l' if sd > 0 else 'r'), 'seg%d' % i, 'sh', [b, b + P(sd * 1.1, -0.9, -0.7)], [0.5, 0.0], 4, tip1=True))
        if v == 'D' and 1 <= i <= 7:  # 左右に並ぶ錆の鋲 2 つと、脇の下へ反る縁の爪
            top = 1.0 + hh * (0.55 + 0.45 * s)
            for sd in (-1, 1):
                out.append(K.blob('stud%d%s' % (i, 'l' if sd > 0 else 'r'), 'seg%d' % i, 'rs', P(sd * 1.6 * s, top - 0.55, z - 0.3), [0.45, 0.35, 0.45], 5, 2))
                b = P(sd * 3.9 * s, 1.3, z - 0.3)
                out.append(K.tube('spur%d%s' % (i, 'l' if sd > 0 else 'r'), 'seg%d' % i, 'sh', [b, b + P(sd * 1.2, -0.9, -0.8)], [0.55, 0.0], 4, tip1=True))
        if v == 'C':  # 背の竜骨の板
            top = 1.0 + 3.3 * (0.55 + 0.45 * s)
            out.append(K.tube('keel%d' % i, 'seg%d' % i, 'sh', [P(0, top - 0.4, z + 0.9), P(0, top + 0.35, z - 0.9)], [0.55, 0.45], 4, flat=0.4, up=(1, 0, 0)))
    return out


def head(k):
    out = []
    z = PIV['seg8'][2]
    out.append(K.blob('brow', 'seg8', 'sh', P(0, 1.5, z + 1.4), [2.4, 1.3, 1.0], 8, 4, fn=_flat_bottom(0.55)))
    for sd, bone in ((1, 'antenna_l'), (-1, 'antenna_r')):
        a = PIV[bone]
        out.append(K.tube('ant_' + bone[-1], bone, 'dk', [a + P(-sd * 0.4, -0.3, -0.6), a + P(sd * 1.4, 0.7, 1.4), a + P(sd * 3.0, 0.2, 3.4)], [0.32, 0.26, 0.14], 4))
        out.append(K.blob('eye_' + bone[-1], 'seg8', 'dk', P(sd * 1.55, 1.25, z + 1.6), [0.35, 0.3, 0.3], 4, 2))
    t = PIV['uropods']
    for sd in (1, -1):
        out.append(K.tube('uro%d' % (sd > 0), 'uropods', 'dk', [t + P(sd * 0.8, -0.2, -0.2), t + P(sd * 1.6, -0.3, -2.2), t + P(sd * 2.0, -0.4, -3.6)], [0.42, 0.34, 0.0], 4, tip1=True))
    return out


def legs(k):
    out = []
    for i in range(1, 8):
        s = SCALE[i]
        for side, sd in (('l', 1), ('r', -1)):
            bone = 'leg%d_%s' % (i, side)
            a = PIV[bone]
            kn = P(sd * 3.6 * s, 1.0, a[2] + 0.2)
            f = P(sd * (3.9 * s + 0.6), 0.05, a[2] - 0.2)
            out.append(K.tube(bone + '_a', bone, 'dk', [a + P(-sd * 0.6, -0.4, 0), kn], [0.36, 0.3], 4))
            out.append(K.tube(bone + '_b', bone, 'dk', [kn, f], [0.3, 0.14], 4))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return shell(k) + head(k) + legs(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 丸い瓦の 9 節（ラフ）', 'B': 'B 背の錆の瘤と脇へ反る縁の爪', 'C': 'C 幅の広い殻と背の竜骨', 'D': 'D 高い丸屋根の節・継ぎ目の熾・左右の錆の鋲'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', -35, 25)]
    W, H = 300, 200
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('BD'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw + 180, pit, (W, H), 11.0, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/cinder_roller_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='cinder_roller')
        print('parts', len(F), 'tris', tri_count(F))
