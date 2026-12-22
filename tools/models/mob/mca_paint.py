# -*- coding: utf-8 -*-
"""幌の荷車の絵（12/23）。板は 1 枚ずつ明るさが違い、釘と木目が少し。生成りの幌に縫い目と朱の縁。馬は鹿毛（白い流星）と青鹿毛（額の星）。光は灯りだけ。skinkit の陰（petkit.Coat）。"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mca_gen as G  # noqa: E402
import petkit as T  # noqa: E402

PICK = STAGE = 1
ATLAS = (1024, 1024)
PALETTES = {
    1: {'name': '1 茶の板・鹿毛と青鹿毛',
        'wd': [(52, 32, 24), (80, 51, 32), (112, 75, 44), (146, 102, 60), (178, 132, 82)],
        'hr': [(40, 20, 18), (66, 32, 22), (98, 48, 27), (132, 70, 36), (166, 100, 56)],
        'mn': [(16, 13, 17), (32, 26, 30), (54, 44, 46)],
        'cv': [(142, 126, 104), (190, 176, 148), (224, 214, 188), (244, 238, 220)],
        'hn': [(94, 28, 32), (138, 42, 42), (180, 68, 58)],
        'me': [(116, 80, 38), (184, 140, 66), (232, 198, 112)],
        'ir': [(24, 24, 32), (44, 45, 56), (78, 80, 92)],
        'gl': [(246, 186, 80), (252, 214, 124), (255, 240, 184)]},
}
PALETTES[1].update(dk=PALETTES[1]['wd'][:3], le=PALETTES[1]['hr'][:4], so=PALETTES[1]['cv'], ey=PALETTES[1]['mn'])
_C = [None]


def prepare(parts):
    _C[0] = T.Coat(parts)


def wood(c):
    R = c.R['wd']
    lv = c.coat.lv(c.p, c.X, c.n, c.d, c.fi, 5, -.02, rim=.7)
    seed = sum(map(ord, c.nm)) % 3
    x, y, z = c.X.T
    if c.nm.startswith(('side', 'back_', 'front', 'floor', 'benchbox', 'dash', 'backrest')):
        lv = lv + (0, -1, 0)[seed] + 0
        along, across = (z, y) if c.nm.startswith(('side', 'floor')) else (x, y if not c.nm.startswith('dash') else y)
        if c.nm.startswith('floor'):
            across = x
            lv = lv - (np.floor(x + 30) % 4 == 0)
        gr = (np.floor(across * 2 + seed) % 4 == 1) & (((along + seed * 5) % 9.0) < 5.0) & (c.d > .5)
        lv = lv - gr
        col = R[np.clip(lv, 0, 4)]
        nail = (np.abs((along + 1.0) % 10.4 - 5.2) < .28) & (np.abs(c.d - 1.3) < .3)
        col[nail] = c.R['ir'][1]
        return col, None
    if c.nm.startswith('rim'):
        o = c.p.V.mean(0)
        a = np.arctan2(y - o[1], z - o[2])
        lv = lv - (np.abs((a / np.pi * 4 + .1) % 1 - .5) > .44)
    elif c.nm == 'barrel':
        o = c.p.V.mean(0)
        a = np.arctan2(z - o[2], x - o[0])
        lv = lv - (np.abs((a / np.pi * 5) % 1 - .5) > .40)
    return R[np.clip(lv, 0, 4)], None


def dark(c):
    return c.R['wd'][np.clip(c.coat.lv(c.p, c.X, c.n, c.d, c.fi, 3, .02, rim=.8), 0, 2)], None


def canvas(c):
    R, H = c.R['cv'], c.R['hn']
    x, y, z = c.X.T
    lv = c.coat.lv(c.p, c.X, c.n, c.d, c.fi, 4, .06, ao=.6)
    inner = np.hypot(x / 13.2, np.maximum(y - 29.4, 0) / 15.2) < .945
    lv = np.where(inner, np.clip(lv, 0, 1), lv)
    seam = np.abs((z - 16.4) % 5.9 - 0) < .28
    lv = np.where(seam & ~inner, lv - 1, lv)
    col = R[np.clip(lv, 0, 3)]
    stitch = (np.abs((z - 16.4) % 5.9 - .9) < .25) & (np.floor(y * 1.0 + np.abs(x)) % 2 == 0) & ~inner
    col[stitch] = R[np.clip(lv[stitch] - 1, 0, 3)]
    hem = (y < 31.0) | (z < 17.4) | (z > 39.0)                       # 朱の縁
    col[hem] = H[np.clip(lv[hem] - 1, 0, 2)]
    ln = ((y > 31.4) & (y < 31.9)) | ((z > 17.9) & (z < 18.4)) | ((z > 38.0) & (z < 38.5))
    col[ln & ~hem] = H[1]
    patch = (np.abs(z - 30.6) < 1.7) & (np.abs(y - 37.4) < 1.7) & (x > 0) & ~inner        # 当て布
    col[patch] = c.R['me'][np.clip(lv[patch] - 1, 0, 1)]
    ed = patch & ((np.abs(np.abs(z - 30.6) - 1.45) < .3) | (np.abs(np.abs(y - 37.4) - 1.45) < .3))
    col[ed] = R[3]
    return col, None


def horse(c):
    R, W, M = c.R['hr'], c.R['cv'], c.R['mn']
    a = c.nm.startswith('a_')
    x, y, z = c.X.T
    x = x - (8.8 if a else -8.8)
    j = c.coat.tuft(c.u, c.v, .5)
    lv = c.coat.lv(c.p, c.X, c.n, c.d, c.fi, 5, .06, .22)
    nm = c.nm[2:]
    if not a:                                                         # 青鹿毛: 黒に近い茶
        R = np.stack([M[0], M[1], c.R['hr'][0], c.R['hr'][1], c.R['hr'][2]])
    col = R[lv]
    dk = np.zeros(c.k, bool)
    if nm.startswith(('flo', 'blo')):
        dk = y < 13.0 + .7 * j
    elif nm.startswith(('fup', 'bup')):
        dk = y < 12.6 + .8 * j
    elif nm.startswith('ear'):
        dk = (y > 42.0)
    elif nm in ('skull', 'jaw'):
        dk = (z < -48.6 + .3 * j)
        bl = (np.abs(x) < (1.0 + .10 * np.abs(z + 43))) & (c.n[1] > -.1) & (z < -42.4) if a else (np.hypot(x, (z + 44.6) * .8) < 1.2) & (c.n[1] > 0)
        col[dk] = M[np.clip(lv[dk] - 1, 0, 2)]
        if nm == 'skull':
            col[bl] = W[np.clip(lv[bl], 1, 3)]
        return col, None
    elif nm == 'torso' and not a:
        for (qx, qy, qz, r) in ((5, 25, -17, 1.0), (5, 27.6, -12.6, 1.2), (5, 23.4, -13.4, .9), (5, 24.4, -28.2, .9), (5, 21.6, -20.2, .8), (5, 28.0, -28.6, .9)):      # 銭形の斑
            m = np.hypot(y - qy, z - qz) < r
            m &= np.abs(x) > 3
            col[m] = R[np.clip(lv[m] + 1, 0, 4)]
    col[dk] = M[np.clip(lv[dk] - 1, 0, 2)]
    return col, None


def hair(c):
    return c.R['mn'][np.clip(c.coat.lv(c.p, c.X, c.n, c.d, c.fi, 3, .12, .5), 0, 2)], None


def sock(c):
    j = c.coat.tuft(c.u, c.v, .5)
    lv = c.coat.lv(c.p, c.X, c.n, c.d, c.fi, 4, .18, .4)
    col = c.R['cv'][lv]
    top = c.X[:, 1] > 6.0 + .8 * j
    col[top] = c.R['mn'][1]
    return col, None


def harness(c):
    R, M = c.R['hn'], c.R['me']
    lv = np.clip(c.coat.lv(c.p, c.X, c.n, c.d, c.fi, 3, .06, rim=.7), 0, 2)
    col = R[lv]
    if c.nm.endswith('collar'):
        q = c.p.V.mean(0)
        a = np.arctan2(c.X[:, 1] - q[1], c.X[:, 0] - q[0])
        col[np.abs((a / np.pi * 7) % 1 - .5) > .42] = R[0]
    elif c.nm == 'rug':
        z = c.X[:, 2]
        for z0 in (13.6, 18.4, 19.6, 24.2):
            col[np.abs(z - z0) < .3] = c.R['cv'][2]
        end = np.abs(c.n[2]) > .8
        if end:
            r = np.hypot(c.X[:, 0] + 16.0, c.X[:, 1] - 23.4)
            col[np.floor(r * 2) % 2 == 0] = R[0]
    elif c.nm.endswith('pad'):
        col[c.d < .5] = M[1]
    return col, None


def eye(c):
    col = np.repeat(c.R['mn'][:1], c.k, 0)
    if 'eye' in c.nm:
        q = c.p.V.mean(0)
        col[(np.abs(c.X[:, 1] - q[1] - .35) < .28) & (np.abs(c.X[:, 2] - q[2] + .3) < .28)] = c.R['cv'][3]
    return col, None


def painter_for(pal, stage=None):
    return T.painter(lambda: _C[0], pal, dict(wd=wood, dk=dark, cv=canvas, hr=horse, mn=hair, so=sock, hn=harness, ey=eye, le=T.leather('me'), me=T.metal(), ir=T.metal()))
