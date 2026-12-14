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
# 12/14: 前から玉に見えないよう、胴と頭を横へ 1.2 倍に広げた（背の高さ・鞍はそのまま）
TORSO = [(-12.0, 12.6, 31.0, 12.6), (-6.0, 13.6, 32.0, 11.4), (0.0, 13.9, 32.2, 11.2), (6.0, 12.9, 31.6, 12.0),
         (10.5, 10.6, 30.0, 13.6), (14.0, 4.6, 27.75, 15.85)]  # 12/14 付け根: 後ろの輪を細くして尾へ流す（胴の端の円盤を見せない）
# 頭の前は額を下げて平たい吻にする（前から見て丸い玉にしない）
HEAD = [(-10.0, 12.5, 30.6, 12.8), (-15.0, 12.4, 30.4, 12.4), (-19.0, 12.0, 28.8, 12.4), (-23.0, 11.2, 26.4, 12.8),
        (-26.0, 9.8, 23.4, 13.4), (-28.6, 7.6, 20.0, 14.2)]
WX = 1.19  # 脇の飾り（縄・貝・目）を広げた胴の面へ出す倍率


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
    out.append(K.tube('rope', 'body', 'ro', [P(-10.0, 31.0, 3.0), P(-14.1, 24.0, 3.0), P(-13.6, 15.0, 3.0), P(0, 10.6, 3.0), P(13.6, 15.0, 3.0), P(14.1, 24.0, 3.0), P(10.0, 31.0, 3.0)],
                      [0.7] * 7, 5))
    # 脇に付いた貝（白い小山、片側ずつ違う所に。背と肩に寄せる）
    for i, (c, r) in enumerate(((P(10.9, 25.0, -6.0), 1.4), (P(10.2, 18.0, 7.0), 1.1), (P(-11.2, 27.4, 1.0), 1.5), (P(-11.0, 23.0, -7.6), 1.1),
                                (P(6.6, 31.0, 9.4), 1.0), (P(-7.0, 31.2, -7.8), 1.2), (P(-10.6, 26.0, -3.4), 0.8))):
        c = P(c[0] * WX, c[1], c[2])
        nrm = (c - P(0, 22.0, c[2])) / np.linalg.norm(c - P(0, 22.0, c[2]))
        out.append(K.tube('barnacle_%d' % i, 'body', 'ba', [c - nrm * 0.9, c + nrm * 0.8], [r, r * 0.6], 6))
    return out


def head_parts():
    out = []
    # 頭: 丸い額（メロン）が前へ張り、下の顎の線で口が分かれる。胴の前の輪の中に沈む
    out.append(K.loft('dome', 'head', 'sk', [ring(*r) for r in HEAD], tip1=P(0, 17.0, -30.0)))
    for s in (-1, 1):
        sd = 'l' if s < 0 else 'r'
        out.append(K.blob('eye_' + sd, 'head', 'ey', P(11.1 * s, 19.8, -19.6), [0.8, 1.1, 1.2], 6, 4))
        out.append(K.blob('lid_' + sd, 'head', 'sk', P(10.8 * s, 20.9, -19.4), [1.0, 0.6, 1.6], 6, 3))
    # 下顎: 頭の下で前へ張り出す平たい顎（前から見て口の段が見える）
    out.append(K.blob('jaw', 'head', 'sk', P(0, 14.4, -23.0), [8.6, 1.7, 5.6], 12, 4))
    # 頭の上の潮吹きの穴（2 つ並ぶ、光る）
    out.append(K.blob('spout_rim', 'head', 'sk', P(0, 30.4, -16.6), [3.0, 0.9, 2.6], 10, 4))
    for s in (-1, 1):
        out.append(K.blob('spout_%s' % ('l' if s < 0 else 'r'), 'head', 'gl', P(0.9 * s, 31.3, -16.8), [0.6, 0.4, 1.0], 6, 3))
    return out


