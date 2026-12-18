# -*- coding: utf-8 -*-
"""網打ちのメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/ncst_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め前・斜め後ろ）
網は暗い目の地に、麻の縄の菱の網目の線（交わりは明るい結び目）。半纏は濡れた藍緑で縦の濡れ筋。手拭いは褪せた生成りに藍の縞 1 本。
肌は流木の灰で、顔に落ちくぼんだ目の穴 2 つと口の線。縄はよりの斜めの筋。光るのは真ん中の浮き玉だけ（淡い金、照りは白）。
段階 1・2 は肌が暗くなり、胸と頬に光る割れ目（浮き玉と同じ色）。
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
    1: dict(name='1 流木の肌・藍緑の半纏・麻の網・金の浮き',
            sk=[(96, 90, 78), (122, 115, 100), (148, 140, 124), (172, 164, 146)],
            cf=[(24, 38, 40), (34, 52, 52), (46, 66, 64), (60, 82, 78)],
            tw=[(150, 142, 118), (176, 168, 144), (200, 192, 168), (220, 214, 194)],
            rp=[(98, 80, 48), (124, 104, 64), (150, 128, 82), (176, 154, 104)],
            nt=[(20, 30, 32), (26, 38, 40), (32, 46, 48), (40, 56, 56)],
            pb=[(30, 30, 34), (44, 44, 50), (60, 60, 66), (78, 78, 86)],
            gs=[(40, 90, 60), (56, 116, 78), (76, 144, 98), (110, 176, 130)],
            st=[(70, 58, 38), (90, 76, 50), (110, 94, 64), (130, 112, 80)],
            dk=[(26, 24, 22), (36, 34, 30), (46, 44, 40), (56, 54, 48)],
            ey=(14, 12, 12), st_band=(50, 70, 96),
            gl=[(230, 196, 110), (255, 236, 170), (255, 252, 230)]),
    2: dict(name='2 白茶の肌・黒い半纏・赤茶の網・青白い浮き',
            sk=[(130, 120, 106), (160, 150, 134), (186, 176, 160), (208, 200, 186)],
            cf=[(22, 22, 26), (32, 32, 38), (44, 44, 52), (58, 58, 66)],
            tw=[(170, 60, 50), (196, 80, 66), (216, 104, 86), (232, 130, 110)],
            rp=[(110, 60, 40), (136, 78, 52), (160, 98, 66), (184, 120, 84)],
            nt=[(16, 18, 22), (22, 24, 30), (28, 30, 38), (36, 38, 46)],
            pb=[(30, 30, 34), (44, 44, 50), (60, 60, 66), (78, 78, 86)],
            gs=[(40, 80, 100), (56, 104, 128), (76, 132, 156), (110, 166, 190)],
            st=[(70, 58, 38), (90, 76, 50), (110, 94, 64), (130, 112, 80)],
            dk=[(20, 20, 22), (30, 30, 32), (40, 40, 44), (50, 50, 54)],
            ey=(10, 10, 12), st_band=(30, 30, 36),
            gl=[(150, 210, 240), (210, 240, 255), (250, 254, 255)]),
    3: dict(name='3 青灰の肌・褐色の半纏・草色の網・橙の浮き',
            sk=[(80, 90, 96), (104, 114, 120), (128, 138, 144), (152, 162, 168)],
            cf=[(54, 38, 28), (72, 52, 38), (92, 68, 50), (112, 86, 64)],
            tw=[(120, 130, 140), (146, 156, 166), (170, 180, 190), (192, 200, 210)],
            rp=[(90, 96, 52), (112, 120, 66), (136, 144, 82), (160, 168, 100)],
            nt=[(24, 28, 20), (32, 38, 26), (40, 48, 32), (50, 60, 40)],
            pb=[(30, 30, 34), (44, 44, 50), (60, 60, 66), (78, 78, 86)],
            gs=[(40, 90, 60), (56, 116, 78), (76, 144, 98), (110, 176, 130)],
            st=[(70, 58, 38), (90, 76, 50), (110, 94, 64), (130, 112, 80)],
            dk=[(26, 24, 22), (36, 34, 30), (46, 44, 40), (56, 54, 48)],
            ey=(14, 12, 12), st_band=(80, 60, 40),
            gl=[(250, 150, 60), (255, 200, 120), (255, 240, 210)]),
}


def painter_for(pal, stage=None):
    import ncst_gen as G
    st = G.STAGE if stage is None else stage

    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'cf'
        nm = p.name
        glow = np.zeros(k, bool)
        gl = np.array(pal['gl'])
        if mat == 'gl':
            c = p.V.mean(0)
            q = (X - c) / max(np.linalg.norm(p.V - c, axis=1).max(), 1e-3)
            col = gl[np.where(q[:, 1] - q[:, 2] * 0.5 > 0.55, 2, np.where(q[:, 1] > -0.2, 1, 0))]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        ramp = pal[mat]
        lv = np.full(k, _lv(n, len(ramp), 0.0))
        if mat == 'sk' and st >= 1:
            lv = lv - st
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        if mat == 'nt':
            a = (X[:, 0] - X[:, 1]) % 2.6
            b = (X[:, 0] + X[:, 1]) % 2.6
            la, lb = np.abs(a - 1.3) > 1.05, np.abs(b - 1.3) > 1.05
            col[la | lb] = np.array(pal['rp'][2])
            col[la & lb] = np.array(pal['rp'][3])
            if st >= 2:  # 右下が破れて目が切れる
                torn = (X[:, 0] > 1.0) & (X[:, 1] < 13.0)
                col[torn & (la ^ lb) & ((X[:, 1] * 3).astype(int) % 2 == 0)] = np.array(ramp[0])
        if mat == 'rp':
            t = (X[:, 0] * 0.8 + X[:, 1] * 1.4 + X[:, 2] * 0.8) % 1.1
            col[np.abs(t - 0.55) < 0.12] = np.array(ramp[0])
        if mat == 'cf':
            col[np.abs((X[:, 0] * 1.7 + X[:, 2] * 0.5) % 3.1 - 1.55) < 0.12] = np.array(ramp[min(3, int(np.median(lv)) + 1)])
            col[d < 0.1] = np.array(ramp[0])
        if mat == 'tw' and nm == 'wrap':
            col[np.abs(X[:, 1] - 29.15) < 0.2] = np.array(pal['st_band'])
        if nm == 'skull' and n[2] < -0.3:
            for s in (-1, 1):
                e = np.hypot(X[:, 0] - s * 1.0, X[:, 1] - 27.4) < 0.55
                col[e] = np.array(pal['ey'])
            col[(np.abs(X[:, 1] - 25.9) < 0.14) & (np.abs(X[:, 0]) < 0.9)] = np.array(pal['ey'])
        if st >= 1 and (nm in ('chest', 'skull', 'jaw') or (st >= 2 and nm.startswith(('upper', 'fore')))):
            # 光る割れ目: 斜めのジグザグの線
            z = np.abs(((X[:, 1] * 1.3 + np.abs(((X[:, 0] * 2.0) % 2.0) - 1.0) * 0.8) % (3.4 if st == 1 else 2.2)) - 0.4) < 0.13
            if nm == 'skull':
                z &= (X[:, 1] < 27.0) & (X[:, 0] > 0.6)
            col[z] = gl[1]
            glow |= z
        if mat == 'pb':
            col[d < 0.1] = np.array(ramp[0])
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import ncst_gen as G
    tiles = []
    F = G.build()
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, (512, 512))
        row = [K.render(F, yaw, pit, (300, 320), 8.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((-30, 8), (150, 12))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (610 * 3, 350), (20, 22, 30, 255))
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/net_caster_mesh_pal_1204.png'))
