# -*- coding: utf-8 -*-
"""潮の手のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/thand_paint.py pal [<出力.png>]     # 配色 3 案の一覧（形 1・形 3）
濡れた肌は上を向く面が光って一段明るく、関節に皺の輪。水たまりは中心から広がる波紋の輪。
爪は形 1 で白っぽく、形 2 から光る。段 2 は手首に縦の割れ目が光り、段 3 は切れた腕の切り口が光る。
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
    1: {'name': '1 青緑の濡れた肌・深い青の水・水色の光',
        'sk': [(52, 80, 82), (78, 112, 112), (110, 146, 142), (150, 184, 176)],
        'wt': [(14, 36, 66), (22, 56, 96), (36, 82, 126), (60, 112, 156)],
        'wb': [(20, 46, 34), (34, 70, 50), (52, 98, 68), (76, 128, 90)],
        'dk': [(4, 8, 14), (10, 18, 28)],
        'gl': [(120, 230, 255), (190, 245, 255), (240, 252, 255)]},
    2: {'name': '2 白くふやけた肌・黒い水・緑の光',
        'sk': [(140, 140, 126), (178, 178, 162), (210, 208, 192), (234, 232, 220)],
        'wt': [(8, 14, 20), (16, 26, 34), (28, 42, 52), (44, 62, 72)],
        'wb': [(30, 50, 30), (48, 76, 44), (70, 104, 60), (96, 134, 80)],
        'dk': [(2, 4, 6), (8, 12, 16)],
        'gl': [(120, 255, 150), (190, 255, 210), (240, 255, 245)]},
    3: {'name': '3 紫の肌・碧の水・桃色の光',
        'sk': [(70, 52, 84), (100, 76, 116), (134, 106, 150), (170, 142, 184)],
        'wt': [(10, 60, 66), (18, 88, 92), (32, 120, 120), (56, 150, 146)],
        'wb': [(40, 30, 50), (60, 46, 72), (84, 66, 98), (110, 90, 126)],
        'dk': [(6, 4, 10), (14, 10, 20)],
        'gl': [(255, 120, 200), (255, 180, 230), (255, 230, 245)]},
}


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        import thand_gen as G
        st = stage or G.STAGE or 1
        k = len(X)
        mat = p.mat if p.mat in pal else 'sk'
        ramp = pal[mat]
        glow = np.zeros(k, bool)
        g = np.array(pal['gl'])
        if mat == 'gl':
            col = g[np.where(d < 0.2, 1, 2)]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        lv = np.full(k, _lv(n, len(ramp), -0.08 * (st - 1)))
        hot = np.zeros(k, bool)
        if mat == 'wt':
            r = np.hypot(X[:, 0], X[:, 2])
            ripple = (r % 2.4) < 0.4  # 波紋の輪
            lv = np.where(ripple & (n[1] > 0.5), lv + 1, lv)
        nail = np.zeros(k, bool)
        if mat == 'sk':
            if n[1] > 0.6:
                lv = lv + 1  # 濡れて光る上の面
            nm = p.name.split('_')[-1]
            if nm[0] in 'ft' and nm != 'fore':  # 指と親指: 先が爪、節に皺
                a, b = p.V[0], p.V[-1]
                ab = b - a
                t = np.clip(((X - a) @ ab) / max(1e-6, ab @ ab), 0, 1)
                nail = t > 0.8
                lv = np.where((np.abs(t - 0.5) < 0.05), lv - 1, lv)
            if nm in ('arm', 'fore'):
                a = p.V[0]
                wr = (np.linalg.norm(X - a, axis=1) % 3.0) < 0.3  # 皺の輪
                lv = np.where(wr, lv - 1, lv)
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        if mat == 'sk':
            if st >= 2:
                hot = hot | nail
                if p.name.endswith('_fore'):
                    c = p.V.mean(0)
                    hot = hot | ((np.abs(X[:, 0] - c[0] + (X[:, 2] - c[2]) * 0.3) < 0.18) & (np.linalg.norm(X - p.V[-1], axis=1) < 3.2))
            else:
                col[nail] = np.array(ramp[-1])
            if st >= 3 and p.name == 'a2_arm':
                hot = hot | (n[1] > 0.6)  # 切り株の切り口
            if st >= 3 and p.name == 'a2_palm':
                hot = hot | (n[1] < -0.6)
        col[hot] = g[0]
        glow = glow | hot
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import thand_gen as G
    tiles = []
    for key, pal in PALETTES.items():
        row = []
        for st in (1, 3):
            F = G.build(None, st)
            atlas, glow, uvs = K.bake(F, painter_for(pal, st), 4.0, (1024, 1024))
            row.append(K.render(F, -30, 25, (360, 400), 8.5, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)))
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (730 * 3, 430), (20, 22, 30, 255))
    dr = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 18)
    for i, (nm, row) in enumerate(tiles):
        dr.text((i * 730 + 6, 4), nm + '（形 1・形 3）', fill=(230, 230, 230), font=font)
        for j, im in enumerate(row):
            sheet.paste(im, (i * 730 + j * 360, 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    if sys.argv[1] == 'pal':
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/abyss_tide_hands_mesh_pal_1204.png'))
