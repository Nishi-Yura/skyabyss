# -*- coding: utf-8 -*-
"""熔岩の蛞蝓のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/lslg_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め前・斜め後ろ）
皮は焦げ茶がかった炭色で、脇に明るい筋の縞（前後に流れる 2 本）。玄武岩の板は青みの灰で、縁が明るく、板の面に六角の割れの線。
足の縁は灰の黄土で、縁が暗い。目と唇は骨の生成り（目の真ん中に黒い点）。光る所は板の下の熔けた肉の上の面だけ（橙、筋が黄）。
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402
from abfl_paint import _lv  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
PICK = 1

PALETTES = {
    1: dict(name='1 炭色の皮・青みの玄武岩・橙の火',
            sk=[(30, 24, 22), (42, 34, 30), (56, 46, 40), (72, 60, 52)], stripe=(98, 84, 72),
            ba=[(46, 52, 62), (62, 70, 82), (80, 90, 104), (100, 112, 128)], crack=(30, 34, 42),
            ft=[(110, 96, 70), (134, 118, 88), (156, 140, 108), (176, 160, 128)],
            bn=[(196, 186, 160), (222, 214, 192), (238, 232, 214), (248, 244, 232)],
            mg=[(255, 110, 20), (255, 210, 80)]),
    2: dict(name='2 赤黒い皮・黒い岩・赤い火',
            sk=[(40, 16, 14), (56, 24, 20), (74, 34, 28), (94, 46, 38)], stripe=(130, 70, 50),
            ba=[(24, 22, 24), (36, 34, 36), (50, 48, 50), (66, 64, 66)], crack=(12, 10, 12),
            ft=[(80, 60, 50), (100, 78, 64), (122, 96, 80), (144, 116, 98)],
            bn=[(210, 196, 170), (230, 220, 198), (242, 236, 220), (250, 248, 240)],
            mg=[(255, 50, 20), (255, 160, 60)]),
    3: dict(name='3 灰の皮・茶の岩・黄の火',
            sk=[(60, 58, 56), (78, 76, 72), (98, 96, 90), (120, 116, 110)], stripe=(150, 146, 136),
            ba=[(70, 50, 36), (90, 66, 48), (112, 84, 62), (136, 104, 78)], crack=(44, 30, 22),
            ft=[(140, 132, 110), (164, 156, 132), (186, 178, 154), (206, 198, 176)],
            bn=[(200, 196, 186), (222, 218, 208), (238, 236, 228), (250, 248, 242)],
            mg=[(255, 190, 30), (255, 250, 160)]),
}


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'sk'
        nm = p.name
        glow = np.zeros(k, bool)
        if mat == 'mg':
            if n[1] > 0.5:
                col = np.tile(np.array(pal['mg'][0]), (k, 1))
                vein = np.abs(np.sin(X[:, 0] * 1.4 + X[:, 2] * 0.9)) < 0.18
                col[vein] = np.array(pal['mg'][1])
                glow[:] = True
                return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
            mat = 'sk'
        ramp = pal[mat]
        lv = np.full(k, _lv(n, len(ramp), 0.0))
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        if mat == 'sk':
            if abs(n[0]) > 0.4:
                band = (np.abs(X[:, 1] - 3.0) < 0.25) | (np.abs(X[:, 1] - 4.6) < 0.2)
                col[band] = np.array(pal['stripe'])
        if mat == 'ba':
            u, w = X[:, 0] * 1.0 + X[:, 1] * 0.5, X[:, 2] * 1.0 - X[:, 1] * 0.3
            hexl = (np.abs(((u + 0.5 * np.floor(w / 1.7)) % 2.0) - 1.0) < 0.1) | (np.abs((w % 1.7) - 0.85) < 0.08)
            col[hexl] = np.array(pal['crack'])
            col[d < 0.14] = np.array(ramp[3])
        if mat == 'ft':
            col[d < 0.2] = np.array(ramp[0])
        if mat == 'bn':
            if nm.startswith('eye'):
                c = p.V.mean(0)
                col[(np.hypot(X[:, 0] - c[0], X[:, 1] - c[1]) < 0.3) & (X[:, 2] < c[2])] = np.array((10, 8, 8))
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import lslg_gen as G
    tiles = []
    F = G.build()
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, (512, 512))
        row = [K.render(F, yaw, pit, (300, 260), 8.5, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((-35, 20), (140, 25))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (610 * 3, 290), (20, 22, 30, 255))
    dr = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 18)
    for i, (nm, row) in enumerate(tiles):
        dr.text((i * 610 + 6, 4), nm, fill=(230, 230, 230), font=font)
        for j, im in enumerate(row):
            sheet.paste(im, (i * 610 + j * 300, 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    if sys.argv[1] == 'pal':
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/lava_slug_mesh_pal_1204.png'))
