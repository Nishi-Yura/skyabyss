# -*- coding: utf-8 -*-
"""雷乞いのメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/thsp_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め前・斜め後ろ）
衣は暗い藍で、裾の上に生成りの稲妻の刺繍（ジグザグの帯）。肩掛けと手の布は羊皮紙で、縁に暗い線。
籠は銅（角に明るい線、面ごとに緑青の段）。頭巾は黒。骨の面は白に、目の穴 2 つと縦の割れ目。
光るのは籠の中の雷の玉だけ（淡い水色）。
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
    1: dict(name='1 暗い藍の衣・羊皮紙・銅の籠・水色の玉',
            rb=[(20, 24, 52), (28, 34, 70), (40, 48, 92), (56, 66, 118)],
            pc=[(160, 140, 104), (188, 168, 128), (212, 194, 154), (232, 218, 182)],
            cu=[(96, 52, 28), (138, 78, 40), (180, 108, 56), (220, 150, 86)],
            hd=[(10, 10, 14), (18, 18, 24), (28, 28, 36), (40, 40, 50)],
            bm=[(170, 164, 148), (204, 198, 182), (226, 222, 208), (244, 242, 232)],
            vg=(70, 140, 120), emb=(226, 214, 176), hole=(14, 12, 16), gl=(170, 230, 255)),
    2: dict(name='2 灰の衣・白い肩掛け・鉄の籠・黄の玉',
            rb=[(46, 46, 52), (62, 62, 70), (82, 82, 92), (108, 108, 120)],
            pc=[(190, 188, 180), (212, 210, 202), (230, 228, 222), (244, 243, 238)],
            cu=[(54, 56, 62), (78, 80, 88), (104, 106, 116), (140, 142, 152)],
            hd=[(10, 10, 14), (18, 18, 24), (28, 28, 36), (40, 40, 50)],
            bm=[(170, 164, 148), (204, 198, 182), (226, 222, 208), (244, 242, 232)],
            vg=(120, 80, 60), emb=(240, 210, 120), hole=(14, 12, 16), gl=(255, 236, 150)),
    3: dict(name='3 臙脂の衣・羊皮紙・真鍮の籠・白い玉',
            rb=[(52, 18, 24), (72, 26, 32), (96, 36, 44), (124, 50, 58)],
            pc=[(160, 140, 104), (188, 168, 128), (212, 194, 154), (232, 218, 182)],
            cu=[(120, 96, 40), (160, 130, 56), (196, 164, 80), (230, 200, 120)],
            hd=[(10, 10, 14), (18, 18, 24), (28, 28, 36), (40, 40, 50)],
            bm=[(170, 164, 148), (204, 198, 182), (226, 222, 208), (244, 242, 232)],
            vg=(70, 120, 100), emb=(230, 200, 150), hole=(14, 12, 16), gl=(240, 248, 255)),
}


def painter_for(pal, stage=None):
    import thsp_gen as G

    def paint(p, X, n, d, fi):
        k = len(X)
        nm = p.name
        if p.mat == 'gl':
            col = np.tile(np.array(pal['gl']), (k, 1))
            col[d < 0.08] = (255, 255, 255)
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), np.ones(k, bool)
        mat = p.mat if p.mat in pal else 'rb'
        ramp = pal[mat]
        lv = np.full(k, _lv(n, len(ramp), 0.0))
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        if mat == 'cu':
            col[d < 0.1] = np.array(ramp[3])
            if fi % 4 == 1 and nm in ('dome', 'base_plate'):
                col[d > 0.3] = np.array(pal['vg'])
        if mat == 'pc':
            col[d < 0.07] = np.array(ramp[0])
        if nm == 'robe':   # 裾の上の稲妻の刺繍
            yz = 3.0 + 0.9 * np.abs(((np.arctan2(X[:, 0], X[:, 2] + 2.6) * 4.0 / np.pi) % 2.0) - 1.0)
            col[np.abs(X[:, 1] - yz) < 0.3] = np.array(pal['emb'])
        if nm == 'mask' and n[2] > 0.3:
            for s in (1, -1):
                col[np.hypot(X[:, 0] - s * 0.85, (X[:, 1] - 26.4) * 0.8) < 0.45] = np.array(pal['hole'])
            col[(np.abs(X[:, 0] - 0.2) < 0.12) & (X[:, 1] < 25.4) & (X[:, 1] > 23.6)] = np.array(pal['hole'])
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), np.zeros(k, bool)
    return paint


def pal_sheet(out):
    import thsp_gen as G
    tiles = []
    F = G.build()
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 3.0, (512, 512))
        row = [K.render(F, yaw, pit, (300, 400), 7.6, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((150, 10), (-30, 10))]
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/thunder_supplicant_mesh_pal_1204.png'))
