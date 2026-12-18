# -*- coding: utf-8 -*-
"""帯電の羽虫のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/cmoth_paint.py pal [<出力.png>]     # 配色 3 案の一覧（形 1・形 3）
胴は凝灰、翅は淡い灰、触角は錆びた銅。翅の上の面は付け根から扇に広がる翅脈が光り、縁は一段暗い帯。
腹は節の帯。光るのは雷の玉・翅脈・眼だけ。段 2 は翅脈が増え、段 3 は全体が暗く割れた翅の割れ口が光る。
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
PICK = 2

PALETTES = {
    1: {'name': '1 凝灰の胴・灰の翅・錆銅・青白い雷',
        'tf': [(58, 54, 48), (88, 82, 72), (122, 115, 103), (155, 148, 133)],
        'wg': [(112, 118, 126), (150, 156, 164), (188, 193, 198), (220, 223, 226)],
        'cu': [(60, 76, 56), (90, 112, 84), (127, 156, 118), (168, 199, 157)],
        'dk': [(6, 8, 12), (16, 20, 28)],
        'gl': [(120, 170, 230), (190, 225, 250), (245, 252, 255)]},
    2: {'name': '2 黒い胴・青灰の翅・金の触角・黄の雷',
        'tf': [(22, 22, 28), (40, 40, 50), (62, 62, 76), (86, 86, 102)],
        'wg': [(64, 80, 100), (90, 110, 134), (122, 144, 168), (156, 178, 200)],
        'cu': [(110, 80, 30), (160, 120, 46), (204, 164, 70), (236, 204, 110)],
        'dk': [(4, 4, 8), (12, 12, 18)],
        'gl': [(240, 200, 60), (255, 232, 130), (255, 250, 210)]},
    3: {'name': '3 砂色の胴・白い翅・赤銅・紫の雷',
        'tf': [(98, 84, 64), (136, 118, 92), (172, 154, 124), (204, 188, 158)],
        'wg': [(150, 148, 152), (190, 188, 192), (222, 220, 224), (244, 243, 246)],
        'cu': [(96, 46, 30), (136, 70, 44), (174, 100, 66), (208, 136, 96)],
        'dk': [(12, 8, 16), (26, 18, 32)],
        'gl': [(170, 100, 250), (210, 160, 255), (240, 220, 255)]},
}


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        import cmoth_gen as G
        st = stage or G.STAGE or 1
        k = len(X)
        mat = p.mat if p.mat in pal else 'tf'
        ramp = pal[mat]
        glow = np.zeros(k, bool)
        g = np.array(pal['gl'])
        if mat == 'gl':
            col = g[np.where(d < 0.25, 1, 2)]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        lv = np.full(k, _lv(n, len(ramp), -0.08 * (st - 1)))
        if mat == 'tf' and p.name == 'abdom':
            band = (X[:, 2] % 1.4) < 0.4  # 腹の節
            lv = np.where(band, lv - 1, lv)
        if mat == 'tf' and p.name == 'thorax':
            lv = np.where(n[1] > 0.5, lv + 1, lv)  # 胸の背の毛が明るい
        vein = np.zeros(k, bool)
        if mat == 'wg':
            r = G.PIV['wing_l' if X[:, 0].mean() < 0 else 'wing_r']
            dx, dz = np.abs(X[:, 0] - r[0]), X[:, 2] - r[2]
            dist = np.hypot(dx, dz)
            angs = (-0.25, 0.2, 0.62) if st == 1 else (-0.3, -0.02, 0.26, 0.55, 0.85)  # 付け根から伸びる翅脈の向き（後ろへ広がる）
            vein = np.zeros(k, bool)
            for an in angs:
                vein = vein | ((np.abs(dx * np.sin(an) - dz * np.cos(an)) < 0.34) & (dx * np.cos(an) + dz * np.sin(an) > 2.2))
            edge = d < 0.18  # 翅の縁の帯
            lv = np.where(edge, lv - 1, lv)
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        if mat == 'wg':
            col[vein] = g[0]  # 翅脈は表も裏も雷の光
            glow = glow | vein
        if mat == 'cu':
            tipc = d < 0.12
            col[tipc] = np.array(ramp[-1])
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import cmoth_gen as G
    tiles = []
    for key, pal in PALETTES.items():
        row = []
        for st in (1, 3):
            F = G.build(None, st)
            atlas, glow, uvs = K.bake(F, painter_for(pal, st), 8.0, (512, 512))
            row.append(K.render(F, -30, 40, (360, 400), 22.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)))
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (730 * 3, 430), (20, 22, 30, 255))
    dr = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 18)
    for i, (nm, row) in enumerate(tiles):
        dr.text((i * 730 + 6, 4), nm + '（形 1・形 3）', fill=(230, 230, 230), font=font)
        for j, im in enumerate(row):
            sheet.paste(im, (i * 730 + j * 360, 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    if sys.argv[1] == 'pal':
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/abyss_charged_moth_mesh_pal_1204.png'))
