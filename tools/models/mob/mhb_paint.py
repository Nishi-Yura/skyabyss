# -*- coding: utf-8 -*-
"""角の荷獣のメッシュの絵（12/07）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。
色は 12/03 の箱のまま: 栗色の毛・濃い茶のたてがみ・淡い鼻面・象牙の角・黒い蹄・焦げ茶の革の鞍・朱の布・真鍮。光る所はない。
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
    1: {'name': '1 栗毛・朱の布',
        'fu': [(58, 30, 22), (88, 48, 32), (122, 70, 44), (156, 98, 62), (186, 128, 86)],
        'ma': [(30, 18, 16), (48, 30, 24), (70, 46, 34)],
        'mu': [(120, 92, 76), (160, 128, 106), (196, 166, 140)],
        'ho': [(118, 104, 82), (170, 156, 128), (214, 202, 174), (240, 232, 210)],
        'hf': [(22, 18, 18), (40, 34, 32), (62, 54, 50)],
        'le': [(44, 26, 18), (70, 42, 28), (100, 64, 42), (132, 90, 60)],
        'cl': [(96, 22, 24), (140, 36, 32), (184, 58, 44), (214, 98, 66)],
        'me': [(110, 80, 30), (176, 136, 58), (226, 196, 110)],
        'ey': [(14, 12, 14), (40, 36, 40)]},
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
        ramp = np.array(pal.get(mat, pal['fu']))
        top = len(ramp) - 1
        lv = _lv(n, len(ramp))
        if mat == 'fu':
            # 毛: 面の明るさ 3 段、腹は淡い鼻面の色、背筋は濃いたてがみの色（木目の筋は木に見えた）
            lv = np.clip(np.where(n @ L > 0.35, 3, np.where(n @ L > -0.05, 2, 1)), 0, top)
            col = ramp[lv]
            belly = n[:, 1] < -0.45
            col[belly] = np.array(pal['mu'])[np.clip(lv[belly] - 1, 0, 2)]
            spine = (np.abs(X[:, 0]) < 1.3) & (n[:, 1] > 0.6)
            col[spine] = np.array(pal['ma'])[np.clip(lv[spine] - 1, 0, 2)]
            col[(d < 0.2) & (n[:, 1] > 0.3)] = ramp[np.clip(lv[(d < 0.2) & (n[:, 1] > 0.3)] + 1, 0, top)]
        elif mat == 'ma':
            col = ramp[np.clip(lv, 0, top)]
            tuft = np.abs((X[:, 0] * 1.4 + X[:, 2] * 0.4) % 1.6 - 0.8) > 0.62
            col[tuft] = ramp[np.clip(lv[tuft] + 1, 0, top)]
        elif mat == 'mu':
            col = ramp[np.clip(lv, 0, top)]
            if nm == 'muzzle':
                nostril = (X[:, 2] < -32.0) & (np.abs(np.abs(X[:, 0]) - 1.4) < 0.6) & (np.abs(X[:, 1] - 31.6) < 0.7)
                col[nostril] = (40, 26, 24)
                mouth = (X[:, 1] < 29.4) & (X[:, 2] < -30.5)
                col[mouth] = ramp[0]
        elif mat == 'ho':
            col = ramp[np.clip(lv, 0, top)]
            ring = np.abs((np.linalg.norm(X - np.array([0, 37.2, -22.0]), axis=1) * 1.1) % 1.8 - 0.9) > 0.72
            col[ring] = ramp[np.clip(lv[ring] - 1, 0, top)]
        elif mat == 'cl':
            col = ramp[np.clip(lv, 0, top)]
            # 布の縁の金の帯と、菱の繰り返し
            hem = X[:, 1] < 27.0
            col[hem] = np.array(pal['me'])[np.clip(lv[hem], 0, 2)]
            dia = (np.abs((X[:, 2] - 2.8) % 3.0 - 1.5) + np.abs((X[:, 1] - 29.0) % 3.0 - 1.5)) < 0.55
            col[dia & ~hem] = ramp[np.clip(lv[dia & ~hem] + 1, 0, top)]
        elif mat == 'le':
            col = ramp[np.clip(lv, 0, top)]
            stitch = (d < 0.12)
            col[stitch] = ramp[np.clip(lv[stitch] + 1, 0, top)]
        else:
            col = ramp[np.clip(lv, 0, top)]
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), np.zeros(k, bool)
    return paint
