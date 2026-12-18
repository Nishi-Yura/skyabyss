# -*- coding: utf-8 -*-
"""炉の巨人のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/fgiant_paint.py pal [<出力.png>]     # 配色 3 案の一覧
肌: 焼けた革のような肌、上から煤の垂れ（縦の暗い筋）、腹は 1 段明るい。鉄: 板の継ぎ目と鋲の点、縁は擦れて明るい。
煉瓦: 横の目地と互い違いの縦の目地。革: 縫い目の点線。光る所は炉の火・通気口・口の隙間・槌の焼けた面・火箸の塊・金床の穴だけ。
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
L = K._unit([-0.45, 0.8, -0.55])
PICK = 1

PALETTES = {
    1: {'name': '1 焼けた赤銅の肌・黒鉄・橙の炉',
        'sk2': [(48, 26, 22), (78, 42, 32), (110, 62, 44), (142, 86, 60), (170, 112, 80)],
        'ir': [(22, 22, 26), (40, 40, 46), (62, 62, 68), (90, 88, 92), (124, 120, 120)],
        'br': [(60, 28, 22), (96, 44, 32), (130, 64, 44), (160, 90, 62)],
        'lt': [(40, 28, 20), (64, 46, 32), (90, 66, 46), (116, 88, 62)],
        'cu': [(92, 46, 22), (150, 82, 36), (204, 128, 58), (236, 178, 100)],
        'sk': [(8, 6, 6), (18, 12, 10)],
        'gl': [(255, 120, 30), (255, 180, 80), (255, 236, 170)]},
    2: {'name': '2 灰の石の肌・錆鉄・黄の炉',
        'sk2': [(50, 50, 54), (76, 76, 80), (104, 104, 106), (134, 132, 130), (164, 160, 154)],
        'ir': [(48, 26, 16), (78, 44, 26), (110, 64, 38), (140, 88, 54), (168, 116, 74)],
        'br': [(70, 60, 52), (100, 88, 76), (132, 118, 100), (162, 148, 126)],
        'lt': [(30, 24, 20), (52, 42, 34), (76, 62, 50), (100, 84, 68)],
        'sk': [(8, 8, 8), (18, 18, 18)],
        'gl': [(255, 200, 40), (255, 228, 120), (255, 248, 210)]},
    3: {'name': '3 煤の黒い肌・真鍮・赤の炉',
        'sk2': [(20, 18, 20), (36, 32, 34), (56, 50, 50), (80, 72, 68), (106, 96, 88)],
        'ir': [(70, 52, 20), (110, 84, 34), (150, 118, 52), (190, 156, 80), (222, 194, 120)],
        'br': [(48, 30, 28), (76, 46, 40), (104, 66, 56), (132, 90, 74)],
        'lt': [(50, 22, 18), (80, 36, 28), (110, 54, 40), (140, 76, 56)],
        'sk': [(6, 4, 4), (14, 10, 10)],
        'gl': [(240, 60, 30), (255, 120, 70), (255, 200, 160)]},
}


def _lv(n, steps, bias=0.0):
    lum = 0.40 + 0.52 * max(0.0, float(np.dot(n, L))) + 0.10 * float(n[1]) + bias
    return int(np.clip(round(lum * (steps - 1)), 0, steps - 1))


def painter_for(pal):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'sk2'
        ramp = pal[mat]
        glow = np.zeros(k, bool)
        if mat == 'gl':
            col = np.array(ramp)[np.where(d < 0.4, 1, 2)]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        lv = np.full(k, _lv(n, len(ramp), {'sk2': -0.02, 'ir': -0.04}.get(mat, 0.0)))
        wide = d.max() > 1.1 if np.isfinite(d).any() else False
        if wide:
            lv = np.where(d < 0.5, lv - 1, lv)
        if mat == 'sk2':
            soot = (((X[:, 0] * 1.3 + np.sin(X[:, 2] * 0.7) * 2.0) % 7.5) < 0.8) & (n[1] > -0.4) & (X[:, 1] > 40.0 + 3.0 * np.sin(X[:, 0] * 0.9))  # 煤の垂れ（肩と胸の上だけ、まばらに）
            lv = np.where(soot, lv - 1, lv)
            if p.name in ('chest', 'belly'):
                lv = np.where((n[2] < -0.4) & (X[:, 1] < 46), lv + 1, lv)
        if mat == 'ir':
            seam = (np.abs((X[:, 1] % 4.0) - 2.0) < 0.22) & (np.abs(n[1]) < 0.6)
            lv = np.where(seam, lv - 1, lv)
            rivet = (np.abs((X[:, 1] % 4.0) - 3.0) < 0.35) & (np.abs(((X[:, 0] + X[:, 2]) % 3.0) - 1.5) < 0.35)
            lv = np.where(rivet, lv + 1, lv)
            if wide:
                lv = np.where(d < 0.9, lv + 1, lv)  # 擦れた縁
        if mat == 'br':
            lv = np.where(X[:, 1] > 54.0, lv - 1, lv)  # 頂は煤で 1 段暗い
            row = np.floor(X[:, 1] / 2.0)
            mort_h = np.abs((X[:, 1] % 2.0) - 1.0) > 0.82
            mort_v = np.abs(((X[:, 0] + X[:, 2] + row * 1.6) % 3.2) - 1.6) > 1.42
            lv = np.where(mort_h | mort_v, 0, lv)
        if mat == 'lt':
            stitch = (np.abs((X[:, 1] % 1.4) - 0.7) < 0.25) & (np.abs(((X[:, 0] * 0.8 + X[:, 2]) % 6.0) - 3.0) > 2.6)
            lv = np.where(stitch, lv + 1, lv)
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        if p.name in ('furnace', 'oven'):  # 炉の下の目地と焚き口のまわりの目地は火で赤く滲む
            near = (np.abs(X[:, 0]) < 9.5) & (X[:, 1] > 31.0) & (X[:, 1] < 48.0) & (n[2] < -0.5)
            hot = ((X[:, 1] < 33.5) | near) & (lv == 0)
            col[hot] = pal['gl'][0]
            glow = hot
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(F, out):
    tiles = []
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, (1024, 1024))
        row = [K.render(F, yaw, pit, (360, 400), 4.2, (0, 36, 4), atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255))
               for yaw, pit in ((-30, 10), (150, 15))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (730 * 3, 430), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 18)
    for i, (nm, row) in enumerate(tiles):
        d.text((i * 730 + 6, 4), nm, fill=(230, 230, 230), font=font)
        for j, im in enumerate(row):
            sheet.paste(im, (i * 730 + j * 360, 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    import fgiant_gen as G
    if sys.argv[1] == 'pal':
        pal_sheet(G.build(), sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/forge_giant_mesh_pal_1204.png'))
