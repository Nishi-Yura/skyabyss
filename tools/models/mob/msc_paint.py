# -*- coding: utf-8 -*-
"""嵐の雛のメッシュの絵（12/07）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。
色は 12/03 の箱のまま: 石板の青の羽毛・白い胸と眉・濃い風切り・黄色い嘴と脚・黒い爪。
光るのは冠羽の先と、風切りの縁の 1 本の線（水色の稲妻）だけ。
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
    1: {'name': '1 石板の青・白い胸',
        'fe': [(52, 66, 86), (68, 88, 112), (81, 104, 129), (108, 136, 165), (140, 166, 192)],
        'wh': [(170, 182, 196), (204, 214, 226), (234, 239, 245), (248, 250, 252)],
        'wf': [(30, 40, 58), (42, 56, 78), (58, 76, 102), (80, 100, 128)],
        'cr': [(42, 56, 78), (64, 84, 112), (90, 114, 146), (120, 146, 178)],
        'bk': [(150, 110, 30), (200, 156, 48), (232, 196, 84), (246, 222, 130)],
        'ta': [(20, 20, 26), (40, 40, 48)],
        'le': [(44, 26, 18), (70, 42, 28), (100, 64, 42), (132, 90, 60)],
        'cl': [(36, 50, 80), (50, 70, 110), (70, 96, 146), (100, 130, 180)],
        'ey': [(12, 14, 22), (30, 34, 48)],
        'gl': [(131, 197, 255), (174, 219, 255), (218, 241, 255)]},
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
        ramp = np.array(pal.get(mat, pal['fe']))
        top = len(ramp) - 1
        lv = _lv(n, len(ramp))
        glow = np.zeros(k, bool)
        g = np.array(pal['gl'])
        if mat == 'fe':
            lv = np.clip(np.where(n @ L > 0.35, 3, np.where(n @ L > -0.05, 2, 1)), 0, top)
            col = ramp[lv]
            # 胸と喉は白（前向きで下寄り）
            chest = (n[:, 2] < -0.3) & (np.abs(X[:, 0]) < 4.6 - 0.25 * np.abs(X[:, 1] - 20.0)) & (X[:, 1] < 25.0) & nm.startswith(('torso', 'head'))
            chest |= (n[:, 1] < -0.6) & (np.abs(X[:, 0]) < 4.0) & nm.startswith('torso')
            col[chest] = np.array(pal['wh'])[np.clip(lv[chest], 0, 3)]
            # 羽の重なり（上から下へ段の明暗）
            row = (np.abs((X[:, 1] + 40) % 2.4 - 1.2) < 0.25) & ~chest & (n[:, 1] < 0.6)
            col[row] = ramp[np.clip(lv[row] - 1, 0, top)]
        elif mat == 'wf':
            col = ramp[np.clip(lv, 0, top)]
            if nm.startswith('remex_') and nm.endswith('0'):
                # 一番下の風切りの下縁に稲妻の線（1 本）
                edge = X[:, 1] < np.percentile(X[:, 1], 18)
                col[edge] = g[np.clip(lv[edge], 0, 2)]
                glow |= edge
            shaft = d < 0.12
            col[shaft & ~glow] = ramp[np.clip(lv[shaft & ~glow] + 1, 0, top)]
        elif mat == 'cr':
            col = ramp[np.clip(lv, 0, top)]
            hot = X[:, 1] > np.percentile(X[:, 1], 72)
            col[hot] = g[np.clip(lv[hot], 0, 2)]
            glow |= hot
        elif mat == 'bk':
            col = ramp[np.clip(lv, 0, top)]
            if nm.startswith('shank'):
                sc = np.abs(X[:, 1] % 1.4 - 0.7) < 0.18
                col[sc] = ramp[np.clip(lv[sc] - 1, 0, top)]
        elif mat == 'ey':
            col = ramp[np.clip(lv, 0, top)]
            hi = (X[:, 1] > np.mean(X[:, 1]) + 0.5)
            col[hi] = g[2]
        elif mat == 'le':
            col = ramp[np.clip(lv, 0, top)]
            stitch = (d < 0.12)
            col[stitch] = ramp[np.clip(lv[stitch] + 1, 0, top)]
        elif mat == 'cl':
            col = ramp[np.clip(lv, 0, top)]
            hem = X[:, 1] < 25.0
            col[hem] = np.array(pal['wh'])[np.clip(lv[hem], 0, 3)]
        else:
            col = ramp[np.clip(lv, 0, top)]
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint
