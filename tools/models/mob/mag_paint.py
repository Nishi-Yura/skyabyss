# -*- coding: utf-8 -*-
"""灯り守の大守宮の絵（12/23）。淵の藍の肌に、背の淡い帯と輪の斑。腹と吸盤は淡い灰青。光は灯りと背筋の小さな斑・目だけ。skinkit の陰（petkit.Coat）。"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mag_gen as G  # noqa: E402
import petkit as T  # noqa: E402

PICK = STAGE = 1
PALETTES = {
    1: {'name': '1 淵の藍・淡い帯',
        'sk': [(18, 26, 46), (28, 42, 70), (40, 62, 96), (58, 88, 124), (88, 122, 152)],
        'fr': [(44, 84, 104), (72, 122, 140), (112, 164, 174)],
        'be': [(96, 112, 132), (140, 158, 174), (184, 200, 208), (220, 230, 232)],
        'le': [(44, 26, 20), (72, 44, 30), (106, 68, 44), (142, 100, 66)],
        'cl': [(66, 40, 58), (98, 58, 76), (138, 84, 96)],
        'me': [(74, 54, 36), (134, 100, 54), (202, 162, 88)],
        'gl': [(96, 186, 226), (150, 218, 240), (216, 246, 252)]},
}
PALETTES[1].update(ey=PALETTES[1]['gl'], no=PALETTES[1]['sk'])
_C = [None]
# 光る斑（背筋の両脇。x, z, 半径）
DOTS = [(-2.2, -13.6, .7), (2.0, -11.8, .7), (-2.4, -9.2, .8), (2.4, -7.6, .8), (-2.2, 11.6, .7), (2.0, 13.2, .6)]
# 輪の斑（x, z, 半径）。左右で位置をずらす
RINGS = [(5.6, -10.2, 1.9), (-5.8, -8.4, 1.9), (6.6, -5.2, 1.6), (-6.8, 8.0, 1.7), (6.2, 9.0, 1.9), (-4.0, 12.0, 1.3)]


def prepare(parts):
    _C[0] = T.Coat(parts)


def skin(c):
    R, F, B, Gl = c.R['sk'], c.R['fr'], c.R['be'], c.R['gl']
    x, y, z = c.X.T
    lv = c.coat.lv(c.p, c.X, c.n, c.d, c.fi, 5, .05)
    col = R[lv]
    glow = np.zeros(c.k, bool)
    up = c.n[1] > -.15
    if c.nm == 'torso':
        if up:
            band = np.abs(x) < 1.0 + .5 * np.cos(z * .9)                      # 背筋の淡い帯
            col[band] = F[np.clip(lv[band] - 2, 0, 1)]
            for (rx, rz, rr) in RINGS:
                r = np.hypot((x - rx) * 1.0, z - rz)
                ring = np.abs(r - rr) < .45
                col[ring] = F[np.clip(lv[ring] - 2, 0, 2)]
                ins = r < rr - .45
                col[ins] = R[np.clip(lv[ins] - 1, 0, 4)]
            for (rx, rz, rr) in DOTS:
                m = np.hypot(x - rx, z - rz) < rr
                col[m] = Gl[1]
                glow |= m
        low = y < 8.4 + .02 * z * z * 0
        col[low] = B[np.clip(lv[low], 0, 3)]
    elif c.nm == 'tail':
        t = (z - 15.2) % 4.4
        m = (np.abs(t - 2.2 - .16 * np.abs(x - .06 * np.maximum(z - 12, 0) ** 1.35)) < .75) & up & (z > 13.5)
        col[m] = F[np.clip(lv[m] - 2, 0, 2)]
        if c.n[1] < -.3:
            col[:] = B[np.clip(lv, 0, 3)]
    elif c.nm == 'skull':
        m = (np.abs(np.abs(x) - (1.2 + .30 * (z + 28))) < .55) & up & (z < -14) & (z > -27)      # 鼻先から後ろ頭へ開く 2 本の筋
        col[m] = F[np.clip(lv[m] - 2, 0, 2)]
        lip = y < 11.2
        col[lip] = B[np.clip(lv[lip], 0, 2)]
    elif c.nm.startswith(('upper', 'fore')):
        q = (c.u + 40) % 3.6
        m = (np.abs(q - 1.8) < .5) & (c.n[1] > -.5)
        col[m] = F[np.clip(lv[m] - 2, 0, 2)]
    return col, glow


def pale(c):
    return c.R['be'][np.clip(c.coat.lv(c.p, c.X, c.n, c.d, c.fi, 4, .1, rim=.8), 0, 3)], None


def frill(c):
    lv = c.coat.lv(c.p, c.X, c.n, c.d, c.fi, 3, .05, rim=.8)
    ray = (np.floor(c.X[:, 2] * 2) % 4 == 0) & (c.nm.startswith('frill'))
    return c.R['fr'][np.clip(lv - ray, 0, 2)], None


def cloth(c):
    R = c.R['cl']
    lv = np.clip(c.coat.lv(c.p, c.X, c.n, c.d, c.fi, 3, .02), 0, 2)
    col = R[lv]
    if c.nm == 'cloth':
        col[c.d < .5] = c.R['me'][1]
        z = c.X[:, 2] - .4
        m = np.abs(np.abs((np.abs(c.X[:, 0]) % 3.0) - 1.5) + np.abs(z) - 3.0) < .3
        col[m] = c.R['me'][2]
        dot = (np.hypot((np.abs(c.X[:, 0]) % 3.0) - 1.5, np.abs(z) - 3.6) < .5)
        col[dot] = c.R['me'][1]
    else:
        spiral = (np.abs(c.n[0]) > .8) & (np.floor(np.hypot(c.X[:, 1] - 16.4, c.X[:, 2] - 9.6) * 2) % 2 == 0)
        col[spiral] = R[0]
    return col, None


def eye(c):
    x, y, z = c.X.T
    Gm = c.R['gl']
    col = np.repeat(Gm[1:2], c.k, 0)
    r = np.hypot(y - 16.1, (z + 21.0) * .9)
    col[r > 1.0] = Gm[0]
    pup = (np.abs(z + 21.0) < .30) & (r < 1.2)
    rim = r > 1.5
    col[pup | rim] = c.R['sk'][0]
    hi = (np.abs(y - 16.9) < .28) & (np.abs(z + 21.6) < .28)
    col[hi] = Gm[2]
    return col, ~(pup | rim)


def painter_for(pal, stage=None):
    return T.painter(lambda: _C[0], pal, dict(sk=skin, be=pale, fr=frill, cl=cloth, le=T.leather('me'), me=T.metal(), ey=eye, no=lambda c: (np.repeat(c.R['sk'][:1], c.k, 0), None)))
