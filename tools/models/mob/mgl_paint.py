# -*- coding: utf-8 -*-
"""大蜥蜴のメッシュの絵（12/07）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。
色は 12/03 の箱のまま: 苔の緑の鱗に背の濃い横縞・黄土の腹と稜・象牙の歯と爪・焦げ茶の鞍。光るのは目だけ（黄）。
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402

L = K._unit([-0.45, 0.8, -0.55])
PICK = 1
STAGE = 1

PALETTES = {
    1: {'name': '1 苔の緑・黄土',
        'sc': [(30, 44, 22), (48, 66, 32), (63, 87, 38), (81, 110, 47), (106, 138, 62)],
        'dk': [(22, 32, 18), (34, 48, 26), (44, 62, 30)],
        'be': [(110, 98, 48), (137, 120, 54), (184, 165, 85), (208, 192, 120)],
        'ri': [(110, 92, 40), (150, 128, 52), (190, 170, 80), (220, 204, 118)],
        'te': [(150, 142, 118), (200, 192, 166), (232, 226, 204)],
        'no': [(18, 22, 14), (30, 36, 24)],
        'le': [(44, 26, 18), (70, 42, 28), (100, 64, 42), (132, 90, 60)],
        'cl': [(70, 40, 22), (104, 62, 30), (140, 88, 40), (172, 120, 60)],
        'ey': [(223, 194, 86), (239, 217, 123)]},
}


def _lv(n, steps, bias=0.0):
    lum = 0.36 + 0.54 * np.maximum(0.0, n @ L) + 0.10 * n[:, 1] + bias
    return np.clip(np.round(lum * (steps - 1)), 0, steps - 1).astype(int)


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        n = np.asarray(n, float).reshape(-1, 3) if np.ndim(n) > 1 else np.tile(np.asarray(n, float), (k, 1))
        d = np.asarray(d, float) * np.ones(k)
        mat, nm = p.mat, p.name
        ramp = np.array(pal.get(mat, pal['sc']))
        top = len(ramp) - 1
        lv = _lv(n, len(ramp))
        glow = np.zeros(k, bool)
        if mat == 'sc':
            lv = np.clip(np.where(n @ L > 0.35, 3, np.where(n @ L > -0.05, 2, 1)), 0, top)
            col = ramp[lv]
            # 背の濃い横縞（z に沿って 5 の周期）、腹は黄土
            band = (n[:, 1] > 0.2) & (np.abs((X[:, 2] + 40.0) % 5.0 - 2.5) < 0.9)
            col[band] = np.array(pal['dk'])[np.clip(lv[band] - 1, 0, 2)]
            belly = (n[:, 1] < -0.4) & nm.startswith(('torso', 'hips', 'neck', 'tail', 'snout', 'skull'))
            col[belly] = np.array(pal['be'])[np.clip(lv[belly], 0, 3)]
            # 鱗の目（面の縁を一段明るく）
            edge = (d < 0.15) & (n[:, 1] > 0.0)
            col[edge & ~band] = ramp[np.clip(lv[edge & ~band] + 1, 0, top)]
        elif mat == 'ri':
            col = ramp[np.clip(lv, 0, top)]
            tip = X[:, 1] > np.percentile(X[:, 1], 70)
            col[tip] = ramp[np.clip(lv[tip] + 1, 0, top)]
        elif mat == 'ey':
            col = ramp[np.clip(lv, 0, top)]
            slit = np.abs(X[:, 2] - np.mean(X[:, 2])) < 0.18
            col[slit] = (20, 16, 8)
            glow[~slit] = True
        elif mat == 'le':
            col = ramp[np.clip(lv, 0, top)]
            stitch = (d < 0.12)
            col[stitch] = ramp[np.clip(lv[stitch] + 1, 0, top)]
        elif mat == 'cl':
            col = ramp[np.clip(lv, 0, top)]
            hem = X[:, 1] < 23.0
            col[hem] = np.array(pal['ri'])[np.clip(lv[hem], 0, 3)]
        else:
            col = ramp[np.clip(lv, 0, top)]
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint
