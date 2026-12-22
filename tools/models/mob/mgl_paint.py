# -*- coding: utf-8 -*-
"""大トカゲの絵（12/23）。苔の緑の鱗に濃い山形の帯、黄土の腹と喉。棘と眉は骨の色。光は目だけ。skinkit の陰（petkit.Coat）。"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mgl_gen as G  # noqa: E402
import petkit as T  # noqa: E402

PICK = STAGE = 1
PALETTES = {
    1: {'name': '1 苔の鱗・黄土の腹',
        'sc': [(19, 32, 26), (31, 51, 34), (50, 76, 42), (78, 106, 52), (114, 138, 68), (156, 170, 92)],
        'be': [(98, 74, 40), (146, 112, 56), (190, 154, 80), (220, 194, 122)],
        'ri': [(78, 62, 46), (130, 108, 74), (186, 164, 116), (226, 210, 164)],
        'le': [(40, 25, 18), (68, 42, 27), (102, 66, 40), (138, 95, 58)],
        'cl': [(72, 34, 26), (110, 54, 34), (152, 84, 46), (196, 128, 72)],
        'me': [(52, 54, 62), (96, 100, 108), (154, 158, 162)],
        'ey': [(16, 16, 12), (236, 176, 48), (255, 224, 116)]},
}
PALETTES[1].update(te=PALETTES[1]['ri'], ro=PALETTES[1]['be'], no=PALETTES[1]['sc'])
_C = [None]


def prepare(parts):
    _C[0] = T.Coat(parts)


def scales(c):
    R, B = c.R['sc'], c.R['be']
    x, y, z = c.X[:, 0], c.X[:, 1], c.X[:, 2]
    e, yy, ins = c.coat.scallop(c.u, c.v, 1.5, 1.5)
    lv = c.coat.lv(c.p, c.X, c.n, c.d, c.fi, 5, .05)
    line = (e < .3) & (lv < 4)
    limb = c.nm.startswith(('upper', 'fore', 'toe'))
    if limb:
        band = np.abs(((c.u + 40) / 3.6) % 1 - .5) < .13
        belly = np.zeros(c.k, bool)
    else:
        # 背から脇へ下りて前へ尖る山形の帯
        h = np.abs(x)
        q = ((z + 60 - .55 * h) / 5.2) % 1
        w = .24 - .012 * h
        band = (np.abs(q - .5) < w) & (c.n[1] > -.35)
        belly = (c.n[1] < -.30) if c.nm != 'skull' else (y < 21.6)
        if c.nm == 'skull':
            stripe = np.abs(y - (24.1 + (z + 26.6) * .10)) < .75
            band = (stripe & (np.abs(x) > 2.6) & (z > -31)) | ((np.abs(h - 1.7) < .5) & (c.n[1] > .4) & (z > -32))
    v = lv + 1 - line * 1
    v = np.where(band, np.minimum(v - 2, 2), v)
    edge = band & ~line & (lv >= 3)
    col = R[np.clip(v, 0, 5)]
    col[edge] = R[1]
    if belly.any():
        plate = (np.floor((z if not c.nm.startswith('tail') else z) * 2) % 4 == 0)     # 腹の横板
        col[belly] = B[np.clip(lv[belly] - 0 - plate[belly], 0, 3)]
    return col, None


def belly(c):
    B = c.R['be']
    lv = c.coat.lv(c.p, c.X, c.n, c.d, c.fi, 4, .08)
    if c.nm == 'dewlap':
        ray = (np.floor((c.X[:, 2] - .5 * (c.X[:, 1] - 17)) * 2) % 5 == 0)
        lv = lv - ray
    elif c.nm == 'jaw':
        lip = c.X[:, 1] > 20.4 + .0 * c.u
        col = B[np.clip(lv, 0, 3)]
        col[lip] = c.R['sc'][1]
        return col, None
    return B[np.clip(lv, 0, 3)], None


def ridge(c):
    R = c.R['ri']
    lv = c.coat.lv(c.p, c.X, c.n, c.d, c.fi, 4, .05)
    col = R[lv]
    base = c.u > np.max((c.p.V - c.p.V.mean(0)) @ c.coat.fr[id(c.p)][1]) - (1.4 if c.nm.startswith('comb') else .5)
    col[base] = c.R['sc'][np.clip(lv[base] + 1, 0, 5)]
    return col, None


def rope(c):
    lv = c.coat.lv(c.p, c.X, c.n, c.d, c.fi, 4, .05)
    a = np.arctan2(c.X[:, 1] - c.p.V[:, 1].mean(), c.X[:, 2] - c.p.V[:, 2].mean())
    tw = np.floor(a * 7 + c.X[:, 0] * 1.4) % 2 == 0
    return c.R['be'][np.clip(lv - tw, 0, 3)], None


def hide(c):
    R = c.R['cl']
    lv = c.coat.lv(c.p, c.X, c.n, c.d, c.fi, 4, 0)
    col = R[np.clip(lv, 0, 2)]
    z, a = c.X[:, 2] + 4.2, c.X[:, 1]
    col[np.abs(c.d - 1.0) < .28] = R[3]
    for y0 in (16.6 + 3.0, 16.6 + 1.6):
        zig = np.abs(a - y0 - .9 * (np.abs((z % 2.4) - 1.2) - .6)) < .28
        col[zig] = R[3] if y0 > 19 else R[0]
    return col, None


def eye(c):
    y, z = c.X[:, 1], c.X[:, 2]
    r = np.hypot(y - 24.0, z + 26.7)
    col = np.repeat(c.R['ey'][1:2], c.k, 0)
    col[r < .85] = c.R['ey'][2]
    pup = (np.abs(z + 26.7) < .28) & (r < 1.0)
    rim = r > 1.02
    col[pup | rim] = c.R['ey'][0]
    return col, ~(pup | rim)


def painter_for(pal, stage=None):
    return T.painter(lambda: _C[0], pal, dict(sc=scales, be=belly, ri=ridge, te=lambda c: (c.R['ri'][np.clip(c.coat.lv(c.p, c.X, c.n, c.d, c.fi, 4, .15), 1, 3)], None),
                                              ro=rope, cl=hide, le=T.leather('cl'), me=T.metal(), ey=eye, no=lambda c: (np.repeat(c.R['sc'][:1], c.k, 0), None)))
