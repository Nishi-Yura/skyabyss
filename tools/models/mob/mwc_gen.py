# -*- coding: utf-8 -*-
"""乗り物「岩の子鯨」mount_whale_calf のメッシュの出発点（12/23 作り直し。道具は petkit.py・pets.py）。
陸を歩く鯨の子。大きな額と長い下あご、喉のひだ、短く太い脚の先は鰭。背に苔むした岩の瘤とふじつぼ。
漁の網の敷き布にガラスの浮き玉を吊り、鞍の前に短い舵輪の手すり。座の上面は y 33.4（MountLook.seat 2.038）。前は -Z。"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402
import petkit as T  # noqa: E402

NAME, VIEW_C, STAGE, SEAT_TOP, P = 'mount_whale_calf', (0, 20, 0), 1, 33.4, T.P
BODY = T.Body([(-15.0, 11.8, 30.6, 11.8, 20.0), (-10.0, 13.0, 31.6, 11.2, 20.0), (-4.0, 13.8, 32.2, 10.8, 20.0), (2.0, 13.6, 32.2, 11.0, 20.0), (8.0, 11.9, 31.0, 12.4, 20.4),
               (13.0, 8.6, 28.8, 14.8, 21.0), (16.4, 5.8, 26.6, 17.2, 21.6)])
HEAD = T.Body([(-31.6, 3.4, 22.0, 15.6, 18.4), (-30.4, 6.8, 24.6, 14.2, 18.4), (-27.4, 9.6, 27.4, 13.2, 18.6), (-23.0, 11.6, 29.6, 12.4, 19.0), (-18.0, 12.5, 30.6, 11.9, 19.6), (-12.0, 12.6, 30.9, 11.8, 20.0)])


def skeleton(stage=None):
    return T.skeleton(NAME)


def body_parts():
    out = [BODY.part('torso', 'body', 'sk', 18)]
    # 背の岩の瘤（鞍の後ろ）とふじつぼ
    for i, (z, d, r, h) in enumerate(((10.4, 90, 3.0, 2.0), (13.6, 78, 2.2, 1.6), (12.2, 116, 2.0, 1.3), (-9.6, 128, 2.2, 1.2), (-11.6, 60, 1.9, 1.1))):
        c = BODY.pt(z, d, -.6)
        out.append(T.limb('rock_%d' % i, 'body', 'rk', [(c, r, r * .95), (c + P(.15, h * .8, .2), r * .86, r * .8), (c + P(.2, h * 1.35, .3), r * .5, r * .5)], 7, tip1=.25))
    for i, (z, d, r) in enumerate(((-6.4, 16, 1.3), (-8.4, 6, .95), (-5.0, 4, .8), (9.0, 18, 1.2), (10.8, 8, .85), (-9.0, 164, 1.3), (-7.0, 174, .9), (8.6, 168, 1.1), (6.8, 178, .8))):
        a, b = BODY.pt(z, d, -.5), BODY.pt(z, d, 1.25)
        out.append(T.limb('barn_%d' % i, 'body', 'ba', [(a, r * 1.25, r * 1.25), (b, r * .72, r * .72)], 7))
        out.append(T.limb('barnh_%d' % i, 'body', 'no', [(b - (b - a) * .2, r * .42, r * .42), (b + (b - a) * .05, r * .40, r * .40)], 6))
    # 網の敷き布（菱の網目は絵、裾は三角）と縁の綱
    out.append(BODY.drape('net', 'body', 'cl', -5.8, 7.6, 10, 170, .15, .55, 4, 16, lambda u, v: (0, 0, 0)))
    for k, z in enumerate((-5.8, 7.6)):
        out.append(BODY.strap('rope_%d' % k, 'body', 'ro', z, 10 if k == 0 else 12, 170 if k == 0 else 168, .5, .2, .7, 14))
    for s in (-1, 1):
        for k, (z, r) in enumerate(((-5.0, 1.5), (-1.6, 1.8), (2.4, 1.6), (6.2, 1.8))):     # ガラスの浮き玉
            m = lambda d: d if s > 0 else 180 - d
            t = BODY.pt(z, m(9), .4)
            c = t + P(1.1 * s, -1.6 - .7 * (k % 2) - r * .5, 0)
            out.append(T.limb('cord_%d%d' % (s > 0, k), 'body', 'ro', [(t + P(0, .5, 0), .3, .3), (c + P(0, r * .7, 0), .3, .3)], 5))
            out.append(K.blob('float_%d%d' % (s > 0, k), 'body', 'fl', c, [r, r, r], 8, 6))
            out.append(T.torus('floatb_%d%d' % (s > 0, k), 'body', 'ro', c, r + .05, .24, e1=(0, 0, 1), e2=(0, 1, 0), nu=8, nv=4))
    out.append(T.saddle('saddle', 'body', 'le', SEAT_TOP, .6, [(-4.8, 2.4, .7, .5), (-4.0, 4.0, 1.1, .9), (-2.4, 5.2, .3, 1.2), (0, 5.8, 0, 1.3), (2.4, 5.8, .1, 1.3), (4.2, 5.4, 1.1, 1.1), (4.9, 4.8, 1.0, 1.0)], 1.8))
    out.append(BODY.strap('girth', 'body', 'ro', 1.0, 8, -188, .7, .1, .6, 14))
    # 舵輪の手すり
    c = P(0, 36.2, -5.6)
    out.append(T.limb('helm_post', 'body', 'wd', [(P(0, 31.2, -4.8), .9, .8), (c, .7, .6)], 7))
    out.append(T.torus('helm_rim', 'body', 'wd', c, 2.5, .5, e1=(1, 0, 0), e2=(0, .94, .34), nu=12, nv=5))
    for k in range(3):
        a = math.pi * k / 3 + .26
        d = P(math.cos(a), .94 * math.sin(a), .34 * math.sin(a)) * 3.7
        out.append(T.limb('helm_s%d' % k, 'body', 'wd', [(c - d, .32, .32), (c + d, .32, .32)], 5, side=(0, -.34, .94)))
    out.append(K.blob('helm_hub', 'body', 'me', c, [.85, .85, .7], 7, 4))
    return out


def head_parts():
    out = [HEAD.part('dome', 'head', 'sk', 18)]
    # 下あご: 大きく前へ張り、口の線で割れる。喉へひだが続く
    out.append(T.limb('jaw', 'head', 'be', [(P(0, 14.0, -13.0), 12.2, 3.6), (P(0, 13.6, -19.0), 12.5, 3.8), (P(0, 13.6, -25.0), 11.2, 3.5), (P(0, 14.2, -30.0), 7.8, 2.6), (P(0, 14.9, -32.6), 4.4, 1.6)], 16, tip1=.7))
    for s in (-1, 1):
        sd = 'l' if s > 0 else 'r'
        out.append(K.blob('eye_' + sd, 'head', 'ey', P(11.4 * s, 19.6, -22.6), [1.1, 1.5, 1.6], 9, 6))
        out.append(T.limb('lid_' + sd, 'head', 'sk', [(P(11.6 * s, 21.0, -20.0), 1.3, .7), (P(11.5 * s, 21.5, -22.6), 1.6, .8), (P(10.6 * s, 21.0, -25.2), 1.1, .6)], 7, tip0=.7, tip1=.7))
        out.append(T.limb('bag_' + sd, 'head', 'sk', [(P(11.8 * s, 18.0, -20.6), 1.0, .5), (P(11.5 * s, 17.7, -22.8), 1.2, .55), (P(10.8 * s, 18.0, -24.8), .8, .45)], 6, tip0=.5, tip1=.5))
    # 潮吹きの穴と、額の瘤
    out.append(T.limb('blow_rim', 'head', 'sk', [(P(0, 30.4, -13.6), 2.0, 1.0), (P(0, 31.0, -16.0), 2.6, 1.2), (P(0, 30.6, -18.6), 1.7, .9)], 9, tip0=.8, tip1=.8))
    for s in (-1, 1):
        out.append(K.blob('blow_%d' % (s > 0), 'head', 'gl', P(.95 * s, 32.0, -16.0), [.55, .4, 1.15], 7, 4))
    for i, (z, d, r) in enumerate(((-27.0, 74, 1.0), (-26.4, 108, 1.1), (-24.2, 90, 1.2), (-22.4, 62, .9), (-29.4, 92, .8), (-21.8, 122, .9))):
        a = HEAD.pt(z, d, -.4)
        out.append(T.limb('wart_%d' % i, 'head', 'sk', [(a, r * 1.2, r * 1.2), (HEAD.pt(z, d, .7), r * .7, r * .7)], 7, tip1=.2))
    return out


def tail_parts():
    out = [T.limb('tail1', 'tail', 'sk', [(P(0, 21.8, 11.4), 7.6, 6.6), (P(0, 21.9, 15.6), 5.8, 4.9), (P(0, 21.7, 20.0), 4.0, 3.5)], 14),
           T.limb('tail2', 'tail2', 'sk', [(P(0, 21.7, 18.6), 4.0, 3.5), (P(0, 21.5, 23.0), 2.9, 2.6), (P(0, 21.4, 27.4), 2.2, 1.7)], 11, tip1=1.0)]
    for i, (y, z, h) in enumerate(((27.0, 14.6, 1.5), (26.0, 17.2, 1.2))):
        out.append(T.limb('keel_%d' % i, 'tail', 'rk', [(P(0, y - .9, z), 1.0, 1.7), (P(0, y + h * .5, z + .4), .6, 1.0)], 6, tip1=h * .5))
    for s in (-1, 1):            # 尾びれ
        out.append(T.limb('fluke_%d' % (s > 0), 'tail2', 'sk', [(P(.6 * s, 21.4, 26.4), 2.6, 1.2), (P(4.6 * s, 21.6, 28.4), 3.4, 1.0), (P(9.0 * s, 22.0, 31.0), 2.7, .75), (P(12.0 * s, 22.6, 33.8), 1.4, .45)], 8, side=(.45 * s, 0, -.9), tip1=2.2))
    return out


def leg_parts():
    out = []
    for s, sd in ((1, 'l'), (-1, 'r')):
        for fr in (True, False):
            nm = ('f' if fr else 'b') + sd
            up, lo = 'leg_' + nm, 'leg_' + nm + '_lo'
            z = -8.8 if fr else 9.4
            X = lambda x, y, dz: P(x * s, y, z + dz)
            k = 1.0 if fr else .94
            out.append(T.limb('upper_' + nm, up, 'sk', [(X(7.0, 18.6, 0), 5.0 * k, 5.2 * k), (X(9.8, 15.0, -.3), 5.2 * k, 5.4 * k), (X(11.0, 11.0, -.6), 4.4 * k, 4.6 * k), (X(11.0, 8.0, -.6), 3.6 * k, 3.8 * k)], 12))
            out.append(T.limb('lower_' + nm, lo, 'sk', [(X(11.0, 11.0, -.6), 3.6 * k, 3.8 * k), (X(11.2, 7.6, -.8), 4.1 * k, 4.3 * k), (X(11.4, 4.2, -1.0), 3.7 * k, 4.1 * k), (X(11.8, 1.6, -1.8), 4.4 * k, 5.2 * k), (X(11.9, 0, -2.0), 4.4 * k, 5.4 * k)], 12))
            for j, (dx, dz, L_) in enumerate(((-2.8, -5.6, 1.5), (0, -6.8, 1.8), (2.9, -5.8, 1.5))):      # 鰭の指（丸い先）
                c = X(11.9, .9, 0) + P(dx * s, 0, dz)
                out.append(K.blob('toe_%s%d' % (nm, j), lo, 'be', c, [1.55, 1.05, 1.9], 8, 5))
            f = X(14.6, 5.2, .6)      # くるぶしの外へ開く小さな鰭
            out.append(T.limb('fin_' + nm, lo, 'sk', [(f + P(-1.2 * s, .8, -.6), 1.8, .8), (f + P(1.2 * s, .5, 1.6), 1.5, .5)], 7, side=(0, 1, 0), tip1=2.2))
    return out


def build(v=None, stage=None):
    return T.hands(body_parts() + head_parts() + tail_parts() + leg_parts(), T.hand_file(NAME))


if __name__ == '__main__':
    T.main(globals(), NAME)
