# -*- coding: utf-8 -*-
"""月跳ねのメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/mlep_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め前・斜め後ろ）
玄武岩は青みで、腹は節の暗い輪・腹の下は生成り。腿の外側に銀の矢筈（山形の線）。鞍の縁と前翅の脈は銀。
複眼は暗く、上に 1 点の照り。刃・棘・大あごは生成りで縁が暗い。光る所は触角の先の星だけ（淡い金、真ん中が白）。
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
    1: dict(name='1 青い玄武岩・生成り・銀・淡い金の星',
            bs=[(40, 48, 64), (56, 66, 86), (74, 86, 108), (94, 108, 132)],
            bd=[(24, 28, 40), (34, 40, 54), (46, 54, 70), (60, 70, 90)],
            bl=[(176, 168, 148), (200, 194, 174), (222, 216, 198), (240, 236, 222)],
            sv=[(120, 126, 140), (156, 162, 176), (190, 196, 208), (226, 230, 238)],
            st=[(255, 222, 130), (255, 250, 226)]),
    2: dict(name='2 灰の玄武岩・白い刃・金',
            bs=[(62, 62, 66), (84, 84, 90), (108, 108, 114), (132, 132, 140)],
            bd=[(34, 34, 38), (48, 48, 54), (62, 62, 70), (80, 80, 90)],
            bl=[(196, 196, 190), (220, 220, 214), (236, 236, 232), (250, 250, 246)],
            sv=[(150, 120, 50), (190, 156, 70), (220, 188, 100), (244, 220, 140)],
            st=[(255, 240, 200), (255, 255, 245)]),
    3: dict(name='3 藍の殻・桃の刃・銀・青い星',
            bs=[(28, 32, 70), (40, 46, 94), (54, 62, 120), (72, 82, 148)],
            bd=[(18, 20, 44), (26, 30, 62), (36, 42, 82), (48, 56, 104)],
            bl=[(200, 150, 170), (222, 176, 192), (238, 200, 212), (250, 224, 232)],
            sv=[(120, 126, 140), (156, 162, 176), (190, 196, 208), (226, 230, 238)],
            st=[(150, 210, 255), (236, 248, 255)]),
}


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'bs'
        nm = p.name
        glow = np.zeros(k, bool)
        if mat == 'st':
            c = p.V.mean(0)
            r = np.linalg.norm(X - c, axis=1)
            col = np.array(pal['st'])[np.where(r < 0.35, 1, 0)]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        ramp = pal[mat]
        lv = np.full(k, _lv(n, len(ramp), 0.0))
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        if nm == 'abdomen':
            col[np.abs((X[:, 2] % 2.4) - 1.2) < 0.18] = np.array(pal['bd'][0])
            if n[1] < -0.5:
                col[:] = np.array(pal['bl'][1])
        if nm.startswith('femur') and abs(n[0]) > 0.5:
            # 矢筈: 腿の向きに沿う山形の線
            a0, a1 = np.array([7.4, 2.4]), np.array([16.4, 9.8])  # 腿の軸（y, z）
            ax = (a1 - a0) / np.linalg.norm(a1 - a0)
            q = X[:, [1, 2]] - a0
            t = q @ ax
            u = q @ np.array([-ax[1], ax[0]])
            chev = (np.abs(((t - np.abs(u) * 0.8) % 2.6) - 1.3) < 0.3) & (t > 2.0) & (t < 10.0)
            col[chev] = np.array(pal['sv'][2])
        if nm == 'saddle':
            col[(d < 0.16) | (np.abs(X[:, 1] - 10.0) < 0.2)] = np.array(pal['sv'][2])
        if nm.startswith('wing'):
            col[np.abs((X[:, 2] + X[:, 1] * 0.5) % 2.2 - 1.1) < 0.12] = np.array(pal['sv'][1])
            col[d < 0.12] = np.array(pal['sv'][2])
        if nm.startswith('eye'):
            c = p.V.mean(0)
            col[np.linalg.norm(X - (c + np.array([0, 0.8, -0.5])), axis=1) < 0.45] = np.array(pal['sv'][3])
        if mat == 'bl':
            col[d < 0.1] = np.array(ramp[0])
        if mat == 'sv':
            col[d < 0.12] = np.array(ramp[3])
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import mlep_gen as G
    tiles = []
    F = G.build()
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, (512, 512))
        row = [K.render(F, yaw, pit, (300, 260), 9.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((-40, 12), (130, 18))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (610 * 3, 290), (20, 22, 30, 255))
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/moon_leaper_mesh_pal_1204.png'))

TEX_STAGES = ('_s1', '_s2')  # 月の段の絵（描き手が段 2・3 で <名前>_s1/_s2.png を読む。今は段で肌を変えない）