def tail_parts():
    out = []
    t1 = K.tube('tail1', 'tail', 'sk', [P(0, 21.8, 12.0), P(0, 22.0, 15.8), P(0, 21.8, 19.0)], [6.2, 5.0, 3.8], 12, flat=0.85)
    t1.V[:12, 0] *= 1.15  # 12/14 付け根: 根元の輪を胴の後ろの端より太く（胴の端を尾の中へ隠す）
    out.append(t1)
    out.append(K.tube('tail2', 'tail2', 'sk', [P(0, 21.8, 18.4), P(0, 21.6, 22.6), P(0, 21.4, 26.0)], [3.8, 2.8, 1.8], 10, flat=0.85))
    # 尾の付け根の背の稜
    out.append(K.tube('keel', 'tail', 'sk', [P(0, 25.4, 12.4), P(0, 26.0, 16.0), P(0, 24.0, 19.6)], [1.0, 0.8, 0.4], 5, flat=0.5))
    # 尾びれ: 左右の平たい葉形（後ろ縁に切れ込み）
    for s in (-1, 1):
        pts = [P(1.0 * s, 21.4, 25.0), P(4.4 * s, 21.4, 27.4), P(8.8 * s, 21.2, 30.4), P(11.6 * s, 21.6, 33.6)]
        out.append(K.tube('fluke_%s' % ('l' if s < 0 else 'r'), 'tail2', 'sk', pts, [2.6, 3.8, 3.0, 0.0], 6, flat=0.25, up=(0, 0, 1), tip1=True))  # 12/14: 葉を水平に（鯨の尾びれ）
    return out


def leg_parts():
    out = []
    for nm, x, z, kx, kz in (('fl', 8.8, -8.5, 13.0, -9.5), ('fr', -8.8, -8.5, -13.0, -9.5), ('bl', 8.4, 9.0, 12.0, 10.2), ('br', -8.4, 9.0, -12.0, 10.2)):
        up, lo = 'leg_' + nm, 'leg_' + nm + '_lo'
        s = float(np.sign(x))
        front = nm[0] == 'f'
        top = P(x * 0.8, 19.0, z)
        knee = P(kx, 10.4, kz)
        # 太い腿（上が太く膝で締まる）
        out.append(K.tube('upper_' + nm, up, 'sk', [top, P(x + 1.0 * s, 15.0, z - 0.2), knee + P(0, -0.2, 0)], [4.8, 4.3, 3.0], 10))  # 12/14 付け根: 腿の瘤を胴へ寄せ、腿の端は細く脛の中へ
        # 脛は膝で細く、足首へ向けてまた広がる柱
        # 膝で締まり、足首へ向けて広がる（太さの変わる脛。前から見て柱に見えないように）
        out.append(K.tube('lower_' + nm, lo, 'sk', [knee + P(0, 3.0, 0), knee + P(0, -2.2, 0), P(kx, 2.6, kz - 0.3)], [2.6, 3.1, 4.4], 10))  # 12/14 付け根: 脛の上を腿の中へ（膝の段を消す）。12/14 遅く: 頭の輪 3.6 は腿の端より太く上向きの縁が出たので 2.6  # 12/14: 柱に見えないよう太く
        # 足: 前へ広がる平たい鰭の足（淡い）と、3 つの爪
        out.append(K.blob('foot_' + nm, lo, 'be', P(kx, 1.3, kz - 1.0), [4.6, 1.3, 5.0], 10, 4))
        for j, dx in enumerate((-2.0, 0.0, 2.0)):
            out.append(K.blob('nail_%s%d' % (nm, j), lo, 'ba', P(kx + dx, 1.4, kz - 5.0 + abs(dx) * 0.35), [0.9, 0.7, 0.8], 6, 3))
        if front:
            # 肩から後ろへ垂れる胸びれ（脚の外側に沿う平たい葉）
            # 12/14: 外へ開いて垂れる大きな胸びれ（前から見て玉の輪郭を破る）
            # 葉は寝かせる（up = z）: 上から見て広い櫂、前から見て薄い縁
            fp = [P(kx - 1.0 * s, 18.4, kz + 0.6), P(kx + 3.4 * s, 15.6, kz + 3.2), P(kx + 6.2 * s, 13.2, kz + 6.4), P(kx + 7.4 * s, 12.0, kz + 9.4)]
            out.append(K.tube('flipper_' + nm, up, 'sk', fp, [2.6, 3.8, 2.8, 0.0], 6, flat=0.3, up=(0, 0, 1), tip1=True))
    return out


HAND = ROOT / 'tools/sources/mount_whale_calf_mesh/hand_1215.json'   # Blockbench で動かした頂点の位置（正本 mwc_hand6 と同じ）


def build(v=None, stage=None):
    F = body_parts() + head_parts() + tail_parts() + leg_parts()
    # 12/15: Blockbench の手直し（鰭の先・尾びれの先・顎・腿）を表から入れ、設計と正本の差を 0 にする。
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
        K.to_bb(F, skeleton(), sys.argv[2], name='mount_whale_calf')
        print('parts', len(F), 'tris', tri_count(F))
