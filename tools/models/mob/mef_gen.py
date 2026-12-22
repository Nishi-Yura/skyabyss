# -*- coding: utf-8 -*-
"""乗り物「炉の狐」mount_ember_fox のメッシュの出発点（12/23 作り直し。道具は petkit.py・pets.py）。
足の長い大狐。胸の襟毛、黒い足袋、炎の形に立つ三本の尾（先だけ灼ける）。細い鞍の両脇に鍛冶場の小さな灯り。
座の上面は y 26.0（MountLook.seat 1.575）。前は -Z。"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402
import petkit as T  # noqa: E402

NAME, VIEW_C, STAGE, SEAT_TOP, P = 'mount_ember_fox', (0, 22, 2), 1, 26.0, T.P
BODY = T.Body([(-15.0, 2.6, 24.2, 18.6), (-13.4, 4.8, 26.0, 15.2), (-10.4, 5.9, 26.2, 12.9), (-6.0, 5.9, 25.2, 12.8), (-1.0, 5.2, 24.2, 14.4), (3.6, 4.7, 24.3, 16.2),
               (7.6, 5.0, 24.8, 16.0), (10.4, 3.9, 24.2, 17.0), (12.2, 2.0, 22.8, 18.8)])


def skeleton(stage=None):
    return T.skeleton(NAME)


def lock(nm, bn, mat, a, b, w, t, side=(1, 0, 0), bow=(0, 0, 0), tip=.35):
    """毛の束: 根元が太く、先が尖って流れる"""
    a, b, bow = P(*a), P(*b), P(*bow)
    return T.limb(nm, bn, mat, [(a, w * .75, t * .8), (a + (b - a) * .4 + bow, w, t), (a + (b - a) * .78 + bow * .5, w * .62, t * .7)], 6, side=side, tip1=float(np.linalg.norm(b - a)) * tip)


def body_parts():
    out = [BODY.part('torso', 'body', 'fu', 14)]
    # 胸の襟毛
    for r, (y, z, w, n, ln) in enumerate(((21.6, -14.6, 6.2, 4, 5.4), (17.8, -14.0, 4.6, 3, 5.0), (14.6, -12.4, 2.4, 2, 4.0))):
        for i in range(n):
            x = (i - (n - 1) / 2) * w * 2 / n
            q = P(x, y, z + .10 * x * x)
            out.append(lock('ruff_%d%d' % (r, i), 'body', 'cr', q + P(0, 1.6, 1.4), q + P(.25 * x, -ln + 1.4, -.5), 1.9, 1.2, bow=(0, 0, -.7)))
    # 敷き布・鞍・胸掛け・腹帯・灯り
    out.append(BODY.drape('cloth', 'body', 'cl', -4.6, 6.4, 16, 164, .15, .55, 4, 10, lambda u, v: (.8 * abs(2 * v - 1) * (1 if u > .5 else -.4), 0, 0)))
    out.append(T.saddle('saddle', 'body', 'le', SEAT_TOP, 1.0, [(z * .82, w * .84, y, d) for z, w, y, d in
                        ((-5.0, 1.5, 1.9, .4), (-4.2, 2.4, 2.3, .9), (-2.8, 3.6, .8, 1.4), (-.8, 4.5, 0, 1.6), (1.6, 4.9, .1, 1.6), (3.4, 5.0, 1.0, 1.5), (4.6, 4.4, 1.9, 1.4), (5.3, 3.8, 1.6, 1.2))], 1.7))
    out.append(BODY.strap('girth', 'body', 'le', -2.2, 26, -206, .6, .1, .5, 12))
    for s in (-1, 1):
        sd = 'l' if s > 0 else 'r'
        m = lambda d: d if s > 0 else 180 - d
        out += T.stirrup(sd, 'body', BODY.pt(-.6, m(34), .9), P(7.0 * s, 15.0, -1.2), s)
        top = BODY.pt(5.0, m(28), 1.0)
        out.append(T.limb('hanger_' + sd, 'body', 'me', [(top + P(-.6 * s, .5, 0), .35, .35), (top + P(1.6 * s, .9, .2), .3, .3)], 5, tip1=.3))
        out += T.lantern('lamp_' + sd, 'body', top + P(1.7 * s, -3.0, .2), .85)
    return out


def head_parts():
    out = [T.limb('neck', 'neck', 'fu', [(P(0, 21.2, -10.0), 4.4, 4.6), (P(0, 24.6, -12.4), 4.0, 4.0), (P(0, 28.0, -15.0), 3.4, 3.3), (P(0, 29.6, -16.6), 3.2, 3.0)], 12)]
    out.append(T.limb('skull', 'head', 'fu', [(P(0, 29.8, -13.8), 2.9, 2.7), (P(0, 30.5, -16.0), 4.5, 3.7), (P(0, 30.3, -18.6), 4.5, 3.4), (P(0, 29.4, -21.0), 2.9, 2.4), (P(0, 28.6, -23.6), 1.9, 1.6), (P(0, 28.0, -26.0), 1.25, 1.1)], 12, tip1=.4))
    out.append(T.limb('jaw', 'head', 'cr', [(P(0, 27.6, -18.4), 2.4, 1.0), (P(0, 27.0, -21.6), 1.6, .8), (P(0, 26.8, -24.6), 1.0, .6)], 8, tip1=.5))
    out.append(K.blob('nose', 'head', 'no', P(0, 28.7, -26.5), [.85, .7, .75], 7, 5))
    for s in (-1, 1):
        sd = 'l' if s > 0 else 'r'
        out.append(K.blob('eye_' + sd, 'head', 'ey', P(3.0 * s, 30.6, -20.2), [.85, .95, 1.25], 8, 5))
        out.append(T.limb('brow_' + sd, 'head', 'fu', [(P(1.5 * s, 31.7, -21.6), .6, .45), (P(3.2 * s, 31.8, -20.0), .8, .5), (P(4.4 * s, 31.6, -17.6), .5, .4)], 6, side=(0, 1, 0), tip0=.5, tip1=.9))
        for i, (y, z, ln, w) in enumerate(((30.2, -16.8, 5.2, 1.7), (28.4, -17.2, 5.4, 1.8), (26.9, -17.4, 4.2, 1.4))):    # 頬の毛
            a = P(3.0 * s, y, z)
            out.append(lock('cheek_%s%d' % (sd, i), 'head', 'cr', a, a + P(3.0 * s, -.9 - .5 * i, ln * .8), w, 1.0, side=(0, 1, 0), bow=(.8 * s, 0, -.2)))
        e = 'ear_' + sd
        b = P(2.5 * s, 32.2, -16.6)
        out.append(T.limb('ear_' + sd, e, 'fu', [(b, 2.1, 1.5), (b + P(.6 * s, 2.6, .3), 2.2, 1.35), (b + P(1.3 * s, 6.0, .7), 1.35, .9)], 7, side=(.9, 0, .25 * s), tip1=2.6))
        out.append(T.limb('earin_' + sd, e, 'cr', [(b + P(.1 * s, .8, -1.15), 1.25, .5), (b + P(.65 * s, 2.8, -.75), 1.4, .55), (b + P(1.2 * s, 5.2, -.15), .75, .5)], 6, side=(.9, 0, .25 * s), tip1=1.3))
    return out


def tail_parts():
    """炎の尾 3 本。付け根は細く、中ほどで膨らみ、舌の形に割れて尖る。"""
    out = []
    for nm, s in (('c', 0), ('l', 1), ('r', -1)):
        a, b = 'tail_' + nm, 'tail_%s2' % nm
        r = P(1.2 * s, 23.0, 9.0)
        m = P(0, 32.0, 21.0) if s == 0 else P(9.4 * s, 28.2, 20.6)
        d = P(0, 1, 0) if s == 0 else P(.40 * s, .92, 0)
        d = d / np.linalg.norm(d)
        k = 1.0 if s == 0 else .86
        q = P(.6 * s, 0, 4.6)
        pts = [r, r * .55 + m * .45 + P(0, -2.6, .6), m + P(0, -.6, .8)]
        out.append(T.limb(a, a, 'tf', [(pts[0], 1.7, 1.7), (pts[1], 2.7 * k, 2.6 * k), (pts[2], 3.9 * k, 3.7 * k), (m + d * 3 + q * .3, 4.0 * k, 3.9 * k)], 10))
        up = [m - d * 1.6, m + d * 3.5 * k + q * .25, m + d * 9.0 * k + q * .55, m + d * 14.0 * k + q * .45, m + d * 18.4 * k + q * .1]
        out.append(T.limb(b, b, 'tf', [(p, w * k, w * k * .94) for p, w in zip(up, (3.4, 4.9, 4.7, 3.3, 1.7))], 11, tip1=5.6 * k))
        out[-1].V[-1] += P(.5 * s, 0, -2.6)
        for i, (ang, h0, ln, w) in enumerate(((0, 4.0, 10.0, 2.3), (125, 6.4, 9.6, 2.1), (235, 2.6, 8.8, 2.2), (300, 8.4, 7.6, 1.7))):   # 炎の舌
            o = P(np.sin(np.radians(ang)), 0, np.cos(np.radians(ang)))
            p0 = m + d * h0 * k + q * .4 + o * 2.6 * k
            out.append(lock('flame_%s%d' % (nm, i), b, 'tf', p0, p0 + d * ln * k + o * 2.4 * k, w * k, 1.5 * k, side=np.cross(o, d), bow=o * 1.3, tip=.4))
    return out


def leg_parts():
    out = []
    for s, sd in ((1, 'l'), (-1, 'r')):
        X = lambda x, y, z: P(x * s, y, z)
        out.append(T.limb('upper_f' + sd, 'leg_f' + sd, 'fu', [(X(3.0, 22.0, -10.6), 2.5, 3.8), (X(3.7, 18.0, -11.0), 2.5, 3.4), (X(3.5, 13.6, -11.6), 1.8, 2.2), (X(3.4, 9.6, -11.8), 1.35, 1.5)], 9))
        out.append(T.limb('lower_f' + sd, 'leg_f%s_lo' % sd, 'so', [(X(3.4, 11.6, -11.7), 1.35, 1.5), (X(3.35, 8.8, -11.8), 1.45, 1.6), (X(3.35, 4.6, -11.7), 1.15, 1.25), (X(3.4, 2.4, -12.2), 1.5, 1.7), (X(3.4, .9, -12.9), 1.9, 2.5), (X(3.4, 0, -13.0), 1.8, 2.4)], 9))
        out.append(T.limb('upper_b' + sd, 'leg_b' + sd, 'fu', [(X(2.6, 23.2, 7.0), 2.4, 3.8), (X(3.8, 19.2, 6.6), 2.9, 4.4), (X(3.8, 14.6, 6.6), 2.2, 3.1), (X(3.5, 11.2, 8.6), 1.45, 1.9), (X(3.4, 9.2, 10.0), 1.2, 1.4)], 9))
        out.append(T.limb('lower_b' + sd, 'leg_b%s_lo' % sd, 'so', [(X(3.3, 11.4, 9.6), 1.35, 1.7), (X(3.3, 9.2, 10.4), 1.4, 1.7), (X(3.3, 5.0, 9.6), 1.15, 1.3), (X(3.35, 2.4, 8.8), 1.5, 1.7), (X(3.4, .9, 8.0), 1.9, 2.5), (X(3.4, 0, 7.9), 1.8, 2.4)], 9))
        for f, z in (('f', -15.0), ('b', 5.9)):
            for j, dx in enumerate((-1.2, 0, 1.2)):
                out.append(K.blob('toe_%s%s%d' % (f, sd, j), 'leg_%s%s_lo' % (f, sd), 'so', P(3.4 * s + dx, .75, z - (.35 if j == 1 else 0)), [.78, .8, 1.15], 6, 4))
        out.append(lock('elbow_' + sd, 'leg_f' + sd, 'fu', X(3.9, 18.4, -9.0), X(4.1, 13.2, -7.2), 1.2, 1.1))
        out.append(lock('hock_' + sd, 'leg_b' + sd, 'fu', X(3.8, 15.6, 9.0), X(3.8, 10.6, 12.2), 1.2, 1.1))
    return out


def build(v=None, stage=None):
    return T.hands(body_parts() + head_parts() + tail_parts() + leg_parts(), T.hand_file(NAME))


if __name__ == '__main__':
    T.main(globals(), NAME)
