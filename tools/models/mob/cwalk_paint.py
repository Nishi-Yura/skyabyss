# -*- coding: utf-8 -*-
"""逆さ歩きのメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/cwalk_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め・後ろ）
体は死んだ青灰の肌で、胸に白い肋の線（横の弧 4 本）と背骨の筋。布は濃い藍で裂け目の暗い筋。手足は骨の白で節の縁が明るい、爪は明るい白。
口と眼窩は黒、歯は白。両手の甲の目は赤く光る（光る所はここだけ。真ん中に縦の黒い瞳）。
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

_C = {
    'dk': [(6, 6, 8), (16, 16, 20)],
    'wt': [(214, 212, 204), (232, 230, 224), (244, 244, 238), (252, 252, 250)],
    'cw': [(214, 214, 210), (232, 232, 228), (246, 246, 244), (255, 255, 255)],
}

PALETTES = {
    1: dict(_C, name='1 死んだ青灰・濃い藍の布・赤い目',
            sk=[(70, 80, 92), (92, 104, 116), (116, 128, 140), (142, 154, 164)], rib=(196, 204, 210),
            bn=[(160, 160, 152), (190, 190, 182), (216, 216, 208), (236, 236, 230)],
            cl=[(18, 22, 44), (28, 34, 64), (40, 48, 86), (56, 64, 108)],
            gl=[(220, 30, 30), (255, 120, 90)]),
    2: dict(_C, name='2 蝋の黄白・黒い布・緑の目',
            sk=[(150, 140, 112), (176, 166, 136), (200, 192, 162), (222, 216, 190)], rib=(236, 232, 214),
            bn=[(170, 164, 146), (198, 192, 174), (222, 218, 202), (240, 238, 226)],
            cl=[(14, 14, 16), (24, 24, 28), (36, 36, 42), (52, 52, 58)],
            gl=[(60, 220, 90), (180, 255, 190)]),
    3: dict(_C, name='3 灰紫・赤黒い布・金の目',
            sk=[(80, 66, 90), (102, 86, 114), (126, 108, 138), (152, 134, 162)], rib=(206, 196, 214),
            bn=[(156, 150, 156), (186, 180, 186), (212, 208, 212), (234, 230, 234)],
            cl=[(44, 14, 18), (64, 22, 28), (86, 32, 40), (110, 46, 54)],
            gl=[(240, 180, 40), (255, 230, 130)]),
}


def _painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'sk'
        nm = p.name
        glow = np.zeros(k, bool)
        ramp = pal[mat]
        if mat == 'gl':
            col = np.array(ramp)[np.where(d < 0.2, 0, 1)]
            c = p.V.mean(0)
            pupil = (np.abs(X[:, 0] - c[0]) < 0.14) & (np.abs(X[:, 2] - c[2]) < 0.55) & (X[:, 1] > c[1])
            col[pupil] = np.array((10, 4, 4))
            glow[:] = True
            glow[pupil] = False
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        if mat == 'dk':
            col = np.array(ramp)[np.zeros(k, int)]
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        lv = np.full(k, _lv(n, len(ramp), 0.0))
        lv = np.where(d < 0.2, lv + 1, lv)
        if mat == 'cl':
            lv = np.where((X[:, 0] * 1.3 % 1.3) < 0.2, lv - 1, lv)
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        if nm == 'chest' and n[2] < 0.3:
            rib = (np.abs(((X[:, 1] - 9.2) % 1.4) - 0.7) < 0.17) & (np.abs(X[:, 0]) > 0.5)
            col[rib] = np.array(pal['rib'])
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


import meshstage  # noqa: E402
TEX_STAGES = ('_s1', '_s2')
painter_for = meshstage.staged(_painter_for, 'gl')


def pal_sheet(out):
    import cwalk_gen as G
    tiles = []
    F = G.build()
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 5.0, (1024, 1024))
        row = [K.render(F, yaw, pit, (360, 400), 9.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((-30, 12), (150, 12))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (730 * 3, 430), (20, 22, 30, 255))
    dr = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 18)
    for i, (nm, row) in enumerate(tiles):
        dr.text((i * 730 + 6, 4), nm, fill=(230, 230, 230), font=font)
        for j, im in enumerate(row):
            sheet.paste(im, (i * 730 + j * 360, 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    if sys.argv[1] == 'pal':
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/ceiling_walker_mesh_pal_1204.png'))
