# -*- coding: utf-8 -*-
"""乗り物「星読みの大猫」mount_star_lynx のメッシュの出発点（12/23 作り直し。道具は petkit.py・pets.py）。
夜色の大山猫。丸い顔と頬の長い房、先に黒い房毛のある耳、大きな足、短い尾。毛に星座が浮く。星図の布の鞍と、脇に真鍮の星盤。
座の上面は y 27.0（MountLook.seat 1.637）。前は -Z。"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402
import petkit as T  # noqa: E402
from mef_gen import lock  # noqa: E402

NAME, VIEW_C, STAGE, SEAT_TOP, P = 'mount_star_lynx', (0, 21, 0), 1, 27.0, T.P
BODY = T.Body([(-14.6, 3.6, 24.6, 17.0), (-12.6, 6.0, 26.4, 13.4), (-9.0, 7.2, 26.8, 11.6), (-4.0, 7.2, 25.6, 11.8), (1.0, 6.7, 25.0, 13.0), (5.6, 6.8, 25.8, 13.8),
               (9.6, 6.7, 26.4, 14.4), (12.6, 4.9, 25.4, 16.6), (14.4, 2.4, 23.8, 19.2)])
# 星座: 肩（前脚の付け根）と腿の外の面。点は (高さ y, 前後 z)、線は絵で描く
CONST = {'f': [(21.4, -12.4), (20.2, -8.2), (17.3, -10.8), (14.9, -8.9)], 'b': [(22.6, 5.0), (21.8, 10.0), (18.7, 7.2), (18.0, 11.0), (15.4, 8.4)]}
SEGS = {'f': [(0, 2), (1, 2), (2, 3)], 'b': [(0, 2), (1, 2), (2, 3), (2, 4)]}


def skeleton(stage=None):
    return T.skeleton(NAME)


def star(nm, bone, c, nrm, r):
    """体の面に浮く 4 つ角の星"""
    nrm = nrm / np.linalg.norm(nrm)
    t1 = np.cross(nrm, P(0, 0, 1))
    t1 /= np.linalg.norm(t1)
    t2 = np.cross(nrm, t1)
    V = [c + nrm * .75, c - nrm * .8]
    for j in range(8):
        a = math.pi / 4 * j
        rr = r if j % 2 == 0 else r * .36
        V.append(c + nrm * .1 + rr * (math.cos(a) * t1 + math.sin(a) * t2))
    F = []
    for j in range(8):
        a_, b_ = 2 + j, 2 + (j + 1) % 8
        F += [[0, a_, b_], [1, b_, a_]]
    return K.Part(nm, bone, 'gl', V, F).orient()


def outer(p, y, z, s):
    """部品の外の面（x の向き s）の、(y, z) の所の x と面の向き"""
    best = (-1e9, None)
    for t in p.tris():
        a, b, c = (p.V[i] for i in t[:3])
        M = np.array([[b[1] - a[1], c[1] - a[1]], [b[2] - a[2], c[2] - a[2]]])
        if abs(np.linalg.det(M)) < 1e-9:
            continue
        u, v = np.linalg.solve(M, [y - a[1], z - a[2]])
        if u >= -1e-6 and v >= -1e-6 and u + v <= 1 + 1e-6:
            x = (a + u * (b - a) + v * (c - a))[0]
            if x * s > best[0]:
                n = np.cross(b - a, c - a)
                best = (x * s, n * np.sign(n[0]) * s)
    return best[0] * s, best[1]


def body_parts():
    out = [BODY.part('torso', 'body', 'fu', 16)]
    for i in range(3):          # 胸の毛
        x = (i - 1) * 2.7
        q = P(x, 20.6 - .5 * abs(i - 1), -14.2 + .10 * x * x)
        out.append(lock('ruff_%d' % i, 'body', 'cr', q + P(0, 1.6, 1.2), q + P(.2 * x, -4.4, -.4), 1.9, 1.2, bow=(0, 0, -.6)))
    out.append(BODY.drape('cloth', 'body', 'cl', -5.0, 6.2, 8, 172, .15, .55, 4, 12, lambda u, v: (.7 * math.cos(v * 6.28 * 4) * (1 if u > .5 else 0), 0, 0)))
    out.append(T.saddle('saddle', 'body', 'le', SEAT_TOP, 0.4, [(z * .86, w * .92, y, d) for z, w, y, d in
                        ((-5.0, 1.5, 1.9, .4), (-4.2, 2.4, 2.3, .9), (-2.8, 3.6, .8, 1.4), (-.8, 4.5, 0, 1.7), (1.6, 4.9, .1, 1.7), (3.4, 5.0, 1.0, 1.6), (4.6, 4.4, 1.9, 1.5), (5.3, 3.8, 1.6, 1.3))], 1.7))
    out.append(BODY.strap('girth', 'body', 'le', -2.6, 16, -196, .6, .1, .5, 12))
    for s in (-1, 1):
        m = lambda d: d if s > 0 else 180 - d
        out += T.stirrup('l' if s > 0 else 'r', 'body', BODY.pt(-1.2, m(26), .9), P(8.6 * s, 14.2, -1.8), s)
    # 左の脇の真鍮の星盤（輪・十字の針・真ん中の玉）
    c = BODY.pt(3.6, 6, 1.3) + P(.2, -.6, 0)
    out.append(T.torus('astro_rim', 'body', 'me', c, 2.7, .42, e1=(0, 0, 1), e2=(.10, 1, 0), nu=14, nv=5))
    out.append(T.torus('astro_in', 'body', 'me', c + P(.15, -.3, .2), 1.6, .26, e1=(0, 0, 1), e2=(.10, 1, 0), nu=10, nv=4))
    for k, (a, l) in enumerate(((35, 2.6), (125, 2.6))):
        d = P(0, math.sin(math.radians(a)), math.cos(math.radians(a))) * l
        out.append(T.limb('astro_n%d' % k, 'body', 'me', [(c - d + P(.1, 0, 0), .26, .26), (c + d + P(.1, 0, 0), .26, .26)], 5))
    out.append(K.blob('astro_c', 'body', 'gl', c + P(.45, 0, 0), [.55, .7, .7], 6, 4))
    out.append(T.limb('astro_h', 'body', 'le', [(BODY.pt(3.6, 34, .7), .4, .9), (c + P(-.1, 3.2, 0), .4, .8)], 6))
    # 右の脇の星図の筒
    q = BODY.pt(3.4, 178, 1.5) + P(0, .4, 0)
    out.append(T.limb('tube', 'body', 'le', [(q + P(0, 1.2, -4.6), 1.2, 1.2), (q + P(0, -.8, 4.4), 1.2, 1.2)], 9))
    for k, t in enumerate((-4.7, 4.5)):
        out.append(T.limb('cap_%d' % k, 'body', 'me', [(q + P(0, -.215 * t - .02 + .2, t - .5), 1.45, 1.45), (q + P(0, -.215 * t - .02 + .2, t + .5), 1.45, 1.45)], 9))
    return out


def head_parts():
    out = [T.limb('neck', 'neck', 'fu', [(P(0, 21.4, -9.8), 5.6, 5.4), (P(0, 24.0, -12.4), 5.2, 4.9), (P(0, 26.8, -14.8), 4.6, 4.3)], 13)]
    out.append(T.limb('skull', 'head', 'fu', [(P(0, 28.6, -12.6), 3.4, 3.2), (P(0, 29.2, -14.6), 5.3, 4.6), (P(0, 29.0, -17.6), 5.6, 4.6), (P(0, 28.4, -20.0), 4.3, 3.5), (P(0, 27.4, -21.6), 2.8, 2.3)], 14, tip1=.5))
    for s in (-1, 1):
        sd = 'l' if s > 0 else 'r'
        out.append(K.blob('pad_' + sd, 'head', 'cr', P(1.15 * s, 26.4, -22.1), [1.6, 1.25, 1.5], 9, 5))
        out.append(K.blob('eye_' + sd, 'head', 'ey', P(3.25 * s, 29.3, -20.4), [1.15, 1.25, 1.1], 9, 5))
        out.append(T.limb('brow_' + sd, 'head', 'fu', [(P(1.2 * s, 30.4, -21.5), .7, .5), (P(3.4 * s, 30.9, -20.4), 1.0, .6), (P(5.2 * s, 30.4, -17.8), .6, .4)], 6, side=(0, 1, 0), tip0=.4, tip1=.7))
        for i, (y, z, dx, dy, dz, w) in enumerate(((29.0, -16.4, 3.0, -1.0, 2.6, 1.7), (27.2, -17.0, 3.2, -3.4, 2.2, 1.9), (25.6, -17.6, 2.0, -5.0, 1.6, 1.7))):    # 頬の長い房
            a = P(4.3 * s - .3 * i * s, y, z)
            out.append(lock('cheek_%s%d' % (sd, i), 'head', 'cr', a, a + P(dx * s, dy, dz), w, 1.0, side=(0, .4, 1), bow=(.8 * s, 0, 0)))
        b = P(3.1 * s, 32.0, -15.4)
        out.append(T.limb('ear_' + sd, 'head', 'fu', [(b, 2.2, 1.5), (b + P(.7 * s, 2.4, .2), 2.0, 1.2), (b + P(1.5 * s, 5.0, .5), .95, .7)], 7, side=(.9, 0, .35 * s), tip1=1.2))
        out.append(T.limb('earin_' + sd, 'head', 'cr', [(b + P(.1 * s, .7, -1.1), 1.25, .5), (b + P(.7 * s, 2.5, -.75), 1.15, .5), (b + P(1.3 * s, 4.3, -.2), .5, .4)], 6, side=(.9, 0, .35 * s), tip1=.8))
        out.append(lock('eartuft_' + sd, 'head', 'so', b + P(1.4 * s, 4.6, .45), b + P(2.4 * s, 9.6, 1.6), .75, .6, bow=(0, .3, -.3)))
    out.append(K.blob('nose', 'head', 'no', P(0, 27.6, -23.0), [1.0, .65, .7], 7, 4))
    out.append(K.blob('chin', 'head', 'cr', P(0, 25.0, -21.0), [1.7, .9, 1.5], 8, 4))
    return out


def tail_parts():
    return [T.limb('tail', 'tail', 'fu', [(P(0, 23.2, 11.6), 2.2, 2.2), (P(0, 24.4, 15.0), 2.4, 2.3), (P(0, 27.4, 17.4), 2.4, 2.3), (P(0, 31.0, 17.8), 2.2, 2.1), (P(0, 33.4, 16.8), 1.6, 1.5)], 10, tip1=1.3)]


def leg_parts():
    out = []
    for s, sd in ((1, 'l'), (-1, 'r')):
        X = lambda x, y, z: P(x * s, y, z)
        out.append(T.limb('upper_f' + sd, 'leg_f' + sd, 'fu', [(X(3.8, 22.6, -9.4), 3.2, 4.4), (X(4.6, 18.4, -10.0), 3.2, 4.1), (X(4.2, 13.6, -10.6), 2.4, 2.8), (X(3.9, 9.4, -10.9), 2.0, 2.1)], 10))
        out.append(T.limb('lower_f' + sd, 'leg_f%s_lo' % sd, 'fu', [(X(3.9, 12.0, -10.7), 2.0, 2.2), (X(3.8, 8.0, -10.9), 2.1, 2.2), (X(3.8, 4.4, -10.9), 1.9, 2.0), (X(3.9, 2.4, -11.5), 2.6, 3.1), (X(3.9, 1.0, -12.2), 3.0, 3.8), (X(3.9, 0, -12.2), 2.8, 3.6)], 10))
        out.append(T.limb('upper_b' + sd, 'leg_b' + sd, 'fu', [(X(3.4, 23.8, 8.0), 3.2, 4.4), (X(4.6, 19.6, 7.6), 3.5, 5.1), (X(4.4, 14.8, 7.4), 2.8, 3.7), (X(4.0, 11.4, 9.4), 1.9, 2.5), (X(3.8, 9.0, 11.0), 1.6, 1.8)], 10))
        out.append(T.limb('lower_b' + sd, 'leg_b%s_lo' % sd, 'fu', [(X(3.8, 11.6, 10.4), 1.8, 2.3), (X(3.8, 9.2, 11.4), 1.9, 2.2), (X(3.8, 5.0, 10.6), 1.8, 1.9), (X(3.9, 2.4, 9.6), 2.5, 3.0), (X(3.9, 1.0, 8.6), 2.9, 3.8), (X(3.9, 0, 8.6), 2.7, 3.6)], 10))
        for f, z in (('f', -15.2), ('b', 5.6)):
            for j, dx in enumerate((-2.0, -.7, .7, 2.0)):
                out.append(K.blob('toe_%s%s%d' % (f, sd, j), 'leg_%s%s_lo' % (f, sd), 'cr', P(3.9 * s + dx, .95, z + .35 * abs(dx)), [.95, 1.0, 1.35], 7, 4))
        out.append(lock('elbow_' + sd, 'leg_f' + sd, 'fu', X(4.8, 18.0, -7.6), X(4.9, 12.0, -6.2), 1.4, 1.2))
        out.append(lock('hock_' + sd, 'leg_b' + sd, 'fu', X(4.4, 16.0, 10.4), X(4.3, 10.4, 13.4), 1.4, 1.2))
    return out


def build(v=None, stage=None):
    F = body_parts() + head_parts() + tail_parts() + leg_parts()
    for p in list(F):
        if p.name.startswith('upper_'):
            s, k = (1 if p.name[-1] == 'l' else -1), p.name[6]
            for i, (y, z) in enumerate(CONST[k]):
                x, n = outer(p, y, z, s)
                F.append(star('star_%s%d' % (p.name[6:], i), p.bone, P(x, y, z), n, 1.7 if i == 2 else 1.15))
    return T.hands(F, T.hand_file(NAME))


if __name__ == '__main__':
    T.main(globals(), NAME)
