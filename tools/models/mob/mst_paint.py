# -*- coding: utf-8 -*-
"""甲羅の亀のメッシュの絵（12/07）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。
色は 12/03 の箱のまま: 暗いオリーブの甲羅（甲板の継ぎ目は濃い線、甲板の中は年輪の明るい縁）・淡い腹甲・
くすんだ緑の肌・角色の嘴と爪・苔の緑。光るのは苔の中の胞子だけ（若草色）。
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

# 甲羅の甲板の中心（継ぎ目は一番近い 2 つの距離の差で引く）
SEEDS = np.array([(0, 31.0, -9.5), (0, 32.0, 0.5), (0, 31.0, 10.5),
                  (-8.5, 28.0, -7.0), (-9.5, 28.6, 3.0), (-8.0, 27.6, 12.0), (8.5, 28.0, -7.0), (9.5, 28.6, 3.0), (8.0, 27.6, 12.0),
                  (-13.0, 22.0, -10.0), (-14.0, 22.4, 0.5), (-13.0, 22.0, 11.0), (13.0, 22.0, -10.0), (14.0, 22.4, 0.5), (13.0, 22.0, 11.0),
                  (0, 25.0, -16.0), (0, 25.0, 17.0), (-7.0, 22.0, -15.0), (7.0, 22.0, -15.0), (-7.0, 22.0, 16.0), (7.0, 22.0, 16.0)], float)

PALETTES = {
    1: {'name': '1 オリーブの甲羅・苔',
        'sh': [(40, 38, 30), (54, 52, 40), (72, 68, 54), (99, 94, 74), (126, 120, 94)],
        'se': [(24, 22, 18), (34, 32, 26)],
        'pl': [(120, 112, 84), (156, 146, 110), (190, 180, 140), (212, 204, 166)],
        'sk': [(42, 52, 38), (54, 68, 50), (63, 87, 59), (82, 108, 74), (104, 130, 94)],
        'bk': [(70, 62, 44), (110, 100, 72), (150, 140, 106), (186, 178, 146)],
        'mo': [(40, 66, 30), (58, 92, 40), (80, 120, 52), (108, 148, 66)],
        'le': [(44, 26, 18), (70, 42, 28), (100, 64, 42), (132, 90, 60)],
        'cl': [(80, 40, 28), (112, 58, 36), (146, 82, 48), (176, 112, 66)],
        'ey': [(14, 14, 10), (34, 30, 22)],
        'gl': [(189, 227, 103), (211, 238, 132), (232, 248, 180)]},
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
        if mat == 'sh':
            lv = np.clip(np.where(n @ L > 0.35, 3, np.where(n @ L > -0.05, 2, 1)), 0, top)
            col = ramp[lv]
            if nm == 'carapace':
                dist = np.linalg.norm(X[:, None, :] - SEEDS[None], axis=2)
                srt = np.sort(dist, axis=1)
                seam = (srt[:, 1] - srt[:, 0]) < 0.55
                ring = np.abs((srt[:, 0] % 2.2) - 1.1) < 0.22   # 年輪
                col[ring & ~seam] = ramp[np.clip(lv[ring & ~seam] + 1, 0, top)]
                col[seam] = np.array(pal['se'])[np.clip(lv[seam] - 2, 0, 1)]
            elif nm.startswith('boss'):
                # 台の天面は明るく年輪 1 本、側面は継ぎ目の色へ沈む
                cc = X.mean(0)
                side = np.abs(n @ K._unit(cc - np.array([0, 19.0, 0.5]))) < 0.75
                col[side] = np.array(pal['se'])[np.clip(lv[side] - 1, 0, 1)]
                rim2 = ~side & (np.linalg.norm(X - cc, axis=1) > 1.0)
                col[rim2] = ramp[np.clip(lv[rim2] + 1, 0, top)]
            elif nm == 'rim':
                notch = np.abs((np.arctan2(X[:, 0], X[:, 2] - 0.5) * 16 / (2 * np.pi)) % 1.0 - 0.5) > 0.44
                col[notch] = np.array(pal['se'])[np.clip(lv[notch] - 2, 0, 1)]
        elif mat == 'sk':
            lv = np.clip(np.where(n @ L > 0.35, 3, np.where(n @ L > -0.05, 2, 1)), 0, top)
            col = ramp[lv]
            belly = n[:, 1] < -0.5
            col[belly] = np.array(pal['pl'])[np.clip(lv[belly] - 1, 0, 3)]
        elif mat == 'pl':
            col = ramp[np.clip(lv, 0, top)]
            seam = (np.abs(X[:, 0]) < 0.3) | (np.abs((X[:, 2] + 30) % 6.0 - 3.0) < 0.3)
            col[seam] = ramp[0]
        elif mat == 'mo':
            col = ramp[np.clip(lv, 0, top)]
            tuft = np.abs((X[:, 0] * 1.3 + X[:, 2] * 0.7) % 1.4 - 0.7) > 0.52
            col[tuft] = ramp[np.clip(lv[tuft] + 1, 0, top)]
        elif mat == 'gl':
            col = np.array(pal['gl'])[np.clip(lv, 0, 2)]
            glow[:] = True
        elif mat == 'le':
            col = ramp[np.clip(lv, 0, top)]
            stitch = (d < 0.12)
            col[stitch] = ramp[np.clip(lv[stitch] + 1, 0, top)]
        elif mat == 'cl':
            col = ramp[np.clip(lv, 0, top)]
            hem = X[:, 1] < 30.0
            col[hem] = np.array(pal['bk'])[np.clip(lv[hem], 0, 3)]
        else:
            col = ramp[np.clip(lv, 0, top)]
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint
