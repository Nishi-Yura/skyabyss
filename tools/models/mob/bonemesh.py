# -*- coding: utf-8 -*-
"""骸の兵（bone_bowman・bone_footman・bone_standard など、bone_kit.py の体を使う兵）に共通のメッシュの体（12/04）。

箱の版（bone_kit.py）と同じ骨の座標で、人の骨組みを低ポリで組む: 頭骨（目の穴の奥に青白い火）・下あご・首の骨・背骨・
あばら（背骨から前の胸骨へ回る 3 対の弧）・骨盤・鎖骨・上腕・肘の節・前腕・手・大腿・膝・脛・足。
s は骨の座標の倍率（旗手は 1.15）。前は -Z、左は +X。兵ごとの兜・鎧・持ち物は各 <short>_gen.py で足す。
材質: bn 骨 / dk 穴の奥 / gl 目の火。
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402


def P(*a):
    return np.array(a, float)


def body(s=1.0, ribs=True, skull=True):
    def S(*a):
        return P(*a) * s
    out = []
    # 頭
    if skull:
        out.append(K.blob('skull', 'head', 'bn', S(0, 28.6, -0.2), [3.1 * s, 3.3 * s, 3.3 * s], 7, 4))
        out.append(K.tube('face', 'head', 'bn', [S(0, 26.0, -1.2), S(0, 25.6, -3.0)], [2.4 * s, 2.0 * s], 6, flat=0.7, up=(1, 0, 0)))
        for x in (-1, 1):
            out.append(K.blob('socket%d' % (x > 0), 'head', 'dk', S(x * 1.25, 28.2, -3.05), [0.95 * s, 0.85 * s, 0.6 * s], 5, 3))
            out.append(K.blob('eyefire%d' % (x > 0), 'head', 'gl', S(x * 1.2, 28.1, -3.3), [0.5 * s, 0.5 * s, 0.3 * s], 4, 2))
        out.append(K.tube('nose_hole', 'head', 'dk', [S(0, 27.0, -3.0), S(0, 26.3, -3.25)], [0.45 * s, 0.2 * s], 3))
        out.append(K.tube('jaw', 'head', 'bn', [S(0, 25.0, 0.6), S(0, 24.4, -1.8), S(0, 24.6, -3.2)], [2.2 * s, 2.3 * s, 1.8 * s], 6, flat=0.45, up=(1, 0, 0)))
        out.append(K.tube('teeth', 'head', 'bn', [S(0, 25.4, -2.6), S(0, 25.4, -3.4)], [1.6 * s, 1.5 * s], 6, flat=0.35, up=(1, 0, 0)))
    out.append(K.tube('neck', 'body', 'bn', [S(0, 22.4, 0.4), S(0, 25.4, 0.2)], [0.75 * s, 0.7 * s], 5))
    # 背骨と骨盤
    out.append(K.tube('spine', 'body', 'bn', [S(0, 11.6, 0.6), S(0, 15.0, 0.9), S(0, 19.0, 0.9), S(0, 22.8, 0.4)], [0.8 * s, 0.75 * s, 0.75 * s, 0.75 * s], 5))
    out.append(K.tube('pelvis', 'body', 'bn', [S(0, 10.6, 0.0), S(0, 11.6, 0.0), S(0, 12.8, 0.2)], [2.6 * s, 3.1 * s, 2.0 * s], 7, flat=0.5, up=(1, 0, 0)))
    if ribs:
        out.append(K.tube('sternum', 'body', 'bn', [S(0, 16.4, -1.7), S(0, 20.6, -1.9)], [0.55 * s, 0.6 * s], 4, flat=0.5, up=(1, 0, 0)))
        for i, (y, w) in enumerate(((20.0, 3.2), (18.4, 3.3), (16.8, 2.9))):
            for x in (-1, 1):
                pts = [S(0, y + 0.2, 1.0), S(x * w * 0.8, y + 0.1, 1.2), S(x * w, y - 0.4, -0.2), S(x * w * 0.7, y - 0.8, -1.5), S(x * 0.4, y - 0.6, -1.8)]
                out.append(K.tube('rib%d%s' % (i, 'l' if x > 0 else 'r'), 'body', 'bn', pts, [0.42 * s] * 5, 4, phase=math.pi / 4))
    # 鎖骨・腕
    for x, arm, fore in ((1, 'left_arm', 'left_forearm'), (-1, 'right_arm', 'right_forearm')):
        out.append(K.tube('clav%d' % (x > 0), 'body', 'bn', [S(0, 22.2, -0.4), S(x * 5.9, 22.2, 0.0)], [0.5 * s, 0.62 * s], 4))
        out.append(K.blob(arm + '_head', arm, 'bn', S(x * 5.4, 22.0, 0.0), [0.95 * s, 0.95 * s, 0.95 * s], 5, 3))
        out.append(K.tube(arm + '_hum', arm, 'bn', [S(x * 5.5, 22.2, 0.0), S(x * 5.7, 16.6, 0.0)], [0.62 * s, 0.55 * s], 5))
        out.append(K.blob(arm + '_elbow', arm, 'bn', S(x * 5.7, 16.6, 0.0), [0.85 * s, 0.8 * s, 0.85 * s], 5, 3))
        out.append(K.tube(fore + '_rad', fore, 'bn', [S(x * 5.75, 17.0, 0.0), S(x * 5.8, 11.2, 0.0)], [0.5 * s, 0.45 * s], 5))
        out.append(K.blob(fore + '_hand', fore, 'bn', S(x * 5.8, 10.4, 0.0), [0.85 * s, 1.0 * s, 0.95 * s], 5, 3))
        for j, dz in enumerate((-0.6, 0.0, 0.6)):  # 骨の指
            out.append(K.tube(fore + '_f%d' % j, fore, 'bn', [S(x * 5.8, 9.8, dz), S(x * 5.85, 8.4, dz * 1.2)], [0.2 * s, 0.15 * s], 3))
    # 脚
    for x, leg in ((1, 'leg_l'), (-1, 'leg_r')):
        out.append(K.blob(leg + '_hip', leg, 'bn', S(x * 2.1, 11.2, 0.0), [0.9 * s, 0.9 * s, 0.9 * s], 5, 3))
        out.append(K.tube(leg + '_femur', leg, 'bn', [S(x * 2.1, 11.6, 0.0), S(x * 2.1, 6.0, 0.0)], [0.7 * s, 0.6 * s], 5))
        out.append(K.blob(leg + '_knee', leg, 'bn', S(x * 2.1, 5.9, -0.1), [1.0 * s, 0.85 * s, 0.95 * s], 5, 3))
        out.append(K.tube(leg + '_tibia', leg, 'bn', [S(x * 2.1, 6.0, 0.0), S(x * 2.1, 1.2, 0.0)], [0.6 * s, 0.5 * s], 5))
        out.append(K.tube(leg + '_foot', leg, 'bn', [S(x * 2.1, 1.0, 0.8), S(x * 2.1, 0.6, -1.0), S(x * 2.1, 0.4, -2.4)], [0.8 * s, 0.9 * s, 0.6 * s], 5, flat=0.5, up=(1, 0, 0)))
    return out


def bone_paint(pal, X, n, d, p, lv_fn):
    """骨の材質の共通の絵: 骨の縁は明るく、節（blob）の真ん中は暗い輪。黄ばみの斑は上向きの面に。"""
    ramp = pal['bn']
    lv = np.full(len(X), lv_fn(n, len(ramp), 0.0))
    lv = np.where(d < 0.2, lv + 1, lv)
    if p.name.startswith('rib'):
        lv = np.where(n[1] > 0.3, lv + 1, lv)
    col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
    stain = (n[1] > 0.5) & (((np.round(X[:, 0] * 1.4) + np.round(X[:, 2] * 1.4)) % 4) == 0)
    col[stain] = np.array(pal['stain'])
    return col
