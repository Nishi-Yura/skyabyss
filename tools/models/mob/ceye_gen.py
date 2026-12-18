# -*- coding: utf-8 -*-
"""晶の目玉 crystal_eye のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/ceye_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/ceye_gen.py bb <案> <出力.bbmodel>
モチーフ（crystal_eye_final.py）: 雷晶の空洞の道中の敵。宙に浮き、見つめた所（人の足もと）に雷を落とす。前は -Z、wing_l は +X。
暗い岩の瞼に包まれた大きな一つ目（縦の瞳）・岩の背から後ろと下へ伸びる淡い青の結晶の房（下の長い結晶が浮く「錘」の影）・
目のまわりを回る 8 つの浮く結晶の輪（骨 ring。見つめる技で回る）・左右の薄い結晶の羽（wing_l/r。羽ばたく）。
光る所は瞳のまわりの虹彩だけ（雷の黄）。骨は今の geo のまま。
材質: rk 暗い青紫の石（瞼と背）/ cy 淡い青の結晶 / ey 白目（瞳と虹彩は絵）。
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
SKEL = json.loads((ROOT / 'tools/sources/crystal_eye_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 16, 1)
PICK_V = 'B'
STAGE = 0
C = np.array([0.0, 18.0, 0.0])


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


def xtal(name, bone, a, b, r, n=6, mat='cy', both=False):
    """尖った六角の結晶（a から b へ。both なら両端が尖る）"""
    m = (a + b) / 2
    if both:
        return K.tube(name, bone, mat, [a, a + (b - a) * 0.3, b - (b - a) * 0.3, b], [0.0, r, r, 0.0], n, tip0=True, tip1=True)
    return K.tube(name, bone, mat, [a, m, b], [r, r * 0.9, 0.0], n, tip1=True)


def body(k):
    v = k['v']
    out = []
    out.append(K.blob('shell', 'body', 'rk', C + P(0, 0, 1.3), [4.3, 4.2, 3.4], 9, 5))
    out.append(K.blob('eyeball', 'body', 'ey', C + P(0, 0, -0.6), [3.2, 3.2, 3.0], 10, 6))
    out.append(K.blob('lid_up', 'body', 'rk', C + P(0, 2.7, -1.1), [4.0, 1.4, 2.6], 8, 3, rot=K.rot_m(-18, 0, 0)))
    out.append(K.blob('lid_lo', 'body', 'rk', C + P(0, -2.8, -1.0), [3.7, 1.2, 2.4], 8, 3, rot=K.rot_m(16, 0, 0)))
    big = 1.0 if v == 'A' else 1.2
    # 背から後ろと下へ伸びる結晶の房
    back = ((P(0.6, 1.4, 3.2), P(1.6, 4.4, 9.0), 1.1), (P(-0.8, 0.4, 3.4), P(-2.6, 1.6, 8.6), 0.95), (P(0.2, -1.0, 3.6), P(0.8, -2.6, 8.0), 0.85),
            (P(1.8, 2.6, 2.2), P(4.2, 6.6, 5.4), 0.7))
    for i, (a, b, r) in enumerate(back):
        out.append(xtal('back%d' % i, 'body', C + a, C + a + (b - a) * big, r * big))
    # 下の長い結晶（浮く錘）
    out.append(xtal('weight', 'body', C + P(0, -2.6, 1.6), C + P(0.2, -11.0 * big, 2.4), 1.25))
    out.append(xtal('weight2', 'body', C + P(1.2, -2.8, 1.8), C + P(2.4, -7.6 * big, 2.8), 0.8))
    out.append(xtal('weight3', 'body', C + P(-1.3, -2.6, 2.2), C + P(-2.2, -6.8 * big, 3.0), 0.7))
    if v == 'C':  # 上にも結晶の冠
        for i, (a, b) in enumerate(((P(-1.0, 3.4, 0.8), P(-1.8, 8.0, 1.4)), (P(0.8, 3.6, 1.2), P(1.2, 7.0, 2.4)))):
            out.append(xtal('crown%d' % i, 'body', C + a, C + b, 0.8))
    return out


def ring(k):
    v = k['v']
    out = []
    R = 6.4 if v == 'A' else 7.0
    tilt = 0.0 if v == 'A' else 0.35
    for i in range(8):
        a = 2 * math.pi * i / 8 + math.pi / 8
        c = C + P(R * math.cos(a), R * math.sin(a), -1.2 - tilt * R * math.sin(a))
        d = P(math.cos(a), math.sin(a), -tilt * math.sin(a))
        d = d / np.linalg.norm(d)
        ln = 1.6 if i % 2 == 0 else 1.2
        out.append(xtal('rx%d' % i, 'ring', c - d * ln, c + d * ln, 0.55 if i % 2 == 0 else 0.45, n=4, both=True))
    return out


def wings(k):
    v = k['v']
    out = []
    for bone, s in (('wing_l', 1), ('wing_r', -1)):
        a = np.array(next(b['pivot'] for b in skeleton() if b['name'] == bone), float)
        vanes = ((P(6.0, 3.2, 1.2), 1.4), (P(7.4, 0.4, 1.8), 1.2), (P(5.2, -2.4, 2.0), 1.0))
        if v == 'C':
            vanes = vanes + ((P(4.4, 5.0, 0.8), 0.9), (P(3.8, -4.4, 2.4), 0.8))
        for j, (tip, w) in enumerate(vanes):
            t = a + P(s * tip[0], tip[1], tip[2])
            root = a + P(-s * 1.4, 0, 0.6)
            out.append(K.tube('%s_v%d' % (bone, j), bone, 'cy', [root, (root + t) / 2 + P(0, 0.3, 0), t], [w * 0.7, w, 0.0], 4, flat=0.22, up=(0, 0, 1), tip1=True))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return body(k) + ring(k) + wings(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 目のまわりの平らな輪（ラフ）', 'B': 'B 傾いた大きな輪と長い結晶の房', 'C': 'C 頭の結晶の冠と 5 枚の羽'}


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
            sheet.paste(K.render(F, yaw, pit, (W, H), 8.0, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/crystal_eye_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='crystal_eye')
        print('parts', len(F), 'tris', tri_count(F))
