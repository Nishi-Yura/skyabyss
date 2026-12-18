# -*- coding: utf-8 -*-
"""氷の主（氷鎧の大熊）のメッシュの絵（12/04 夜）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/ilord_paint.py pal [<出力.png>]     # 配色 3 案の一覧
毛: 灰白、毛の房の段（斜めの帯で暗く）、背は霜で明るく、腹と脚の内は暗い。氷: 縁が明るく、大きい面の芯が青白く光る（光はこれと面の割れ目だけ）。
爪と牙: 青みの白。鼻と口: 黒と暗い赤。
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
    1: {'name': '1 灰白の毛・氷の青（今の色）',
        'fu': [(70, 76, 88), (104, 112, 126), (138, 147, 162), (168, 177, 191), (204, 212, 222)],
        'ic': [(52, 110, 150), (84, 156, 196), (124, 200, 232), (176, 232, 250)],
        'bn': [(150, 170, 186), (198, 214, 226), (236, 244, 250)],
        'sk': [(16, 18, 24), (34, 38, 48)],
        'mo': [(70, 24, 34), (110, 42, 52)],
        'gl': [(143, 224, 255), (200, 244, 255), (240, 252, 255)]},
    2: {'name': '2 黄ばんだ白の毛・緑がかった氷',
        'fu': [(84, 78, 64), (124, 116, 96), (164, 156, 132), (200, 192, 168), (228, 222, 202)],
        'ic': [(40, 110, 110), (70, 156, 150), (112, 200, 190), (170, 236, 226)],
        'bn': [(160, 160, 150), (204, 204, 194), (238, 238, 230)],
        'sk': [(20, 16, 14), (40, 34, 30)],
        'mo': [(80, 30, 30), (120, 50, 48)],
        'gl': [(150, 255, 220), (204, 255, 238), (240, 255, 250)]},
    3: {'name': '3 暗い灰の毛・紫がかった氷',
        'fu': [(40, 42, 52), (62, 66, 80), (90, 94, 110), (120, 126, 142), (156, 162, 178)],
        'ic': [(70, 80, 160), (104, 120, 204), (148, 164, 236), (196, 208, 252)],
        'bn': [(150, 156, 180), (196, 202, 224), (236, 240, 252)],
        'sk': [(12, 12, 18), (28, 28, 40)],
        'mo': [(70, 24, 50), (110, 40, 72)],
        'gl': [(180, 190, 255), (216, 222, 255), (244, 246, 255)]},
}


def _lv(n, steps, bias=0.0):
    lum = 0.40 + 0.52 * max(0.0, float(np.dot(n, L))) + 0.10 * float(n[1]) + bias
    return int(np.clip(round(lum * (steps - 1)), 0, steps - 1))


def painter_for(pal):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'fu'
        ramp = pal[mat]
        glow = np.zeros(k, bool)
        if mat == 'gl':
            col = np.array(pal['gl'])[np.where(d < 0.4, 1, 2)]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        lv = np.full(k, _lv(n, len(ramp)))
        fin = np.isfinite(d)
        wide = d[fin].max() > 1.1 if fin.any() else False
        if mat == 'fu':
            # 毛の房: 体の向きに沿った斜めの帯（段）を 1 段暗く
            hz = X[:, 0] + X[:, 2] * 0.62
            lock = np.floor(hz / 2.6)
            tier = (X[:, 1] + (lock * 2.37 % 1.0) * 2.4) % 6.8
            sep = (np.abs((hz / 2.6) % 1.0 - 0.5) > 0.42) & (tier < 1.8)
            band = (tier < 0.9) | sep  # layered hanging locks: a shadow under each tier, thin gaps between locks
            lv = np.where(band, lv - 1, lv)
            if wide:
                lv = np.where(d < 0.45, lv - 1, lv)
            # 背の霜: 上を向く面で高い所ほど明るい
            frost = (n[1] > 0.55) & (X[:, 1] > 36.0)
            lv = np.where(frost, lv + 1, lv)
            # 腹・脚の内側は暗い
            lv = np.where(n[1] < -0.55, lv - 1, lv)
        elif mat == 'ic':
            if wide:
                lv = np.where(d < 0.35, lv + 1, lv)  # 縁が明るい
            col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
            shade = lv <= 1  # 陰の面は中から青白く光る（夜に氷が読める）
            col[shade] = pal['gl'][0]
            glow = glow | shade
            if wide and d[fin].max() > 0.9 and p.name != 'visor':  # 面の芯が青白く光る（氷の中の光）
                core = fin & (d > d[fin].max() * 0.5)
                col[core] = pal['gl'][0]
                glow = glow | core
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        elif mat == 'bn':
            lv = np.where(np.linalg.norm(X - p.V[-1], axis=1) < 1.0, lv + 1, lv)
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(F, out):
    tiles = []
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, (1024, 1024))
        row = [K.render(F, yaw, pit, (360, 360), 4.2, (0, 26, 2), atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255))
               for yaw, pit in ((-40, 10), (130, 18))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (730 * 3, 390), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 18)
    for i, (nm, row) in enumerate(tiles):
        d.text((i * 730 + 6, 4), nm, fill=(230, 230, 230), font=font)
        for j, im in enumerate(row):
            sheet.paste(im, (i * 730 + j * 360, 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    import ilord_gen as G
    if sys.argv[1] == 'pal':
        pal_sheet(G.build(), sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/ice_lord_mesh_pal_1204.png'))
