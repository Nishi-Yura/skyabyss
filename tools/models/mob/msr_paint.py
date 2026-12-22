# -*- coding: utf-8 -*-
"""空鱏の絵（12/23）。背は空の藍、縁へ向けて淡く、輪の斑が翼の先へ小さくなる。腹は白くえらが五筋。光は翼の筋と目だけ。skinkit の陰（petkit.Coat）。"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import msr_gen as G  # noqa: E402
import petkit as T  # noqa: E402

PICK = STAGE = 1
PALETTES = {
    1: {'name': '1 空の藍・白い腹',
        'sk': [(20, 34, 58), (30, 52, 86), (42, 74, 114), (62, 102, 146), (98, 140, 178)],
        'be': [(124, 140, 158), (170, 184, 198), (208, 218, 226), (238, 242, 246)],
        'fn': [(54, 90, 130), (94, 138, 176), (146, 186, 212)],
        'le': [(46, 28, 20), (74, 46, 30), (108, 70, 46), (144, 104, 68)],
        'cl': [(112, 54, 34), (158, 82, 44), (204, 122, 64)],
        'me': [(82, 64, 38), (148, 114, 60), (214, 178, 100)],
        'gl': [(126, 202, 244), (176, 226, 250), (226, 246, 254)]},
}
PALETTES[1].update(mo=PALETTES[1]['sk'], ey=PALETTES[1]['sk'])
_C = [None]
# 翼の筋（弦の 0.36 の所。骨のしなりと一緒に動く）
_X = [9.0, 12.0, 16.0, 20.0, 24.0, 28.0, 33.0, 38.0, 43.0, 47.0]
VEIN = [np.array([(x * s, G.top_y(x, G.plan(x)[0] + .36 * (G.plan(x)[1] - G.plan(x)[0])), G.plan(x)[0] + .36 * (G.plan(x)[1] - G.plan(x)[0])) for x in _X]) for s in (1, -1)]
# 斑（|x|, 弦の位置, 半径, 輪か）
SPOTS = [(10.6, .70, 1.5, 1), (14.4, .20, 1.2, 1), (15.0, .74, 1.3, 1), (19.0, .16, .9, 0), (19.6, .72, 1.5, 1), (23.6, .20, .8, 0), (24.6, .70, 1.2, 1), (29.4, .72, 1.1, 1), (34.0, .70, .9, 0), (38.4, .70, .8, 0), (42.6, .68, .7, 0),
         (3.0, .16, .9, 0), (7.2, .22, 1.1, 1), (3.4, .84, .9, 0)]


def prepare(parts):
    _C[0] = T.Coat(parts)


def skin(c):
    R, B, F, Gl = c.R['sk'], c.R['be'], c.R['fn'], c.R['gl']
    x, y, z = c.X.T
    ax = np.abs(x)
    lv = c.coat.lv(c.p, c.X, c.n, c.d, c.fi, 5, .03)
    col = R[lv]
    glow = np.zeros(c.k, bool)
    if c.nm.startswith(('disc', 'wing')):
        le, te = np.interp(ax, G.PX, G.PLE), np.interp(ax, G.PX, G.PTE)
        t = (z - le) / np.maximum(te - le, .1)
        if c.n[1] > -.02:
            jag = .5 * c.coat.tuft(z, ax, .8)
            e = np.minimum(z - le, te - z)
            rim = e < 1.0 + jag                                     # 縁の淡い帯
            col[rim] = F[np.clip(lv[rim] - 2, 0, 2)]
            dk = (e >= 1.0 + jag) & (e < 1.6 + jag)
            col[dk] = R[np.clip(lv[dk] - 1, 0, 4)]
            for (sx, st, sr, ring) in SPOTS:
                L, E = np.interp(sx, G.PX, G.PLE), np.interp(sx, G.PX, G.PTE)
                r = np.hypot(ax - sx, z - (L + st * (E - L)))
                if ring:
                    m = np.abs(r - sr) < .42
                    col[m] = F[np.clip(lv[m] - 1, 1, 2)]
                    col[r < sr - .42] = R[1]
                else:
                    m = r < sr
                    col[m] = F[np.clip(lv[m] - 1, 1, 2)]
            v = T.seg(c.X, VEIN[0 if x.mean() > 0 else 1]) < .44
            col[v] = Gl[0]
            glow = v
        else:
            col = B[np.clip(lv + 1, 0, 3)]
            g = np.zeros(c.k, bool)
            for i in range(5):                                      # えら
                g |= (np.abs(z - (-8.6 + 2.0 * i + .18 * (ax - 5.5) ** 2)) < .30) & (ax > 3.6) & (ax < 7.8)
            col[g] = R[1]
            edge = (z - le < .8) | (te - z < .8)
            col[edge] = R[np.clip(lv[edge] + 1, 0, 3)]
    elif c.nm.startswith('lobe'):
        s = np.sign(c.p.V[:, 0].mean())
        if c.n[0] * s < -.2:
            col = B[np.clip(lv, 0, 3)]
        tip = z < -22.6 + .4 * c.coat.tuft(c.u, c.v, .5)
        col[tip] = R[np.clip(lv[tip] - 2, 0, 1)]
    elif c.nm == 'brow':
        if c.n[1] < -.35:
            col = B[np.clip(lv + 1, 0, 3)]
        m = (np.abs(ax - (1.4 + .22 * (z + 17))) < .45) & (c.n[1] > .1) & (z > -16.6)
        col[m] = F[np.clip(lv[m] - 1, 0, 2)]
    elif c.nm in ('tail', 'whip'):
        if c.n[1] < -.4:
            col = B[np.clip(lv, 0, 3)]
        else:
            m = np.abs((z - 9.0) % 4.0 - 2.0) < .5
            col[m] = F[np.clip(lv[m] - 1, 0, 1)]
    return col, glow


def fin(c):
    F = c.R['fn']
    lv = c.coat.lv(c.p, c.X, c.n, c.d, c.fi, 3, .02, rim=.7)
    ray = np.floor(c.v * 2) % 3 == 0
    return F[np.clip(lv - ray, 0, 2)], None


def cloth(c):
    R, M = c.R['cl'], c.R['me']
    lv = np.clip(c.coat.lv(c.p, c.X, c.n, c.d, c.fi, 3, .02), 0, 2)
    col = R[lv]
    if c.nm == 'cloth':
        x, z = np.abs(c.X[:, 0]), c.X[:, 2]
        e = c.d < .5
        for z0 in (-4.6, 4.2):                                      # 波の飾り帯
            w = np.abs(z - z0 - .5 * np.sin(c.X[:, 0] * 2.1)) < .3
            col[w] = M[2]
        col[e] = M[1]
    else:
        fr = c.coat.fr[id(c.p)]
        u = c.u - float((c.p.V[:6].mean(0) - fr[0]) @ fr[1])
        band = (np.abs(np.abs(u) - 3.2) < .5) | (np.abs(np.abs(u) - 4.9) < .3)
        col[band] = M[2]
    return col, None


def eye(c):
    s = np.sign(c.p.V[:, 0].mean())
    y, z = c.X[:, 1], c.X[:, 2]
    r = np.hypot(y - 21.7, z + 13.6)
    col = np.repeat(c.R['sk'][:1], c.k, 0)
    iris = (r > .5) & (r < 1.0)
    col[iris] = c.R['gl'][0]
    hi = (np.abs(y - 22.2) < .28) & (np.abs(z + 13.9) < .28)
    col[hi] = c.R['be'][3]
    return col, iris & ~hi


def painter_for(pal, stage=None):
    return T.painter(lambda: _C[0], pal, dict(sk=skin, fn=fin, cl=cloth, le=T.leather('me'), me=T.metal(), ey=eye, mo=lambda c: (np.repeat(c.R['sk'][:1], c.k, 0), None)))
