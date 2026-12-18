# -*- coding: utf-8 -*-
"""苔の亡者 moss_dead のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/mded_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/mded_gen.py bb <案> <出力.bbmodel>
モチーフ（moss_dead_final.py）: 岩鯨の丘陵の夜の強い敵。遅いが硬い。太い右腕を振りかぶって叩きつけ、背の胞子の袋を膨らませて撒く。
前は -Z、左は +X。前かがみの人の骸に苔が厚く生えた姿。左腕は細い灰色の骸の腕、右腕は苔と岩が育って膨れた太い腕
（肩に岩の塊、地面近くまで垂れる岩の拳）。頭は苔の頭巾に半分隠れ、こけた灰緑の顔に光る目。肩に苔の外套。
胴は破れた衣から片側のあばらが覗く。背に胞子の袋 3 つと小さな茸（袋の斑点が光る）。足もとは根が広がる。
材質: ms 深い緑の苔 / sk 灰緑の肌 / rg 焦げ茶の衣 / st 灰の岩 / bn 象牙の骨 / sp 病んだ黄土の胞子の袋（斑点が光る）/ rt 根。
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
SKEL = json.loads((ROOT / 'tools/sources/moss_dead_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 17, 0)
PICK_V = 'B'
STAGE = 0
UX = (1, 0, 0)


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def ell(y, rx, rz, cz=0.0, n=12, cx=0.0):
    return [P(cx + rx * math.sin(2 * math.pi * i / n), y, cz - rz * math.cos(2 * math.pi * i / n)) for i in range(n)]


def rough(name, bone, mat, c, r, seed):
    rng = np.random.RandomState(seed)
    kk = rng.uniform(0.84, 1.1, 64)
    c = np.asarray(c, float)

    def fn(p, d):
        return c + (p - c) * kk[int(abs(d[0] * 7 + d[1] * 13 + d[2] * 17) * 10) % 64]
    return K.blob(name, bone, mat, c, r, 7, 4, fn=fn)


def body(k):
    v = k['v']
    out = []
    out.append(K.loft('torso', 'body', 'rg', [ell(12.0, 4.0, 2.3), ell(15.0, 4.3, 2.5, -0.2), ell(19.0, 4.6, 2.6, -0.6), ell(23.0, 5.0, 2.8, -1.0), ell(26.2, 3.6, 2.4, -1.2)]))
    out.append(K.loft('belt', 'body', 'ms', [ell(15.6, 4.6, 2.75, -0.25), ell(17.0, 4.7, 2.8, -0.35)]))
    out.append(K.blob('mantle', 'body', 'ms', P(0, 25.8, -0.8), [5.4, 1.5, 3.4], 10, 3))
    # 前と後ろに垂れる苔（下がぎざぎざ）
    for side, z in (('f', -3.2), ('b', 2.2)):
        for j, x in enumerate((-3.6, -1.2, 1.2, 3.6)):
            ln = (3.6, 4.6, 3.2, 4.2)[(j + (side == 'b')) % 4]
            out.append(K.tube('drape_%s%d' % (side, j), 'body', 'ms', [P(x, 24.6, z * 0.85), P(x, 24.6 - ln, z)], [1.3, 0.0], 4, flat=0.3, up=UX, tip1=True))
    if v == 'C':  # 破れた衣から覗くあばら（左の前）
        for j in range(4):
            y = 21.6 - j * 1.4
            out.append(K.tube('rib%d' % j, 'body', 'bn', [P(0.6, y, -2.4), P(2.4, y - 0.3, -2.9), P(3.8, y - 0.6, -2.2)], [0.32, 0.3, 0.28], 4))
    return out


def head(k):
    out = []
    out.append(K.tube('neck', 'head', 'sk', [P(0, 25.0, -1.0), P(0, 27.6, -1.4)], [1.4, 1.3], 6))
    out.append(K.blob('face', 'head', 'sk', P(0, 30.0, -1.6), [2.7, 3.1, 2.7], 8, 5))
    out.append(K.loft('hood', 'head', 'ms', [ell(26.8, 4.0, 3.2, 1.2), ell(29.0, 4.2, 3.6, 0.8), ell(32.4, 4.1, 3.9, 0.4), ell(34.6, 3.0, 3.0, 0.8)],
                      cap1='tip', tip1=P(0, 36.6, 2.4)))
    out.append(K.tube('hood_fringe', 'head', 'ms', [P(-3.6, 32.0, -3.0), P(-1.2, 32.4, -3.6), P(1.2, 32.4, -3.6), P(3.6, 32.0, -3.0)], 0.7, 5, flat=0.6, up=(0, 1, 0)))
    for j, x in enumerate((-2.4, 2.6)):
        out.append(K.tube('strand%d' % j, 'head', 'ms', [P(x, 32.0, -3.4), P(x * 1.05, 28.6, -3.6)], [0.5, 0.0], 4, flat=0.4, up=(0, 0, 1), tip1=True))
    return out


def arms(k):
    v = k['v']
    out = []
    # 左（+X）: 細い灰色の骸の腕
    el = P(6.3, 18.6, 0.0)
    # 付け根は胴の中へ深く（前へ 70° 振っても抜けない）。外套とは重ねない高さ
    out.append(K.tube('arm_l_up', 'left_arm', 'sk', [P(3.4, 23.2, -0.3), P(5.0, 22.6, 0.0), P(5.7, 21.0, 0.0), el], [1.0, 0.95, 0.9, 0.85], 6))
    out.append(K.tube('arm_l_rag', 'left_arm', 'rg', [P(3.8, 23.0, -0.2), P(5.3, 22.6, 0.0), P(5.9, 21.0, 0.0)], [1.3, 1.35, 1.2], 6))
    out.append(K.blob('elbow_l', 'left_forearm', 'sk', el, [0.95, 0.95, 0.95], 6, 3))
    out.append(K.tube('arm_l_low', 'left_forearm', 'sk', [el, P(6.4, 15.0, -0.2), P(6.45, 11.8, -0.3)], [0.8, 0.72, 0.65], 6))
    out.append(K.blob('hand_l', 'left_forearm', 'sk', P(6.5, 10.6, -0.4), [1.1, 1.4, 1.2], 6, 3))
    for j, dz in enumerate((-0.8, 0.0, 0.8)):
        out.append(K.tube('finger%d_l' % j, 'left_forearm', 'sk', [P(6.5, 10.0, -0.4 + dz), P(6.6, 8.4, -0.6 + dz * 1.2)], [0.32, 0.0], 4, tip1=True))
    # 右（-X）: 苔と岩が育って膨れた太い腕
    er = P(-6.4, 18.4, 0.0)
    out.append(K.tube('arm_r_up', 'right_arm', 'ms', [P(-4.2, 23.8, 0.0), P(-5.6, 21.2, 0.0), er], [2.2, 2.5, 2.4], 8))
    out.append(rough('shoulder_rock', 'right_arm', 'st', P(-6.6, 25.6, 0.0), [3.4, 2.8, 3.6], 1))
    out.append(K.blob('shoulder_moss', 'right_arm', 'ms', P(-6.8, 27.8, -0.2), [2.6, 0.9, 2.4], 8, 3))
    if v == 'B':  # 肩の岩に生えた茸
        for j, (x, z, h) in enumerate(((-5.4, -1.2, 2.2), (-7.8, 0.6, 1.6), (-6.4, 1.6, 2.8))):
            out.append(K.tube('shroom%d' % j, 'right_arm', 'bn', [P(x, 27.6, z), P(x - 0.2, 27.6 + h, z)], [0.28, 0.24], 4))
            out.append(K.blob('shroom_cap%d' % j, 'right_arm', 'sp', P(x - 0.2, 27.8 + h, z), [0.9, 0.4, 0.9], 6, 2))
    out.append(K.blob('elbow_r', 'right_forearm', 'ms', er, [2.5, 2.4, 2.6], 8, 4))
    out.append(K.tube('arm_r_low', 'right_forearm', 'ms', [er, P(-6.4, 14.6, -0.2), P(-6.5, 11.2, -0.2)], [2.6, 2.8, 2.9], 8))
    out.append(rough('fist_rock', 'right_forearm', 'st', P(-6.5, 7.8, -0.2), [3.6, 3.4, 3.8], 2))
    out.append(K.blob('fist_moss', 'right_forearm', 'ms', P(-6.5, 11.0, -0.2), [3.1, 1.0, 3.2], 8, 3))
    return out


def pack(k):
    out = []
    out.append(K.blob('sac_big', 'pack', 'sp', P(-0.4, 20.2, 3.6), [3.0, 3.8, 2.6], 9, 5))
    out.append(K.blob('sac_small', 'pack', 'sp', P(3.0, 23.4, 3.2), [1.7, 2.3, 1.7], 8, 4))
    out.append(K.blob('sac_low', 'pack', 'sp', P(-3.0, 15.8, 2.8), [1.5, 1.7, 1.4], 8, 4))
    out.append(K.tube('stem_a', 'pack', 'bn', [P(-0.4, 23.4, 4.4), P(-0.5, 25.0, 4.8)], [0.3, 0.26], 4))
    out.append(K.blob('cap_a', 'pack', 'sp', P(-0.5, 25.2, 4.8), [1.2, 0.45, 1.2], 6, 2))
    return out


def legs(k):
    v = k['v']
    out = []
    for bone in ('leg_l', 'leg_r'):
        s = 1 if PIV[bone][0] > 0 else -1
        sd = '_l' if s > 0 else '_r'
        out.append(K.tube('leg' + sd, bone, 'rg', [P(s * 2.2, 13.6, 0.0), P(s * 2.4, 7.0, -0.3), P(s * 2.4, 1.6, 0.0)], [1.85, 1.6, 1.4], 7))
        out.append(K.blob('knee_moss' + sd, bone, 'ms', P(s * 2.4, 6.8, -0.5), [2.1, 1.1, 2.0], 8, 3))
        out.append(K.blob('foot' + sd, bone, 'sk', P(s * 2.4, 0.8, -0.7), [1.9, 0.9, 2.4], 7, 3, fn=lambda p, d: P(p[0], max(p[1], 0.0), p[2])))
        n = 4 if v == 'B' else 3
        for j in range(n):
            a = math.radians(-150 + j * (300 / (n - 1)) * 0.5 + (40 if s > 0 else -40))
            d = P(math.sin(a), 0, -math.cos(a))
            b0 = P(s * 2.4, 0.5, -0.7) + d * 1.2
            out.append(K.tube('root%d%s' % (j, sd), bone, 'rt', [b0, b0 + d * 1.8 + P(0, -0.2, 0), b0 + d * 3.2 + P(0, -0.35, 0)], [0.4, 0.3, 0.0], 4, flat=0.6, up=(0, 1, 0), tip1=True))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return body(k) + head(k) + arms(k) + pack(k) + legs(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 苔の骸と岩の右腕（ラフ）', 'B': 'B 肩の岩に茸・広い根', 'C': 'C 衣から覗くあばら'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', -35, 15)]
    W, H = 300, 280
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('ABC'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 6.5, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/moss_dead_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='moss_dead')
        print('parts', len(F), 'tris', tri_count(F))
