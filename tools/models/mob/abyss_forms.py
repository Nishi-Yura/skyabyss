# -*- coding: utf-8 -*-
"""Shapes of the nine abyss foes, rebuilt 12/23 (three stages each). Bones, colours and glow stay those of the old *_gen.py;
each *_gen.py `build()` calls `build(<short name>, PIV, stage)` here. This is the starting point that is opened in Blockbench.

Front is -Z, _l is the -X side. Names that the painters look at (cran, shell, disc, trunk, fth*, rib* ...) are kept."""
import math

import numpy as np

import meshkit as K

UX, UY, UZ = (1, 0, 0), (0, 1, 0), (0, 0, 1)


def P(*a):
    return np.array(a, float)


def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def limb(name, bone, mat, pts, radii, n=7, up=UY, tip=False, phase=0.0, sq=1.0, smooth=0):
    """A bent tube whose section may be an oval: radii holds r or (along `up`, sideways). sq < 1 makes the section squarer."""
    pts = np.array(pts, float)
    R = np.array([(r, r) if np.isscalar(r) else r for r in radii], float)
    m = R.max()  # thin parts need few sides: a common foe has about 1,500 triangles to spend
    n = min(n, 4 if m < .56 else 5 if m < .85 else 6 if m < 1.45 else 8 if m < 2.4 else 10)
    if smooth:
        t = np.linspace(0, len(pts) - 1, (len(pts) - 1) * smooth + 1)
        q = []
        for u in t:
            i = min(int(u), len(pts) - 2)
            f = u - i
            p0, p1, p2, p3 = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, len(pts) - 1)]
            q.append(.5 * (2 * p1 + (p2 - p0) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f * f + (3 * p1 - p0 - 3 * p2 + p3) * f ** 3))
        R = np.stack([np.interp(t, range(len(pts)), R[:, j]) for j in (0, 1)], 1)
        pts = np.array(q)
    T = np.gradient(pts, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    rings = []
    for p, d, (ra, rb) in zip(pts, T, R):
        a = P(*up) - d * np.dot(up, d)
        a = unit(a if np.linalg.norm(a) > 1e-3 else np.cross(d, P(0.3, 0.2, 1)))
        b = np.cross(d, a)
        ring = []
        for j in range(n):
            th = phase + 2 * math.pi * j / n
            c, s = math.cos(th), math.sin(th)
            ring.append(p + a * math.copysign(abs(c) ** sq, c) * ra + b * math.copysign(abs(s) ** sq, s) * rb)
        rings.append(ring)
    return K.loft(name, bone, mat, rings[:-1] if tip else rings, tip1=pts[-1] if tip else None)


def body(name, bone, mat, axis, stations, n=10, phase=0.0, tip0=None, tip1=None):
    """Loft of hand-set sections across `axis` ('y' or 'z'). A station is (centre, half width, reach up/back, reach down/front, squareness)."""
    rings = []
    for c, w, u, d, sq in stations:
        ring = []
        for j in range(n):
            th = phase + 2 * math.pi * j / n
            co, si = math.cos(th), math.sin(th)
            x = math.copysign(abs(si) ** sq, si) * w
            h = math.copysign(abs(co) ** sq, co) * (u if co > 0 else d)
            ring.append(P(*c) + (P(x, h, 0) if axis == 'z' else P(x, 0, h)))
        rings.append(ring)
    return K.loft(name, bone, mat, rings, tip0=tip0, tip1=tip1)


def plate(name, bone, mat, outline, thick, bulge=0.0, mid=None):
    """A closed plate: outline points in order round the edge, both faces fanned from the middle, the front one pushed out."""
    O = np.array(outline, float)
    t = P(*thick)
    m = O.mean(0) if mid is None else P(*mid)
    n = len(O)
    V = [m - t / 2, *(O - t / 2), *(O + t / 2), m + t / 2 + unit(t) * bulge]
    F = []
    for j in range(n):
        k = (j + 1) % n
        F += [[0, 1 + k, 1 + j], [2 * n + 1, 1 + n + j, 1 + n + k], [1 + j, 1 + k, 1 + n + k, 1 + n + j]]
    return K.Part(name, bone, mat, V, F).orient()


def longbone(name, bone, a, b, r, mat='bn', n=5, bow=(0, 0, 0)):
    """A real long bone: swollen ends, thin shaft."""
    a, b = P(*a), P(*b)
    w = P(*bow)
    return limb(name, bone, mat, [a + (b - a) * t + w * math.sin(math.pi * t) for t in (0, .1, .3, .75, .92, 1)],
                [r * .8, r * 1.25, r * .72, r * .74, r * 1.3, r * .8], n)


def crystal(name, bone, base, d, ln, r, mat='cr', n=6, skew=0.35):
    """Six-sided salt crystal with a slanted tip, sunk into its base."""
    d = unit(d)
    side = unit(np.cross(d, P(0.2, 0.3, 1)))
    return limb(name, bone, mat, [base - d * r * 1.2, base + d * ln * .3, base + d * ln * .72, base + d * ln + side * r * skew],
                [r * .8, r, r * .82, 0], n, tip=True)


def ball(name, bone, mat, c, r, nu=8, nv=5, rot=None):
    m = max(r)
    if name.startswith(('eye', 'orb')) and m > .5:  # eyes that show must read as round
        return K.blob(name, bone, mat, c, r, 7, 4, rot=rot)
    nu, nv = (min(nu, 5), 3) if m < .7 else (min(nu, 6), min(nv, 3)) if m < 1.1 else (min(nu, 7), min(nv, 4)) if m < 1.7 else (nu, nv)
    return K.blob(name, bone, mat, c, r, nu, nv, rot=rot)


# ---------------------------------------------------------------------- bone flute
def bone_flute(V, st):
    o, h = [], V['head']
    c = h + P(0, .6, .6)
    g = lambda z, y, w, u, d, s=.85: (c + P(0, y, z), w, u, d, s)
    if st < 3:
        o.append(body('cran', 'head', 'bn', 'z', [g(-3.1, .3, 1.7, 1.1, .8), g(-2.5, .4, 2.7, 1.9, 1.5), g(-1.0, .5, 3.1, 2.6, 2.1), g(1.0, .5, 3.5, 2.7, 2.2),
                                                  g(2.8, .1, 3.0, 2.1, 1.7), g(4.0, -.4, 1.7, 1.1, .9)], 12))
    else:
        o.append(body('cran', 'head', 'bn', 'z', [g(-3.1, -.2, 1.7, .7, .8), g(-2.5, 0, 2.7, .6, 1.5), g(-1.0, .1, 3.1, 1.3, 2.1), g(1.0, .1, 3.5, .5, 2.2),
                                                  g(2.8, -.2, 3.0, 1.0, 1.7), g(4.0, -.6, 1.7, .7, .9)], 12))
        for i, (at, r, rot) in enumerate((((-1.8, 3.2, .2), (1.9, .7, 2.1), (10, 25, 24)), ((1.9, 3.7, 1.1), (1.5, .6, 1.9), (-12, -35, -26)),
                                          ((.1, 5.2, -.6), (1.1, .5, 1.3), (24, 10, 8)), ((-.6, 4.6, 3.0), (.8, .4, .9), (-20, 40, 12)))):
            o.append(ball('shard%d' % i, 'head', 'bn', c + P(*at), list(r), 7, 4, rot=K.rot_m(*rot)))
    # face: narrow muzzle, cheek arches, brow ridge that dips in the middle
    o.append(body('face', 'head', 'bn', 'z', [(h + P(0, -.6, -4.4), .95, .8, .7, .7), (h + P(0, -.5, -3.7), 1.35, 1.3, 1.0, .8), (h + P(0, -.3, -2.2), 1.9, 1.7, 1.3, .9),
                                              (h + P(0, 0, -.6), 2.3, 1.6, 1.5, 1)], 10))
    o.append(limb('brow', 'head', 'bn', [c + P(-3.1, -.1, -1.3), c + P(-1.9, 1.0, -3.0), c + P(0, .55, -3.6), c + P(1.9, 1.0, -3.0), c + P(3.1, -.1, -1.3)],
                  [.35, (.62, .8), (.5, .6), (.62, .8), .35], 6, smooth=1))
    for s in (-1, 1):
        o.append(limb('cheek%d' % (s > 0), 'head', 'bn', [h + P(s * 1.5, -1.1, -3.1), h + P(s * 3.1, -1.0, -1.9), h + P(s * 3.3, -.3, .4), h + P(s * 2.5, .4, 1.9)], [.45, .5, .42, .3], 5, smooth=1))
        er = (1.05, .95) if st == 1 else (1.3, 1.2)
        o.append(ball('sock%d' % (s > 0), 'head', 'dk', c + P(s * 1.55, -.45, -2.75), [er[0], er[1], .95], 8, 4))
        o.append(ball('eye%d' % (s > 0), 'head', 'gl', c + P(s * 1.5, -.5, -3.6), [.38, .38, .3], 6, 3))
        o.append(limb('nose%d' % (s > 0), 'head', 'dk', [h + P(s * .3, .3, -3.75), h + P(s * .55, -.55, -4.45)], [.2, .32], 4))
        for i in range(3):
            o.append(limb('utooth%d%d' % (s > 0, i), 'head', 'ca', [h + P(s * (.45 + .5 * i), -1.0, -4.1 + .55 * i), h + P(s * (.45 + .48 * i), -2.0 + .15 * i, -4.25 + .55 * i)], [.27, 0], 4, tip=True))
    if st >= 2:
        for s in (-1, 1):
            ln = 5.0 if s > 0 else 3.2
            b0 = c + P(s * 2.5, 1.5, .9)
            o.append(limb('horn%d' % (s > 0), 'head', 'ca', [b0, b0 + P(s * ln * .45, .35 * ln, .4), b0 + P(s * ln * .8, .3 * ln, -.8), b0 + P(s * ln * .85, .62 * ln, -2.2)], [1.0, .8, .5, 0], 6, tip=True, smooth=1))
    j = V['jaw']
    for s in (-1, 1):  # the jaw is two bars that meet under the flute
        o.append(limb('mand%d' % (s > 0), 'jaw', 'bn', [j + P(s * 2.1, 1.2, 1.7), j + P(s * 1.9, -.5, 1.1), j + P(s * 1.3, -.9, -1.0), j + P(s * .1, -1.0, -2.6)], [(.5, .7), (.7, .5), (.6, .45), (.6, .5)], 6, smooth=1))
        for i in range(2):
            o.append(limb('tooth%d' % (i + 2 * (s > 0)), 'jaw', 'ca', [j + P(s * (.7 + .45 * i), -.7, -1.9 + .7 * i), j + P(s * (.72 + .45 * i), .35, -2.05 + .7 * i)], [.25, 0], 4, tip=True))
    f0, f1 = j + P(.3, -.4, -.8), j + P(1.6, -3.2, -9.6)
    d = f1 - f0
    o.append(limb('flute', 'jaw', 'ca', [f0 + d * t + P(0, -.35 * math.sin(math.pi * t), 0) for t in (0, .12, .3, .55, .8, .93, 1.0)], [.6, .85, .62, .58, .68, 1.05, 1.25], 8))
    o.append(limb('bell', 'jaw', 'dk', [f1 - d * .03, f1 + d * .012], [.7, .85], 8))
    for i, t in enumerate((.3, .42, .54)):
        o.append(limb('band%d' % i, 'jaw', 'bn', [f0 + d * (t + .055) + P(0, -.3, 0), f0 + d * (t + .08) + P(0, -.3, 0)], [.74, .74], 8))
        o.append(ball('hole%d' % i, 'jaw', 'gl', f0 + d * t + P(0, .24, 0), [.3, .2, .3], 6, 3))
    t = V['tail']
    pts = [t + P(0, .2, .2), t + P(0, -.2, 2.6), t + P(0, -1.2, 4.6), t + P(0, -2.7, 6.2), t + P(0, -4.4, 7.0), t + P(0, -5.9, 6.6)]
    o.append(limb('spine', 'tail', 'ca', pts, [.6, .5, .42, .36, .3, .22], 5, smooth=1))
    for i in range(1, 5):
        k = 1.15 - .16 * i
        dn = unit(pts[i + 1] - pts[i - 1])
        up = unit(np.cross(dn, P(1, 0, 0))) * -1
        up = up if np.dot(up, P(0, .4, 1)) > 0 else -up
        o.append(limb('vert%d' % i, 'tail', 'bn', [pts[i] - dn * .55 * k, pts[i], pts[i] + dn * .55 * k], [.65 * k, .95 * k, .65 * k], 6))
        o.append(limb('proc%d' % i, 'tail', 'bn', [pts[i], pts[i] + up * 1.9 * k + dn * .7 * k], [(.45 * k, .3 * k), 0], 4, tip=True))
    e = pts[-1] + P(0, -.7, -.3)
    o.append(ball('orb', 'tail', 'gl', e, [.75, .85, .75], 6, 4))
    for i in range(3):  # claws that hold the ember
        a = 2 * math.pi * i / 3 + .5
        q = P(math.cos(a), 0, math.sin(a))
        o.append(limb('claw%d' % i, 'tail', 'bn', [pts[-1], e + q * 1.05, e + q * .5 + P(0, -1.3, 0)], [.28, .25, 0], 4, tip=True))
    return o


# ---------------------------------------------------------------------- bone picker
def bone_picker(V, st):
    o, b = [], V['body']
    g = lambda z, y, w, u, d, s=.9: (b + P(0, y, z), w, u, d, s)
    o.append(body('shell', 'body', 'bn', 'z', [g(-2.2, .2, 1.3, .5, .3), g(-1.5, .3, 2.1, .9, .5), g(0, .35, 2.7, 1.25, .5), g(1.6, .3, 2.5, 1.2, .5), g(2.8, .1, 1.6, .75, .4), g(3.5, -.1, .7, .35, .25)], 12))
    for i, (z, w, y) in enumerate(((-1.0, 2.55, 1.05), (.5, 2.95, 1.45), (2.0, 2.45, 1.25))):  # overlapping back plates, each with a raised rear lip
        o.append(limb('rim%d' % i, 'body', 'bn', [b + P(-w, -.05, z + .1), b + P(-w * .72, y * .72, z), b + P(0, y + .2, z - .15), b + P(w * .72, y * .72, z), b + P(w, -.05, z + .1)], [(.18, .3), (.22, .42), (.26, .5), (.22, .42), (.18, .3)], 5, smooth=1))
    for s in (-1, 1):
        for i, (z, ln) in enumerate(((-.7, 1.0), (.7, 1.3), (2.0, 1.0))):
            o.append(limb('hook%d%d' % (s > 0, i), 'body', 'ca', [b + P(s * 2.0, .3, z), b + P(s * 2.9, .1, z + .2), b + P(s * (2.7 + ln * .5), -.35, z + ln)], [.35, .28, 0], 4, tip=True))
    o.append(body('belly', 'body', 'ca', 'z', [g(-1.9, -.3, 1.0, .3, .3), g(-.6, -.35, 1.8, .4, .5), g(1.4, -.35, 1.7, .4, .5), g(2.6, -.25, .8, .3, .3)], 8))
    if st >= 3:
        o.append(ball('shard0', 'body', 'bn', b + P(-1.9, 2.4, .9), [1.0, .28, 1.2], 7, 4, rot=K.rot_m(18, 30, 24)))
        o.append(ball('shard1', 'body', 'bn', b + P(2.1, 2.9, -.3), [.8, .28, .9], 7, 4, rot=K.rot_m(-14, -20, -26)))
    n = 4 if st == 2 else 3
    c = b + P(0, 1.95, .8)
    for i in range(n):
        x = (-.5 + i / (n - 1)) * 1.7
        lift = .5 if i in (1, 2) and n == 4 or i == 1 and n == 3 else 0
        q0, q1 = c + P(x * .9 - .3, lift, -2.5 + .5 * (i % 2)), c + P(x * 1.7 + .2, .7 + lift, 2.9 - .6 * (i % 2))
        if st >= 3 and i == n - 1:
            m = (q0 + q1) / 2
            o.append(limb('bone%d' % i, 'body', 'ca', [q0, q0 + (m - q0) * .2, q0 + (m - q0) * .75, m + P(.1, .1, .2)], [.35, .5, .34, 0], 6, tip=True))
            o.append(limb('bonef', 'body', 'ca', [m + P(.4, 1.0, .5), m + P(.5, 1.2, 1.2), q1 + P(.6, 1.6, .1), q1 + P(.65, 1.7, .5)], [0.12, .34, .52, .3], 6))
        else:
            o.append(longbone('bone%d' % i, 'body', q0, q1, .42, 'ca'))
        for s in (-1, 1):  # two knuckles at the end
            q = q1 + (P(.6, 1.6, .1) if st >= 3 and i == n - 1 else 0)
            o.append(ball('knob%d%d' % (i, s > 0), 'body', 'ca', q + P(s * .3, .05, 0), [.4, .42, .45], 6, 4))
    for i, z in enumerate((-.75, 1.0)):
        o.append(limb('rope%d' % i, 'body', 'dk', [c + P(-1.9, -1.0, z), c + P(-1.35, .35, z), c + P(0, 1.0 + .1 * i, z), c + P(1.35, .35, z), c + P(1.9, -1.0, z)], [.2] * 5, 4, smooth=1))
    h = V['head']
    o.append(limb('neck', 'head', 'dk', [h + P(0, .5, 2.2), h + P(0, .2, 0)], [.75, .7], 7))
    o.append(body('skull', 'head', 'bn', 'z', [(h + P(0, -.35, -2.5), .45, .3, .25, .8), (h + P(0, -.2, -2.0), .75, .55, .4, .8), (h + P(0, .1, -1.0), 1.15, .9, .6, .85), (h + P(0, .25, -.1), 1.3, .95, .75, .9), (h + P(0, .2, .7), .9, .7, .6, 1)], 10))
    o.append(limb('crest', 'head', 'ca', [h + P(0, .2, -1.9), h + P(0, 1.1, -.6), h + P(0, 1.55, .8)], [(.2, .2), (.35, .25), 0], 4, tip=True))
    er = .42 if st == 1 else .55
    for s in (-1, 1):
        o.append(ball('sock%d' % (s > 0), 'head', 'dk', h + P(s * .75, .3, -1.35), [er, er, .42], 7, 4))
        o.append(ball('eye%d' % (s > 0), 'head', 'gl', h + P(s * .8, .3, -1.72), [.19, .19, .15], 5, 3))
        o.append(limb('browh%d' % (s > 0), 'head', 'bn', [h + P(s * .2, .7, -1.7), h + P(s * .95, .95, -1.4), h + P(s * 1.5, .55, -.6)], [.15, .24, .1], 4))
        o.append(limb('fang%d' % (s > 0), 'head', 'ca', [h + P(s * .75, -.3, -1.2), h + P(s * 1.15, -.75, -2.0), h + P(s * .75, -.95, -2.9), h + P(s * .15, -.85, -3.2)], [.32, .3, .2, 0], 5, tip=True))
    for nm in ('leg_l1', 'leg_l2', 'leg_r1', 'leg_r2'):
        if st >= 3 and nm == 'leg_r2':
            o.append(limb(nm + '_b', nm, 'ca', [V[nm] + P(-1.1, .8, 0), V[nm] + P(.3, .5, .1), V[nm] + P(.9, .3, .3)], [.5, .4, 0], 5, tip=True))
            continue
        l, s, f = V[nm], 1 if V[nm][0] > 0 else -1, -1 if nm.endswith('1') else 1
        kn = l + P(s * 2.0, 1.5, f * .9)
        o.append(limb(nm + '_b', nm, 'bn', [l + P(-s * 1.0, .5, 0), l + P(s * .2, .5, f * .1), l + P(s * 1.2, 1.2, f * .6), kn], [.45, .42, .36, .42], 6))
        o.append(limb(nm + '_s', nm, 'ca', [kn + P(-s * .15, .25, 0), kn + P(s * .35, -.8, f * .25), kn + P(s * .75, -2.0, f * .55), P(kn[0] + s * .9, .0, kn[2] + f * .9)], [.4, .36, .24, 0], 5, tip=True))
        o.append(limb(nm + '_h', nm, 'ca', [kn, kn + P(s * .5, .9, f * .3)], [.24, 0], 4, tip=True))
    return o


# ---------------------------------------------------------------------- charged moth
def charged_moth(V, st):
    o, b = [], V['body']
    g = lambda z, y, w, u, d, s=1: (b + P(0, y, z), w, u, d, s)
    o.append(body('thorax', 'body', 'tf', 'z', [g(-2.7, .6, .9, .8, .7), g(-1.9, .7, 1.5, 1.2, 1.1), g(-.6, .8, 1.75, 1.5, 1.3), g(.8, .6, 1.4, 1.2, 1.1), g(1.7, .3, .9, .8, .8)], 10))
    for i in range(7):  # ruff of long tufts behind the head
        a = -1.9 + i * 3.8 / 6
        d = P(math.sin(a), math.cos(a), 0)
        o.append(limb('collar%d' % i, 'body', 'cu', [b + P(0, .7, -2.5) + d * .7, b + P(0, .8, -1.9) + d * 1.65, b + P(0, .9, -.8) + d * 2.2], [(.25, .5), (.28, .55), 0], 5, up=tuple(d), tip=True))
    a = V['abd']
    if st < 3:
        pts = [a + P(0, .5, -1.2), a + P(0, .4, .4), a + P(0, .1, 2.0), a + P(0, -.3, 3.5), a + P(0, -.5, 4.7)]
    else:
        pts = [a + P(0, .5, -1.2), a + P(0, .4, .4), a + P(0, -.1, 1.8), a + P(0, -1.4, 2.9), a + P(0, -2.9, 3.3)]
    o.append(limb('abdom', 'abd', 'tf', pts, [1.0, 1.35, 1.25, .95, .5], 9, smooth=1))
    for i in range(1, 4):  # segment rings
        d = unit(pts[i + 1] - pts[i - 1])
        r = (1.0, 1.45, 1.35, 1.05)[i]
        o.append(limb('seg%d' % i, 'abd', 'cu', [pts[i] - d * .2, pts[i] + d * .05, pts[i] + d * .28], [r * .93, r, r * .9], 9))
    orb = pts[-1] + P(0, .1, 1.1) if st < 3 else a + P(0, 2.0, 5.6)
    o.append(ball('orb', 'abd', 'gl', orb, [1.0, 1.0, 1.0], 8, 5))
    for i in range(3):  # prongs around the charge
        t = 2 * math.pi * i / 3 + math.pi / 2
        q = P(math.cos(t), math.sin(t), 0)
        e = pts[-1]
        tip = [e + q * .2, e + q * 1.35 + P(0, 0, .7), e + q * 1.15 + P(0, 0, 2.1)] if st < 3 else [e + q * .2, e + q * .9 + P(0, -.5, .2), e + q * .7 + P(0, -1.3, .3)]
        o.append(limb('prong%d' % i, 'abd', 'cu', tip, [.3, .26, 0], 4, tip=True))
    h = V['head']
    o.append(body('skull', 'head', 'tf', 'z', [(h + P(0, -.1, -2.2), .5, .4, .4, 1), (h + P(0, .1, -1.6), 1.05, .8, .8, 1), (h + P(0, .2, -.7), 1.25, 1.0, .9, 1), (h + P(0, .2, .4), .9, .8, .8, 1)], 9))
    er = .72 if st < 3 else .85
    for s in (-1, 1):
        o.append(ball('eye%d' % (s > 0), 'head', 'gl' if st < 3 else 'dk', h + P(s * 1.0, .25, -1.25), [er * .75, er, er], 8, 5))
        o.append(limb('palp%d' % (s > 0), 'head', 'cu', [h + P(s * .3, -.3, -1.9), h + P(s * .5, -.6, -2.7), h + P(s * .35, -1.3, -3.0)], [.22, .24, 0], 4, tip=True))
        k = 1.0 if st == 1 else 1.35
        A = [h + P(s * .45, .8, -1.4), h + P(s * 1.3, 1.9 * k, -2.5), h + P(s * 2.6 * k, 2.6 * k, -2.9), h + P(s * 3.9 * k, 2.5 * k, -2.4)]
        o.append(limb('ant%d' % (s > 0), 'head', 'cu', A, [.24, .2, .15, 0], 4, tip=True, smooth=1))
        for i, t in enumerate((.35, .6, .82)):  # comb of the antenna: shorter toward the tip
            q = A[1] + (A[2] - A[1]) * (t * 2 - .7) if t < .7 else A[2] + (A[3] - A[2]) * .3
            ln = (1.4, 1.2, .8)[i] * k
            o.append(limb('comb%d%d' % (s > 0, i), 'head', 'cu', [q, q + P(s * .5, .35, -.9) * ln], [(.16, .24), 0], 4, tip=True))
            o.append(limb('combb%d%d' % (s > 0, i), 'head', 'cu', [q, q + P(s * .1, .55, .7) * ln], [(.16, .24), 0], 4, tip=True))
    for bone in ('wing_l', 'wing_r'):
        w = V[bone]
        s = -1 if w[0] < 0 else 1
        sd = '_l' if s < 0 else '_r'
        r = w + P(-s * .2, 0, 0)
        # fore wing: straight front edge, hooked tip, scalloped rear edge (x, z, lift)
        fore = [(0, -.6, 0), (2.4, -1.5, .7), (5.0, -1.5, 1.2), (7.6, -.5, 1.3), (9.2, 1.4, 1.0), (7.7, 1.6, 1.0), (7.0, 3.0, .8), (5.6, 2.3, .8), (4.4, 3.4, .5), (3.2, 2.3, .4), (1.6, 2.2, .1), (0, .8, 0)]
        hind = [(0, .2, -.2), (2.2, .9, -.1), (4.6, 2.2, -.1), (5.9, 4.2, -.4), (4.7, 4.3, -.4), (4.4, 6.0, -.7), (3.0, 5.0, -.5), (2.2, 7.0, -.9), (1.2, 4.4, -.4), (.2, 2.4, -.3)]
        if st == 2:
            hind = [(0, .2, -.2), (2.2, .9, -.1), (4.6, 2.2, -.1), (5.2, 3.6, -.3), (3.6, 3.3, -.3), (3.8, 5.0, -.6), (2.4, 3.7, -.4), (2.1, 5.6, -.8), (1.0, 3.6, -.3), (.2, 2.2, -.3)]
            fore[6] = (6.2, 1.5, .8)
        W = lambda pts, off=P(0, 0, 0): [r + P(s * x, y, z) + off for x, z, y in pts]
        if st >= 3:
            fore_in = [(0, -.6, 0), (2.4, -1.5, .7), (4.8, -1.5, 1.2), (4.2, -.1, 1.0), (5.0, 1.0, .9), (3.9, 1.7, .6), (3.2, 2.3, .4), (1.6, 2.2, .1), (0, .8, 0)]
            out = [(5.0, -1.5, 1.2), (7.6, -.5, 1.3), (9.2, 1.4, 1.0), (7.7, 1.6, 1.0), (7.0, 3.0, .8), (5.6, 2.3, .8), (5.2, 1.0, .9), (4.5, -.1, 1.0)]
            o.append(plate('fore' + sd, bone, 'wg', W(fore_in), (0, .34, 0), .12))
            o.append(plate('shard' + sd, bone, 'wg', W(out, P(s * 1.2, 1.7, .3)), (0, .34, 0), .12))
            hind = [(0, .2, -.2), (2.2, .9, -.1), (3.9, 1.9, -.1), (3.0, 2.9, -.3), (3.4, 4.0, -.5), (1.9, 3.4, -.4), (1.0, 4.6, -.6), (.2, 2.2, -.3)]
        else:
            o.append(plate('fore' + sd, bone, 'wg', W(fore), (0, .34, 0), .12))
        o.append(plate('hind' + sd, bone, 'wg', W(hind), (0, .3, 0), .1))
        # veins: the raised leading edge and two ribs
        rib = [(-.4, -.4, 0), (2.4, -1.35, .75), (5.0, -1.35, 1.25)] + ([] if st >= 3 else [(7.4, -.4, 1.35)])
        o.append(limb('vein' + sd, bone, 'cu', W(rib), [.36, .27, .2] + ([] if st >= 3 else [.1]), 4))
        o.append(limb('veinb' + sd, bone, 'cu', W([(.3, .1, .15), (2.6, .5, .72), (4.4 if st < 3 else 3.6, 1.4, .85)]), [.28, .22, .08], 4))
    return o


# ---------------------------------------------------------------------- lightning idol
def lightning_idol(V, st):
    Q = math.pi / 4
    o = []
    box = lambda nm, bone, mat, pts, rad, sq=.45, n=8, up=UZ, ph=math.pi / 8: limb(nm, bone, mat, pts, rad, n, up=up, phase=ph, sq=sq)
    for nm, s in (('leg_l', -1), ('leg_r', 1)):
        l = V[nm]
        o.append(box(nm + '_t', nm, 'tf', [l + P(s * .2, 1.4, 0), l + P(s * .5, -1.6, -.1), l + P(s * .7, -5.4, -.2)], [(2.0, 2.1), (2.4, 2.2), (1.8, 1.7)]))
        o.append(box(nm + '_s', nm, 'tf', [l + P(s * .7, -4.6, -.1), l + P(s * .8, -7.0, .2), l + P(s * .9, -9.8, 0)], [(1.8, 1.7), (2.2, 2.0), (2.6, 2.3)]))
        o.append(plate(nm + '_k', nm, 'cu', [l + P(s * .7 + x, y, -2.0) for x, y in ((0, -2.9), (1.5, -3.7), (1.3, -5.5), (0, -6.9), (-1.3, -5.5), (-1.5, -3.7))], (0, 0, -.8), .5))
        o.append(box(nm + '_base', nm, 'tf', [P(s * 2.9, 0, -.6), P(s * 2.9, 1.2, -.6), P(s * 2.9, 1.5, -.5), P(s * 2.9, 2.7, -.3)], [(3.7, 2.8), (3.7, 2.8), (3.1, 2.4), (2.8, 2.1)], .35))
        o.append(box(nm + '_ring', nm, 'cu', [P(s * 2.9, 2.5, -.2), P(s * 2.9, 3.4, -.1)], [(3.0, 2.45), (2.9, 2.35)], .4))
    b = V['body']
    o.append(box('trunk', 'body', 'tf', [b + P(0, -.8, 0), b + P(0, 1.6, 0), b + P(0, 4.6, 0), b + P(0, 8.2, -.1), b + P(0, 10.6, 0), b + P(0, 11.9, 0)],
                 [(2.6, 3.4), (2.5, 3.2), (2.9, 3.9), (3.5, 5.2), (3.3, 5.3), (2.2, 3.4)], .55, 10))
    o.append(box('belt', 'body', 'cu', [b + P(0, -.3, 0), b + P(0, .1, 0), b + P(0, 1.3, 0), b + P(0, 1.7, 0)], [(2.8, 3.6), (3.2, 4.0), (3.2, 4.0), (2.8, 3.6)], .5, 10))
    for nm, z in (('flapf', -1), ('flapb', 1)):  # long stone tabard, pointed at the bottom
        o.append(plate(nm, 'body', 'tf', [b + P(x, y, z * (2.8 + k)) for x, y, k in ((-1.7, .3, 0), (1.7, .3, 0), (2.1, -4.6, .6), (0, -7.4, .8), (-2.1, -4.6, .6))], (0, 0, z * .8), .4))
        o.append(plate(nm + 'c', 'body', 'cu', [b + P(x, y, z * (3.55 + k)) for x, y, k in ((-1.1, -3.2, 0), (1.1, -3.2, 0), (1.2, -4.4, .2), (0, -6.0, .35), (-1.2, -4.4, .2))], (0, 0, z * .5), .25))
    c = b + P(0, 7.2, -3.3)
    ring = lambda r, z: [c + P(math.cos(a) * r, math.sin(a) * r, z) for a in np.arange(12) * math.pi / 6]
    o.append(K.loft('discr', 'body', 'cu', [ring(2.6, .4), ring(3.1, -.2), ring(2.9, -.9), ring(2.2, -1.0)]))
    o.append(K.loft('disc', 'body', 'cu', [ring(2.3, 0), ring(2.3, -1.1)]))
    for s in (-1, 1):  # carved chest slabs
        o.append(plate('slab%d' % (s > 0), 'body', 'tf', [b + P(s * x, y, -2.9) for x, y in ((3.0, 10.4), (4.7, 9.4), (4.5, 7.2), (3.6, 5.4), (3.2, 6.6), (3.1, 8.6))], (0, 0, -1.0), .3))
    for i in range(3):  # collar bones of the back: stepped spine
        o.append(box('back%d' % i, 'body', 'tf', [b + P(0, 3.2 + 2.6 * i, 2.2), b + P(0, 5.2 + 2.6 * i, 2.8 + .2 * i), b + P(0, 5.7 + 2.6 * i, 2.2)], [(1.0, 1.4), (1.3, 1.8), (.7, 1.2)], .5))
    h = V['head']
    o.append(box('neck', 'head', 'tf', [h + P(0, -1.6, 0), h + P(0, .6, 0)], [(1.9, 2.0), (1.8, 1.9)]))
    if st < 3:
        o.append(box('skull', 'head', 'tf', [h + P(0, .1, -.3), h + P(0, 1.2, -.3), h + P(0, 3.4, -.1), h + P(0, 4.6, 0)], [(2.0, 1.7), (2.5, 2.3), (2.6, 2.6), (2.4, 2.5)], .5))
        t0 = P(0, 0, 0)
    else:
        o.append(box('skull', 'head', 'tf', [h + P(0, .1, -.3), h + P(0, 1.2, -.3), h + P(0, 3.2, -.1)], [(2.0, 1.7), (2.5, 2.3), (2.6, 2.6)], .5))
        t0 = P(-.7, 2.1, .3)
        o.append(box('skulltop', 'head', 'tf', [h + t0 + P(0, 3.5, 0), h + t0 + P(-.1, 4.8, .1)], [(2.4, 2.5), (2.3, 2.4)], .5))
    # stern stone face: brow bar, nose, square beard
    fy = 0 if st < 3 else -.4
    o.append(limb('browb', 'head', 'tf', [h + P(-2.3, 3.0 + fy, -1.9), h + P(-1.0, 3.0 + fy, -2.8), h + P(0, 2.6 + fy, -3.1), h + P(1.0, 3.0 + fy, -2.8), h + P(2.3, 3.0 + fy, -1.9)], [(.4, .4), (.5, .55), (.45, .5), (.5, .55), (.4, .4)], 5))
    o.append(limb('nose', 'head', 'tf', [h + P(0, 2.7 + fy, -2.6), h + P(0, 1.3, -3.2), h + P(0, 1.1, -2.4)], [(.4, .4), (.5, .6), (.3, .4)], 5))
    o.append(plate('beard', 'head', 'cu', [h + P(x, y, -2.5) for x, y in ((-1.4, .9), (1.4, .9), (1.2, -.8), (0, -2.4), (-1.2, -.8))], (0, 0, -.7), .35))
    er = .5 if st == 1 else .72
    for s in (-1, 1):
        o.append(ball('eye%d' % (s > 0), 'head', 'dk', h + P(s * 1.15, 2.05 + fy, -2.45), [er * 1.25, er * .85, .5], 7, 3))
        o.append(ball('eyel%d' % (s > 0), 'head', 'gl', h + P(s * 1.15, 2.05 + fy, -2.85), [.38, .26, .2], 6, 3))
    # pagoda cap: two copper eaves with turned-up corners, a coil on the rod
    top = h + t0 + P(0, 4.4, 0)
    def eave(nm, y, r, hgt, mat='cu'):
        low = [top + P(sx * r, y + (.55 if k % 2 == 0 else 0), sz * r * .95) for k, (sx, sz) in enumerate(((1, 1), (0, .86), (-1, 1), (-.86, 0), (-1, -1), (0, -.86), (1, -1), (.86, 0)))]
        up = [top + P(sx * r * .45, y + hgt, sz * r * .45) for sx, sz in ((1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1), (1, 0))]
        und = [p * P(1, 1, 1) + (top - p) * P(.35, 0, .35) + P(0, -.15, 0) for p in low]
        o.append(K.loft(nm, 'head', mat, [und, low, up]))
    eave('band', 0, 3.5, 1.7)
    o.append(box('cap', 'head', 'tf', [top + P(0, 1.0, 0), top + P(0, 2.5, 0)], [1.7, 1.4], .5))
    eave('band2', 2.2, 2.2, 1.3)
    r0 = top + P(0, 3.0, 0)
    if st < 3:
        o.append(limb('rod', 'head', 'cu', [r0, r0 + P(0, 5.4, 0)], [.5, .34], 6))
        tip = r0 + P(0, 6.3, 0)
        for i in range(3):
            o.append(limb('coil%d' % i, 'head', 'cu', [r0 + P(0, .8 + 1.2 * i, 0), r0 + P(0, 1.1 + 1.2 * i, 0), r0 + P(0, 1.4 + 1.2 * i, 0)], [.6, 1.0 - .15 * i, .6], 8))
    else:
        o.append(limb('rod', 'head', 'cu', [r0, r0 + P(.5, 2.6, 0)], [.5, .4], 6))
        o.append(limb('coil0', 'head', 'cu', [r0 + P(.1, .8, 0), r0 + P(.2, 1.1, 0), r0 + P(.25, 1.4, 0)], [.6, 1.0, .6], 8))
        o.append(limb('rodf', 'head', 'cu', [r0 + P(1.4, 4.0, 0), r0 + P(2.3, 6.6, 0)], [.42, .34], 6))
        tip = r0 + P(2.6, 7.5, 0)
    o.append(limb('rodtip', 'head', 'gl', [tip + P(0, -1.0, 0), tip, tip + P(0, 2.0, 0)], [.35, .95, 0], 6, tip=True))
    if st >= 2:
        for s in (-1, 1):
            p0 = r0 + P(0, 1.8, 0)
            p1 = p0 + P(s * 2.6, 3.4, 0)
            o.append(limb('prong%d' % (s > 0), 'head', 'cu', [p0, p0 + P(s * 1.7, .5, 0), p0 + P(s * 2.5, 1.8, 0), p1], [.4, .4, .36, .28], 5, up=UZ))
            o.append(limb('prongtip%d' % (s > 0), 'head', 'gl', [p1 + P(0, -.5, 0), p1 + P(0, .1, 0), p1 + P(0, 1.4, 0)], [.25, .6, 0], 6, tip=True))
    for nm in ('arm_l', 'arm_r'):
        a = V[nm]
        s = -1 if a[0] < 0 else 1
        el, wr = a + P(s * 2.3, -6.0, .3), a + P(s * 2.4, -11.6, -.6)
        o.append(box(nm + '_u', nm, 'tf', [a + P(-s * .6, .3, 0), a + P(s * 1.5, .2, 0), a + P(s * 2.1, -2.4, .1), el], [(1.5, 1.5), (2.0, 1.9), (1.9, 1.8), (1.4, 1.4)]))
        cut = st >= 3 and s > 0
        off = P(s * 1.5, -1.5, -1.0) if cut else P(0, 0, 0)
        o.append(box(nm + '_f', nm, 'tf', [el + off + (P(0, -.6, 0) if cut else P(0, .8, 0)), el + off + (wr - el) * .45, wr + off], [(1.3, 1.3), (1.9, 1.8), (1.5, 1.4)]))
        o.append(box(nm + '_br', nm, 'cu', [el + off + (wr - el) * t for t in (.28, .34, .78, .84)], [(1.8, 1.7), (2.2, 2.1), (2.0, 1.9), (1.6, 1.5)]))
        hd = wr + off
        o.append(box(nm + '_h', nm, 'tf', [hd + P(0, .3, 0), hd + P(0, -.8, -.1), hd + P(0, -2.2, -.2)], [(1.5, 1.1), (1.9, 1.4), (1.6, 1.2)], .5))
        for i in range(3):  # fingers of the stone fist
            z = -1.35 + i * 1.15
            o.append(limb('%s_d%d' % (nm, i), nm, 'tf', [hd + P(s * 1.0, -1.3, z), hd + P(s * 1.3, -2.6, z), hd + P(-s * .1, -3.1, z)], [(.55, .5), (.6, .52), (.45, .45)], 5, up=UZ))
        o.append(limb(nm + '_th', nm, 'tf', [hd + P(-s * .3, -.9, -1.4), hd + P(-s * .6, -2.0, -2.0), hd + P(-s * .3, -2.8, -1.7)], [.55, .5, .35], 5))
        # shoulder: a stacked copper roof, corner turned up at the outside
        for i, (y, r, k) in enumerate(((1.5, 3.0, 1.0), (3.2, 1.9, .7))):
            m = a + P(s * (1.7 + .1 * i), y, 0)
            low = [m + P(s * x * r, dy * k, z * r) for x, z, dy in ((1.35, 1, 1.1), (.1, .95, 0), (-.8, 1, .3), (-.75, 0, 0), (-.8, -1, .3), (.1, -.95, 0), (1.35, -1, 1.1), (1.15, 0, .5))]
            up = [m + P(s * x * r * .45, 1.7 * k, z * r * .45) for x, z in ((1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1), (1, 0))]
            und = [p + (m - p) * .3 + P(0, -.5, 0) for p in low]
            o.append(K.loft(nm + '_pd%d' % i, nm, 'cu', [und, low, up]))
    return o


# ---------------------------------------------------------------------- rib guard
def rib_guard(V, st):
    o, b = [], V['body']
    sp = [P(0, 10.6, 1.4), P(0, 13.0, 2.2), P(0, 16.4, 2.7), P(0, 19.8, 2.3), P(0, 23.0, 1.0)]
    # hip bone: two wings and a bridge
    o.append(body('pelvis', 'body', 'ca', 'y', [(b + P(0, -2.0, -.2), 1.0, .8, .8, .8), (b + P(0, -.8, 0), 2.4, 1.5, 1.4, .8), (b + P(0, .5, .3), 3.6, 1.8, 1.2, .9), (b + P(0, 1.5, .6), 2.9, 1.2, .6, 1)], 10))
    for s in (-1, 1):
        o.append(plate('ilium%d' % (s > 0), 'body', 'ca', [b + P(s * x, y, z) for x, y, z in ((1.4, -.6, .6), (3.2, -1.2, -.6), (4.3, .8, -1.0), (4.0, 2.4, .3), (2.2, 2.2, 1.4))], (s * .5, .2, -.6), .2))
    o.append(limb('spine', 'body', 'bn', sp, [.8, .75, .75, .75, .65], 6, smooth=1))
    for i, y in enumerate((12.4, 15.2, 18.0, 20.8)):
        z = np.interp(y, [p[1] for p in sp], [p[2] for p in sp])
        o.append(limb('vert%d' % i, 'body', 'ca', [P(0, y - .6, z), P(0, y, z), P(0, y + .6, z)], [.95, 1.2, .95], 5))
        o.append(limb('proc%d' % i, 'body', 'ca', [P(0, y + .2, z + .5), P(0, y - .2, z + 2.0), P(0, y - 1.0, z + 2.8)], [(.55, .35), (.45, .3), 0], 4, tip=True))
    n = 5 if st == 2 else 4
    for i in ([0, 3] if st >= 3 else range(n)):
        y = 21.6 - i * (2.7 if n == 4 else 2.25)
        w = (5.0, 6.1, 6.0, 5.0, 4.0)[i]
        for s in (-1, 1):
            pts = [P(s * .5, y + .2, 2.2), P(s * w * .62, y + .9, 2.7), P(s * w * .98, y + .1, .4), P(s * w * .9, y - 1.4, -2.4), P(s * w * .5, y - 2.4, -4.0), P(s * 1.3, y - 2.2 - .2 * i, -4.4)]
            if i == n - 1:
                pts = pts[:-1]
            o.append(limb('rib%d%s' % (i, 'lr'[s > 0]), 'body', 'bn', pts, [(.55, .45), (.8, .5), (.95, .5), (.85, .5), (.65, .45), (.5, .4)][:len(pts)], 5, tip=False, smooth=1))
    if st < 3:  # breast bone that closes the cage in front
        o.append(limb('sternum', 'body', 'ca', [P(0, 21.0, -3.9), P(0, 19.0, -4.7), P(0, 15.4, -5.0), P(0, 12.6, -4.4)], [(1.0, .4), (.8, .45), (.7, .45), 0], 6, up=UX, tip=True))
    o.append(ball('hollow', 'body', 'dk', P(0, 17.0, -.3), [2.7, 3.8, 1.9], 9, 6))
    for s in (-1, 1):  # collar bones and shoulder blades
        o.append(limb('collar%d' % (s > 0), 'body', 'ca', [P(0, 22.0, -3.0), P(s * 2.6, 23.0, -2.2), P(s * 5.2, 22.6, -.2)], [.45, .5, .65], 6, smooth=1))
        o.append(plate('blade%d' % (s > 0), 'body', 'ca', [P(s * x, y, z) for x, y, z in ((1.6, 21.9, 3.3), (4.9, 22.9, 1.9), (4.6, 20.4, 2.9), (2.7, 17.2, 3.8))], (s * .2, 0, .6), .3))
    h = V['head']
    c = h + P(0, 3.0, -.6)
    o.append(limb('neck', 'head', 'bn', [h + P(0, -1.2, 1.6), h + P(0, .6, 1.4), c + P(0, -.8, 1.0)], [.8, .8, .9], 6))
    g = lambda z, y, w, u, d, s=.9: (c + P(0, y, z), w, u, d, s)
    S = [g(-6.4, -1.5, .7, .5, .4), g(-5.6, -1.3, 1.05, .85, .5), g(-3.6, -.9, 1.25, 1.1, .7), g(-2.0, -.3, 2.1, 1.7, 1.1), g(-.4, .1, 2.6, 2.3, 1.5), g(1.4, .2, 2.5, 2.2, 1.5), g(2.8, 0, 1.5, 1.3, 1.0)]
    if st >= 3:
        S = [(p, w, min(u, 1.0), d, s) for p, w, u, d, s in S]
        o.append(ball('skulltop', 'head', 'bn', c + P(-.7, 2.9, .6), [2.3, 1.0, 2.4], 8, 4, rot=K.rot_m(12, 20, 16)))
    o.append(body('skull', 'head', 'bn', 'z', S, 10))
    er = .85 if st == 1 else 1.05
    for s in (-1, 1):
        o.append(ball('sock%d' % (s > 0), 'head', 'dk', c + P(s * 1.45, .15, -1.95), [er * .8, er, .85], 8, 4))
        o.append(ball('eye%d' % (s > 0), 'head', 'gl', c + P(s * 1.55, .1, -2.72), [.32, .34, .22], 6, 3))
        o.append(limb('nose%d' % (s > 0), 'head', 'dk', [c + P(s * .35, -.35, -5.0), c + P(s * .6, -.9, -6.1)], [.22, .3], 4))
        o.append(limb('zyg%d' % (s > 0), 'head', 'bn', [c + P(s * 1.0, -1.1, -3.4), c + P(s * 2.2, -1.0, -2.0), c + P(s * 2.7, -.6, 0)], [.4, .45, .35], 5))
        ln = 1 if st == 1 else 1.35
        o.append(limb('horn%d' % (s > 0), 'head', 'ca', [c + P(s * 1.5, 1.6 if st < 3 else .8, .6), c + P(s * 3.2 * ln, 2.6, 1.8), c + P(s * 4.2 * ln, 2.2, .2), c + P(s * 4.4 * ln, 1.5, -1.6 * ln)], [.8, .7, .5, 0], 6, tip=True, smooth=1))
        for i in range(3):
            o.append(limb('tooth%d%d' % (s > 0, i), 'head', 'ca', [c + P(s * (.55 + .2 * i), -1.4, -6.0 + .95 * i), c + P(s * (.55 + .2 * i), -2.6 + .25 * i, -6.1 + .95 * i)], [.27, 0], 4, tip=True))
    o.append(body('jaw', 'head', 'ca', 'z', [(c + P(0, -2.4, -5.6), .6, .3, .35, .8), (c + P(0, -2.5, -4.0), 1.0, .4, .5, .8), (c + P(0, -2.2, -1.6), 1.6, .6, .7, .9), (c + P(0, -1.3, .8), 1.9, .9, .8, 1)], 8))
    for nm in ('arm_l', 'arm_r'):
        a = V[nm]
        s = -1 if a[0] < 0 else 1
        el, wr = a + P(s * 1.7, -4.9, .7), a + P(s * 1.8, -9.0, -.6)
        o.append(ball(nm + '_sh', nm, 'ca', a + P(s * .8, .6, 0), [1.5, 1.4, 1.5], 8, 5))
        o.append(longbone(nm + '_u', nm, a + P(s * .4, .4, 0), el, .8))
        o.append(limb(nm + '_sp', nm, 'ca', [a + P(s * 1.0, 1.0, .2), a + P(s * 2.2, 2.3, .6), a + P(s * 2.6, 3.8, 1.4)], [.7, .5, 0], 5, tip=True))
        for k in (-.45, .45):
            o.append(limb(nm + '_f%d' % (k > 0), nm, 'bn', [el + P(0, .4, k), (el + wr) / 2 + P(0, 0, k * 1.5), wr + P(0, .1, k * .7)], [.5, .34, .5], 5))
        o.append(limb(nm + '_h', nm, 'ca', [wr + P(0, .5, 0), wr + P(0, -.6, -.1), wr + P(0, -1.6, -.2)], [(.7, .55), (1.0, .65), (.8, .55)], 6, up=UZ))
        for i in range(3):
            z = -.75 + .7 * i
            o.append(limb('%s_d%d' % (nm, i), nm, 'bn', [wr + P(0, -1.2, z), wr + P(s * .4, -2.4, z * 1.2 - .1), wr + P(-s * .1, -3.4, z * 1.2 - .4)], [.33, .3, 0], 4, tip=True))
        if s < 0:  # shield: a huge shoulder blade, thick rim, ridge across the face
            sc = a + P(-3.6, -6.0, -3.0)
            top = [(-2.6, 5.4), (-1.0, 6.4), (1.4, 6.0), (3.4, 6.9), (3.9, 3.4), (3.5, .2)]
            low = [(2.6, -3.2), (1.0, -6.4), (-.2, -7.0), (-1.4, -4.4), (-2.9, -1.0), (-3.6, 2.6)]
            pt = lambda L, off=P(0, 0, 0): [sc + P(x, y, .05 * x * x) + off for x, y in L]
            if st < 3:
                o.append(plate('shield', 'socket_off', 'ca', pt(top + low), (0, 0, -.9), .9, sc + P(.2, .4, 0)))
            else:
                o.append(plate('shield', 'socket_off', 'ca', pt(top + [(1.6, -.6), (.4, .4), (-1.4, -.3), (-3.3, .8), (-3.6, 2.6)]), (0, 0, -.9), .8))
                o.append(plate('shieldf', nm, 'ca', pt([(2.6, -1.6), (1.3, -1.4), (.2, -.6), (-1.5, -1.3), (-2.9, -.4), (-1.4, -4.4), (-.2, -7.0), (1.0, -6.4)], P(-.8, -1.2, -.7)), (0, 0, -.9), .8))
            o.append(limb('ridge', 'socket_off', 'bn', [sc + P(-3.0, 3.2, -.6), sc + P(-.6, 2.6, -1.9), sc + P(1.8, 3.6, -1.5), sc + P(4.6, 6.2, -.9)], [.35, .75, .6, 0], 6, tip=True, smooth=1))
            o.append(ball('boss', 'socket_off', 'bn', sc + P(-.4, 2.6, -1.9), [1.2, 1.2, .8], 8, 4))
            o.append(limb('grip', 'socket_off', 'bn', [wr + P(-.1, -.6, -.2), sc + P(1.0, -2.0, -.2)], [.5, .5], 5))
    for nm in ('leg_l', 'leg_r'):
        l = V[nm]
        s = -1 if l[0] < 0 else 1
        kn, an = l + P(s * .7, -5.4, -1.0), l + P(s * .9, -10.2, .9)
        o.append(longbone(nm + '_t', nm, l + P(s * .3, .9, 0), kn, .95))
        o.append(ball(nm + '_kn', nm, 'ca', kn + P(0, .2, -.75), [.8, .95, .5], 6, 4))
        o.append(longbone(nm + '_s', nm, kn + P(0, .4, .1), an, .75))
        o.append(limb(nm + '_fib', nm, 'bn', [kn + P(s * .6, -.3, .5), an + P(s * .5, .3, .4)], [.3, .26], 5))
        o.append(ball(nm + '_heel', nm, 'ca', an + P(0, -.7, .8), [.8, .9, 1.0], 6, 4))
        for i in range(3):
            x = (i - 1) * .8
            o.append(limb('%s_to%d' % (nm, i), nm, 'ca', [an + P(x * .5, -.4, .2), an + P(x * 1.0, -.8, -1.8), P(l[0] + s * .9 + x * 1.3, .1, an[2] - 3.6)], [.5, .45, 0], 5, tip=True))
    return o


# ---------------------------------------------------------------------- salt husk
def salt_husk(V, st):
    o, b = [], V['body']
    off = P(1.0, 1.1, -.4) if st >= 3 else P(0, 0, 0)
    g = lambda y, z, w, bk, fr, s=.8, x=0.: (b + P(x, y, z), w, bk, fr, s)
    o.append(body('pelvis', 'body', 'sa', 'y', [g(-1.8, .2, 1.8, 1.4, 1.4), g(-.6, .4, 3.3, 2.2, 2.0), g(1.2, .6, 3.4, 2.3, 2.0), g(2.6, .8, 2.6, 1.9, 1.7)], 10))
    lo = [g(.4, .7, 3.1, 2.1, 1.9), g(2.6, 1.0, 2.8, 2.2, 1.9), g(5.0, 1.4, 3.7, 2.7, 2.5)]
    hi = [g(5.0, 1.4, 3.7, 2.7, 2.5), g(7.4, 1.3, 4.9, 3.0, 2.9, .75), g(9.4, .7, 5.0, 2.7, 2.6, .75), g(10.6, .1, 3.0, 1.9, 1.7)]
    if st >= 3:
        o.append(body('trunk', 'body', 'sa', 'y', lo, 11))
        o.append(body('trunkup', 'body', 'sa', 'y', [(c + off, *r) for c, *r in hi], 11))
        o.append(ball('lshb', 'body', 'sa', b + P(-3.6, 8.4, .4), [2.4, 2.4, 2.2], 8, 5))
    else:
        o.append(body('trunk', 'body', 'sa', 'y', lo + hi[1:], 11))
    o.append(body('hump', 'body', 'sa', 'y', [(b + off + P(.3, 4.6, 3.2), 1.6, .9, 1.2, .9), (b + off + P(.3, 6.4, 3.0), 3.3, 2.4, 1.4, .8), (b + off + P(.1, 8.8, 2.4), 3.8, 2.5, 1.5, .8), (b + off + P(0, 10.8, 1.5), 2.3, 1.6, 1.2, .9)], 9))
    for i, (x, y, w) in enumerate(((-2.4, 8.4, 2.1), (2.5, 8.1, 2.2), (0, 4.6, 2.0))):  # crusts that sit on chest and belly like armour
        q = b + (off if y > 5 else 0) + P(x, y, -1.5 if y > 5 else -1.0)
        o.append(plate('crust%d' % i, 'body', 'sa', [q + P(dx * w, dy, -.4 + .35 * abs(dx)) for dx, dy in ((-.8, 1.4), (.3, 1.7), (1.0, .8), (.7, -1.0), (-.1, -1.6), (-.9, -.5))], (0, 0, -.9), .4))
    cl = [((-3.6, 9.4, 1.2), (-.9, 1.0, .3), 7.0, 1.5), ((-4.4, 8.6, 1.8), (-1, .45, .5), 4.2, 1.0), ((-2.2, 10.0, 2.0), (-.35, 1, .5), 4.6, 1.0),
          ((3.7, 9.2, 1.2), (.9, .9, .25), 5.0, 1.2), ((4.5, 8.2, 1.6), (1, .3, .4), 3.0, .8),
          ((.8, 9.4, 4.0), (.15, .8, 1), 5.6, 1.3), ((-1.4, 7.4, 4.6), (-.4, .5, 1), 4.0, 1.0), ((1.8, 6.4, 4.6), (.5, .35, 1), 3.2, .8), ((-.2, 5.2, 4.2), (0, .0, 1), 2.2, .6)]
    if st >= 2:
        cl += [((2.8, 10.0, 2.4), (.4, 1, .5), 4.2, .9), ((-2.9, 5.4, 3.4), (-.8, .1, 1), 3.0, .7)]
    for i, (at, d, ln, r) in enumerate(cl):
        o.append(crystal('cr%d' % i, 'body', b + P(*at) + (off if at[1] > 5.3 else 0), d, ln, r, skew=.45 * (-1) ** i))
    h = V['head']
    c = h + P(0, .2, -2.9) + off * .8
    o.append(limb('neck', 'head', 'sa', [h + P(0, -2.6, 1.4) + off * .8, h + P(0, -.8, -.4) + off * .8, c + P(0, -.4, 1.2)], [2.0, 1.7, 1.4], 8))
    k = [(c + P(0, -.9, -2.3), 1.1, 1.0, .8, .8), (c + P(0, -.4, -1.7), 1.75, 1.7, 1.2, .8), (c + P(0, .1, -.4), 2.2, 2.3, 1.6, .85), (c + P(0, .3, 1.2), 2.1, 2.1, 1.5, .9), (c + P(0, .2, 2.3), 1.2, 1.2, 1.0, 1)]
    if st >= 3:
        k = [(p, w, min(u, .9), d, s) for p, w, u, d, s in k]
        o.append(ball('skulltop', 'head', 'sa', c + P(-.5, 2.6, .5), [2.0, .9, 2.1], 8, 4, rot=K.rot_m(-12, 16, 18)))
    o.append(body('skull', 'head', 'sa', 'z', k, 10))
    o.append(body('jaw', 'head', 'sa', 'z', [(c + P(.15, -2.5, -2.3), .9, .4, .4, .8), (c + P(.1, -2.5, -1.4), 1.5, .5, .5, .8), (c + P(0, -1.9, .4), 1.7, .9, .6, .9)], 8))
    o.append(limb('maw', 'head', 'dk', [c + P(-1.1, -1.75, -1.7), c + P(0, -1.85, -2.35), c + P(1.1, -1.75, -1.7)], [(.35, .5), (.4, .5), (.35, .5)], 6))
    er = .62 if st == 1 else .82
    for s in (-1, 1):
        e = er * (1.2 if s > 0 else .9)
        dy = -.3 if s > 0 else 0
        o.append(ball('sock%d' % (s > 0), 'head', 'dk', c + P(s * .95, .1 + dy, -1.85), [e, e * .9, .65], 8, 4))
        o.append(ball('eye%d' % (s > 0), 'head', 'gl', c + P(s * .95, .1 + dy, -2.42), [.26, .26, .18], 6, 3))
        o.append(limb('browb%d' % (s > 0), 'head', 'sa', [c + P(s * .1, .75, -2.25), c + P(s * 1.2, 1.15 + dy, -1.9), c + P(s * 2.1, .5 + dy, -.6)], [.3, .42, .2], 5))
    o.append(crystal('hcr0', 'head', c + P(-1.1, 1.6 if st < 3 else 3.0, .8), (-.5, 1, .45), 3.4 if st == 1 else 4.6, .75))
    if st >= 2:
        o.append(crystal('hcr1', 'head', c + P(.9, 1.7 if st < 3 else 3.0, 1.2), (.35, 1, .7), 3.0, .6))
    for nm in ('arm_l', 'arm_r'):
        a = V[nm]
        s = -1 if a[0] < 0 else 1
        el, wr = a + P(s * 2.2, -7.6, .6), a + P(s * 2.4, -15.6, -1.8)
        o.append(limb(nm + '_u', nm, 'sa', [a + P(-s * 1.4, -.2, .4), a + P(s * .6, .3, .2), a + P(s * 1.5, -2.8, .4), el], [1.6, 2.3, 1.7, 1.15], 8))
        cut = st >= 3 and s > 0
        fo = P(1.2, -1.0, -1.0) if cut else P(0, 0, 0)
        if cut:
            m = el + (wr - el) * .42
            o.append(limb(nm + '_f', nm, 'sa', [el + P(0, .5, 0), el + (wr - el) * .2, m], [1.15, 1.45, .9], 8))
            o.append(limb(nm + '_ff', nm, 'sa', [m + fo, m + fo + (wr - m) * .35, wr + fo], [1.0, 1.55, .95], 8))
        else:
            o.append(limb(nm + '_f', nm, 'sa', [el + P(0, .5, 0), el + (wr - el) * .3, el + (wr - el) * .7, wr], [1.15, 1.75, 1.35, .9], 8))
        w = wr + fo
        q = el + (wr - el) * .32 + (fo if cut else 0)
        o.append(crystal(nm + '_cr', nm, q + P(s * 1.0, .4, .5), (s, .75, .5), 3.8, .85))
        o.append(crystal(nm + '_cr1', nm, q + P(s * 1.0, -1.2, .4), (s, .35, .3), 2.4, .6))
        o.append(limb(nm + '_h', nm, 'sa', [w + P(0, .6, 0), w + P(0, -.7, -.2), w + P(0, -1.9, -.5)], [(.95, .8), (1.5, .9), (1.3, .7)], 7, up=UX))
        for i, dx in enumerate((-1.0, -.3, .4, 1.05)):
            ln = (2.6, 3.4, 3.3, 2.5)[i]
            o.append(limb(nm + '_d%d' % i, nm, 'sa', [w + P(dx, -1.4, -.4), w + P(dx * 1.3, -1.6 - ln * .5, -.6), w + P(dx * 1.35, -1.6 - ln, -1.7)], [.42, .36, 0], 5, tip=True))
        o.append(limb(nm + '_th', nm, 'sa', [w + P(-s * .7, -.6, -.7), w + P(-s * 1.3, -1.6, -1.5), w + P(-s * 1.0, -2.6, -2.3)], [.42, .36, 0], 5, tip=True))
    for nm in ('leg_l', 'leg_r'):
        l = V[nm]
        s = -1 if l[0] < 0 else 1
        kn, an = l + P(s * .7, -5.2, -1.6), l + P(s * .9, -10.0, .8)
        o.append(limb(nm + '_t', nm, 'sa', [l + P(0, 1.4, .3), l + P(s * .5, -1.6, -.4), kn], [1.8, 2.0, 1.25], 8))
        o.append(limb(nm + '_s', nm, 'sa', [kn + P(0, .5, .1), kn + (an - kn) * .35 + P(0, 0, .4), an], [1.25, 1.5, .9], 8))
        o.append(plate(nm + '_kc', nm, 'sa', [kn + P(x, y, -.9) for x, y in ((-1.0, .9), (.2, 1.5), (1.1, .6), (.6, -1.2), (-.5, -1.4))], (0, 0, -.7), .35))
        o.append(body(nm + '_ft', nm, 'sa', 'z', [(P(an[0], .7, an[2] - 3.8), .8, .3, .7, .8), (P(an[0], .9, an[2] - 2.4), 1.35, .7, .9, .8), (P(an[0], 1.1, an[2] - .2), 1.2, 1.2, 1.1, .9), (P(an[0], .9, an[2] + 1.2), .8, .7, .9, 1)], 8))
        if st >= 2:
            o.append(crystal(nm + '_cr', nm, kn + P(s * .8, -.6, .6), (s, .6, .6), 2.6, .6))
    return o


# ---------------------------------------------------------------------- scorched bird
def scorched_bird(V, st):
    o, b = [], V['body']
    g = lambda z, y, w, u, d, s=1: (b + P(0, y, z), w, u, d, s)
    o.append(body('torso', 'body', 'ch', 'z', [g(-2.9, .9, 1.2, 1.1, 1.3), g(-1.7, .8, 2.0, 1.7, 1.9), g(0, .7, 2.2, 1.8, 1.9), g(1.8, .4, 1.7, 1.4, 1.4), g(3.2, .1, .9, .8, .7)], 10))
    o.append(body('breast', 'body', 'em', 'z', [g(-3.1, .3, .7, .9, .8), g(-2.2, 0, 1.5, 1.0, 1.4), g(-.6, -.4, 1.6, .7, 1.2), g(1.0, -.6, .9, .5, .7)], 9))
    for i, (x, y, z) in enumerate(((-.9, .1, -2.5), (.9, .1, -2.5), (0, -.5, -2.6), (-.7, -1.0, -1.4), (.7, -1.0, -1.4))):  # ragged breast feathers
        q = b + P(x, y, z)
        o.append(limb('bf%d' % i, 'body', 'em', [q + P(0, .5, .3), q + P(x * .15, -.4, -.35), q + P(x * .2, -1.4, .35)], [(.2, .5), (.24, .55), 0], 5, up=UZ, tip=True))
    h = V['head']
    o.append(limb('neck', 'body', 'ch', [b + P(0, 1.0, -1.4), b + P(0, 1.7, -2.4), h + P(0, .3, -.1)], [1.7, 1.45, 1.1], 8))
    c = h + P(0, .8, -1.0)
    o.append(limb('neckh', 'head', 'ch', [h + P(0, -.1, .9), c + P(0, -.1, .5)], [1.15, 1.2], 8))
    o.append(body('skull', 'head', 'ch', 'z', [(c + P(0, 0, -1.6), .6, .5, .5, 1), (c + P(0, .15, -.9), 1.15, .95, .9, 1), (c + P(0, .25, .2), 1.35, 1.15, 1.1, 1), (c + P(0, .1, 1.3), .9, .8, .9, 1)], 9))
    if st >= 3:
        o.append(body('beak', 'head', 'em', 'z', [(c + P(0, -.1, -2.7), .35, .3, .4, .8), (c + P(0, .05, -1.9), .55, .5, .45, .9), (c + P(0, .1, -1.0), .7, .6, .6, 1)], 6))
    else:
        o.append(limb('beak', 'head', 'em', [c + P(0, .1, -1.0), c + P(0, .15, -2.2), c + P(0, -.15, -3.1), c + P(0, -1.0, -3.6)], [(.62, .68), (.5, .5), (.38, .34), 0], 6, tip=True))
    o.append(limb('beakl', 'head', 'em', [c + P(0, -.4, -1.0), c + P(0, -.55, -2.0), c + P(0, -.6, -2.7)], [(.3, .55), (.24, .36), 0], 5, tip=True))
    er = .42 if st == 1 else .56
    for s in (-1, 1):
        o.append(ball('eye%d' % (s > 0), 'head', 'gl', c + P(s * 1.08, .35, -.75), [.26, er * .8, er], 6, 3))
        o.append(limb('browb%d' % (s > 0), 'head', 'ch', [c + P(s * .5, .7, -1.6), c + P(s * 1.15, .95, -.8), c + P(s * 1.3, 1.1, .6)], [.2, .28, 0], 4, tip=True))
    for i, (dx, l2) in enumerate(((-.5, 2.6), (0, 3.6), (.5, 2.6))):
        o.append(limb('crest%d' % i, 'head', 'ch', [c + P(dx, .8, 0), c + P(dx * 1.5, 1.0 + l2 * .5, .6), c + P(dx * 2.4, 1.0 + l2 * .85, 2.2)], [(.3, .32), (.26, .34), 0], 5, tip=True))
    for bone in ('wing_l', 'wing_r'):
        w = V[bone]
        s = -1 if w[0] < 0 else 1
        sd = '_l' if s < 0 else '_r'
        A = [w + P(-s * .7, -.3, .3), w + P(s * 1.4, .3, -.3), w + P(s * 3.8, .9, -.9), w + P(s * 6.0, .8, -.2), w + P(s * 7.6, .6, .9)]
        o.append(limb('arm' + sd, bone, 'ch', A, [(.9, 1.2), (.75, 1.2), (.65, 1.0), (.5, .75), (.3, .4)], 7, up=UY, smooth=1))
        n = 7
        for i in range(n):  # flight feathers: each lies a little under the next, long and separate at the hand
            t = i / (n - 1)
            base = w + P(s * (.9 + t * 6.2), .25 + .35 * math.sin(t * math.pi), .1 + t * .4)
            ln = 4.4 + 4.0 * t ** 1.3
            an = -.08 + 1.05 * t ** 1.2
            d = P(s * math.sin(an), -.10 - .05 * t, math.cos(an))
            lift = P(0, .10 * (i % 2), 0)
            if st >= 2 and i == 2:
                ln *= .55
            nm = 'fth%d%s' % (i, sd)
            wid = .95 - .18 * t
            pts = [base + lift, base + d * ln * .45 + lift, base + d * ln * .8 + lift, base + d * ln + P(0, .25 * t, 0) + lift]
            if st >= 3 and s < 0 and i >= n - 2:
                q = P(-1.0 - i * .15, 1.6 + (i - 5) * .8, -.4)
                pts = [pts[0] + d * ln * .3 + q, pts[1] + d * ln * .15 + q, pts[2] + q, pts[3] + q]
                nm = 'fth%d%s' % (i - 2, sd)
            elif st >= 3 and s < 0 and i in (3, 4):
                nm = 'fthx%d%s' % (i, sd)
            o.append(limb(nm, bone, 'ch', pts, [(.18, wid * .8), (.2, wid), (.16, wid * .75), 0], 5, tip=True))
        for i in range(5):  # short coverts over the roots
            t = i / 4
            base = w + P(s * (.7 + t * 5.6), .75 + .45 * math.sin(t * math.pi), -.5 + .1 * t)
            o.append(limb('cov%d%s' % (i, sd), bone, 'ch', [base, base + P(s * .25 * t, -.1, 1.4), base + P(s * .8 * t, -.4, 2.7 + .3 * t)], [(.2, .8), (.22, .85), 0], 5, tip=True))
    t = V['tail']
    for i in range(6):
        if st >= 2 and i == 4:
            continue
        k = i - 2.5
        a, ln = k * .24, 7.2 - abs(k) * 1.0 + (.8 if i in (0, 5) else 0)
        q = t + P(k * .22, .2 + .08 * (i % 2), .2)
        d = P(math.sin(a), -.08, math.cos(a))
        o.append(limb('tf%d' % i, 'tail', 'ch', [q, q + d * ln * .5, q + d * ln * .82, q + d * ln], [(.2, .5), (.18, .72), (.16, .62), 0], 5, tip=True))
    o.append(limb('rump', 'tail', 'ch', [t + P(0, .1, -.9), t + P(0, .2, .6), t + P(0, .1, 2.2)], [(.8, 1.0), (.6, 1.15), 0], 7, tip=True))
    for nm in ('leg_l', 'leg_r'):
        l = V[nm]
        s = -1 if l[0] < 0 else 1
        an = P(l[0] + s * .35, .55, l[2] - .3)
        o.append(limb(nm + '_t', nm, 'ch', [l + P(0, 1.1, .3), l + P(s * .1, -.1, .4), l + P(s * .2, -1.2, .3)], [.95, .85, .35], 6))
        o.append(limb(nm + '_s', nm, 'em', [l + P(s * .2, -.6, .4), an], [.34, .27], 5))
        for j, (dx, dz) in enumerate(((-.8, -1.5), (0, -1.9), (.8, -1.5), (0, 1.3))):
            o.append(limb(nm + '_c%d' % j, nm, 'em', [an + P(0, .1, 0), an + P(dx * .6, -.2, dz * .6), P(an[0] + dx, 0, an[2] + dz)], [.27, .23, 0], 4, tip=True))
    return o


# ---------------------------------------------------------------------- tide hands
def tide_hands(V, st):
    import thand_gen as G
    n = 18
    ang = [2 * math.pi * i / n for i in range(n)]
    wob = [1 + .10 * math.sin(3 * a + .4) + .06 * math.sin(5 * a) for a in ang]
    ring = lambda r, y, amp=0.: [P(math.cos(a) * r * w, y + amp * math.sin(4 * a + 1), math.sin(a) * r * w) for a, w in zip(ang, wob)]
    # water: low ragged edge, a raised swell, then it falls toward a dark hole
    o = [K.loft('pool', 'pool', 'wt', [ring(9.0, -3.0), ring(12.0, .1), ring(11.2, .75, .15), ring(9.4, 1.25, .3), ring(8.0, .95, .2)]),
         K.loft('pool_in', 'pool', 'dk', [ring(7.6, .6), ring(7.3, 1.1)])]
    for i in range(4):  # wave crests that curl round the hole
        a0 = 2 * math.pi * i / 4 + .5
        pts, rad = [], []
        for j in range(5):
            a, r = a0 + j * .26, 10.4 - j * .75
            pts.append(P(math.cos(a) * r, 1.0 + (.2, .8, 1.3, 1.5, 1.1)[j], math.sin(a) * r))
            rad.append(((.5, .7), (.9, .8), (1.1, .7), (.8, .5), 0)[j])
        o.append(limb('wave%d' % i, 'pool', 'wt', pts, rad, 6, tip=True))
    if st >= 2:
        for i, (x, z, r) in enumerate(((-10.0, 5.6, .9), (8.8, -6.2, 1.1), (3.0, 10.2, .7), (-7.4, -8.0, .8))):
            o.append(ball('bub%d' % i, 'pool', 'wt', P(x, 1.2 + r * .5, z), [r, r, r], 8, 5))
    for bone, cx, cz, h in G.ARMS:
        pv = V[bone]
        base = P(pv[0], .4, pv[2])
        inn = unit(P(-cx, 0, -cz))
        side = np.cross(P(0, 1, 0), inn)
        hh = h + (3 if st >= 2 else 0)
        el = base + P(0, hh * .55, 0) - inn * 5.0
        wr = el + P(0, hh * .38, 0) + inn * hh * .34
        cut = st >= 3 and bone == 'a2'
        if cut:
            o.append(limb(bone + '_arm', bone, 'sk', [base + P(0, -3.0, 0), base + P(0, .6, 0), base + P(0, 2.8, 0) - inn * .8, base + P(0, 4.4, 0) - inn * 1.0], [1.6, 1.5, 1.45, 1.1], 8))
            wr = wr + P(0, 3.0, 0)
            fwd = unit(P(0, 1, 0) + inn * .5)
        else:
            up = [base + P(0, -2.7, 0), base + P(0, .8, 0), base + (el - base) * .5, el]
            o.append(limb(bone + '_arm', bone, 'sk', up, [1.5, 1.45, 1.7, 1.15], 8, up=tuple(side), smooth=1))
            o.append(limb(bone + '_elb', bone, 'sk', [el + unit(el - base) * -.8, el - inn * .5, el - inn * 1.3 + P(0, .1, 0)], [1.1, 1.05, .35], 7))  # pointed elbow
            o.append(limb(bone + '_fore', bone, 'sk', [el - (wr - el) * .06, el + (wr - el) * .28, el + (wr - el) * .7, wr], [1.15, 1.6, 1.15, .85], 8, up=tuple(side)))
            for j in (0, 1):  # weed wound round the arm
                q = el + (wr - el) * (.5 + .2 * j)
                o.append(limb('%s_w%d' % (bone, j), bone, 'wb', [q + side * 1.3, q + inn * .4 + side * 1.4 - P(0, 1.4, 0), q + side * 1.0 - P(0, 3.4 - j, 0)], [(.5, .25), (.45, .22), 0], 4, tip=True))
            fwd = unit(wr - el)
        nrm = unit(np.cross(side, fwd))
        pc = wr + fwd * 1.5
        o.append(limb(bone + '_palm', bone, 'sk', [wr - fwd * .4, wr + fwd * .6, wr + fwd * 1.8, wr + fwd * 2.8], [(.8, .75), (1.4, .8), (1.85, .85), (1.7, .6)], 8, up=tuple(side)))
        nf = 4 - (1 if st >= 3 and bone == 'a4' else 0)
        ln = 4.0 + (1.3 if st >= 2 else 0)
        curl = inn * .8 - P(0, .9, 0)
        for i in range(nf):
            k = i - 1.5
            r0 = pc + side * k * .95 + fwd * 1.0
            d1 = unit(fwd + side * k * .24)
            l3 = ln * (.82, 1.0, .96, .78)[i]
            p1 = r0 + d1 * l3 * .42
            p2 = p1 + unit(d1 + curl * .6) * l3 * .32
            p3 = p2 + unit(d1 * .5 + curl) * l3 * .36
            o.append(limb('%s_f%d' % (bone, i), bone, 'sk', [r0 - fwd * .3, p1, p2, p3], [.52, .48, .4, 0], 5, tip=True))
        for i in range(nf - 1):  # webs between the fingers
            k = i - 1.0
            q = pc + side * k * .95 + fwd * 1.0
            o.append(limb('%s_wb%d' % (bone, i), bone, 'wb', [q, q + fwd * ln * .3], [(.6, .16), (.35, .1)], 4, up=tuple(side)))
        t0 = pc - side * 1.3 - fwd * .5
        o.append(limb(bone + '_th', bone, 'sk', [t0 + side * .5, t0 - side * 1.0 + fwd * .8, t0 - side * 1.4 + fwd * 2.0 + curl * .3, t0 - side * 1.0 + fwd * 2.9 + curl * 1.0], [.65, .55, .42, 0], 5, tip=True))
    return o


# ---------------------------------------------------------------------- white shell keeper
def white_shell_keeper(V, st):
    o, s0 = [], V['shell']
    base, top = s0 + P(0, 4.6, 3.4), s0 + P(0, 19.6, 4.4)
    off = P(-1.0, 3.0, .7)
    cut = st >= 3
    turns, n = 4.0, 40
    pts, rad = [], []
    for i in range(n + 1):  # one long whorl that climbs and shrinks: a real spiral shell, not a cone with a rope on it
        t = i / n
        k = (1 - t) ** 1.15
        a = -math.pi / 2 - t * turns * 2 * math.pi
        R = 3.9 * k
        c = base + (top - base) * (1 - (1 - t) ** 1.35)
        pts.append(c + P(math.cos(a) * R, 0, math.sin(a) * R))
        rad.append((3.9 * k + .25, 4.4 * k + .25))
    m = int(n * .46)
    ax = [base + P(0, -2.6, 0), base + (top - base) * .5, base + (top - base) * .8]
    if cut:
        o.append(limb('whorl', 'shell', 'sh', pts[:m], rad[:m], 8))
        o.append(limb('apex', 'shell', 'sh', [p + off for p in pts[m + 2:]], rad[m + 2:], 7))
        o.append(limb('core', 'shell', 'sh', [ax[0], base + (top - base) * .42], [3.0, 1.6], 8))
    else:
        o.append(limb('whorl', 'shell', 'sh', pts, rad, 8))
        o.append(limb('core', 'shell', 'sh', ax, [3.0, 2.0, .8], 8))
    # knobs along the shoulder of the whorl; spikes from stage 2
    for i, j in enumerate(range(3, int(n * (.44 if cut else .62)), 3)):
        p, (ra, rb) = pts[j], rad[j]
        d = unit((p - P(base[0], p[1], base[2])) * P(1, 0, 1) + P(0, 1.6, 0))
        k = 1 - j / n
        q = p + d * min(ra, rb) * .82
        o.append(limb('spike%d' % i, 'shell', 'sh', [q - d * .5, q + d * (2.6 if st >= 2 else 1.0) * k], [1.2 * k, 0 if st >= 2 else .45 * k], 5, tip=st >= 2))
    lc = s0 + P(0, 2.7, -1.2)
    a = np.linspace(-.35, math.pi + .35, 9)
    lipo = [lc + P(math.cos(t) * 5.6, math.sin(t) * 4.6 - .6, -.8 * math.sin(t)) for t in a]
    o.append(limb('lip', 'shell', 'sh', lipo, [(.7, .8), (.95, 1.1), (1.1, 1.3), (1.2, 1.5), (1.25, 1.6), (1.2, 1.5), (1.1, 1.3), (.95, 1.1), (.7, .8)], 6, up=UZ))
    o.append(ball('mouth', 'shell', 'dk', lc + P(0, .6, .2), [4.9, 3.9, 1.2], 12, 5))
    b = V['body']
    o.append(body('foot', 'body', 'ro', 'z', [(b + P(0, .3, -6.4), 1.4, .7, .8, .8), (b + P(0, .7, -5.2), 2.4, 1.3, 1.3, .85), (b + P(0, 1.2, -3.0), 3.1, 1.9, 1.7, .9), (b + P(0, 1.6, -.2), 3.3, 2.0, 1.9, 1), (b + P(0, 1.6, 1.8), 2.6, 1.6, 1.6, 1)], 10))
    h = b + P(0, 3.0, -5.6)
    o.append(body('head', 'body', 'ro', 'z', [(h + P(0, -.8, -2.6), .8, .6, .5, .8), (h + P(0, -.3, -1.7), 1.7, 1.2, .9, .85), (h + P(0, 0, 0), 2.2, 1.6, 1.3, .9), (h + P(0, -.3, 2.2), 2.0, 1.4, 1.4, 1)], 9))
    for i in range(2):  # ridged head shield
        o.append(limb('ridge_h%d' % i, 'body', 'ro', [h + P(-2.0, .1, -.6 + 1.4 * i), h + P(-1.1, 1.35, -.9 + 1.4 * i), h + P(0, 1.75, -1.1 + 1.4 * i), h + P(1.1, 1.35, -.9 + 1.4 * i), h + P(2.0, .1, -.6 + 1.4 * i)], [.15, .3, .36, .3, .15], 4))
    sl = 3.0 + (1.8 if st >= 2 else 0)
    for s in (-1, 1):
        e = h + P(s * 1.7, 1.2 + sl, -1.2)
        o.append(limb('stalk%d' % (s > 0), 'body', 'ro', [h + P(s * .8, .7, -.8), h + P(s * 1.3, 1.0 + sl * .45, -.9), e], [.55, .4, .45], 6))
        o.append(ball('eye%d' % (s > 0), 'body', 'gl', e + P(0, .55, -.1), [.72, .85, .72], 8, 5))
        o.append(limb('lid%d' % (s > 0), 'body', 'ro', [e + P(-s * .1, .1, .75), e + P(0, 1.2, .55), e + P(0, 1.55, -.45)], [(.25, .5), (.25, .6), (.12, .35)], 5))
        for j in range(2):  # feelers by the mouth
            o.append(limb('feel%d%d' % (s > 0, j), 'body', 'ro', [h + P(s * (.4 + .4 * j), -.7, -2.2), h + P(s * (.7 + .9 * j), -1.1, -3.5), h + P(s * (.5 + 1.3 * j), -2.0, -4.4)], [.26, .2, 0], 4, tip=True))
        for j in range(3):  # walking legs
            z = b[2] - 3.6 + 1.7 * j
            o.append(limb('wleg%d%d' % (s > 0, j), 'body', 'ro', [P(s * 2.2, 3.4, z), P(s * 4.6, 4.0, z - .5 + .5 * j), P(s * 5.9, 2.4, z - .9 + .9 * j), P(s * 6.5, .0, z - 1.2 + 1.2 * j)], [.6, .5, .42, 0], 5, tip=True))
    g = 1.35 if st >= 2 else 1.1
    for bone in ('claw_l', 'claw_r'):
        c = V[bone]
        s = -1 if c[0] < 0 else 1
        G = g * (1.15 if s > 0 else 1.0)  # the right claw is the big one
        el, wr = c + P(s * 2.2, .9, -2.4), c + P(s * 1.9, .8, -5.2)
        o.append(limb(bone + '_arm', bone, 'ro', [c + P(-s * .8, .3, 1.2), c + P(s * 1.0, .8, -.9), el, wr], [.95, 1.15, .8, .95], 7))
        hd = wr + P(0, 0, -.2)
        F = lambda x, y, z: hd + P(s * x * G, y * G, -z * G)
        o.append(limb(bone + '_hand', bone, 'sh', [F(0, 0, -.6), F(.2, .1, .8), F(.3, .2, 2.4), F(.1, .1, 3.6)], [(.9 * G, .8 * G), (1.8 * G, 1.4 * G), (2.0 * G, 1.5 * G), (1.4 * G, 1.0 * G)], 8, up=UX))
        for j in range(3):  # bumps along the outer edge
            o.append(limb('%s_b%d' % (bone, j), bone, 'sh', [F(1.5, .5, .6 + 1.1 * j), F(2.5, 1.0, .5 + 1.1 * j)], [.45 * G, 0], 5, tip=True))
        fix = [F(1.0, 0, 3.0), F(1.6, 0, 4.8), F(1.3, 0, 6.4), F(.2, 0, 7.6)]
        mov = [F(-.6, .1, 3.0), F(-1.3, .3, 4.4), F(-1.2, .3, 5.8), F(-.3, .2, 7.0)]
        r3 = [.95 * G, .8 * G, .55 * G, 0]
        o.append(limb('%s_f1' % bone, bone, 'sh', fix, r3, 6, up=UX, tip=True))
        if cut and s > 0:
            q = P(-.8, 1.8, -1.0)
            o.append(limb('%s_f0' % bone, bone, 'sh', mov[:2], [.8 * G, .55 * G], 6, up=UX))
            o.append(limb('%s_ff' % bone, bone, 'sh', [p + q for p in mov[1:]], [.55 * G, .5 * G, 0], 6, up=UX, tip=True))
        else:
            o.append(limb('%s_f0' % bone, bone, 'sh', mov, [r * .85 for r in r3], 6, up=UX, tip=True))
        for j in range(2):
            o.append(limb('%s_t%d' % (bone, j), bone, 'sh', [F(1.1, 0, 4.6 + 1.1 * j), F(.3, .1, 4.7 + 1.1 * j)], [.35 * G, 0], 4, tip=True))
    return o


def build(name, V, st):
    return globals()[name]({k: np.array(v, float) for k, v in V.items()}, int(st or 1))
