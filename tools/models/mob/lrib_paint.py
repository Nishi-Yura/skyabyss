# -*- coding: utf-8 -*-
"""肋の主のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/lrib_paint.py pal [<出力.png>]     # 配色 3 案の一覧
骨は 5 段（影の側を紫へ）、骨の節（両端）は 1 段暗く、縦のひびの線。肉は紅 4 段で、肋の間から覗く筋（横の縞）。
布は暗い紅で裾は擦れて黒い。光る所は目・胸の芯・灯の火だけ（発光マスク）。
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
    1: {'name': '1 古い骨・紅の肉・灯の橙',
        'bn': [(92, 80, 84), (146, 132, 120), (196, 182, 160), (226, 214, 190), (244, 236, 214)],
        'fl': [(70, 10, 22), (118, 22, 36), (164, 40, 50), (204, 74, 74)],
        'cl': [(34, 10, 16), (58, 18, 26), (86, 28, 36), (116, 42, 48)],
        'ir': [(26, 24, 30), (46, 42, 50), (70, 64, 72), (98, 90, 96)],
        'wd': [(40, 26, 22), (64, 42, 32), (92, 62, 44), (120, 86, 60)],
        'sk': [(10, 6, 8), (24, 12, 16)],
        'gl': [(240, 130, 40), (255, 190, 90), (255, 238, 180)]},
    2: {'name': '2 白い骨・黒い肉・青い灯',
        'bn': [(110, 112, 126), (164, 166, 176), (208, 210, 214), (232, 232, 232), (248, 248, 244)],
        'fl': [(22, 18, 30), (38, 30, 48), (58, 46, 70), (82, 66, 96)],
        'cl': [(20, 20, 34), (34, 34, 54), (50, 50, 76), (70, 70, 100)],
        'ir': [(26, 28, 36), (46, 50, 60), (70, 76, 88), (98, 104, 116)],
        'wd': [(36, 30, 30), (58, 48, 46), (84, 72, 66), (112, 98, 88)],
        'sk': [(6, 6, 10), (16, 16, 24)],
        'gl': [(80, 170, 255), (150, 210, 255), (225, 245, 255)]},
    3: {'name': '3 黄ばんだ骨・錆の肉・緑の灯',
        'bn': [(96, 84, 60), (150, 134, 96), (196, 180, 132), (224, 210, 164), (240, 230, 190)],
        'fl': [(72, 34, 16), (116, 58, 26), (156, 86, 40), (192, 118, 60)],
        'cl': [(36, 30, 18), (58, 48, 28), (82, 68, 40), (108, 92, 56)],
        'ir': [(30, 30, 26), (50, 50, 44), (74, 74, 64), (100, 100, 88)],
        'wd': [(40, 30, 20), (64, 48, 30), (92, 70, 44), (120, 94, 60)],
        'sk': [(8, 8, 6), (20, 18, 12)],
        'gl': [(110, 230, 90), (170, 250, 140), (230, 255, 210)]},
}


def _lv(n, steps, bias=0.0):
    lum = 0.40 + 0.52 * max(0.0, float(np.dot(n, L))) + 0.10 * float(n[1]) + bias
    return int(np.clip(round(lum * (steps - 1)), 0, steps - 1))


def painter_for(pal):
    ext = {}

    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'bn'
        ramp = pal[mat]
        glow = np.zeros(k, bool)
        if mat == 'gl':
            lv = np.where(d < 0.45, 1, 2) if p.name.startswith(('eye', 'heart')) else np.where(d < 0.45, 0, 1)
            col = np.array(ramp)[lv]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        bias = {'cl': -0.04, 'fl': -0.02}.get(mat, 0.0)
        lv = np.full(k, _lv(n, len(ramp), bias))
        wide = d.max() > 1.1 if np.isfinite(d).any() else False
        if wide:
            lv = np.where(d < 0.5, lv - 1, lv)
        if mat == 'bn':
            if p.name not in ext:
                ext[p.name] = (p.V.min(0), p.V.max(0))
            lo, hi = ext[p.name]
            ax = int(np.argmax(hi - lo))
            t = (X[:, ax] - lo[ax]) / max(hi[ax] - lo[ax], 1e-6)
            lv = np.where((t < 0.08) | (t > 0.92), lv - 1, lv)  # 節は暗く
            crack = ((X[:, 0] * 0.9 + X[:, 2] * 0.6 + X[:, 1] * 0.25) % 3.1) < 0.18
            lv = np.where(crack & (t > 0.2) & (t < 0.8), lv - 1, lv)
        if mat == 'fl':
            lv = np.where((X[:, 1] % 1.6) < 0.35, lv - 1, lv)  # 肉の筋
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        if mat == 'cl':
            if p.name not in ext:
                ext[p.name] = (p.V.min(0), p.V.max(0))
            lo, hi = ext[p.name]
            col[X[:, 1] < lo[1] + 2.4] = pal['sk'][1]  # 裾は擦れて黒い
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(F, out):
    tiles = []
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, (1024, 1024))
        row = [K.render(F, yaw, pit, (360, 440), 5.0, (0, 32, 0), atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255))
               for yaw, pit in ((-28, 8), (152, 10))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (730 * 3, 470), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 18)
    for i, (nm, row) in enumerate(tiles):
        d.text((i * 730 + 6, 4), nm, fill=(230, 230, 230), font=font)
        for j, im in enumerate(row):
            sheet.paste(im, (i * 730 + j * 360, 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    import lrib_gen as G
    if sys.argv[1] == 'pal':
        pal_sheet(G.build('A'), sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/lord_rib_mesh_pal_1204.png'))
