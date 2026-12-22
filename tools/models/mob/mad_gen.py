# -*- coding: utf-8 -*-
"""乗り物「灰色の鹿」mount_ash_deer のメッシュの出発点（12/23 作り直し。道具は petkit.py・pets.py）。
胸の深い大鹿。喉から胸へ灰白のたてがみが房で垂れ、首から背へ燠の割れ目が 1 本走る。長い脚は跳ぶ脚（飛節が深い）。
座の上面は y 28.6（MountLook.seat 1.738）。前は -Z。"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402
import petkit as T  # noqa: E402

NAME, VIEW_C, STAGE, SEAT_TOP, P = 'mount_ash_deer', (0, 26, -4), 1, 28.6, T.P
BODY = T.Body([(-15.0, 1.6, 26.6, 20.4), (-13.4, 4.2, 28.6, 17.2), (-9.6, 5.7, 28.9, 14.8), (-4.6, 6.0, 27.2, 14.9), (1.0, 5.8, 26.6, 16.4),
               (6.0, 5.9, 27.2, 18.0), (10.0, 5.4, 27.6, 19.4), (12.8, 3.6, 26.8, 21.4), (14.0, 1.6, 25.6, 23.2)])
# 背を走る燠の割れ目（首の付け根から尻へ。鞍の下はくぐる）と枝
_z = [(-13.0, 86), (-11.4, 98), (-9.4, 84), (-7.4, 100), (-5.0, 88)]
_w = [(6.8, 96), (8.4, 82), (10.2, 100), (12.2, 88)]
CRACKS = [[BODY.pt(z, a) for z, a in _z], [BODY.pt(z, a) for z, a in _w], [BODY.pt(-9.4, 84), BODY.pt(-9.0, 62), BODY.pt(-7.8, 48)],
          [BODY.pt(-7.4, 100), BODY.pt(-6.6, 122), BODY.pt(-7.6, 136)], [BODY.pt(8.4, 82), BODY.pt(9.4, 60), BODY.pt(8.6, 44)], [BODY.pt(10.2, 100), BODY.pt(9.4, 122), BODY.pt(10.6, 134)]]
NECKC = [P(0, 30.6, -11.6), P(.7, 32.6, -13.2), P(-.6, 34.4, -14.6), P(.4, 36.2, -15.8)]


def skeleton(stage=None):
    return T.skeleton(NAME)


def body_parts():
    out = [BODY.part('torso', 'body', 'fu', 14)]
    # 胸から前へ重なる灰白の毛房
    for i, (x, y, ln, w) in enumerate(((0, 21.6, 6.0, 2.1), (2.6, 22.6, 4.8, 1.7), (-2.6, 22.6, 4.8, 1.7))):
        b = P(x, y, -14.2 + abs(x) * .5)
        out.append(T.limb('chest_%d' % i, 'body', 'pe', [(b + P(0, 1.6, .8), w * .8, 1.3), (b + P(0, -.8, -.6), w, 1.3), (b + P(-x * .2, -ln * .7, .4), w * .55, .8)], 7, tip1=1.8))
    # 鞍下の厚い灰の毛氈: 脇で尖って垂れ、先に燠の色の房
    out.append(BODY.drape('felt', 'body', 'cl', -3.2, 6.6, 4, 176, .1, .6, 4, 10, lambda u, v: (0, (30 if v < .5 else -30) * abs(u - .5) * 2 * abs(v - .5) * 2, 0)))
    for s in (-1, 1):
        sd = 'l' if s > 0 else 'r'
        out += T.tassel(sd, 'body', BODY.pt(1.7, 3 if s > 0 else 177, .8), 2.8, .8, 'cl')
        a0, a1 = (28, 70) if s > 0 else (110, 152)
        out.append(BODY.drape('flap_' + sd, 'body', 'le', -.8, 3.8, a0, a1, .7, .5, 2, 3))
        out += T.stirrup(sd, 'body', BODY.pt(.6, 34 if s > 0 else 146, 1.0), P(7.4 * s, 17.8, .2), s)
    k = .88
    out.append(T.saddle('saddle', 'body', 'le', SEAT_TOP, 1.4, [(z * .92, w * k, y, d * k) for z, w, y, d in
                        ((-5.0, 1.5, 1.8, .4), (-4.2, 2.4, 2.6, .9), (-2.8, 3.6, .9, 1.5), (-.8, 4.4, 0, 1.9), (1.6, 4.8, .1, 1.9), (3.4, 5.0, 1.2, 1.7), (4.6, 4.4, 2.2, 1.5), (5.3, 3.8, 1.9, 1.3))]))
    out.append(BODY.strap('girth', 'body', 'le', .8, 28, -208, .7, .05, .5, 12))
    return out


def head_parts():
    out = [T.limb('neck', 'neck', 'fu', [(P(0, 23.4, -9.0), 3.4, 5.6), (P(0, 26.8, -12.4), 3.5, 5.0), (P(0, 30.6, -15.2), 2.7, 3.6), (P(0, 34.0, -17.6), 2.2, 2.7), (P(0, 35.8, -18.8), 1.9, 2.2)], 10)]
    # 喉の毛房（上から下へ瓦のように重なる）
    for i, (y, z, ln, w) in enumerate(((31.4, -18.6, 5.0, 1.7), (28.4, -17.4, 6.2, 2.2), (25.2, -16.0, 6.0, 2.6))):
        for x in ((0,) if i == 0 else (-1.5, 1.5)):
            b = P(x, y, z + abs(x) * .3)
            out.append(T.limb('ruff_%d%d' % (i, x > 0), 'neck', 'pe', [(b + P(0, 1.2, 1.4), w * .7, 1.1), (b + P(0, -1.4, -.2), w * .8, 1.2), (b + P(-x * .2, -ln * .72, .5), w * .45, .8)], 6, tip1=1.7))
    out.append(T.limb('skull', 'head', 'fu', [(P(0, 36.0, -17.4), 1.8, 1.9), (P(0, 36.2, -19.4), 3.1, 2.8), (P(0, 35.4, -21.8), 2.9, 2.6), (P(0, 34.0, -24.6), 1.9, 2.0), (P(0, 33.0, -27.2), 1.6, 1.6), (P(0, 32.6, -28.6), 1.1, 1.1)], 9))
    out.append(T.limb('jaw', 'head', 'pe', [(P(0, 33.4, -21.0), 1.7, 1.2), (P(0, 32.0, -25.0), 1.2, .8), (P(0, 31.5, -27.8), .9, .6)], 7))
    out.append(K.blob('nose', 'head', 'no', P(0, 32.8, -28.9), [1.15, .9, .7], 7, 4))
    for s in (-1, 1):
        sd = 'l' if s > 0 else 'r'
        out.append(K.blob('eye_' + sd, 'head', 'ey', P(2.65 * s, 35.7, -21.6), [.6, .85, 1.0], 7, 5))
        out.append(T.limb('lid_eye_' + sd, 'head', 'fu', [(P(2.2 * s, 37.0, -20.2), .8, .5), (P(2.75 * s, 36.7, -21.8), .85, .45), (P(2.3 * s, 36.1, -23.2), .5, .35)], 5))
        # 角: 太い根から外・上へ立ち、前へ弓なりに返る主幹。枝は前へ 3 本、先で二又
        b = [P(1.5 * s, 38.0, -18.6), P(3.0 * s, 41.0, -16.8), P(5.8 * s, 45.0, -16.4), P(8.4 * s, 49.4, -18.0), P(9.2 * s, 53.4, -20.8)]
        out.append(K.tube('antler_' + sd, 'head', 'an', b, [1.35, 1.2, 1.05, .8, 0.0], 7, tip1=True))
        out.append(T.torus('burr_' + sd, 'head', 'an', b[0] + P(.1 * s, .3, .1), 1.15, .5, e2=(0, .4, .9), nu=8, nv=4))
        for j, (k, dv, r) in enumerate(((0, P(1.0 * s, 3.0, -5.0), .8), (1, P(.2 * s, 4.4, -4.6), .8), (2, P(-2.2 * s, 5.2, -3.8), .75), (3, P(3.0 * s, 4.0, 1.6), .65), (2, P(3.8 * s, 2.6, 1.8), .6))):
            a, tip = b[k] + (P(0, 1.0, 0) if k == 0 else 0), b[k] + dv
            out.append(K.tube('tine_%s%d' % (sd, j), 'head', 'an', [a - dv * .06, (a + tip) / 2 + P(0, -.5, -.3), tip], [r, r * .72, 0.0], 5, tip1=True))
        b0 = P(2.2 * s, 37.4, -19.6)
        out.append(T.limb('ear_' + sd, 'ear_' + sd, 'fu', [(b0, .6, .8), (b0 + P(2.6 * s, .8, .3), .4, 1.6), (b0 + P(4.8 * s, 1.0, .6), .3, 1.0)], 6, side=(0, .3, 1), tip1=1.4))
    return out


def tail_parts():
    return [T.limb('tail', 'tail', 'pe', [(P(0, 26.2, 12.2), 1.3, 1.2), (P(0, 26.6, 14.6), 1.9, 1.4), (P(0, 24.0, 16.2), 1.5, 1.1)], 7, tip1=2.0)]


def leg_parts():
    out = []
    for s, sd in ((1, 'l'), (-1, 'r')):
        f, b = 'leg_f' + sd, 'leg_b' + sd
        X = lambda x, y, z: P(x * s, y, z)
        out.append(T.limb('thigh_f' + sd, f, 'fu', [(X(1.8, 25.6, -9.2), 1.4, 2.4), (X(3.7, 22.0, -9.6), 2.5, 3.9), (X(3.9, 17.6, -9.5), 2.0, 2.7), (X(3.8, 13.8, -9.9), 1.4, 1.7), (X(3.8, 11.0, -10.0), 1.1, 1.2)], 9))
        out.append(T.limb('shin_f' + sd, f + '_lo', 'fu', [(X(3.8, 12.8, -10.0), 1.05, 1.15), (X(3.8, 11.2, -10.4), 1.5, 1.6), (X(3.8, 8.6, -10.1), .95, 1.05), (X(3.8, 5.0, -10.2), .95, 1.0), (X(3.8, 3.4, -10.5), 1.35, 1.5), (X(3.8, 2.2, -10.9), 1.15, 1.25)], 8))
        out.append(T.limb('thigh_b' + sd, b, 'fu', [(X(1.8, 25.8, 8.2), 1.6, 2.8), (X(3.8, 22.2, 7.4), 2.9, 5.0), (X(4.0, 17.4, 7.6), 2.4, 3.8), (X(3.8, 13.8, 9.6), 1.5, 2.0), (X(3.8, 11.2, 10.9), 1.05, 1.25)], 9))
        out.append(T.limb('shin_b' + sd, b + '_lo', 'fu', [(X(3.8, 13.6, 10.2), 1.05, 1.5), (X(3.8, 11.8, 12.2), 1.2, 1.9), (X(3.8, 8.4, 11.6), .9, 1.1), (X(3.8, 4.8, 10.8), .95, 1.05), (X(3.8, 3.4, 10.4), 1.35, 1.5), (X(3.8, 2.2, 10.0), 1.15, 1.25)], 8))
        out += T.hooves('f' + sd, f + '_lo', 'hf', 3.8 * s, -11.1, .85, 2.9)
        out += T.hooves('b' + sd, b + '_lo', 'hf', 3.8 * s, 9.8, .85, 2.9)
    return out


def build(v=None, stage=None):
    return T.hands(body_parts() + head_parts() + tail_parts() + leg_parts(), T.hand_file(NAME))


if __name__ == '__main__':
    T.main(globals(), NAME)
