# -*- coding: utf-8 -*-
"""角の荷獣の絵（12/23）。栗毛の長い毛。背と脚の先へ濃くなり、鼻面だけ淡い。差し色は朱の毛布。光る所はない。skinkit の陰（petkit.Coat）。"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mhb_gen as G  # noqa: E402
import petkit as T  # noqa: E402

PICK = 1
STAGE = 1
PALETTES = {
    1: {'name': '1 栗毛・朱の毛布',
        'fu': [(48, 25, 21), (74, 39, 28), (105, 58, 36), (138, 82, 50), (172, 113, 72)],
        'ma': [(27, 17, 17), (42, 26, 23), (62, 40, 32)],
        'mu': [(122, 92, 76), (164, 131, 108), (202, 172, 146)],
        'ho': [(74, 62, 52), (150, 134, 106), (204, 190, 158), (238, 230, 206)],
        'le': [(40, 24, 18), (66, 40, 27), (98, 62, 40), (134, 91, 58)],
        'cl': [(88, 20, 26), (134, 34, 32), (182, 58, 42), (222, 170, 92)],
        'wk': [(84, 58, 32), (132, 98, 54), (178, 142, 86)],
        'me': [(104, 74, 30), (172, 132, 56), (232, 202, 118)],
        'ey': [(14, 10, 12), (52, 40, 38), (236, 230, 220)]},
}
PALETTES[1]['hf'] = PALETTES[1]['ma']
_C = [None]


def prepare(parts):
    _C[0] = T.Coat(parts)


def fur(c):
    R, M = c.R['fu'], c.R['ma']
    j = c.coat.tuft(c.u, c.v)
    lv = c.coat.lv(c.p, c.X, c.n, c.d, c.fi, 5, .0, .45)
    col = R[lv]
    x, y, z = np.abs(c.X[:, 0]), c.X[:, 1], c.X[:, 2]
    dark = np.zeros(c.k, bool)
    if c.nm == 'torso':
        dark = x < 2.0 + 1.5 * j                                      # 背筋
        col[(y < 17.0 + 2.2 * j) & (c.n[1] < .1)] = R[0]
    elif c.nm.startswith(('shin', 'thigh')):
        dark = y < 8.4 + 3.4 * j                                      # 脚は先へ濃い
    elif c.nm.startswith('lock'):
        dark = c.u > .6 + 1.6 * j
    elif c.nm == 'skull':
        dark = (y > 37.2 + j) | ((x < 1.3 + .8 * j) & (z > -28.6) & (c.n[1] > .1))   # 額から鼻筋
        ring = (np.hypot(y - 35.0, (z + 26.0)) < 1.9) & (x > 3)
        col[ring] = R[np.clip(lv[ring] - 1, 0, 4)]
    elif c.nm.startswith('ear'):
        inner = c.n[1] < -.2
        col[inner] = c.R['mu'][np.clip(lv[inner] // 2, 0, 2)]
    col[dark] = M[np.clip(np.round((lv[dark] - .6) * .6), 0, 2).astype(int)]
    return col, None


def mane(c):
    lv = c.coat.lv(c.p, c.X, c.n, c.d, c.fi, 3, .06, .7, w=.75)
    return c.R['ma'][lv], None


def muzzle(c):
    lv = c.coat.lv(c.p, c.X, c.n, c.d, c.fi, 3, .05)
    col = c.R['mu'][lv]
    if c.nm == 'muzzle':
        x, y, z = np.abs(c.X[:, 0]), c.X[:, 1], c.X[:, 2]
        nos = (np.hypot((x - 1.7) * .8, y - 32.0) < .75) & (z < -31.0)
        col[nos] = c.R['ma'][0]
        col[(np.abs(y - 29.6 - .15 * x) < .3) & (z < -29.8)] = c.R['fu'][0]
        col[(z > -29.8) & (c.n[1] > -.3)] = c.R['fu'][2]
    return col, None


def horn(c):
    R = c.R['ho']
    lv = np.clip(c.coat.lv(c.p, c.X, c.n, c.d, c.fi, 4, .05) , 1, 3)
    col = R[lv]
    x = np.abs(c.X[:, 0])
    s = np.where(c.X[:, 1] < 40.4, x, 13 + (c.X[:, 1] - 40.4))
    ring = (np.abs(s % 1.9 - .95) < .26) & (s < 13.5)                 # 根の輪
    col[ring] = R[np.clip(lv[ring] - 1, 0, 3)]
    col[c.X[:, 1] > 44.6 + .8 * np.sin(c.v * 2)] = R[0]               # 黒い先
    return col, None


def cloth(c):
    R = c.R['cl']
    lv = np.clip(c.coat.lv(c.p, c.X, c.n, c.d, c.fi, 4, -.12), 0, 2)
    col = R[lv]
    if c.nm == 'blanket':
        hem = np.abs(c.d - 1.1) < .3
        col[hem] = R[3]
        y, z = c.X[:, 1], c.X[:, 2] - 2.3
        dia = np.abs(z) % 3.0
        m = (np.abs(np.abs(dia - 1.5) + np.abs(y - 24.6) - 1.4) < .28) & (c.d > 1.6)
        col[m] = R[3]
        col[(np.abs(y - 24.6) + np.abs(dia - 1.5) < .55) & (c.d > 1.6)] = c.R['ma'][0]
    elif c.nm == 'roll':
        x = np.abs(c.X[:, 0])
        col[(np.abs(x % 2.6 - 1.3) < .3) & (x < 6.4)] = R[3]
        end = x > 7.0
        r = np.hypot(c.X[:, 1] - 32.6, c.X[:, 2] - 11.2)
        col[end & (np.floor(r * 1.6) % 2 == 0)] = R[0]
    return col, None


def wicker(c):
    R = c.R['wk']
    lv = c.coat.lv(c.p, c.X, c.n, c.d, c.fi, 3, .05)
    r = np.floor(c.X[:, 1] / 1.0).astype(int)
    k = np.floor(c.v / 1.5 + .5 * (r % 2))
    f = (c.v / 1.5 + .5 * (r % 2)) - k
    lv = lv - (f < .34) - ((c.X[:, 1] % 1.0) < .5) * (f < .67)
    return R[np.clip(lv, 0, 2)], None


def eye(c):
    col = np.repeat(c.R['ey'][:1], c.k, 0)
    y, z = c.X[:, 1], c.X[:, 2]
    col[(y < 34.7)] = c.R['ey'][1]
    col[(np.abs(y - 35.4) < .3) & (np.abs(z + 26.5) < .3)] = c.R['ey'][2]
    return col, None


def painter_for(pal, stage=None):
    return T.painter(lambda: _C[0], pal, dict(fu=fur, ma=mane, mu=muzzle, ho=horn, cl=cloth, wk=wicker, le=T.leather('wk'), me=T.metal(), ey=eye))
