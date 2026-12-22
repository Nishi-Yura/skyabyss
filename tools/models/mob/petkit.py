# -*- coding: utf-8 -*-
"""ペット（乗り物）の形と絵の道具（12/23）。meshkit・skinkit の上に載せる。

形:
  Body(rows)               胴を輪の並び (z, 半幅, 背の高さ, 腹の高さ[, 中心の高さ[, 角ばり]]) で持つ。part で胴、
                           drape で体の面に沿う厚みのある布・板、strap で腹帯、pt で面の上の点
  limb                     脚・首など: 点ごとに横と前後の太さが違う筒（筋の張り・関節の細りを出す）
  saddle                   鞍（前後が反り上がり、左右へ落ちる座面）
  torus・lantern・tassel・bell・stirrup   馬具の小物
絵 (Coat): 面の中の滑らかな明るさを段に丸める。段の境目だけを毛先・羽・鱗の形に刻む（面に散らした点は使わない）。
"""
from __future__ import annotations

import math

import numpy as np
from scipy.interpolate import PchipInterpolator

import meshkit as K
import skinkit as S


def P(*a):
    return np.array(a, float)


def _sup(c, e):
    return np.sign(c) * np.abs(c) ** (2.0 / e)


# ====================================================================== 形
class Body:
    def __init__(self, rows):
        R = []
        for r in rows:
            z, w, yt, yb = r[:4]
            yc = r[4] if len(r) > 4 and r[4] is not None else (yt + yb) / 2
            R.append((z, w, yt, yb, yc, r[5] if len(r) > 5 else 2.0))
        self.R = np.array(sorted(R), float)
        self.f = [PchipInterpolator(self.R[:, 0], self.R[:, i], extrapolate=True) for i in range(1, 6)]

    def at(self, z):
        z = np.clip(z, self.R[0, 0], self.R[-1, 0])
        return [float(f(z)) for f in self.f]

    def pt(self, z, deg, lift=0.0):
        """z と断面の角度（0 = +x、90 = 背、270 = 腹）の点。lift だけ外へ。"""
        w, yt, yb, yc, e = self.at(z)
        a = math.radians(deg)
        c, s = math.cos(a), math.sin(a)
        h = (yt - yc) if s >= 0 else (yc - yb)
        return P((w + lift) * _sup(c, e), yc + (h + lift) * _sup(s, e), z)

    def part(self, name, bone, mat, n=14, zs=None, tip=(1.0, 1.0)):
        zs = self.R[:, 0] if zs is None else zs
        rings = [[self.pt(z, 360.0 * j / n + 90) for j in range(n)] for z in zs]
        c0, c1 = np.mean(rings[0], 0), np.mean(rings[-1], 0)
        return K.loft(name, bone, mat, rings, tip0=c0 - P(0, 0, tip[0]), tip1=c1 + P(0, 0, tip[1]))

    def drape(self, name, bone, mat, z0, z1, d0, d1, lift=0.3, t=0.7, nz=3, nd=6, shape=None, deep=0.8):
        """体の面に沿う板。d0→d1（度）× z0→z1。shape(u, v) → (dz, d度, 持ち上げ) で縁の形を変える（u, v は 0..1）。"""
        out, inn = [], []
        for i in range(nz + 1):
            for j in range(nd + 1):
                u, v = i / nz, j / nd
                dz, dd, dl = shape(u, v) if shape else (0, 0, 0)
                z, a = z0 + (z1 - z0) * u + dz, d0 + (d1 - d0) * v + dd
                out.append(self.pt(z, a, lift + t + dl))
                inn.append(self.pt(z, a, lift - deep + dl))
        return _slab(name, bone, mat, out, inn, nz + 1, nd + 1)

    def strap(self, name, bone, mat, z, d0=60.0, d1=-240.0, w=0.8, lift=0.05, t=0.45, nd=14, lean=0.0):
        """腹の下を回る帯。lean で下ほど前後へずらす。"""
        return self.drape(name, bone, mat, z - w, z + w, d0, d1, lift, t, 1, nd, (lambda u, v: (lean * math.sin(math.pi * v), 0, 0)) if lean else None, 0.6)


