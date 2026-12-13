# -*- coding: utf-8 -*-
"""星の山猫のメッシュの絵（12/07）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。
色は 12/03 の箱のまま: 夜の藍の毛・灰青の腹と頬・黒い耳の房と尾の先・焦げ茶の鞍。
光るのは背の星の玉と、その星を結ぶ細い線（星座）だけ（白い星の色）。
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402
import msl_gen as G  # noqa: E402

L = K._unit([-0.45, 0.8, -0.55])
PICK = 1
STAGE = 1

PALETTES = {
    1: {'name': '1 夜の藍・星',
        'fu': [(26, 30, 64), (38, 46, 94), (51, 62, 118), (70, 84, 144), (96, 110, 170)],
        'cr': [(80, 90, 140), (106, 118, 168), (124, 137, 186), (160, 170, 210)],
        'so': [(12, 12, 24), (24, 24, 40), (40, 40, 60)],
        'no': [(18, 16, 30), (40, 36, 60)],
        'le': [(44, 26, 18), (70, 42, 28), (100, 64, 42), (132, 90, 60)],
        'cl': [(70, 54, 26), (110, 86, 40), (150, 122, 60), (186, 160, 90)],
        'ey': [(182, 192, 238), (226, 230, 248)],
        'gl': [(182, 192, 238), (211, 217, 245), (240, 242, 252)]},
}
_S = np.array(G.STARS, float)
_SEG = G.SEGS   # 星座の線（鞍をまたがない）


def _lv(n, steps, bias=0.0):
    lum = 0.36 + 0.54 * np.maximum(0.0, n @ L) + 0.10 * n[:, 1] + bias
    return np.clip(np.round(lum * (steps - 1)), 0, steps - 1).astype(int)


def _seg_dist(X, a, b):
    ab = b - a
    t = np.clip(((X - a) @ ab) / (ab @ ab), 0, 1)
    return np.linalg.norm(X - (a + t[:, None] * ab), axis=1)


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
        if mat == 'fu':
            lv = np.clip(np.where(n @ L > 0.35, 3, np.where(n @ L > -0.05, 2, 1)), 0, top)
            col = ramp[lv]
            belly = (n[:, 1] < -0.45) & nm.startswith(('torso', 'chest', 'neck', 'tail'))
            col[belly] = np.array(pal['cr'])[np.clip(lv[belly], 0, 3)]
            if nm.startswith('ear'):
                inner = n[:, 2] < -0.5
                col[inner] = np.array(pal['cr'])[np.clip(lv[inner], 0, 3)]
                backs = n[:, 2] > 0.4
                col[backs] = np.array(pal['so'])[np.clip(lv[backs] - 1, 0, 2)]
            # 脚の縞: 腿と脛を巻く濃い帯
            if nm.startswith(('thigh', 'shin')):
                band = (np.abs(((X[:, 1] + 60.0) / 3.4) % 1.0 - 0.5) < 0.08) & (X[:, 1] > 6.0) & (np.abs(n[:, 0]) > 0.45)
                col[band] = ramp[np.clip(lv[band] - 2, 0, top)]
            # 山猫の斑: 脇と首に小さな濃い楕円（ずらした格子）
            if nm.startswith(('torso', 'neck')):
                gx = (X[:, 2] + 60.0) / 2.6
                gy = (X[:, 1] + 60.0) / 2.2 + 0.5 * (np.floor(gx) % 2)
                spot = (np.hypot((gx % 1.0 - 0.5) * 1.3, gy % 1.0 - 0.5) < 0.2) & (np.abs(n[:, 0]) > 0.35) & (X[:, 1] < 23.6)
                col[spot] = ramp[np.clip(lv[spot] - 2, 0, top)]
            # 顔: 目の端から頬へ下りる濃い線、耳の背は黒
            if nm.startswith('skull'):
                # 額の縞（M の字の 3 本が頭の上を後ろへ流れる）
                for sx in (0.0, 1.5, -1.5):
                    st = (np.abs(X[:, 0] - sx * (1 + 0.15 * (X[:, 2] + 19.0))) < 0.32) & (n[:, 1] > 0.25) & (X[:, 2] < -14.0) & (X[:, 2] > -19.6 + abs(sx) * 0.4)
                    col[st] = ramp[0]
                tear = (np.abs(np.abs(X[:, 0]) - (2.9 + 0.5 * (29.0 - X[:, 1]))) < 0.3) & (X[:, 1] < 29.0) & (X[:, 1] > 26.6) & (X[:, 2] < -17.0)
                col[tear] = ramp[0]
            if nm == 'torso':
                line = np.zeros(k, bool)
                for a, b in _SEG:
                    line |= _seg_dist(X, _S[a], _S[b]) < 0.4
                col[line] = g[1]
                glow |= line
        elif mat == 'cr' and nm.startswith('ruff'):
            # 12/14: 頬の房が遠目に淡い板だったので、一段暗くし、下へ流れる濃い毛筋と藍の根元を足す
            col = ramp[np.clip(lv - 1, 0, top)]
            fu = np.array(pal['fu'])
            u = np.abs(X[:, 0]) * 0.8 + X[:, 2] * 0.6
            streak = np.abs((u / 1.1) % 1.0 - 0.5) < 0.17
            col[streak] = fu[np.clip(lv[streak] + 1, 0, 4)]
            root = X[:, 1] > (26.0 if nm.startswith('ruff_') else 26.4)
            col[root] = fu[np.clip(lv[root] + 1, 0, 4)]
            tip = X[:, 1] < (21.6 if nm.startswith('ruff_') else 23.8)
            col[tip] = ramp[np.clip(lv[tip] + 1, 0, top)]
        elif mat == 'gl':
            col = g[np.clip(lv, 0, 2)]
            glow[:] = True
        elif mat == 'ey':
            col = ramp[np.clip(lv, 0, top)]
            # 猫の縦の細い瞳（前を向く面だけ）
            pupil = (np.abs(X[:, 0] - np.mean(X[:, 0])) < 0.22) & (n[:, 2] < -0.3)
            col[pupil] = (12, 12, 24)
            glow[~pupil] = True
        elif mat == 'le':
            col = ramp[np.clip(lv, 0, top)]
            stitch = (d < 0.12)
            col[stitch] = ramp[np.clip(lv[stitch] + 1, 0, top)]
        elif mat == 'cl':
            col = ramp[np.clip(lv, 0, top)]
            hem = X[:, 1] < 25.0
            col[hem] = np.array(pal['fu'])[np.clip(lv[hem], 0, 4)]
        else:
            col = ramp[np.clip(lv, 0, top)]
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint
