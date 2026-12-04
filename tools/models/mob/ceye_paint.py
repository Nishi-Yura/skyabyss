# -*- coding: utf-8 -*-
"""晶の目玉のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/ceye_paint.py pal [<出力.png>]     # 配色 3 案の一覧（前・斜め後ろ）
瞼と背の岩は暗い青紫の石で、瞼の縁は明るい線。結晶は淡い青で、稜（面の向きが変わる所）と先は白。
白目は生成りで、前に縦の黒い瞳と、そのまわりの虹彩（雷の黄。光る所はここだけ）。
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
    1: dict(name='1 青紫の石・淡い青の結晶・雷の黄の虹彩',
            rk=[(30, 26, 44), (42, 36, 60), (56, 48, 78), (72, 62, 98)], rim=(110, 98, 140),
            cy=[(120, 170, 220), (150, 200, 240), (186, 226, 252), (230, 246, 255)],
            ey=[(200, 194, 176), (222, 218, 202), (238, 236, 224), (248, 246, 238)],
            iris=(255, 226, 70), pupil=(12, 10, 16)),
    2: dict(name='2 黒い石・紫の結晶・白い虹彩',
            rk=[(18, 18, 22), (28, 28, 34), (40, 40, 48), (54, 54, 64)], rim=(90, 90, 104),
            cy=[(130, 90, 200), (160, 120, 230), (196, 160, 248), (236, 220, 255)],
            ey=[(200, 194, 176), (222, 218, 202), (238, 236, 224), (248, 246, 238)],
            iris=(240, 240, 255), pupil=(20, 10, 30)),
    3: dict(name='3 灰の石・緑の結晶・赤い虹彩',
            rk=[(60, 60, 62), (80, 80, 84), (102, 102, 106), (126, 126, 130)], rim=(160, 160, 166),
            cy=[(90, 190, 150), (120, 216, 176), (160, 236, 204), (220, 252, 236)],
            ey=[(200, 194, 176), (222, 218, 202), (238, 236, 224), (248, 246, 238)],
            iris=(255, 80, 60), pupil=(12, 8, 8)),
}


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'rk'
        nm = p.name
        glow = np.zeros(k, bool)
        ramp = pal[mat]
        lv = np.full(k, _lv(n, len(ramp), 0.0))
        lv = np.where(d < 0.2, lv + 1, lv)
        if mat == 'cy':
            lv = np.where(d < 0.1, 3, np.clip(lv, 0, 2))
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        if nm.startswith('lid'):
            col[X[:, 2] < p.V[:, 2].min() + 0.5] = np.array(pal['rim'])
        if nm == 'eyeball' and n[2] < -0.2:
            dx, dy = X[:, 0], X[:, 1] - 18.0
            r = np.hypot(dx, dy)
            iris = r < 1.9
            pupil = (np.abs(dx) < 0.38) & (np.abs(dy) < 1.5)
            col[iris] = np.array(pal['iris'])
            col[pupil] = np.array(pal['pupil'])
            glow |= iris & ~pupil
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import ceye_gen as G
    tiles = []
    F = G.build()
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, (512, 512))
        row = [K.render(F, yaw, pit, (300, 340), 10.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((0, 5), (-40, 15))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (610 * 3, 370), (20, 22, 30, 255))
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/crystal_eye_mesh_pal_1204.png'))
