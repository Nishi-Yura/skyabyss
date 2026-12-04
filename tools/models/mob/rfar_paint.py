# -*- coding: utf-8 -*-
"""残り鎧のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/rfar_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め前・斜め後ろ）
鉄は暗い青灰で縁は暗い線、草摺と肩当ては横の板の継ぎ目。胸の板の真ん中に割れた継ぎ目（ジグザグ）から月の砂の光。
兜は前に横の覗き穴（暗い）と左右の息の穴の点。首の隙間（闇）に光の点。布は色あせた生成りで、縁に色あせた紺の帯。
刃と前立ては銀で、刃の縁は白く明るい線。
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
    1: dict(name='1 暗い青灰の鉄・生成りの布・青白い砂の光',
            ir=[(38, 44, 58), (54, 62, 80), (74, 84, 104), (98, 110, 132)],
            cl=[(150, 140, 118), (178, 168, 146), (202, 194, 172), (222, 216, 198)], band=(60, 70, 100),
            sv=[(150, 156, 170), (184, 190, 202), (212, 218, 228), (236, 240, 246)],
            dk=[(8, 10, 16), (12, 14, 22), (18, 20, 30), (24, 28, 40)],
            gl=(190, 220, 255), seam=(14, 16, 24)),
    2: dict(name='2 錆の鉄・灰の布・白い光',
            ir=[(70, 40, 30), (96, 56, 40), (122, 74, 54), (148, 96, 72)],
            cl=[(110, 110, 112), (138, 138, 140), (164, 164, 166), (188, 188, 190)], band=(90, 40, 40),
            sv=[(150, 156, 170), (184, 190, 202), (212, 218, 228), (236, 240, 246)],
            dk=[(10, 8, 8), (16, 12, 12), (22, 18, 16), (30, 24, 22)],
            gl=(250, 250, 240), seam=(20, 12, 10)),
    3: dict(name='3 黒い鉄・紺の布・紫の光',
            ir=[(20, 20, 26), (32, 32, 40), (46, 46, 58), (64, 64, 80)],
            cl=[(40, 48, 80), (54, 64, 104), (70, 82, 128), (90, 104, 152)], band=(170, 150, 90),
            sv=[(150, 156, 170), (184, 190, 202), (212, 218, 228), (236, 240, 246)],
            dk=[(8, 6, 14), (12, 10, 20), (18, 14, 28), (24, 20, 36)],
            gl=(210, 170, 255), seam=(10, 8, 16)),
}


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'ir'
        nm = p.name
        glow = np.zeros(k, bool)
        ramp = pal[mat]
        lv = np.full(k, _lv(n, len(ramp), 0.0))
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        gl = np.array(pal['gl'])
        if mat == 'ir':
            col[d < 0.08] = np.array(ramp[0])
            if nm == 'skirt':
                col[np.abs(((X[:, 1] - 13.4) % 2.0) - 1.0) > 0.86] = np.array(ramp[0])
            if nm.startswith('pauldron'):
                col[np.abs(((X[:, 1]) % 1.2) - 0.6) > 0.5] = np.array(ramp[0])
            if nm == 'breast' and n[2] < -0.3:
                zz = 0.35 * np.abs(((X[:, 1] * 0.9) % 2.0) - 1.0) - 0.17
                seam = np.abs(X[:, 0] - zz) < 0.22
                col[seam] = gl
                glow |= seam
                col[(np.abs(X[:, 0] - zz) >= 0.22) & (np.abs(X[:, 0] - zz) < 0.4)] = np.array(pal['seam'])
            if nm == 'helm' and n[2] < -0.3:
                slit = (np.abs(X[:, 1] - 34.2) < 0.32) & (np.abs(X[:, 0]) < 1.9)
                col[slit] = np.array(pal['dk'][0])
                for s in (1, -1):
                    for dy in (-0.9, -1.6):
                        col[np.hypot(X[:, 0] - s * 1.1, X[:, 1] - (34.2 + dy)) < 0.18] = np.array(pal['dk'][0])
        if nm == 'neck':
            dots = (np.abs((X[:, 0] * 1.7) % 1.0 - 0.5) < 0.16) & (np.abs((X[:, 1] * 1.3) % 1.0 - 0.5) < 0.16)
            col[dots] = gl
            glow |= dots
        if mat == 'cl':
            col[d < 0.5] = np.array(pal['band'])
            col[d < 0.12] = np.array(ramp[0])
        if mat == 'sv':
            col[d < 0.1] = np.array(ramp[3])
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import rfar_gen as G
    tiles = []
    F = G.build()
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.5, (512, 512))
        row = [K.render(F, yaw, pit, (300, 320), 6.6, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((-30, 8), (150, 10))]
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/rift_armor_mesh_pal_1204.png'))

TEX_STAGES = ('_s1', '_s2')  # 月の段の絵（描き手が段 2・3 で <名前>_s1/_s2.png を読む。今は段で肌を変えない）
