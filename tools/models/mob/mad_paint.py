# -*- coding: utf-8 -*-
"""灰色の鹿の絵（12/23）。背は炭、脇は灰、腹と喉は灰白へ毛先で移る。光は背と首の燠の割れ目・角の先・目だけ。skinkit の陰（petkit.Coat）。"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mad_gen as G  # noqa: E402
import petkit as T  # noqa: E402

PICK = STAGE = 1
PALETTES = {
    1: {'name': '1 炭と灰・燠',
        'fu': [(24, 22, 25), (41, 38, 41), (64, 60, 61), (92, 87, 85), (124, 117, 112), (156, 149, 142)],
        'pe': [(112, 106, 104), (152, 146, 140), (190, 184, 175), (222, 217, 207)],
        'an': [(66, 56, 52), (112, 100, 88), (164, 152, 132), (212, 202, 180)],
        'hf': [(17, 15, 18), (33, 30, 33), (56, 51, 52)],
        'le': [(38, 25, 22), (62, 40, 31), (92, 61, 44), (126, 88, 62)],
        'cl': [(72, 26, 24), (116, 42, 30), (164, 66, 38), (206, 104, 56)],
        'me': [(92, 70, 40), (156, 122, 66), (214, 184, 118)],
        'gl': [(214, 92, 38), (244, 146, 62), (255, 208, 128)]},
}
PALETTES[1]['no'] = PALETTES[1]['hf']
_C = [None]


def prepare(parts):
    _C[0] = T.Coat(parts)


def fur(c):
    R, W, g = c.R['fu'], c.R['pe'], c.R['gl']
    x, y, z = np.abs(c.X[:, 0]), c.X[:, 1], c.X[:, 2]
    j = c.coat.tuft(c.u, c.v)
    glow = np.zeros(c.k, bool)
    lv = c.coat.lv(c.p, c.X, c.n, c.d, c.fi, 5, .04, .4)          # 0..4
    tone = np.ones(c.k, int)                                    # 毛の色の帯: 0 = 炭、1 = 灰、2 = 淡い灰
    if c.nm == 'torso':
        t = (y - 15.0) / 13.0 + .10 * j
        tone = np.where(t > .82, 0, np.where(t > .30, 1, 2))
        # 鹿の子: 脇に並ぶ淡い斑（背と平行な 2 列）
        for y0, off in ((24.6, 0.0), (22.0, 1.7)):
            q = (z + off) % 3.4 - 1.7
            m = (np.hypot(q * .9, y - y0 - .3 * np.sin(z)) < .72) & (z > -10) & (np.abs(c.n[0]) > .4)
            tone[m] = 3
        dist = np.min([T.seg(c.X, s) for s in G.CRACKS], 0)
    elif c.nm == 'neck':
        tone = np.where(c.n[2] + .35 * c.n[1] > .25 + .3 * j, 0, 1)
        dist = T.seg(c.X, G.NECKC)
    elif c.nm.startswith(('thigh', 'shin')):
        tone = np.where(y < 13.0 + 3.0 * j, 0, 1)
        band = (y < 4.7 + .5 * j) & (y > 2.9)                   # 球節の淡い輪
        tone[band] = 2
        tone[c.nm.startswith('thigh_b') & (z > 11.0 + j) & (y > 17)] = 2   # 尻の白
    elif c.nm == 'skull':
        tone = np.where((y > 35.4 + .6 * j) & (x < 1.7 + .5 * j) | (z < -26.6 + .6 * j), 0, 1)
        tone[(np.hypot(y - 35.6, z + 21.6) < 1.75) & (x > 1.6)] = 2
    elif c.nm.startswith('ear'):
        tone = np.where((c.n[2] < -.2) & (x < 6.4), 2, np.where(x > 6.0 + .6 * j, 0, 1))
    elif c.nm.startswith('lid'):
        tone[:] = 0
    col = np.where((tone == 0)[:, None], R[np.clip(lv - 1, 0, 2)], R[np.clip(lv + 1, 1, 4)])
    pale = tone == 2
    col[pale] = np.where((lv[pale] < 2)[:, None], R[4], W[np.clip(lv[pale] - 1, 0, 3)])
    col[tone == 3] = np.where((lv[tone == 3] < 2)[:, None], R[4], R[5])
    if c.nm in ('torso', 'neck'):
        core = dist < .34
        edge = (dist < .85) & ~core
        col[edge] = R[0]
        col[core] = g[np.clip((lv[core] + 1) // 2, 0, 2)]
        glow = core
    return col, glow


def pale(c):
    lv = c.coat.lv(c.p, c.X, c.n, c.d, c.fi, 4, .08, .5)
    return c.R['pe'][lv], None


def antler(c):
    R, g = c.R['an'], c.R['gl']
    lv = c.coat.lv(c.p, c.X, c.n, c.d, c.fi, 4, .05)
    col = R[lv]
    groove = (np.floor(c.v * 2) % 3 == 0) & (np.abs(c.v % 1.5) < .5)
    col[groove] = R[np.clip(lv[groove] - 1, 0, 3)]
    u = c.u - np.max((c.p.V - c.p.V.mean(0)) @ c.coat.fr[id(c.p)][1])
    end = c.p.V[-1]
    r = np.linalg.norm(c.X - end, axis=1)
    hot = r < 1.5
    warm = (r < 2.4) & ~hot
    if c.nm.startswith('burr'):
        hot[:] = warm[:] = False
    col[warm] = R[0]
    col[hot] = g[np.where(r[hot] < .8, 2, 1)]
    return col, hot


def felt(c):
    R = c.R['cl']
    if c.nm == 'felt':
        W = c.R['fu']
        lv = c.coat.lv(c.p, c.X, c.n, c.d, c.fi, 4, 0)
        col = W[np.clip(lv + 1, 1, 5)]
        hem = np.abs(c.d - 1.0) < .28
        col[hem | (c.d < .5)] = R[np.clip(lv[hem | (c.d < .5)], 0, 3)]
        z = c.X[:, 2] - 1.7
        y = c.X[:, 1]
        m = (np.abs(np.abs(z) + (y - 19.4) * .55 - 1.4) < .28) & (y < 23) & (c.d > 1.4)   # 裾の山形の刺し縫い
        col[m] = R[3]
        return col, None
    lv = c.coat.lv(c.p, c.X, c.n, c.d, c.fi, 4, .05, .6)
    return R[lv], None


def eye(c):
    y, z = c.X[:, 1], c.X[:, 2]
    col = np.repeat(c.R['gl'][1:2], c.k, 0)
    pup = np.hypot((y - 35.7) * 1.6, z + 21.8) < .55
    rim = np.hypot(y - 35.7, z + 21.6) > .78
    col[rim] = c.R['fu'][0]
    col[pup] = c.R['fu'][0]
    return col, ~(pup | rim)


def painter_for(pal, stage=None):
    pal = dict(pal, ey=pal['gl'])
    return T.painter(lambda: _C[0], pal, dict(fu=fur, pe=pale, an=antler, cl=felt, le=T.leather('me'), me=T.metal(), ey=eye))
