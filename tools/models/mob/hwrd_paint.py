# -*- coding: utf-8 -*-
"""心臓の番人のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/hwrd_paint.py pal [<出力.png>]     # 配色 3 案の一覧（前・斜め後ろ）
錆びた鉄は暗い赤茶で、縁（面の向きが変わる所）は擦れた明るい鉄、縦の錆の垂れ筋。面頬は横の暗い覗き穴 3 本と縦の桟。
-X の肩当ては門の格子（縦横の暗い溝と明るい桟。前後・外の面とも）。背の板に鍵穴の印（古い金の線）。
骨は生成りで、節の暗い線。古い金は縁が明るい。籠の奥は真っ暗。光る所は錠前の鍵穴だけ（深淵の青緑）。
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

_C = {'dk': [(6, 6, 8), (12, 10, 12)]}

PALETTES = {
    1: dict(_C, name='1 錆の赤茶・生成りの骨・古い金・青緑の鍵穴',
            ir=[(52, 30, 24), (72, 42, 32), (94, 56, 42), (118, 74, 56)], worn=(150, 128, 112), streak=(120, 60, 30),
            bn=[(176, 166, 140), (200, 190, 164), (222, 212, 188), (238, 230, 210)], seam=(130, 120, 100),
            au=[(120, 92, 40), (150, 118, 54), (182, 146, 72), (210, 176, 96)],
            gl=[(60, 230, 200), (180, 255, 240)]),
    2: dict(_C, name='2 黒い鉄・白い骨・銅・赤い鍵穴',
            ir=[(24, 24, 28), (36, 36, 42), (50, 50, 58), (66, 66, 76)], worn=(120, 120, 130), streak=(70, 40, 30),
            bn=[(200, 196, 186), (222, 218, 208), (238, 236, 228), (250, 248, 242)], seam=(150, 146, 136),
            au=[(110, 60, 36), (140, 80, 48), (170, 102, 62), (198, 126, 80)],
            gl=[(255, 60, 50), (255, 180, 150)]),
    3: dict(_C, name='3 緑青の鉄・灰の骨・金・紫の鍵穴',
            ir=[(40, 62, 58), (54, 82, 76), (70, 104, 96), (90, 128, 118)], worn=(150, 170, 160), streak=(40, 90, 80),
            bn=[(150, 146, 138), (174, 170, 162), (196, 192, 184), (214, 210, 202)], seam=(110, 106, 98),
            au=[(160, 120, 30), (196, 152, 44), (226, 184, 64), (248, 214, 100)],
            gl=[(190, 120, 255), (236, 210, 255)]),
}


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'ir'
        nm = p.name
        glow = np.zeros(k, bool)
        if mat == 'gl':
            col = np.array(pal['gl'])[np.where(d < 0.2, 1, 0)]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        ramp = pal[mat]
        lv = np.full(k, _lv(n, len(ramp), 0.0))
        if mat == 'dk':
            lv = np.zeros(k, int)
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        if mat == 'ir':
            if abs(n[1]) < 0.6:  # 縦の錆の垂れ筋
                h = (X[:, 0] * 1.7 + X[:, 2] * 1.3) % 3.1
                col[(h < 0.28) & ((X[:, 1] % 4.0) < 2.6)] = np.array(pal['streak'])
            col[d < 0.12] = np.array(pal['worn'])
            if nm == 'visor' and n[2] < -0.5:
                slit = (np.abs(((X[:, 1] - 46.6) % 1.6) - 0.8) < 0.24) & (X[:, 1] > 47.2) & (X[:, 1] < 50.8)
                bar = np.abs(((X[:, 0] + 0.6) % 1.2) - 0.6) < 0.14
                col[slit & ~bar] = np.array(_C['dk'][0])
            if nm == 'pauldron_l':
                u = X[:, 2] if abs(n[0]) > 0.5 else X[:, 0]
                gv = np.abs(((u + 0.4) % 2.2) - 1.1) < 0.2
                gh = np.abs(((X[:, 1] - 37.0) % 2.6) - 1.3) < 0.2
                col[gv | gh] = np.array(ramp[0])
                col[(gv | gh) & ((np.abs(((u + 0.4) % 2.2) - 1.1) < 0.08) | (np.abs(((X[:, 1] - 37.0) % 2.6) - 1.3) < 0.08))] = np.array(pal['worn'])
            if nm == 'spine' and n[2] > 0.5:  # 背の鍵穴の印
                r = np.hypot(X[:, 0], X[:, 1] - 38.0)
                ring = np.abs(r - 1.9) < 0.3
                stem = (np.abs(X[:, 0]) - (X[:, 1] < 36.4) * (0.8 + (36.4 - X[:, 1]) * 0.35) <= 0) & (X[:, 1] < 36.4) & (X[:, 1] > 31.4)
                edge = stem & ((np.abs(np.abs(X[:, 0]) - (0.8 + (36.4 - X[:, 1]) * 0.35)) < 0.3) | (X[:, 1] < 31.8))
                col[ring | edge] = np.array(pal['au'][2])
        if mat == 'bn':
            c = p.V.mean(0)
            if nm.startswith('rib') or nm.startswith('fore'):
                col[np.abs(((X[:, 0] - c[0] + X[:, 2] - c[2]) % 2.4) - 1.2) < 0.12] = np.array(pal['seam'])
            col[d < 0.12] = np.array(ramp[3])
        if mat == 'au':
            col[d < 0.15] = np.array(ramp[3])
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import hwrd_gen as G
    tiles = []
    F = G.build()
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, ATLAS)
        row = [K.render(F, yaw, pit, (300, 400), 5.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((-20, 5), (150, 10))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (610 * 3, 430), (20, 22, 30, 255))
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/heart_warden_mesh_pal_1204.png'))
