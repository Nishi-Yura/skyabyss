# -*- coding: utf-8 -*-
"""乗り物「鯨の子」mount_whale_calf のメッシュの出発点（12/07。敵の水準へ。道具は lordmesh.py）。

  python -I tools/models/mob/mwc_gen.py bb <出力.bbmodel>
形は 12/03 の箱のモデルの大きさと骨のまま。鞍の上面は y 33.4（MountLook.seat 2.038）。
鯨の輪郭の胴と丸い額の頭（12/09 作り直し）、太い柱の脚と鰭の足、肩から垂れる胸びれ、横の尾びれ。腹に淡い畝、脇に付着した貝。前は -Z。
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
GEO = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/mount_whale_calf_lowpoly.geo.json'
VIEW_C = (0, 20, -2)
STAGE = 1
SEAT_TOP = 33.4


def P(*a):
    return np.array(a, float)


def skeleton(stage=None):
    bones = json.loads(GEO.read_text(encoding='utf-8'))['minecraft:geometry'][0]['bones']
    return [{'name': b['name'], 'parent': b.get('parent'), 'pivot': [float(x) for x in b.get('pivot', [0, 0, 0])]} for b in bones]


# 胴の輪: z, 半幅, 背の高さ, 腹の高さ（胴と頭で 1 本の鯨の輪郭になる）
TORSO = [(-12.0, 10.6, 31.0, 12.6), (-6.0, 11.4, 32.0, 11.4), (0.0, 11.6, 32.2, 11.2), (6.0, 10.8, 31.6, 12.0),
         (10.5, 9.0, 30.0, 13.6), (14.0, 7.2, 28.2, 15.4)]
HEAD = [(-10.0, 10.5, 30.6, 12.8), (-15.0, 10.2, 30.8, 12.4), (-19.0, 9.6, 30.2, 12.4), (-23.0, 8.6, 28.6, 12.8),
        (-26.0, 7.2, 25.8, 13.6), (-28.2, 5.4, 22.6, 14.6)]


def ring(z, w, yt, yb, n=14):
    """背は丸く、腹は平たい鯨の断面。"""
    yc = (yt + yb) / 2
    h = (yt - yb) / 2
    out = []
    for j in range(n):
        a = 2 * np.pi * j / n
        c, s = np.cos(a), np.sin(a)
        y = yc + h * s
        x = w * c * (1.0 if s > -0.3 else 0.92)
        out.append(P(x, y, z))
    return out


def body_parts():
    out = []
    out.append(K.loft('torso', 'body', 'sk', [ring(*r) for r in TORSO]))
    # 背の低い瘤（鞍の後ろ）
    out.append(K.blob('hump', 'body', 'sk', P(0, 30.6, 10.0), [2.6, 1.6, 3.4], 8, 4))
    # 鞍（濃い革）と縄の腹帯。上面 = SEAT_TOP
    out.append(K.blob('saddle', 'body', 'le', P(0, SEAT_TOP - 1.0, 3.0), [6.6, 1.0, 5.0], 10, 4))
    out.append(K.tube('pommel', 'body', 'le', [P(0, SEAT_TOP - 0.7, -1.6), P(0, SEAT_TOP + 1.0, -2.0)], [1.5, 1.0], 6))
    out.append(K.tube('cantle', 'body', 'le', [P(-4.8, SEAT_TOP - 0.6, 7.4), P(0, SEAT_TOP + 0.8, 8.0), P(4.8, SEAT_TOP - 0.6, 7.4)], [0.9, 1.1, 0.9], 5))
    out.append(K.blob('saddlecloth', 'body', 'cl', P(0, 31.4, 3.0), [8.6, 1.8, 6.2], 12, 4))
    out.append(K.tube('rope', 'body', 'ro', [P(-8.4, 31.0, 3.0), P(-11.8, 24.0, 3.0), P(-11.4, 15.0, 3.0), P(0, 10.6, 3.0), P(11.4, 15.0, 3.0), P(11.8, 24.0, 3.0), P(8.4, 31.0, 3.0)],
                      [0.7] * 7, 5))
    # 脇に付いた貝（白い小山、片側ずつ違う所に。背と肩に寄せる）
    for i, (c, r) in enumerate(((P(10.9, 25.0, -6.0), 1.4), (P(10.2, 18.0, 7.0), 1.1), (P(-11.2, 27.4, 1.0), 1.5), (P(-11.0, 23.0, -7.6), 1.1),
                                (P(6.6, 31.0, 9.4), 1.0), (P(-7.0, 31.2, -7.8), 1.2), (P(-10.6, 26.0, -3.4), 0.8))):
        nrm = (c - P(0, 22.0, c[2])) / np.linalg.norm(c - P(0, 22.0, c[2]))
        out.append(K.tube('barnacle_%d' % i, 'body', 'ba', [c - nrm * 0.9, c + nrm * 0.8], [r, r * 0.6], 6))
    return out


def head_parts():
    out = []
    # 頭: 丸い額（メロン）が前へ張り、下の顎の線で口が分かれる。胴の前の輪の中に沈む
    out.append(K.loft('dome', 'head', 'sk', [ring(*r) for r in HEAD], tip1=P(0, 18.8, -29.6)))
    for s in (-1, 1):
        sd = 'l' if s < 0 else 'r'
        out.append(K.blob('eye_' + sd, 'head', 'ey', P(8.7 * s, 19.8, -19.6), [0.8, 1.1, 1.2], 6, 4))
        out.append(K.blob('lid_' + sd, 'head', 'sk', P(8.4 * s, 20.9, -19.4), [1.0, 0.6, 1.6], 6, 3))
    # 頭の上の潮吹きの穴（2 つ並ぶ、光る）
    out.append(K.blob('spout_rim', 'head', 'sk', P(0, 30.4, -16.6), [3.0, 0.9, 2.6], 10, 4))
    for s in (-1, 1):
        out.append(K.blob('spout_%s' % ('l' if s < 0 else 'r'), 'head', 'gl', P(0.9 * s, 31.3, -16.8), [0.6, 0.4, 1.0], 6, 3))
    return out


def tail_parts():
    out = []
    out.append(K.tube('tail1', 'tail', 'sk', [P(0, 21.8, 12.0), P(0, 22.0, 15.8), P(0, 21.8, 19.0)], [6.2, 5.0, 3.8], 12, flat=0.85))
    out.append(K.tube('tail2', 'tail2', 'sk', [P(0, 21.8, 18.4), P(0, 21.6, 22.6), P(0, 21.4, 26.0)], [3.8, 2.8, 1.8], 10, flat=0.85))
    # 尾の付け根の背の稜
    out.append(K.tube('keel', 'tail', 'sk', [P(0, 25.4, 12.4), P(0, 26.0, 16.0), P(0, 24.0, 19.6)], [1.0, 0.8, 0.4], 5, flat=0.5))
    # 尾びれ: 左右の平たい葉形（後ろ縁に切れ込み）
    for s in (-1, 1):
        pts = [P(1.0 * s, 21.4, 25.0), P(4.4 * s, 21.4, 27.4), P(8.8 * s, 21.2, 30.4), P(11.6 * s, 21.6, 33.6)]
        out.append(K.tube('fluke_%s' % ('l' if s < 0 else 'r'), 'tail2', 'sk', pts, [2.6, 3.8, 3.0, 0.0], 6, flat=0.25, tip1=True))
    return out


def leg_parts():
    out = []
    for nm, x, z, kx, kz in (('fl', 7.2, -8.5, 10.6, -9.5), ('fr', -7.2, -8.5, -10.6, -9.5), ('bl', 6.8, 9.0, 9.8, 10.2), ('br', -6.8, 9.0, -9.8, 10.2)):
        up, lo = 'leg_' + nm, 'leg_' + nm + '_lo'
        s = float(np.sign(x))
        front = nm[0] == 'f'
        top = P(x * 0.8, 19.0, z)
        knee = P(kx, 10.4, kz)
        # 太い腿（上が太く膝で締まる）
        out.append(K.tube('upper_' + nm, up, 'sk', [top, P(x + 2.2 * s, 15.0, z - 0.2), knee + P(0, 0.8, 0)], [5.0, 4.4, 3.4], 10))
        # 脛は膝で細く、足首へ向けてまた広がる柱
        # 膝で締まり、足首へ向けて広がる（太さの変わる脛。前から見て柱に見えないように）
        out.append(K.tube('lower_' + nm, lo, 'sk', [knee + P(0, 1.0, 0), knee + P(0, -2.2, 0), P(kx, 2.6, kz - 0.3)], [2.9, 2.3, 3.9], 10))
        # 足: 前へ広がる平たい鰭の足（淡い）と、3 つの爪
        out.append(K.blob('foot_' + nm, lo, 'be', P(kx, 1.3, kz - 1.0), [4.0, 1.3, 4.6], 10, 4))
        for j, dx in enumerate((-2.0, 0.0, 2.0)):
            out.append(K.blob('nail_%s%d' % (nm, j), lo, 'ba', P(kx + dx, 1.4, kz - 5.0 + abs(dx) * 0.35), [0.9, 0.7, 0.8], 6, 3))
        if front:
            # 肩から後ろへ垂れる胸びれ（脚の外側に沿う平たい葉）
            fp = [P(kx + 0.4 * s, 19.0, kz + 0.6), P(kx + 2.0 * s, 15.6, kz + 3.6), P(kx + 2.4 * s, 12.6, kz + 6.6), P(kx + 2.0 * s, 10.8, kz + 8.6)]
            out.append(K.tube('flipper_' + nm, up, 'sk', fp, [2.4, 3.0, 2.0, 0.0], 6, flat=0.28, tip1=True))
    return out


def build(v=None, stage=None):
    return body_parts() + head_parts() + tail_parts() + leg_parts()


def tri_count(F):
    return sum(len(p.tris()) for p in F)


if __name__ == '__main__':
    if sys.argv[1] == 'bb':
        F = build()
        K.to_bb(F, skeleton(), sys.argv[2], name='mount_whale_calf')
        print('parts', len(F), 'tris', tri_count(F))
