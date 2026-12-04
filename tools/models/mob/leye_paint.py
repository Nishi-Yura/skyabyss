# -*- coding: utf-8 -*-
"""灯守の目のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/leye_paint.py pal [<出力.png>]     # 配色 3 案の一覧（前・斜め後ろ）
雲の灰白は明るさの段だけで、縁は 1 段明るい。屋根は横の瓦の段の線、鎧戸は横の羽板の線。枠と柱は深い灰青で縁が明るい。
レンズは淡い硝子で、フレネルの段（縦の明暗の帯）。目玉は深い灰青で、前の面に虹彩の同心の白い輪（光る）と真っ黒な瞳。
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
TEX_STAGES = ('_s1', '_s2')  # 月の段の絵（描き手が段 2・3 で <名前>_s1/_s2.png を読む。今は段で肌を変えない）
ATLAS = (1024, 1024)

PALETTES = {
    1: dict(name='1 雲の灰白・深い灰青・白い虹彩',
            cw=[(150, 156, 168), (182, 188, 198), (208, 212, 220), (232, 234, 240)], line=(126, 132, 146),
            fr=[(34, 42, 60), (46, 56, 78), (60, 72, 98), (78, 92, 120)],
            ey=[(18, 22, 34), (26, 32, 48), (34, 42, 62), (44, 54, 78)], pupil=(4, 4, 8),
            ln=[(170, 196, 210), (196, 220, 230), (220, 238, 244), (240, 250, 252)],
            iris=[(220, 236, 255), (255, 255, 255)]),
    2: dict(name='2 象牙・青銅・琥珀の虹彩',
            cw=[(160, 148, 124), (190, 178, 152), (214, 204, 180), (236, 228, 208)], line=(136, 124, 100),
            fr=[(60, 44, 28), (80, 60, 38), (104, 80, 50), (130, 102, 66)],
            ey=[(30, 22, 16), (42, 32, 22), (56, 42, 30), (72, 56, 40)], pupil=(6, 4, 2),
            ln=[(200, 180, 140), (222, 204, 166), (240, 226, 192), (252, 242, 220)],
            iris=[(255, 196, 90), (255, 240, 190)]),
    3: dict(name='3 淡い藤の灰・紺・水色の虹彩',
            cw=[(140, 134, 160), (170, 164, 190), (196, 190, 214), (222, 218, 236)], line=(116, 110, 138),
            fr=[(20, 26, 56), (30, 38, 76), (42, 52, 100), (58, 70, 126)],
            ey=[(12, 14, 30), (20, 22, 44), (28, 32, 60), (38, 44, 80)], pupil=(2, 2, 6),
            ln=[(150, 200, 220), (180, 222, 238), (206, 238, 248), (232, 250, 255)],
            iris=[(120, 230, 255), (230, 252, 255)]),
}


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'cw'
        nm = p.name
        glow = np.zeros(k, bool)
        ramp = pal[mat]
        lv = np.full(k, _lv(n, len(ramp), 0.0))
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        if mat == 'cw':
            if nm == 'roof' and n[1] > 0.2:
                col[((X[:, 1] - 33.6) % 1.4) < 0.22] = np.array(pal['line'])
            if nm.startswith('shutter') and abs(n[1]) < 0.5:
                col[((X[:, 1] - 13.6) % 1.8) < 0.3] = np.array(pal['line'])
            col[d < 0.12] = np.array(ramp[3])
        if mat == 'fr':
            col[d < 0.12] = np.array(ramp[3])
        if mat == 'ln':
            band = (np.floor((X[:, 1] + 0.3) / 1.1) % 2) == 0
            col[band] = np.array(ramp[max(0, int(lv[0]) - 1)])
            col[d < 0.12] = np.array(ramp[3])
        if mat == 'ey' and n[2] < -0.3:
            r = np.hypot(X[:, 0], X[:, 1] - 22.0)
            ring = (np.abs(r - 1.3) < 0.22) | (np.abs(r - 2.3) < 0.2) | (np.abs(r - 3.2) < 0.18)
            col[ring] = np.array(pal['iris'][0])
            col[ring & (r < 1.6)] = np.array(pal['iris'][1])
            glow |= ring
            col[r < 0.8] = np.array(pal['pupil'])
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import leye_gen as G
    tiles = []
    F = G.build()
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, ATLAS)
        row = [K.render(F, yaw, pit, (300, 400), 6.5, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((-20, 8), (150, 12))]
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/lamp_eye_mesh_pal_1204.png'))
