# -*- coding: utf-8 -*-
"""乗り物「空鱏」mount_sky_ray のメッシュの出発点（12/23 作り直し。道具は petkit.py・pets.py）。
空を泳ぐ大鱏。1 枚の広い翼を翼型の断面でつなぎ、縁に小さな切れ込みのひれ。背に星のような斑、えらは腹に五筋。
鞍は低い座と手すりの輪、両脇に風を受ける長い布の幟。座の上面は y 25.4（MountLook.seat 1.537）。前は -Z。"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402
import petkit as T  # noqa: E402

NAME, VIEW_C, STAGE, SEAT_TOP, P = 'mount_sky_ray', (0, 20, 4), 1, 25.4, T.P
# 平面形（|x| ごと）: 前縁 z・後縁 z・厚み・断面の中心の高さ
PX = [0.0, 4.0, 8.0, 12.0, 16.0, 20.0, 24.0, 28.0, 33.0, 38.0, 43.0, 47.5, 51.0]
PLE = [-15.6, -14.6, -10.8, -7.0, -4.2, -1.8, 0.8, 3.4, 6.6, 9.8, 13.2, 16.6, 20.6]
PTE = [11.5, 10.6, 9.2, 8.2, 7.8, 8.0, 8.6, 9.6, 11.2, 13.0, 15.4, 18.2, 21.6]
PTH = [6.4, 6.1, 5.3, 4.5, 3.8, 3.1, 2.6, 2.2, 1.9, 1.6, 1.3, 1.0, 0.0]
PY = [20.8, 20.8, 21.3, 21.9, 22.5, 23.1, 23.8, 24.4, 25.0, 25.3, 25.2, 24.6, 23.4]
TU = [0.06, 0.2, 0.42, 0.7]
BX, BY = [0.0, 8.0, 12.0, 16.0, 20.0, 26.0, 34.0, 51.0], [1.3, 1.25, 1.0, 0.75, 0.6, 0.48, 0.4, 0.38]
UX, UY = [0.0, 7.0, 10.0, 13.0, 17.0, 24.0, 51.0], [0.62, 0.62, 0.78, 0.84, 0.76, 0.64, 0.62]


def skeleton(stage=None):
    return T.skeleton(NAME)


def plan(ax):
    return tuple(np.interp(ax, PX, a) for a in (PLE, PTE, PTH, PY))


def _prof(t):
    return 2.6 * np.sqrt(t) * (1 - t)


def top_y(x, z):
    """背の面の高さ"""
    le, te, th, y = plan(abs(x))
    t = np.clip((z - le) / (te - le), .001, .999)
    return float(y + th * np.interp(abs(x), UX, UY) * _prof(t))


def section(x, scale=1.0):
    le, te, th, y = plan(abs(x))
    zc, half = (le + te) / 2, (te - le) / 2 * scale
    le, te, th = zc - half, zc + half, th * scale
    b, u = np.interp(abs(x), BX, BY), np.interp(abs(x), UX, UY)
    ring = [P(x, y, le)] + [P(x, y + th * u * _prof(t), le + (te - le) * t) for t in TU] + [P(x, y, te)]
    return ring + [P(x, y - th * b * _prof(min(t * .8 + .08, .9)), le + (te - le) * t) for t in reversed(TU)]


def span(name, bone, xs, scale, tip=False):
    out = []
    for s, sd in ((1, 'l'), (-1, 'r')):
        sc = scale if isinstance(scale, list) else [scale] * len(xs)
        le, te, th, y = plan(PX[-1])
        out.append(K.loft(name + '_' + sd, bone.replace('#', sd), 'sk', [section(s * x, k) for x, k in zip(xs, sc)], tip1=P(s * PX[-1], y - .7, (le + te) / 2 + .6) if tip else None))
    return out


def body_parts():
    xs = [-14.5, -13.0, -11.0, -8.0, -5.0, -2.5, 0.0, 2.5, 5.0, 8.0, 11.0, 13.0, 14.5]
    out = [K.loft('disc', 'body', 'sk', [section(x, {14.5: .9, 13.0: 1.0}.get(abs(x), 1.06)) for x in xs])]
    # 顔: 前へ張る頭の丸み、内へ巻く頭鰭、脇の目と瞼、白い口元
    out.append(T.limb('brow', 'body', 'sk', [(P(0, 21.6, -9.0), 6.4, 2.8), (P(0, 21.6, -13.0), 6.6, 2.7), (P(0, 21.0, -16.2), 5.6, 2.0), (P(0, 20.4, -17.6), 4.2, 1.2)], 14, tip1=.4))
    out.append(T.limb('mouth', 'body', 'mo', [(P(-4.2, 18.6, -15.4), .7, 1.3), (P(0, 18.4, -16.4), 1.0, 1.7), (P(4.2, 18.6, -15.4), .7, 1.3)], 8, side=(0, 1, 0), tip0=1.2, tip1=1.2))
    for s in (-1, 1):
        sd = 'l' if s > 0 else 'r'
        q = [P(5.0 * s, 20.8, -13.6), P(6.6 * s, 20.6, -17.6), P(6.7 * s, 19.7, -21.4), P(5.4 * s, 18.7, -24.4)]
        out.append(T.limb('lobe_' + sd, 'body', 'sk', [(q[0], 2.5, 1.3), (q[1], 2.4, 1.1), (q[2], 1.9, .9), (q[3], 1.2, .7)], 8, side=(.25 * s, 1, 0), tip1=1.6))
        out[-1].V[-1] += P(-1.5 * s, .2, .6)
        out.append(K.blob('eye_' + sd, 'body', 'ey', P(7.0 * s, 21.8, -13.2), [.95, 1.25, 1.35], 9, 5))
        out.append(T.limb('lid_' + sd, 'body', 'sk', [(P(6.3 * s, 23.1, -10.6), 1.2, .55), (P(6.8 * s, 23.2, -13.0), 1.4, .6), (P(6.0 * s, 22.7, -15.4), .9, .45)], 7, tip0=.8, tip1=.6))
        # 腹びれ・後ろの縁の柔らかいひれ
        out.append(T.limb('pelvic_' + sd, 'body', 'fn', [(P(2.8 * s, 19.6, 7.0), 1.9, .6), (P(4.8 * s, 18.8, 11.4), 1.7, .45), (P(6.0 * s, 18.4, 14.4), 1.0, .3)], 6, tip1=1.4))
        # 肩の後ろへ立つ小さな背びれ
        b = P(8.6 * s, top_y(8.6, 3.4) - .5, 3.4)
        out.append(T.limb('fin_' + sd, 'body', 'fn', [(b, .5, 2.2), (b + P(.4 * s, 1.8, 1.4), .4, 1.6), (b + P(.8 * s, 3.2, 2.9), .3, .9)], 6, tip1=1.2))
    # 敷き布・鞍・帯・手すりの輪・幟
    V = lambda x, z, d: P(x, top_y(x, z) + d, z)
    nx, nz = 9, 5
    X, Z = np.linspace(-7.6, 7.6, nx), np.linspace(-6.2, 5.8, nz)
    up = [V(x, z + (.7 * np.cos(i * np.pi) if j in (0, nz - 1) else 0) * (1 if j else -1), .75) for j, z in enumerate(Z) for i, x in enumerate(X)]
    out.append(T._slab('cloth', 'body', 'cl', up, [v - P(0, 1.4, 0) for v in up], nz, nx))
    out.append(T.saddle('saddle', 'body', 'le', SEAT_TOP, -.4, [(z * .86, w * .92, y * .9, d) for z, w, y, d in
                        ((-5.0, 1.5, 1.9, .4), (-4.2, 2.4, 2.3, .8), (-2.8, 3.6, .8, 1.1), (-.8, 4.5, 0, 1.2), (1.6, 4.9, .1, 1.2), (3.4, 5.0, 1.0, 1.1), (4.6, 4.4, 1.9, 1.1), (5.3, 3.8, 1.6, .9))], 1.6))
    for s in (-1, 1):
        sd = 'l' if s > 0 else 'r'
        for k, z in enumerate((-3.8, 3.4)):
            pts = [V(x * s, z + .10 * (x - 7), .2) for x in (6.4, 9.0, 11.4, 13.4)]
            out.append(T.limb('strap_%s%d' % (sd, k), 'body', 'le', [(p, .7, .35) for p in pts], 6, side=(0, 0, 1)))
            out.append(T.torus('ring_%s%d' % (sd, k), 'body', 'me', pts[2] + P(0, .4, 0), .95, .3, e1=(1, 0, 0), e2=(0, .2, 1), nu=8, nv=4))
        a = V(5.4 * s, 5.4, .8)
        out.append(T.limb('pole_' + sd, 'body', 'me', [(a - P(0, 1.2, 0), .5, .5), (a + P(.7 * s, 5.4, 1.4), .4, .4), (a + P(1.0 * s, 8.6, 2.2), .34, .34)], 6, tip1=.9))
        t = a + P(1.0 * s, 8.2, 2.1)
        w = [(t + P(0, -1.3, .1), 1.5), (t + P(.3 * s, -1.4, 4.0), 1.7), (t + P(-.3 * s, -2.0, 8.0), 1.6), (t + P(.5 * s, -2.3, 12.0), 1.3)]
        out.append(T.limb('pennon_' + sd, 'body', 'cl', [(p, r, .22) for p, r in w], 6, side=(0, 1, 0), tip1=2.6))
    return out


def wing_parts():
    out = span('wing', 'wing_#', [11.0, 13.0, 15.0, 18.0, 21.0, 24.0, 27.0, 29.0], [.94] + [1.0] * 6 + [.94])
    out += span('wingtip', 'wing_#2', [27.0, 30.0, 33.0, 36.0, 39.5, 43.0, 47.5], .96, tip=True)
    for s, sd in ((1, 'l'), (-1, 'r')):        # 後ろ縁のひれ（1 枚ずつ重なって波打つ）
        for i, x in enumerate((14.6, 18.0, 21.4, 24.8, 29.6, 33.2, 36.8, 40.4)):
            bn = 'wing_' + sd if i < 4 else 'wing_%s2' % sd
            le, te, th, y = plan(x)
            b = P(x * s, y, te - 1.2)
            out.append(T.limb('fringe_%s%d' % (sd, i), bn, 'fn', [(b, 1.9, .5), (b + P(.5 * s, -.25, 1.8), 1.7, .35)], 6, tip1=1.9))
    return out


def tail_parts():
    out = [T.limb('tail', 'tail', 'sk', [(P(0, 21.0, 6.6), 3.4, 2.4), (P(0, 21.0, 12.0), 2.4, 1.9), (P(0, 20.9, 18.6), 1.7, 1.4)], 9),
           T.limb('whip', 'tail', 'sk', [(P(0, 20.9, 17.4), 1.7, 1.4), (P(0, 20.8, 26.0), 1.15, 1.0), (P(0, 20.7, 36.0), .7, .65)], 7, tip1=9.0)]
    out.append(T.limb('dorsal', 'tail', 'fn', [(P(0, 21.8, 11.4), .55, 2.4), (P(0, 24.0, 13.8), .45, 1.7), (P(0, 25.6, 15.8), .3, .9)], 6, tip1=1.0))
    for i, z in enumerate((23.0, 26.4, 29.8)):
        out.append(T.limb('streamer_%d' % i, 'tail', 'fn', [(P(0, 21.2, z), .4, 1.1), (P(0, 22.6 - .2 * i, z + 1.6), .3, .8)], 5, tip1=1.4))
    return out


def build(v=None, stage=None):
    return T.hands(body_parts() + wing_parts() + tail_parts(), T.hand_file(NAME))


if __name__ == '__main__':
    T.main(globals(), NAME)
