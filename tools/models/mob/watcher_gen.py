# -*- coding: utf-8 -*-
"""見る者（序章の影）の下ごしらえ。Blockbench で仕上げる（12/23）。前は -Z の世界の座標で組み、メッシュは root の 180 度の回しの前へ戻す。

人らしくしすぎない（鼻・眉・指・口・足は作らない。docs/design/15）。長い外套だけが立っていて、襟の中に面のような頭が浮く。目は縦の切れ目 1 つ。"""
import math

import numpy as np

import meshkit as K
from abyss_forms import P, UX, UZ, body, limb, plate

STAGE = 0
VIEW_C = (0, 19, 0)
PIV = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 12, 0)), 'hem': ('body', (0, 12, 0)), 'mantle': ('body', (0, 24, 0)),
       'head': ('body', (0, 27, 0)), 'mist': ('body', (0, 30, 0)), 'eyes': ('head', (2.75, 30.75, 3.75))}


def rest_skeleton(stage=None):
    out = [{'name': n, 'parent': a, 'pivot': [float(x) for x in p]} for n, (a, p) in PIV.items()]
    out[0]['rotation'] = [0.0, 180.0, 0.0]
    return out


def skeleton(stage=None):
    return [{k: v for k, v in b.items() if k != 'rotation'} for b in rest_skeleton()]


def to_rest(parts, stage=None):
    out = []
    for p in parts:
        q = p.copy()
        q.V = np.asarray(p.V, float) * (-1, 1, -1)
        out.append(q)
    return out


