# -*- coding: utf-8 -*-
"""潮招きのメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/tdbk_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め前・斜め後ろ）
屋根瓦は暗い灰青で、上を向く面に瓦の筋（横の暗い線）、軒の縁は明るい線。体と脚は赤茶、大鋏は錆びた赤。
指は骨の白で、大鋏の指先の 3 割は淡い青緑で光る（潮を呼ぶ所）。藤壺は灰白で頂に暗い穴。帆は日焼けた生成りに横の継ぎ目。
帆柱は暗い木。口の石は灰で縦の溝。目は黒に白い光の点。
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
ATLAS = (1024, 1024)

PALETTES = {
    1: dict(name='1 灰青の瓦・赤茶の体・錆びた赤の大鋏・青緑の指先',
            rf=[(40, 50, 64), (56, 68, 86), (74, 88, 108), (110, 126, 146)],
            bd=[(96, 46, 34), (122, 62, 44), (150, 82, 58), (178, 106, 76)],
            cw=[(110, 36, 28), (144, 50, 36), (176, 70, 48), (206, 98, 68)],
            bn=[(180, 172, 150), (212, 206, 186), (232, 228, 212), (246, 244, 234)],
            bc=[(140, 140, 134), (172, 172, 164), (200, 200, 192), (224, 224, 216)],
            sl=[(170, 156, 120), (196, 182, 146), (218, 206, 172), (236, 226, 198)],
            wd=[(48, 34, 24), (66, 48, 34), (86, 64, 46), (108, 82, 60)],
            st=[(90, 92, 94), (116, 118, 120), (142, 144, 146), (168, 170, 172)],
            ey=[(10, 10, 12), (18, 18, 22), (28, 28, 34), (40, 40, 48)],
            dark=(22, 24, 28), gl=(140, 240, 220)),
    2: dict(name='2 黒い瓦・灰の体・青い大鋏・白の指先',
            rf=[(24, 26, 32), (36, 38, 46), (50, 54, 64), (80, 84, 96)],
            bd=[(80, 82, 88), (102, 104, 110), (126, 128, 134), (152, 154, 160)],
            cw=[(36, 60, 110), (48, 78, 140), (64, 98, 170), (90, 124, 196)],
            bn=[(180, 172, 150), (212, 206, 186), (232, 228, 212), (246, 244, 234)],
            bc=[(140, 140, 134), (172, 172, 164), (200, 200, 192), (224, 224, 216)],
            sl=[(150, 150, 146), (176, 176, 172), (200, 200, 196), (222, 222, 218)],
            wd=[(48, 34, 24), (66, 48, 34), (86, 64, 46), (108, 82, 60)],
            st=[(70, 72, 74), (94, 96, 98), (118, 120, 122), (142, 144, 146)],
            ey=[(10, 10, 12), (18, 18, 22), (28, 28, 34), (40, 40, 48)],
            dark=(16, 16, 20), gl=(230, 250, 255)),
    3: dict(name='3 緑青の瓦・砂の体・橙の大鋏・青の指先',
            rf=[(50, 90, 80), (66, 112, 100), (86, 136, 122), (120, 166, 150)],
            bd=[(150, 124, 84), (176, 150, 106), (200, 174, 130), (222, 198, 156)],
            cw=[(180, 90, 30), (210, 114, 44), (232, 140, 64), (248, 170, 96)],
            bn=[(180, 172, 150), (212, 206, 186), (232, 228, 212), (246, 244, 234)],
            bc=[(140, 140, 134), (172, 172, 164), (200, 200, 192), (224, 224, 216)],
            sl=[(170, 156, 120), (196, 182, 146), (218, 206, 172), (236, 226, 198)],
            wd=[(48, 34, 24), (66, 48, 34), (86, 64, 46), (108, 82, 60)],
            st=[(90, 92, 94), (116, 118, 120), (142, 144, 146), (168, 170, 172)],
            ey=[(10, 10, 12), (18, 18, 22), (28, 28, 34), (40, 40, 48)],
            dark=(22, 24, 28), gl=(120, 190, 255)),
}


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        nm = p.name
        mat = p.mat if p.mat in pal else 'bd'
        ramp = pal[mat]
        lv = np.full(k, _lv(n, len(ramp), 0.0))
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        glow = np.zeros(k, bool)
        if mat == 'rf':
            if n[1] > 0.3 and nm.startswith('roof'):
                col[(X[:, 1] * 1.4) % 1.0 < 0.22] = np.array(ramp[0])
            col[d < 0.06] = np.array(ramp[3])
        if mat == 'bn' and nm.startswith('finger'):
            z0, z1 = p.V[:, 2].min(), p.V[:, 2].max()
            tip = X[:, 2] > z0 + 0.7 * (z1 - z0)
            col[tip] = np.array(pal['gl'])
            glow |= tip
        if mat == 'bc' and n[1] > 0.6:
            col[:] = np.array(pal['dark'])
        if mat == 'sl':
            col[np.abs((X[:, 1] * 0.5) % 1.0 - 0.5) < 0.05] = np.array(ramp[0])
        if mat == 'st' and abs(n[2]) > 0.5:
            col[np.abs((X[:, 0] * 0.5) % 1.0 - 0.5) < 0.08] = np.array(ramp[0])
        if nm.startswith('eye_'):
            col[(n[2] > 0.3) & (np.abs(X[:, 1] - 58.4) < 0.9) & (np.abs(np.abs(X[:, 0]) - 8.6) < 0.9)] = (235, 235, 240)
        if mat in ('cw', 'bd') and nm in ('palm', 'shell', 'cshand'):
            col[d < 0.05] = np.array(ramp[3])
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import tdbk_gen as G
    tiles = []
    F = G.build()
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 1.0, (1024, 1024))
        row = [K.render(F, yaw, pit, (300, 260), 2.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((145, 18), (-35, 18))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (610 * 3, 290), (20, 22, 30, 255))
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/tide_beckoner_mesh_pal_1204.png'))
