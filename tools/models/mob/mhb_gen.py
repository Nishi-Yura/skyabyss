# -*- coding: utf-8 -*-
"""乗り物「角の荷獣」mount_horn_beast のメッシュの出発点（12/07。敵の水準へ。道具は lordmesh.py）。

  python -I tools/models/mob/mhb_gen.py bb <出力.bbmodel>
  python -I tools/models/mob/lordmesh.py mount_horn_beast make <書き出し.bbmodel> <作業>
形は 12/03 の箱のモデル（geo/entity/mount_horn_beast_lowpoly.geo.json の箱）の大きさと骨のまま、低ポリの塊に彫り直す。
鞍の上面は y 32.4（MountLook.seat 1.975 = (ytop - 0.8) / 16）。乗る人の位置が変わらないように、鞍の上面はこの高さに保つ。
前は -Z。骨: root / body / neck / head / ear_l・ear_r / tail / leg_*（上）・leg_*_lo（下）。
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
GEO = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/mount_horn_beast_lowpoly.geo.json'
VIEW_C = (0, 24, -6)
STAGE = 1
SEAT_TOP = 32.4


def P(*a):
    return np.array(a, float)


def skeleton(stage=None):
    bones = json.loads(GEO.read_text(encoding='utf-8'))['minecraft:geometry'][0]['bones']
    return [{'name': b['name'], 'parent': b.get('parent'), 'pivot': [float(x) for x in b.get('pivot', [0, 0, 0])]} for b in bones]


def _h(i, j, s=0):
    x = math.sin(i * 12.9898 + j * 78.233 + s * 37.719) * 43758.5453
    return (x - math.floor(x)) * 2 - 1


def body_parts():
    out = []
    # 胴: 前が高く厚い樽（肩の瘤へ盛り上がる）、腹は少し垂れる
    c = P(0, 24.2, -1.0)
    def fn(p, d):
        q = p.copy()
        if d[2] < 0 and d[1] > 0:
            q[1] += 2.2 * d[1] * (-d[2])          # 肩が高い
        if d[1] < -0.3:
            q[1] -= 0.8 * (-d[1])                 # 腹の垂れ
        return q + d * 0.18 * _h(int(round(d[0] * 3)), int(round(d[1] * 3)), int(round(d[2] * 3)))
    out.append(K.blob('torso', 'body', 'fu', c, [8.0, 7.4, 14.6], 12, 8, fn=fn))
    # 肩の瘤のたてがみ（濃い毛）: 首の付け根から背の前へ
    out.append(K.blob('mane', 'body', 'ma', P(0, 31.4, -11.0), [4.2, 2.8, 5.8], 9, 6))
    # 鞍の下の布（左右に垂れる。差し色の朱）
    out.append(K.blob('blanket', 'body', 'cl', P(0, 29.6, 2.8), [8.7, 3.6, 5.6], 12, 6))
    # 鞍（革）: 上面 = SEAT_TOP。前後の反り（前橋・後橋）
    out.append(K.blob('saddle', 'body', 'le', P(0, SEAT_TOP - 1.0, 2.8), [6.4, 1.0, 5.0], 10, 4))
    out.append(K.tube('pommel', 'body', 'le', [P(0, SEAT_TOP - 0.6, -1.6), P(0, SEAT_TOP + 1.2, -2.0)], [1.6, 1.1], 6))
    out.append(K.tube('cantle', 'body', 'le', [P(-4.6, SEAT_TOP - 0.4, 7.4), P(0, SEAT_TOP + 1.0, 7.9), P(4.6, SEAT_TOP - 0.4, 7.4)], [0.9, 1.1, 0.9], 5))
    # 腹帯（革）と真鍮の留め金
    out.append(K.tube('girth', 'body', 'le', [P(-8.2, 29.0, 2.6), P(-8.4, 23.0, 2.4), P(-6.2, 17.6, 2.2), P(0, 16.4, 2.2), P(6.2, 17.6, 2.2), P(8.4, 23.0, 2.4), P(8.2, 29.0, 2.6)],
                      [0.6] * 7, 5, flat=0.5))
    for s in (-1, 1):
        out.append(K.blob('buckle_%s' % ('l' if s < 0 else 'r'), 'body', 'me', P(8.6 * s, 24.0, 2.4), [0.5, 1.1, 1.0], 5, 3))
    # 尾の付け根の盛り上がり（尻）
    out.append(K.blob('rump', 'body', 'fu', P(0, 26.0, 10.0), [6.6, 6.0, 4.6], 10, 6))
    return out


def head_parts():
    out = []
    # 首: 胴の肩から頭へ（太く低い）
    out.append(K.tube('neck', 'neck', 'fu', [P(0, 26.6, -10.0), P(0, 29.6, -15.5), P(0, 32.4, -20.0), P(0, 33.4, -23.4)], [4.9, 4.4, 3.9, 3.4], 9))   # 頭の中まで沈める（頭は首の子）
    out.append(K.blob('dewlap', 'neck', 'fu', P(0, 26.8, -16.0), [2.4, 3.2, 3.6], 7, 5))   # 喉の下の垂れ毛
    # 頭: 額の広い箱形、鼻面は下へ
    def fn(p, d):
        q = p.copy()
        if d[2] < -0.4:
            q[1] -= 0.8 * (-d[2])
        return q
    out.append(K.blob('skull', 'head', 'fu', P(0, 34.0, -24.0), [5.2, 4.4, 4.8], 10, 7, fn=fn))
    out.append(K.blob('muzzle', 'head', 'mu', P(0, 31.4, -29.4), [3.7, 2.9, 3.3], 9, 6))
    # 額の濃い毛の房
    out.append(K.blob('forelock', 'head', 'ma', P(0, 38.0, -24.6), [3.0, 1.4, 2.6], 7, 4))
    # 目（小さな黒い玉、少し前へ）
    for s in (-1, 1):
        out.append(K.blob('eye_%s' % ('l' if s < 0 else 'r'), 'head', 'ey', P(4.3 * s, 34.6, -26.4), [0.8, 0.9, 0.8], 6, 4))
    # 角: 頭の横から外・上・前へ巻く（左右）。先は細く尖る
    for s in (-1, 1):
        pts = [P(3.6 * s, 37.2, -22.0), P(8.6 * s, 38.6, -21.6), P(11.6 * s, 42.0, -23.6), P(11.4 * s, 45.6, -27.4), P(9.6 * s, 47.4, -30.6)]
        out.append(K.tube('horn_%s' % ('l' if s < 0 else 'r'), 'head', 'ho', pts, [2.0, 1.7, 1.3, 0.8, 0.0], 7, tip1=True))
    # 耳（耳の骨）: 角の下から横へ垂れる
    for s, bone in ((1, 'ear_l'), (-1, 'ear_r')):
        b0 = P(3.4 * s, 36.6, -21.4)
        out.append(K.tube('ear_%s' % bone[-1], bone, 'fu', [b0, b0 + P(2.6 * s, -0.6, -0.4), b0 + P(4.8 * s, -1.6, -0.6)], [1.1, 1.0, 0.0], 6, flat=0.45, tip1=True))
    return out


def tail_parts():
    pts = [P(0, 29.0, 11.6), P(0, 27.4, 14.6), P(0, 23.0, 16.2), P(0, 18.6, 16.4)]
    return [K.tube('tail', 'tail', 'fu', pts, [1.3, 1.0, 0.8, 0.7], 6),
            K.blob('tuft', 'tail', 'ma', P(0, 16.6, 16.4), [1.8, 2.8, 1.8], 7, 5)]


def leg_parts():
    out = []
    for nm, x, z, zk in (('fl', 4.4, -11.0, -11.4), ('fr', -4.4, -11.0, -11.4), ('bl', 4.4, 8.0, 10.6), ('br', -4.4, 8.0, 10.6)):
        up, lo = 'leg_' + nm, 'leg_' + nm + '_lo'
        back = nm[0] == 'b'
        top = P(x, 25.5, z - (0 if not back else -1.0))
        knee = P(x, 11.8, zk)
        # 上: 太い腿（後ろ脚は後ろへ膨らむ）
        mid = (top + knee) / 2 + P(0.4 * np.sign(x), 0, 1.6 if back else -0.4)
        out.append(K.tube('thigh_' + nm, up, 'fu', [top, mid, knee + P(0, 1.0, 0)], [3.9, 3.4, 2.6], 8))
        # 下: 細い脛、蹄の上の長い毛（距毛）、蹄
        out.append(K.tube('shin_' + nm, lo, 'fu', [knee + P(0, 1.6, 0), knee + P(0, -4.6, 0.2), P(x, 3.6, zk - 0.2)], [2.5, 2.1, 2.0], 7))
        out.append(K.tube('hoof_' + nm, lo, 'hf', [P(x, 4.0, zk - 0.3), P(x, 2.2, zk - 0.6), P(x, 0.0, zk - 0.8)], [2.3, 2.7, 2.9], 8))   # 蹄（下が広い）
    return out


HAND = ROOT / 'tools/sources/mount_horn_beast_mesh/hand_1215.json'   # Blockbench で動かした頂点の位置（正本 mhb_hand2 と同じ）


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
        K.to_bb(F, skeleton(), sys.argv[2], name='mount_horn_beast')
        print('parts', len(F), 'tris', tri_count(F))
