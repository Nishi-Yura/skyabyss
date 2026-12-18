# -*- coding: utf-8 -*-
"""霧の漁り火のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/mang_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め前・斜め後ろ）
藁は濡れたくすんだ黄緑で、縦の藁の筋（蓑）・放射の筋（笠）と、段の裾の暗い線。肌は青白い灰緑で、顔に黒い目の穴 2 つ。
霧は冷たい灰青で、下ほど明るく薄い段。海藻は暗い緑で縁が明るい。竹は節の暗い輪。鉄は黒で縁が明るい。網は灰の格子。
光る所は竿の先の籠の灯だけ（青緑、真ん中が白）。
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
    1: dict(name='1 濡れた藁・灰緑の肌・灰青の霧・青緑の灯',
            st=[(70, 72, 44), (92, 94, 58), (114, 116, 74), (136, 138, 92)], straw=(56, 58, 34),
            sk=[(120, 138, 130), (146, 164, 156), (170, 186, 178), (194, 208, 200)],
            ms=[(90, 104, 120), (114, 128, 144), (140, 154, 168), (168, 180, 192)],
            sw=[(20, 40, 28), (30, 56, 40), (42, 74, 54), (56, 94, 70)],
            bm=[(120, 110, 70), (148, 136, 90), (172, 160, 112), (194, 184, 136)],
            fe=[(18, 18, 20), (30, 30, 34), (44, 44, 50), (62, 62, 70)],
            nt=[(90, 90, 84), (114, 114, 106), (138, 138, 128), (160, 160, 150)],
            gl=[(60, 240, 200), (210, 255, 245)]),
    2: dict(name='2 枯れ藁・紫の肌・白い霧・青い灯',
            st=[(100, 84, 50), (126, 108, 66), (150, 130, 84), (174, 154, 104)], straw=(80, 66, 38),
            sk=[(110, 100, 130), (134, 124, 154), (158, 148, 176), (182, 172, 198)],
            ms=[(150, 156, 166), (176, 182, 190), (200, 204, 210), (224, 226, 230)],
            sw=[(30, 40, 30), (44, 56, 42), (60, 74, 56), (78, 94, 72)],
            bm=[(110, 96, 60), (138, 122, 80), (162, 146, 102), (186, 170, 126)],
            fe=[(24, 20, 18), (36, 30, 28), (50, 44, 40), (68, 60, 56)],
            nt=[(110, 104, 96), (134, 128, 118), (158, 152, 140), (180, 174, 162)],
            gl=[(90, 170, 255), (220, 240, 255)]),
    3: dict(name='3 黒い藁・白い肌・緑の霧・橙の灯',
            st=[(30, 30, 26), (44, 44, 38), (60, 60, 52), (78, 78, 68)], straw=(20, 20, 16),
            sk=[(170, 172, 168), (196, 198, 194), (218, 220, 216), (236, 238, 234)],
            ms=[(70, 100, 84), (92, 124, 106), (116, 148, 130), (142, 172, 154)],
            sw=[(40, 60, 30), (56, 80, 42), (74, 102, 56), (94, 124, 72)],
            bm=[(100, 80, 50), (126, 104, 66), (150, 126, 84), (174, 150, 104)],
            fe=[(30, 22, 18), (44, 34, 28), (60, 48, 40), (78, 64, 54)],
            nt=[(80, 76, 70), (102, 98, 90), (126, 120, 110), (150, 144, 132)],
            gl=[(255, 150, 60), (255, 230, 180)]),
}


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'st'
        nm = p.name
        glow = np.zeros(k, bool)
        if mat == 'gl':
            c = p.V.mean(0)
            r = np.hypot(X[:, 0] - c[0], X[:, 2] - c[2])
            col = np.array(pal['gl'])[np.where(r < 0.5, 1, 0)]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        ramp = pal[mat]
        lv = np.full(k, _lv(n, len(ramp), 0.0))
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        if mat == 'st':
            ang = np.arctan2(X[:, 0], -X[:, 2])
            col[np.abs(((ang * 22 / np.pi) % 2.0) - 1.0) < 0.12] = np.array(pal['straw'])
            if nm.startswith('mino'):
                col[X[:, 1] < p.V[:, 1].min() + 0.5] = np.array(pal['straw'])
        if mat == 'sk' and nm == 'face' and n[2] < -0.4:
            for s in (-1, 1):
                col[np.hypot(X[:, 0] - s * 0.8, X[:, 1] - 27.2) < 0.45] = np.array(pal['fe'][0])
        if mat == 'ms':
            drop = np.where(X[:, 1] < 3.0, 2, np.where(X[:, 1] < 7.0, 1, 0))
            col = np.array(ramp)[np.clip(lv + drop, 0, len(ramp) - 1)]
        if mat == 'sw':
            col[d < 0.12] = np.array(ramp[3])
        if mat == 'bm':
            col[np.abs(((X[:, 1] + X[:, 2] * 0.4) % 3.0) - 1.5) < 0.15] = np.array(ramp[0])
        if mat == 'fe':
            col[d < 0.12] = np.array(ramp[3])
        if mat == 'nt':
            g = (np.abs(((X[:, 1] + X[:, 2]) % 1.0) - 0.5) < 0.1) | (np.abs(((X[:, 1] - X[:, 2]) % 1.0) - 0.5) < 0.1)
            col[g] = np.array(ramp[0])
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import mang_gen as G
    tiles = []
    F = G.build()
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, (512, 512))
        row = [K.render(F, yaw, pit, (300, 300), 7.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((-30, 10), (140, 15))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (610 * 3, 330), (20, 22, 30, 255))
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/mist_angler_mesh_pal_1204.png'))
