# -*- coding: utf-8 -*-
"""晶の大蜥蜴のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/clizm_paint.py pal [<出力.png>]     # 配色 3 案の一覧
鱗: 菱の格子の溝、背に横の暗い帯（尾は輪の縞）、腹は明るい段。晶: 面ごとに明暗をはっきり、芯の筋と先の 1/4 が光る。
光る所は晶の芯の筋・晶の先・左の眼の瞳だけ（発光マスク）。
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
    1: {'name': '1 黒鉄の鱗・灰の腹・空色の晶',
        'sc': [(22, 26, 36), (38, 44, 58), (58, 66, 82), (82, 92, 108), (108, 118, 132)],
        'bl': [(70, 72, 80), (104, 104, 108), (136, 134, 134)],
        'cy': [(60, 110, 170), (110, 170, 230), (170, 214, 250), (226, 244, 255)],
        'cl': [(150, 150, 140), (196, 192, 178), (226, 222, 206)],
        'ey': [(200, 220, 255), (240, 248, 255)],
        'sk': [(6, 8, 12), (16, 18, 24)],
        'gl': [(140, 210, 255), (200, 236, 255), (240, 250, 255)]},
    2: {'name': '2 砂色の鱗・白い腹・紫の晶',
        'sc': [(76, 60, 44), (110, 88, 64), (146, 120, 88), (178, 152, 114), (206, 182, 142)],
        'bl': [(170, 160, 140), (206, 198, 178), (232, 226, 208)],
        'cy': [(90, 60, 150), (140, 100, 210), (190, 156, 240), (236, 220, 255)],
        'cl': [(60, 50, 44), (90, 76, 64), (120, 104, 88)],
        'ey': [(230, 210, 120), (255, 240, 180)],
        'sk': [(16, 10, 6), (30, 20, 14)],
        'gl': [(200, 150, 255), (226, 196, 255), (246, 236, 255)]},
    3: {'name': '3 苔緑の鱗・黄の腹・黄の晶',
        'sc': [(24, 36, 28), (40, 58, 42), (60, 82, 58), (86, 108, 76), (114, 134, 96)],
        'bl': [(150, 140, 90), (186, 176, 118), (214, 206, 150)],
        'cy': [(150, 120, 30), (210, 180, 60), (240, 220, 120), (255, 246, 200)],
        'cl': [(40, 36, 30), (66, 60, 50), (96, 88, 74)],
        'ey': [(240, 120, 60), (255, 190, 130)],
        'sk': [(6, 10, 6), (16, 22, 14)],
        'gl': [(255, 220, 80), (255, 238, 150), (255, 250, 220)]},
}


def _lv(n, steps, bias=0.0):
    lum = 0.40 + 0.52 * max(0.0, float(np.dot(n, L))) + 0.10 * float(n[1]) + bias
    return int(np.clip(round(lum * (steps - 1)), 0, steps - 1))


def painter_for(pal):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'sc'
        ramp = pal[mat]
        glow = np.zeros(k, bool)
        if mat == 'gl':
            col = np.array(ramp)[np.where(d < 0.4, 1, 2)]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        if mat == 'cy':
            # 面ごとにはっきり: 光の向きで 4 段。芯の筋（面の中央の縦線）と先の 1/4 が光る
            lum = 0.25 + 0.75 * max(0.0, float(np.dot(n, L)))
            lv = np.full(k, int(np.clip(round(lum * 3), 0, 3)))
            col = np.array(ramp)[lv]
            base, tip = p.V[0:6].mean(0), p.V[-1]
            ax = tip - base
            ln = np.linalg.norm(ax) + 1e-9
            t = (X - base) @ (ax / ln) / ln
            hot = t > 0.78
            core = (d > 0.55) & (t > 0.2) & (t < 0.78)
            col[core] = pal['gl'][0]
            col[hot] = pal['gl'][1]
            glow = hot | core
            col[t < 0.12] = ramp[0]  # 根元は体に食い込んで暗い
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        lv = np.full(k, _lv(n, len(ramp), -0.03 if mat == 'sc' else 0.0))
        wide = d.max() > 1.1 if np.isfinite(d).any() else False
        if wide:
            lv = np.where(d < 0.5, lv - 1, lv)
        if mat == 'sc':
            scale = ((np.abs((X[:, 0] + X[:, 2]) % 2.4 - 1.2) < 0.18) | (np.abs((X[:, 0] - X[:, 2]) % 2.4 - 1.2) < 0.18))
            lv = np.where(scale & (n[1] > -0.3), lv - 1, lv)
            band = (np.abs(((X[:, 2] + 1.0) % 7.0) - 3.5) < 0.9) & (X[:, 1] > 15.0) & (n[1] > 0.2)  # 背の横帯
            lv = np.where(band, lv - 1, lv)
            under = n[1] < -0.5
            lv = np.where(under, lv + 1, lv)
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        if p.name in ('torso', 'should', 'hips'):  # 背の晶の根から脇腹へ下る晶の筋（光る）。枝分かれするうねる線
            sx = np.abs(X[:, 0])
            wv = X[:, 2] + np.sin(X[:, 1] * 0.9 + sx * 0.5) * 1.4 + sx * 0.35
            vein = (np.abs((wv % 6.5) - 3.25) < 0.32) & (X[:, 1] > 13.5) & (X[:, 1] < 21.5) & (sx > 3.0)
            col[vein] = pal['gl'][0]
            glow = glow | vein
        if mat == 'sc' and p.name.startswith('tail'):
            ringz = (np.abs((X[:, 2] % 5.0) - 2.5) < 0.7)
            col[ringz] = ramp[0]
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(F, out):
    tiles = []
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, (1024, 1024))
        row = [K.render(F, yaw, pit, (360, 360), 5.0, (0, 18, 4), atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255))
               for yaw, pit in ((-50, 15), (130, 20))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (730 * 3, 390), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 18)
    for i, (nm, row) in enumerate(tiles):
        d.text((i * 730 + 6, 4), nm, fill=(230, 230, 230), font=font)
        for j, im in enumerate(row):
            sheet.paste(im, (i * 730 + j * 360, 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    import clizm_gen as G
    if sys.argv[1] == 'pal':
        pal_sheet(G.build(), sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/crystal_lizard_mesh_pal_1204.png'))
