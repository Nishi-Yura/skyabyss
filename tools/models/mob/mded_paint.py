# -*- coding: utf-8 -*-
"""苔の亡者のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/mded_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め前・斜め後ろ）
苔は深い緑で、上向きの面に明るい房の点、縁は暗い。肌は灰緑で、顔に光る目 2 つと暗い口の割れ目。衣は焦げ茶で縦の破れの筋。
岩は灰で斜めの割れ線、上の面に苔の斑。骨は象牙。胞子の袋は病んだ黄土で、斑点が光る（淡い黄緑）。根は暗い茶。
光る所は目と袋（と茸の傘）の斑点だけ。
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
    1: dict(name='1 深い緑の苔・灰緑の肌・黄土の袋・黄緑の光',
            ms=[(26, 52, 30), (36, 70, 40), (50, 90, 52), (68, 112, 66)], tuft=(96, 140, 80),
            sk=[(100, 114, 100), (124, 138, 122), (148, 160, 144), (170, 182, 166)],
            rg=[(40, 30, 24), (54, 42, 32), (70, 54, 42), (88, 68, 52)],
            st=[(80, 82, 84), (102, 104, 106), (124, 126, 128), (146, 148, 150)],
            bn=[(180, 170, 140), (206, 196, 166), (228, 220, 194), (244, 238, 218)],
            sp=[(130, 110, 50), (158, 136, 66), (184, 162, 84), (206, 186, 104)],
            rt=[(42, 32, 24), (58, 44, 32), (74, 58, 42), (92, 72, 54)],
            gl=[(190, 255, 120), (245, 255, 220)]),
    2: dict(name='2 黒緑の苔・白い肌・赤茶の袋・橙の光',
            ms=[(18, 34, 24), (26, 48, 32), (36, 64, 44), (50, 82, 58)], tuft=(70, 104, 70),
            sk=[(170, 172, 164), (192, 194, 186), (212, 214, 206), (230, 232, 226)],
            rg=[(30, 26, 26), (44, 38, 38), (58, 50, 50), (74, 64, 64)],
            st=[(70, 70, 76), (90, 90, 98), (112, 112, 120), (134, 134, 142)],
            bn=[(200, 196, 180), (222, 218, 202), (238, 236, 222), (250, 248, 240)],
            sp=[(120, 50, 36), (148, 68, 48), (174, 88, 62), (198, 110, 80)],
            rt=[(36, 28, 24), (50, 40, 34), (66, 52, 44), (82, 66, 56)],
            gl=[(255, 170, 70), (255, 230, 180)]),
    3: dict(name='3 青緑の苔・紫の肌・灰の袋・青白い光',
            ms=[(24, 56, 56), (34, 74, 72), (46, 94, 90), (62, 116, 110)], tuft=(90, 150, 140),
            sk=[(100, 90, 116), (124, 114, 140), (148, 138, 162), (170, 160, 184)],
            rg=[(36, 32, 40), (50, 44, 56), (66, 58, 72), (84, 74, 90)],
            st=[(80, 82, 84), (102, 104, 106), (124, 126, 128), (146, 148, 150)],
            bn=[(180, 170, 140), (206, 196, 166), (228, 220, 194), (244, 238, 218)],
            sp=[(110, 114, 120), (136, 140, 146), (160, 164, 170), (184, 188, 194)],
            rt=[(42, 32, 24), (58, 44, 32), (74, 58, 42), (92, 72, 54)],
            gl=[(170, 220, 255), (240, 250, 255)]),
}


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'ms'
        nm = p.name
        glow = np.zeros(k, bool)
        ramp = pal[mat]
        lv = np.full(k, _lv(n, len(ramp), 0.0))
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        gl = np.array(pal['gl'])
        if mat == 'ms':
            if n[1] > 0.4:
                dots = (np.abs(((X[:, 0] * 1.3 + X[:, 2] * 0.7) % 1.9) - 0.95) < 0.2) & (np.abs(((X[:, 2] * 1.1 - X[:, 0] * 0.5) % 1.7) - 0.85) < 0.2)
                col[dots] = np.array(pal['tuft'])
            col[d < 0.1] = np.array(ramp[0])
        if mat == 'sk' and nm == 'face' and n[2] < -0.4:
            for s in (-1, 1):
                e = np.hypot(X[:, 0] - s * 1.0, X[:, 1] - 30.6) < 0.5
                col[e] = gl[np.where(np.hypot(X[e, 0] - s * 1.0, X[e, 1] - 30.6) < 0.25, 1, 0)]
                glow |= e
            mouth = (np.abs(X[:, 1] - 28.4) < 0.18) & (np.abs(X[:, 0]) < 1.1)
            col[mouth] = np.array(pal['rg'][0])
        if mat == 'rg':
            col[np.abs(((X[:, 0] * 1.6 + X[:, 1] * 0.15) % 2.6) - 1.3) < 0.14] = np.array(ramp[0])
        if mat == 'st':
            t = X[:, 0] * 0.9 + X[:, 1] * 1.2 - X[:, 2] * 0.6
            col[np.abs((t % 2.8) - 1.4) < 0.14] = np.array(ramp[0])
            if n[1] > 0.5:
                col[np.abs(((X[:, 0] + X[:, 2]) % 1.6) - 0.8) < 0.35] = np.array(pal['ms'][2])
        if mat == 'sp':
            spot = (np.abs(((X[:, 0] * 1.1 + X[:, 1] * 0.4) % 2.0) - 1.0) < 0.26) & (np.abs(((X[:, 1] * 1.2 - X[:, 2] * 0.6) % 1.8) - 0.9) < 0.26)
            col[spot] = gl[0]
            glow |= spot
        if mat == 'bn':
            col[d < 0.1] = np.array(ramp[0])
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import mded_gen as G
    tiles = []
    F = G.build()
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, (512, 512))
        row = [K.render(F, yaw, pit, (300, 300), 7.5, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((-30, 8), (150, 12))]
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/moss_dead_mesh_pal_1204.png'))
