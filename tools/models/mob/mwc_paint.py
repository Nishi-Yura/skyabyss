# -*- coding: utf-8 -*-
"""鯨の子のメッシュの絵（12/07）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。
色は 12/03 の箱のまま: 深い青の背・淡い灰青の腹と畝・白い貝・焦げ茶の鞍・麻の縄。光るのは潮吹きの穴と目の光だけ（水色）。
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
    1: {'name': '1 深い青・淡い腹',
        'sk': [(28, 42, 60), (40, 60, 84), (52, 78, 106), (68, 100, 132), (90, 124, 156)],
        'be': [(120, 134, 146), (158, 170, 180), (197, 207, 214), (220, 228, 232)],
        'ba': [(140, 140, 132), (186, 186, 176), (222, 222, 212)],
        'le': [(44, 26, 18), (70, 42, 28), (100, 64, 42), (132, 90, 60)],
        'cl': [(30, 60, 78), (44, 86, 104), (64, 116, 132), (96, 150, 160)],
        'ro': [(110, 92, 60), (150, 128, 86), (186, 166, 120)],
        'ey': [(14, 18, 26), (30, 40, 54)],
        'gl': [(146, 221, 241), (185, 235, 248), (220, 248, 255)]},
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
        ramp = np.array(pal.get(mat, pal['sk']))
        top = len(ramp) - 1
        lv = _lv(n, len(ramp))
        glow = np.zeros(k, bool)
        if mat == 'sk':
            lv = np.clip(np.where(n @ L > 0.35, 3, np.where(n @ L > -0.05, 2, 1)), 0, top)
            col = ramp[lv]
            # 腹は淡く、喉から腹へ縦の畝（x に沿って 2.2 の周期）
            belly = (n[:, 1] < -0.35) & nm.startswith(('torso', 'rear', 'dome', 'jaw', 'tail', 'flipper'))
            be = np.array(pal['be'])
            col[belly] = be[np.clip(lv[belly], 0, 3)]
            groove = belly & (np.abs(X[:, 0] % 2.2 - 1.1) < 0.3)
            col[groove] = be[np.clip(lv[groove] - 1, 0, 3)]
            # 脇の下半分も淡い（波打つ境目）。横から見て背と腹が分かれる
            if nm.startswith(('torso', 'dome')):
                edge_y = 17.2 + 0.9 * np.sin(X[:, 2] / 3.2)
                flank = (X[:, 1] < edge_y) & (n[:, 1] < 0.3)
                col[flank] = be[np.clip(lv[flank], 0, 3)]
                # 口の線: 吻の先から目の下へ上がる
                if nm.startswith('dome'):
                    my = 16.6 + 0.3 * (X[:, 2] + 29.0)
                    mouth = (np.abs(X[:, 1] - my) < 0.32) & (X[:, 2] < -19.0) & (n[:, 1] < 0.6)
                    col[mouth] = ramp[0]
                # 古い掻き傷（脇に 3 本の淡い斜め線）
                for (z0, y0) in ((-4.0, 25.0), (-2.6, 24.0), (5.0, 26.6)):
                    t = (X[:, 2] - z0) * 0.7 + (X[:, 1] - y0)
                    scar = (np.abs(t) < 0.22) & (np.abs(X[:, 2] - z0) < 2.4) & (np.abs(X[:, 0]) > 9.0)
                    col[scar] = ramp[np.clip(lv[scar] + 1, 0, top)]
            # 背の淡い斑（いくつかの丸）
            for c in ((5.0, 30.0, -10.0), (-6.0, 27.0, 10.0), (3.0, 29.0, -24.0), (-4.0, 30.0, -16.0)):
                spot = (np.linalg.norm(X - np.array(c), axis=1) < 1.3) & (n[:, 1] > 0.2)
                col[spot] = ramp[np.clip(lv[spot] + 1, 0, top)]
        elif mat == 'ba':
            col = ramp[np.clip(lv, 0, top)]
            hole = d > 0.8
            col[hole] = ramp[0]
        elif mat == 'ey':
            col = ramp[np.clip(lv, 0, top)]
            hi = (X[:, 1] > np.mean(X[:, 1]) + 0.4) & (X[:, 2] < np.mean(X[:, 2]))
            col[hi] = pal['gl'][2]
            glow[hi] = True
        elif mat == 'gl':
            col = np.array(pal['gl'])[np.clip(lv, 0, 2)]
            glow[:] = True
        elif mat == 'le':
            col = ramp[np.clip(lv, 0, top)]
            stitch = (d < 0.12)
            col[stitch] = ramp[np.clip(lv[stitch] + 1, 0, top)]
        elif mat == 'cl':
            col = ramp[np.clip(lv, 0, top)]
            hem = X[:, 1] < 31.0
            col[hem] = np.array(pal['be'])[np.clip(lv[hem], 0, 3)]
        else:
            col = ramp[np.clip(lv, 0, top)]
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint
