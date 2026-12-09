# -*- coding: utf-8 -*-
"""乗り物「甲羅の亀」mount_shell_tortoise のメッシュの出発点（12/07。敵の水準へ。道具は lordmesh.py）。

  python -I tools/models/mob/mst_gen.py bb <出力.bbmodel>
形は 12/03 の箱のモデルの大きさと骨のまま。鞍の上面は y 33.0（MountLook.seat 2.013）。
高い丸屋根の甲羅（甲板の継ぎ目は絵で）、縁の張り出し、苔の房と光る胞子、太い象の脚、嘴の頭。前は -Z。
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
GEO = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/mount_shell_tortoise_lowpoly.geo.json'
VIEW_C = (0, 18, -2)
STAGE = 1
SEAT_TOP = 33.0


def P(*a):
    return np.array(a, float)


def skeleton(stage=None):
    bones = json.loads(GEO.read_text(encoding='utf-8'))['minecraft:geometry'][0]['bones']
    return [{'name': b['name'], 'parent': b.get('parent'), 'pivot': [float(x) for x in b.get('pivot', [0, 0, 0])]} for b in bones]


def body_parts():
    out = []
    # 腹甲（淡い平たい板）と、その上の甲羅の丸屋根
    out.append(K.blob('plastron', 'body', 'pl', P(0, 16.2, 0.5), [10.6, 2.4, 13.6], 12, 4))
    def dome(p, d):
        q = p.copy()
        if d[1] < 0:
            q[1] = 19.0 + (q[1] - 19.0) * 0.35           # 下は平ら
        if d[1] > 0.6:
            q[1] -= 0.8 * (d[1] - 0.6)                    # 頂は少し平ら（鞍が乗る）
        return q
    out.append(K.blob('carapace', 'body', 'sh', P(0, 19.0, 0.5), [13.6, 12.4, 15.2], 16, 9, fn=dome))
    # 縁の張り出し（甲羅の裾を一周する平たい輪。前は首の所で上へ反る）
    def rimfn(p, d):
        q = p.copy()
        if d[2] < -0.85:
            q[1] += 1.4 * (-d[2] - 0.85) / 0.15        # 前は首の所で上へ反る
        return q
    out.append(K.blob('rim', 'body', 'sh', P(0, 19.4, 0.5), [15.0, 1.5, 16.6], 16, 4, fn=rimfn))
    # 鞍（濃い革）と前後の反り。上面 = SEAT_TOP
    out.append(K.blob('saddle', 'body', 'le', P(0, SEAT_TOP - 1.0, 1.4), [5.8, 1.0, 4.6], 10, 4))
    out.append(K.tube('pommel', 'body', 'le', [P(0, SEAT_TOP - 0.7, -2.6), P(0, SEAT_TOP + 0.9, -3.0)], [1.3, 0.9], 6))
    out.append(K.tube('cantle', 'body', 'le', [P(-4.2, SEAT_TOP - 0.5, 5.4), P(0, SEAT_TOP + 0.8, 5.9), P(4.2, SEAT_TOP - 0.5, 5.4)], [0.8, 1.0, 0.8], 5))
    out.append(K.blob('saddlecloth', 'body', 'cl', P(0, 30.8, 1.4), [7.4, 1.4, 5.8], 12, 4))
    # 苔の房（甲羅の肩に 4 つ、左右で違う所）と、その中の光る胞子
    for i, (c, r) in enumerate(((P(-10.0, 25.4, -4.0), [3.0, 1.6, 4.4]), (P(10.6, 24.6, 7.4), [3.0, 1.6, 4.6]), (P(5.6, 29.4, -7.2), [2.6, 1.2, 2.6]),
                                (P(-6.0, 29.6, 8.2), [2.4, 1.1, 2.8]))):
        out.append(K.blob('moss_%d' % i, 'body', 'mo', c, r, 8, 4))
    for i, c in enumerate((P(-11.2, 26.4, -6.4), P(-9.4, 26.6, -1.8), P(11.6, 25.6, 5.2), P(10.2, 25.8, 9.8), P(6.0, 30.4, -8.0), P(-6.4, 30.5, 9.6))):
        out.append(K.blob('spore_%d' % i, 'body', 'gl', c, [0.6, 0.5, 0.6], 5, 3))
    return out


def head_parts():
    out = []
    out.append(K.tube('neck', 'neck', 'sk', [P(0, 15.0, -10.0), P(0, 15.8, -15.0), P(0, 17.0, -19.6), P(0, 17.6, -22.0)], [3.9, 3.5, 3.1, 2.8], 9))
    def fn(p, d):
        q = p.copy()
        if d[2] < -0.3 and d[1] < 0.2:
            q[2] -= 0.6 * (-d[2])
        return q
    out.append(K.blob('skull', 'head', 'sk', P(0, 18.2, -23.2), [3.6, 3.2, 3.6], 10, 7, fn=fn))
    # 嘴: 上嘴が下へ鉤に曲がる（角の色）
    out.append(K.tube('beak', 'head', 'bk', [P(0, 18.2, -25.6), P(0, 17.2, -27.8), P(0, 15.4, -28.4)], [2.2, 1.6, 0.0], 7, tip1=True))
    out.append(K.blob('chin', 'head', 'bk', P(0, 15.2, -25.6), [2.0, 1.0, 2.0], 7, 4))
    # 額の甲板（甲羅と同じ）
    out.append(K.blob('crown', 'head', 'sh', P(0, 20.6, -23.4), [3.4, 0.9, 2.6], 8, 3))
    for s in (-1, 1):
        out.append(K.blob('eye_%s' % ('l' if s < 0 else 'r'), 'head', 'ey', P(3.3 * s, 18.8, -24.4), [0.6, 0.8, 0.9], 6, 4))
    return out


def tail_parts():
    return [K.tube('tail', 'tail', 'sk', [P(0, 16.0, 9.6), P(0, 14.4, 15.4), P(0, 12.6, 19.2)], [2.4, 1.5, 0.0], 7, tip1=True)]


def leg_parts():
    out = []
    for nm, x, z, kx, kz in (('fl', 8.4, -9.6, 9.4, -10.4), ('fr', -8.4, -9.6, -9.4, -10.4), ('bl', 8.4, 9.6, 9.4, 10.4), ('br', -8.4, 9.6, -9.4, 10.4)):
        up, lo = 'leg_' + nm, 'leg_' + nm + '_lo'
        s = np.sign(x)
        out.append(K.tube('upper_' + nm, up, 'sk', [P(x * 0.75, 15.2, z), P(x + 0.8 * s, 11.6, z - 0.2), P(kx, 8.8, kz)], [3.6, 3.4, 3.4], 9))
        # 下: 太い柱の脚に、甲羅と同じ色の鱗板が前に付く
        out.append(K.tube('lower_' + nm, lo, 'sk', [P(kx, 9.6, kz), P(kx, 5.6, kz), P(kx, 2.4, kz - 0.2)], [3.5, 3.4, 3.7], 9))
        out.append(K.blob('scute_' + nm, lo, 'sh', P(kx + 0.6 * s, 6.8, kz - 3.0), [2.2, 2.6, 0.9], 6, 4))
        out.append(K.blob('foot_' + nm, lo, 'sk', P(kx, 1.2, kz - 0.4), [3.8, 1.2, 4.0], 10, 4))
        for j, dx in enumerate((-2.0, 0.0, 2.0)):
            b0 = P(kx + dx, 1.0, kz - 3.6)
            out.append(K.tube('claw_%s%d' % (nm, j), lo, 'bk', [b0 + P(0, 0.2, 0.6), b0 + P(dx * 0.3, -0.6, -1.4)], [0.6, 0.0], 4, tip1=True))
    return out


def build(v=None, stage=None):
    return body_parts() + head_parts() + tail_parts() + leg_parts()


def tri_count(F):
    return sum(len(p.tris()) for p in F)


if __name__ == '__main__':
    if sys.argv[1] == 'bb':
        F = build()
        K.to_bb(F, skeleton(), sys.argv[2], name='mount_shell_tortoise')
        print('parts', len(F), 'tris', tri_count(F))
