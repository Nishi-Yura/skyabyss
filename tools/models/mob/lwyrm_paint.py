# -*- coding: utf-8 -*-
"""熔岩の大蛇のメッシュの絵（12/04 夜）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/lwyrm_paint.py pal [<出力.png>]     # 配色 3 案の一覧
黒石の鱗: 斜めの格子の鱗、鱗の中ほどが明るい。継ぎ目は暗く、一部の継ぎ目が熾で光る（下ほど多い）。
黒曜（角・棘・扇の刃）: 黒紫、縁に明るい筋。喉の帯と扇の膜: 熾が透ける（芯が光る）。光は熾の色 1 つ。
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
L = K._unit([-0.45, 0.8, -0.55])
PICK = 1

PALETTES = {
    1: {'name': '1 黒石・黒曜・熾の橙（今の色）',
        'rk': [(22, 18, 20), (38, 32, 32), (58, 48, 46), (82, 68, 62)],
        'ob': [(18, 14, 26), (36, 28, 50), (64, 52, 84), (110, 96, 132)],
        'th': [(90, 30, 14), (140, 50, 20), (184, 64, 26)],
        'bn': [(150, 138, 120), (196, 184, 162), (226, 216, 196)],
        'gl': [(184, 64, 26), (240, 120, 40), (255, 200, 90)]},
    2: {'name': '2 灰の玄武・赤銅・白熱',
        'rk': [(40, 40, 44), (62, 62, 66), (88, 86, 88), (116, 112, 110)],
        'ob': [(60, 30, 20), (96, 50, 30), (140, 80, 48), (186, 124, 80)],
        'th': [(120, 50, 20), (180, 90, 30), (230, 140, 50)],
        'bn': [(150, 138, 120), (196, 184, 162), (226, 216, 196)],
        'gl': [(255, 170, 60), (255, 220, 120), (255, 250, 210)]},
    3: {'name': '3 赤黒の岩・黒曜・紅',
        'rk': [(34, 14, 14), (56, 24, 22), (82, 36, 30), (110, 52, 42)],
        'ob': [(14, 12, 16), (30, 26, 34), (54, 48, 60), (92, 86, 100)],
        'th': [(110, 20, 20), (160, 30, 30), (210, 50, 40)],
        'bn': [(150, 138, 120), (196, 184, 162), (226, 216, 196)],
        'gl': [(220, 40, 40), (255, 90, 60), (255, 170, 120)]},
}


def _lv(n, steps, bias=0.0):
    lum = 0.40 + 0.52 * max(0.0, float(np.dot(n, L))) + 0.10 * float(n[1]) + bias
    return int(np.clip(round(lum * (steps - 1)), 0, steps - 1))


def painter_for(pal):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'rk'
        ramp = pal[mat]
        glow = np.zeros(k, bool)
        g = np.array(pal['gl'])
        if mat == 'gl':
            col = g[np.where(d < 0.4, 1, 2)]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        lv = np.full(k, _lv(n, len(ramp)))
        fin = np.isfinite(d)
        dm = d[fin].max() if fin.any() else 0.0
        if mat == 'rk':
            u = (X[:, 0] * 0.62 + X[:, 2] * 0.62 + X[:, 1] * 0.45) / 2.6
            w = (X[:, 0] * 0.62 - X[:, 2] * 0.62 + X[:, 1] * 0.45) / 2.6
            fu, fw = u % 1.0, w % 1.0
            mid = (np.abs(fu - 0.5) < 0.22) & (np.abs(fw - 0.5) < 0.22)
            seam = (fu < 0.11) | (fw < 0.11)
            cell = (np.floor(u) * 7 + np.floor(w) * 13) % 5
            hot = seam & ((cell < 2) | (X[:, 1] < 4.0 + (cell % 2) * 2.0)) & (n[1] < 0.75)
            lv = np.where(mid, lv + 1, lv)
            lv = np.where(seam, 0, lv)
            col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
            col[hot] = g[0]
            glow = glow | hot
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        if mat == 'ob':
            if dm > 0.8:
                lv = np.where(d < 0.3, lv + 1, lv - 1)
        if mat == 'th':
            col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
            core = fin & (d > dm * (0.72 if p.name.endswith('_web') else 0.45)) if dm > 0.6 else np.ones(k, bool)
            if p.name.endswith('_web'):
                col[:] = np.array(ramp)[np.where(d < 0.5, 0, 1)]
            col[core] = g[np.where(d[core] > dm * 0.75, 1, 0)] if dm > 0.6 else g[0]
            glow = glow | core
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        if mat == 'bn':
            lv = np.where(np.linalg.norm(X - p.V[-1], axis=1) < 0.8, lv + 1, lv)
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(F, out):
    tiles = []
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, (1024, 1024))
        row = [K.render(F, yaw, pit, (360, 420), 4.4, (0, 22, -2), atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255))
               for yaw, pit in ((-35, 10), (140, 18))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (730 * 3, 450), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 18)
    for i, (nm, row) in enumerate(tiles):
        d.text((i * 730 + 6, 4), nm, fill=(230, 230, 230), font=font)
        for j, im in enumerate(row):
            sheet.paste(im, (i * 730 + j * 360, 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    import lwyrm_gen as G
    if sys.argv[1] == 'pal':
        pal_sheet(G.build(), sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/lava_wyrm_mesh_pal_1204.png'))