def build(v=None, stage=None):
    o = []
    # 外套の胴: 細く長く、肩だけが少し張る
    o.append(body('coat', 'body', 'cl', 'y', [(P(0, 12.6, .3), 2.9, 2.1, 1.9, .9), (P(0, 17.0, .2), 2.6, 1.9, 1.8, .9), (P(0, 21.5, 0), 2.9, 2.0, 1.8, .85), (P(0, 25.0, -.1), 3.9, 2.1, 1.9, .85),
                                              (P(0, 27.0, 0), 3.6, 1.9, 1.7, .85), (P(0, 28.4, .1), 1.9, 1.5, 1.3, .9)], 12))
    for s in (-1, 1):  # 前の合わせ目の返し
        o.append(plate('lapel%d' % (s > 0), 'body', 'ed', [P(s * .15, 14.0, -1.95), P(s * .75, 18.0, -2.05), P(s * 1.5, 23.0, -2.05), P(s * 2.3, 27.2, -1.75), P(s * 1.2, 27.8, -1.7), P(s * .35, 22.0, -1.95)], (0, 0, .5), .12))
    # 立った襟（頭はこの中に浮く）
    a = np.linspace(math.radians(28), math.radians(332), 11)
    col = [P(math.sin(t) * 2.7, 28.5 - .9 * math.cos(t), -math.cos(t) * 2.2 + .15) for t in a]
    o.append(limb('collar', 'body', 'ed', col, [(.6, .25)] + [(1.7, .42)] * 9 + [(.6, .25)], 6))
    # 頭: 縦に長い面。顎が細い
    o.append(body('head', 'head', 'fc', 'y', [(P(0, 28.0, -.5), .7, .7, .8, 1), (P(0, 29.6, -.6), 1.7, 1.6, 1.7, .95), (P(0, 32.0, -.4), 2.45, 2.3, 2.3, .95), (P(0, 34.6, -.1), 2.6, 2.6, 2.4, .95), (P(0, 36.6, .3), 2.0, 2.1, 2.0, .95), (P(0, 37.8, .6), .8, .9, .9, 1)], 10))
    # 面を割る縦の切れ目と、その暗い縁
    o.append(plate('slit', 'head', 'dk', [P(-.15, 30.4, -2.35), P(-.85, 32.2, -2.7), P(-.8, 34.6, -2.6), P(.05, 36.3, -2.0), P(.85, 34.6, -2.6), P(.8, 32.2, -2.7)], (0, 0, .7), .15))
    o.append(plate('eye', 'eyes', 'eye', [P(0, 31.5, -2.8), P(-.32, 32.8, -2.92), P(-.26, 34.2, -2.86), P(.05, 35.3, -2.6), P(.3, 34.0, -2.86), P(.26, 32.6, -2.92)], (0, 0, .5), .1))
    # 裾: 腰から広がり、裂けた帯になって後ろへ流れる
    o.append(body('skirt', 'hem', 'cl', 'y', [(P(0, 6.2, 1.0), 4.0, 3.4, 2.6, .9), (P(0, 10.0, .6), 3.4, 2.7, 2.2, .9), (P(0, 14.4, .3), 2.8, 2.0, 1.8, .9)], 12))
    for i in range(9):
        t = math.radians(20 + i * 40)
        d = P(math.sin(t), 0, -math.cos(t))
        ln = (6.6, 4.4, 6.9, 5.2, 7.2, 6.9, 4.6, 6.6, 5.0)[i]
        b = P(0, 7.6, 1.0) + d * (3.3, 0, 2.75 + .3 * (d[2] > 0))
        back = .5 + 1.3 * max(0, d[2])
        o.append(limb('strip%d' % i, 'hem', 'cl' if i % 2 else 'ed', [b, b + d * .7 + P(0, -ln * .4, .15 * back), b + d * 1.0 + P(0, -ln * .75, .7 * back), b + d * 1.1 + P(0, -ln, 1.9 * back)], [(.5, 1.5), (.42, 1.35), (.3, .85), 0], 6, up=tuple(d), tip=True))
    # 袖: 地面近くまで垂れる。手は出ない
    for s in (-1, 1):
        n = 'lr'[s > 0]
        o.append(limb('sleeve_' + n, 'mantle', 'cl', [P(s * 2.4, 26.6, 0), P(s * 4.1, 25.2, .1), P(s * 5.2, 20.0, .3), P(s * 5.6, 14.0, -.1), P(s * 5.9, 8.6, -.7)], [1.4, (1.6, 1.5), (1.45, 1.2), (1.7, 1.15), (2.1, 1.2)], 8, up=UZ))
        for i, (z, ln) in enumerate(((-1.7, 4.6), (-.3, 3.0), (1.0, 5.4))):  # 裂けた袖口
            b = P(s * 5.9, 9.4, -.6 + z * .8)
            o.append(limb('cuff_%s%d' % (n, i), 'mantle', 'ed', [b, b + P(s * .15, -ln * .5, z * .1), b + P(s * .1, -ln, z * .25)], [(.95, .7), (.7, .45), 0], 5, up=UZ, tip=True))
        # 肩にかかる布
        o.append(plate('cape_' + n, 'mantle', 'ed', [P(s * .9, 28.3, .7), P(s * 3.2, 27.6, -1.4), P(s * 5.5, 24.6, -1.3), P(s * 6.6, 20.6, -.2), P(s * 6.0, 18.6, 1.4), P(s * 4.6, 21.0, 2.4), P(s * 2.4, 18.4, 2.7), P(s * .7, 21.2, 2.4)], (s * .35, .3, .25), .5, P(s * 4.0, 25.0, .8)))
    # まわりに浮く布のちぎれ
    for i, (x, y, z, r) in enumerate(((-7.2, 13.0, 1.6, .55), (7.6, 17.5, 2.2, .45), (-5.4, 33.5, 2.8, .5), (5.2, 36.5, 1.8, .4), (-6.8, 5.0, 3.2, .4), (3.4, 3.6, 5.0, .5))):
        c = P(x, y, z)
        o.append(plate('mote%d' % i, 'mist', 'ed', [c + P(-r, -r * .3, 0), c + P(-r * .2, r * 1.3, .1), c + P(r, r * .2, 0), c + P(r * .1, -r * 1.5, -.1)], (0, 0, .22), .06))
    return o
