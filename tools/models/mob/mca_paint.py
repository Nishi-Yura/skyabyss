# -*- coding: utf-8 -*-
"""馬車のメッシュの絵（12/07）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。
色は 12/03 の箱のまま: 茶の板（板の継ぎ目は濃い線）・焦げ茶の枠・黒い鉄・生成りの幌・鹿毛の馬（黒い鬣と尾、白い流星と靴下）・朱の馬具。
光るのは角灯だけ（金）。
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
    1: {'name': '1 茶の板・鹿毛',
        'wd': [(60, 38, 22), (78, 50, 28), (96, 62, 36), (124, 82, 48)],
        'dk': [(36, 22, 14), (48, 30, 18), (64, 40, 24), (82, 54, 32)],
        'ir': [(22, 22, 28), (36, 36, 44), (66, 66, 76)],
        'cv': [(160, 150, 126), (204, 196, 170), (230, 224, 204)],
        'hr': [(56, 28, 12), (72, 37, 16), (87, 45, 21), (112, 60, 30)],
        'mn': [(20, 12, 8), (32, 20, 12), (48, 30, 18)],
        'so': [(150, 149, 142), (196, 195, 187), (226, 225, 218)],
        'hf': [(16, 16, 22), (31, 31, 41), (48, 48, 60)],
        'hn': [(90, 26, 30), (120, 35, 41), (150, 50, 54), (178, 74, 74)],
        'me': [(150, 112, 44), (226, 196, 110)],
        'ey': [(12, 10, 10), (30, 26, 26)],
        'gl': [(244, 184, 73), (248, 208, 114), (252, 232, 155)]},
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
        ramp = np.array(pal.get(mat, pal['wd']))
        top = len(ramp) - 1
        lv = _lv(n, len(ramp))
        glow = np.zeros(k, bool)
        if mat == 'wd':
            col = ramp[np.clip(lv, 0, top)]
            # 板の継ぎ目: 横板は y に沿って 3 の周期、床と腰掛けは x に沿って
            if nm.startswith(('side', 'back', 'front', 'backrest')):
                seam = np.abs((X[:, 1] + 30) % 3.0 - 1.5) > 1.32
            elif nm.startswith('rim'):
                seam = np.zeros(k, bool)
            else:
                seam = np.abs((X[:, 0] + 30) % 3.0 - 1.5) > 1.32
            col[seam] = ramp[np.clip(lv[seam] - 2, 0, top)]
            # 縁は一段明るく（角が立つ）
            edge = (d < 0.18) & ~seam
            col[edge] = ramp[np.clip(lv[edge] + 1, 0, top)]
        elif mat == 'cv':
            col = ramp[np.clip(lv, 0, top)]
            fold = np.abs((X[:, 2] + 30) % 4.0 - 2.0) < 0.3
            col[fold] = ramp[np.clip(lv[fold] - 1, 0, top)]
            hem = (X[:, 1] < 29.2) & nm.startswith('curtain')
            col[hem] = np.array(pal['hn'])[np.clip(lv[hem], 0, 3)]
        elif mat == 'hr':
            lv = np.clip(np.where(n @ L > 0.35, 3, np.where(n @ L > -0.05, 2, 1)), 0, top)
            col = ramp[lv]
            if nm.endswith(('face', 'skull', 'nose')):
                xc = np.mean(X[:, 0]) if nm.endswith('face') else (8.8 if nm.startswith('a_') else -8.8)
                blaze = (np.abs(X[:, 0] - xc) < 0.9) & (n[:, 2] < -0.3) & (n[:, 1] > -0.4)
                col[blaze] = np.array(pal['so'])[np.clip(lv[blaze], 0, 2)]
            if nm.endswith('nose'):
                muz = n[:, 2] < -0.6
                col[muz] = np.array(pal['mn'])[np.clip(lv[muz] - 1, 0, 2)]
        elif mat == 'mn':
            col = ramp[np.clip(lv, 0, top)]
            hair = np.abs((X[:, 1] * 1.2 + X[:, 2] * 0.5) % 1.6 - 0.8) > 0.6
            col[hair] = ramp[np.clip(lv[hair] + 1, 0, top)]
        elif mat == 'gl':
            col = np.array(pal['gl'])[np.clip(lv, 0, 2)]
            frame = np.abs((np.arctan2(X[:, 0] - 12.2, X[:, 2] - 7.6) * 6 / (2 * np.pi)) % 1.0 - 0.5) > 0.42
            col[frame] = np.array(pal['ir'])[1]
            glow[~frame] = True
        else:
            col = ramp[np.clip(lv, 0, top)]
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint
