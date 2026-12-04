# -*- coding: utf-8 -*-
"""月の核のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/mcor_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め前・斜め後ろ）
殻は深い藍の螺鈿: 板の縁は 1 段明るく、面には桃・青緑・真珠の象嵌の弧（板ごとに位置が違う）。右（+X）の板には光る裂け目。
銀は縁が明るく、輪には等間隔の刻み。目は闇の円盤に光る三日月。根は藍で、縦の明るい筋。
光る所は殻の中の珠・目の三日月・裂け目・根の先（同じ淡い月の光の 1 色）。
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
ATLAS = (1024, 1024)
CY = 40.0

PALETTES = {
    1: dict(name='1 藍の螺鈿・銀・淡い月の光',
            nc=[(16, 18, 44), (24, 28, 64), (34, 40, 88), (48, 56, 114)], inl=[(232, 150, 190), (110, 220, 210), (236, 232, 244)],
            sv=[(110, 116, 132), (150, 156, 172), (188, 194, 208), (226, 230, 240)],
            ey=[(6, 6, 14), (12, 12, 24), (18, 18, 34), (26, 26, 46)],
            nd=[(22, 26, 60), (32, 38, 80), (44, 52, 104), (60, 70, 130)],
            lt=[(200, 220, 255), (250, 252, 255)]),
    2: dict(name='2 黒い螺鈿・金・白い光',
            nc=[(10, 10, 14), (18, 18, 24), (28, 28, 36), (40, 40, 52)], inl=[(220, 170, 200), (150, 210, 200), (240, 236, 220)],
            sv=[(140, 110, 50), (180, 146, 70), (214, 180, 100), (240, 214, 140)],
            ey=[(4, 4, 6), (10, 10, 12), (16, 16, 20), (24, 24, 30)],
            nd=[(20, 20, 28), (30, 30, 40), (42, 42, 56), (58, 58, 74)],
            lt=[(255, 246, 220), (255, 255, 250)]),
    3: dict(name='3 紫の螺鈿・銀・青緑の光',
            nc=[(34, 18, 52), (50, 28, 74), (68, 40, 98), (90, 56, 124)], inl=[(240, 170, 200), (120, 230, 220), (240, 236, 250)],
            sv=[(110, 116, 132), (150, 156, 172), (188, 194, 208), (226, 230, 240)],
            ey=[(8, 4, 14), (14, 8, 24), (22, 14, 34), (30, 20, 46)],
            nd=[(40, 22, 60), (54, 32, 80), (70, 44, 102), (88, 58, 126)],
            lt=[(150, 255, 230), (240, 255, 250)]),
}


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'nc'
        nm = p.name
        glow = np.zeros(k, bool)
        lt = np.array(pal['lt'])
        if mat == 'lt':
            c = p.V.mean(0)
            r = np.linalg.norm(X - c, axis=1) / max(np.ptp(p.V[:, 1]), 1e-3)
            col = lt[np.where(r < 0.3, 1, 0)]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        ramp = pal[mat]
        lv = np.full(k, _lv(n, len(ramp), 0.0))
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        if mat == 'nc':
            col[d < 0.16] = np.array(ramp[3])
            # 象嵌の弧: 板の中心からの距離の輪（板ごとに色と半径を変える）
            c = p.V.mean(0)
            h = sum(ord(ch) for ch in nm)
            r = np.linalg.norm(X - c, axis=1)
            rr = 1.2 + (h % 3) * 0.5
            ang = np.arctan2(X[:, 1] - c[1], X[:, 0] - c[0] + X[:, 2] - c[2])
            arc = (np.abs(r - rr) < 0.22) & (np.sin(ang + h) > 0.2)
            col[arc] = np.array(pal['inl'][h % 3])
            dots = (np.abs(r - rr - 1.1) < 0.2) & (np.sin(ang * 3 + h) > 0.85)
            col[dots] = np.array(pal['inl'][(h + 1) % 3])
            if c[0] > 3.0 and abs(c[1] - CY) < 5.0:  # 右の板の光る裂け目（縦の折れ線）
                zz = X[:, 2] - c[2]
                yy = X[:, 1] - CY
                crack = np.abs(zz - 0.6 * np.sign(np.sin(yy * 1.3)) * np.abs(np.sin(yy * 1.3))) < 0.25
                col[crack] = lt[0]
                glow |= crack
        if mat == 'sv':
            col[d < 0.12] = np.array(ramp[3])
            if nm.endswith('ring') or nm[1:5] == 'ring':
                ang = np.arctan2(X[:, 1] - CY, X[:, 0] + X[:, 2])
                col[np.abs(((ang * 24 / np.pi) % 2.0) - 1.0) < 0.1] = np.array(ramp[0])
        if mat == 'ey' and n[2] < -0.8:
            wx, wy = X[:, 0], X[:, 1] - CY
            r = np.hypot(wx, wy)
            moon = (r < 3.9) & (np.hypot(wx + 1.3, wy + 0.9) > 3.1)
            col[moon] = lt[np.where(r[moon] < 3.3, 1, 0)]
            glow |= moon
        if mat == 'nd':
            col[d < 0.1] = np.array(ramp[3])
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import mcor_gen as G
    tiles = []
    F = G.build()
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, ATLAS)
        row = [K.render(F, yaw, pit, (300, 320), 7.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((-25, 8), (150, 15))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (610 * 3, 350), (20, 22, 30, 255))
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/moon_core_mesh_pal_1204.png'))

TEX_STAGES = ('_s1', '_s2')  # 月の段の絵（描き手が段 2・3 で <名前>_s1/_s2.png を読む。今は段で肌を変えない）
