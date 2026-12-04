# -*- coding: utf-8 -*-
"""骨馬の槍騎兵のメッシュの絵（12/04 夜）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/blance_paint.py pal [<出力.png>]     # 配色 3 案の一覧
骨: 象牙色、縁が明るく、下側と関節の内は暗い。布: 野盗の赤、擦り切れた横の筋。光は熾の橙 1 色（肋の籠の灯・眼窩）。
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
    1: {'name': '1 白い骨・野盗の赤・熾の橙',
        'bn': [(120, 110, 92), (176, 164, 140), (214, 204, 180), (238, 230, 210)],
        'rag': [(70, 16, 16), (120, 30, 26), (164, 46, 36)],
        'le': [(56, 34, 22), (86, 54, 34), (116, 76, 48)],
        'wd': [(60, 42, 28), (90, 64, 42), (120, 90, 60)],
        'ir': [(30, 30, 34), (52, 52, 58), (84, 84, 92)],
        'ho': [(20, 18, 18), (40, 36, 34), (64, 58, 54)],
        'sk': [(10, 8, 8), (24, 20, 18)],
        'gl': [(255, 130, 40), (255, 190, 90), (255, 236, 170)]},
    2: {'name': '2 灰の骨・黒い布・青白い灯',
        'bn': [(100, 102, 104), (146, 148, 150), (186, 188, 188), (216, 218, 216)],
        'rag': [(20, 20, 26), (40, 40, 50), (62, 62, 76)],
        'le': [(50, 40, 36), (78, 62, 54), (106, 86, 74)],
        'wd': [(60, 42, 28), (90, 64, 42), (120, 90, 60)],
        'ir': [(30, 30, 34), (52, 52, 58), (84, 84, 92)],
        'ho': [(20, 18, 18), (40, 36, 34), (64, 58, 54)],
        'sk': [(10, 8, 8), (24, 20, 18)],
        'gl': [(150, 220, 255), (200, 240, 255), (240, 252, 255)]},
    3: {'name': '3 黄ばんだ骨・藍の布・緑の灯',
        'bn': [(120, 104, 70), (170, 150, 104), (208, 188, 140), (232, 216, 176)],
        'rag': [(20, 30, 70), (34, 50, 110), (52, 74, 146)],
        'le': [(56, 34, 22), (86, 54, 34), (116, 76, 48)],
        'wd': [(60, 42, 28), (90, 64, 42), (120, 90, 60)],
        'ir': [(30, 30, 34), (52, 52, 58), (84, 84, 92)],
        'ho': [(20, 18, 18), (40, 36, 34), (64, 58, 54)],
        'sk': [(10, 8, 8), (24, 20, 18)],
        'gl': [(140, 255, 120), (190, 255, 170), (236, 255, 226)]},
}


def _lv(n, steps, bias=0.0):
    lum = 0.40 + 0.52 * max(0.0, float(np.dot(n, L))) + 0.10 * float(n[1]) + bias
    return int(np.clip(round(lum * (steps - 1)), 0, steps - 1))


def painter_for(pal):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'bn'
        ramp = pal[mat]
        glow = np.zeros(k, bool)
        g = np.array(pal['gl'])
        if mat == 'gl':
            col = g[np.where(d < 0.4, 1, 2)]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        lv = np.full(k, _lv(n, len(ramp)))
        fin = np.isfinite(d)
        dm = d[fin].max() if fin.any() else 0.0
        if mat == 'bn':
            if dm > 0.8:
                lv = np.where(d < 0.3, lv + 1, lv)
            lv = np.where(n[1] < -0.4, lv - 1, lv)  # 骨の下側と関節の内は暗い
        if mat == 'rag':
            hem = (X[:, 1] % 3.4) < 0.5  # 擦り切れた横の筋
            lv = np.where(hem, lv - 1, lv)
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(F, out):
    tiles = []
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, (1024, 1024))
        row = [K.render(F, yaw, pit, (360, 400), 5.0, (0, 26, 0), atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255))
               for yaw, pit in ((-35, 10), (140, 18))]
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
    import blance_gen as G
    if sys.argv[1] == 'pal':
        pal_sheet(G.build(), sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/bone_lancer_mesh_pal_1204.png'))
