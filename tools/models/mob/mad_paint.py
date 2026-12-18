# -*- coding: utf-8 -*-
"""灰の鹿のメッシュの絵（12/07）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。
色は 12/03 の箱のまま: 黒に近い灰茶の毛・淡い灰の喉と敷物・骨色の角・黒い蹄と鼻・焦げ茶の鞍。
光るのは背の燠の割れ目と、角の枝先だけ（橙）。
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
    1: {'name': '1 灰の毛・燠',
        'fu': [(26, 22, 20), (38, 32, 29), (54, 46, 41), (74, 64, 57), (98, 88, 80)],
        'pe': [(96, 92, 86), (137, 132, 125), (184, 178, 170), (206, 200, 191)],
        'as': [(70, 66, 62), (110, 106, 100), (150, 146, 140)],
        'an': [(104, 96, 84), (150, 142, 126), (196, 188, 168), (226, 220, 202)],
        'hf': [(16, 14, 14), (32, 28, 27), (50, 44, 42)],
        'no': [(14, 12, 12), (34, 30, 30)],
        'le': [(36, 22, 16), (58, 36, 24), (84, 54, 36), (112, 76, 50)],
        'ey': [(214, 116, 50), (246, 176, 90)],
        'gl': [(215, 116, 50), (231, 153, 75), (247, 200, 120)]},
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
        if mat == 'fu':
            # 毛: 面の明るさ 3 段、腹と喉は淡い灰、背筋は一段暗い
            lv = np.clip(np.where(n @ L > 0.35, 3, np.where(n @ L > -0.05, 2, 1)), 0, top)
            col = ramp[lv]
            belly = n[:, 1] < -0.5
            col[belly] = np.array(pal['pe'])[np.clip(lv[belly] - 2, 0, 3)]
            spine = (np.abs(X[:, 0]) < 1.0) & (n[:, 1] > 0.7)
            col[spine] = ramp[np.clip(lv[spine] - 1, 0, top)]
            # 尻の白い斑（鹿の目印）
            rump = (X[:, 2] > 10.0) & (X[:, 1] > 21.0) & (n[:, 2] > 0.3)
            col[rump] = np.array(pal['pe'])[np.clip(lv[rump], 0, 3)]
            pe = np.array(pal['pe'])
            # 背と脇に灰の斑（ずらした格子の淡い点。腹へ向かうほど消える）
            if nm in ('torso', 'haunch'):
                # 12/14: 斑が 1 画素で遠目に消えていたので、格子を広げ点を大きく・不揃いに（背は大きく、腹へ小さく）
                gx = (X[:, 2] + 60.0) / 3.6
                gy = (X[:, 1] + 60.0) / 3.0 + 0.5 * (np.floor(gx) % 2)
                cx, cy = np.floor(gx), np.floor(gy)
                jit = ((cx * 7 + cy * 13) % 5) / 5.0
                rad = 0.18 + 0.10 * jit + 0.03 * np.clip(X[:, 1] - 23.0, 0, 3)
                keep = jit < 0.65
                dap = keep & (np.hypot(gx % 1.0 - 0.5 - 0.15 * (jit - 0.5), gy % 1.0 - 0.5) < rad) & (X[:, 1] > 21.0) & (np.abs(X[:, 0]) > 1.6) & (n[:, 1] > -0.4) & (n[:, 1] < 0.8)
                col[dap] = pe[np.clip(lv[dap] - 1, 0, 3)]
            # 脚: 管骨は一段暗い靴下、球節の上に淡い輪
            if nm.startswith('shin'):
                sock = X[:, 1] < 8.6
                col[sock] = ramp[np.clip(lv[sock] - 1, 0, top)]
                ring = (X[:, 1] > 3.0) & (X[:, 1] < 4.2)
                col[ring] = pe[np.clip(lv[ring] - 1, 0, 3)]
            # 顔: 鼻面の先と目の輪が淡い
            if nm.startswith('snout'):
                tip = X[:, 2] < -26.2
                col[tip] = pe[np.clip(lv[tip] - 1, 0, 3)]
            if nm.startswith('skull'):
                er = (np.abs(np.hypot(np.abs(X[:, 0]) - 2.9, X[:, 1] - 35.4) - 1.25) < 0.35) & (X[:, 2] < -19.4)
                col[er] = pe[np.clip(lv[er] - 1, 0, 3)]
        elif mat == 'pe':
            col = ramp[np.clip(lv, 0, top)]
            tuft = np.abs((X[:, 0] * 1.3 + X[:, 2] * 0.5) % 1.8 - 0.9) > 0.68
            col[tuft] = ramp[np.clip(lv[tuft] - 1, 0, top)]
        elif mat == 'an':
            col = ramp[np.clip(lv, 0, top)]
            # 角の先は燠のように赤く光る（枝の先 1/4 だけ）
            if nm.startswith('tine') or nm.startswith('antler'):
                hot = X[:, 1] > (51.0 if nm.startswith('antler') else 0.0)
                if nm.startswith('tine'):
                    hot = X[:, 1] > (43.4, 48.4, 51.4)[int(nm[-1])]
                g = np.array(pal['gl'])
                col[hot] = g[np.clip(lv[hot], 0, 2)]
                glow |= hot
        elif mat == 'gl':
            col = np.array(pal['gl'])[np.clip(lv, 0, 2)]
            glow[:] = True
        elif mat == 'ey':
            col = ramp[np.clip(lv, 0, top)]
            glow[:] = True
        elif mat == 'le':
            col = ramp[np.clip(lv, 0, top)]
            stitch = (d < 0.12)
            col[stitch] = ramp[np.clip(lv[stitch] + 1, 0, top)]
        else:
            col = ramp[np.clip(lv, 0, top)]
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint
