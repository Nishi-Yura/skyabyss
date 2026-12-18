# -*- coding: utf-8 -*-
"""骨の砲手 bone_mortar のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/bmort_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/bmort_gen.py bb <案> <出力.bbmodel>
モチーフ（bone_mortar_final.py・案 A「臼砲の籠」）: 岩鯨の背の奥から骨の塊を落とす砲台。岩の板の台に、鯨の肋を左右から組んだ籠。
籠は短い骨の脚 4 本で踏ん張る。籠の真ん中の二股の受けに太い骨の砲身が前上へ斜めに乗る（腱の縛り 3 か所、口は開いた輪）。
前に縦の骨の板を並べた盾（上は不揃い、腱で横に縛る）。右（-X）の盾の陰から砲手の小さな頭骨が覗く（腱の鉢巻き）。左（+X）に骨の塊を積んだ籠。
光る所は砲口の中の装薬の橙だけ。前は -Z、左は +X。骨は今の geo のまま（root > body > shield / cannon / head）。
材質: bn 骨 / st 岩鯨の石 / tn 腱 / dk 砲口の奥 / gl 装薬。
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
SKEL = json.loads((ROOT / 'tools/sources/bone_mortar_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 8, 0)
PICK_V = 'C'
STAGE = 0
UX = (1, 0, 0)
UY = (0, 1, 0)


# 敵の武器（受け口の骨の形）は体と別のメッシュにする（lordmesh install → install_lowpoly.py --split。LowPolyGeoRenderer の OwnWeaponLayer が描く）
SPLIT = ('shield',)


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


A42 = math.radians(42)
D = P(0, math.sin(A42), -math.cos(A42))  # 砲身の向き（前上）
BR = P(0, 9.2, 1.4)  # 砲尾


def base(k):
    v = k['v']
    out = []
    # 岩の板の台（6 角の厚い板）
    out.append(K.tube('base', 'body', 'st', [P(0, 2.3, -8.6), P(0, 2.4, 7.4)], [7.6, 7.4], 6, flat=0.16, up=UX))
    # 短い骨の脚 4 本（四隅から外へ踏ん張る）と節
    for s in (-1, 1):
        for zf, nm in ((-1, 'f'), (1, 'b')):
            sd = ('l' if s > 0 else 'r') + nm
            a = P(s * 4.4, 2.2, zf * 4.8)
            m = P(s * 7.4, 1.8, zf * 7.8)
            f = P(s * 9.2, 0.5, zf * 9.6)
            out.append(K.tube('leg_' + sd, 'body', 'bn', [a, m, f], [1.0, 0.85, 0.9], 5))
            out.append(K.blob('knee_' + sd, 'body', 'bn', m, [1.05, 0.95, 1.05], 5, 3))
            out.append(K.blob('foot_' + sd, 'body', 'bn', f + P(0, 0.0, 0), [1.3, 0.55, 1.3], 5, 2))
    # 鯨の肋の籠（左右から 3 本ずつ。C は上で閉じる高い弧）
    for s in (-1, 1):
        sd = 'l' if s > 0 else 'r'
        for i, z in enumerate((-5.4, -1.0, 3.4)):
            if v == 'C':
                pts = [P(s * 5.6, 2.6, z), P(s * 7.6, 7.0, z), P(s * 6.8, 12.4, z + 0.3), P(s * 3.6, 15.6, z + 0.6), P(s * 0.8, 16.4, z + 0.8)]
                rr = [0.85, 0.75, 0.65, 0.55, 0.45]
            else:
                pts = [P(s * 5.6, 2.6, z), P(s * 7.4, 6.0, z), P(s * 7.3, 9.6, z + 0.3), P(s * 5.6, 11.8, z + 0.6)]
                rr = [0.85, 0.75, 0.62, 0.45]
            out.append(K.tube('rib%d%s' % (i, sd), 'body', 'bn', pts, rr, 5))
        # 肋を横に縛る腱の綱
        out.append(K.tube('rail_' + sd, 'body', 'tn', [P(s * 7.3, 6.4, -6.2), P(s * 7.4, 6.4, 4.2)], [0.4, 0.4], 4))
    # 二股の受け（砲身を乗せる）
    for s in (-1, 1):
        out.append(K.tube('fork%d' % (s > 0), 'body', 'bn', [P(s * 3.7, 2.8, -0.5), P(s * 3.8, 7.0, -0.5), P(s * 4.4, 8.8, -0.6)], [0.85, 0.8, 0.5], 5))
    out.append(K.tube('forkbar', 'body', 'bn', [P(-4.4, 6.0, -0.5), P(4.4, 6.0, -0.5)], [0.6, 0.6], 5))
    # 後ろの装薬の箱（骨の板を腱で縛った箱）
    out.append(K.tube('chest', 'body', 'bn', [P(0, 3.2, 5.4), P(0, 6.6, 5.4)], [4.4, 4.2], 4, flat=0.55, up=UX, phase=math.pi / 4))
    out.append(K.tube('chest_tie', 'body', 'tn', [P(0, 4.6, 5.4), P(0, 5.2, 5.4)], [4.5, 4.5], 4, flat=0.56, up=UX, phase=math.pi / 4))
    # 左（+X）の骨の塊を積んだ籠
    out.append(K.tube('bin', 'body', 'bn', [P(9.6, 0.2, 0.0), P(9.6, 3.0, 0.0)], [3.6, 3.9], 4, flat=0.7, up=(0, 0, 1), phase=math.pi / 4))
    for i, (c, r) in enumerate(((P(9.0, 3.6, -1.6), 1.5), (P(10.6, 3.8, 0.4), 1.4), (P(8.8, 3.7, 1.6), 1.3), (P(9.9, 5.6, -0.2), 1.3))):
        out.append(K.blob('lump%d' % i, 'body', 'bn', c, [r, r * 0.9, r], 5, 3))
    return out


def shield(k):
    v = k['v']
    out = []
    if v == 'B':  # 鯨の肩甲骨 1 枚の大きな板
        out.append(K.tube('plate', 'shield', 'bn', [P(0, 0.6, -8.8), P(0, 6.0, -9.4), P(0, 11.8, -8.8)], [6.6, 7.4, 4.4], 6, flat=0.14, up=UX))
        out.append(K.tube('plate_ridge', 'shield', 'bn', [P(1.0, 1.4, -10.0), P(0.4, 7.0, -10.4), P(-0.6, 11.6, -9.6)], [0.7, 0.8, 0.4], 4))
        out.append(K.tube('plate_tie', 'shield', 'tn', [P(-7.4, 4.0, -9.6), P(7.4, 4.0, -9.6)], [0.35, 0.35], 4))
        return out
    hs = (8.4, 10.6, 9.2, 12.2, 9.8, 11.2, 8.8) if v == 'A' else (6.4, 7.4, 6.8, 8.0, 7.0, 7.6, 6.2)
    for i, h in enumerate(hs):
        x = -6.0 + i * 2.0
        out.append(K.tube('plank%d' % i, 'shield', 'bn', [P(x, 0.6, -8.8), P(x, h - 1.0, -8.8 - (i % 2) * 0.2), P(x + 0.2 * ((i % 3) - 1), h, -8.8)], [1.05, 1.0, 0.0], 4, flat=0.42, up=UX, phase=math.pi / 4, tip1=True))
    for j, y in enumerate((3.2, 6.8)):
        out.append(K.tube('lash%d' % j, 'shield', 'tn', [P(-7.2, y, -9.4), P(0, y + 0.2, -9.6), P(7.2, y, -9.4)], [0.36, 0.36, 0.36], 4))
    return out


def cannon(k):
    v = k['v']
    out = []
    ln = 15.0 if v != 'B' else 16.4
    out.append(K.tube('cradle', 'cannon', 'bn', [P(-3.3, 7.0, -0.5), P(3.3, 7.0, -0.5)], [1.15, 1.15], 6))
    out.append(K.blob('breech', 'cannon', 'bn', BR + D * 0.4, [3.0, 3.0, 3.0], 7, 4))
    out.append(K.tube('barrel', 'cannon', 'bn', [BR + D * 0.4, BR + D * 5.0, BR + D * 10.0, BR + D * (ln - 1.6)], [3.0, 2.5, 2.3, 2.5], 8, phase=math.pi / 8))
    mz = 3.4 if v != 'B' else 3.9
    out.append(K.tube('muzzle', 'cannon', 'bn', [BR + D * (ln - 1.8), BR + D * ln], [mz, mz], 8, phase=math.pi / 8))
    out.append(K.tube('bore', 'cannon', 'dk', [BR + D * (ln - 0.2), BR + D * (ln + 0.05)], [2.5, 2.5], 8, phase=math.pi / 8))
    out.append(K.tube('charge', 'cannon', 'gl', [BR + D * (ln - 0.2), BR + D * (ln + 0.12)], [1.3, 1.3], 6))
    for i, t in enumerate((3.0, 7.4, 11.0)):
        r = 3.0 - t * 0.05
        out.append(K.tube('bind%d' % i, 'cannon', 'tn', [BR + D * (t - 0.45), BR + D * (t + 0.45)], [r + 0.25, r + 0.25], 8, phase=math.pi / 8))
    out.append(K.tube('sight', 'cannon', 'bn', [BR + D * 8.0 + P(0, 2.0, 0), BR + D * 8.6 + P(0, 4.2, 0.6)], [0.4, 0.0], 4, tip1=True))
    return out


def head(k):
    out = []
    c = P(-3.9, 12.0, -5.4)
    out.append(K.tube('neckb', 'head', 'bn', [P(-3.7, 5.2, -0.6), P(-3.8, 8.6, -3.0), c + P(0, -1.6, 0.6)], [0.6, 0.55, 0.55], 5))
    out.append(K.blob('skull', 'head', 'bn', c, [2.1, 2.0, 2.2], 7, 4))
    out.append(K.tube('jaw', 'head', 'bn', [c + P(0, -1.4, 0.6), c + P(0, -2.0, -1.4)], [1.3, 1.1], 6, flat=0.5, up=UX))
    for s in (-1, 1):
        out.append(K.blob('sock%d' % (s > 0), 'head', 'dk', c + P(s * 0.8, 0.0, -1.85), [0.6, 0.6, 0.4], 4, 2))
    out.append(K.tube('band', 'head', 'tn', [c + P(0, 0.9, 0), c + P(0, 1.5, 0)], [2.2, 2.15], 8, phase=math.pi / 8))
    out.append(K.tube('band_tail', 'head', 'tn', [c + P(0.6, 1.2, 2.0), c + P(1.2, 0.2, 3.6), c + P(1.4, -1.0, 4.0)], [0.4, 0.35, 0.0], 4, flat=0.4, up=UX, tip1=True))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return base(k) + shield(k) + cannon(k) + head(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 肋の籠・不揃いの骨板の盾（ラフ）', 'B': 'B 鯨の肩甲骨 1 枚の盾・長い砲身', 'C': 'C 上で閉じる高い肋の籠・低い盾'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', -35, 15)]
    W, H = 280, 280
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
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/bone_mortar_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='bone_mortar')
        print('parts', len(F), 'tris', tri_count(F))
