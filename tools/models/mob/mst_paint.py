# -*- coding: utf-8 -*-
"""殻の亀の絵（12/23）。甲板は 1 枚ずつ年輪の筋と放射の焦げ茶、肌は海の青緑。光は苔の胞子だけ。skinkit の陰（petkit.Coat）。"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mst_gen as G  # noqa: E402
import petkit as T  # noqa: E402

PICK = STAGE = 1
PALETTES = {
    1: {'name': '1 飴色の甲板・青緑の肌',
        'sh': [(38, 28, 27), (62, 44, 35), (98, 70, 44), (142, 104, 58), (186, 146, 82), (220, 190, 126)],
        'sk': [(24, 44, 48), (38, 66, 66), (58, 92, 84), (88, 122, 104), (128, 154, 126)],
        'pl': [(92, 84, 66), (140, 130, 98), (188, 178, 138), (222, 214, 178)],
        'cl': [(28, 48, 74), (44, 74, 106), (72, 110, 140), (206, 196, 160)],
        'le': [(44, 28, 22), (74, 46, 32), (110, 72, 46), (146, 104, 68)],
        'mo': [(38, 62, 34), (62, 92, 42), (98, 130, 56)],
        'me': [(44, 48, 54), (80, 86, 92), (132, 138, 140)],
        'gl': [(176, 224, 108), (220, 246, 160)]},
}
PALETTES[1].update(se=PALETTES[1]['sh'][:2], bk=PALETTES[1]['pl'], ro=PALETTES[1]['pl'], wd=PALETTES[1]['le'], ey=PALETTES[1]['sh'])
_C = [None]


def prepare(parts):
    _C[0] = T.Coat(parts)


def shell(c):
    R = c.R['sh']
    lv = c.coat.lv(c.p, c.X, c.n, c.d, c.fi, 5, .05)
    if c.nm not in G.SCUTES:
        return R[np.clip(lv + 1, 1, 5)], None
    z0, z1, a0, a1 = G.SCUTES[c.nm]
    z = c.X[:, 2]
    w, yt, yb, yc, _ = np.array([G.BODY.at(t) for t in z]).T
    ang = np.degrees(np.arctan2((c.X[:, 1] - yc) / (yt - yc + 1.5), c.X[:, 0] / (w + 1.5)))
    ang = np.where((a1 > 180) & (ang < 0), ang + 360, ang)
    lo, hi = a0, a1
    if c.nm.startswith('marg'):                               # 縁の板は体に隠れる側へは輪を回さない
        lo, hi = (a0, a1 + 40) if c.nm[5] == 'l' else (a0 - 40, a1)
    rad = np.radians(1) * np.hypot(c.X[:, 0], c.X[:, 1] - yc)
    e = np.minimum(np.minimum(z - z0, z1 - z), np.minimum(ang - lo, hi - ang) * rad)      # 板の縁からの距離（単位）
    e = e + .25 * c.coat.tuft(z, ang * rad, .9)
    base = np.select([e < .7, e < 2.0, e < 3.4], [2, 2, 3], 4)
    v = base + np.clip(lv - 3, -2, 1)
    v = np.where(((e > 1.75) & (e < 2.25)) | ((e > 3.2) & (e < 3.7)), v - 1, v)            # 年輪の溝 2 本
    v = np.where(c.d < .45, v + (1 if c.n[1] > .1 else -1), v)
    return R[np.clip(v, 0, 5)], None


def skin(c):
    R = c.R['sk']
    lv = c.coat.lv(c.p, c.X, c.n, c.d, c.fi, 5, .05)
    big = c.nm.startswith(('upper', 'lower'))
    e, yy, ins = c.coat.scallop(c.u, c.v, 2.0 if big else 1.5, 2.0 if big else 1.5)
    v = lv - ((e < .28) & (lv < 3) & (lv > 0))
    if c.nm == 'neck':
        v = lv - (np.abs((c.X[:, 2] + .25 * np.abs(c.X[:, 0])) % 2.0 - 1.0) < .28) * 1   # 首のしわ
        v = np.where(c.n[1] < -.4, v + 1, v)
    if c.nm == 'skull':
        m = np.abs(c.X[:, 1] - (18.6 + .28 * (c.X[:, 2] + 25))) < .5                       # 目の後ろの淡い筋
        v = np.where(m & (c.X[:, 2] > -24.2), 4, v)
    return R[np.clip(v, 0, 4)], None


def plates(c):
    R = c.R['pl']
    lv = c.coat.lv(c.p, c.X, c.n, c.d, c.fi, 4, .02)
    if c.nm == 'plastron':
        s = (np.abs(c.X[:, 0]) < .26) | (np.abs(c.X[:, 2] % 5.0 - 2.5) < .26)
        lv = lv - s
    return R[np.clip(lv, 0, 3)], None


def rope(c):
    lv = c.coat.lv(c.p, c.X, c.n, c.d, c.fi, 4, .05)
    if c.nm.startswith(('coil', 'lash')):
        a = np.arctan2(c.X[:, 1] - c.p.V[:, 1].mean(), c.X[:, 2] - c.p.V[:, 2].mean())
        tw = np.floor(a * (7 if c.nm[0] == 'c' else 3) + c.X[:, 0] * 1.4) % 2 == 0
    else:
        tw = np.floor(c.X[:, 1] * 1.3 + c.X[:, 2] * 1.3) % 2 == 0
    return c.R['pl'][np.clip(lv - tw, 0, 3)], None


def cloth(c):
    R = c.R['cl']
    lv = np.clip(c.coat.lv(c.p, c.X, c.n, c.d, c.fi, 4, 0), 0, 2)
    col = R[lv]
    x, z = c.X[:, 0], c.X[:, 2]
    wave = np.abs((z + .9 * np.sin(x * 1.1)) % 2.6 - 1.3) < .27      # 青海波の筋
    col[wave & (c.d > .9)] = R[np.clip(lv[wave & (c.d > .9)] + 1, 0, 2)]
    col[c.d < .5] = R[3]
    return col, None


def moss(c):
    return c.R['mo'][c.coat.lv(c.p, c.X, c.n, c.d, c.fi, 3, .1, .9, w=.4)], None


def wood(c):
    lv = c.coat.lv(c.p, c.X, c.n, c.d, c.fi, 4, .1)
    gr = np.floor(c.v * 2) % 4 == 0
    return c.R['le'][np.clip(lv - gr, 0, 3)], None


def eye(c):
    y, z = c.X[:, 1], c.X[:, 2]
    r = np.hypot(y - 18.9, z + 25.2)
    col = np.repeat(c.R['sh'][4:5], c.k, 0)
    col[(r < .5) | (r > .85)] = c.R['sh'][0]
    col[(np.abs(y - 19.3) < .26) & (np.abs(z + 25.5) < .26)] = c.R['pl'][3]
    return col, None


def painter_for(pal, stage=None):
    return T.painter(lambda: _C[0], pal, dict(sh=shell, sk=skin, pl=plates, ro=rope, cl=cloth, mo=moss, wd=wood, le=T.leather('pl'), me=T.metal(), ey=eye,
                                              se=lambda c: (np.repeat(c.R['sh'][1:2], c.k, 0), None), bk=plates))
