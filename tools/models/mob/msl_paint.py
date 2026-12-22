# -*- coding: utf-8 -*-
"""星読みの大猫の絵（12/23）。夜の藍の毛、淡い藤の頬と胸、背の濃い筋。体に星座の細い線、布は星図。光は星と目だけ。skinkit の陰（petkit.Coat）。"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import msl_gen as G  # noqa: E402
import petkit as T  # noqa: E402

PICK = STAGE = 1
PALETTES = {
    1: {'name': '1 夜の藍・星座の毛',
        'fu': [(24, 26, 56), (36, 42, 86), (52, 62, 114), (74, 88, 144), (106, 120, 172)],
        'cr': [(92, 98, 140), (142, 150, 186), (194, 200, 222), (232, 234, 244)],
        'so': [(14, 14, 30), (28, 28, 50), (46, 46, 74)],
        'le': [(46, 28, 26), (74, 46, 38), (108, 70, 52), (146, 104, 74)],
        'cl': [(22, 40, 60), (34, 60, 84), (52, 86, 108)],
        'me': [(84, 62, 36), (150, 114, 58), (218, 180, 98)],
        'gl': [(178, 192, 244), (216, 222, 250), (246, 246, 255)]},
}
PALETTES[1].update(no=PALETTES[1]['so'], ey=PALETTES[1]['me'])
_C = [None]


def prepare(parts):
    _C[0] = T.Coat(parts)


def fur(c):
    R, W, S = c.R['fu'], c.R['cr'], c.R['so']
    x, y, z = c.X.T
    j = c.coat.tuft(c.u, c.v, .55)
    lv = c.coat.lv(c.p, c.X, c.n, c.d, c.fi, 5, .06, .4)
    col = R[lv]
    glow = np.zeros(c.k, bool)
    white = np.zeros(c.k, bool)
    dark = np.zeros(c.k, bool)
    if c.nm == 'torso':
        dark = (np.abs(x) < 1.8 + .6 * j) & (c.n[1] > .3)
        white = (y < 14.6 + .9 * j) | ((z < -13.0 - .5 * j) & (y < 23.5))
    elif c.nm == 'neck':
        dark = (np.abs(x) < 1.7 + .5 * j) & (c.n[1] > .2)
        white = (z < -14.0 - .4 * (y - 22) + .5 * j) & (y < 26)
    elif c.nm == 'skull':
        ax = np.abs(x)
        dark = ((np.abs(ax - 1.3) < .42) | (np.abs(ax - 3.1) < .4)) & (y > 30.6) & (z > -21)                         # 額の縦筋
        dark |= (np.abs(y - (28.4 - .22 * (z + 20))) < .4) & (ax > 3.8) & (z > -20) & (z < -14)                       # 目尻から流れる筋
        white = ((y < 27.4 + .3 * j) & (z < -15)) | ((np.hypot(ax - 3.2, y - 29.3) < 1.95) & (z < -18.4))
    elif c.nm.startswith('ear'):
        dark = (y > 35.4 + .5 * j) | ((c.n[2] > .3) & (np.abs(y - 33.6) < .5))
        col[dark] = S[np.clip(lv[dark] - 1, 0, 2)]
        return col, None
    elif c.nm == 'tail':
        dark = (y > 30.6 + .6 * j) | (np.abs((c.u + 40) % 3.6 - 1.8) < .5)
        col[dark] = S[np.clip(lv[dark] - 1, 0, 2)]
        return col, None
    elif c.nm.startswith(('upper', 'lower')):
        bar = (np.abs((y + .5 * j) % 4.0 - 2.0) < .5) & (np.sign(x) * c.n[0] > .15) & (y > 4) & (y < 19)              # 脚の外の横縞
        dark = bar
        if c.nm.startswith('upper') and np.sign(x.mean()) * c.n[0] > .2:                                               # 星座の線
            k = c.nm[6]
            Q = np.stack([y, z], 1)
            for a, b in G.SEGS[k]:
                m = T.seg(Q, np.array([G.CONST[k][a], G.CONST[k][b]])) < .3
                glow |= m
            dark &= ~glow
        white = y < 2.6 + .4 * j
    col[dark] = R[np.clip(lv[dark] - 2, 0, 1)]
    if white.any():
        col[white] = W[np.clip(lv[white] - 1 + (c.n[1] > -.5), 0, 3)]
    if glow.any():
        col[glow] = c.R['gl'][0]
    return col, glow


def cream(c):
    lv = c.coat.lv(c.p, c.X, c.n, c.d, c.fi, 4, .16, .35)
    if c.nm.startswith('pad'):
        dot = (np.abs((c.X[:, 1] * 2) % 2 - 1) < .5) & (np.abs((c.X[:, 2] * 2) % 3 - 1.5) < .5) & (np.abs(c.X[:, 0]) > 1.6)
        lv = np.clip(lv - 2 * dot, 0, 3)
    return c.R['cr'][lv], None


def dark(c):
    return c.R['so'][np.clip(c.coat.lv(c.p, c.X, c.n, c.d, c.fi, 3, .1, .3), 0, 2)], None


def chart(c):
    """星図の布: 同心の輪と放射線、金の縁。"""
    R, M = c.R['cl'], c.R['me']
    lv = np.clip(c.coat.lv(c.p, c.X, c.n, c.d, c.fi, 3, .04), 0, 2)
    col = R[lv]
    s = np.sign(c.X[:, 0].mean()) or 1
    cy, cz = 21.0, .4
    y, z = c.X[:, 1] - cy, c.X[:, 2] - cz
    r = np.hypot(y, z)
    th = np.arctan2(y, z)
    line = (np.abs(r - 2.2) < .27) | (np.abs(r - 4.0) < .27)
    ray = (np.abs(np.sin(th * 3)) < .16) & (r > 2.2) & (r < 4.0)
    side = np.abs(c.X[:, 0]) > 4.4
    m = (line | ray) & side
    col[m] = M[1]
    star = (np.abs(y) + np.abs(z) < .9) & side
    col[star] = M[2]
    edge = c.d < .5
    col[edge] = M[np.clip(lv[edge], 1, 2)]
    return col, None


def eye(c):
    s = np.sign(c.p.V[:, 0].mean())
    x, y, z = c.X.T
    fx = x * s - 3.25
    col = np.repeat(c.R['me'][2:3], c.k, 0)
    r = np.hypot(fx, y - 29.2)
    col[y > 29.9] = c.R['me'][1]
    col[(np.abs(fx) < .32) & (np.abs(y - 29.2) < .95)] = c.R['so'][0]
    col[r > 1.02] = c.R['so'][0]
    col[(np.abs(fx + .5) < .28) & (np.abs(y - 29.8) < .28)] = c.R['gl'][2]
    return col, None


def painter_for(pal, stage=None):
    return T.painter(lambda: _C[0], pal, dict(fu=fur, cr=cream, so=dark, no=dark, cl=chart, le=T.leather('me'), me=T.metal(), ey=eye))
