# -*- coding: utf-8 -*-
"""淵の守宮のメッシュの絵（12/07）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。
色は 12/03 の箱のまま: 深い紺の肌に灰青の帯・淡い喉と吸盤・薄青の鰭・焦げ茶の鞍。
光るのは背筋の 1 列の斑と、目の瞳と、鰭の縁の 1 本の線だけ（淵の水色）。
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
    1: {'name': '1 深い紺・淵の水色',
        'sk': [(18, 28, 46), (27, 44, 71), (37, 60, 93), (52, 80, 118), (72, 104, 140)],
        'bd': [(52, 86, 108), (68, 108, 132), (83, 126, 152)],
        'be': [(96, 118, 136), (130, 152, 168), (170, 190, 202), (198, 214, 222)],
        'fn': [(40, 70, 100), (60, 100, 130), (90, 136, 164), (120, 166, 190)],
        'no': [(10, 14, 22), (22, 30, 44)],
        'le': [(44, 26, 18), (70, 42, 28), (100, 64, 42), (132, 90, 60)],
        'cl': [(30, 34, 52), (44, 50, 74), (62, 70, 100), (86, 96, 130)],
        'ey': [(20, 40, 60), (87, 172, 215), (132, 201, 231)],
        'gl': [(87, 172, 215), (132, 201, 231), (190, 232, 246)]},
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
            # 体を横切る灰青の帯（z に沿って 6 の周期、背だけ）
            band = (n[:, 1] > 0.1) & (np.abs((X[:, 2] + 60.0) % 6.0 - 3.0) < 0.8) & nm.startswith(('torso', 'hips', 'tail', 'skull'))
            col[band] = np.array(pal['bd'])[np.clip(lv[band] - 1, 0, 2)]
            belly = (n[:, 1] < -0.5) & nm.startswith(('torso', 'hips', 'tail', 'skull'))
            col[belly] = np.array(pal['be'])[np.clip(lv[belly] - 1, 0, 3)]
            # 背のいぼ: 格子をずらした小さな淡い粒（背と腿の上だけ、帯の間）
            if nm.startswith(('torso', 'tail', 'upper', 'skull')):
                gx = (X[:, 0] + 50.0) / 2.2
                gz = (X[:, 2] + 50.0) / 2.2 + 0.5 * (np.floor(gx) % 2)
                bump = (np.hypot(gx % 1.0 - 0.5, gz % 1.0 - 0.5) < 0.16) & (n[:, 1] > 0.35) & ~band
                col[bump] = np.array(pal['bd'])[np.clip(lv[bump], 0, 2)]
            # 全身の大きな斑（3D の升ごとに有る無しと中心をずらす。腹は除く）。縁は濃く中は灰青
            cell = 3.2
            q = np.floor((X + 100.0) / cell)
            h = (q[:, 0] * 73856093 + q[:, 1] * 19349663 + q[:, 2] * 83492791) % 997 / 997.0
            cen = (q + 0.3 + 0.4 * np.stack([h, (h * 7) % 1.0, (h * 13) % 1.0], 1)) * cell - 100.0
            dist = np.linalg.norm(X - cen, axis=1)
            on = (h < 0.55) & ~belly
            rim = on & (dist < 1.25) & (dist >= 0.85)
            dot = on & (dist < 0.85)
            col[rim] = ramp[0]
            col[dot] = np.array(pal['bd'])[np.clip(lv[dot] - 1, 0, 2)]
            # 脚の縞（肘から下と腿。y に沿って 3 の周期）
            if nm.startswith(('fore', 'elbow', 'upper')):
                stripe = (np.abs((X[:, 1] + 30.0) % 3.0 - 1.5) < 0.35) & ~dot
                col[stripe] = ramp[np.clip(lv[stripe] - 2, 0, top)]
            # 喉と脚の裏は淡い
            pale = (n[:, 1] < -0.35) & nm.startswith('skull')
            col[pale] = np.array(pal['be'])[np.clip(lv[pale], 0, 3)]
            # 口の線: 頭の脇の下寄りを前から目の下まで
            if nm.startswith('skull'):
                lip = (np.abs(X[:, 1] - (11.9 + 0.05 * (X[:, 2] + 30.0))) < 0.3) & (X[:, 2] < -18.0) & (np.abs(n[:, 0]) > 0.3)
                col[lip] = ramp[0]
            # 指の上の細い節
            if nm.startswith('toe'):
                ring = np.abs((X[:, 0] + X[:, 2] + 40.0) % 1.2 - 0.6) < 0.12
                col[ring] = ramp[np.clip(lv[ring] - 1, 0, top)]
        elif mat == 'fn':
            col = ramp[np.clip(lv, 0, top)]
            rib = np.abs((X[:, 2] + 40) % 2.0 - 1.0) < 0.2
            col[rib] = ramp[np.clip(lv[rib] - 1, 0, top)]
            edge = X[:, 1] > np.percentile(X[:, 1], 85)
            col[edge] = g[np.clip(lv[edge], 0, 2)]
            glow |= edge
        elif mat == 'ey':
            # 瞳は縦の細い隙間、目の玉は光る
            col = g[np.clip(lv, 0, 2)]
            slit = np.abs(X[:, 2] - np.mean(X[:, 2])) < 0.25
            col[slit] = ramp[0]
            glow[~slit] = True
        elif mat == 'gl':
            col = g[np.clip(lv, 0, 2)]
            glow[:] = True
        elif mat == 'le':
            col = ramp[np.clip(lv, 0, top)]
            stitch = (d < 0.12)
            col[stitch] = ramp[np.clip(lv[stitch] + 1, 0, top)]
        elif mat == 'cl':
            col = ramp[np.clip(lv, 0, top)]
            hem = X[:, 1] < 19.4
            col[hem] = np.array(pal['bd'])[np.clip(lv[hem], 0, 2)]
        else:
            col = ramp[np.clip(lv, 0, top)]
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint
