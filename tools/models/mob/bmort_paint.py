# -*- coding: utf-8 -*-
"""骨の砲手のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/bmort_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め・後ろ）
骨は生成りで縁が明るく、砲身は節ごとの継ぎ目（暗い輪）と上向きの面の煤。台は岩鯨の石の灰で、割れ目の線と苔の点。
腱は焦げ茶で巻いた筋。砲口の奥は黒、真ん中に装薬の橙（光る所はここだけ）。
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402
import bmort_gen as G  # noqa: E402
from abfl_paint import _lv  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
PICK = 1

_C = {
    'dk': [(10, 8, 8), (24, 18, 16)],
    'gl': [(255, 150, 50), (255, 214, 120)],
}

PALETTES = {
    1: dict(_C, name='1 生成りの骨・灰の岩・焦げ茶の腱',
            bn=[(128, 116, 92), (164, 152, 124), (198, 188, 160), (226, 220, 196)], soot=(92, 84, 70),
            st=[(70, 72, 74), (94, 96, 98), (120, 122, 122), (146, 148, 146)], moss=(86, 102, 60),
            tn=[(44, 28, 20), (64, 42, 28), (86, 58, 40), (108, 76, 54)]),
    2: dict(_C, name='2 白い骨・青灰の岩・赤茶の腱',
            bn=[(150, 148, 140), (184, 182, 174), (214, 212, 204), (236, 236, 230)], soot=(110, 108, 100),
            st=[(58, 66, 76), (78, 88, 100), (100, 112, 124), (124, 136, 148)], moss=(70, 96, 76),
            tn=[(76, 34, 24), (102, 48, 34), (128, 64, 46), (152, 84, 62)]),
    3: dict(_C, name='3 黄ばんだ骨・茶の岩・黒い腱',
            bn=[(124, 104, 70), (160, 138, 100), (194, 172, 130), (220, 202, 162)], soot=(90, 74, 52),
            st=[(76, 64, 54), (100, 86, 72), (126, 110, 94), (150, 134, 116)], moss=(90, 96, 52),
            tn=[(22, 20, 20), (36, 32, 32), (52, 46, 46), (70, 62, 60)]),
}


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'bn'
        nm = p.name
        glow = np.zeros(k, bool)
        ramp = pal[mat]
        if mat == 'gl':
            col = np.array(ramp)[np.where(np.linalg.norm(X - p.V.mean(0), axis=1) < 0.6, 1, 0)]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        if mat == 'dk':
            col = np.array(ramp)[np.zeros(k, int)]
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        lv = np.full(k, _lv(n, len(ramp), 0.0))
        lv = np.where(d < 0.2, lv + 1, lv)
        extra = None
        if mat == 'bn' and nm in ('barrel', 'muzzle', 'breech'):
            t = (X - G.BR) @ G.D
            lv = np.where((t % 2.4) < 0.3, lv - 1, lv)  # 節の継ぎ目
            extra = (n[1] > 0.6) & (((np.round(X[:, 0] * 1.5) + np.round(X[:, 2] * 1.5)) % 3) == 0)
            if nm == 'muzzle':
                lv = np.where(t > t.max() - 0.4, 3, lv)
        elif mat == 'bn' and nm.startswith('plank'):
            lv = np.where(np.abs(X[:, 0] - p.V[:, 0].mean()) > 0.55, lv - 1, lv)
        if mat == 'st':
            crack = np.abs(((X[:, 0] * 0.7 + X[:, 2] * 0.45) % 3.2) - 1.6) < 0.12
            lv = np.where(crack & (n[1] > 0.5), 0, lv)
            extra = (n[1] > 0.5) & (((np.round(X[:, 0] * 1.2) * 3 + np.round(X[:, 2] * 1.2)) % 11) == 0)
        if mat == 'tn':
            lv = np.where(((X[:, 0] + X[:, 1] + X[:, 2]) % 0.7) < 0.22, lv - 1, lv)
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        if extra is not None:
            col[extra] = np.array(pal['soot'] if mat == 'bn' else pal['moss'])
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    tiles = []
    F = G.build()
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 4.0, (1024, 1024))
        row = [K.render(F, yaw, pit, (360, 360), 8.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((-35, 15), (145, 15))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (730 * 3, 390), (20, 22, 30, 255))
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/bone_mortar_mesh_pal_1204.png'))
