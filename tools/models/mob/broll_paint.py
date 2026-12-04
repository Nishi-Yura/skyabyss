# -*- coding: utf-8 -*-
"""骨甲の団子虫のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/broll_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め・後ろ）
甲の帯は生成りの骨で、帯の前後の縁が明るく、真ん中に細い暗い筋（骨の継ぎ目）と小さな穴の点。腹・脚・頭は焦げた暗い灰。
大あごと目は白。継ぎ目の奥の髄は淡い琥珀で光る（光る所はここだけ）。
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
    1: dict(name='1 生成りの甲・焦げた灰・淡い琥珀の髄',
            bn=[(120, 110, 88), (156, 146, 118), (192, 182, 152), (222, 214, 188)], pit=(96, 86, 66),
            dk=[(30, 28, 28), (44, 42, 42), (60, 58, 56), (78, 76, 72)],
            wt=[(196, 192, 180), (220, 216, 206), (238, 236, 228), (250, 248, 242)],
            mr=[(220, 150, 60), (250, 196, 110)]),
    2: dict(name='2 白い甲・青黒い腹・青白い髄',
            bn=[(140, 142, 140), (176, 178, 176), (208, 210, 206), (234, 236, 232)], pit=(110, 112, 112),
            dk=[(24, 28, 36), (36, 42, 52), (50, 58, 70), (66, 74, 88)],
            wt=[(200, 206, 210), (222, 228, 232), (240, 244, 246), (252, 252, 252)],
            mr=[(110, 190, 230), (190, 236, 255)]),
    3: dict(name='3 黄ばんだ甲・赤茶の腹・橙の髄',
            bn=[(126, 104, 66), (162, 138, 96), (196, 172, 126), (222, 202, 160)], pit=(100, 80, 50),
            dk=[(50, 28, 22), (70, 40, 30), (92, 56, 42), (116, 74, 56)],
            wt=[(210, 200, 176), (230, 222, 200), (244, 238, 220), (252, 250, 238)],
            mr=[(240, 120, 40), (255, 180, 90)]),
}


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'bn'
        nm = p.name
        glow = np.zeros(k, bool)
        ramp = pal[mat]
        if mat == 'mr':
            col = np.array(ramp)[np.full(k, 1 if n[1] > 0.5 else 0)]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        lv = np.full(k, _lv(n, len(ramp), 0.0))
        lv = np.where(d < 0.2, lv + 1, lv)
        extra = None
        if mat == 'bn' and nm.startswith('band'):
            zc = p.V[:, 2].mean()
            dz = np.abs(X[:, 2] - zc)
            lv = np.where(dz > p.V[:, 2].ptp() * 0.36, lv + 1, lv)  # 前後の縁が明るい
            lv = np.where(dz < 0.12, lv - 1, lv)  # 真ん中の継ぎ目の筋
            extra = (((np.round(X[:, 0] * 1.6) + np.round(X[:, 1] * 1.6)) % 5) == 0) & (dz > 0.3) & (dz < 0.7)
        if mat == 'dk':
            lv = np.where(((X[:, 0] * 0.9 + X[:, 2] * 0.9) % 1.2) < 0.2, lv - 1, lv)
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        if extra is not None:
            col[extra] = np.array(pal['pit'])
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import broll_gen as G
    tiles = []
    F = G.build()
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 5.0, (1024, 1024))
        row = [K.render(F, yaw, pit, (360, 300), 11.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((-35, 20), (145, 20))]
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/bone_roller_mesh_pal_1204.png'))
