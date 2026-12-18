# -*- coding: utf-8 -*-
"""老いた歩哨のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/elsy_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め前・斜め後ろ）
骨は湿った灰で、上を向く面に苔の斑。茸の笠は黄土で同心の輪（濃い帯）、縁は明るい。笠の裏のひだと小さな茸の傘は黄緑に光る。
殻は白で放射の筋（薄紫）と斜めの割れ目（暗い）。蔦は濃い緑に葉の明るい点。眼窩は黒に黄緑の点。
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
HINGE = np.array((9.4, 19.4, 0.0))

PALETTES = {
    1: dict(name='1 湿った灰の骨・苔・黄土の茸・黄緑の光',
            bn=[(98, 98, 90), (132, 132, 122), (162, 162, 150), (190, 190, 176)],
            mo=[(34, 60, 30), (48, 82, 40), (66, 106, 52), (90, 132, 66)],
            fu=[(120, 82, 40), (156, 112, 58), (188, 142, 80), (216, 176, 112)],
            sh=[(176, 170, 176), (206, 200, 206), (228, 224, 230), (244, 242, 246)],
            vn=[(24, 44, 22), (34, 60, 30), (46, 78, 40), (62, 98, 52)],
            dk=[(8, 10, 8), (14, 16, 14), (20, 24, 20), (28, 32, 28)],
            gl=(196, 255, 110), gl2=(240, 255, 200), ray=(150, 128, 176), crack=(70, 60, 74)),
    2: dict(name='2 白い骨・青苔・赤茶の茸・水色の光',
            bn=[(140, 138, 130), (176, 174, 166), (206, 204, 196), (230, 228, 222)],
            mo=[(30, 60, 64), (40, 82, 86), (54, 104, 108), (74, 130, 132)],
            fu=[(110, 46, 30), (146, 64, 42), (178, 88, 60), (206, 120, 86)],
            sh=[(176, 170, 176), (206, 200, 206), (228, 224, 230), (244, 242, 246)],
            vn=[(24, 44, 22), (34, 60, 30), (46, 78, 40), (62, 98, 52)],
            dk=[(8, 10, 8), (14, 16, 14), (20, 24, 20), (28, 32, 28)],
            gl=(120, 230, 255), gl2=(220, 248, 255), ray=(120, 140, 180), crack=(60, 64, 80)),
    3: dict(name='3 黒ずんだ骨・枯れ苔・白い茸・橙の光',
            bn=[(60, 58, 54), (84, 82, 76), (108, 106, 98), (134, 132, 122)],
            mo=[(70, 66, 34), (92, 88, 46), (116, 110, 60), (142, 134, 78)],
            fu=[(170, 164, 150), (200, 194, 180), (224, 218, 204), (242, 238, 228)],
            sh=[(176, 170, 176), (206, 200, 206), (228, 224, 230), (244, 242, 246)],
            vn=[(24, 44, 22), (34, 60, 30), (46, 78, 40), (62, 98, 52)],
            dk=[(8, 10, 8), (14, 16, 14), (20, 24, 20), (28, 32, 28)],
            gl=(255, 170, 70), gl2=(255, 232, 190), ray=(150, 128, 176), crack=(70, 60, 74)),
}


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        nm = p.name
        if p.mat == 'gl':
            col = np.tile(np.array(pal['gl']), (k, 1))
            col[d < 0.1] = np.array(pal['gl2'])
            if nm == 'gills':
                col[(np.arctan2(X[:, 0], X[:, 2] + 1.8) * 6.0 % 1.0) < 0.3] = np.array(pal['fu'][1])
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), np.ones(k, bool)
        mat = p.mat if p.mat in pal else 'bn'
        ramp = pal[mat]
        lv = np.full(k, _lv(n, len(ramp), 0.0))
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        glow = np.zeros(k, bool)
        if mat == 'bn' and n[1] > 0.4:
            m = (np.sin(X[:, 0] * 2.1) + np.sin(X[:, 2] * 1.7 + X[:, 0])) > 1.1
            col[m] = np.array(pal['mo'][2])
        if mat == 'bn':
            col[d < 0.04] = np.array(ramp[3])
        if nm == 'cap':
            r = np.hypot(X[:, 0], X[:, 2] + 1.8)
            col[(np.abs((r % 2.2) - 1.1) < 0.2) & (n[1] > 0.3)] = np.array(ramp[0])
            col[d < 0.05] = np.array(ramp[3])
        if nm == 'shell':
            q = X - HINGE
            ang = np.arctan2(q[:, 2], -q[:, 1])
            col[np.abs((ang * 4.0) % 1.0 - 0.5) < 0.07] = np.array(pal['ray'])
            cz = -3.0 + (-q[:, 1]) * 0.55 + np.where(np.floor(X[:, 1]) % 2 == 0, 0.0, 0.8)
            col[np.abs(X[:, 2] - cz) < 0.45] = np.array(pal['crack'])
            col[d < 0.05] = np.array(ramp[3])
        if mat == 'vn':
            col[(np.sin(X[:, 1] * 4.0 + X[:, 2] * 3.0) > 0.85)] = np.array(pal['mo'][3])
        if nm == 'cavity' and n[2] < -0.3:
            for sx in (-1.0, 1.0):
                c = np.hypot(X[:, 0] - sx, X[:, 1] - 29.2) < 0.35
                col[c] = np.array(pal['gl'])
                glow |= c
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import elsy_gen as G
    tiles = []
    F = G.build()
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, (512, 512))
        row = [K.render(F, yaw, pit, (300, 300), 6.6, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((-30, 8), (150, 10))]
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/elder_sentry_mesh_pal_1204.png'))