def _slab(name, bone, mat, out, inn, ni, nj):
    n = ni * nj
    F = []
    for i in range(ni - 1):
        for j in range(nj - 1):
            a, b, c, d = i * nj + j, i * nj + j + 1, (i + 1) * nj + j + 1, (i + 1) * nj + j
            F.append([a, b, c, d])
            F.append([n + d, n + c, n + b, n + a])
    ring = [j for j in range(nj)] + [i * nj + nj - 1 for i in range(1, ni)] + [(ni - 1) * nj + j for j in range(nj - 2, -1, -1)] + [i * nj for i in range(ni - 2, 0, -1)]
    for k in range(len(ring)):
        a, b = ring[k], ring[(k + 1) % len(ring)]
        F.append([b, a, n + a, n + b])
    return K.Part(name, bone, mat, list(out) + list(inn), F).orient()


def limb(name, bone, mat, rows, n=9, side=(1, 0, 0), tip0=None, tip1=None, phase=0.0):
    """rows: (中心の点, 横の半径, 前後の半径)。side = 横の向き。"""
    Q = np.array([r[0] for r in rows], float)
    T = np.zeros_like(Q)
    T[1:-1] = Q[2:] - Q[:-2]
    T[0], T[-1] = Q[1] - Q[0], Q[-1] - Q[-2]
    T /= np.linalg.norm(T, axis=1)[:, None]
    side = np.asarray(side, float)
    rings = []
    for q, t, r in zip(Q, T, rows):
        s = side - t * (side @ t)
        s /= np.linalg.norm(s)
        f = np.cross(t, s)
        rings.append([q + s * math.cos(a) * r[1] + f * math.sin(a) * r[2] for a in (phase + 2 * math.pi * j / n for j in range(n))])
    t0 = Q[0] - T[0] * tip0 if tip0 is not None else None
    t1 = Q[-1] + T[-1] * tip1 if tip1 is not None else None
    return K.loft(name, bone, mat, rings, tip0=t0, tip1=t1)


def saddle(name, bone, mat, top, z, prof=None, thick=1.5, n=14):
    """鞍の座面。prof: (z のずれ, 半幅, 上面のずれ, 左右への落ち)。座の低い所の上面 = top。"""
    prof = prof or ((-5.0, 1.7, 2.0, 0.4), (-4.2, 2.6, 2.4, 0.9), (-2.8, 3.8, 0.9, 1.5), (-0.8, 4.6, 0.0, 1.9), (1.6, 5.0, 0.1, 1.9),
                    (3.4, 5.2, 1.3, 1.7), (4.6, 4.8, 2.6, 1.5), (5.3, 4.2, 2.3, 1.3))
    rings = []
    for dz, w, dy, drop in prof:
        r = []
        for j in range(n):
            a = 2 * math.pi * j / n + math.pi / 2
            c, s = math.cos(a), math.sin(a)
            r.append(P(w * _sup(c, 2.6), top + dy - drop * c * c - thick / 2 + thick / 2 * _sup(s, 3.0), z + dz))
        rings.append(r)
    return K.loft(name, bone, mat, rings)


def torus(name, bone, mat, c, r, rr, e1=(1, 0, 0), e2=(0, 1, 0), nu=10, nv=5, squash=1.0):
    c, e1, e2 = P(*c), P(*e1), P(*e2)
    e3 = np.cross(e1, e2)
    V, F = [], []
    for i in range(nu):
        a = 2 * math.pi * i / nu
        d = e1 * math.cos(a) + e2 * math.sin(a) * squash
        for j in range(nv):
            b = 2 * math.pi * j / nv
            V.append(c + d * r + (d * math.cos(b) + e3 * math.sin(b)) * rr)
    for i in range(nu):
        for j in range(nv):
            a, b = i * nv + j, i * nv + (j + 1) % nv
            q, s = ((i + 1) % nu) * nv + (j + 1) % nv, ((i + 1) % nu) * nv + j
            F.append([a, b, q, s])
    return K.Part(name, bone, mat, V, F).orient()


