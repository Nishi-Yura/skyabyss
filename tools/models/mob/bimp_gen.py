# -*- coding: utf-8 -*-
"""鞴の小鬼 bellows_imp のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/bimp_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/bimp_gen.py bb <案> <出力.bbmodel>
モチーフ（bellows_imp_final.py）: 熔けた坑道の小鬼。背の鞴で前へ火を吹き、寄られたら火掻き棒で突く。
大きな頭（横へ張る尖り耳・短い角 2 本・鉤鼻・歯をむいた口）の猫背。短い蟹股の脚に大きな足、革の前掛け。
背に縦の鞴（木の板 2 枚の間に革の蛇腹）。鞴の上から鉄の筒が左の肩の上を越えて前へ突き出る（火の口）。右手に長い火掻き棒（先は鉤）。
前は -Z、左は +X。骨は今の geo のまま（火掻き棒は arm_r の中。受け口の骨はない）。光る所は筒の口の熾と棒の先の焼けた鉤だけ。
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
SKEL = json.loads((ROOT / 'tools/sources/bellows_imp_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 12, -2)
PICK_V = 'C'
STAGE = 0


# 敵の武器（受け口の骨の形）は体と別のメッシュにする（lordmesh install → install_lowpoly.py --split。LowPolyGeoRenderer の OwnWeaponLayer が描く）
SPLIT = ('socket_main',)


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


def body(k):
    out = []
    out.append(K.tube('hips', 'body', 'sk', [P(0, 7.4, 0.2), P(0, 10.2, 0.0)], [3.2, 3.4], 7, flat=0.72, up=(1, 0, 0)))
    out.append(K.tube('belt', 'body', 'lt', [P(0, 9.3, 0.0), P(0, 10.6, 0.0)], [3.7, 3.7], 8, flat=0.74, up=(1, 0, 0)))
    out.append(K.tube('apron', 'body', 'lt', [P(0, 10.0, -2.6), P(0, 7.0, -3.0), P(0, 4.4, -3.2)], [2.9, 3.1, 3.0], 4, flat=0.14, up=(1, 0, 0), phase=math.pi / 4))
    return out


def torso(k):
    v = k['v']
    out = []
    # 猫背の胴（腹が前へ出る）
    out.append(K.tube('chest', 'torso', 'sk', [P(0, 10.2, -0.2), P(0, 12.6, -0.6), P(0, 15.4, -0.6), P(0, 17.6, -1.6)], [3.6, 4.0, 4.0, 2.8], 7, flat=0.78, up=(1, 0, 0)))
    out.append(K.blob('belly', 'torso', 'bl', P(0, 12.2, -2.6), [2.8, 2.2, 1.6], 6, 3))
    out.append(K.blob('hump', 'torso', 'sk', P(0, 16.4, 0.6), [3.4, 2.0, 2.4], 6, 3))
    for s in (-1, 1):  # 鞴の負い紐
        out.append(K.tube('strap%d' % (s > 0), 'torso', 'lt', [P(s * 2.0, 17.6, 1.6), P(s * 2.2, 16.6, -2.8), P(s * 2.0, 11.0, -3.4), P(s * 2.0, 10.4, 2.6)], [0.4] * 4, 4, phase=math.pi / 4))
    # 背の鞴: 板 2 枚と革の蛇腹、握り
    bh = 9.0 if v != 'B' else 10.4
    y0, y1 = 10.4, 10.4 + bh
    out.append(K.tube('board_in', 'torso', 'wd', [P(0, y0, 3.2), P(0, y1, 3.2)], [3.2, 2.4], 4, flat=0.2, up=(1, 0, 0), phase=math.pi / 4))
    for i in range(4):  # 蛇腹（折り目ごとに太さを変える）
        z = 3.6 + i * 0.8
        out.append(K.tube('pleat%d' % i, 'torso', 'lt', [P(0, y0 + 0.4, z), P(0, y1 - 0.4, z)], [2.9 if i % 2 == 0 else 2.5, 2.1 if i % 2 == 0 else 1.8], 4, flat=0.32, up=(1, 0, 0), phase=math.pi / 4))
    out.append(K.tube('board_out', 'torso', 'wd', [P(0, y0, 6.8), P(0, y1, 6.8)], [3.2, 2.4], 4, flat=0.2, up=(1, 0, 0), phase=math.pi / 4))
    out.append(K.tube('grip', 'torso', 'wd', [P(0, y1 - 0.4, 6.6), P(0, y1 + 1.6, 6.6)], [0.45, 0.45], 4))
    out.append(K.tube('grip_bar', 'torso', 'wd', [P(-1.6, y1 + 1.6, 6.6), P(1.6, y1 + 1.6, 6.6)], [0.45, 0.45], 4))
    # 鉄の筒: 鞴の上から左の肩を越えて前へ。先が開いた火の口
    if v == 'C':  # 背から高く立つ煙突が曲がって前へ
        pipe = [P(2.0, y1 - 1.0, 4.6), P(2.6, y1 + 4.0, 3.6), P(3.2, y1 + 6.0, 1.0), P(3.4, y1 + 5.4, -4.6)]
    else:
        pipe = [P(2.0, y1 - 1.0, 4.6), P(3.0, 21.4, 3.2), P(3.6, 22.6, 1.0), P(3.8, 22.8, -4.6)]
    out.append(K.tube('nozzle', 'torso', 'fe', [P(2.0, y1 - 1.8, 4.6), P(2.0, y1 - 0.6, 4.6)], [1.3, 1.3], 6))
    out.append(K.tube('pipe', 'torso', 'fe', pipe, [0.85] * len(pipe), 6))
    m = pipe[-1]
    out.append(K.tube('pipe_mouth', 'torso', 'fe', [m + P(0, 0, 0.6), m + P(0, 0, -0.6), m + P(0, 0, -1.6)], [0.95, 1.4, 1.6], 6))
    out.append(K.tube('ember', 'torso', 'gl', [m + P(0, 0, -1.2), m + P(0, 0, -1.65)], [1.2, 1.2], 6))
    return out


def head(k):
    out = []
    h = P(0, 17.4, -1.2)
    out.append(K.tube('neck', 'head', 'sk', [h + P(0, -1.6, 1.0), h + P(0, 0.8, -0.8)], [1.8, 1.8], 6))
    out.append(K.blob('skull', 'head', 'sk', h + P(0, 2.4, -1.8), [4.0, 3.4, 3.0], 7, 4))
    out.append(K.tube('jaw', 'head', 'sk', [h + P(0, 0.0, -0.6), h + P(0, -0.4, -3.6)], [2.4, 2.2], 6, flat=0.55, up=(1, 0, 0)))
    out.append(K.tube('mouth', 'head', 'dk', [h + P(0, 0.4, -4.0), h + P(0, 0.45, -4.5)], [2.0, 2.0], 6, flat=0.32, up=(1, 0, 0)))
    for i, x in enumerate((-1.4, -0.5, 0.5, 1.4)):  # むいた歯
        out.append(K.tube('tooth%d' % i, 'head', 'bn', [h + P(x, 1.0, -4.4), h + P(x, 0.2, -4.6)], [0.35, 0.0], 4, tip1=True))
    out.append(K.tube('nose', 'head', 'sk', [h + P(0, 3.0, -4.8), h + P(0, 2.2, -6.0), h + P(0, 1.2, -6.2)], [0.8, 0.6, 0.0], 5, tip1=True))
    for s in (-1, 1):
        out.append(K.blob('eye%d' % (s > 0), 'head', 'ey', h + P(s * 1.4, 3.2, -4.75), [0.65, 0.45, 0.3], 5, 3))
        out.append(K.blob('pupil%d' % (s > 0), 'head', 'dk', h + P(s * 1.4, 3.2, -5.0), [0.22, 0.4, 0.15], 4, 2))
        out.append(K.tube('ear%d' % (s > 0), 'head', 'sk', [h + P(s * 2.6, 2.6, -1.6), h + P(s * 5.0, 3.2, -1.2), h + P(s * 7.4, 4.2, -0.8)], [1.4, 0.8, 0.0], 5, flat=0.35, up=(0, 0, 1), tip1=True))
        out.append(K.tube('horn%d' % (s > 0), 'head', 'bn', [h + P(s * 1.6, 4.4, -1.4), h + P(s * 2.0, 6.2, -2.6), h + P(s * 2.0, 6.6, -3.6)], [0.7, 0.45, 0.0], 5, tip1=True))
    return out


def limbs(k):
    out = []
    # 左の腕（+X）: 細く長い。下へ垂れる
    out.append(K.tube('uarm_l', 'arm_l', 'sk', [P(4.0, 15.6, 0.4), P(5.2, 10.6, 0.4)], [1.25, 1.0], 6))
    out.append(K.tube('farm_l', 'arm_l', 'sk', [P(5.2, 10.8, 0.4), P(5.0, 7.0, -0.4)], [1.0, 0.85], 6))
    out.append(K.tube('cuff_l', 'arm_l', 'lt', [P(5.2, 9.4, 0.3), P(5.1, 8.0, 0.0)], [1.15, 1.1], 6))
    out.append(K.blob('hand_l', 'arm_l', 'sk', P(5.0, 6.3, -0.6), [1.0, 1.0, 1.1], 5, 3))
    for i, dx in enumerate((-0.5, 0.5)):
        out.append(K.tube('claw_l%d' % i, 'arm_l', 'bn', [P(5.0 + dx, 5.7, -1.2), P(5.0 + dx, 5.0, -1.8)], [0.25, 0.0], 3, tip1=True))
    # 右の腕（-X）: 前へ火掻き棒を構える
    out.append(K.tube('uarm_r', 'arm_r', 'sk', [P(-4.0, 15.6, 0.0), P(-5.0, 11.0, -3.0)], [1.25, 1.0], 6))
    out.append(K.tube('farm_r', 'arm_r', 'sk', [P(-5.0, 11.2, -2.8), P(-4.8, 10.0, -6.4)], [1.0, 0.85], 6))
    out.append(K.tube('cuff_r', 'arm_r', 'lt', [P(-4.9, 10.6, -4.4), P(-4.85, 10.3, -5.6)], [1.15, 1.1], 6))
    out.append(K.blob('hand_r', 'arm_r', 'sk', P(-4.75, 10.0, -7.0), [1.0, 1.05, 1.05], 5, 3))
    out.append(K.tube('poker_grip', 'socket_main', 'wd', [P(-4.75, 10.0, -4.4), P(-4.75, 9.8, -9.0)], [0.5, 0.5], 5))
    out.append(K.tube('poker', 'socket_main', 'fe', [P(-4.75, 9.8, -8.6), P(-4.75, 9.0, -19.6)], [0.36, 0.34], 4, phase=math.pi / 4))
    out.append(K.tube('poker_hook', 'socket_main', 'ht', [P(-4.75, 9.0, -19.4), P(-4.75, 9.0, -21.0), P(-4.75, 7.8, -21.6), P(-4.75, 7.0, -20.8)], [0.4, 0.4, 0.32, 0.0], 4, phase=math.pi / 4, tip1=True))
    # 蟹股の短い脚と大きな足
    for s, bone in ((1, 'leg_l'), (-1, 'leg_r')):
        out.append(K.tube(bone + '_thigh', bone, 'sk', [P(s * 2.6, 9.4, 0), P(s * 3.4, 5.4, -0.2)], [1.6, 1.3], 6))
        out.append(K.tube(bone + '_shin', bone, 'sk', [P(s * 3.4, 5.6, -0.2), P(s * 3.2, 1.2, 0.0)], [1.2, 1.05], 6))
        out.append(K.tube(bone + '_wrap', bone, 'lt', [P(s * 3.3, 3.6, -0.1), P(s * 3.25, 2.0, 0.0)], [1.3, 1.25], 6))
        out.append(K.tube(bone + '_foot', bone, 'sk', [P(s * 3.2, 0.7, 1.0), P(s * 3.2, 0.7, -2.0), P(s * 3.3, 0.5, -3.4)], [1.3, 1.6, 1.3], 6, flat=0.5, up=(1, 0, 0)))
        for i, dx in enumerate((-0.9, 0.0, 0.9)):
            out.append(K.tube(bone + '_toe%d' % i, bone, 'bn', [P(s * 3.3 + dx, 0.45, -3.6), P(s * 3.3 + dx * 1.1, 0.25, -4.4)], [0.3, 0.0], 3, tip1=True))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return body(k) + torso(k) + head(k) + limbs(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 縦の鞴・肩越しの筒（ラフ）', 'B': 'B 背より高い大きな鞴', 'C': 'C 背から立つ煙突の筒'}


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
            sheet.paste(K.render(F, yaw, pit, (W, H), 8.6, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/bellows_imp_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='bellows_imp')
        print('parts', len(F), 'tris', tri_count(F))
