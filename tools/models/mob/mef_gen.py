# -*- coding: utf-8 -*-
"""乗り物「余燼の狐」mount_ember_fox のメッシュの出発点（12/07。敵の水準へ。道具は lordmesh.py）。

  python -I tools/models/mob/mef_gen.py bb <出力.bbmodel>
形は 12/03 の箱のモデルの大きさと骨のまま。鞍の上面は y 26.0（MountLook.seat 1.575）。
細身の胴、尖った鼻面と大きな耳、首の白い襟毛、3 本の太い尾（先が燠の炎になって光る）。前は -Z。
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
GEO = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/mount_ember_fox_lowpoly.geo.json'
VIEW_C = (0, 22, 0)
STAGE = 1
SEAT_TOP = 26.0


def P(*a):
    return np.array(a, float)


def skeleton(stage=None):
    bones = json.loads(GEO.read_text(encoding='utf-8'))['minecraft:geometry'][0]['bones']
    return [{'name': b['name'], 'parent': b.get('parent'), 'pivot': [float(x) for x in b.get('pivot', [0, 0, 0])]} for b in bones]


def body_parts():
    out = []
    def fn(p, d):
        q = p.copy()
        if d[2] > 0.3 and d[1] < 0:
            q[1] += 1.4 * d[2] * (-d[1])              # 腹が腰へ締まる
        if d[2] < 0 and d[1] < 0:
            q[1] -= 0.8 * (-d[2]) * (-d[1])           # 胸が深い
        return q
    out.append(K.blob('torso', 'body', 'fu', P(0, 21.0, -1.0), [5.4, 5.0, 12.2], 12, 8, fn=fn))
    # 首の白い襟毛（胸の前へふくらむ）
    def ruff(p, d):
        a = np.arctan2(d[0], d[1])
        return p + d * 0.5 * (0.5 + 0.5 * np.cos(a * 6)) * max(0.0, -d[2])
    out.append(K.blob('ruff', 'body', 'cr', P(0, 23.0, -11.4), [5.0, 4.6, 3.6], 12, 6, fn=ruff))
    # 鞍（濃い革）。上面 = SEAT_TOP
    out.append(K.blob('saddle', 'body', 'le', P(0, SEAT_TOP - 1.0, 1.0), [5.2, 1.0, 4.4], 10, 4))
    out.append(K.tube('pommel', 'body', 'le', [P(0, SEAT_TOP - 0.7, -2.8), P(0, SEAT_TOP + 0.9, -3.2)], [1.2, 0.85], 6))
    out.append(K.tube('cantle', 'body', 'le', [P(-3.8, SEAT_TOP - 0.5, 4.8), P(0, SEAT_TOP + 0.8, 5.3), P(3.8, SEAT_TOP - 0.5, 4.8)], [0.8, 1.0, 0.8], 5))
    out.append(K.blob('saddlecloth', 'body', 'cl', P(0, 24.6, 1.0), [6.0, 1.3, 5.4], 12, 4))
    out.append(K.tube('girth', 'body', 'le', [P(-5.8, 24.0, 1.2), P(-6.0, 19.0, 1.2), P(-3.6, 16.0, 1.2), P(0, 15.6, 1.2), P(3.6, 16.0, 1.2), P(6.0, 19.0, 1.2), P(5.8, 24.0, 1.2)],
                      [0.5] * 7, 5, flat=0.5))
    return out


def head_parts():
    out = []
    out.append(K.tube('neck', 'neck', 'fu', [P(0, 23.0, -9.6), P(0, 26.2, -13.2), P(0, 28.6, -16.6)], [3.8, 3.3, 3.0], 9))
    def fn(p, d):
        q = p.copy()
        if abs(d[0]) > 0.5 and d[1] < 0.2:
            q[0] += 0.9 * np.sign(d[0]) * (abs(d[0]) - 0.5)     # 頬の毛が横へ張る
        return q
    out.append(K.blob('skull', 'head', 'fu', P(0, 28.8, -17.6), [3.8, 3.2, 3.4], 10, 7, fn=fn))
    out.append(K.tube('snout', 'head', 'fu', [P(0, 28.2, -19.6), P(0, 27.6, -23.0), P(0, 27.4, -26.0)], [2.2, 1.5, 0.9], 8))
    out.append(K.blob('nose', 'head', 'no', P(0, 27.7, -26.2), [0.8, 0.7, 0.6], 6, 4))
    out.append(K.blob('cheek', 'head', 'cr', P(0, 26.4, -20.6), [2.4, 1.2, 2.8], 8, 4))   # 口元の白
    for s in (-1, 1):
        out.append(K.blob('eye_%s' % ('l' if s < 0 else 'r'), 'head', 'ey', P(2.9 * s, 29.4, -19.8), [0.6, 0.6, 0.9], 6, 4))
    return out


def ear_parts():
    out = []
    for s, bone in ((1, 'ear_l'), (-1, 'ear_r')):
        b0 = P(2.4 * s, 31.4, -17.6)
        out.append(K.tube('ear_' + bone[-1], bone, 'fu', [b0, b0 + P(1.0 * s, 3.4, 0.0), b0 + P(1.6 * s, 6.6, 0.3)], [1.9, 1.4, 0.0], 4, flat=0.5, tip1=True))
    return out


def tail_parts():
    """3 本の尾: 付け根は細く、中ほどで太くふくらみ、先は炎の舌（光る）。"""
    out = []
    spec = (('c', 'tail_c', 'tail_c2', P(0, 23.0, 10.6), P(0, 32.0, 21.0), P(0, 37.0, 26.4)),
            ('l', 'tail_l', 'tail_l2', P(1.2, 23.0, 10.6), P(9.4, 28.2, 20.6), P(13.4, 31.8, 25.4)),
            ('r', 'tail_r', 'tail_r2', P(-1.2, 23.0, 10.6), P(-9.4, 28.2, 20.6), P(-13.4, 31.8, 25.4)))
    for sd, b1, b2, a, m, t in spec:
        root = a + (a - m) * 0.12
        out.append(K.tube('tail_%s1' % sd, b1, 'fu', [root, (root + m) / 2, m + (m - a) * 0.08], [2.0, 3.2, 3.9], 8))
        mid = (m + t) / 2
        out.append(K.tube('tail_%s2' % sd, b2, 'tf', [m - (m - a) * 0.12, mid, t], [4.0, 3.6, 2.2], 8))
        tip = t + (t - m) * 0.55 + P(0, 1.2, 0)
        out.append(K.tube('flame_%s' % sd, b2, 'gl', [t - (t - m) * 0.15, (t + tip) / 2, tip], [2.4, 1.4, 0.0], 6, tip1=True))
    return out


def leg_parts():
    out = []
    for nm, x, z, zk in (('fl', 3.2, -11.4, -11.8), ('fr', -3.2, -11.4, -11.8), ('bl', 3.2, 7.4, 10.0), ('br', -3.2, 7.4, 10.0)):
        up, lo = 'leg_' + nm, 'leg_' + nm + '_lo'
        back = nm[0] == 'b'
        top = P(x, 22.6, z)
        knee = P(x, 10.2, zk)
        mid = P(x * 1.05, 16.6, z + (2.4 if back else -0.2))
        out.append(K.tube('thigh_' + nm, up, 'fu', [top, mid, knee + P(0, 1.0, 0)], [3.0 if back else 2.4, 2.1, 1.4], 8))
        # 下: 黒い靴下の脛と足
        out.append(K.tube('shin_' + nm, lo, 'so', [knee + P(0, 1.2, 0), knee + P(0, -4.6, -0.1), P(x, 1.2, zk - 0.3)], [1.4, 1.1, 1.3], 6))
        out.append(K.blob('paw_' + nm, lo, 'so', P(x, 0.9, zk - 0.6), [1.6, 0.9, 2.0], 7, 4))
    return out


HAND = ROOT / 'tools/sources/mount_ember_fox_mesh/hand_1215.json'   # Blockbench で動かした頂点の位置（正本 mef_hand1 と同じ）


def build(v=None, stage=None):
    F = body_parts() + head_parts() + ear_parts() + tail_parts() + leg_parts()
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
        K.to_bb(F, skeleton(), sys.argv[2], name='mount_ember_fox')
        print('parts', len(F), 'tris', tri_count(F))
