# -*- coding: utf-8 -*-
"""晶洞の傀儡のメッシュの絵（12/04 夜）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/ggol_paint.py pal [<出力.png>]     # 配色 3 案の一覧
岩: 暗い粘板岩、横の地層の筋、面の縁が明るい。割れ目の奥は黒紫。雷晶: 水色、縁が白く、芯が光る。
岩の上を走る細い晶の脈（稲妻の折れ線）も光る。光は水色 1 色。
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
    1: {'name': '1 暗い粘板岩・水色の雷晶（今の色）',
        'rk': [(38, 40, 52), (62, 66, 82), (92, 98, 118), (132, 138, 158)],
        'cv': [(16, 10, 26), (30, 20, 44)],
        'cy': [(60, 150, 190), (110, 210, 236), (190, 244, 255)],
        'gl': [(130, 230, 255), (200, 248, 255), (240, 254, 255)]},
    2: {'name': '2 砂色の岩・紫水晶',
        'rk': [(70, 60, 50), (100, 88, 72), (134, 120, 98), (166, 152, 126)],
        'cv': [(30, 16, 36), (50, 26, 60)],
        'cy': [(110, 60, 170), (160, 100, 220), (214, 170, 250)],
        'gl': [(200, 140, 255), (226, 190, 255), (248, 236, 255)]},
    3: {'name': '3 黒曜の岩・黄の雷晶',
        'rk': [(18, 18, 22), (32, 32, 38), (50, 50, 58), (74, 74, 84)],
        'cv': [(30, 20, 8), (50, 34, 14)],
        'cy': [(180, 150, 40), (230, 206, 80), (255, 240, 160)],
        'gl': [(255, 230, 110), (255, 244, 180), (255, 252, 232)]},
}


def _lv(n, steps, bias=0.0):
    lum = 0.40 + 0.52 * max(0.0, float(np.dot(n, L))) + 0.10 * float(n[1]) + bias
    return int(np.clip(round(lum * (steps - 1)), 0, steps - 1))


def painter_for(pal):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'rk'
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
        if mat == 'rk':
            strata = (X[:, 1] + 0.4 * np.sin(X[:, 0] * 0.3 + X[:, 2] * 0.2)) % 4.2 < 0.4
            lv = np.where(strata, lv - 1, lv)
            if dm > 1.0:
                lv = np.where(d < 0.35, lv + 1, lv)
            lv = np.where(X[:, 1] < 14.0, lv - 1, lv)  # 12/05: 脚と拳は 1 段暗い（上の殻と分ける）
            col = np.array(ramp)[np.clip(lv, 0, 3)]
            if p.name.startswith('half'):  # 12/05: 半殻の割れた内側は晶洞の断面（晶の歯の並び）。外側だけが岩
                sx = 1.0 if p.V[:, 0].mean() > 0 else -1.0
                inner = (n[0] * sx < -0.35) & (np.abs(X[:, 0]) < 7.5)
                cyr = np.array(pal['cy'])
                teeth = ((X[:, 1] * 1.3 + X[:, 2] * 0.7) % 2.2) < 0.9
                col[inner] = cyr[np.where(teeth[inner], 2, 0)]
                rim = inner & (np.abs(X[:, 0]) > 5.6)
                col[rim] = pal['rk'][3]  # 割れ口の白い縁
            # 晶の脈: 稲妻の折れ線（x と y の三角波の交わり）
            zig = np.abs(((X[:, 1] * 0.5) % 2.0) - 1.0) * 3.0
            vein = (np.abs(((X[:, 0] + X[:, 2] * 0.6) % 15.0) - (2.0 + zig)) < 0.32) & (n[1] < 0.6) & (p.name.startswith('back') or p.name.startswith('half'))
            col[vein] = g[0]
            glow = glow | vein
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        if mat == 'cy':
            col = np.array(ramp)[np.clip(lv - 1, 0, 2)]
            if dm > 0.5:
                col[d < 0.3] = ramp[2]
                core = fin & (d > dm * 0.55)
                col[core] = g[0]
                glow = glow | core
            else:
                col[:] = g[0]
                glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(F, out):
    tiles = []
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, (1024, 1024))
        row = [K.render(F, yaw, pit, (360, 400), 5.0, (0, 26, 0), atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255))
               for yaw, pit in ((-30, 10), (150, 18))]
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
    import ggol_gen as G
    if sys.argv[1] == 'pal':
        pal_sheet(G.build(), sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/geode_golem_mesh_pal_1204.png'))
