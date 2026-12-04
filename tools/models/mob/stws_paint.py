# -*- coding: utf-8 -*-
"""迷い灯のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/stws_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め前・斜め後ろ）
枠は錆びた鉄（黒茶に赤錆の斑は面ごとの段で）・角に錆の明るい線。苔は暗い緑。
炎は青白く光る: 芯は白に近く、下と舌の縁ほど濃い水色。炎の前に黒い二つの目の穴（光らない）。尾と火の粉も光る。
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
    1: dict(name='1 錆びた鉄・暗い苔・青白い炎',
            ir=[(40, 30, 26), (62, 44, 34), (92, 60, 40), (138, 84, 50)],
            ms=[(40, 62, 36), (54, 82, 44), (72, 104, 54), (96, 128, 66)],
            fl=[(70, 170, 230), (130, 210, 250), (200, 240, 255), (244, 252, 255)], eye=(10, 14, 24)),
    2: dict(name='2 黒い鉄・灰の苔・緑の炎',
            ir=[(26, 26, 30), (40, 40, 46), (58, 58, 66), (86, 86, 96)],
            ms=[(70, 76, 66), (90, 96, 84), (112, 118, 104), (136, 142, 126)],
            fl=[(60, 190, 120), (120, 230, 170), (190, 250, 210), (240, 255, 244)], eye=(8, 20, 14)),
    3: dict(name='3 青銅・明るい苔・紫の炎',
            ir=[(50, 70, 60), (66, 96, 80), (90, 126, 104), (130, 164, 136)],
            ms=[(60, 96, 40), (80, 122, 50), (104, 148, 62), (132, 174, 80)],
            fl=[(150, 100, 230), (190, 150, 250), (226, 200, 255), (250, 244, 255)], eye=(20, 10, 30)),
}


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        nm = p.name
        mat = p.mat if p.mat in pal else 'ir'
        ramp = pal[mat]
        if mat == 'fl':
            r = np.hypot(X[:, 0], X[:, 2])
            lvl = np.full(k, 2)
            lvl[X[:, 1] < 16.6] = 1
            lvl[(d < 0.12)] = 1
            if nm.startswith('tongue') or nm.startswith('tail') or nm.startswith('mote'):
                lvl[:] = 1
                lvl[d > 0.25] = 2
            if nm in ('flame', 'flame_up'):
                lvl[(r < 1.2) & (X[:, 1] > 16.8) & (X[:, 1] < 21.0)] = 3
            col = np.array(ramp)[lvl]
            glow = np.ones(k, bool)
            if nm == 'flame' and n[2] < -0.3:   # 黒い二つの目の穴
                for s in (1, -1):
                    e = np.hypot(X[:, 0] - s * 0.95, (X[:, 1] - 18.4) * 0.75) < 0.5
                    col[e] = np.array(pal['eye'])
                    glow[e] = False
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        lv = np.full(k, _lv(n, len(ramp) - 1, 0.0))
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 2)]
        if mat == 'ir':
            col[d < 0.1] = np.array(ramp[3])
            if fi % 3 == 0 and nm in ('roof', 'floor'):
                col[(d > 0.3) & (d < 0.6)] = np.array(ramp[2])
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), np.zeros(k, bool)
    return paint


def pal_sheet(out):
    import stws_gen as G
    tiles = []
    F = G.build()
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 5.0, (512, 512))
        row = [K.render(F, yaw, pit, (300, 320), 12.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(40, 50, 80, 255)) for yaw, pit in ((-25, 10), (150, 12))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (610 * 3, 350), (20, 22, 30, 255))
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/stray_wisp_mesh_pal_1204.png'))
