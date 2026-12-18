# -*- coding: utf-8 -*-
"""骸の歩兵 bone_footman のメッシュの出発点（12/04。道具は lordmesh.py、体は bonemesh.py）。

  python -I tools/models/mob/bfoot_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/bfoot_gen.py bb <案> <出力.bbmodel>
モチーフ（bone_footman_final.py）: 錆びた鎧の昔の兵。盾を構えて前から受け、横から弱い。
鼻当てのある丸い錆びた兜、錆びた鎖帷子（下は破れてあばらが見える）、左肩だけの肩当て、藍の前垂れ（金の鐘の印、裾が破れる）、
右の前腕の籠手と脛当て、右手（骨 weapon）に下へ向けて持つ刃こぼれの剣、左の前腕の前（骨 offhand）に構える八角の木の盾（藍に金の鐘、鉄の縁と鋲）。
光る所は目の穴の奥の青白い火だけ。前は -Z、左は +X。骨は今の geo のまま。剣と盾の部品は weapon・offhand の骨だけに置く。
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
SKEL = json.loads((ROOT / 'tools/sources/bone_footman_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 16, 0)
PICK_V = 'B'
STAGE = 0


# 敵の武器（受け口の骨の形）は体と別のメッシュにする（lordmesh install → install_lowpoly.py --split。LowPolyGeoRenderer の OwnWeaponLayer が描く）
SPLIT = ('weapon', 'offhand',)


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


def helm(k):
    v = k['v']
    out = []
    # 丸い錆びた兜（6° 斜めにかぶる）
    tilt = P(-0.4, 0, 0)
    out.append(K.tube('helm', 'head', 'ir', [P(0, 28.6, 0) + tilt, P(0, 30.4, 0) + tilt, P(0, 32.0, 0) + tilt, P(-0.2, 32.8, 0) + tilt], [3.7, 3.6, 2.6, 0.0], 8, tip1=True, phase=math.pi / 8))
    out.append(K.tube('helm_rim', 'head', 'ir', [P(0, 28.4, 0) + tilt, P(0, 29.2, 0) + tilt], [3.9, 3.9], 8, phase=math.pi / 8))
    out.append(K.tube('nasal', 'head', 'ir', [P(-0.3, 29.0, -3.7), P(-0.3, 26.6, -3.8)], [0.45, 0.4], 4, flat=0.6, up=(0, 0, 1)))
    if v == 'B':  # 高い鶏冠
        out.append(K.tube('crest', 'head', 'ir', [P(-0.4, 32.4, 3.0), P(-0.4, 34.6, 0.6), P(-0.4, 34.0, -2.4)], [0.5, 0.7, 0.3], 4, flat=0.4, up=(1, 0, 0)))
    if v == 'C':  # 首の後ろを覆う垂れ
        out.append(K.tube('neckguard', 'head', 'ir', [P(0, 28.6, 2.6), P(0, 26.4, 3.6), P(0, 24.8, 3.8)], [3.4, 3.2, 2.6], 6, flat=0.2, up=(1, 0, 0)))
    return out


def armor(k):
    out = []
    # 鎖帷子（胸の上半分。下は破れて、あばらの下 2 対が見える）
    out.append(K.tube('mail', 'body', 'ml', [P(0, 17.6, 0.2), P(0, 20.0, 0.2), P(0, 22.6, 0.2)], [3.9, 4.0, 3.5], 8, flat=0.62, up=(1, 0, 0), phase=math.pi / 8))
    for i, (x, ln) in enumerate(((-3.0, 1.4), (-1.2, 2.2), (0.8, 1.0), (2.6, 1.8))):  # 破れの垂れ
        out.append(K.tube('mail_rag%d' % i, 'body', 'ml', [P(x, 18.0, -2.2), P(x, 18.0 - ln, -2.3)], [0.9, 0.0], 4, flat=0.3, up=(1, 0, 0), tip1=True, phase=math.pi / 4))
    # 左肩だけの肩当て（2 枚重ね）
    out.append(K.tube('pauldron', 'left_arm', 'ir', [P(4.2, 23.6, 0.0), P(5.6, 23.4, 0.0), P(6.8, 22.2, 0.0), P(7.2, 20.6, 0.0)], [2.2, 2.6, 2.4, 2.0], 6, flat=0.55, up=(0, 0, 1)))
    out.append(K.tube('pauldron2', 'left_arm', 'ir', [P(5.8, 21.0, 0.0), P(6.8, 19.8, 0.0), P(7.0, 18.8, 0.0)], [2.0, 1.9, 1.5], 6, flat=0.5, up=(0, 0, 1)))
    # 藍の前垂れ（帯から下へ。裾が破れる）と帯
    out.append(K.tube('belt', 'body', 'lt', [P(0, 11.6, 0.0), P(0, 12.8, 0.0)], [3.4, 3.4], 8, flat=0.5, up=(1, 0, 0)))
    out.append(K.tube('tabard', 'body', 'tb', [P(0, 12.6, -1.8), P(0, 9.4, -2.1), P(0, 6.6, -2.2)], [2.0, 2.2, 2.2], 4, flat=0.14, up=(1, 0, 0), phase=math.pi / 4))
    for i, (x, ln) in enumerate(((-1.4, 1.4), (0.2, 2.2), (1.6, 1.0))):
        out.append(K.tube('tabard_rag%d' % i, 'body', 'tb', [P(x, 7.2, -2.2), P(x, 7.0 - ln, -2.25)], [0.7, 0.0], 4, flat=0.3, up=(1, 0, 0), tip1=True, phase=math.pi / 4))
    out.append(K.tube('tabard_back', 'body', 'tb', [P(0, 12.4, 1.8), P(0, 8.6, 2.2)], [2.2, 2.3], 4, flat=0.14, up=(1, 0, 0), phase=math.pi / 4))
    # 右の籠手と脛当て
    out.append(K.tube('vambrace', 'right_forearm', 'ir', [P(-5.8, 15.6, 0.0), P(-5.8, 12.0, 0.0)], [1.2, 1.1], 6))
    # 左の前腕の革巻き（盾の腕。肘の節の中から巻き始める）
    out.append(K.tube('l_wrap', 'left_forearm', 'lt', [P(5.72, 17.8, 0.0), P(5.8, 13.4, 0.0)], [0.9, 0.85], 6))
    for x, leg in ((1, 'leg_l'), (-1, 'leg_r')):
        out.append(K.tube(leg + '_greave', leg, 'ir', [P(x * 2.1, 5.2, -0.3), P(x * 2.1, 2.0, -0.2)], [1.1, 0.95], 6, flat=0.8, up=(1, 0, 0)))
    return out


def arms(k):
    out = []
    # 剣（骨 weapon、下へ向けて持つ。刃こぼれは絵で）
    out.append(K.blob('pommel', 'weapon', 'ir', P(-6.0, 12.9, -0.5), [0.6, 0.55, 0.6], 4, 2))
    out.append(K.tube('grip', 'weapon', 'lt', [P(-6.0, 12.4, -0.5), P(-6.0, 9.0, -0.5)], [0.45, 0.45], 5))
    out.append(K.tube('guard', 'weapon', 'ir', [P(-6.0, 8.6, -2.6), P(-6.0, 8.6, 1.6)], [0.4, 0.4], 4, phase=math.pi / 4))
    out.append(K.tube('blade', 'weapon', 'st', [P(-6.0, 8.4, -0.5), P(-6.0, 4.6, -0.9), P(-6.0, 1.4, -1.5), P(-6.0, 0.4, -1.6)], [1.0, 0.95, 0.8, 0.0], 4, flat=0.25, up=(1, 0, 0), phase=math.pi / 2, tip1=True))
    # 八角の木の盾（骨 offhand）: 板・鉄の縁・浮き彫りの盾心・帯
    c = P(6.2, 12.9, -2.8)
    out.append(K.tube('shield', 'offhand', 'wd', [c + P(0, 0, 0.4), c + P(0, 0, -0.75)], [4.6, 4.6], 8, phase=math.pi / 8))
    out.append(K.tube('shield_rim', 'offhand', 'ir', [c + P(0, 0, 0.45), c + P(0, 0, -0.5)], [4.95, 4.95], 8, phase=math.pi / 8))
    out.append(K.tube('shield_boss', 'offhand', 'ir', [c + P(0, 0, -0.7), c + P(0, 0, -1.2), c + P(0, 0, -1.6)], [1.4, 1.2, 0.0], 8, tip1=True, phase=math.pi / 8))
    out.append(K.tube('shield_strap', 'offhand', 'lt', [P(6.0, 10.4, -2.4), P(6.0, 10.4, -0.6)], [0.6, 0.6], 4, phase=math.pi / 4))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return BM.body() + helm(k) + armor(k) + arms(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 鼻当ての丸兜（ラフ）', 'B': 'B 丸兜に高い鶏冠', 'C': 'C 首の垂れのある兜'}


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
            sheet.paste(K.render(F, yaw, pit, (W, H), 7.6, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/bone_footman_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='bone_footman')
        print('parts', len(F), 'tris', tri_count(F))
