# -*- coding: utf-8 -*-
"""雷角の兜虫のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/hbtl_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め前・斜め後ろ）
殻は濃い藍で、縁（面の向きが変わる所）は明るい青灰の線。鞘翅の真ん中に合わせ目の暗い線、左右に淡い黄の稲妻の模様（折れ線。左右で鏡）。
腹と脚は黒い藍、爪は骨の白、目は琥珀。光る所は二本の角の向き合う内側の縁だけ（上の角の下の面・下の角の上の面の、真ん中の帯）。
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402
import skinkit as S  # noqa: E402
SK = None


def prepare(parts):
    global SK
    SK = S.Skin(parts)

ROOT = Path(__file__).resolve().parents[3]
PICK = 1

_C = {'bn': [(196, 190, 176), (222, 218, 206), (240, 238, 230), (250, 249, 244)],
      'ey': [(200, 130, 30), (240, 176, 60)]}

PALETTES = {
    1: dict(_C, name='1 濃い藍に紫の照り・淡い黄の稲妻・雷晶',
            sh=[(16, 20, 48), (24, 30, 68), (36, 44, 92), (52, 62, 122), (78, 86, 156)], sheen=(120, 104, 190), rim=(120, 136, 170), bolt=(236, 226, 140),
            ul=[(10, 12, 26), (16, 18, 38), (24, 28, 52), (34, 38, 68), (48, 54, 88)],
            cr=[(150, 140, 90), (200, 190, 120), (236, 228, 160), (252, 248, 210)],
            glow=[(255, 240, 120), (255, 255, 220)]),
}


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'sh'
        nm = p.name
        glow = np.zeros(k, bool)
        ramp = pal[mat]
        if mat == 'ey':
            col = np.array(ramp)[np.where(n[1] > 0.2, 1, 0) * np.ones(k, int)]
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        lv = SK.level(p, X, fi, len(ramp), bias=0.1, ao_w=1.0)
        col = np.array(ramp)[S.q(lv, len(ramp))]
        nrm = SK.normal(p, X, fi)
        if mat == 'cr':  # 雷晶: 面ごとに明暗をはっきり、縁は白
            col[d < 0.14] = np.array(ramp[3])
        if mat == 'sh':
            col[(nrm[:, 1] > 0.66) & (nrm[:, 1] < 0.74)] = np.array(pal['sheen'])  # 照りの帯（肩に紫）
            col[d < 0.13] = np.array(pal['rim'])
            if nm == 'elytra':
                col[np.abs(X[:, 0]) < 0.35] = np.array(ramp[0])
                for xo in (1.8, 4.4):  # 縦の溝（左右 2 本ずつ）
                    col[(np.abs(np.abs(X[:, 0]) - xo) < 0.2) & (X[:, 1] > 8.0)] = np.array(ramp[0])
                ax = np.abs(X[:, 0])
                zig = ax - (2.9 + 1.0 * np.abs(((X[:, 2] + 6.0) % 3.4) - 1.7))
                col[(np.abs(zig) < 0.32) & (X[:, 1] > 9.0)] = np.array(pal['bolt'])
            if nm in ('horn_up', 'horn_lo') or nm.startswith('fork'):
                face = (n[1] < -0.2) if nm == 'horn_up' else (n[1] > 0.2)
                if face:
                    band = (np.abs(X[:, 0]) < 0.5) & (X[:, 2] < -12.0) if not nm.startswith('fork') else np.ones(k, bool)
                    col[band] = np.array(pal['glow'][0])
                    col[band & (np.abs(X[:, 0]) < 0.2)] = np.array(pal['glow'][1])
                    glow |= band
        if mat == 'ul' and (nm.startswith('tibia') or nm.startswith('coxa')):
            col[d < 0.13] = np.array(ramp[4])
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import hbtl_gen as G
    tiles = []
    F = G.build()
    prepare(F)
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, (512, 512))
        row = [K.render(F, yaw, pit, (300, 260), 9.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((-35, 20), (150, 25))]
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/horn_beetle_mesh_pal_1204.png'))
