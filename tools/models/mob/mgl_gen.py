# -*- coding: utf-8 -*-
"""乗り物「大トカゲ」mount_great_lizard のメッシュの出発点（12/23 作り直し。道具は petkit.py・pets.py）。
岩場を這い登る大蜥蜴。首から尾まで棘の櫛、喉の垂れ、鉤爪の長い指。鞍の脇に登りの縄と鉤。前の版は足首と足が離れていた。
座の上面は y 25.0（MountLook.seat 1.512）。前は -Z。"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402
import petkit as T  # noqa: E402

NAME, VIEW_C, STAGE, SEAT_TOP, P = 'mount_great_lizard', (0, 16, 0), 1, 25.0, T.P
BODY = T.Body([(-20.0, 3.4, 22.8, 16.4), (-17.6, 5.6, 23.6, 14.8), (-13.0, 7.2, 23.8, 13.4), (-7.0, 7.9, 23.2, 12.2), (-1.0, 7.8, 23.0, 12.0),
               (4.0, 6.8, 23.0, 13.2), (8.4, 5.4, 22.0, 14.4), (10.8, 3.8, 20.8, 15.4)])


def skeleton(stage=None):
    return T.skeleton(NAME)


def body_parts():
    out = [BODY.part('torso', 'body', 'sc', 14)]
    for i, (z, h) in enumerate(((-19.0, 2.6), (-16.4, 3.2), (-13.8, 3.4), (-11.4, 2.8), (-9.2, 2.2), (6.6, 2.6), (8.6, 2.6), (10.4, 2.3))):
        out.append(T.spike('comb_%d' % i, 'body', 'ri', (0, BODY.at(z)[1], z), h, 1.25, 1.2))
    out.append(BODY.drape('hide', 'body', 'cl', -7.4, 4.8, 0, 180, .1, .55, 4, 10, lambda u, v: (.9 * math.sin(v * 25), 0, 0)))
    for s in (-1, 1):
        sd = 'l' if s > 0 else 'r'
        m = lambda d: d if s > 0 else 180 - d
        a0, a1 = sorted((m(26), m(70)))
        out.append(BODY.drape('flap_' + sd, 'body', 'le', -3.4, 1.2, a0, a1, .6, .5, 2, 3))
        out += T.stirrup(sd, 'body', BODY.pt(-2.2, m(34), .9), P(9.6 * s, 15.2, -2.6), s)
    # 登りの縄（右の脇に巻いて掛ける）と、左の二股の鉄の鉤
    c = BODY.pt(-7.6, 176, 1.0) + P(0, -1.4, 0)
    for i, (r, dz) in enumerate(((3.0, 0), (2.6, .5), (3.1, -.5))):
        out.append(T.torus('coil_%d' % i, 'body', 'ro', c + P(-.35 * i - .2, -.2 * i, dz), r, .5, e1=(0, 0, 1), e2=(.12, 1, 0), nu=11, nv=4))
    out.append(BODY.drape('coiltie', 'body', 'le', -8.2, -7.0, 118, 178, .3, .5, 1, 3))
    h = BODY.pt(-7.4, 6, .9)
    out.append(T.limb('hook_shaft', 'body', 'me', [(h + P(.2, 2.4, 0), .4, .4), (h + P(.5, -3.4, 0), .4, .4)], 5))
    for k in (-1, 1):
        out.append(K.tube('hook_%d' % (k > 0), 'body', 'me', [h + P(.5, -3.2, 0), h + P(.6, -4.4, 1.2 * k), h + P(.6, -3.6, 2.5 * k), h + P(.6, -2.2, 2.7 * k)], [.5, .5, .4, 0], 5, tip1=True))
    out.append(T.torus('hook_ring', 'body', 'me', h + P(.2, 2.9, 0), .75, .25, e1=(0, 0, 1), nu=8, nv=4))
    out.append(T.saddle('saddle', 'body', 'le', SEAT_TOP, -1.0, [(z * .9, w * .92, y, d) for z, w, y, d in
                        ((-5.0, 1.5, 1.7, .4), (-4.2, 2.4, 2.2, .9), (-2.8, 3.6, .8, 1.5), (-.8, 4.5, 0, 1.8), (1.6, 4.9, .1, 1.8), (3.4, 5.0, 1.0, 1.7), (4.6, 4.4, 1.9, 1.5), (5.3, 3.8, 1.6, 1.3))], 1.6))
    out.append(BODY.strap('girth_a', 'body', 'le', -3.9, 20, -200, .6, .05, .5, 12))
    out.append(BODY.strap('girth_b', 'body', 'le', 1.6, 20, -200, .6, .05, .5, 12))
    return out


def head_parts():
    out = [T.limb('neck', 'neck', 'sc', [(P(0, 19.2, -14.8), 4.6, 4.3), (P(0, 20.4, -19.2), 4.5, 4.2), (P(0, 21.8, -23.0), 3.9, 3.6), (P(0, 22.2, -25.4), 3.3, 2.9)], 12)]
    for i, (y, z, h) in enumerate(((24.2, -20.4, 2.8), (25.0, -22.8, 2.4))):
        out.append(T.spike('combn_%d' % i, 'neck', 'ri', (0, y, z), h, 1.2, 1.2))
    # 喉の垂れ（薄い膜。骨の筋が透ける）
    out.append(T.limb('dewlap', 'neck', 'be', [(P(0, 17.4, -16.4), .8, 1.0), (P(0, 15.0, -19.6), .55, 2.4), (P(0, 14.8, -23.0), .5, 2.8), (P(0, 16.8, -26.2), .5, 1.6)], 8, tip1=1.0))
    out.append(T.limb('skull', 'head', 'sc', [(P(0, 22.6, -22.0), 3.0, 2.6), (P(0, 23.0, -24.8), 5.0, 3.3), (P(0, 23.0, -27.6), 4.7, 3.2), (P(0, 22.4, -30.6), 3.5, 2.3), (P(0, 22.0, -33.6), 3.0, 1.9), (P(0, 21.7, -35.8), 2.2, 1.4)], 12, tip1=.7))
    out.append(T.limb('jaw', 'jaw', 'be', [(P(0, 20.4, -22.8), 2.8, 1.3), (P(0, 19.6, -26.0), 4.2, 1.5), (P(0, 19.5, -30.4), 3.0, 1.2), (P(0, 19.9, -34.6), 2.1, .8)], 10, tip1=.7))
    for i, (x, z) in enumerate(((2.9, -29.4), (2.7, -31.6), (2.3, -33.8), (1.1, -35.6))):   # 上あごの縁から覗く歯
        for s in (-1, 1):
            out.append(T.limb('tooth_%d%d' % (i, s > 0), 'head', 'te', [(P(x * s, 21.0, z), .42, .42), (P(x * s, 20.4, z), .34, .34)], 4, tip1=.8))
    for s in (-1, 1):
        sd = 'l' if s > 0 else 'r'
        out.append(K.blob('eye_' + sd, 'head', 'ey', P(4.35 * s, 24.0, -26.6), [.9, 1.15, 1.25], 8, 5))
        out.append(T.limb('brow_' + sd, 'head', 'ri', [(P(3.6 * s, 25.4, -23.8), 1.1, .6), (P(4.1 * s, 25.6, -26.4), 1.3, .75), (P(3.4 * s, 25.0, -28.8), .8, .5)], 7, tip0=1.4, tip1=.8))
        for j, (y, z, h) in enumerate(((22.8, -22.6, 2.4), (20.8, -22.4, 2.0))):   # 頬の後ろへ流れる棘
            b = P(4.4 * s, y, z)
            out.append(T.limb('cheek_%s%d' % (sd, j), 'head', 'ri', [(b - P(1.0 * s, 0, .8), .9, .9), (b + P(.6 * s, .1, .6), .7, .7)], 5, side=(0, 1, 0), tip1=h))
        out.append(K.blob('nostril_' + sd, 'head', 'no', P(1.35 * s, 23.0, -35.6), [.5, .42, .55], 6, 4))
    return out


def tail_parts():
    out = [T.limb('tail1', 'tail', 'sc', [(P(0, 18.4, 6.0), 4.3, 3.8), (P(0, 18.0, 11.4), 4.2, 3.6), (P(0, 17.0, 17.4), 3.4, 3.0)], 11),
           T.limb('tail2', 'tail2', 'sc', [(P(0, 17.3, 15.4), 3.4, 3.0), (P(0, 16.4, 21.0), 2.8, 2.5), (P(0, 15.6, 26.6), 2.1, 1.9)], 10),
           T.limb('tail3', 'tail3', 'sc', [(P(0, 15.8, 24.6), 2.1, 1.9), (P(0, 14.8, 30.0), 1.4, 1.3), (P(0, 14.4, 35.4), .7, .7)], 8, tip1=3.0)]
    for i, (bn, y, z, h) in enumerate((('tail', 21.4, 10.8, 2.3), ('tail', 20.6, 13.8, 2.1), ('tail2', 19.8, 16.8, 1.9), ('tail2', 18.8, 20.0, 1.7), ('tail2', 17.8, 23.4, 1.5), ('tail3', 17.0, 26.8, 1.3), ('tail3', 16.2, 30.0, 1.1))):
        out.append(T.spike('combt_%d' % i, bn, 'ri', (0, y, z), h, 1.1 - .06 * i, 1.0))
    return out


def leg_parts():
    out = []
    for s, sd in ((1, 'l'), (-1, 'r')):
        for fr in (True, False):
            nm = ('f' if fr else 'b') + sd
            up, lo = 'leg_' + nm, 'leg_' + nm + '_lo'
            z = -13.6 if fr else 3.6
            X = lambda x, y, dz: P(x * s, y, z + dz)
            k = 1.0 if fr else 1.14
            out.append(T.limb('upper_' + nm, up, 'sc', [(X(2.4, 18.6, .2), 3.0 * k, 2.6), (X(6.0, 18.0, 0), 3.5 * k, 3.1 * k), (X(8.8, 15.6, -.6 if fr else -.9), 2.9 * k, 2.8 * k), (X(10.4, 12.2, -1.0), 2.0 * k, 2.1 * k)], 10, side=(0, 0, 1)))
            fz = -2.6 if fr else .8
            out.append(T.limb('fore_' + nm, lo, 'sc', [(X(9.7, 14.0, -.8), 1.9 * k, 1.9 * k), (X(11.0, 11.4, -.7 if fr else -.6), 2.4 * k, 2.4 * k), (X(11.9, 7.4, -1.6 if fr else .7), 2.0 * k, 2.0 * k), (X(12.4, 3.6, fz), 1.5, 1.6), (X(12.7, 1.5, fz - .6), 2.2, 2.5), (X(12.8, .3, fz - .9), 2.3, 2.7)], 10, side=(0, 0, 1)))
            c = X(12.8, 1.0, fz - 1.2)
            for j, (deg, ln) in enumerate(((-50, 3.2), (-18, 4.3), (12, 4.6), (42, 4.0), (86, 2.8))):
                t = math.radians((deg + 16) * s) if s > 0 else math.radians((-deg - 16))
                d = P(math.sin(t), 0, -math.cos(t))
                out += T.toe('%s%d' % (nm, j), lo, 'sc', 'te', c + d * .8, c + d * ln + P(0, -.25, 0), .85, 2.0, .7)
            out.append(T.spike('elbow_' + nm, lo, 'ri', X(11.8, 12.0, .9 if fr else -1.4), 2.0, .8, 1.0 if fr else -1.0))
    return out


def build(v=None, stage=None):
    return T.hands(body_parts() + head_parts() + tail_parts() + leg_parts(), T.hand_file(NAME))


if __name__ == '__main__':
    T.main(globals(), NAME)
