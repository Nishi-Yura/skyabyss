# -*- coding: utf-8 -*-
"""宿借りのメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/dher_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め・後ろ）
流木は銀がかった生成りで、長さに沿う木目の暗い線。後ろの切り口（+Z を向く面）は年輪の輪。口と節穴の奥は暗い。
蟹は珊瑚の橙で、脚に生成りの帯。鋏の先と目の先は明るい。光る所は節穴の奥の小真珠だけ。
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402
import skinkit as S  # noqa: E402
SK = None


def prepare(parts):
    global SK
    SK = S.Skin(parts)


ROOT = Path(__file__).resolve().parents[3]
PICK = 1

_C = {'dk': [(16, 14, 12), (30, 26, 22)], 'pl': [(230, 236, 240), (250, 252, 255)]}

PALETTES = {
    1: dict(_C, name='1 銀の流木・珊瑚の橙・白い真珠',
            wd=[(124, 120, 110), (150, 146, 134), (178, 174, 160), (204, 200, 186), (230, 226, 214)], grain=(108, 102, 92),
            cr=[(140, 54, 32), (170, 70, 40), (204, 96, 54), (232, 128, 72), (250, 168, 106)], band=(236, 222, 196),
            wt=[(214, 206, 190), (232, 226, 212), (244, 240, 230), (252, 250, 244)]),
    2: dict(_C, name='2 濃い流木・赤い蟹・青白い真珠',
            wd=[(90, 74, 60), (114, 96, 78), (138, 118, 98), (162, 142, 120)], grain=(66, 54, 44),
            cr=[(150, 30, 30), (186, 46, 42), (218, 68, 56), (242, 100, 80)], band=(230, 210, 180),
            wt=[(214, 206, 190), (232, 226, 212), (244, 240, 230), (252, 250, 244)]),
    3: dict(_C, name='3 白い流木・紫の蟹・桃色の真珠',
            wd=[(186, 184, 178), (208, 206, 200), (226, 224, 218), (242, 240, 236)], grain=(150, 146, 138),
            cr=[(100, 60, 130), (128, 80, 160), (156, 104, 188), (184, 132, 212)], band=(230, 220, 236),
            wt=[(214, 206, 190), (232, 226, 212), (244, 240, 230), (252, 250, 244)]),
}


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'wd'
        nm = p.name
        glow = np.zeros(k, bool)
        ramp = pal[mat]
        if mat == 'pl':
            col = np.array(ramp)[np.where(d < 0.15, 1, 0)]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        lv = SK.level(p, X, fi, len(ramp), bias=0.1, ao_w=1.1)
        lv = np.where(S.rim(d, 0.35), lv + 0.7, lv)
        col = np.array(ramp)[S.q(lv, len(ramp))]
        if mat == 'wd':
            if nm == 'log' and n[2] > 0.6:  # 後ろの切り口の年輪
                r = np.hypot(X[:, 0], X[:, 1] - 4.7)
                col[(r % 1.5) < 0.5] = np.array(pal['grain'])
            elif abs(n[2]) < 0.6:  # 長さに沿ってうねる木目と、ところどころの割れ
                ang = np.arctan2(X[:, 1] - 4.7, X[:, 0])
                g = np.abs(((ang * 3.0 + 0.25 * np.sin(X[:, 2] * 0.9)) % 1.0) - 0.5) < 0.06
                col[g] = np.array(pal['grain'])
                cr = (np.abs(((ang * 1.5 + 0.3) % 1.0) - 0.5) < 0.04) & (np.abs(X[:, 2] - 2.0) < 1.6)
                col[cr] = np.array(ramp[0])
            if nm == 'rim' or nm.startswith('stump') or nm.startswith('twig'):
                col[d < 0.12] = np.array(pal['grain'])
            if nm.startswith('splint'):
                col[d < 0.1] = np.array(ramp[-1])
        if mat == 'cr' and (nm.endswith('_a') or nm.endswith('_b')):
            c = p.V.mean(0)
            col[np.abs(X[:, 1] - c[1]) < 0.18] = np.array(pal['band'])
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import dher_gen as G
    tiles = []
    F = G.build()
    prepare(F)
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, (512, 512))
        row = [K.render(F, yaw, pit, (360, 300), 24.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((-35, 20), (145, 20))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (730 * 3, 330), (20, 22, 30, 255))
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/drift_hermit_mesh_pal_1204.png'))
