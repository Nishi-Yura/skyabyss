# -*- coding: utf-8 -*-
"""乗り物「雷の雛」mount_storm_chick のメッシュの出発点（12/23 作り直し。道具は petkit.py・pets.py）。
嵐の鳥の大きな雛。丸い体に大きな頭、重ね羽の翼（滑空で開く）、稲妻に折れる冠羽、扇の尾。首に巻き布、胸に真鍮の風見の札。
座の上面は y 27.0（MountLook.seat 1.638）。前は -Z。"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402
import petkit as T  # noqa: E402

NAME, VIEW_C, STAGE, SEAT_TOP, P = 'mount_storm_chick', (0, 19, 0), 1, 27.0, T.P
BODY = T.Body([(-14.6, 3.4, 21.0, 13.0, 16.6), (-12.8, 7.2, 24.2, 10.2, 16.6), (-9.0, 9.8, 25.8, 8.2, 16.4), (-4.0, 10.8, 26.0, 7.4, 16.2), (1.0, 10.2, 25.8, 8.2, 16.6),
               (5.4, 7.6, 25.4, 10.8, 17.8), (8.6, 4.4, 24.2, 14.8, 19.4), (10.2, 2.0, 22.8, 18.0, 20.2)])


def skeleton(stage=None):
    return T.skeleton(NAME)


def feather(nm, bn, mat, a, b, w, side, t=.45, tip=1.6, bend=(0, 0, 0)):
    """1 枚の羽（薄い板。先が丸く尖る）"""
    a, b, bend = P(*a), P(*b), P(*bend)
    return T.limb(nm, bn, mat, [(a, w * .55, t), (a + (b - a) * .45 + bend, w, t), (a + (b - a) * .85 + bend * .6, w * .8, t * .8)], 6, side=side, tip1=float(np.linalg.norm(b - a)) * .15 * tip)


def body_parts():
    out = [BODY.part('torso', 'body', 'fe', 16)]
    # 胸の羽毛の房（下へ重なる）
    for r, (y, z, w, n) in enumerate(((19.0, -13.6, 6.4, 4), (15.0, -13.6, 5.2, 3), (11.6, -12.2, 3.6, 2))):
        for i in range(n):
            x = (i - (n - 1) / 2) * w * 2 / n
            q = P(x, y, z + .06 * x * x)
            out.append(T.limb('chest_%d%d' % (r, i), 'body', 'wh', [(q + P(0, 2.2, 1.2), 1.5, .8), (q + P(0, 0, -.2), 1.9, 1.0), (q + P(0, -1.6, -.1), 1.2, .7)], 6, tip1=1.4))
    # 鞍・敷き布・腹帯
    out.append(BODY.drape('pad', 'body', 'cl', -5.6, 3.6, 36, 144, .15, .6, 3, 8, lambda u, v: (.6 * math.cos(v * 6.28 * 3), 0, 0)))
    out.append(T.saddle('saddle', 'body', 'le', SEAT_TOP, -.9, [(z * .82, w * .9, y, d) for z, w, y, d in
                        ((-5.0, 1.5, 1.9, .4), (-4.2, 2.4, 2.3, .9), (-2.8, 3.6, .8, 1.4), (-.8, 4.5, 0, 1.6), (1.6, 4.9, .1, 1.6), (3.4, 5.0, 1.0, 1.5), (4.6, 4.4, 1.9, 1.4), (5.3, 3.8, 1.6, 1.2))], 1.6))
    out.append(BODY.strap('girth', 'body', 'le', -3.4, 34, -214, .6, .1, .5, 14))
    for s in (-1, 1):       # 敷き布の後ろの角に下がる房
        out += T.tassel('t%d' % (s > 0), 'body', BODY.pt(3.4, 90 - s * 50, .8) + P(.2 * s, -.2, .5), 2.6, .8, 'sc', 'bk')
    return out


def head_parts():
    H = lambda x, y, z: P(x, y, z)
    out = [T.limb('neck', 'head', 'fe', [(H(0, 20.6, -10.0), 7.0, 5.6), (H(0, 24.2, -12.4), 7.2, 6.2), (H(0, 27.0, -13.8), 7.0, 6.4)], 14)]
    n0 = len(out)
    out.append(T.limb('skull', 'head', 'fe', [(H(0, 24.6, -12.2), 5.4, 5.0), (H(0, 26.6, -12.8), 7.4, 6.9), (H(0, 30.0, -13.4), 8.0, 7.6), (H(0, 33.4, -13.2), 7.2, 6.9), (H(0, 36.2, -12.8), 4.6, 4.5)], 16, tip1=1.1))
    # 頬の羽毛（顔のまるい盤）
    for s in (-1, 1):
        sd = 'l' if s > 0 else 'r'
        for i, (y, z, w) in enumerate(((31.6, -11.4, 2.0), (28.6, -11.2, 2.2), (25.8, -12.2, 2.0))):
            b = P(7.0 * s, y, z)
            out.append(T.limb('cheek_%s%d' % (sd, i), 'head', 'wh', [(b + P(-1.6 * s, .8, -1.2), w * .7, 1.0), (b + P(.5 * s, -.1, .5), w, .8), (b + P(1.3 * s, -.8, 2.0), w * .6, .5)], 6, side=(0, 1, 0), tip1=1.5))
        out.append(K.blob('eye_' + sd, 'head', 'ey', P(4.9 * s, 30.8, -18.6), [1.75, 2.1, 1.35], 10, 6))
        out.append(T.limb('brow_' + sd, 'head', 'wf', [(P(2.2 * s, 32.6, -20.2), .7, .5), (P(4.8 * s, 33.9, -18.8), 1.0, .6), (P(7.2 * s, 34.0, -15.6), .7, .5)], 6, side=(0, 1, 0), tip0=.8, tip1=1.6))
    out.append(T.limb('beak', 'head', 'bk', [(H(0, 28.8, -18.6), 2.9, 2.0), (H(0, 28.7, -21.2), 2.3, 1.7), (H(0, 28.0, -23.4), 1.3, 1.2)], 9, tip1=1.2))
    out[-1].V[-1] += P(0, -1.2, .5)
    out.append(T.limb('beak_lo', 'head', 'bk', [(H(0, 26.9, -18.4), 2.1, 1.0), (H(0, 26.6, -21.0), 1.4, .7)], 7, tip1=1.0))
    for p in out[n0:]:
        p.V[:, 2] -= 2.0        # 乗り手の膝と頭のあいだを空ける
    # 首の巻き布（輪と後ろへなびく端）
    out.append(T.limb('scarf', 'head', 'sc', [(H(0, 21.7, -12.0), 7.8, 6.6), (H(0, 22.6, -12.6), 8.8, 7.6), (H(0, 24.2, -13.4), 8.8, 7.6), (H(0, 25.2, -14.0), 7.8, 6.8)], 16))
    out.append(K.blob('knot', 'head', 'sc', P(7.4, 22.8, -8.6), [1.7, 1.7, 1.6], 7, 5))
    for i, (e, y) in enumerate(((P(14.2, 17.6, -3.4), 1.0), (P(12.6, 14.4, -7.4), .4))):
        a = P(7.6, 22.8, -8.2)
        out.append(T.limb('scarf_e%d' % i, 'head', 'sc', [(a, 1.0, .5), (a * .5 + e * .5 + P(1.0, y, .4), 1.6, .45), (e, 1.9, .4)], 6, side=(0, .5, 1), tip1=.2))
    return out


def crest_parts():
    """稲妻の形に折れて後ろへ流れる冠羽 3 本。先だけ光る。"""
    out = []
    for i, (x, k) in enumerate(((0, 1.0), (2.3, .74), (-2.3, .74))):
        pts = [P(x, 34.6, -17.2), P(x * 1.4, 35 + 4.8 * k, -15.4 + .3 * i), P(x * 1.7, 35 + 4.0 * k, -12.4), P(x * 2.1, 35 + 8.6 * k, -10.4), P(x * 2.2, 35 + 7.8 * k, -7.9)]
        w = [1.7 * k + .2, 1.9 * k, 1.3 * k, 1.7 * k, 1.0 * k]
        out.append(T.limb('crest_%d' % i, 'crest', 'cr', [(p, .62, r) for p, r in zip(pts[:4], w[:4])], 6, tip1=.4))
        out.append(T.limb('bolt_%d' % i, 'crest', 'gl', [(pts[3] - P(0, .9 * k, .4), .74, w[3] * .95), (pts[4], .6, 1.1 * k)], 6, tip1=5.0 * k))
        out[-1].V[-1] += P(0, 3.6 * k, 0)
    return out


def wing_parts():
    """たたんだ翼。肩から下へ垂れ、羽は後ろへ重なる（滑空では肩から横へ開く）。"""
    out = []
    for s, sd in ((1, 'l'), (-1, 'r')):
        bn = 'wing_' + sd
        X = lambda x, y, z: P(x * s, y, z)
        out.append(T.limb('arm_' + sd, bn, 'fe', [(X(6.8, 24.4, -4.6), 2.4, 1.6), (X(9.2, 25.5, -4.8), 3.2, 1.6), (X(10.9, 23.0, -4.6), 4.6, 1.5), (X(12.0, 18.6, -3.4), 5.0, 1.4), (X(12.4, 14.4, -1.6), 3.8, 1.1), (X(12.2, 11.4, .4), 2.2, .8)], 9, side=(0, 0, 1), tip1=1.0))
        for i in range(5):       # 風切り羽（外）
            t = i / 4
            out.append(feather('prim_%s%d' % (sd, i), bn, 'wf', X(12.1 - .1 * i, 16.0 - 1.1 * i, .4 - .3 * i), X(11.6 - .35 * i, 10.6 - 1.7 * i + .9 * i * t, 9.6 - 1.1 * i), 1.7, (0, 1, .4)))
        for i in range(4):       # 雨覆い（内）
            out.append(feather('sec_%s%d' % (sd, i), bn, 'fl', X(12.5, 21.8 - 1.7 * i, -1.8 + .3 * i), X(12.4, 17.8 - 2.0 * i, 7.4 - .8 * i), 1.8, (0, 1, .4), .5))
    return out


def tail_parts():
    out = [T.limb('rump', 'tail', 'fe', [(P(0, 21.6, 4.6), 4.4, 3.6), (P(0, 22.4, 8.0), 3.9, 2.8), (P(0, 23.6, 11.0), 2.8, 1.7)], 10, tip1=1.0)]
    for i in range(5):
        a = math.radians((i - 2) * 24)
        r = 9.6 - .9 * abs(i - 2)
        b = P(0, 22.8 + .12 * (i % 2), 8.6)
        out.append(feather('fan_%d' % i, 'tail', 'wf', b, b + P(math.sin(a) * r, 5.0 - .9 * abs(i - 2), math.cos(a) * r), 2.0, (math.cos(a), 0, -math.sin(a)), .5))
    return out


def leg_parts():
    out = []
    for s, sd in ((1, 'l'), (-1, 'r')):
        up, lo = 'leg_' + sd, 'leg_%s_lo' % sd
        X = lambda x, y, z: P(x * s, y, z)
        out.append(T.limb('thigh_' + sd, up, 'fe', [(X(4.6, 13.8, -3.6), 3.4, 3.8), (X(5.2, 11.0, -4.0), 3.6, 3.9), (X(5.4, 8.4, -4.4), 2.7, 2.9), (X(5.4, 6.9, -4.5), 1.9, 2.1)], 10))
        out.append(T.limb('shank_' + sd, lo, 'bk', [(X(5.2, 9.0, -4.6), 1.1, 1.2), (X(5.3, 5.0, -4.7), 1.05, 1.2), (X(5.4, 2.0, -5.0), 1.3, 1.4), (X(5.4, .3, -5.1), 1.5, 1.6)], 8))
        c = X(5.4, 1.0, -5.2)
        for j, (deg, ln) in enumerate(((-34, 4.4), (0, 5.2), (34, 4.4), (180, 3.4))):
            t = math.radians(deg * s)
            d = P(math.sin(t), 0, -math.cos(t))
            out += T.toe('%s%d' % (sd, j), lo, 'bk', 'ta', c + d * .5, c + d * ln + P(0, -.2, 0), 1.0, 1.7, .6)
    return out


def build(v=None, stage=None):
    return T.hands(body_parts() + head_parts() + crest_parts() + wing_parts() + tail_parts() + leg_parts(), T.hand_file(NAME))


if __name__ == '__main__':
    T.main(globals(), NAME)
