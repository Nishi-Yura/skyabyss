# -*- coding: utf-8 -*-
"""乗り物「灰の鹿」mount_ash_deer のメッシュの出発点（12/07。敵の水準へ。道具は lordmesh.py）。

  python -I tools/models/mob/mad_gen.py bb <出力.bbmodel>
  python -I tools/models/mob/lordmesh.py mount_ash_deer make <書き出し.bbmodel> <作業>
形は 12/03 の箱のモデルの大きさと骨のまま。鞍の上面は y 28.6（MountLook.seat 1.738）。
細い胴・長い首・枝分かれの大きな角。灰の毛に、背と角の割れ目に燠（おき）が光る。前は -Z。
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
GEO = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/mount_ash_deer_lowpoly.geo.json'
VIEW_C = (0, 26, -6)
STAGE = 1
SEAT_TOP = 28.6


def P(*a):
    return np.array(a, float)


def skeleton(stage=None):
    bones = json.loads(GEO.read_text(encoding='utf-8'))['minecraft:geometry'][0]['bones']
    return [{'name': b['name'], 'parent': b.get('parent'), 'pivot': [float(x) for x in b.get('pivot', [0, 0, 0])]} for b in bones]


def body_parts():
    out = []
    # 胴: 胸が深く腰が締まった細身（前が高い）
    def fn(p, d):
        q = p.copy()
        if d[2] < 0:
            q[1] -= 1.4 * (-d[2]) * max(0.0, -d[1])   # 胸が下へ深い
            q[1] += 0.8 * (-d[2]) * max(0.0, d[1])    # き甲が高い
        if d[2] > 0.3 and d[1] < 0:
            q[1] += 1.6 * d[2] * (-d[1])              # 腹が腰へ締まる
        return q
    out.append(K.blob('torso', 'body', 'fu', P(0, 23.0, 0.0), [5.6, 5.4, 12.8], 12, 8, fn=fn))
    out.append(K.blob('haunch', 'body', 'fu', P(0, 23.6, 7.6), [5.4, 5.0, 4.8], 10, 6))
    # 鞍（濃い革）と前後の反り。上面 = SEAT_TOP
    out.append(K.blob('saddle', 'body', 'le', P(0, SEAT_TOP - 1.0, 1.6), [5.4, 1.0, 4.6], 10, 4))
    out.append(K.tube('pommel', 'body', 'le', [P(0, SEAT_TOP - 0.7, -2.4), P(0, SEAT_TOP + 0.9, -2.8)], [1.3, 0.9], 6))
    out.append(K.tube('cantle', 'body', 'le', [P(-3.8, SEAT_TOP - 0.5, 5.6), P(0, SEAT_TOP + 0.8, 6.1), P(3.8, SEAT_TOP - 0.5, 5.6)], [0.8, 1.0, 0.8], 5))
    # 鞍の下の灰色の毛皮の敷物（縁がぎざぎざ）
    def fringe(p, d):
        q = p.copy()
        if d[1] < 0.2:
            q[1] -= 0.7 * (1 if (int(round(math.atan2(d[2], d[0]) * 4)) % 2) else 0)
        return q
    out.append(K.blob('pelt', 'body', 'pe', P(0, 27.0, 1.6), [6.2, 1.7, 5.6], 16, 5, fn=fringe))
    out.append(K.tube('girth', 'body', 'le', [P(5.85 * np.cos(np.radians(d)), 23.0 + 5.65 * np.sin(np.radians(d)), zz) for d, zz in ((115, 1.4), (165, 1.2), (220, 1.0), (270, 1.0), (320, 1.0), (15, 1.2), (65, 1.4))],  # 12/14 付け根: 腹の下へ垂れないよう胴の面へ
                      [0.5] * 7, 5, flat=0.5))
    # 背筋に沿って燠の割れ目（灰の塊のあいだで光る）。左右に交互
    for i, (x, z, s) in enumerate(((-1.8, -8.6, 1.0), (1.6, -5.4, 1.2), (-1.4, 4.6, 0.9), (1.8, 9.0, 1.2), (-1.6, 11.2, 0.8))):
        y = 28.0 - 0.02 * (z ** 2) * 0.3
        out.append(K.blob('ember_%d' % i, 'body', 'gl', P(x, y, z), [0.9 * s, 0.5, 1.2 * s], 6, 3))
        out.append(K.blob('ashlump_%d' % i, 'body', 'as', P(x * 1.4, y + 0.1, z + 1.1 * s), [1.1 * s, 0.7, 0.9 * s], 6, 3))
    return out


def head_parts():
    out = []
    # 首: 長く前へ立つ（頭の中まで沈める）
    out.append(K.tube('neck', 'neck', 'fu', [P(0, 25.0, -9.0), P(0, 28.6, -12.4), P(0, 32.0, -15.4), P(0, 35.0, -18.6)], [4.2, 3.6, 3.0, 2.6], 9))
    out.append(K.blob('ruff', 'neck', 'pe', P(0, 27.4, -12.8), [2.5, 2.8, 2.6], 9, 6))   # 喉の淡い毛
    # 頭: 細長いくさび、鼻面は前下へ
    def fn(p, d):
        q = p.copy()
        if d[2] < -0.3:
            q[1] -= 0.6 * (-d[2])
        return q
    out.append(K.blob('skull', 'head', 'fu', P(0, 34.6, -19.6), [3.3, 3.0, 3.8], 10, 7, fn=fn))
    out.append(K.tube('snout', 'head', 'fu', [P(0, 34.0, -21.4), P(0, 32.8, -25.0), P(0, 32.2, -27.8)], [2.6, 2.1, 1.6], 8))
    out.append(K.blob('nose', 'head', 'no', P(0, 32.4, -28.4), [1.3, 1.0, 0.8], 6, 4))
    for s in (-1, 1):
        out.append(K.blob('eye_%s' % ('l' if s < 0 else 'r'), 'head', 'ey', P(2.9 * s, 35.4, -21.0), [0.6, 0.8, 0.9], 6, 4))
    # 角: 頭の上から外・上・後ろへ伸び、前へ 3 本の枝。先ほど細く、枝先に燠
    for s in (-1, 1):
        b = [P(1.6 * s, 37.0, -18.4), P(3.4 * s, 41.0, -17.4), P(5.6 * s, 45.4, -18.0), P(7.2 * s, 49.6, -20.0), P(7.6 * s, 53.0, -22.4)]
        out.append(K.tube('antler_%s' % ('l' if s < 0 else 'r'), 'head', 'an', b, [1.1, 0.95, 0.8, 0.6, 0.0], 6, tip1=True))
        out.append(K.blob('burr_%s' % ('l' if s < 0 else 'r'), 'head', 'an', b[0] + P(0, 0.3, 0), [1.3, 0.6, 1.3], 7, 3))   # 角の付け根の輪
        for j, (k, dv) in enumerate(((1, P(-1.4 * s, 3.4, -2.6)), (2, P(-2.4 * s, 4.2, -2.6)), (3, P(0.6 * s, 2.6, -3.4)))):
            r0 = 0.7 - 0.08 * j
            tip = b[k] + dv
            out.append(K.tube('tine_%s%d' % ('l' if s < 0 else 'r', j), 'head', 'an', [b[k] + P(0, -0.3, 0.3), (b[k] + tip) / 2 + P(0, 0.3, 0), tip], [r0, r0 * 0.7, 0.0], 5, tip1=True))
    return out


def ear_parts():
    out = []
    for s, bone in ((1, 'ear_l'), (-1, 'ear_r')):
        b0 = P(2.2 * s, 37.4, -20.4)
        out.append(K.tube('ear_%s' % bone[-1], bone, 'fu', [b0, b0 + P(2.4 * s, 1.0, -0.2), b0 + P(4.4 * s, 1.4, -0.4)], [0.9, 1.0, 0.0], 6, flat=0.4, tip1=True))
    return out


def tail_parts():
    pts = [P(0, 27.2, 11.0), P(0, 27.4, 13.0), P(0, 25.6, 14.4)]
    return [K.tube('tail', 'tail', 'pe', pts, [1.5, 1.4, 0.0], 7, tip1=True)]


def thigh_tube(name, bone, mat, pts, radii, n):
    """12/14 Blockbench: 腿の輪は脚の横への開き（x）を向きに入れず、前後（YZ）にだけ傾ける。
    前脚の付け根は水平の輪で肩の中に沈み、後ろ脚は前後にだけ傾く。"""
    flat = [P(pts[0][0], p[1], p[2]) for p in pts]
    t = K.tube(name, bone, mat, flat, radii, n)
    for i, p in enumerate(pts):
        t.V[i * n:(i + 1) * n, 0] += p[0] - pts[0][0]
    t.V[len(pts) * n + 1:, 0] += pts[-1][0] - pts[0][0]   # 下の端の蓋の中心（上の端の蓋は動かない）
    return t


def leg_parts():
    out = []
    for nm, x, z, zk in (('fl', 3.6, -9.6, -10.0), ('fr', -3.6, -9.6, -10.0), ('bl', 3.6, 7.8, 10.6), ('br', -3.6, 7.8, 10.6)):
        up, lo = 'leg_' + nm, 'leg_' + nm + '_lo'
        back = nm[0] == 'b'
        # 12/14 Blockbench: 付け根の輪を胴の中へ上げて内へ寄せる（肩・腰が箱の柱に見えないよう）
        top = P(x / 3, 23.6 if nm[0] == 'b' else 24.2, z)  # 12/14 付け根: 上げすぎて肩・腰の上に輪の板が出ていたので胴の中まで下げ、細くする
        knee = P(x, 11.4, zk)
        if back:   # 後ろ脚: 腿は太く後ろへ張り、飛節が後ろへ折れる
            mid = P(x * 1.06, 18.6, z + 2.6)
            out.append(thigh_tube('thigh_' + nm, up, 'fu', [top, mid, knee + P(0, 1.0, 0)], [3.2, 2.9, 1.5], 8))
            # 飛節（後ろへ尖る踵）から前下へ細い管骨、球節で少し膨らむ
            out.append(K.tube('shin_' + nm, lo, 'fu', [knee + P(0, 1.4, 0.1), knee + P(0, -0.4, 0.5), P(x, 6.6, zk - 0.6), P(x, 3.6, zk - 0.5), P(x, 2.6, zk - 0.3)],
                              [1.5, 1.45, 0.8, 1.1, 1.0], 6))
        else:
            # 前腕: 上が筋肉で太く、膝（手根）へ向けて締まる
            mid = P(x, 17.8, z + 0.2)
            out.append(thigh_tube('thigh_' + nm, up, 'fu', [top, P(x, 20.6, z + 0.2), mid, knee + P(0, 1.0, 0)], [2.2, 2.6, 1.9, 1.3], 8))
            # 膝の小さな膨らみ → 細い管骨 → 球節の膨らみ → 繋ぎ
            out.append(K.tube('shin_' + nm, lo, 'fu', [knee + P(0, 1.4, 0.1), knee + P(0, -0.2, 0.0), P(x, 6.8, zk - 0.2), P(x, 3.6, zk - 0.3), P(x, 2.6, zk - 0.3)],
                              [1.3, 1.45, 0.8, 1.1, 1.0], 6))
        out.append(K.tube('hoof_' + nm, lo, 'hf', [P(x, 3.0, zk - 0.3), P(x, 1.4, zk - 0.6), P(x, 0.0, zk - 0.9)], [1.2, 1.5, 1.7], 6))
    return out


HAND = ROOT / 'tools/sources/mount_ash_deer_mesh/hand_1215.json'   # Blockbench で動かした頂点の位置（正本 mad_hand3 と同じ）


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
        K.to_bb(F, skeleton(), sys.argv[2], name='mount_ash_deer')
        print('parts', len(F), 'tris', tri_count(F))
