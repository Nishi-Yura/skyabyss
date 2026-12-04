# -*- coding: utf-8 -*-
"""雷角の大羊のメッシュの絵（12/04 夜）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/sram_paint.py pal [<出力.png>]     # 配色 3 案の一覧
毛: 雷雲の灰、房の下が暗く上が明るい、細かな縮れの点。毛の中を走る稲妻の筋が光る。
角: 巻きに沿った輪の稜（年輪）が明るい、根は黒く先が淡い。顔と脚は黒。光は目と毛の稲妻（1 色）。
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
    1: {'name': '1 雷雲の灰の毛・黒い顔・水色の稲妻',
        'wl': [(66, 70, 84), (98, 104, 120), (136, 142, 158), (180, 186, 200)],
        'fc': [(22, 22, 26), (38, 38, 44), (60, 60, 68)],
        'hn': [(40, 36, 32), (92, 84, 70), (150, 140, 118), (204, 196, 172)],
        'hf': [(16, 14, 14), (30, 28, 26)],
        'gl': [(140, 220, 255), (200, 240, 255), (240, 252, 255)]},
    2: {'name': '2 白い毛・灰の顔・黄の稲妻',
        'wl': [(160, 160, 160), (196, 196, 194), (226, 226, 222), (246, 246, 242)],
        'fc': [(70, 70, 74), (100, 100, 104), (130, 130, 134)],
        'hn': [(60, 50, 40), (120, 104, 80), (176, 160, 128), (220, 208, 180)],
        'hf': [(16, 14, 14), (30, 28, 26)],
        'gl': [(255, 220, 80), (255, 240, 160), (255, 252, 226)]},
    3: {'name': '3 藍の毛・黒い顔・紫の稲妻',
        'wl': [(30, 36, 70), (46, 54, 100), (68, 78, 134), (100, 110, 170)],
        'fc': [(18, 18, 24), (32, 32, 42), (52, 52, 66)],
        'hn': [(30, 28, 30), (80, 76, 80), (136, 130, 136), (190, 186, 192)],
        'hf': [(16, 14, 14), (30, 28, 26)],
        'gl': [(200, 140, 255), (226, 190, 255), (248, 236, 255)]},
}


def _lv(n, steps, bias=0.0):
    lum = 0.40 + 0.52 * max(0.0, float(np.dot(n, L))) + 0.10 * float(n[1]) + bias
    return int(np.clip(round(lum * (steps - 1)), 0, steps - 1))


def painter_for(pal):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'wl'
        ramp = pal[mat]
        glow = np.zeros(k, bool)
        g = np.array(pal['gl'])
        if mat == 'gl':
            col = g[np.where(d < 0.4, 1, 2)]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        lv = np.full(k, _lv(n, len(ramp)))
        if mat == 'wl':
            curl = ((np.floor(X[:, 0] * 1.3) + np.floor(X[:, 1] * 1.3) * 5 + np.floor(X[:, 2] * 1.3) * 3) % 13) == 0
            lv = np.where(curl & (p.name == 'bib'), lv - 1, lv)  # 点は胸の毛だけ（体に散らすと汚れに見える）
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        if mat == 'wl' and p.name.startswith('puff'):  # storm cloud: dark belly, and the lightning shows as a lit seam under each puff
            col[:] = np.array(ramp)[np.clip(lv + (1 if n[1] > 0.5 else 0) - (2 if n[1] < -0.3 else 0), 0, len(ramp) - 1)]
            if -0.32 < n[1] < -0.02:
                seam = ((np.floor(X[:, 0] * 0.8) + np.floor(X[:, 2] * 0.8)) % 3) != 0
                col[seam] = g[0]
                glow = glow | seam
        if mat == 'hn':
            t = np.linalg.norm(X - p.V[0], axis=1)
            ring = (t % 1.6) < 0.35
            base = np.clip((t / 9.0).astype(int) + 1, 1, 3)
            col = np.array(ramp)[np.where(ring, np.clip(base + 1, 0, 3), base)]
            col[t < 1.6] = ramp[0]
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(F, out):
    tiles = []
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, (1024, 1024))
        row = [K.render(F, yaw, pit, (360, 400), 6.0, (0, 18, 0), atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255))
               for yaw, pit in ((-40, 12), (140, 20))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (730 * 3, 430), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 18)
    for i, (nm, row) in enumerate(tiles):
        d.text((i * 730 + 6, 4), nm, fill=(230, 230, 230), font=font)
        for j, im in enumerate(row):
            sheet.paste(im, (i * 730 + j * 360, 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    import sram_gen as G
    if sys.argv[1] == 'pal':
        pal_sheet(G.build(), sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/storm_ram_mesh_pal_1204.png'))
