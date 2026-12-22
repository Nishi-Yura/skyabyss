# -*- coding: utf-8 -*-
"""岩の子鯨の絵（12/23）。背は岩の青鼠、腹と下あごは淡く、喉のひだが後ろへ流れる。淡い星斑が背に大きく散る。光は潮吹きの穴だけ。skinkit の陰（petkit.Coat）。"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mwc_gen as G  # noqa: E402
import petkit as T  # noqa: E402

PICK = STAGE = 1
PALETTES = {
    1: {'name': '1 岩の青鼠・淡い腹',
        'sk': [(28, 40, 58), (42, 60, 82), (58, 82, 108), (80, 110, 136), (114, 144, 166)],
        'be': [(112, 126, 138), (156, 168, 176), (198, 206, 208), (230, 234, 230)],
        'rk': [(56, 58, 60), (86, 90, 88), (122, 128, 120), (92, 122, 72)],
        'le': [(46, 28, 20), (74, 46, 32), (108, 72, 48), (146, 106, 72)],
        'cl': [(32, 72, 80), (48, 100, 106), (74, 132, 134)],
        'ro': [(96, 78, 50), (144, 120, 78), (192, 168, 118)],
        'me': [(150, 118, 58), (208, 172, 96)],
        'fl': [(38, 110, 100), (78, 162, 144), (156, 216, 196)],
        'gl': [(146, 221, 241), (190, 238, 249), (228, 250, 255)]},
}
PALETTES[1].update(ba=PALETTES[1]['be'], no=PALETTES[1]['sk'], ey=PALETTES[1]['sk'], wd=PALETTES[1]['le'])
_C = [None]
# 淡い斑（z, 角度, 半径）。体の面の大きな丸
PATCH = [(-11.6, 36, 1.9), (-12.6, 14, 1.2), (-3.0, 24, 1.0), (11.0, 40, 1.8), (13.0, 14, 1.3), (9.6, 0, 1.0), (-11.0, 150, 2.0), (-13.0, 172, 1.2), (12.0, 146, 1.6), (10.0, 176, 1.2)]
HPATCH = [(-19.0, 48, 2.0), (-24.6, 40, 1.3), (-17.4, 20, 1.2), (-20.0, 138, 1.6), (-16.6, 158, 1.7), (-25.0, 148, 1.2)]
PT = [G.BODY.pt(z, d, 0) for z, d, r in PATCH]
HPT = [G.HEAD.pt(z, d, 0) for z, d, r in HPATCH]


def prepare(parts):
    _C[0] = T.Coat(parts)


def skin(c):
    R, B = c.R['sk'], c.R['be']
    x, y, z = c.X.T
    j = c.coat.tuft(z, x + y, .9)
    lv = c.coat.lv(c.p, c.X, c.n, c.d, c.fi, 5, .05)
    col = R[lv]
    pale = np.zeros(c.k, bool)
    if c.nm in ('torso', 'dome'):
        for q, (_, _, r) in zip(PT if c.nm == 'torso' else HPT, PATCH if c.nm == 'torso' else HPATCH):
            d = np.linalg.norm(c.X - q, axis=1)
            m = d < r
            col[m] = R[np.clip(lv[m] + 1, 0, 4)]
            col[(d >= r) & (d < r + .45)] = R[np.clip(lv[(d >= r) & (d < r + .45)] - 1, 0, 4)]
        if c.nm == 'torso':
            line = 15.8 + .12 * np.maximum(z, 0) + .8 * j
            pale = y < line
            fold = (np.abs(((np.degrees(np.arctan2(y - 20, x)) + 360) % 9.0) - 4.5) < .85) & (z < 6)
        else:
            pale = y < 16.0 + .4 * j
            fold = np.zeros(c.k, bool)
            lip = np.abs(y - (16.5 + .012 * (z + 22) ** 2)) < .45
            col[lip] = R[0]
        col[pale] = B[np.clip(lv[pale], 0, 3)]
        f = pale & fold
        col[f] = B[np.clip(lv[f] - 1, 0, 3)]
    elif c.nm.startswith('tail'):
        pale = y < 19.2 + .7 * j
        col[pale] = B[np.clip(lv[pale], 0, 3)]
    elif c.nm.startswith('fluke'):
        if c.n[1] < -.2:
            col = B[np.clip(lv, 0, 3)]
        col[c.d < .5] = R[0]
    elif c.nm.startswith('lower'):
        pale = y < 1.7 + .4 * j
        col[pale] = B[np.clip(lv[pale], 0, 3)]
        w = (np.abs(y - 9.2 - .1 * np.abs(z)) < .3) | (np.abs(y - 4.4) < .3)
        col[w] = R[np.clip(lv[w] - 1, 0, 4)]
    return col, None


def pale(c):
    B = c.R['be']
    lv = c.coat.lv(c.p, c.X, c.n, c.d, c.fi, 4, .12)
    if c.nm == 'jaw':
        x, y, z = c.X.T
        a = np.degrees(np.arctan2(y - 16.5, x))
        f = np.abs(((a + 360) % 9.0) - 4.5) < .85                     # 喉のひだ（下あごの先まで）
        lv = np.where(f & (y < 14.8), lv - 1, lv)
        col = B[np.clip(lv, 0, 3)]
        top = y > 15.7
        col[top] = c.R['sk'][1]
        return col, None
    return B[np.clip(lv, 0, 3)], None


def rock(c):
    R = c.R['rk']
    lv = np.clip(c.coat.lv(c.p, c.X, c.n, c.d, c.fi, 3, .02, rim=.8), 0, 2)
    col = R[lv]
    j = c.coat.tuft(c.u, c.v, .5)
    top = c.X[:, 1] > c.p.V[:, 1].max() - 1.0 + .5 * j
    if c.n[1] > .1:
        col[top] = R[3]
    return col, None


def net(c):
    """敷き布の上に菱の網目"""
    R, O = c.R['cl'], c.R['ro']
    lv = np.clip(c.coat.lv(c.p, c.X, c.n, c.d, c.fi, 3, .02), 0, 2)
    col = R[lv]
    a = np.arctan2(c.X[:, 1] - 20, c.X[:, 0]) * 13
    z = c.X[:, 2]
    m = (np.abs((a + z) % 3.4 - 1.7) < .30) | (np.abs((a - z) % 3.4 - 1.7) < .30)
    col[m] = O[np.clip(lv[m], 0, 2)]
    return col, None


def rope(c):
    lv = c.coat.lv(c.p, c.X, c.n, c.d, c.fi, 3, .05)
    tw = np.floor(c.X[:, 1] * 1.4 + c.X[:, 0] * 1.4 + c.X[:, 2]) % 2 == 0
    return c.R['ro'][np.clip(lv - tw * (lv > 0), 0, 2)], None


def glass(c):
    lv = np.clip(c.coat.lv(c.p, c.X, c.n, c.d, c.fi, 3, .1), 0, 2)
    col = c.R['fl'][lv]
    q = c.p.V.mean(0)
    s = np.sign(q[0])
    hi = np.linalg.norm(c.X - (q + P3(s) * np.ptp(c.p.V[:, 1]) / 2), axis=1) < .75
    col[hi] = c.R['be'][3]
    return col, None


def P3(s):
    v = np.array([.75 * s, .5, -.43])
    return v / np.linalg.norm(v)


def eye(c):
    y, z = c.X[:, 1], c.X[:, 2]
    col = np.repeat(c.R['sk'][:1], c.k, 0)
    r = np.hypot(y - 19.5, z + 23.0)
    col[(r > .85) & (r < 1.35)] = c.R['ro'][1]
    col[(np.abs(y - 20.1) < .5) & (np.abs(z + 23.4) < .3)] = c.R['be'][3]
    return col, None


def wood(c):
    lv = c.coat.lv(c.p, c.X, c.n, c.d, c.fi, 4, .1, rim=.6)
    return c.R['le'][np.clip(lv, 0, 3)], None


def painter_for(pal, stage=None):
    return T.painter(lambda: _C[0], pal, dict(sk=skin, be=pale, ba=pale, rk=rock, cl=net, ro=rope, fl=glass, ey=eye, wd=wood, le=T.leather('ro'), me=T.metal(), no=lambda c: (np.repeat(c.R['sk'][:1], c.k, 0), None)))
