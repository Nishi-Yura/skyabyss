# -*- coding: utf-8 -*-
"""炉の狐の絵（12/23）。煉瓦色の毛に濃い背、白い襟と頬、黒い足袋。尾の先へ向けて橙→灼けた黄に変わり、先だけ光る。skinkit の陰（petkit.Coat）。"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mef_gen as G  # noqa: E402
import petkit as T  # noqa: E402

PICK = STAGE = 1
PALETTES = {
    1: {'name': '1 煉瓦色の毛・灼けた尾',
        'fu': [(72, 28, 18), (112, 42, 20), (156, 60, 24), (194, 82, 32), (224, 118, 56)],
        'cr': [(134, 116, 108), (186, 170, 156), (224, 214, 200), (246, 240, 228)],
        'so': [(20, 15, 18), (36, 28, 32), (58, 46, 48)],
        'le': [(38, 26, 26), (62, 44, 40), (94, 68, 56), (132, 98, 74)],
        'cl': [(34, 38, 52), (50, 56, 74), (74, 82, 104)],
        'me': [(58, 52, 56), (104, 92, 88), (168, 148, 126)],
        'gl': [(238, 150, 60), (252, 204, 100), (255, 238, 176)]},
}
PALETTES[1].update(tf=PALETTES[1]['fu'], no=PALETTES[1]['so'], ey=PALETTES[1]['gl'])
_C = [None]


def prepare(parts):
    _C[0] = T.Coat(parts)


def fur(c):
    R, W, S = c.R['fu'], c.R['cr'], c.R['so']
    x, y, z = c.X.T
    j = c.coat.tuft(c.u, c.v, .5)
    lv = c.coat.lv(c.p, c.X, c.n, c.d, c.fi, 5, .04, .4)
    col = R[lv]
    white = np.zeros(c.k, bool)
    dark = np.zeros(c.k, bool)
    if c.nm == 'torso':
        dark = (np.abs(x) < 1.7 + .5 * j) & (c.n[1] > .3)                         # 背の濃い筋
        white = (y < 15.6 + .9 * j + .10 * (z + 6)) | ((z < -12.4 - .6 * j) & (y < 24.0))
    elif c.nm == 'neck':
        dark = (np.abs(x) < 1.5 + .5 * j) & (c.n[1] > .2) & (z > -14.5)
        white = (z < -13.0 + (y - 24) * -.55 + .6 * j) & (y < 28.5)
    elif c.nm == 'skull':
        white = (y < 28.9 + .3 * j - .10 * (z + 20)) & (z < -15.4)
        dark = (np.abs(np.abs(x) - 1.35 - .20 * (z + 24)) < .42) & (z > -24.6) & (z < -20.4) & (y > 28.9)      # 鼻筋の両脇の線
    elif c.nm.startswith('ear'):
        dark = y > 36.6 + .7 * j
    elif c.nm.startswith('upper'):
        dark = y < 11.6 + .9 * j
        col[dark] = S[np.clip(lv[dark] - 1, 0, 2)]
        return col, None
    if c.nm.startswith('ear'):
        col[dark] = S[np.clip(lv[dark] - 1, 0, 2)]
    else:
        col[dark] = R[np.clip(lv[dark] - 1, 0, 1)]
    if white.any():
        col[white] = W[np.clip(lv[white] - 1 + (c.n[1] > -.5), 0, 3)]
    return col, None


def tail(c):
    """根元 煉瓦 → 橙 → 灼けた黄。境目は炎の舌の山形。"""
    R, Gm = c.R['fu'], c.R['gl']
    x, y, z = c.X.T
    j = c.coat.tuft(c.u, c.v, .8)
    lv = c.coat.lv(c.p, c.X, c.n, c.d, c.fi, 5, .02, .3)
    col = R[lv]
    k = c.nm.split('_')[1][0]
    y0 = 40.6 if k == 'c' else 35.2
    h = y + 1.5 * j - y0
    if c.nm.startswith('tail') and not c.nm.endswith('2'):
        return col, None
    hot = h > 0
    col[hot] = R[np.clip(lv[hot] + 1, 2, 4)]
    a = h > 3.4
    col[a] = Gm[0]
    b = h > 6.2
    col[b] = Gm[1]
    w = h > 9.4
    col[w] = Gm[2]
    return col, a


def cream(c):
    lv = c.coat.lv(c.p, c.X, c.n, c.d, c.fi, 4, .18, .35)
    if c.nm.startswith('earin'):
        lv = np.clip(lv - (c.d > .5), 0, 3)
    return c.R['cr'][lv], None


def sock(c):
    lv = c.coat.lv(c.p, c.X, c.n, c.d, c.fi, 3, .12, .3)
    col = c.R['so'][lv]
    if c.nm.startswith('lower'):
        j = c.coat.tuft(c.u, c.v, .5)
        top = c.X[:, 1] > 9.6 + .9 * j
        col[top] = c.R['fu'][np.clip(lv[top], 0, 2)]
    return col, None


def cloth(c):
    R, B = c.R['cl'], c.R['cr']
    lv = np.clip(c.coat.lv(c.p, c.X, c.n, c.d, c.fi, 3, 0), 0, 2)
    col = R[lv]
    e = c.d
    col[e < .5] = B[1]
    q = np.abs(((c.X[:, 2] + .6) % 2.6) - 1.3) + np.abs((np.abs(c.X[:, 0]) * .7 + c.X[:, 1]) - 21.6)     # 裾の菱の並び
    m = q < .95
    col[m] = c.R['gl'][0]
    return col, None


def eye(c):
    x, y, z = c.X.T
    col = np.repeat(c.R['gl'][1:2], c.k, 0)
    pup = np.abs(z + 20.5) < .28
    rim = np.hypot(y - 30.6, (z + 20.3) * .8) > .78
    col[pup | rim] = c.R['so'][0]
    return col, ~(pup | rim)


def painter_for(pal, stage=None):
    return T.painter(lambda: _C[0], pal, dict(fu=fur, tf=tail, cr=cream, so=sock, cl=cloth, le=T.leather('cr'), me=T.metal(), ey=eye, no=lambda c: (c.R['so'][np.clip(c.coat.lv(c.p, c.X, c.n, c.d, c.fi, 3, .2), 0, 2)], None)))
