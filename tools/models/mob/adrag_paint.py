# -*- coding: utf-8 -*-
"""灰ひきずりのメッシュの絵（12/04 夜）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/adrag_paint.py pal [<出力.png>]     # 配色 3 案の一覧
殻: 灰色の節、節の後ろの縁が暗い、上に積もる白い灰。体と脚は煤の黒。袋は麻の色に縫い目。光は小さな目だけ（敵意なし）。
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
    1: {'name': '1 灰の殻・煤の体・麻の袋',
        'sh': [(70, 68, 66), (100, 98, 94), (134, 130, 124), (172, 168, 160)],
        'ash': [(206, 202, 196)],
        'sk': [(24, 22, 22), (40, 36, 36), (60, 56, 54)],
        'ri': [(140, 60, 30), (200, 100, 40), (240, 150, 70)],
        'sa': [(120, 98, 66), (150, 126, 88), (180, 156, 114)],
        'rp': [(80, 62, 42), (110, 88, 60)],
        'gl': [(255, 170, 60), (255, 210, 120), (255, 240, 200)]},
    2: {'name': '2 煤の黒い殻・赤い縁',
        'sh': [(30, 28, 28), (46, 42, 42), (66, 62, 60), (90, 86, 82)],
        'ash': [(150, 146, 140)],
        'sk': [(120, 40, 26), (160, 60, 36), (196, 90, 56)],
        'ri': [(140, 60, 30), (200, 100, 40), (240, 150, 70)],
        'sa': [(120, 98, 66), (150, 126, 88), (180, 156, 114)],
        'rp': [(80, 62, 42), (110, 88, 60)],
        'gl': [(255, 120, 60), (255, 170, 120), (255, 220, 190)]},
    3: {'name': '3 錆の殻・灰の体',
        'sh': [(96, 54, 34), (130, 76, 48), (164, 102, 66), (196, 134, 92)],
        'ash': [(190, 184, 176)],
        'sk': [(60, 58, 56), (86, 84, 80), (112, 110, 104)],
        'ri': [(140, 60, 30), (200, 100, 40), (240, 150, 70)],
        'sa': [(120, 98, 66), (150, 126, 88), (180, 156, 114)],
        'rp': [(80, 62, 42), (110, 88, 60)],
        'gl': [(255, 220, 120), (255, 240, 180), (255, 252, 230)]},
}


def _lv(n, steps, bias=0.0):
    lum = 0.40 + 0.52 * max(0.0, float(np.dot(n, L))) + 0.10 * float(n[1]) + bias
    return int(np.clip(round(lum * (steps - 1)), 0, steps - 1))


def painter_for(pal):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'sk'
        ramp = pal[mat]
        glow = np.zeros(k, bool)
        g = np.array(pal['gl'])
        if mat == 'gl':
            col = g[np.where(d < 0.4, 1, 2)]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        lv = np.full(k, _lv(n, len(ramp)))
        if mat == 'sh' and p.name.startswith('seg'):
            zc = p.V[:, 2].mean()
            lv = np.where(X[:, 2] > zc + 0.3, lv - 1, lv)  # 節の後ろの縁が暗い
        if mat == 'sa':
            lv = np.where((np.abs(X[:, 0] - p.V[:, 0].mean()) < 0.2), 0, lv)  # 袋の縫い目
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        if mat == 'sh' and n[1] > 0.85:
            col[:] = pal['ash'][0]  # 背のてっぺんに積もる灰
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(F, out):
    tiles = []
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 4.0, (512, 512))
        row = [K.render(F, yaw, pit, (360, 400), 14.0, (0, 4, 0), atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255))
               for yaw, pit in ((-35, 18), (145, 24))]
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
    import adrag_gen as G
    if sys.argv[1] == 'pal':
        pal_sheet(G.build(), sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/ash_dragger_mesh_pal_1204.png'))
