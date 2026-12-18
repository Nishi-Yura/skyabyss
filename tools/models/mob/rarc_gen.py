# -*- coding: utf-8 -*-
"""骨棘の射手 rib_archer のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/rarc_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/rarc_gen.py bb <案> <出力.bbmodel>
モチーフ（rib_archer_final.py）: 岩鯨の地上の敵。肋骨の弓で骨の棘を放ち、当たると動きが鈍る。前は +Z、左（arm_l・弓）は +X。
骸の兵とは別の生き物: 頭は獣の長い頭骨（鼻づらが前へ、後ろへ反る骨の棘 2 本）、胴は開いた肋骨の籠（中は暗い）、背骨から後ろへ骨の棘。肩と腰に苔。
弓は左手の受け口（骨 socket_off）。大きな肋骨を一本そのまま弓にした形（上下の腕は y に沿い、前 +Z へ膨らむ。弦は後ろ）。
関節: 支点に玉、親の側にも受けの玉を置き、同じ骨の中で管と玉を重ねない（重なると内外が打ち消される）。
材質: bn 黄ばんだ象牙 / dk 籠の中の暗さ / ms 青緑の苔 / sn 弦と握りの筋 / gl 眼窩の光（絵）。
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
SKEL = json.loads((ROOT / 'tools/sources/rib_archer_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 13, 0)
PICK_V = 'B'
STAGE = 0
UX = (1, 0, 0)


# 敵の武器（受け口の骨の形）は体と別のメッシュにする（lordmesh install → install_lowpoly.py --split。LowPolyGeoRenderer の OwnWeaponLayer が描く）
SPLIT = ('socket_off',)


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}
SK = P(0, 25.6, 0.4)  # 頭骨の中心


def spine(k):
    v = k['v']
    out = []
    out.append(K.blob('pelvis', 'spine', 'bn', P(0, 11.6, -0.1), [2.4, 1.2, 1.6], 8, 4))
    out.append(K.tube('column', 'spine', 'bn', [P(0, 12.7, -0.7), P(0, 16.0, -1.2), P(0, 20.0, -1.1), P(0, 22.9, -0.6)], [0.7, 0.65, 0.65, 0.6], 6))
    out.append(K.blob('atlas', 'spine', 'bn', PIV['skull'], [0.95, 0.95, 0.95], 6, 3))
    # 開いた肋骨の籠（前は開く）と中の暗さ
    nr = 4
    for j in range(nr):
        y = 21.0 - 1.4 * j
        w = 2.5 - 0.15 * j
        for s in (1, -1):
            out.append(K.tube('rib%d_%s' % (j, 'l' if s > 0 else 'r'), 'spine', 'bn',
                              [P(s * 0.5, y, -1.3), P(s * w, y - 0.4, -0.2), P(s * (w - 0.3), y - 0.9, 1.4), P(s * 0.8, y - 1.3, 1.9)], [0.34, 0.32, 0.3, 0.2], 4))
    out.append(K.blob('void', 'spine', 'dk', P(0, 18.6, 0.0), [1.7, 2.6, 1.3], 7, 4))
    # 肩の帯と受けの玉
    for s in (1, -1):
        sd = 'l' if s > 0 else 'r'
        out.append(K.tube('clav_' + sd, 'spine', 'bn', [P(s * 0.5, 21.8, -0.8), P(s * 1.8, 21.5, -0.2)], [0.42, 0.42], 5))
        out.append(K.blob('acrom_' + sd, 'spine', 'bn', PIV['arm_' + sd] + P(0, 0.1, 0), [1.0, 1.0, 1.0], 6, 3))
        out.append(K.blob('moss_sh_' + sd, 'spine', 'ms', PIV['arm_' + sd] + P(-s * 0.4, 1.1, -0.6), [1.3, 0.55, 1.1], 6, 3))
        out.append(K.blob('moss_hip_' + sd, 'spine', 'ms', P(s * 1.7, 12.4, -0.9), [1.0, 0.5, 0.9], 6, 3))
    # 背の骨の棘（後ろ -Z へ）
    S = 1.0 if v == 'A' else 1.35
    ys = (13.6, 15.6, 17.6, 19.6, 21.4) if v != 'A' else (14.6, 17.4, 20.2)
    for j, y in enumerate(ys):
        L = (1.8 + 0.5 * math.sin(j * 1.3 + 0.4) + 0.6) * S
        z0 = -1.2 if y < 21 else -0.8
        out.append(K.tube('bspike%d' % j, 'spine', 'bn', [P(0, y - 0.3, z0 + 0.2), P(0, y + 0.6 * L, z0 - L)], [0.38, 0.0], 4, tip1=True))
    return out


def skull(k):
    v = k['v']
    pv = PIV['skull']
    out = [K.blob('nknob', 'skull', 'bn', pv, [0.6, 0.6, 0.6], 6, 3)]
    out.append(K.tube('neck', 'skull', 'bn', [pv + P(0, 0.2, -0.2), SK + P(0, -0.6, -0.6)], [0.55, 0.6], 5))
    out.append(K.blob('cranium', 'skull', 'bn', SK, [1.6, 1.4, 1.8], 8, 4))
    L = 1.0 if v == 'A' else 1.25
    out.append(K.tube('snout', 'skull', 'bn', [SK + P(0, -0.2, 1.2), SK + P(0, -0.5, 3.0 * L), SK + P(0, -0.9, 4.8 * L)], [1.1, 0.85, 0.55], 6, flat=0.8, up=UX))
    out.append(K.tube('jaw', 'skull', 'bn', [SK + P(0, -1.3, 0.6), SK + P(0, -1.6, 2.8 * L), SK + P(0, -1.6, 4.4 * L)], [0.65, 0.5, 0.3], 5, flat=0.6, up=(0, 1, 0)))
    for j in range(3):  # 牙
        z = (1.8 + 1.0 * j) * L
        for s in (1, -1):
            out.append(K.tube('tooth%d_%s' % (j, 'l' if s > 0 else 'r'), 'skull', 'bn', [SK + P(s * 0.5, -1.0, z), SK + P(s * 0.5, -1.7, z + 0.2)], [0.18, 0.0], 4, tip1=True))
    S = 1.0 if v == 'A' else 1.3
    for s in (1, -1):
        sd = 'l' if s > 0 else 'r'
        b = SK + P(s * 0.7, 1.0, -0.4)
        pts = [b, b + P(s * 0.5, 1.2 * S, -1.6 * S), b + P(s * 0.8, 1.8 * S, -3.6 * S)]
        if v == 'C':
            pts.append(b + P(s * 0.6, 1.0 * S, -5.0 * S))
        out.append(K.tube('horn_' + sd, 'skull', 'bn', pts, [0.42] + [0.32] * (len(pts) - 2) + [0.0], 5, tip1=True))
    return out


def arm(k, sd):
    s = 1 if sd == 'l' else -1
    a, f = PIV['arm_' + sd], PIV['forearm_' + sd]
    w = PIV['socket_off'] if sd == 'l' else P(-3.0, 11.5, 0.0)
    out = [K.blob('shk_' + sd, 'arm_' + sd, 'bn', a, [0.7, 0.7, 0.7], 6, 3)]
    out.append(K.tube('hum_' + sd, 'arm_' + sd, 'bn', [a + P(0, -0.7, 0), f + P(0, 0.95, 0)], [0.45, 0.4], 5))
    out.append(K.blob('elb_' + sd, 'arm_' + sd, 'bn', f, [0.75, 0.75, 0.75], 6, 3))
    fb = 'forearm_' + sd
    out.append(K.blob('fk_' + sd, fb, 'bn', f, [0.48, 0.48, 0.48], 5, 3))
    out.append(K.tube('rad_' + sd, fb, 'bn', [f + P(0, -0.8, 0), w + P(0, 1.15, 0)], [0.38, 0.34], 5))
    out.append(K.blob('wrist_' + sd, fb, 'bn', w, [1.1, 1.0, 1.1], 6, 3))
    if sd == 'l':
        out.append(K.blob('palm_l', fb, 'bn', w + P(0, -1.0, 0.1), [0.65, 0.5, 0.7], 6, 3))
    else:  # 右手は爪の指
        for j, dz in enumerate((-0.4, 0.1, 0.6)):
            out.append(K.tube('finger%d_r' % j, fb, 'bn', [w + P(0, -0.5, dz), w + P(0.1, -2.0, dz + 0.3)], [0.2, 0.0], 4, tip1=True))
    if k['v'] == 'C':
        out.append(K.tube('fspike_' + sd, fb, 'bn', [f + P(s * 0.2, -1.4, -0.3), f + P(s * 0.6, -1.0, -2.0)], [0.3, 0.0], 4, tip1=True))
    return out


def bow(k):
    v = k['v']
    pv = PIV['socket_off']
    S = 1.0 if v == 'A' else 1.15
    x = pv[0] + 1.0
    out = [K.blob('grip_knob', 'socket_off', 'sn', pv, [0.4, 0.4, 0.4], 5, 3)]
    out.append(K.tube('grip', 'socket_off', 'sn', [P(x, pv[1] - 1.4, 0.7), P(x, pv[1] + 1.6, 0.7)], [0.62, 0.62], 6))
    out.append(K.tube('grip_bar', 'socket_off', 'sn', [pv + P(0.4, 0, 0), P(x, pv[1], 0.7)], [0.36, 0.36], 5))
    ends = []
    for s in (1, -1):
        b = P(x, pv[1] + s * 1.4, 0.7)
        pts = [b, b + P(0, s * 3.6 * S, 0.5 * S), b + P(0, s * 6.8 * S, -0.6 * S), b + P(0, s * 8.6 * S, -1.8 * S)]
        out.append(K.tube('limb_%s' % ('up' if s > 0 else 'lo'), 'socket_off', 'bn', pts, [0.55, 0.48, 0.38, 0.28], 5, flat=0.75, up=UX))
        tip = pts[-1]
        if v != 'A':  # 先の返し（骨の鉤）
            out.append(K.tube('hook_%s' % ('up' if s > 0 else 'lo'), 'socket_off', 'bn', [tip, tip + P(0, s * 0.6, 1.4)], [0.28, 0.0], 4, tip1=True))
        ends.append(tip + P(0, -s * 0.2, -0.1))
    out.append(K.tube('string', 'socket_off', 'sn', [ends[0], P(x, pv[1], -2.0), ends[1]], [0.1, 0.1, 0.1], 4))
    return out


def legs(k):
    out = []
    for bone in ('leg_l', 'leg_r'):
        pv = PIV[bone]
        s = 1 if pv[0] > 0 else -1
        sd = bone[-1]
        kn = P(s * 1.6, 6.0, 0.5)
        an = P(s * 1.7, 1.3, -0.2)
        out.append(K.blob('hip_' + sd, bone, 'bn', pv, [0.5, 0.5, 0.5], 5, 3))
        out.append(K.tube('femur_' + sd, bone, 'bn', [pv + P(s * 0.3, -0.3, 0), kn + P(0, 0.6, 0)], [0.5, 0.42], 5))
        out.append(K.blob('knee_' + sd, bone, 'bn', kn, [0.6, 0.6, 0.6], 5, 3))
        out.append(K.tube('tibia_' + sd, bone, 'bn', [kn + P(0, -0.6, 0), an + P(0, 0.5, 0)], [0.42, 0.36], 5))
        out.append(K.blob('heel_' + sd, bone, 'bn', an, [0.6, 0.6, 0.7], 5, 3, fn=lambda p, d: P(p[0], max(p[1], 0.0), p[2])))
        for j, dx in enumerate((-0.4, 0.0, 0.4)):
            out.append(K.tube('toe%d_%s' % (j, sd), bone, 'bn', [an + P(dx, -0.4, 0.4), an + P(dx * 1.4, -1.1, 2.2)], [0.2, 0.0], 4, tip1=True))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return spine(k) + skull(k) + arm(k, 'l') + arm(k, 'r') + bow(k) + legs(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 獣の頭骨の射手（ラフ）', 'B': 'B 鼻づらと背の棘を長く、弓の先に鉤', 'C': 'C B に反り返る角と腕の棘'}


def sil_sheet(out):
    views = [('前', 180, 5), ('横', 90, 5), ('斜め', 145, 12)]
    W, H = 300, 300
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('ABC'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 9.0, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/rib_archer_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='rib_archer')
        print('parts', len(F), 'tris', tri_count(F))
