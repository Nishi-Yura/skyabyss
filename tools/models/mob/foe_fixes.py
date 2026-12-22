# -*- coding: utf-8 -*-
"""Replacement parts for foes that looked wrong in the check of 12/23. `foe_bench.py pack` puts them in the project that is
opened in Blockbench; what comes back from there is what the game gets.

fix(name, parts) -> parts. Coordinates are those of the foe (front -Z)."""
import math

import numpy as np

import meshkit as K
from abyss_forms import P, UX, UY, UZ, ball, body, crystal, limb, plate, unit


def close_side(p):
    """A cloth shell whose side wall was written twice on one edge and never on the other: drop the copy, wall up the open edge."""
    seen, F = set(), []
    for f in p.F:
        i = f.index(min(f))
        k = tuple(f[i:] + f[:i])
        if k not in seen:
            seen.add(k)
            F.append(list(f))
    nxt = {}
    E = {(f[i], f[(i + 1) % len(f)]) for f in F for i in range(len(f))}
    for a, b in E:
        if (b, a) not in E:
            nxt[b] = a
    while nxt:
        a, L = next(iter(nxt)), []
        while a in nxt:
            L.append(a)
            a = nxt.pop(a)
        V = np.asarray(p.V)
        n = len(L)
        s = min(range(n), key=lambda i: np.linalg.norm(V[L[i]] - V[L[i - 1]]))  # start at the short (thickness) edge
        L = L[s:] + L[:s]
        for i in range(n // 2 - 1):
            F.append([L[i], L[i + 1], L[n - 2 - i], L[n - 1 - i]])
    return K.Part(p.name, p.bone, p.mat, p.V, F)


def spikes(p, bone, mat, spots, ln, r, back=.5, tag='grow'):
    """Growths on the upper side of a part at the given (x, z): they stand on the surface and lean back."""
    V = np.asarray(p.V, float)
    T = V[np.array(p.tris())]
    out = []
    for i, (x, z, k) in enumerate(spots):
        best = None
        for t in T:  # height of the surface under (x, z)
            a, b, c = t
            d = (b[2] - c[2]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[2] - c[2])
            if abs(d) < 1e-9:
                continue
            u = ((b[2] - c[2]) * (x - c[0]) + (c[0] - b[0]) * (z - c[2])) / d
            v = ((c[2] - a[2]) * (x - c[0]) + (a[0] - c[0]) * (z - c[2])) / d
            if u >= 0 and v >= 0 and u + v <= 1:
                y = u * a[1] + v * b[1] + (1 - u - v) * c[1]
                best = y if best is None else max(best, y)
        if best is None:
            raise SystemExit('no surface at %s of %s' % ((x, z), p.name))
        q = P(x, best, z)
        d = unit(P(x * .12, 1, back))
        out.append(limb('%s%d' % (tag, i), bone, mat, [q - d * r * k, q + d * ln * k * .45, q + d * ln * k * .8 + P(0, 0, back * ln * k * .22), q + d * ln * k + P(0, 0, back * ln * k * .55)],
                        [r * k, r * k * .8, r * k * .42, 0], 5, tip=True))
    return out


def ember_keeper(B):
    # the face is a hollow inside the hood: a cloth rim stands in front of the dark
    del B['hole'], B['eye0'], B['eye1']
    c = P(0, 24.7, -4.0)
    pts = [c + P(math.sin(a) * 2.45, math.cos(a) * 3.0 - .1, -.75 + .55 * abs(math.sin(a)) - .5 * math.cos(a)) for a in np.linspace(math.pi, 3 * math.pi, 13)]
    B['rimh'] = limb('rimh', 'head', 'rb', pts, [(.62, .75)] * 13, 6, up=UZ)
    B['hole'] = K.blob('hole', 'head', 'dk', c + P(0, -.05, .1), [2.4, 2.9, .75], 9, 4)
    for s in (-1, 1):
        B['eye%d' % (s > 0)] = limb('eye%d' % (s > 0), 'head', 'eo', [c + P(s * .45, .15, -.55), c + P(s * .95, .4, -.72), c + P(s * 1.5, .75, -.45)], [.16, .27, .1], 4)


def ember_mole(B):
    # digging hands: broad shovels that lie on the ground, five claws in a fan
    for s, d in ((-1, 'r'), (1, 'l')):
        if np.mean(np.asarray(B['palm_l'].V)[:, 0]) < 0:
            d = 'l' if s < 0 else 'r'
        bone = B['palm_' + d].bone
        B['palm_' + d] = body('palm_' + d, bone, 'pk', 'z', [(P(s * 4.4, 1.5, -9.3), 2.2, .42, .5, .8), (P(s * 4.6, 1.6, -8.2), 2.75, .8, .8, .75), (P(s * 4.5, 1.9, -6.4), 2.3, 1.05, 1.0, .8), (P(s * 4.1, 2.2, -4.6), 1.3, .9, .9, .9)], 9)
        for i in range(4):
            del B['claw_%s%d' % (d, i)]
        for i in range(5):
            k = i - 2.0
            b = P(s * 4.45 + k * .92, 1.55, -8.7 - .35 * (2 - abs(k)))
            ln = (2.6, 3.5, 3.9, 3.5, 2.6)[i]
            B['claw_%s%d' % (d, i)] = limb('claw_%s%d' % (d, i), bone, 'bn', [b, b + P(k * .22, .25, -ln * .5), b + P(k * .42, -1.0, -ln)], [(.42, .55), (.36, .5), 0], 5, tip=True)


def storm_ram(B):
    bone = 'head'
    B['skull'] = body('skull', bone, 'fc', 'z', [(P(0, 21.6, -21.8), 1.5, 1.0, 1.0, .7), (P(0, 22.2, -20.6), 2.2, 1.6, 1.6, .7), (P(0, 23.8, -18.6), 2.3, 1.9, 2.1, .7), (P(0, 25.6, -16.4), 2.9, 2.3, 2.7, .75), (P(0, 27.0, -14.4), 4.0, 2.6, 3.1, .8), (P(0, 28.0, -11.0), 4.1, 2.9, 3.4, .9)], 10)
    B['muzzle'] = body('muzzle', bone, 'cd', 'z', [(P(0, 21.5, -22.3), 1.5, .8, .9, .7), (P(0, 21.8, -21.6), 2.35, 1.5, 1.6, .7), (P(0, 22.5, -20.0), 2.5, 1.6, 1.9, .7), (P(0, 23.2, -18.9), 2.1, 1.4, 1.8, .8)], 9)
    B['jawr'] = body('jawr', bone, 'fc', 'z', [(P(0, 19.9, -21.0), 1.2, .5, .5, .8), (P(0, 20.4, -19.4), 1.8, .9, .7, .8), (P(0, 22.6, -15.6), 2.2, 1.2, .9, .9), (P(0, 24.4, -12.4), 2.4, 1.4, 1.2, 1)], 8)
    for s in (-1, 1):
        B['nost%d' % (s > 0)] = limb('nost%d' % (s > 0), bone, 'hf', [P(s * .55, 21.7, -22.15), P(s * 1.1, 22.4, -22.35), P(s * 1.75, 22.4, -21.6)], [.24, .36, .2], 5)
        B['eye%d' % (s > 0)] = K.blob('eye%d' % (s > 0), bone, 'gl', P(s * 3.35, 27.0, -15.7), [.85, .75, 1.05], 7, 4)
        B['brow%d' % (s > 0)] = limb('brow%d' % (s > 0), bone, 'cd', [P(s * 1.3, 28.0, -17.2), P(s * 3.0, 28.5, -16.4), P(s * 4.3, 28.0, -14.2)], [.35, (.55, .7), .3], 5)
        B['cheekw%d' % (s > 0)] = limb('cheekw%d' % (s > 0), bone, 'wl', [P(s * 3.3, 26.4, -12.4), P(s * 4.0, 24.4, -13.0), P(s * 3.2, 21.8, -13.4)], [1.7, 1.5, 0], 6, tip=True)
    B['bridge'] = limb('bridge', bone, 'cd', [P(0, 28.7, -16.6), P(0, 26.9, -18.3), P(0, 24.6, -20.2)], [(.35, .9), (.4, .75), (.3, .55)], 6)
    for i, (x, y, z, r) in enumerate(((0, 30.6, -13.6, 2.5), (-1.7, 30.0, -14.8, 1.6), (1.6, 29.9, -15.0, 1.5), (0, 29.4, -16.2, 1.25))):
        B['forelock%d' % i] = K.blob('forelock%d' % i, bone, 'wl', P(x, y, z), [r, r * .9, r], 7, 4)


def shade_strider(B):
    for leg in ('fl', 'fr', 'bl', 'br'):
        kc = B['kcap_' + leg]
        kn = np.asarray(kc.V).mean(0)
        s, f = np.sign(kn[0]), np.sign(kn[2])
        out = unit(P(s, 0, f * .85))
        # a thin silver sickle over the knee, the same moon as the face
        a = np.radians([-62, -30, 8, 46, 84, 112])
        pts = [kn + out * math.cos(t) * 2.15 + P(0, 1, 0) * math.sin(t) * 2.35 for t in a]
        B['kcap_' + leg] = limb('kcap_' + leg, kc.bone, 'sv', pts, [(.12, .2), (.45, .75), (.62, 1.05), (.55, .95), (.35, .6), 0], 6, up=tuple(np.cross(out, UY)), tip=True)
        th, sh = B['thigh_' + leg], B['shin_' + leg]
        B['knee_' + leg] = K.blob('knee_' + leg, sh.bone, 'gs', kn, [1.45, 1.6, 1.45], 7, 4)
        q = np.asarray(sh.V)
        a0, a1 = q[6:12].mean(0), q[12:18].mean(0)
        c = lambda y: a0 + (a1 - a0) * (y - a0[1]) / (a1[1] - a0[1])
        r = lambda y: .75 - .42 * (a0[1] - y) / (a0[1] - a1[1]) + .22
        for i, y in enumerate((25.4, 22.6)):
            nm = 'sring_' + leg + ('' if i == 0 else 'b')
            B[nm] = limb(nm, sh.bone, 'sv', [c(y + .5), c(y), c(y - .5)], [r(y) + .05, r(y) + .32, r(y) + .02], 6)


def bone_sentinel(B):
    p = B['shield']
    x0 = 8.6 if np.asarray(p.V)[:, 0].mean() > 0 else -8.6
    s = np.sign(x0)
    X = lambda z, y: P(x0 - s * (.055 * z * z + .004 * (y - 11) ** 2), y, z)
    out = [(-3.3, 19.3), (-1.2, 17.9), (.4, 20.6), (2.2, 18.6), (4.4, 20.0), (5.2, 14.6), (4.7, 9.0), (3.6, 4.2), (1.4, .7), (-.6, 2.6), (-2.6, 5.6), (-4.4, 10.4), (-4.8, 15.4)]
    B['shield'] = plate('shield', p.bone, 'bn', [X(z, y) for z, y in out], (s * 1.1, 0, 0), .55, X(.2, 11) + P(s * .5, 0, 0))
    rim = [X(z * .93, 11 + (y - 11) * .94) + P(s * .75, 0, 0) for z, y in out[5:]]
    B['shield_rim'] = limb('shield_rim', p.bone, 'bn', rim, [.35] + [.55] * (len(rim) - 2) + [.35], 5, up=(s, 0, 0))
    for i, (y, a, b) in enumerate(((6.0, -2.2, 3.7), (10.6, -3.9, 4.5), (15.2, -4.2, 4.6))):  # ribs across the plate
        m = (a + b) / 2
        B['shield_rib%d' % i] = limb('shield_rib%d' % i, p.bone, 'bn', [X(a, y + .4) + P(s * .6, 0, 0), X(m, y - .2) + P(s * 1.35, 0, 0), X(b, y + .6) + P(s * .6, 0, 0)], [.3, (.62, .7), .3], 5)
    B['shield_eye'] = K.blob('shield_eye', p.bone, 'mr', X(.2, 12.8) + P(s * 1.1, 0, 0), [.6, 1.0, 1.0], 8, 4)
    B['shield_eyer'] = limb('shield_eyer', p.bone, 'bn', [X(.2, 12.8) + P(s * 1.0, math.cos(a) * 1.35, math.sin(a) * 1.35) for a in np.linspace(0, 2 * math.pi, 9)], [.38] * 9, 5, up=(s, 0, 0))


def lamp_eater(B):
    # gums: the lips grow out of the ball instead of lying on it
    b = B['ball'].bone
    U = [P(-4.7, 5.0, -4.2), P(-3.9, 7.0, -4.75), P(-2.1, 8.3, -4.9), P(0, 8.7, -5.0), P(2.1, 8.3, -4.9), P(3.9, 7.0, -4.75), P(4.7, 5.0, -4.2)]
    B['gum_u'] = limb('gum_u', b, 'sh', U, [(.7, .6), (.9, 1.0), (1.0, 1.25), (1.05, 1.35), (1.0, 1.25), (.9, 1.0), (.7, .6)], 6, up=UZ)
    jb = B['chin'].bone
    D = [P(-4.0, 4.0, -4.0), P(-3.2, 3.0, -4.7), P(-1.8, 2.5, -4.9), P(0, 2.3, -5.0), P(1.8, 2.5, -4.9), P(3.2, 3.0, -4.7), P(4.0, 4.0, -4.0)]
    B['gum_d'] = limb('gum_d', jb, 'sh', D, [(.6, .55), (.8, .8), (.85, .95), (.9, 1.0), (.85, .95), (.8, .8), (.6, .55)], 6, up=UZ)
    for s in (-1, 1):  # heavy lids over the pale eyes, a cheek fold at each corner of the mouth
        e = np.asarray(B['eye%d' % (s > 0)].V).mean(0)
        B['lid%d' % (s > 0)] = limb('lid%d' % (s > 0), b, 'sh', [e + P(-s * .9, .1, -.1), e + P(0, .62, -.3), e + P(s * 1.0, .45, .15)], [.2, (.34, .5), .2], 5)
        B['cheek%d' % (s > 0)] = limb('cheek%d' % (s > 0), b, 'sh', [P(s * 4.4, 6.6, -3.4), P(s * 5.1, 4.9, -3.3), P(s * 4.5, 3.4, -2.8)], [.5, 1.0, .5], 6)


def lamp_moth(B):
    for sd in ('l', 'r'):
        p = B['hind_' + sd]
        s = np.sign(np.asarray(p.V)[:, 0].mean())
        # hind wing with a tail, as one plate (its old cross sections folded over each other)
        o = [(.9, .8), (2.8, .9), (4.6, 1.3), (5.9, 2.3), (6.9, 4.4), (7.0, 6.6), (6.4, 8.6), (6.5, 10.6), (7.0, 12.6), (6.6, 13.9), (5.7, 12.9), (5.2, 10.9), (4.8, 9.2), (3.9, 8.0), (3.0, 6.6), (1.9, 5.0), (.9, 2.9)]
        B['hind_' + sd] = plate('hind_' + sd, p.bone, 'wg', [P(s * x, 8.85 + x * .11, z) for x, z in o], (0, .36, 0), .1, P(s * 3.8, 9.28, 4.4))


def pilgrim_plume(B):
    p = B['hand_bone']
    pts = [P(-14.0, 65.6, 1.0), P(-13.9, 63.4, .4), P(-18.4, 59.7, -.2), P(-22.6, 55.4, 1.3), P(-27.0, 49.6, 1.4), P(-31.4, 44.4, 1.6), P(-36.2, 39.6, 2.6), P(-41.0, 36.0, 3.0)]
    B['hand_bone'] = limb('hand_bone', p.bone, 'gd', pts, [1.5, 1.45, 1.3, 1.35, 1.2, 1.25, 1.1, .25], 8)


def waning_blade(B):
    V = np.asarray(B['upper_r'].V, float)
    V[[0, 1, 2, 3, 4, 5, 18], 0] -= 1.9  # the root of the arm sits deeper in the shoulder
    B['upper_r'].V = V


def ash_lizard(B):
    for k, p in list(B.items()):
        if k.endswith('_l') and k.count('_') == 2:  # fore_l_l: the top ring of the shin cut through the ring below it
            V = np.asarray(p.V, float)
            top = np.isclose(V[:, 1], 10.4)
            V[top, 1] += 1.1
            p.V = V


def king_ash_c0(B):
    for k in list(B):
        if k.startswith('robe_'):
            B[k] = close_side(B[k])


def soot_child(B):
    # flakes of soot scale: the ball was one smooth dark lump
    c = np.asarray(B['ball'].V).mean(0)
    r = np.ptp(np.asarray(B['ball'].V), axis=0) / 2
    n = 0
    for row, (el, m) in enumerate(((.55, 5), (.05, 6))):
        for i in range(m):
            a = math.radians(35 + (i + .5 * row) * 290 / (m - .5)) - math.pi / 2 + math.pi * .5
            d = P(math.sin(a) * math.cos(el), math.sin(el), -math.cos(a) * math.cos(el))
            if d[2] < -.35:
                continue
            q = c + d * r
            side = unit(np.cross(UY, d))
            dn = unit(np.cross(d, side))
            w = .62 - .06 * row
            B['flake%d' % n] = plate('flake%d' % n, B['ball'].bone, 'st', [q + side * x * w - dn * y * w + d * o for x, y, o in ((-.8, 1.0, -.12), (.8, 1.0, -.12), (1.0, 0, .05), (.35, -1.0, .24), (-.3, -1.15, .3), (-.95, -.1, .05))], d * .16, .06)
            n += 1


def grown(kind):
    def f(B):
        for p in kind(B):
            B[p.name] = p
    return f


def _striker(B, k=1.0):
    return spikes(B['hump'], B['hump'].bone, 'ir', [(-2.6, 3.4, 1.0), (.2, 4.2, 1.3), (2.8, 3.2, .9)], 4.2 * k, .95, .9) + \
        spikes(B['pauld'], B['pauld'].bone, 'ir', [(6.0, -1.4, 1.1), (7.6, 0, .8), (5.6, 1.2, .8)], 3.0 * k, .75, .2, 'growb')


def _crawler(B, k=1.0):
    return spikes(B['cara'], 'body', 'bn', [(0, -2.6, .8), (0, -.6, 1.1), (0, 1.8, 1.0), (-2.6, .4, .7), (2.6, .4, .7)], 2.8 * k, .6, .9) + \
        spikes(B['abd0'], 'tail', 'bn', [(0, 5.0, .9), (0, 6.8, .7)], 2.4 * k, .5, .9, 'growb')


def _trail(B, k=1.0):
    return spikes(B['torso'], 'body', 'cl', [(-1.1, -1.0, .8), (1.1, -1.0, .8), (-1.2, 2.0, 1.0), (1.2, 2.0, 1.0), (0, 5.4, 1.0)], 2.6 * k, .45, .8)


def _hare(B, k=1.0):
    return spikes(B['moon'], 'shell', 'ag', [(0, -2.0, .7), (0, -.2, .9), (0, 1.8, 1.0), (0, 3.6, .9)], 2.2 * k, .5, .45)


def _wing(B, k=1.0):
    o = spikes(B['torso'], 'body', 'sv', [(0, -3.0, .9), (0, -.6, 1.2), (0, 1.8, 1.0)], 3.4 * k, .55, 1.0)
    for s, d in ((-1, 'l'), (1, 'r')):  # a second claw on each wing, splinters that trail from the tail
        o.append(limb('growc_' + d, 'wing_' + d, 'sv', [P(s * 13.6, 27.0, -2.0), P(s * 14.4, 28.6, -3.6 * k), P(s * 13.4, 28.4, -6.0 * k)], [.7, .5, 0], 5, tip=True))
        o.append(limb('growt_' + d, 'tail', 'sv', [P(s * 2.4, 21.6, 8.0), P(s * 4.6, 21.0, 13.0), P(s * 6.6 * k, 20.2, 17.5 * k)], [.5, .4, 0], 4, tip=True))
    return o


def _bird(B, k=1.0):  # longer crest, two streamers from the tail
    o = []
    for i, (x, l) in enumerate(((-.9, 4.6), (0, 6.2), (.9, 4.6))):
        o.append(limb('grow%d' % i, 'head', 'cl', [P(x, 11.0, -5.2), P(x * 1.6, 12.8, -3.4), P(x * 2.4, 13.9 * (.97 + .03 * k), -5.2 + l * k)], [.45, (.22, .6), 0], 5, tip=True))
    for s in (-1, 1):
        o.append(limb('growt%d' % (s > 0), 'tail', 'gl', [P(s * .9, 8.6, 5.4), P(s * 2.4, 8.2, 10.0), P(s * 3.0, 7.0, 14.0 * k), P(s * 4.6, 7.8, 18.0 * k)], [.4, (.2, .7), (.18, .55), 0], 5, tip=True))
    return o


def _creeper(B, k=1.0):  # the stone it carries has grown a crown of shards
    return spikes(B['boulder'], 'rock', 'rk', [(-3.4, 1.0, 1.0), (3.3, 2.4, 1.15), (.4, 4.6, 1.3), (-2.4, 4.0, .9), (3.0, -2.2, .8), (-2.8, -2.4, .8)], 4.4 * k, 1.05, .25)


def _net(B, k=1.0):  # bones of the catch stand out of the coil on its back
    o = []
    for i, (x, l) in enumerate(((-3.6, 5.0), (-1.4, 7.2), (1.4, 6.4), (3.6, 4.6))):
        o.append(limb('grow%d' % i, 'net', 'pb', [P(x, 20.6, 2.6), P(x * 1.2, 20.8 + l * .5 * k, 4.6), P(x * 1.35, 20.8 + l * k, 4.2 - .3 * l)], [.62, .5, 0], 5, tip=True))
    return o


def _soot(B, k=1.0):
    o = []
    for s in (-1, 1):
        o.append(limb('grow%d' % (s > 0), 'head', 'bn', [P(s * 1.6, 4.0, -.2), P(s * 2.7, 4.7, -.3), P(s * 3.0 * k, 5.9 * k, -.9)], [.42, .32, 0], 5, tip=True))
    return o


FIX = {k: v for k, v in globals().items() if callable(v) and k in ('ember_keeper', 'ember_mole', 'storm_ram', 'shade_strider', 'bone_sentinel', 'lamp_eater', 'lamp_moth', 'pilgrim_plume', 'waning_blade', 'ash_lizard', 'king_ash_c0', 'soot_child')}
for _n, _k in (('ash_striker', _striker), ('dust_crawler', _crawler), ('ash_trail', _trail), ('shell_hare', _hare), ('rift_wing', _wing)):
    FIX[_n + '_s1'] = grown(_k)
    FIX[_n + '_s2'] = grown(lambda B, _k=_k: _k(B, 1.35))
FIX['mist_bird_s1'], FIX['mist_bird_s2'] = grown(_bird), grown(lambda B: _bird(B, 1.25))
FIX['net_caster_s1'], FIX['net_caster_s2'] = grown(_net), grown(lambda B: _net(B, 1.3))
FIX['cliff_creeper_s1'] = grown(_creeper)
FIX['soot_child_s1'] = lambda B: (soot_child(B), grown(_soot)(B))
FIX['soot_child_s2'] = lambda B: (soot_child(B), grown(lambda b: _soot(b, 1.2))(B))


def fix(n, parts):
    if n not in FIX:
        return parts
    B = {p.name: p.copy() for p in parts}
    FIX[n](B)
    return list(B.values())
