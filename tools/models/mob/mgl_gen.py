# -*- coding: utf-8 -*-
"""乗り物「大蜥蜴」mount_great_lizard のメッシュの出発点（12/07。敵の水準へ。道具は lordmesh.py）。

  python -I tools/models/mob/mgl_gen.py bb <出力.bbmodel>
形は 12/03 の箱のモデルの大きさと骨のまま。鞍の上面は y 25.0（MountLook.seat 1.512）。
低く平たい胴、横へ張り出して下へ折れる脚、重い顎、背の黄色い鱗の稜（鞍の前後だけ）、3 節の太い尾。前は -Z。
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
GEO = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/mount_great_lizard_lowpoly.geo.json'
VIEW_C = (0, 18, -2)
STAGE = 1
SEAT_TOP = 25.0


def P(*a):
    return np.array(a, float)


def skeleton(stage=None):
    bones = json.loads(GEO.read_text(encoding='utf-8'))['minecraft:geometry'][0]['bones']
    return [{'name': b['name'], 'parent': b.get('parent'), 'pivot': [float(x) for x in b.get('pivot', [0, 0, 0])]} for b in bones]


def body_parts():
    out = []
    # 胴: 横に広く上下に平たい。腹は地面へ垂れる
    def fn(p, d):
        q = p.copy()
        if d[1] > 0.3:
            q[1] -= 0.8 * d[1] * abs(d[0])           # 背の両肩が落ちて、稜が立つ
        return q
    out.append(K.blob('torso', 'body', 'sc', P(0, 19.4, -3.0), [7.0, 5.6, 13.0], 12, 8, fn=fn))
    out.append(K.blob('hips', 'body', 'sc', P(0, 19.0, 6.4), [6.6, 5.0, 4.6], 10, 6))
    # 鞍（焦げ茶の革）と黄銅の縁。上面 = SEAT_TOP
    out.append(K.blob('saddle', 'body', 'le', P(0, SEAT_TOP - 1.0, -3.8), [5.4, 1.0, 4.4], 10, 4))
    out.append(K.tube('pommel', 'body', 'le', [P(0, SEAT_TOP - 0.7, -7.6), P(0, SEAT_TOP + 0.9, -8.0)], [1.3, 0.9], 6))
    out.append(K.tube('cantle', 'body', 'le', [P(-4.0, SEAT_TOP - 0.5, -0.4), P(0, SEAT_TOP + 0.8, 0.1), P(4.0, SEAT_TOP - 0.5, -0.4)], [0.8, 1.0, 0.8], 5))
    out.append(K.blob('saddlecloth', 'body', 'cl', P(0, 23.6, -3.8), [6.8, 1.4, 5.0], 12, 4))
    out.append(K.tube('girth', 'body', 'le', [P(-6.9, 23.0, -3.6), P(-7.4, 18.0, -3.6), P(-5.0, 14.0, -3.6), P(0, 13.4, -3.6), P(5.0, 14.0, -3.6), P(7.4, 18.0, -3.6), P(6.9, 23.0, -3.6)],
                      [0.5] * 7, 5, flat=0.5))
    # 背の稜: 鞍の前と後ろに、黄色い三角の鱗板（前後に寝かせる）
    for i, (z, h) in enumerate(((-15.0, 2.2), (-11.6, 2.6), (3.6, 2.8), (7.4, 2.4), (11.0, 2.0))):
        y0 = 24.2 if z < 0 else 23.6
        out.append(K.tube('ridge_%d' % i, 'body', 'ri', [P(0, y0 - 1.2, z + 0.6), P(0, y0 + h * 0.5, z), P(0, y0 + h, z + 0.9)], [1.3, 0.9, 0.0], 4, flat=0.4, tip1=True))
    return out


def head_parts():
    out = []
    out.append(K.tube('neck', 'neck', 'sc', [P(0, 19.8, -14.0), P(0, 20.6, -18.6), P(0, 21.6, -23.4), P(0, 22.0, -25.6)], [5.4, 4.8, 4.3, 3.8], 10))
    out.append(K.tube('neck_ridge', 'neck', 'ri', [P(0, 24.4, -15.6), P(0, 26.0, -18.8), P(0, 26.6, -22.6)], [1.0, 0.8, 0.0], 4, flat=0.4, tip1=True))
    # 頭: 平たい鉄床形。目の上が張り出す
    def fn(p, d):
        q = p.copy()
        if d[2] < -0.3:
            q[0] *= 1.0 - 0.18 * (-d[2])
        return q
    out.append(K.blob('skull', 'head', 'sc', P(0, 22.6, -27.6), [4.6, 3.4, 5.4], 10, 7, fn=fn))
    out.append(K.blob('snout', 'head', 'sc', P(0, 21.6, -33.0), [3.2, 2.2, 3.6], 9, 5))
    for s in (-1, 1):
        sd = 'l' if s < 0 else 'r'
        out.append(K.blob('brow_' + sd, 'head', 'ri', P(3.4 * s, 25.0, -27.6), [1.5, 0.9, 2.2], 6, 3))
        out.append(K.blob('eye_' + sd, 'head', 'ey', P(4.2 * s, 23.6, -27.2), [0.7, 0.9, 1.0], 6, 4))
        out.append(K.blob('nostril_' + sd, 'head', 'no', P(1.5 * s, 22.9, -36.0), [0.5, 0.4, 0.5], 5, 3))
    # 下顎（顎の骨）: 黄色い喉、上へ並ぶ歯
    out.append(K.blob('jaw', 'jaw', 'be', P(0, 18.8, -29.8), [3.6, 1.6, 5.8], 10, 5))
    for i, x in enumerate((-2.4, -0.8, 0.8, 2.4)):
        out.append(K.tube('tooth_%d' % i, 'jaw', 'te', [P(x, 19.6, -34.0 + abs(x) * 0.4), P(x, 21.0, -34.2 + abs(x) * 0.4)], [0.45, 0.0], 4, tip1=True))
    return out


def tail_parts():
    out = []
    out.append(K.tube('tail1', 'tail', 'sc', [P(0, 19.2, 7.0), P(0, 18.4, 11.6), P(0, 17.2, 16.6)], [5.0, 4.2, 3.4], 10))
    out.append(K.tube('tail2', 'tail2', 'sc', [P(0, 17.4, 15.6), P(0, 16.4, 21.0), P(0, 15.6, 25.8)], [3.5, 2.7, 2.1], 8))
    out.append(K.tube('tail3', 'tail3', 'sc', [P(0, 15.8, 25.0), P(0, 14.8, 29.6), P(0, 14.2, 34.6)], [2.2, 1.3, 0.0], 7, tip1=True))
    for i, (bone, z, y, h) in enumerate((('tail', 12.2, 22.2, 1.6), ('tail2', 19.0, 19.6, 1.3), ('tail2', 23.6, 18.0, 1.0), ('tail3', 28.4, 16.2, 0.8))):
        out.append(K.tube('tail_ridge_%d' % i, bone, 'ri', [P(0, y - 1.0, z + 0.5), P(0, y + h, z + 0.9)], [0.9, 0.0], 4, flat=0.4, tip1=True))
    return out


def leg_parts():
    out = []
    for nm, x, z, kx, kz in (('fl', 4.6, -13.6, 10.0, -14.6), ('fr', -4.6, -13.6, -10.0, -14.6), ('bl', 4.6, 3.6, 10.2, 3.0), ('br', -4.6, 3.6, -10.2, 3.0)):
        up, lo = 'leg_' + nm, 'leg_' + nm + '_lo'
        s = np.sign(x)
        fr = nm[0] == 'f'
        top = P(x * 0.6, 18.4, z)
        knee = P(kx, 12.4, kz)
        # 12/15 作り直し: 太さの変わらない棒が真下へ下りる机の脚だったので、蜥蜴の這う脚にした。
        # 上: 肩（腰）の筋の瘤が胴の脇から張り出し、肘（膝）へ細る。後ろ脚の腿は前より太い
        out.append(K.tube('upper_' + nm, up, 'sc', [top, P(x + 2.4 * s, 17.3, z - 0.3), P(kx - 1.7 * s, 14.8, kz), knee + P(0.6 * s, 0.4, 0)],
                          [3.7, 3.5, 2.8, 2.3] if fr else [4.4, 4.1, 3.1, 2.5], 8))
        # 肘は後ろへ、膝は前へ尖る（関節の向きで前脚と後ろ脚が見分けられる）
        out.append(K.blob('elbow_' + nm, lo, 'sc', knee + P(0.5 * s, 0.4, 0.7 if fr else -0.7), [2.3, 2.1, 2.6], 8, 5))
        # 下: 肘から外・前（後ろ脚は外・後ろ）へ斜めに下り、手首で細る
        wrist = P(kx + 1.5 * s, 2.7, kz + (-1.7 if fr else 1.3))
        out.append(K.tube('fore_' + nm, lo, 'sc', [knee + P(0, -0.4, 0), P(kx + 1.0 * s, 7.3, kz + (-0.5 if fr else 1.0)), wrist], [2.5, 2.05, 1.3], 7))
        # 足: 平たく広い掌を外へ 18 度開き、4 本の長い指を扇に広げる。爪は長く下へ曲がる
        fc = wrist + P(0.3 * s, -1.6, -1.2)
        out.append(K.blob('foot_' + nm, lo, 'sc', fc, [2.4, 0.95, 2.7], 8, 4))
        for j, (deg, ln) in enumerate(((-46, 2.0), (-15, 2.7), (15, 2.9), (46, 2.3))):
            t = math.radians(deg * s + 18 * s)
            dv = P(math.sin(t), 0, -math.cos(t))
            b0 = fc + dv * 1.5 + P(0, 0.05, 0)
            tip = b0 + dv * ln + P(0, -0.25, 0)
            out.append(K.tube('toe_%s%d' % (nm, j), lo, 'sc', [b0, tip], [0.72, 0.5], 5))
            out.append(K.tube('claw_%s%d' % (nm, j), lo, 'te', [tip - dv * 0.2, tip + dv * 1.3 + P(0, -0.55, 0)], [0.48, 0.0], 4, tip1=True))
    return out


HAND = ROOT / 'tools/sources/mount_great_lizard_mesh/hand_1215.json'   # Blockbench で動かした頂点の位置（正本 mgl_hand1 + mgl_legs_hand1 と同じ）


def build(v=None, stage=None):
    F = body_parts() + head_parts() + tail_parts() + leg_parts()
    # 12/15: Blockbench の手直しを表から入れ、設計と正本の差を 0 にする（設計から作り直しても手直しが残る）。
    # 形を変えて頂点の数が変わった部品は表と合わないので止まる（その部品の行を表から消して、手直しをやり直す）
    if HAND.exists():
        tab = json.loads(HAND.read_text(encoding='utf-8'))
        for p in F:
            t = tab.get(p.name)
            if t:
                assert t['n'] == len(p.V) and abs(t['s'] - float(np.abs(p.V).sum())) < 0.02, 'hand_1215.json: %s の頂点の数が違う' % p.name
                for i, x, y, z in t['v']:
                    p.V[int(i)] = (x, y, z)
    return F


def tri_count(F):
    return sum(len(p.tris()) for p in F)


if __name__ == '__main__':
    if sys.argv[1] == 'bb':
        F = build()
        K.to_bb(F, skeleton(), sys.argv[2], name='mount_great_lizard')
        print('parts', len(F), 'tris', tri_count(F))