def lantern(tag, bone, c, s=1.0, frame='me', light='gl'):
    """吊り灯り: 笠・枠・光る芯・底・吊り輪。c = 芯の中心。"""
    c = P(*c)
    up = P(0, 1, 0) * s
    out = [limb('lamp_core_' + tag, bone, light, [(c - up * 1.1, .8 * s, .8 * s), (c, 1.0 * s, 1.0 * s), (c + up * 1.1, .7 * s, .7 * s)], 6),
           limb('lamp_cap_' + tag, bone, frame, [(c + up * 1.0, 1.7 * s, 1.7 * s), (c + up * 1.7, 1.2 * s, 1.2 * s), (c + up * 2.3, .4 * s, .4 * s)], 6),
           limb('lamp_base_' + tag, bone, frame, [(c - up * 1.7, 1.0 * s, 1.0 * s), (c - up * 1.0, 1.4 * s, 1.4 * s)], 6),
           torus('lamp_ring_' + tag, bone, frame, c + up * 2.7, .55 * s, .2 * s, nu=8, nv=4)]
    for k in range(3):
        a = 2 * math.pi * k / 3 + .5
        d = P(math.cos(a), 0, math.sin(a)) * 1.25 * s
        out.append(limb('lamp_bar_%s%d' % (tag, k), bone, frame, [(c + d - up * 1.3, .2 * s, .2 * s), (c + d + up * 1.3, .2 * s, .2 * s)], 4))
    return out


def tassel(tag, bone, c, ln=3.0, r=0.9, mat='cl', knot='me', lean=(0, 0, 0)):
    c, lean = P(*c), P(*lean)
    return [K.blob('knot_' + tag, bone, knot, c, [r * .75, r * .75, r * .75], 6, 4),
            limb('tassel_' + tag, bone, mat, [(c + P(0, .1, 0), r * .45, r * .45), (c + P(0, -ln * .35, 0) + lean * .3, r * .95, r * .8), (c + P(0, -ln, 0) + lean, r * 1.15, r * .9)], 6)]


def bell(tag, bone, c, s=1.0, mat='me'):
    c = P(*c)
    rows = [(1.0, .5), (.7, .95), (-.4, 1.15), (-1.0, 1.6), (-1.25, 1.55)]
    return [limb('bell_' + tag, bone, mat, [(c + P(0, y * s, 0), r * s, r * s) for y, r in rows], 9),
            K.blob('clapper_' + tag, bone, 'le', c + P(0, -1.4 * s, 0), [.5 * s] * 3, 5, 4),
            torus('bellring_' + tag, bone, mat, c + P(0, 1.35 * s, 0), .5 * s, .18 * s, nu=8, nv=4)]


def stirrup(tag, bone, top, foot, s, le='le', me='me'):
    """鐙: top（鞍の脇）から foot（輪の上）への革と、足を入れる輪（底は平たい板）。s = 左右の符号。"""
    top, foot = P(*top), P(*foot)
    return [limb('stleather_' + tag, bone, le, [(top, .3, .7), ((top + foot) / 2 + P(.35 * s, 0, 0), .3, .65), (foot + P(0, .2, 0), .3, .6)], 5),
            torus('stiron_' + tag, bone, me, foot + P(0, -1.5, 0), 1.35, .3, e1=(0, 0, 1), nu=9, nv=4),
            limb('stplate_' + tag, bone, me, [(foot + P(0, -2.75, -1.1), 1.0, .3), (foot + P(0, -2.75, 1.1), 1.0, .3)], 6)]


# ====================================================================== 絵
_CLUMP = np.array([.0, .28, -.2, .12, -.32, .22, -.08])   # 毛の束ごとの長さの違い


