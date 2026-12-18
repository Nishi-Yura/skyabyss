# -*- coding: utf-8 -*-
"""骸の旗手 bone_standard のメッシュの出発点（12/04。道具は lordmesh.py、体は bonemesh.py を 1.15 倍）。

  python -I tools/models/mob/bstd_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/bstd_gen.py bb <案> <出力.bbmodel>
モチーフ（bone_standard_final.py）: 亡者の野営の頭。破れた軍旗を背負う。歩兵・弓兵と形を分ける:
背の高い軍旗（藍に金の鐘、裾が裂けて焦げ穴、竿の先に金の鐘の飾り）/ 頭立ての兜（鉢の上に色あせた紅の毛の房が後ろへ垂れる。三体でただ一つの紅）/
金の縁の胸当てと両肩の肩当て / 草摺 / 藍の破れたマント / 右手（骨 weapon）に下へ向けた長剣。光る所は目の穴の奥の青白い火だけ。
前は -Z、左は +X。骨は今の geo のまま。旗は骨 banner（背の留め具は旗の骨の回転の軸の上に通してマントへ埋める）。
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
import bonemesh as BM  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
SKEL = json.loads((ROOT / 'tools/sources/bone_standard_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 24, 0)
PICK_V = 'A'
STAGE = 0
SC = 1.15
UX = (1, 0, 0)
UZ = (0, 0, 1)


# 敵の武器（受け口の骨の形）は体と別のメッシュにする（lordmesh install → install_lowpoly.py --split。LowPolyGeoRenderer の OwnWeaponLayer が描く）
SPLIT = ('weapon',)


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


def S(*a):
    return P(*a) * SC


def helm(k):
    v = k['v']
    out = []
    out.append(K.tube('helm', 'head', 'ir', [S(0, 28.8, 0), S(0, 30.6, 0), S(0, 32.0, 0), S(0, 32.7, 0)], [3.7 * SC, 3.6 * SC, 2.6 * SC, 0.0], 8, tip1=True, phase=math.pi / 8))
    out.append(K.tube('helm_rim', 'head', 'ir', [S(0, 28.5, 0), S(0, 29.3, 0)], [3.95 * SC, 3.95 * SC], 8, phase=math.pi / 8))
    out.append(K.tube('cheek_l', 'head', 'ir', [S(3.4, 29.0, -1.0), S(3.5, 26.4, -1.6)], [1.1 * SC, 0.8 * SC], 4, flat=0.3, up=(0, 0, 1), phase=math.pi / 4))
    out.append(K.tube('cheek_r', 'head', 'ir', [S(-3.4, 29.0, -1.0), S(-3.5, 26.4, -1.6)], [1.1 * SC, 0.8 * SC], 4, flat=0.3, up=(0, 0, 1), phase=math.pi / 4))
    # 頭立て（鉢の上の台）と紅の毛の房（後ろへ垂れる）
    out.append(K.tube('crest_base', 'head', 'gd', [S(0, 32.4, 2.6), S(0, 33.6, 0.4), S(0, 33.2, -2.4)], [0.6 * SC, 0.75 * SC, 0.5 * SC], 4, flat=0.5, up=UX))
    ln = 1.0 if v != 'C' else 1.35
    out.append(K.tube('plume', 'head', 'rd', [S(0, 33.6, -1.6), S(0, 34.8, 0.6), S(0, 34.0, 3.4), S(0, 30.6 - 2 * (ln - 1) * 4, 5.6 * ln), S(0, 26.0 - (ln - 1) * 12, 6.4 * ln)], [0.9 * SC, 1.3 * SC, 1.4 * SC, 1.1 * SC, 0.0], 5, flat=0.5, up=(0, 0, 1), tip1=True))
    return out


def armor(k):
    out = []
    # 金の縁の胸当て（絵で縁を金に）と両肩の肩当て、帯、草摺
    out.append(K.tube('cuirass', 'body', 'ir', [S(0, 16.4, 0.2), S(0, 19.6, 0.1), S(0, 22.6, 0.2)], [3.7 * SC, 4.1 * SC, 3.6 * SC], 8, flat=0.6, up=UX, phase=math.pi / 8))
    for s, arm in ((1, 'left_arm'), (-1, 'right_arm')):
        sd = 'l' if s > 0 else 'r'
        out.append(K.tube('pauldron_' + sd, arm, 'ir', [S(s * 4.2, 23.6, 0.0), S(s * 5.6, 23.4, 0.0), S(s * 6.8, 22.2, 0.0), S(s * 7.2, 20.4, 0.0)], [2.1 * SC, 2.5 * SC, 2.3 * SC, 1.9 * SC], 6, flat=0.55, up=(0, 0, 1)))
    out.append(K.tube('belt', 'body', 'le', [S(0, 11.8, 0.0), S(0, 13.0, 0.0)], [3.4 * SC, 3.4 * SC], 8, flat=0.55, up=UX))
    for i, (x, z) in enumerate(((-2.4, -1.6), (0.0, -2.0), (2.4, -1.6), (-3.0, 0.8), (3.0, 0.8))):
        out.append(K.tube('tasset%d' % i, 'body', 'ir', [S(x, 12.2, z), S(x * 1.1, 8.6, z * 1.2)], [1.25 * SC, 1.15 * SC], 4, flat=0.25, up=(1 if abs(z) > 1 else 1, 0, 0) if abs(x) < 2.8 else (0, 0, 1), phase=math.pi / 4))
    # 藍の破れたマント（肩から背へ）
    out.append(K.tube('mantle', 'body', 'tb', [S(-4.6, 23.0, 0.4), S(0, 23.8, 0.6), S(4.6, 23.0, 0.4)], [1.6 * SC, 1.9 * SC, 1.6 * SC], 6, flat=0.8, up=(0, 0, 1)))
    out.append(K.tube('cape', 'body', 'tb', [S(0, 23.2, 2.6), S(0, 17.0, 3.0), S(0, 9.6, 3.2)], [3.2 * SC, 3.6 * SC, 3.8 * SC], 4, flat=0.12, up=UX, phase=math.pi / 4))
    for i, (x, ln) in enumerate(((-2.4, 1.8), (-0.6, 2.8), (1.2, 1.4), (2.8, 2.2))):
        out.append(K.tube('cape_rag%d' % i, 'body', 'tb', [S(x, 10.2, 3.2), S(x, 9.6 - ln, 3.4)], [0.9 * SC, 0.0], 4, flat=0.3, up=UX, tip1=True, phase=math.pi / 4))
    return out


def sword(k):
    out = []
    x = -6.7
    out.append(K.blob('pommel', 'weapon', 'gd', P(x, 14.4, -0.5), [0.65, 0.6, 0.65], 4, 2))
    out.append(K.tube('grip', 'weapon', 'le', [P(x, 13.9, -0.5), P(x, 10.6, -0.5)], [0.5, 0.5], 5))
    out.append(K.tube('guard', 'weapon', 'gd', [P(x, 10.2, -3.4), P(x, 10.2, 2.4)], [0.45, 0.45], 4, phase=math.pi / 4))
    out.append(K.tube('blade', 'weapon', 'st', [P(x, 10.0, -0.5), P(x, 5.0, -0.7), P(x, 1.8, -0.9), P(x, 0.6, -1.0)], [1.05, 1.0, 0.85, 0.0], 4, flat=0.22, up=(0, 0, 1), phase=math.pi / 2, tip1=True))
    return out


def banner(k):
    v = k['v']
    out = []
    z = 6.0
    # 背の留め具（旗の骨の軸 y 16.1, z 3.2 の上を横へ通し、マントに埋める）と竿
    out.append(K.tube('harness', 'banner', 'le', [P(-2.6, 16.1, 3.2), P(2.6, 16.1, 3.2)], [0.75, 0.75], 5))
    out.append(K.tube('clamp', 'banner', 'le', [P(0, 16.1, 3.0), P(0, 16.1, z + 0.4)], [0.8, 0.8], 5))
    top = 50.4
    out.append(K.tube('pole', 'banner', 'wd', [P(0, 4.0, z), P(0, top, z)], [0.55, 0.5], 6))
    out.append(K.tube('finial', 'banner', 'gd', [P(0, top, z), P(0, top + 1.0, z), P(0, top + 2.0, z)], [1.0, 1.1, 0.0], 6, tip1=True))
    out.append(K.tube('finial_lip', 'banner', 'gd', [P(0, top - 0.2, z), P(0, top + 0.2, z)], [1.3, 1.3], 6))
    if v == 'C':  # 横木なしの縦長の吹き流し（竿の上から片側へ）
        out.append(K.tube('flag', 'banner', 'tb', [P(0.4, 48.6, z + 0.6), P(3.4, 44.0, z + 0.8), P(4.6, 34.0, z + 0.8)], [3.2, 3.0, 2.6], 4, flat=0.06, up=UX, phase=math.pi / 4))
        out.append(K.tube('flag_tail', 'banner', 'tb', [P(4.6, 34.6, z + 0.8), P(5.4, 29.0, z + 0.9)], [2.4, 0.0], 4, flat=0.08, up=UX, tip1=True, phase=math.pi / 4))
        return out
    wid = 10.0 if v == 'A' else 11.4
    out.append(K.tube('crossbar', 'banner', 'wd', [P(-wid * 0.72, 47.6, z), P(wid * 0.72, 47.6, z)], [0.4, 0.4], 5))
    lean = P(0.4, 0, 0.3)  # 風で少し傾く
    out.append(K.tube('flag', 'banner', 'tb', [P(0, 47.4, z + 0.5), P(0, 40.0, z + 0.6) + lean, P(0, 33.6, z + 0.6) + lean * 1.6], [wid, wid * 0.98, wid * 0.94], 4, flat=0.04, up=UX, phase=math.pi / 4))
    tails = ((-4.6, 2.6), (-1.6, 4.0), (1.8, 2.2), (4.4, 3.4)) if v == 'A' else ((-4.2, 5.4), (4.2, 5.4))
    for i, (x, ln) in enumerate(tails):
        b = P(x, 34.2, z + 0.6) + lean * 1.6
        w = 1.4 if v == 'A' else 3.0
        out.append(K.tube('flag_tail%d' % i, 'banner', 'tb', [b, b + P(0.2, -ln, 0.1)], [w, 0.0], 4, flat=0.1, up=UX, tip1=True, phase=math.pi / 4))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return BM.body(SC) + helm(k) + armor(k) + sword(k) + banner(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 横木の軍旗・裾が裂けた 4 本の舌（ラフ）', 'B': 'B 幅の広い燕尾の軍旗', 'C': 'C 横木なしの縦長の吹き流し・長い紅の房'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', -35, 15)]
    W, H = 280, 360
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('ABC'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 5.6, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/bone_standard_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='bone_standard')
        print('parts', len(F), 'tris', tri_count(F))
