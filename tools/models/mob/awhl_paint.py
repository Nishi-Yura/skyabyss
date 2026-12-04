# -*- coding: utf-8 -*-
"""灰の渦のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/awhl_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め・前）
壺は素焼きの赤茶で、腹に煤の渦の帯（斜めの縞）、ひびは暗く縁が赤い。渦は灰の濃淡で、帯の向きに沿う明るい筋。
面は壺と同じ素焼き。光る所は壺の口の芯（熾）だけ。
"""
from __future__ import annotations

import math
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
    1: {'name': '1 素焼きの赤茶・灰の濃淡・橙の熾',
        'tc': [(108, 56, 38), (146, 80, 54), (180, 108, 74), (206, 136, 98)],
        'as': [(84, 80, 78), (116, 112, 108), (150, 146, 140), (184, 180, 174)],
        'soot': (52, 36, 30), 'cr': (150, 50, 30),
        'dk': [(10, 6, 6), (24, 16, 14)],
        'gl': [(255, 110, 30), (255, 170, 70), (255, 228, 150)]},
    2: {'name': '2 黒い焼き締め・白い灰・赤い熾',
        'tc': [(40, 34, 32), (60, 52, 48), (84, 74, 68), (110, 98, 90)],
        'as': [(150, 148, 144), (184, 182, 178), (212, 210, 206), (236, 234, 230)],
        'soot': (24, 20, 18), 'cr': (170, 50, 30),
        'dk': [(6, 4, 4), (16, 12, 10)],
        'gl': [(240, 50, 30), (255, 110, 70), (255, 190, 150)]},
    3: {'name': '3 黄土の素焼き・青灰・青い熾',
        'tc': [(140, 108, 60), (176, 140, 84), (206, 170, 110), (228, 198, 140)],
        'as': [(70, 78, 90), (100, 110, 124), (134, 144, 158), (168, 178, 190)],
        'soot': (70, 54, 34), 'cr': (60, 90, 160),
        'dk': [(6, 6, 10), (16, 16, 22)],
        'gl': [(70, 150, 255), (140, 200, 255), (215, 238, 255)]},
}


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'as'
        ramp = pal[mat]
        g = np.array(pal['gl'])
        glow = np.zeros(k, bool)
        nm = p.name
        if mat == 'gl':
            r = np.hypot(X[:, 0], X[:, 2])
            col = g[np.where(r < 0.6, 2, np.where(r < 1.1, 1, 0))]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        if mat == 'dk':
            col = np.array(ramp)[np.where(d < 0.2, 1, 0)]
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        lv = np.full(k, _lv(n, len(ramp), 0.0))
        lv = np.where(d < 0.25, lv + 1, lv)
        col = None
        if mat == 'tc':
            col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
            if nm == 'pot':
                a = np.arctan2(X[:, 2], X[:, 0])
                band = (X[:, 1] > 3.6) & (X[:, 1] < 8.6) & (((a / (2 * math.pi) * 6 + X[:, 1] * 0.35) % 1.0) < 0.34)  # 煤の渦の帯
                col[band] = np.array(pal['soot'])
                crk = np.abs(np.sin(a * 3 + X[:, 1] * 0.9)) < 0.06
                crk = crk & (X[:, 1] > 8.6)  # 口の近くのひび
                col[crk] = np.array(pal['soot'])
                edge = (np.abs(np.sin(a * 3 + X[:, 1] * 0.9)) >= 0.06) & (np.abs(np.sin(a * 3 + X[:, 1] * 0.9)) < 0.13) & (X[:, 1] > 8.6)
                col[edge] = np.array(pal['cr'])
        if mat == 'as':
            a = np.arctan2(X[:, 2], X[:, 0])
            streak = ((a * 1.6 + X[:, 1] * 0.55) % 1.6) < 0.28  # 渦に沿う明るい筋
            lv = np.where(streak, lv + 1, lv)
            col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        if col is None:
            col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import awhl_gen as G
    tiles = []
    F = G.build()
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 4.0, (1024, 1024))
        row = [K.render(F, yaw, pit, (360, 400), 10.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((-35, 20), (0, 5))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (730 * 3, 430), (20, 22, 30, 255))
    dr = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 18)
    for i, (nm, row) in enumerate(tiles):
        dr.text((i * 730 + 6, 4), nm, fill=(230, 230, 230), font=font)
        for j, im in enumerate(row):
            sheet.paste(im, (i * 730 + j * 360, 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    if sys.argv[1] == 'pal':
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/ash_whirl_mesh_pal_1204.png'))
