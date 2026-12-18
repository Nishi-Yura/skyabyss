# -*- coding: utf-8 -*-
"""鯨骨の番兵長のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/wbcp_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め前・斜め後ろ）
石は青灰で、縁は明るい線、胸と腕に横の層の暗い線。骨は白で、頭骨に縫合の暗い線、腕甲と肩の縁に骨の継ぎ目。
紅の布は縦の織り目と裾の明るい縁、前垂れに骨の白の鯨の尾の紋。眼窩は黒に白い光の点 2 つ。鯨の髄は水色に光り、椎骨の間から覗く。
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
    1: dict(name='1 青灰の石・骨の白・紅の布・水色の髄',
            st=[(34, 40, 52), (50, 58, 74), (69, 79, 98), (94, 106, 127)],
            sd=[(18, 22, 29), (30, 36, 47), (44, 52, 66), (61, 71, 88)],
            bn=[(133, 125, 105), (176, 168, 144), (212, 206, 182), (240, 236, 219)],
            cr=[(56, 15, 18), (85, 25, 29), (115, 39, 42), (146, 58, 58)],
            wd=[(37, 28, 21), (58, 44, 32), (80, 62, 46), (103, 82, 61)],
            dk=[(7, 9, 12), (11, 14, 18), (15, 19, 24), (19, 24, 30)],
            gl=(95, 232, 255), gl2=(226, 252, 255)),
    2: dict(name='2 苔の緑灰の石・黄ばんだ骨・藍の布・緑の髄',
            st=[(40, 48, 40), (58, 68, 56), (78, 90, 74), (102, 116, 96)],
            sd=[(22, 26, 22), (34, 40, 34), (48, 56, 46), (64, 74, 62)],
            bn=[(140, 120, 84), (180, 160, 118), (212, 194, 152), (236, 222, 186)],
            cr=[(22, 30, 70), (32, 44, 96), (46, 60, 124), (66, 82, 152)],
            wd=[(37, 28, 21), (58, 44, 32), (80, 62, 46), (103, 82, 61)],
            dk=[(7, 9, 12), (11, 14, 18), (15, 19, 24), (19, 24, 30)],
            gl=(140, 255, 170), gl2=(230, 255, 236)),
    3: dict(name='3 黒い石・白い骨・橙の布・金の髄',
            st=[(20, 20, 24), (34, 34, 40), (50, 50, 58), (70, 70, 80)],
            sd=[(12, 12, 14), (22, 22, 26), (34, 34, 40), (48, 48, 56)],
            bn=[(150, 148, 140), (192, 190, 182), (224, 222, 216), (246, 245, 240)],
            cr=[(110, 44, 14), (150, 64, 22), (188, 90, 34), (220, 124, 56)],
            wd=[(37, 28, 21), (58, 44, 32), (80, 62, 46), (103, 82, 61)],
            dk=[(7, 9, 12), (11, 14, 18), (15, 19, 24), (19, 24, 30)],
            gl=(255, 200, 90), gl2=(255, 244, 210)),
}


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        nm = p.name
        if p.mat == 'gl':
            col = np.tile(np.array(pal['gl']), (k, 1))
            col[d < 0.15] = np.array(pal['gl2'])
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), np.ones(k, bool)
        mat = p.mat if p.mat in pal else 'st'
        ramp = pal[mat]
        lv = np.full(k, _lv(n, len(ramp), 0.0))
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        if mat in ('st', 'sd'):
            col[d < 0.05] = np.array(ramp[3])
            if nm in ('chest', 'abdomen', 'pelvis') or nm.startswith(('uarm', 'farm', 'thigh')):
                col[(X[:, 1] * 0.5) % 1.0 < 0.08] = np.array(ramp[0])
        if mat == 'bn':
            col[d < 0.04] = np.array(ramp[3])
            if nm == 'skull':
                zz = np.abs(X[:, 0] - 1.2 * np.sin(X[:, 2] * 0.8))
                col[(zz < 0.3) & (n[1] > 0.3)] = np.array(ramp[0])
                col[np.abs(X[:, 1] - 39.5 - 0.8 * np.sin(X[:, 0] * 0.7)) < 0.25] = np.array(ramp[0])
            if nm.startswith('bracer'):
                col[np.abs(X[:, 1] - 14.6) < 0.35] = np.array(ramp[0])
        if mat == 'cr':
            col[(X[:, 0] * 1.3) % 1.0 < 0.15] = np.array(ramp[0])
            y0 = p.V[:, 1].min()
            col[X[:, 1] < y0 + 0.8] = np.array(ramp[3])
            if nm == 'tabard_f' and n[2] < -0.3:
                # 鯨の尾の紋: 縦の柄と、下で左右へ開く二つの弧
                t = np.abs(X[:, 0])
                stem = (t < 0.6) & (X[:, 1] > 6.8) & (X[:, 1] < 12.0)
                fluke = (np.abs((X[:, 1] - 4.6) - 0.35 * (t - 2.6) ** 2 * 0.5) < 0.6) & (t < 4.2) & (X[:, 1] < 7.5)
                col[stem | fluke] = np.array(pal['bn'][2])
        if nm == 'cavity' and n[2] < -0.3:
            for sx in (-4.2, 4.2):
                col[np.hypot(X[:, 0] - sx, X[:, 1] - 35.8) < 0.7] = (236, 240, 244)
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), np.zeros(k, bool)
    return paint


def pal_sheet(out):
    import wbcp_gen as G
    tiles = []
    F = G.build()
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, (512, 512))
        row = [K.render(F, yaw, pit, (300, 320), 4.6, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((-30, 8), (150, 10))]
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/whalebone_captain_mesh_pal_1204.png'))
