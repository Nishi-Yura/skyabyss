# -*- coding: utf-8 -*-
"""鼓動まねの主のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/lstorm_paint.py pal [<出力.png>]     # 配色 3 案の一覧
袋: 薄い膜の肌に暗い血管の網（枝分かれの線）、下ほど暗い。心臓: 斜めの筋の束。血管の脚: 上の稜に沿って脈の光が点々と走る。
光る所は心臓の割れ目・芽の割れ目・脚の脈の筋だけ（発光マスク）。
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
    1: {'name': '1 痣の紫の袋・紺の血管・白い雷の光',
        'sk': [(40, 26, 48), (66, 44, 74), (96, 66, 102), (128, 92, 128), (156, 120, 150)],
        'ht': [(64, 12, 28), (104, 22, 40), (146, 40, 56), (184, 70, 78)],
        'mb': [(70, 40, 66), (106, 66, 96), (144, 100, 128), (178, 138, 160)],
        'vn': [(18, 20, 44), (30, 36, 70), (46, 56, 100), (68, 82, 132)],
        'pl': [(30, 30, 40), (50, 50, 64), (74, 74, 90), (100, 100, 118)],
        'dk': [(10, 8, 16), (22, 14, 28)],
        'gl': [(120, 200, 255), (190, 235, 255), (240, 252, 255)]},
    2: {'name': '2 赤黒の袋・黒い血管・金の光',
        'sk': [(46, 12, 16), (76, 22, 26), (110, 36, 38), (144, 56, 52), (172, 80, 70)],
        'ht': [(90, 14, 20), (136, 26, 30), (178, 46, 44), (214, 84, 70)],
        'mb': [(90, 46, 40), (128, 72, 60), (164, 104, 84), (196, 138, 110)],
        'vn': [(16, 12, 14), (30, 22, 24), (46, 36, 38), (66, 54, 54)],
        'pl': [(30, 26, 26), (50, 44, 42), (74, 66, 62), (100, 90, 84)],
        'dk': [(8, 4, 6), (20, 10, 12)],
        'gl': [(240, 170, 40), (255, 215, 100), (255, 245, 190)]},
    3: {'name': '3 灰青の袋・紅の心臓・青白の光',
        'sk': [(40, 48, 60), (64, 74, 88), (92, 104, 118), (124, 136, 148), (156, 166, 176)],
        'ht': [(90, 12, 26), (136, 24, 40), (178, 44, 58), (214, 82, 88)],
        'mb': [(70, 78, 92), (100, 110, 124), (134, 144, 156), (168, 176, 186)],
        'vn': [(60, 16, 30), (92, 28, 44), (126, 44, 60), (160, 66, 80)],
        'pl': [(36, 40, 50), (56, 62, 74), (80, 88, 100), (108, 116, 128)],
        'dk': [(8, 10, 14), (18, 22, 30)],
        'gl': [(150, 220, 255), (205, 240, 255), (245, 252, 255)]},
}


def _lv(n, steps, bias=0.0):
    lum = 0.40 + 0.52 * max(0.0, float(np.dot(n, L))) + 0.10 * float(n[1]) + bias
    return int(np.clip(round(lum * (steps - 1)), 0, steps - 1))


def painter_for(pal):
    ext = {}

    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'sk'
        ramp = pal[mat]
        glow = np.zeros(k, bool)
        if mat == 'gl':
            lv = np.where(d < 0.4, 1, 2)
            col = np.array(ramp)[lv]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        bias = {'vn': -0.02, 'mb': 0.0}.get(mat, 0.0)
        lv = np.full(k, _lv(n, len(ramp), bias))
        wide = d.max() > 1.1 if np.isfinite(d).any() else False
        if wide:
            lv = np.where(d < 0.5, lv - 1, lv)
        if p.name not in ext:
            ext[p.name] = (p.V.min(0), p.V.max(0))
        lo, hi = ext[p.name]
        if mat == 'sk':
            # 膜の下の血管の網: 2 方向のうねる線
            a = np.sin(X[:, 0] * 0.55 + np.sin(X[:, 1] * 0.4) * 2.2) + np.sin(X[:, 2] * 0.5 + X[:, 1] * 0.2)
            b = np.sin(X[:, 1] * 0.7 + np.sin(X[:, 0] * 0.3 + X[:, 2] * 0.3) * 1.8)
            net = (np.abs(a) < 0.11) | (np.abs(b) < 0.07)
            lv = np.where(net, lv - 2, lv)
            lv = np.where(X[:, 1] < lo[1] + (hi[1] - lo[1]) * 0.28, lv - 1, lv)  # 下は暗い
        if mat == 'ht':
            lv = np.where(((X[:, 0] * 0.8 + X[:, 1]) % 1.5) < 0.35, lv - 1, lv)  # 筋の束
        if mat == 'mb':
            lv = np.where(((X[:, 0] + X[:, 2]) % 1.8) < 0.3, lv - 1, lv)
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        if mat == 'vn' and ('_a' in p.name or '_b' in p.name):
            # 脈の光: 上の稜に沿った点線（根元から先へ）
            ridge = n[1] > 0.7
            dash = ((np.abs(X[:, 0]) * 0.8 + np.abs(X[:, 2]) * 0.4) % 4.6) < 1.1
            g = ridge & dash
            col[g] = pal['gl'][0]
            glow = g
        if mat == 'sk':  # 血管の網は紺の筋で描く（明暗の段だけだとゲームで消える）、交わる所は雷の光の点
            col[net] = pal['vn'][1]
            node = (np.abs(a) < 0.16) & (np.abs(b) < 0.12) & (n[1] > -0.3)
            col[node] = pal['gl'][0]
            glow = glow | node
        if p.name == 'throat':
            col[:] = pal['dk'][0]
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(F, out):
    tiles = []
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, (1024, 1024))
        row = [K.render(F, yaw, pit, (360, 400), 4.8, (0, 22, 0), atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255))
               for yaw, pit in ((-30, 14), (150, 14))]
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
    import lstorm_gen as G
    if sys.argv[1] == 'pal':
        pal_sheet(G.build(), sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/lord_storm_mesh_pal_1204.png'))
