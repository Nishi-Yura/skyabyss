# -*- coding: utf-8 -*-
"""沈み船の水夫のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/dsai_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め・後ろ）
外套と帽子は色あせた油布の黄土で、縦の皺の暗い線と前の留め具（暗い横棒）。ズボンは紺、長靴は黒。肌は水死の青白い緑で目は黒い穴。
髭は暗い海藻。綱は麻で撚りの斜め線。銛の柄は流木、穂は錆びた鉄。角灯は真鍮で、ガラスの中の灯が青緑に光る（光る所はここだけ）。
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

_C = {
    'dk': [(8, 10, 10), (18, 22, 22)],
    'tr': [(22, 28, 52), (30, 38, 68), (40, 50, 86), (52, 64, 104)],
    'bt': [(14, 14, 16), (24, 24, 26), (36, 36, 40), (50, 50, 54)],
    'rp': [(130, 110, 74), (156, 134, 94), (180, 158, 114), (202, 182, 136)],
    'ir': [(70, 44, 30), (96, 60, 40), (124, 80, 54), (150, 102, 70)],
    'wd': [(96, 84, 70), (122, 108, 90), (148, 132, 112), (172, 156, 134)],
    'bs': [(130, 96, 40), (164, 124, 56), (196, 156, 76), (224, 190, 104)],
}

PALETTES = {
    1: dict(_C, name='1 黄土の油布・紺・青白い緑の肌・青緑の灯',
            oc=[(118, 96, 44), (146, 120, 58), (172, 144, 74), (196, 168, 94)], fold=(92, 74, 34),
            sk=[(110, 140, 126), (134, 164, 148), (158, 186, 170), (182, 206, 190)],
            sw=[(20, 40, 30), (30, 56, 40), (42, 74, 52), (56, 94, 66)],
            gl=[(80, 230, 200), (190, 255, 240)]),
    2: dict(_C, name='2 黒い油布・紺・灰の肌・黄の灯',
            oc=[(28, 30, 34), (40, 42, 48), (54, 56, 64), (70, 72, 82)], fold=(18, 20, 22),
            sk=[(130, 134, 136), (154, 158, 160), (178, 182, 182), (200, 204, 204)],
            sw=[(40, 50, 26), (56, 70, 36), (74, 92, 48), (94, 114, 62)],
            gl=[(255, 200, 80), (255, 240, 180)]),
    3: dict(_C, name='3 赤い油布・黒・紫がかった肌・緑の灯',
            oc=[(110, 36, 30), (138, 48, 40), (164, 62, 52), (190, 80, 66)], fold=(80, 24, 20),
            sk=[(130, 120, 146), (154, 144, 170), (178, 168, 192), (200, 192, 212)],
            sw=[(30, 46, 46), (42, 64, 62), (56, 84, 80), (72, 104, 98)],
            gl=[(120, 255, 120), (220, 255, 210)]),
}


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'oc'
        nm = p.name
        glow = np.zeros(k, bool)
        ramp = pal[mat]
        if mat == 'gl':
            yy = X[:, 1] - 7.4
            col = np.array(ramp)[np.where(np.abs(yy) < 1.0, 1, 0)]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        if mat == 'dk':
            col = np.array(ramp)[np.zeros(k, int)]
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        lv = np.full(k, _lv(n, len(ramp), 0.0))
        lv = np.where(d < 0.15, lv + 1, lv)
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        if mat == 'oc' and nm in ('barrel', 'skirt'):
            fold = (np.abs(((X[:, 0] * 0.9) % 2.2) - 1.1) < 0.18) & (n[1] < 0.5)
            col[fold] = np.array(pal['fold'])
            if nm == 'barrel':
                clasp = (np.abs(X[:, 0] - 0.3) < 0.7) & (np.abs(((X[:, 1] - 16.0) % 2.6) - 1.3) < 0.28) & (X[:, 2] < -3.0)
                col[clasp] = np.array(_C['bt'][1])
        if mat == 'rp':
            tw = np.abs((((X[:, 0] + X[:, 1] + X[:, 2]) * 1.2) % 1.0) - 0.5) < 0.12
            col[tw] = np.array(ramp[0])
        if mat == 'sw':
            lv2 = np.where((X[:, 0] * 2.0 % 1.0) < 0.35, lv - 1, lv)
            col = np.array(ramp)[np.clip(lv2, 0, len(ramp) - 1)]
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import dsai_gen as G
    tiles = []
    F = G.build()
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, (1024, 1024))
        row = [K.render(F, yaw, pit, (300, 400), 7.4, (0, 18, -1), atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((-30, 10), (150, 10))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (610 * 3, 430), (20, 22, 30, 255))
    dr = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 18)
    for i, (nm, row) in enumerate(tiles):
        dr.text((i * 610 + 6, 4), nm, fill=(230, 230, 230), font=font)
        for j, im in enumerate(row):
            sheet.paste(im, (i * 610 + j * 300, 30))
    sheet.save(out)
    print(out)


ATLAS = (1024, 1024)

if __name__ == '__main__':
    if sys.argv[1] == 'pal':
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/drowned_sailor_mesh_pal_1204.png'))