class Coat:
    def __init__(self, parts, ao_r=1.8):
        self.sk = S.Skin(parts, ao_r)
        self.fr = {}

    def uv(self, p, X):
        """部品の長さの向き u と、軸のまわり v（単位。面をまたいでも続く）。"""
        if id(p) not in self.fr:
            c = p.V.mean(0)
            Q = p.V - c
            w, e = np.linalg.eigh(Q.T @ Q)
            a = e[:, 2]
            if w[2] < 1.3 * w[1]:
                a = P(0, 1, 0)
            k = int(np.argmax(np.abs(a)))
            a = a * np.sign(a[k]) * (-1 if k == 1 else 1)      # 縦は下向き、前後は後ろ向き、横は外向きに毛が流れる
            b = np.cross(a, P(1, 0, 0) if abs(a[0]) < .8 else P(0, 1, 0))
            b /= np.linalg.norm(b)
            g = np.cross(a, b)
            r = np.mean(np.hypot(Q @ b, Q @ g))
            self.fr[id(p)] = (c, a, b, g, r)
        c, a, b, g, r = self.fr[id(p)]
        q = X - c
        return q @ a, np.arctan2(q @ g, q @ b) * r

    @staticmethod
    def tuft(u, v, w=0.5):
        """毛先の山形 -0.6..0.6。毛の流れに直角な v だけで決まるので、色や明るさの境目が尖った束に刻まれ、面の中には何も出ない。
        w = 毛の太さ（束の幅は w の 4 倍）。"""
        q = v / (4 * w)
        i = np.floor(q).astype(int)
        return 1.0 - 2 * np.abs(q - i - .5) * 1.7 * .9 - .3 + _CLUMP[i % len(_CLUMP)]

    @staticmethod
    def scallop(u, v, h=3.0, w=3.0):
        """羽・鱗の並び。戻り値: 縁までの近さ（0 = 縁の線）と、1 枚の中の位置 0..1（根元 → 先）。"""
        r = np.floor(u / h)
        x = np.abs(((v / w + .5 * (r % 2)) % 1.0) - .5) * 2      # 0 = 真ん中、1 = 隣との境
        y = u / h - r
        tip = 1.0 - .55 * x ** 2                                  # 縁は丸い
        inside = y < tip
        yy = np.where(inside, y / tip, (y - tip) / .55)
        return np.abs(y - tip) * h, np.clip(yy, 0, 1), inside

    def lv(self, p, X, n, d, fi, steps, bias=0.0, jag=0.0, ao=1.3, hgt=0.2, rim=0.0, w=0.5):
        l = self.sk.level(p, X, fi, steps, bias, ao, hgt, True)
        if jag:
            u, v = self.uv(p, X)
            l = l + jag * self.tuft(u, v, w)
        if rim:
            l = np.where(d < .5, l + (rim if n[1] > .05 else -rim), l)
        return np.clip(np.round(l), 0, steps - 1).astype(int)

    def ao(self, p, X):
        return self.sk.ao(p, X)


def seg(X, pts):
    return S.dist_poly(X, pts)


