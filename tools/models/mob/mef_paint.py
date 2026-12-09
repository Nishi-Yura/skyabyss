# -*- coding: utf-8 -*-
"""余燼の狐のメッシュの絵（12/07）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。
色は 12/03 の箱のまま: 朱の毛・白い襟と腹と口元・黒い靴下と耳の先・焦げ茶の鞍。
光るのは尾の先の炎と、尾の毛先へ向かう 1 本の燠の筋だけ（橙）。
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
    1: {'name': '1 朱の毛・白い襟',
        'fu': [(96, 36, 14), (128, 50, 18), (158, 61, 21), (192, 77, 25), (220, 110, 48)],
        'tf': [(128, 50, 18), (158, 61, 21), (192, 77, 25), (224, 120, 56)],
        'cr': [(150, 142, 132), (186, 178, 168), (215, 208, 198), (236, 232, 224)],
        'so': [(22, 16, 14), (36, 28, 24), (54, 42, 36)],
        'no': [(14, 10, 10), (30, 24, 22)],
        'le': [(44, 26, 18), (70, 42, 28), (100, 64, 42), (132, 90, 60)],
        'cl': [(40, 36, 44), (56, 50, 62), (76, 70, 84), (100, 94, 110)],
        'ey': [(238, 164, 90), (249, 204, 122)],
        'gl': [(227, 124, 58), (238, 164, 90), (249, 204, 122)]},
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
        glow = np.zeros(k, bool)
        g = np.array(pal['gl'])
        cr = np.array(pal['cr'])
        if mat == 'fu':
            lv = np.clip(np.where(n @ L > 0.35, 3, np.where(n @ L > -0.05, 2, 1)), 0, top)
            col = ramp[lv]
            belly = (n[:, 1] < -0.45) & nm.startswith(('torso', 'neck', 'snout', 'tail'))
            col[belly] = cr[np.clip(lv[belly], 0, 3)]
            if nm.startswith('ear'):
                tipm = X[:, 1] > 35.4
                col[tipm] = np.array(pal['so'])[np.clip(lv[tipm] - 1, 0, 2)]
                inner = (n[:, 2] < -0.5) & ~tipm
                col[inner] = cr[np.clip(lv[inner], 0, 3)]
        elif mat == 'tf':
            col = ramp[np.clip(lv, 0, top)]
            # 尾の毛の房（長さ方向に流れる明るい筋）と、上面を走る 1 本の燠の筋
            streak = np.abs((X[:, 0] * 1.1 - X[:, 1] * 0.6) % 1.8 - 0.9) < 0.22
            col[streak] = ramp[np.clip(lv[streak] + 1, 0, top)]
            vein = (n[:, 1] > 0.75) & (d < 0.25)
            col[vein] = g[1]
            glow |= vein
        elif mat == 'gl':
            col = g[np.clip(lv, 0, 2)]
            glow[:] = True
        elif mat == 'ey':
            col = ramp[np.clip(lv, 0, top)]
            pupil = np.abs(X[:, 1] - np.mean(X[:, 1])) < 0.6
            pupil &= np.abs(X[:, 2] - np.mean(X[:, 2])) < 0.18
            col[pupil] = (20, 12, 8)
            glow[~pupil] = True
        elif mat == 'le':
            col = ramp[np.clip(lv, 0, top)]
            stitch = (d < 0.12)
            col[stitch] = ramp[np.clip(lv[stitch] + 1, 0, top)]
        elif mat == 'cl':
            col = ramp[np.clip(lv, 0, top)]
            hem = X[:, 1] < 24.0
            col[hem] = g[np.clip(lv[hem] - 1, 0, 1)]
        else:
            col = ramp[np.clip(lv, 0, top)]
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint
