# -*- coding: utf-8 -*-
"""乗り物「灯り守の大守宮」mount_abyss_gecko のメッシュの出発点（12/23 作り直し。道具は petkit.py・pets.py）。
淵の壁に張り付く平たい大守宮。広い頭と飛び出す目、吸盤の丸い指、葉の形の太い尾。鞍の後ろの曲がった竿に淵の灯りを吊る。
座の上面は y 16.4（MountLook.seat 0.975）。前は -Z。"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402
import petkit as T  # noqa: E402

NAME, VIEW_C, STAGE, SEAT_TOP, P = 'mount_abyss_gecko', (0, 11, 0), 1, 16.4, T.P
BODY = T.Body([(-16.0, 3.8, 15.0, 9.4), (-13.0, 5.6, 15.6, 7.8), (-9.0, 8.0, 15.4, 6.2), (-4.0, 9.2, 14.8, 5.0), (1.0, 9.4, 14.7, 4.8), (6.0, 8.2, 14.9, 5.6),
               (10.4, 6.0, 14.8, 7.0), (14.0, 4.0, 14.2, 8.4)])


def skeleton(stage=None):
    return T.skeleton(NAME)


def body_parts():
    out = [BODY.part('torso', 'body', 'sk', 16)]
    # 脇のひだ（壁に張り付くとき影を消す薄い皮）
    for s in (-1, 1):
        sd = 'l' if s > 0 else 'r'
        a, b = (-14, 8) if s > 0 else (172, 194)
        out.append(BODY.drape('frill_' + sd, 'body', 'fr', -9.4, 9.6, a, b, .2, .5, 8, 2, lambda u, v, s=s: (0, 0, (1.9 + .5 * math.cos(u * 6.28 * 4)) * math.sin(math.pi * min(max(u, .04), .96)) * (1 - abs(2 * v - 1)))))
    out.append(BODY.drape('cloth', 'body', 'cl', -5.6, 6.6, 24, 156, .15, .5, 3, 10, lambda u, v: (.5 * math.cos(v * 6.28 * 4), 0, 0)))
    out.append(T.saddle('saddle', 'body', 'le', SEAT_TOP, -.4, [(z * .86, w * .92, y * .9, d) for z, w, y, d in
                        ((-5.0, 1.5, 1.9, .4), (-4.2, 2.4, 2.3, .8), (-2.8, 3.6, .8, 1.2), (-.8, 4.5, 0, 1.3), (1.6, 4.9, .1, 1.3), (3.4, 5.0, 1.0, 1.2), (4.6, 4.4, 1.9, 1.2), (5.3, 3.8, 1.6, 1.0))], 1.5))
    out.append(BODY.strap('girth_a', 'body', 'le', -3.4, 20, -200, .6, .1, .5, 14))
    out.append(BODY.strap('girth_b', 'body', 'le', 4.2, 20, -200, .6, .1, .5, 14))
    # 曲がった竿と淵の灯り
    q = [P(0, 14.4, 7.6), P(0, 19.0, 9.4), P(0, 24.6, 10.0), P(0, 28.6, 8.2), P(0, 29.6, 5.2), P(0, 28.6, 3.6)]
    out.append(T.limb('mast', 'body', 'me', [(p, r, r) for p, r in zip(q, (.75, .65, .55, .5, .45, .4))], 7, tip1=.2))
    out.append(K.blob('mast_base', 'body', 'me', P(0, 14.6, 7.7), [1.7, 1.1, 1.7], 8, 4))
    out.append(T.torus('mast_ring', 'body', 'me', P(0, 28.2, 3.7), .7, .22, e1=(1, 0, 0), e2=(0, 1, 0), nu=7, nv=4))
    out += T.lantern('lamp', 'body', P(0, 24.6, 3.7), 1.05)
    # 丸めた油布と油壺（灯り守の道具）
    out.append(T.limb('roll', 'body', 'cl', [(P(-5.2, 16.4, 9.6), 1.5, 1.5), (P(5.2, 16.4, 9.6), 1.5, 1.5)], 9, side=(0, 1, 0)))
    for s in (-1, 1):
        out.append(T.torus('rolltie_%d' % (s > 0), 'body', 'le', P(3.0 * s, 16.4, 9.6), 1.55, .32, e1=(0, 0, 1), nu=9, nv=4))
    return out


def head_parts():
    out = [T.limb('skull', 'head', 'sk', [(P(0, 12.4, -12.6), 4.2, 3.0), (P(0, 13.0, -16.0), 6.0, 3.5), (P(0, 13.0, -19.6), 7.0, 3.5), (P(0, 12.6, -23.2), 6.2, 2.9), (P(0, 12.2, -26.2), 4.4, 2.1), (P(0, 12.0, -28.2), 2.7, 1.5)], 14, tip1=.6),
           T.limb('jaw', 'head', 'be', [(P(0, 10.4, -14.0), 4.2, 1.6), (P(0, 10.2, -18.6), 6.5, 1.7), (P(0, 10.2, -22.8), 5.7, 1.5), (P(0, 10.6, -26.8), 3.0, 1.0)], 12, tip1=.6)]
    for s in (-1, 1):
        sd = 'l' if s > 0 else 'r'
        out.append(K.blob('mound_' + sd, 'head', 'sk', P(5.1 * s, 15.6, -20.4), [2.5, 2.3, 2.8], 10, 6))
        out.append(K.blob('eye_' + sd, 'head', 'ey', P(6.5 * s, 16.0, -20.9), [1.55, 1.75, 2.0], 10, 6))
        out.append(T.limb('lid_' + sd, 'head', 'sk', [(P(4.9 * s, 18.0, -18.2), .9, .45), (P(6.2 * s, 18.0, -20.6), 1.3, .5), (P(5.6 * s, 17.6, -23.0), .9, .4)], 6, tip0=.4, tip1=.4))
        out.append(K.blob('nostril_' + sd, 'head', 'no', P(1.7 * s, 12.9, -28.0), [.5, .4, .5], 6, 4))
    # 後ろ頭の柔らかい角
    for i, (x, z, h) in enumerate(((3.0, -14.6, 1.9), (4.6, -16.0, 1.6))):
        for s in (-1, 1):
            out.append(T.limb('horn_%d%d' % (i, s > 0), 'head', 'fr', [(P(x * s, 14.8, z - .6), .8, .8), (P(x * s * 1.08, 16.4, z + .2), .55, .55)], 6, tip1=h))
    return out


def tail_parts():
    """葉の形の尾: 付け根でくびれ、中ほどで横へ平たく広がる"""
    out = [T.limb('tail', 'tail', 'sk', [(P(0, 11.4, 9.6), 4.0, 3.0), (P(.1, 10.8, 13.4), 3.3, 2.6), (P(.5, 9.4, 17.0), 4.4, 2.3), (P(1.4, 7.8, 21.6), 5.2, 1.9), (P(2.8, 6.2, 26.2), 4.4, 1.5), (P(4.2, 4.8, 30.4), 2.6, 1.0)], 12, tip1=4.4)]
    for s in (-1, 1):
        for i, (x, y, z, c) in enumerate(((4.0, 9.2, 17.4, .5), (4.9, 7.8, 21.0, 1.3), (4.4, 6.6, 24.8, 2.4), (3.0, 5.6, 28.4, 3.6))):
            b = P(c + x * s, y, z)
            out.append(T.limb('leaf_%d%d' % (i, s > 0), 'tail', 'fr', [(b - P(1.2 * s, 0, 0), .5, 1.7), (b + P(1.0 * s, -.1, .9), .35, 1.2)], 6, side=(0, 1, 0), tip1=1.5))
    return out


def leg_parts():
    out = []
    for s, sd in ((1, 'l'), (-1, 'r')):
        for fr in (True, False):
            nm = ('f' if fr else 'b') + sd
            up, lo = 'leg_' + nm, 'leg_' + nm + '_lo'
            z = -10 if fr else 8
            f = -1 if fr else 1
            X = lambda x, y, dz: P(x * s, y, z + dz)
            out.append(T.limb('upper_' + nm, up, 'sk', [(X(5.4, 9.8, 0), 3.1, 2.8), (X(8.6, 11.2, -.2), 2.9, 2.7), (X(11.4, 12.4, -.6 if fr else -.8), 2.2, 2.2), (X(13.4, 12.4, -.9), 1.6, 1.7)], 10, side=(0, 0, 1)))
            out.append(T.limb('fore_' + nm, lo, 'sk', [(X(12.0, 12.8, -.8), 1.6, 1.7), (X(13.8, 11.4, -1.0), 2.1, 2.1), (X(15.2, 7.6, -.6 + 1.0 * f), 1.8, 1.8), (X(16.4, 3.4, -.6 + 1.8 * f), 1.5, 1.4), (X(17.0, 1.3, -.8 + 2.0 * f), 2.3, 1.2)], 10, side=(0, 0, 1), tip1=.4))
            c = X(17.0, 1.1, -.8 + 2.0 * f)
            for j, a in enumerate((-62, -26, 8, 42, 80)):
                t = math.radians(a + (30 if fr else 74))
                d = P(math.sin(t) * s, 0, -math.cos(t))
                ln = (3.4, 4.6, 5.0, 4.6, 3.4)[j]
                e = c + d * ln + P(0, -.55, 0)
                out.append(T.limb('toe_%s%d' % (nm, j), lo, 'sk', [(c, .95, .8), ((c + e) / 2 + P(0, .35, 0), .75, .65), (e, .7, .5)], 6, side=np.cross(d, P(0, 1, 0))))
                out.append(T.limb('pad_%s%d' % (nm, j), lo, 'be', [(e + P(0, .45, 0), 1.0, 1.0), (e + P(0, .1, 0), 1.45, 1.45), (P(e[0], 0, e[2]), 1.3, 1.3)], 8, side=(1, 0, 0)))
    return out


def build(v=None, stage=None):
    return T.hands(body_parts() + head_parts() + tail_parts() + leg_parts(), T.hand_file(NAME))


if __name__ == '__main__':
    T.main(globals(), NAME)