def painter(coat, pal, hooks, glow_mats=('gl',)):
    """hooks: 材質 → fn(ctx) -> (rgb[k,3], glow[k] か None)。無い材質は段だけで塗る。ctx は下の Ctx。"""
    ramps = {m: np.array(r, int) for m, r in pal.items() if isinstance(r, list)}

    class Ctx:
        __slots__ = ('p', 'X', 'n', 'd', 'fi', 'nm', 'R', 'coat', 'u', 'v', 'k', 'c')

    def paint(p, X, n, d, fi):
        c = Ctx()
        c.p, c.X, c.fi, c.nm, c.R, c.coat, c.k = p, X, fi, p.name, ramps, coat(), len(X)
        n = np.asarray(n, float)
        c.n = n / max(np.linalg.norm(n), 1e-9)
        c.d = np.asarray(d, float) * np.ones(c.k)
        c.u, c.v = c.coat.uv(p, X)
        c.c = np.zeros(c.k, bool)
        h = hooks.get(p.mat)
        glow = np.zeros(c.k, bool)
        if h:
            col, g = h(c)
            if g is not None:
                glow = g
        elif p.mat in glow_mats:
            R = ramps[p.mat]
            col = R[c.coat.lv(p, X, c.n, c.d, fi, len(R), .1, ao=0)]
            glow[:] = True
        else:
            R = ramps[p.mat]
            col = R[c.coat.lv(p, X, c.n, c.d, fi, len(R), rim=.8)]
        return np.concatenate([col, np.full((c.k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def leather(stitch=None):
    """革: 縁に明るい擦れ、縁から 1 画素内に縫い目の点。"""
    def f(c):
        R = c.R[c.p.mat]
        lv = c.coat.lv(c.p, c.X, c.n, c.d, c.fi, len(R), rim=.9)
        col = R[lv]
        s = (np.abs(c.d - .95) < .27) & (np.floor((c.u + c.v) * 1.0) % 2 == 0)
        if stitch:
            col[s] = c.R[stitch][-2]
        return col, None
    return f


def metal():
    def f(c):
        R = c.R[c.p.mat]
        lv = c.coat.lv(c.p, c.X, c.n, c.d, c.fi, len(R), .05, rim=1.0, ao=.8)
        return R[lv], None
    return f


# ====================================================================== Blockbench hand edits
def hands(parts, table):
    """Put back the vertices moved by hand in Blockbench (hand_table.py make). Stops when a part changed its vertex count or place."""
    import json
    from pathlib import Path
    table = Path(table)
    if table.exists():
        tab = json.loads(table.read_text(encoding='utf-8'))
        for p in parts:
            t = tab.get(p.name)
            if t:
                assert t['n'] == len(p.V) and abs(t['s'] - float(np.abs(p.V).sum())) < 0.02, '%s: %s changed, redo its hand edit' % (table.name, p.name)
                for i, x, y, z in t['v']:
                    p.V[int(i)] = (x, y, z)
    return parts


# ====================================================================== shared by every <short>_gen.py
ROOT = K.Path(__file__).resolve().parents[3] if hasattr(K, 'Path') else __import__('pathlib').Path(__file__).resolve().parents[3]


def skeleton(name):
    import json
    g = ROOT / ('src/main/resources/assets/skyabyss/geo/entity/%s_lowpoly.geo.json' % name)
    bones = json.loads(g.read_text(encoding='utf-8'))['minecraft:geometry'][0]['bones']
    return [{'name': b['name'], 'parent': b.get('parent'), 'pivot': [float(x) for x in b.get('pivot', [0, 0, 0])]} for b in bones]


def hand_file(name):
    return ROOT / ('tools/sources/%s_mesh/hand_1223.json' % name)


def main(G, name):
    import sys
    if sys.argv[1] == 'bb':
        F = G['build']()
        K.to_bb(F, G['skeleton'](), sys.argv[2], name=name)
        print('parts', len(F), 'tris', sum(len(p.tris()) for p in F))


def spike(name, bone, mat, base, h, w, lean=0.0, thin=.45, sink=1.0):
    """a flat spine along the back (thin across, w along z, leaning back)"""
    base = P(*base)
    return limb(name, bone, mat, [(base + P(0, -sink, 0), thin * 1.2, w), (base + P(0, h * .45, lean * .4), thin, w * .72)], 5, tip1=None if h <= 0 else h * .6)


def hooves(tag, bone, mat, x, z, s=1.0, top=3.2):
    """cloven hoof: two halves, toes forward (-z)"""
    sx = np.sign(x)
    out = []
    for k in (-1, 1):
        out.append(limb('hoof_%s%d' % (tag, k > 0), bone, mat, [(P(x + .55 * k * s, top, z), .75 * s, 1.35 * s), (P(x + .75 * k * s, top * .45, z - .4 * s), .85 * s, 1.8 * s),
                                                               (P(x + .82 * k * s, 0, z - .7 * s), .9 * s, 2.05 * s)], 7))
    return out


def toe(tag, bone, mat, claw, a, b, r, cl=1.4, hook=.6):
    """one toe from a to b with a hooked claw"""
    a, b = P(*a), P(*b)
    d = (b - a) / np.linalg.norm(b - a)
    out = [limb('toe_' + tag, bone, mat, [(a, r, r * .85), ((a + b) / 2 + P(0, r * .35, 0), r * 1.05, r * .95), (b, r * .8, r * .75)], 6, side=np.cross(d, P(0, 1, 0)), tip1=r * .4)]
    if claw:
        out.append(limb('claw_' + tag, bone, claw, [(b - d * .3 + P(0, .1, 0), r * .6, r * .6), (b + d * cl * .55 + P(0, .05, 0), r * .42, r * .45)], 5, side=np.cross(d, P(0, 1, 0)), tip1=cl * .7))
        out[-1].V[-1] += P(0, -hook, 0)
    return out
