# -*- coding: utf-8 -*-
"""骨棘の射手のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/rarc_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め前・斜め後ろ）
骨は黄ばんだ象牙（明暗の段）で、骨の縁は暗い線。頭骨の眼窩は暗い穴に淡い黄緑の光る点。鼻づらに鼻の穴の暗い点 2 つ。
籠の中は暗い。苔は青緑。弦と握りは暗い筋で、握りに巻きの線。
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
    1: dict(name='1 黄ばんだ象牙・青緑の苔・黄緑の眼',
            bn=[(150, 132, 96), (186, 168, 126), (214, 198, 156), (234, 222, 186)],
            dk=[(16, 14, 14), (24, 20, 20), (32, 28, 26), (42, 36, 34)],
            ms=[(40, 90, 80), (56, 116, 100), (76, 140, 120), (100, 164, 140)],
            sn=[(50, 36, 28), (68, 50, 38), (88, 66, 50), (110, 84, 64)],
            hole=(20, 16, 14), gl=(200, 240, 120)),
    2: dict(name='2 白い骨・灰の苔・青い眼',
            bn=[(170, 170, 166), (200, 200, 196), (224, 224, 220), (242, 242, 238)],
            dk=[(16, 16, 20), (24, 24, 30), (32, 32, 40), (42, 42, 52)],
            ms=[(90, 96, 96), (114, 120, 120), (138, 146, 144), (162, 170, 168)],
            sn=[(40, 40, 50), (56, 56, 68), (74, 74, 88), (94, 94, 110)],
            hole=(18, 18, 24), gl=(140, 210, 255)),
    3: dict(name='3 赤茶の骨・黄緑の苔・橙の眼',
            bn=[(120, 72, 52), (152, 96, 70), (182, 124, 94), (208, 152, 120)],
            dk=[(16, 12, 10), (24, 18, 14), (32, 24, 20), (42, 32, 26)],
            ms=[(90, 110, 40), (114, 136, 54), (140, 162, 70), (166, 186, 92)],
            sn=[(50, 36, 28), (68, 50, 38), (88, 66, 50), (110, 84, 64)],
            hole=(20, 12, 10), gl=(255, 170, 80)),
}


def painter_for(pal, stage=None):
    import rarc_gen as G

    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'bn'
        nm = p.name
        glow = np.zeros(k, bool)
        ramp = pal[mat]
        lv = np.full(k, _lv(n, len(ramp), 0.0))
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        if mat == 'bn':
            col[d < 0.06] = np.array(ramp[0])
        if nm == 'cranium' and n[2] > -0.2:
            for s in (1, -1):
                e = G.SK + G.P(s * 0.95, 0.35, 1.0)
                r = np.linalg.norm(X - e, axis=1)
                col[r < 0.62] = np.array(pal['hole'])
                g = r < 0.3
                col[g] = np.array(pal['gl'])
                glow |= g
        if nm == 'snout' and n[2] > 0.3:
            tip = G.SK + G.P(0, -0.9, 4.8 * (1.0 if G.PICK_V == 'A' else 1.25))
            for s in (1, -1):
                col[np.hypot(X[:, 0] - s * 0.25, X[:, 1] - tip[1] - 0.15) < 0.16] = np.array(pal['hole'])
        if nm == 'grip':
            col[np.abs((X[:, 1] * 2.0) % 1.0 - 0.5) < 0.12] = np.array(ramp[0])
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import rarc_gen as G
    tiles = []
    F = G.build()
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 4.0, (512, 512))
        row = [K.render(F, yaw, pit, (300, 300), 9.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((150, 8), (-30, 10))]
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/rib_archer_mesh_pal_1204.png'))
