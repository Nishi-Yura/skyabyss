# -*- coding: utf-8 -*-
"""空の鱏のメッシュの絵（12/07）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。
色は 12/03 の箱のまま: 背は深い空の青、腹は淡い灰白（翼の縁まで）、背に淡い斑、焦げ茶の鞍。
光るのは翼の芯の 1 本の線と、目だけ（空の水色）。
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402
import msr_gen as G  # noqa: E402

L = K._unit([-0.45, 0.8, -0.55])
PICK = 1
STAGE = 1

PALETTES = {
    1: {'name': '1 空の青・淡い腹',
        'sk': [(22, 40, 64), (32, 57, 89), (44, 76, 112), (57, 94, 136), (80, 120, 162)],
        'be': [(140, 152, 164), (176, 188, 198), (206, 215, 222), (228, 234, 238)],
        'fn': [(40, 70, 104), (60, 96, 136), (86, 126, 166), (120, 160, 196)],
        'bk': [(150, 160, 170), (200, 210, 218), (232, 238, 242)],
        'le': [(44, 26, 18), (70, 42, 28), (100, 64, 42), (132, 90, 60)],
        'cl': [(90, 100, 112), (130, 140, 150), (170, 180, 188), (206, 215, 222)],
        'mo': [(14, 22, 34), (24, 36, 52), (36, 52, 72)],
        'ey': [(126, 202, 244), (165, 220, 248)],
        'gl': [(126, 202, 244), (165, 220, 248), (210, 240, 252)]},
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
        g = np.array(pal['gl'])
        if mat == 'sk':
            lv = np.clip(np.where(n @ L > 0.35, 3, np.where(n @ L > -0.05, 2, 1)), 0, top)
            col = ramp[lv]
            be = np.array(pal['be'])
            ax = np.abs(X[:, 0])
            le = np.interp(ax, G.PX, G.PLE)
            te = np.interp(ax, G.PX, G.PTE)
            u = (X[:, 2] - le) / np.maximum(te - le, 1e-3)   # 弦の位置 0 前縁 → 1 後縁
            up = n[:, 1] > 0.15
            belly = n[:, 1] < -0.2
            col[belly] = be[np.clip(lv[belly], 0, 3)]
            if nm.startswith(('disc', 'wing')):
                # 前縁は 1 段明るい縁、後縁は濃い縁（翼の輪郭が遠目に立つ）
                rim = up & (u < 0.07)
                col[rim] = ramp[np.clip(lv[rim] + 2, 0, top)]
                trail = up & (u > 0.9)
                col[trail] = ramp[0]
                # 肩の雲の帯: 付け根から外へ流れる淡い山形 2 本（|x| 8〜22 の背だけ）
                for off in (0.0, 2.6):
                    zb = -4.0 + off + (ax - 8.0) * 0.42
                    band = up & (ax > 8.0) & (ax < 22.0 - off * 2) & (np.abs(X[:, 2] - zb) < 0.75)
                    col[band] = be[np.clip(lv[band] - 1, 0, 3)]
                # 腹のえら（左右 5 本の暗い切れ目）と口
                for gk in range(5):
                    gx = 5.0 + gk * 1.3
                    gill = belly & (np.abs(ax - gx) < 0.42) & (X[:, 2] > -9.0 + gk * 0.5) & (X[:, 2] < -5.6 + gk * 0.5)
                    col[gill] = ramp[1]
                # 腹の縁は翼の後ろ寄りと先で灰に沈む（腹も輪郭が読める）、腹の真ん中に暗い斑を少し
                margin = belly & ((u > 0.8) | (ax > 38.0))
                col[margin] = be[0]
                for c in ((2.6, -2.0), (-3.4, 0.6), (1.2, 3.4), (-1.0, -4.6), (4.4, 2.2), (-5.6, 4.0), (6.8, -1.4), (-2.2, 6.6)):
                    spot = belly & (np.hypot(X[:, 0] - c[0], X[:, 2] - c[1]) < 1.1)
                    col[spot] = ramp[1]
                mouth = belly & (ax < 4.2) & (np.abs(X[:, 2] - (le + 1.2)) < 0.4)
                col[mouth] = ramp[0]
                # 背の濃い斑（左右で同じ、翼の付け根から先へ小さくなる）
                for sx, sz, sr in ((16.0, 3.6, 1.3), (21.0, 7.4, 1.2), (26.0, 4.2, 1.0), (31.0, 9.6, 0.9), (36.5, 12.0, 0.8), (12.5, 6.2, 1.0)):
                    dot = up & ~rim & (np.hypot(ax - sx, X[:, 2] - sz) < sr)
                    col[dot] = ramp[0]
            if nm.startswith('wing'):
                zc = np.interp(ax, G.WX, G.WZ)
                line = (np.abs(X[:, 2] - zc) < 0.45) & (n[:, 1] > 0.5) & (ax > 14.0) & (ax < 45.0)
                col[line] = g[1]
                glow |= line
            if nm.startswith('ridge'):
                top_l = n[:, 1] > 0.8
                col[top_l] = ramp[np.clip(lv[top_l] + 1, 0, top)]
        elif mat == 'ey':
            col = ramp[np.clip(lv, 0, top)]
            glow[:] = True
        elif mat == 'le':
            col = ramp[np.clip(lv, 0, top)]
            stitch = (d < 0.12)
            col[stitch] = ramp[np.clip(lv[stitch] + 1, 0, top)]
        elif mat == 'cl':
            col = ramp[np.clip(lv, 0, top)]
            hem = X[:, 1] < 24.0
            col[hem] = np.array(pal['sk'])[np.clip(lv[hem], 0, 4)]
        else:
            col = ramp[np.clip(lv, 0, top)]
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint
