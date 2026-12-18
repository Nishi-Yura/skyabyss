# -*- coding: utf-8 -*-
"""光の群れ light_swarm のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/lswm_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/lswm_gen.py bb <案> <出力.bbmodel>
モチーフ（light_swarm_final.py）: 満月の野の敵。欠けた光の結晶が群れて一つの体になったもの。宙に浮き、突っ込み、散って漂う。前は -Z、左は -X。
前を向く銀の欠けた輪（三日月。右上が欠ける）の中に浮く星の目・まわりを 3 重の石英の結晶が囲む彗星の形
（前の輪は短く外へ、中の輪は後ろへ流れ、尾の輪は長い結晶の束。尾ほど長い）。輪の骨は Z の軸で回るので、結晶は軸のまわりに置く。
芯の骨に Z の軸の銀の芯棒、輪の骨はその中に細い軸受け（見えない）を持ち、回っても芯から離れない。結晶は群れとして宙に浮く。
材質: qz 白い石英 / sv 銀 / gl 星の目（淡い金、光る）。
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
SKEL = json.loads((ROOT / 'tools/sources/light_swarm_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 21, 4)
PICK_V = 'C'
STAGE = 0
AX = (0.0, 21.0)


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def polar(r, a, z):
    t = math.radians(a)
    return P(AX[0] + r * math.cos(t), AX[1] + r * math.sin(t), z)


def crystal(name, bone, base, tip, r, n=5):
    mid = base + (tip - base) * 0.62
    return K.tube(name, bone, 'qz', [base, mid, tip], [r * 0.7, r, 0.0], n, tip1=True)


def core(k):
    v = k['v']
    out = []
    out.append(K.tube('axle', 'core', 'sv', [P(AX[0], AX[1], -0.6), P(AX[0], AX[1], 4.0), P(AX[0], AX[1], 9.0)], [0.75, 0.7, 0.6], 6))
    # 欠けた輪（右上の 20°〜85° が欠ける三日月）
    th = 1.15 if v == 'B' else 0.85
    arc = [polar(5.4 - 0.9 * abs(math.sin(math.radians((a - 232.5) / 2))), a, -1.0) for a in np.linspace(85, 380, 15)]
    out.append(K.tube('crescent', 'core', 'sv', arc, [0.0] + [th] * 13 + [0.0], 6, tip1=True))
    if v == 'B':  # 欠け口の折れた歯
        for i, a in enumerate((92, 372)):
            b = polar(5.2, a, -1.0)
            out.append(K.tube('chip%d' % i, 'core', 'sv', [b, polar(6.6, a + (8 if i == 0 else -8), -1.0)], [0.6, 0.0], 4, tip1=True))
    for a in (175, 265, 355):  # 輪と芯をつなぐ細い桟
        out.append(K.tube('spoke%d' % a, 'core', 'sv', [polar(1.0, a, -1.2), polar(4.7, a, -1.0)], [0.32, 0.3], 4))
    # 星の目（四つの角の星）
    out.append(K.blob('star', 'core', 'gl', P(AX[0], AX[1], -1.6), [1.4, 1.4, 0.9], 8, 4))
    for a in (90, 180, 270, 0):
        out.append(K.tube('ray%d' % a, 'core', 'gl', [polar(0.9, a, -1.6), polar(3.0, a, -1.6)], [0.55, 0.0], 4, tip1=True, flat=0.4, up=(0, 0, 1)))
    return out


def rings(k):
    v = k['v']
    out = []
    for bone, z0, z1 in (('ring_f', -2.3, -0.95), ('ring_m', 1.0, 3.0), ('ring_t', 5.6, 8.6)):
        out.append(K.tube(bone + '_hub', bone, 'sv', [P(AX[0], AX[1], z) for z in np.linspace(z0, z1, 5)], [0.25] * 5, 5))
    # 前の輪: 短い結晶が外へ
    for i, a in enumerate((30, 100, 150, 210, 300)):
        rc = 5.4 - 0.9 * abs(math.sin(math.radians((a - 232.5) / 2)))
        base = polar(6.4, a, -2.0) if 20 < a < 85 else polar(rc + 0.3, a, -1.3)
        out.append(crystal('fc%d' % i, 'ring_f', base, polar(8.8 - (i % 2) * 0.8, a + 6, -2.6), 0.75))
    # 中の輪: 後ろへ流れる結晶
    for i, a in enumerate((10, 70, 130, 190, 250, 320)):
        out.append(crystal('mc%d' % i, 'ring_m', polar(5.6, a, 1.0), polar(7.2, a + 14, 6.4 + (i % 3) * 0.8), 0.8))
    # 尾の輪: 長い結晶の束（左へ流れる）
    ln = 1.35 if v == 'C' else 1.0
    tail = [(150, 2.2, 1.0, 1.0), (190, 2.6, 0.9, 1.1), (230, 2.0, 0.95, 0.9), (120, 1.6, 0.8, 0.8), (200, 1.2, 1.1, 1.2), (260, 1.8, 0.7, 0.85)]
    for i, (a, r0, rad, l) in enumerate(tail):
        b = polar(r0, a, 5.8)
        t = polar(r0 + 3.2 * l * ln, a + 8, 5.8 + 6.4 * l * ln)
        out.append(crystal('tc%d' % i, 'ring_t', b, t, rad))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return core(k) + rings(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 欠けた輪と 3 重の結晶（ラフ）', 'B': 'B 太い輪と欠け口の歯', 'C': 'C 長い尾の束'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', -35, 20)]
    W, H = 300, 240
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
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/light_swarm_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='light_swarm')
        print('parts', len(F), 'tris', tri_count(F))
