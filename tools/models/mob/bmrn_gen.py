# -*- coding: utf-8 -*-
"""鐘の亡者 bell_mourner のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/bmrn_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/bmrn_gen.py bb <案> <出力.bbmodel>
モチーフ（bell_mourner_final.py）: 鐘の島の雲の敵。前の都の人の抜け殻で、割れた鐘を抱えて歩き、頭上へ振り上げて鳴らす。
やせて背の高い人の形。胴を前へ傾けた猫背、頭を前へ突き出し、先が後ろへ垂れる尖った頭巾と、背へ長く垂れる喪の帳。
頭巾の奥に白い面（目は暗い穴、頬に涙の筋）、細く長い腕で腹の前に大きな割れた鐘を抱く、裾の破れた長い衣、骨ばった素足。
光る所は鐘の割れ目だけ（青緑）。前は -Z。骨は今の geo のまま（腕は 1 本の骨。鐘は骨 bell）。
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
SKEL = json.loads((ROOT / 'tools/sources/bell_mourner_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 16, -1)
PICK_V = 'C'
STAGE = 0
CZ = -5.6  # 鐘の真ん中の z


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


def body(k):
    v = k['v']
    out = []
    # 猫背の胴（腰 → 前へ傾いた胸 → 背の瘤）
    out.append(K.tube('torso', 'body', 'sh', [P(0, 12.6, 0.2), P(0, 17.0, -0.2), P(0, 21.4, -1.0), P(0, 24.0, -1.8)], [2.6, 2.4, 2.9, 2.4], 6, flat=0.62, up=(1, 0, 0), phase=math.pi / 6))
    out.append(K.blob('hump', 'body', 'sh', P(0, 23.0, 1.2), [2.6, 2.4, 2.0], 6, 3))
    out.append(K.tube('mantle', 'body', 'sh', [P(0, 21.6, -0.6), P(0, 24.4, -1.2)], [3.8, 3.0], 7, flat=0.66, up=(1, 0, 0)))
    out.append(K.tube('sash', 'body', 'shd', [P(0, 12.8, 0.1), P(0, 14.2, 0.0)], [2.9, 2.8], 7, flat=0.66, up=(1, 0, 0)))
    # 裾の破れた長い衣（下へ広がる。後ろが長い）
    hem = 2.2 if v != 'C' else 5.0
    out.append(K.tube('robe', 'body', 'sh', [P(0, 13.4, 0.1), P(0, 8.0, 0.3), P(0, hem, 0.6)], [3.0, 3.7, 4.8], 7, flat=0.7, up=(1, 0, 0), phase=math.pi / 7))
    # 破れの垂れ（前後に 2 枚ずつ）
    for i, (x, z, ln) in enumerate(((-1.8, -2.6, 2.2), (1.4, -2.7, 1.6), (-1.2, 3.0, 2.8), (1.8, 2.9, 2.0))):
        out.append(K.tube('rag%d' % i, 'body', 'sh', [P(x, hem + 1.4, z), P(x, hem - ln, z * 1.05)], [0.9, 0.0], 4, flat=0.3, up=(1, 0, 0), tip1=True, phase=math.pi / 4))
    return out


def head(k):
    v = k['v']
    out = []
    h = P(0, 26.0, -2.0)
    out.append(K.tube('neck', 'head', 'bn', [h + P(0, -2.4, 1.0), h + P(0, 0.6, -0.6)], [1.1, 1.0], 5))
    # 頭巾（前へ突き出し、尖った先が後ろへ垂れる）
    out.append(K.tube('hood', 'head', 'sh', [h + P(0, -1.4, 1.4), h + P(0, 1.0, -0.8), h + P(0, 3.2, -1.6), h + P(0, 4.6, -1.4)], [2.4, 3.0, 2.9, 2.0], 7, phase=math.pi / 7))
    out.append(K.tube('hood_brim', 'head', 'sh', [h + P(0, 0.6, -3.2), h + P(0, 1.6, -4.2)], [2.7, 2.7], 7, phase=math.pi / 7))
    if v in ('A', 'C'):
        out.append(K.tube('hood_tip', 'head', 'sh', [h + P(0, 4.0, -0.8), h + P(0, 5.8, 1.8), h + P(0, 4.6, 5.2), h + P(0, 1.4, 7.4)], [2.0, 1.5, 0.9, 0.0], 6, tip1=True))
    else:  # B 先が前へ垂れる
        out.append(K.tube('hood_tip', 'head', 'sh', [h + P(0, 4.0, -1.6), h + P(0, 6.6, -2.8), h + P(0, 6.4, -5.4), h + P(0, 4.6, -6.8)], [2.0, 1.4, 0.8, 0.0], 6, tip1=True))
    # 頭巾の奥（暗い）と白い面
    out.append(K.tube('hood_in', 'head', 'dk', [h + P(0, 1.0, -3.0), h + P(0, 1.2, -4.1)], [2.2, 2.2], 7, phase=math.pi / 7))
    out.append(K.tube('mask', 'head', 'bn', [h + P(0, 2.2, -3.6), h + P(0, 0.6, -3.9), h + P(0, -0.8, -3.6)], [1.4, 1.5, 1.0], 6, flat=0.45, up=(1, 0, 0)))
    for s in (-1, 1):
        out.append(K.blob('eye%d' % (s > 0), 'head', 'dk', h + P(s * 0.6, 1.2, -4.25), [0.35, 0.45, 0.2], 4, 2))
    # 背へ長く垂れる喪の帳
    out.append(K.tube('veil', 'head', 'shd', [h + P(0, 2.4, 2.4), h + P(0, -3.0, 3.6), h + P(0, -8.0, 4.4), h + P(0, -11.0, 4.8)], [2.4, 2.8, 2.9, 2.6], 6, flat=0.12, up=(1, 0, 0)))
    return out


def arms(k):
    out = []
    for s, bone in ((-1, 'arm_l'), (1, 'arm_r')):
        sh, el, hd = P(s * 3.4, 23.0, -0.8), P(s * 4.8, 17.8, -1.8), P(s * 4.4, 16.2, CZ)
        out.append(K.blob(bone + '_sh', bone, 'sh', sh + P(s * 0.2, 0.2, 0), [1.6, 1.4, 1.6], 6, 3))
        out.append(K.tube(bone + '_up', bone, 'sh', [sh, el], [1.3, 1.2], 6))
        # 広く破れた袖
        out.append(K.tube(bone + '_sleeve', bone, 'sh', [el + P(0, 1.4, 0.4), el + P(0, -0.6, -0.6), el + P(s * 0.2, -2.8, -0.6)], [1.3, 1.9, 2.1], 6, flat=0.55, up=(0, 0, 1)))
        out.append(K.tube(bone + '_fore', bone, 'bn', [el + P(0, 0.2, -0.4), hd], [0.7, 0.6], 5))
        out.append(K.blob(bone + '_hand', bone, 'bn', hd + P(-s * 0.2, -0.4, 0), [0.7, 1.2, 1.2], 5, 3))
        for i, dz in enumerate((-0.8, 0.0, 0.8)):  # 鐘を抱く長い指
            out.append(K.tube(bone + '_f%d' % i, bone, 'bn', [hd + P(-s * 0.3, -0.6, dz), hd + P(-s * 0.9, -2.2, dz * 1.2)], [0.28, 0.2], 4))
    return out


def legs(k):
    out = []
    for s, bone in ((-1, 'leg_l'), (1, 'leg_r')):
        x = s * 1.4
        out.append(K.tube(bone + '_shin', bone, 'bn', [P(x, 11.0, 0), P(x, 6.0, 0.1), P(x, 1.0, 0.2)], [0.8, 0.65, 0.55], 5))
        out.append(K.tube(bone + '_foot', bone, 'bn', [P(x, 0.7, 0.8), P(x, 0.5, -1.4), P(x + s * 0.1, 0.4, -2.6)], [0.75, 0.7, 0.4], 5, flat=0.55, up=(1, 0, 0)))
        for i, dx in enumerate((-0.4, 0.4)):  # 骨ばった指
            out.append(K.tube(bone + '_t%d' % i, bone, 'bn', [P(x + dx, 0.4, -2.2), P(x + dx * 1.3, 0.25, -3.2)], [0.22, 0.15], 3))
    return out


def bell(k):
    v = k['v']
    out = []
    c = P(0, 0, CZ)
    R = 4.3 if v != 'C' else 5.0
    out.append(K.tube('bell_body', 'bell', 'bz', [c + P(0, 21.4, 0), c + P(0, 20.4, 0), c + P(0, 18.6, 0), c + P(0, 15.6, 0), c + P(0, 13.6, 0), c + P(0, 13.0, 0)],
                      [0.0, R * 0.62, R * 0.75, R * 0.86, R, R], 10, tip0=True, phase=math.pi / 10))
    out.append(K.tube('bell_inner', 'bell', 'in', [c + P(0, 13.1, 0), c + P(0, 13.0, 0)], [R - 0.6, R - 0.6], 10, phase=math.pi / 10))
    out.append(K.tube('bell_loop', 'bell', 'bz', [c + P(-0.9, 21.0, 0), c + P(-0.9, 22.4, 0), c + P(0, 23.0, 0), c + P(0.9, 22.4, 0), c + P(0.9, 21.0, 0)], [0.35] * 5, 4))
    out.append(K.tube('bell_lip', 'bell', 'bz', [c + P(0, 13.0, 0), c + P(0, 14.0, 0)], [R + 0.4, R + 0.3], 10, phase=math.pi / 10))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return body(k) + head(k) + arms(k) + legs(k) + bell(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 後ろへ垂れる尖り頭巾（ラフ）', 'B': 'B 頭巾の先が前へ垂れる', 'C': 'C 大きな鐘と短い衣'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', -35, 15)]
    W, H = 260, 320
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
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/bell_mourner_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='bell_mourner')
        print('parts', len(F), 'tris', tri_count(F))
