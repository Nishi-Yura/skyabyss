# -*- coding: utf-8 -*-
"""苔這いのメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/mcrw_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め前・斜め後ろ）
苔は青緑で、脇に下へ垂れる暗い苔の筋（節ごとに位置をずらす）。腹（下向きの面）は暗い土の茶。房は明るい苔で縁が暗い。
骨の輪は象牙で、等間隔の暗い刻み。頭は黒茶で、あごの縁は 1 段明るい。目は琥珀で真ん中が黒。光る所は触角の玉と茸の傘（淡い黄緑）。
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
    1: dict(name='1 青緑の苔・土の茶・象牙・黄緑の灯',
            mg=[(34, 70, 60), (46, 92, 78), (62, 114, 96), (82, 138, 114)], drip=(26, 54, 46),
            ml=[(70, 120, 70), (92, 146, 84), (116, 170, 100), (142, 194, 120)],
            ub=[(48, 36, 28), (64, 48, 36), (82, 62, 46), (102, 78, 58)],
            bn=[(180, 170, 140), (206, 196, 166), (228, 220, 194), (244, 238, 218)],
            hd=[(28, 22, 18), (40, 32, 26), (54, 44, 36), (70, 58, 48)],
            ey=[(220, 150, 40), (250, 200, 80)],
            lu=[(190, 255, 120), (245, 255, 220)]),
    2: dict(name='2 黄の苔・黒い腹・白い骨・青い灯',
            mg=[(90, 96, 40), (116, 122, 54), (142, 148, 70), (168, 172, 90)], drip=(70, 74, 30),
            ml=[(130, 140, 60), (156, 166, 76), (180, 190, 96), (204, 212, 120)],
            ub=[(26, 24, 22), (38, 36, 32), (52, 48, 44), (68, 64, 58)],
            bn=[(200, 200, 194), (222, 222, 216), (238, 238, 234), (250, 250, 248)],
            hd=[(20, 20, 22), (32, 32, 36), (46, 46, 52), (62, 62, 70)],
            ey=[(200, 60, 40), (250, 120, 80)],
            lu=[(120, 200, 255), (230, 246, 255)]),
    3: dict(name='3 灰緑の苔・赤茶・骨・橙の灯',
            mg=[(60, 72, 62), (78, 92, 80), (98, 114, 100), (120, 136, 122)], drip=(46, 56, 48),
            ml=[(90, 110, 80), (110, 132, 96), (132, 154, 114), (156, 176, 134)],
            ub=[(80, 40, 30), (102, 54, 40), (124, 70, 52), (146, 88, 66)],
            bn=[(180, 170, 140), (206, 196, 166), (228, 220, 194), (244, 238, 218)],
            hd=[(40, 24, 20), (56, 34, 28), (74, 46, 38), (94, 60, 50)],
            ey=[(240, 220, 120), (255, 245, 190)],
            lu=[(255, 170, 70), (255, 230, 180)]),
}


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'mg'
        nm = p.name
        glow = np.zeros(k, bool)
        if mat == 'lu':
            c = p.V.mean(0)
            r = np.linalg.norm(X - c, axis=1)
            col = np.array(pal['lu'])[np.where(r < 0.35, 1, 0)]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        if mat == 'ey':
            c = p.V.mean(0)
            r = np.linalg.norm(X[:, :2] - c[:2], axis=1)
            col = np.array(pal['ey'])[np.where(r < 0.18, 0, 1)]
            col[r < 0.12] = np.array(pal['hd'][0])
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        ramp = pal[mat]
        lv = np.full(k, _lv(n, len(ramp), 0.0))
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        if mat == 'mg':
            if n[1] < -0.45:
                col[:] = np.array(pal['ub'][1])
            else:
                h = sum(ord(ch) for ch in nm) % 5
                drip = (np.abs(((X[:, 2] + h * 0.7) % 1.6) - 0.8) < 0.16) & (np.abs(X[:, 0]) > 1.6) & (X[:, 1] < 4.6 + h * 0.2)
                col[drip] = np.array(pal['drip'])
        if mat == 'ml':
            col[d < 0.14] = np.array(ramp[0])
        if mat == 'bn':
            if nm.endswith('ring'):
                ang = np.arctan2(X[:, 1] - 4.0, X[:, 0])
                col[np.abs(((ang * 16 / np.pi) % 2.0) - 1.0) < 0.16] = np.array(ramp[0])
            else:
                col[d < 0.1] = np.array(ramp[0])
        if mat == 'hd' and nm == 'jaw':
            col[d < 0.14] = np.array(ramp[3])
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import mcrw_gen as G
    tiles = []
    F = G.build()
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, (512, 512))
        row = [K.render(F, yaw, pit, (300, 240), 8.5, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((140, 18), (-40, 18))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (610 * 3, 270), (20, 22, 30, 255))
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/moss_crawler_mesh_pal_1204.png'))
