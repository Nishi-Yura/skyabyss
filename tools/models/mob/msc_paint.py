# -*- coding: utf-8 -*-
"""雷の雛の絵（12/23）。青灰の羽並み、白い顔と胸、濃紺の風切り羽、芥子色の巻き布。光は冠羽の稲妻だけ。skinkit の陰（petkit.Coat）。"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import msc_gen as G  # noqa: E402
import petkit as T  # noqa: E402

PICK = STAGE = 1
PALETTES = {
    1: {'name': '1 青灰の羽・白い顔・稲妻の冠',
        'fe': [(40, 52, 76), (58, 74, 102), (82, 104, 134), (112, 138, 168), (150, 174, 198)],
        'wh': [(134, 150, 174), (186, 200, 214), (226, 232, 238), (248, 250, 252)],
        'wf': [(22, 30, 50), (36, 48, 74), (56, 74, 106), (86, 110, 146)],
        'bk': [(140, 92, 28), (198, 146, 44), (234, 192, 80), (250, 226, 138)],
        'le': [(44, 26, 18), (70, 42, 28), (102, 66, 42), (138, 96, 62)],
        'cl': [(34, 42, 78), (50, 64, 112), (74, 94, 150)],
        'ta': [(24, 22, 30), (54, 52, 62)],
        'gl': [(131, 197, 255), (184, 226, 255), (232, 247, 255)]},
}
PALETTES[1].update(fl=PALETTES[1]['fe'], cr=PALETTES[1]['wf'], sc=PALETTES[1]['bk'], ey=PALETTES[1]['wf'])
_C = [None]


def prepare(parts):
    _C[0] = T.Coat(parts)


def down(c):
    """綿羽: 大きめの羽並み。顔・胸・腹は白。"""
    R, W = c.R['fe'], c.R['wh']
    x, y, z = c.X.T
    j = c.coat.tuft(c.u, c.v, .7)
    lv = c.coat.lv(c.p, c.X, c.n, c.d, c.fi, 5, .06)
    e, yy, ins = c.coat.scallop(c.u, c.v, 2.8, 3.2)
    ln = (e < .3) & (np.abs(c.n[1]) < .9)
    v = lv - (ln & (lv > 0) & (lv < 4))
    col = R[v]
    white = np.zeros(c.k, bool)
    if c.nm == 'skull':
        face = np.hypot(np.abs(x) - 2.9, (y - 29.6) * .95) + .25 * j
        white = (z < -15.4) & (face < 5.0) & (y < 33.6 + .3 * j)
        cap = (np.abs(x) < 1.5 + .3 * j) & (y > 31.4) & (z < -14)
        white &= ~cap
        col[cap] = c.R['wf'][np.clip(lv[cap] - 1, 0, 3)]
    elif c.nm == 'torso':
        white = (y < 13.2 + 1.1 * j + .25 * np.maximum(z + 4, 0)) | ((z < -11.0 - .8 * j) & (y < 22))
    elif c.nm.startswith('thigh'):
        white = y < 8.4 + .8 * j
    if white.any():
        w4 = np.clip(lv - 1 + (c.n[1] > -.2), 0, 3)
        w4 = w4 - (ln & (w4 > 1))
        col[white] = W[w4[white]]
    return col, None


def tuftw(c):
    lv = c.coat.lv(c.p, c.X, c.n, c.d, c.fi, 4, .22, .35)
    return c.R['wh'][np.clip(lv, 0, 3)], None


def quill(c):
    """風切り羽・雨覆い: 羽軸の線と、先の白い縁。"""
    R = c.R[c.p.mat]
    st = len(R)
    lv = c.coat.lv(c.p, c.X, c.n, c.d, c.fi, st, .02)
    rib = np.abs(c.v) < 0
    V = (c.p.V - c.p.V.mean(0)) @ c.coat.fr[id(c.p)][1]
    root = P0(c)
    t = np.abs(c.u - root) / (V.max() - V.min())
    barb = np.floor((c.u + np.abs(c.d) * .8) * 1.0) % 3 == 0
    v = lv - (barb & (c.d > .45))
    col = R[np.clip(v, 0, st - 1)]
    tip = t > .84
    col[tip] = c.R['wh'][np.clip(lv[tip], 0, 2)]
    mid = (t > .74) & ~tip
    col[mid] = c.R['wf'][0]
    return col, None


def P0(c):
    """羽の根元の u（最初の輪の側）"""
    fr = c.coat.fr[id(c.p)]
    return float((c.p.V[:6].mean(0) - fr[0]) @ fr[1])


def scarf(c):
    R = c.R['bk']
    lv = np.clip(c.coat.lv(c.p, c.X, c.n, c.d, c.fi, 4, .02), 0, 3)
    col = R[lv]
    if c.nm.startswith('scarf_e'):
        fr = c.coat.fr[id(c.p)]
        a = float((c.p.V[-7:].mean(0) - fr[0]) @ fr[1])
        t = np.abs(c.u - a)
        band = ((t > 1.2) & (t < 1.9)) | ((t > 2.6) & (t < 3.2))
        col[band] = c.R['cl'][np.clip(lv[band], 0, 2)]
        fr_ = (t < .7) & (np.floor(c.v * 2) % 2 == 0)
        col[fr_] = R[0]
    elif c.nm == 'scarf':
        fold = np.abs((c.X[:, 1] + .22 * c.X[:, 2] + .5 * np.sin(c.X[:, 0] * .8)) % 1.9 - .95) < .26
        col[fold] = R[np.clip(lv[fold] - 1, 0, 3)]
    return col, None


def beak(c):
    R = c.R['bk']
    lv = c.coat.lv(c.p, c.X, c.n, c.d, c.fi, 4, .1)
    if c.nm.startswith(('shank', 'toe')):
        lv = lv - ((np.floor(c.u * 2) % 3 == 0) & (lv > 0))
    col = R[lv]
    if c.nm == 'beak':
        nos = (np.abs(np.abs(c.X[:, 0]) - 1.2) < .35) & (np.abs(c.X[:, 1] - 29.9) < .4) & (np.abs(c.X[:, 2] + 22.4) < .5)
        col[nos] = c.R['ta'][0]
    return col, None


def cloth(c):
    R = c.R['cl']
    lv = np.clip(c.coat.lv(c.p, c.X, c.n, c.d, c.fi, 3, .0), 0, 2)
    col = R[lv]
    col[c.d < .5] = c.R['bk'][1]
    z = c.X[:, 2]
    zig = np.abs(np.abs((c.v % 3.0) - 1.5) + c.u % 3.2 - 1.6) < .28
    m = zig & (c.d > 1.2)
    col[m] = R[np.clip(lv[m] + 1, 0, 2)]
    return col, None


def eye(c):
    s = np.sign(c.p.V[:, 0].mean())
    x, y, z = c.X.T
    col = np.repeat(c.R['wf'][:1], c.k, 0)
    fx = x * s - 4.9
    col[(y < 29.9)] = c.R['wf'][2]
    col[np.hypot(fx + .1, y - 30.4) < 1.0] = c.R['wf'][0]
    col[np.hypot(fx + .5, y - 31.6) < .55] = c.R['wh'][3]
    return col, None


def painter_for(pal, stage=None):
    return T.painter(lambda: _C[0], pal, dict(fe=down, wh=tuftw, wf=quill, fl=quill, sc=scarf, bk=beak, cl=cloth, le=T.leather('bk'), ey=eye))
