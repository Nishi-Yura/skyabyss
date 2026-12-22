# -*- coding: utf-8 -*-
"""乗り物「殻の亀」mount_shell_tortoise のメッシュの出発点（12/23 作り直し。道具は petkit.py・pets.py）。
海を渡る大亀。甲羅は一枚ずつ盛り上がった甲板（背 5・脇 4 対・縁 9 対）で、年輪の筋が入る。鞍は背もたれのある座布団、脇に錨と綱。
座の上面は y 33.0（MountLook.seat 2.013）。前は -Z。"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402
import petkit as T  # noqa: E402

NAME, VIEW_C, STAGE, SEAT_TOP, P = 'mount_shell_tortoise', (0, 18, 0), 1, 33.0, T.P
BODY = T.Body([(-15.4, 4.4, 21.6, 16.2, 17.4), (-13.4, 9.2, 25.4, 15.0, 17.4), (-9.0, 12.4, 28.6, 14.4, 17.4), (-4.0, 13.6, 30.3, 14.2, 17.4), (1.4, 13.8, 30.6, 14.2, 17.4),
               (7.0, 13.0, 29.4, 14.2, 17.4), (12.0, 9.8, 26.2, 14.8, 17.4), (15.0, 5.4, 22.4, 15.8, 17.4), (16.2, 2.2, 20.0, 16.6, 17.4)])
# 甲板: 名前 → (z0, z1, 度0, 度1)
SCUTES = {}
for _i, (_a, _b) in enumerate(((-15.3, -9.0), (-8.7, -2.6), (-2.3, 3.7), (4.0, 9.8), (10.1, 16.1))):
    SCUTES['vert_%d' % _i] = (_a, _b, 63, 117)
for _i, (_a, _b) in enumerate(((-15.1, -6.4), (-6.1, .8), (1.1, 7.9), (8.2, 15.9))):
    SCUTES['cost_l%d' % _i] = (_a, _b, 16, 60)
    SCUTES['cost_r%d' % _i] = (_a, _b, 120, 164)
_e = np.linspace(-15.3, 16.0, 10)
for _i in range(9):
    SCUTES['marg_l%d' % _i] = (_e[_i] + .12, _e[_i + 1] - .12, -10, 13)
    SCUTES['marg_r%d' % _i] = (_e[_i] + .12, _e[_i + 1] - .12, 167, 190)


def skeleton(stage=None):
    return T.skeleton(NAME)


def scute(nm):
    z0, z1, a, b = SCUTES[nm]
    if nm.startswith('marg'):   # 縁: 下ほど外へ張り出す
        fl = (lambda u, v: (0, 0, 1.7 * (1 - v))) if nm[5] == 'l' else (lambda u, v: (0, 0, 1.7 * v))
        return BODY.drape(nm, 'body', 'sh', z0, z1, a, b, .3, 1.1, 1, 2, fl)
    pk = 1.9 if nm.startswith('vert') else 1.7

    def sh(u, v):
        p, q = 2 * u - 1, 2 * v - 1
        pinch = 3.4 if nm.startswith('vert') else 0
        return (0, -pinch * np.sign(q) * abs(q) * abs(p) * 2, pk * (1 - abs(p) ** 1.6) * (1 - abs(q) ** 1.6))
    return BODY.drape(nm, 'body', 'sh', z0, z1, a, b, .2, .9, 4, 4, sh)


def body_parts():
    out = [BODY.part('under', 'body', 'se', 16)]
    out.append(T.limb('plastron', 'body', 'pl', [(P(0, 15.6, -14.6), 5.0, 1.6), (P(0, 14.8, -9.0), 10.0, 2.2), (P(0, 14.4, 1.0), 10.8, 2.4), (P(0, 14.8, 10.0), 9.6, 2.2), (P(0, 15.6, 15.0), 5.0, 1.6)], 12))
    out += [scute(n) for n in SCUTES]
    # 座布団・背もたれ（流木の柱と渡し木）・綱
    out.append(BODY.drape('pad', 'body', 'cl', -4.6, 7.2, 58, 122, 1.4, 1.0, 3, 5, lambda u, v: (0, 0, -.7 * abs(2 * v - 1) ** 2), 2.0))
    out.append(T.saddle('saddle', 'body', 'le', SEAT_TOP, 1.2, [(-4.8, 2.4, .7, .5), (-4.0, 3.8, 1.0, .9), (-2.4, 4.8, .3, 1.2), (0, 5.2, 0, 1.3), (2.4, 5.2, .1, 1.2), (4.2, 4.8, .9, 1.0), (4.9, 4.2, .8, .9)], 1.8))
    for s in (-1, 1):
        out.append(T.limb('post_%d' % (s > 0), 'body', 'wd', [(P(4.2 * s, 30.0, 6.4), .75, .75), (P(4.5 * s, 34.2, 7.2), .7, .7), (P(4.7 * s, 38.0, 8.0), .8, .8)], 6, tip1=.6))
    for i, y in enumerate((34.4, 36.8)):
        out.append(T.limb('rail_%d' % i, 'body', 'wd', [(P(-5.8, y - .1, 7.2 + .45 * i), .55, .55), (P(0, y + .4, 7.7 + .45 * i), .65, .65), (P(5.8, y, 7.2 + .45 * i), .5, .5)], 6, side=(0, 1, 0)))
        for s in (-1, 1):
            out.append(T.torus('lash_%d%d' % (i, s > 0), 'body', 'ro', P(4.55 * s, y, 7.3 + .45 * i), .95, .3, e1=(1, 0, 0), e2=(0, .75, .65), nu=8, nv=4))
    out.append(BODY.strap('band_a', 'body', 'ro', -4.0, 62, 14, .45, 1.5, .6, 4))
    out.append(BODY.strap('band_b', 'body', 'ro', -4.0, 118, 166, .45, 1.5, .6, 4))
    # 右の脇: 錨、左の脇: 巻いた綱
    a = P(15.4, 25.6, 2.4)
    out.append(T.limb('anchor_shank', 'body', 'me', [(a + P(-1.2, 2.6, 0), .5, .5), (a + P(.7, -4.6, 0), .6, .6)], 6))
    out.append(T.torus('anchor_ring', 'body', 'me', a + P(-1.4, 3.4, 0), 1.0, .3, e1=(0, 0, 1), nu=8, nv=4))
    out.append(T.limb('anchor_stock', 'body', 'wd', [(a + P(-.9, 1.6, -2.6), .45, .45), (a + P(-.9, 1.6, 2.6), .45, .45)], 6))
    for k in (-1, 1):
        out.append(K.tube('anchor_arm%d' % (k > 0), 'body', 'me', [a + P(.7, -4.5, 0), a + P(.6, -4.2, 2.0 * k), a + P(.4, -2.8, 3.6 * k), a + P(.2, -1.2, 4.2 * k)], [.65, .6, .5, 0], 6, tip1=True))
        out.append(T.limb('anchor_fluke%d' % (k > 0), 'body', 'me', [(a + P(.45, -3.2, 3.0 * k), .3, .5), (a + P(.35, -2.4, 3.5 * k), .35, 1.0)], 5, tip1=.9))
    c = P(-15.3, 24.4, 2.0)
    for i, (r, dz) in enumerate(((3.1, 0), (2.7, .4), (3.2, -.4))):
        out.append(T.torus('coil_%d' % i, 'body', 'ro', c + P(-.45 * i + .3, -.15 * i, dz), r, .55, e1=(0, 0, 1), e2=(.32, .95, 0), nu=11, nv=4))
    # 甲板の継ぎ目に付いた苔と光る胞子
    for i, (z0, z1, d0, d1) in enumerate(((6.6, 11.4, 46, 70), (-11.4, -7.0, 108, 132), (9.0, 13.4, 134, 156), (-8.6, -4.6, 18, 36))):
        out.append(BODY.drape('moss_%d' % i, 'body', 'mo', z0, z1, d0, d1, 1.5, .9, 3, 3, lambda u, v: (0, 0, -.9 * (abs(2 * u - 1) ** 2 + abs(2 * v - 1) ** 2)), 1.6))
        for j, (u, v) in enumerate(((.35, .3), (.7, .65))):
            b = BODY.pt(z0 + (z1 - z0) * u, d0 + (d1 - d0) * v, 2.0)
            out.append(K.blob('spore_%d%d' % (i, j), 'body', 'gl', b, [.6, .6, .6], 6, 4))
    return out


def head_parts():
    out = [T.limb('neck', 'neck', 'sk', [(P(0, 16.0, -10.0), 4.0, 3.2), (P(0, 15.8, -14.4), 3.9, 3.3), (P(0, 16.2, -17.0), 3.3, 2.9), (P(0, 16.8, -19.0), 3.5, 3.1), (P(0, 17.4, -21.0), 3.0, 2.8), (P(0, 17.8, -22.8), 2.6, 2.4)], 11)]
    out.append(T.limb('skull', 'head', 'sk', [(P(0, 18.0, -20.8), 2.6, 2.3), (P(0, 18.6, -23.2), 4.0, 3.5), (P(0, 18.2, -25.8), 3.7, 3.1), (P(0, 17.4, -27.8), 2.4, 2.3)], 11))
    out.append(T.limb('beak', 'head', 'bk', [(P(0, 17.8, -26.4), 2.7, 2.3), (P(0, 17.2, -28.4), 2.0, 1.9), (P(0, 16.2, -29.6), 1.0, 1.2)], 9, tip1=1.0))
    out[-1].V[-1] += P(0, -1.4, .7)   # 鉤に曲がる嘴の先
    out.append(T.limb('chin', 'head', 'bk', [(P(0, 15.8, -23.4), 2.4, 1.1), (P(0, 15.0, -26.8), 1.7, .9)], 8, tip1=.8))
    for i, (x, z, r) in enumerate(((0, -23.0, 1.7), (1.9, -24.6, 1.2), (-1.9, -24.6, 1.2))):   # 頭の上の甲板 3 枚
        out.append(T.limb('crown_%d' % i, 'head', 'sh', [(P(x, 21.0, z + r), r * .6, .5), (P(x, 21.7 - .15 * abs(x), z), r, .7), (P(x, 21.2 - .2 * abs(x), z - r), r * .6, .5)], 7))
    for s in (-1, 1):
        sd = 'l' if s > 0 else 'r'
        out.append(K.blob('eye_' + sd, 'head', 'ey', P(3.45 * s, 18.9, -25.0), [.75, .95, 1.05], 8, 5))
        out.append(T.limb('lid_' + sd, 'head', 'sk', [(P(3.2 * s, 20.0, -23.6), .8, .5), (P(3.6 * s, 19.9, -25.2), .95, .55), (P(2.9 * s, 19.4, -26.6), .6, .4)], 6, tip0=.6))
    return out


def tail_parts():
    return [T.limb('tail', 'tail', 'sk', [(P(0, 15.8, 12.0), 2.6, 2.2), (P(0, 14.8, 15.8), 2.1, 1.7), (P(0, 13.2, 18.8), 1.2, 1.1)], 8, tip1=2.0)]


def leg_parts():
    out = []
    for s, sd in ((1, 'l'), (-1, 'r')):
        for fr in (True, False):
            nm = ('f' if fr else 'b') + sd
            up, lo = 'leg_' + nm, 'leg_' + nm + '_lo'
            m = -1 if fr else 1
            X = lambda x, y, z: P(x * s, y, z * m)
            out.append(T.limb('upper_' + nm, up, 'sk', [(X(5.0, 16.8, 8.6), 3.2, 3.2), (X(8.8, 14.0, 9.6), 4.3, 4.2), (X(10.0, 10.4, 10.2), 3.9, 3.8), (X(9.6, 7.4, 10.4), 3.0, 3.0)], 11))
            out.append(T.limb('lower_' + nm, lo, 'sk', [(X(9.6, 10.6, 10.3), 2.9, 2.9), (X(9.7, 7.6, 10.5), 3.7, 3.7), (X(9.6, 4.4, 10.4), 3.3, 3.3), (P(9.6 * s, 1.8, 10.4 * m - .3), 4.0, 4.2), (P(9.6 * s, 0, 10.4 * m - .4), 3.9, 4.2)], 11))
            z = 10.4 * m
            for j, (dx, dz) in enumerate(((-2.4, -3.0), (-.8, -4.0), (.9, -4.0), (2.5, -2.9))):   # 短く太い爪
                b = P((9.6 + dx) * s, 1.0, z + dz)
                out.append(T.limb('claw_%s%d' % (nm, j), lo, 'bk', [(b + P(0, .2, .9), .85, .85), (b + P(0, -.1, -.7), .7, .65)], 6, tip1=1.0))
            for j, (y, x, w, bn) in enumerate(((10.2, 10.6, 1.5, up), (7.0, 10.4, 1.7, lo), (4.2, 10.0, 1.5, lo), (8.6, 12.2, 1.1, lo), (5.4, 12.2, 1.2, lo))):   # 脚の前と外の大きな鱗
                zz = z - (3.5 if j < 3 else 1.2)
                out.append(T.limb('scale_%s%d' % (nm, j), bn, 'pl', [(P(x * s, y + 1.1, zz + .3), w * .7, .5), (P(x * s, y - .2, zz - .35), w, .7)], 6, tip1=1.0))
    return out


def build(v=None, stage=None):
    return T.hands(body_parts() + head_parts() + tail_parts() + leg_parts(), T.hand_file(NAME))


if __name__ == '__main__':
    T.main(globals(), NAME)
