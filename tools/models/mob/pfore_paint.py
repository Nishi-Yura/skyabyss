# -*- coding: utf-8 -*-
"""坑頭（星の鼻の土竜）のメッシュの絵（12/04 夜）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/pfore_paint.py pal [<出力.png>]     # 配色 3 案の一覧
毛: 土竜のビロードの毛、短い毛並みの点と、背に坑の土の汚れ（下ほど土色）。肉: 桃色、鼻の触手は先ほど明るい。
骨: 黄ばんだ鯨骨、成長の筋。鉄: 錆。光は坑の灯と星の鼻の芯だけ（琥珀 1 色）。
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
    1: {'name': '1 焦茶の毛・鯨骨・琥珀の灯（今の色）',
        'hd': [(42, 34, 30), (64, 52, 44), (90, 72, 60), (120, 98, 80)],
        'le': [(60, 34, 22), (90, 52, 32), (122, 74, 44)],
        'rp': [(110, 70, 36), (150, 104, 56), (184, 140, 84)],
        'bn': [(150, 136, 110), (194, 180, 150), (222, 210, 182), (240, 232, 210)],
        'ir': [(54, 50, 50), (86, 70, 60), (130, 84, 52)],
        'fl': [(112, 70, 66), (152, 100, 92), (192, 136, 124)],
        'cl': [(36, 30, 28), (70, 60, 54), (110, 98, 86)],
        'sk': [(10, 8, 8), (24, 20, 18)],
        'gl': [(255, 170, 60), (255, 210, 120), (255, 240, 200)]},
    2: {'name': '2 灰青の毛・白骨・青白い灯',
        'hd': [(36, 40, 48), (56, 62, 72), (80, 88, 100), (108, 116, 128)],
        'le': [(50, 40, 36), (78, 62, 54), (106, 86, 74)],
        'rp': [(100, 84, 60), (140, 120, 90), (176, 156, 120)],
        'bn': [(170, 170, 164), (206, 206, 200), (230, 230, 226), (246, 246, 242)],
        'ir': [(54, 58, 62), (84, 90, 96), (120, 126, 132)],
        'fl': [(150, 90, 110), (196, 130, 150), (230, 170, 186)],
        'cl': [(30, 32, 36), (62, 66, 72), (100, 104, 110)],
        'sk': [(8, 8, 12), (20, 20, 26)],
        'gl': [(150, 220, 255), (200, 240, 255), (240, 252, 255)]},
    3: {'name': '3 赤土の毛・灰の骨・緑の灯',
        'hd': [(56, 30, 22), (84, 46, 32), (116, 66, 44), (148, 90, 60)],
        'le': [(40, 30, 26), (64, 50, 42), (90, 72, 60)],
        'rp': [(110, 90, 50), (150, 126, 76), (184, 160, 104)],
        'bn': [(130, 124, 114), (170, 164, 152), (204, 198, 186), (226, 222, 212)],
        'ir': [(50, 50, 46), (80, 78, 70), (116, 110, 96)],
        'fl': [(150, 80, 70), (196, 118, 100), (230, 160, 140)],
        'cl': [(36, 30, 28), (70, 60, 54), (110, 98, 86)],
        'sk': [(10, 8, 8), (24, 20, 18)],
        'gl': [(140, 255, 120), (190, 255, 170), (236, 255, 226)]},
}


def _lv(n, steps, bias=0.0):
    lum = 0.40 + 0.52 * max(0.0, float(np.dot(n, L))) + 0.10 * float(n[1]) + bias
    return int(np.clip(round(lum * (steps - 1)), 0, steps - 1))


def painter_for(pal):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'hd'
        ramp = pal[mat]
        glow = np.zeros(k, bool)
        if mat == 'gl':
            col = np.array(pal['gl'])[np.where(d < 0.4, 1, 2)]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        lv = np.full(k, _lv(n, len(ramp)))
        fin = np.isfinite(d)
        dm = d[fin].max() if fin.any() else 0.0
        if mat == 'hd':
            tuft = (((X[:, 0] * 0.9 + X[:, 1] * 0.5) % 2.2) < 0.45) & (((X[:, 2] * 0.8 - X[:, 1] * 0.3) % 2.6) < 1.0)
            lv = np.where(tuft, lv - 1, lv)
            col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
            dirt = (X[:, 1] < 8.0 + 2.0 * np.sin(X[:, 0] * 0.7 + X[:, 2] * 0.5))  # 足もとの坑の土
            col[dirt] = np.array(pal['le'])[np.clip(lv[dirt] - 1, 0, 2)]
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        if mat == 'bn':
            ring = (np.linalg.norm(X - p.V.mean(0), axis=1) % 1.6) < 0.35  # 成長の筋
            lv = np.where(ring, lv - 1, lv)
            if dm > 0.8:
                lv = np.where(d < 0.3, lv + 1, lv)
        if mat == 'fl' and p.name.startswith('star'):
            lv = np.where(np.linalg.norm(X - p.V[-1], axis=1) < 1.0, lv + 1, lv)
        if mat == 'ir':
            lv = np.where(n[1] > 0.5, 2, lv)  # 上を向く面に錆
        if mat == 'rp':
            lv = np.where(((X[:, 0] + X[:, 1] + X[:, 2]) % 1.4) < 0.5, lv - 1, lv)  # 撚り
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(F, out):
    tiles = []
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, (1024, 1024))
        row = [K.render(F, yaw, pit, (360, 400), 5.0, (0, 24, 0), atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255))
               for yaw, pit in ((-35, 10), (140, 18))]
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
    import pfore_gen as G
    if sys.argv[1] == 'pal':
        pal_sheet(G.build(), sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/pit_foreman_mesh_pal_1204.png'))
