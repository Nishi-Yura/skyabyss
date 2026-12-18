# -*- coding: utf-8 -*-
"""老番兵のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/elsn_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め前・斜め後ろ）
骨は黄ばんだ古い白で、縁は明るい。甲の板は青灰の石で、上を向く面に苔の斑、下の縁に暗い割れ目と中の琥珀の光（光る）。
盾の壁は石積み（横の目地と互い違いの縦の目地）。眼窩は黒に琥珀の点。腱は焦げ茶。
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
    1: dict(name='1 黄ばんだ骨・青灰の甲・苔・琥珀の継ぎ目',
            bn=[(140, 124, 92), (180, 164, 128), (212, 198, 162), (236, 226, 196)],
            st=[(40, 48, 60), (58, 68, 84), (80, 92, 110), (106, 118, 138)],
            ms=[(46, 70, 34), (62, 92, 44), (82, 116, 56), (106, 140, 72)],
            sn=[(46, 30, 20), (66, 44, 30), (88, 60, 40), (112, 80, 54)],
            wd=[(50, 36, 24), (70, 52, 36), (92, 70, 50), (116, 90, 66)],
            ir=[(40, 38, 40), (62, 60, 62), (88, 86, 88), (116, 114, 116)],
            dk=[(8, 8, 10), (14, 14, 16), (20, 20, 24), (28, 28, 32)],
            amb=(255, 176, 60), amb2=(255, 228, 150), seam=(16, 12, 10)),
    2: dict(name='2 白い骨・砂色の甲・苔・青の継ぎ目',
            bn=[(160, 156, 146), (198, 194, 184), (226, 222, 214), (246, 244, 238)],
            st=[(120, 100, 76), (150, 128, 100), (178, 156, 126), (204, 184, 156)],
            ms=[(46, 70, 34), (62, 92, 44), (82, 116, 56), (106, 140, 72)],
            sn=[(46, 30, 20), (66, 44, 30), (88, 60, 40), (112, 80, 54)],
            wd=[(50, 36, 24), (70, 52, 36), (92, 70, 50), (116, 90, 66)],
            ir=[(40, 38, 40), (62, 60, 62), (88, 86, 88), (116, 114, 116)],
            dk=[(8, 8, 10), (14, 14, 16), (20, 20, 24), (28, 28, 32)],
            amb=(90, 200, 255), amb2=(220, 246, 255), seam=(16, 12, 10)),
    3: dict(name='3 灰の骨・黒い甲・苔・赤の継ぎ目',
            bn=[(110, 106, 100), (146, 142, 134), (178, 174, 166), (206, 202, 194)],
            st=[(20, 22, 26), (32, 36, 42), (48, 52, 60), (68, 74, 84)],
            ms=[(46, 70, 34), (62, 92, 44), (82, 116, 56), (106, 140, 72)],
            sn=[(46, 30, 20), (66, 44, 30), (88, 60, 40), (112, 80, 54)],
            wd=[(50, 36, 24), (70, 52, 36), (92, 70, 50), (116, 90, 66)],
            ir=[(40, 38, 40), (62, 60, 62), (88, 86, 88), (116, 114, 116)],
            dk=[(8, 8, 10), (14, 14, 16), (20, 20, 24), (28, 28, 32)],
            amb=(255, 80, 50), amb2=(255, 200, 170), seam=(16, 12, 10)),
}


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        nm = p.name
        mat = p.mat if p.mat in pal else 'bn'
        ramp = pal[mat]
        lv = np.full(k, _lv(n, len(ramp), 0.0))
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        glow = np.zeros(k, bool)
        if mat == 'bn':
            col[d < 0.05] = np.array(ramp[3])
        if nm.startswith('shell'):
            if n[1] > 0.45:
                m = (np.sin(X[:, 0] * 1.3) + np.sin(X[:, 2] * 1.1 + X[:, 0] * 0.4)) > 0.9
                col[m] = np.array(pal['ms'][2])
            # 下の縁の割れ目と琥珀
            y0 = p.V[:, 1].min()
            low = (X[:, 1] - y0) < 1.4
            zig = np.abs(((X[:, 0] + X[:, 2]) * 0.9) % 2.0 - 1.0) * 0.5
            seam = low & ((X[:, 1] - y0) < 0.6 + zig)
            col[seam] = np.array(pal['seam'])
            core = seam & ((X[:, 1] - y0) < 0.35 + zig * 0.6) & (np.abs(n[1]) < 0.7)
            col[core] = np.array(pal['amb'])
            glow |= core
            col[(d < 0.04) & ~seam] = np.array(ramp[3])
        if nm == 'sh_wall' and abs(n[0]) > 0.5:
            row = np.floor(X[:, 1] / 2.6)
            col[(X[:, 1] % 2.6) < 0.3] = np.array(ramp[0])
            col[((X[:, 2] + row * 1.7) % 3.4) < 0.3] = np.array(ramp[0])
        if nm.startswith('sh_merlon') or nm == 'sh_wall':
            col[d < 0.04] = np.array(ramp[3])
        if nm == 'cavity' and n[2] < -0.3:
            for sx in (-1.6, 1.6):
                c = np.hypot(X[:, 0] - sx, X[:, 1] - 29.6) < 0.45
                col[c] = np.array(pal['amb'])
                glow |= c
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import elsn_gen as G
    tiles = []
    F = G.build()
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, (512, 512))
        row = [K.render(F, yaw, pit, (300, 300), 5.6, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((-30, 8), (150, 10))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (610 * 3, 330), (20, 22, 30, 255))
    dr = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for i, (nm, row) in enumerate(tiles):
        dr.text((i * 610 + 6, 4), nm, fill=(230, 230, 230), font=font)
        for j, im in enumerate(row):
            sheet.paste(im, (i * 610 + j * 300, 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    if sys.argv[1] == 'pal':
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/elder_sentinel_mesh_pal_1204.png'))
