# -*- coding: utf-8 -*-
"""塩の王のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/ksm_paint.py pal [<出力.png>]     # 配色 3 案の一覧
光源は左上・前（全部位で同じ）。塩は 5 段（影の側を青紫へ）、層の線（横、4.2 単位ごと、ゆるく傾ける）と金の縫い目。
晶は 4 段の青緑で、芯に光る縦の筋（発光）。折れた晶の根元の上端は白い折れ口。光る所は目・胸と手の宝石・晶の芯の筋だけ。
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

PALETTES = {
    1: {'name': '1 白塩・青緑の晶・金',
        'sa': [(96, 92, 120), (146, 144, 166), (192, 192, 204), (224, 224, 228), (244, 242, 236)],
        'sa2': [(70, 66, 92), (110, 106, 130), (150, 148, 166), (184, 182, 194)],
        'cr': [(18, 70, 84), (30, 116, 124), (62, 170, 166), (130, 220, 206)],
        'au': [(110, 70, 24), (170, 120, 40), (222, 176, 72)],
        'sk': [(16, 18, 34), (32, 34, 56)],
        'gl': [(70, 210, 200), (150, 250, 236), (230, 255, 250)]},
    2: {'name': '2 灰塩・藍の晶・銀',
        'sa': [(76, 74, 88), (118, 116, 128), (160, 158, 166), (196, 194, 198), (222, 220, 220)],
        'sa2': [(56, 54, 68), (90, 88, 100), (126, 124, 134), (160, 158, 166)],
        'cr': [(24, 34, 90), (40, 64, 140), (70, 110, 190), (140, 170, 230)],
        'au': [(90, 94, 104), (146, 150, 160), (204, 208, 216)],
        'sk': [(12, 12, 24), (26, 26, 44)],
        'gl': [(90, 140, 255), (160, 200, 255), (230, 240, 255)]},
    3: {'name': '3 桃塩・緑青の晶・銅',
        'sa': [(110, 80, 96), (160, 124, 134), (204, 172, 172), (232, 208, 200), (246, 232, 222)],
        'sa2': [(80, 58, 74), (122, 92, 104), (164, 132, 138), (198, 170, 170)],
        'cr': [(24, 76, 60), (40, 120, 92), (76, 170, 130), (150, 220, 180)],
        'au': [(100, 50, 30), (156, 86, 48), (206, 132, 80)],
        'sk': [(24, 14, 22), (44, 26, 38)],
        'gl': [(90, 230, 170), (170, 255, 210), (235, 255, 240)]},
}


def _lv(n, steps, bias=0.0):
    lum = 0.40 + 0.52 * max(0.0, float(np.dot(n, L))) + 0.10 * float(n[1]) + bias
    return int(np.clip(round(lum * (steps - 1)), 0, steps - 1))


def painter_for(pal):
    cache = {}

    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'sa'
        ramp = pal[mat]
        glow = np.zeros(k, bool)
        if mat == 'gl':
            lv = np.where(d < 0.45, 1, 2) if p.name in ('eyeL', 'eyeR') else np.where(d < 0.45, 0, 1)
            col = np.array(ramp)[lv]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        bias = -0.05 if mat == 'sa2' else 0.0
        if p.bone in ('leg_l', 'leg_r', 'body'):
            bias -= 0.10
        lv = np.full(k, _lv(n, len(ramp), bias))
        wide = d.max() > 1.1 if np.isfinite(d).any() else False
        if wide:
            lv = np.where(d < 0.5, lv - 1, lv)
        if mat in ('sa', 'sa2'):
            # 塩の層の線: 横の線を 4.2 単位ごと、x で少し傾ける（直線の段にしない）
            # 線は裾（y < 9）と肩の塊だけに集める（全体に均等に引くと縞になる）
            yy = X[:, 1] + 0.18 * X[:, 0] + 0.6 * np.sin(X[:, 2] * 0.5)
            where = (X[:, 1] < 9.0) | p.name.startswith(('shoulder', 'shawl', 'robe'))
            lv = np.where(where & ((yy % 3.0) < 0.4), lv - 1, lv)
            if p.name == 'robe_f0':  # v3: 雫は下へ向けて暗く（白い面を上の肩掛けに集める）
                lv = lv - (X[:, 1] < 15.0) - (X[:, 1] < 9.0)
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        if mat == 'cr':
            # 晶の芯の光る筋: 晶の軸（最初と最後の点の線）に近い前後の面の細い縦の帯
            if p.name not in cache:
                a, b = p.V[0], p.V[-1]
                cache[p.name] = (a, b)
            a, b = cache[p.name]
            e = b - a
            t = np.clip(((X - a) @ e) / max(e @ e, 1e-9), 0, 1)
            q = a + np.outer(t, e)
            r = np.linalg.norm(X - q, axis=1)
            core = (r < np.percentile(r, 30)) & (t > 0.12) & (t < 0.8)
            if p.name.startswith(('crn', 'shc', 'hemc', 'bkc')) and len(X) > 20:
                col[core] = pal['gl'][0]
                glow |= core
        if mat == 'cr' and p.name == 'crn2':
            col[X[:, 1] > p.V[:, 1].max() - 0.7] = pal['sa'][4]  # 折れ口
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(F, out):
    tiles = []
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, (1024, 1024))
        row = [K.render(F, yaw, pit, (360, 440), 6.0, (0, 30, 0), atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255))
               for yaw, pit in ((-28, 8), (152, 8))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (730 * 3, 470), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 18)
    for i, (nm, row) in enumerate(tiles):
        d.text((i * 730 + 6, 4), nm, fill=(230, 230, 230), font=font)
        for j, im in enumerate(row):
            sheet.paste(im, (i * 730 + j * 360, 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    import ksm_gen as G
    if sys.argv[1] == 'pal':
        pal_sheet(G.build('C'), sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/king_salt_mesh_pal_1204.png'))
