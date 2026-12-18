# -*- coding: utf-8 -*-
"""灯り喰いの主のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/lash_paint.py pal [<出力.png>]     # 配色 3 案の一覧
傘: 煤の黒に、上は灰の積もり（明るい斑の帯）、裏は放射の襞の線。縁は焦げて 1 段明るい。胴: 煤の毛羽（短い縦の線）。
光る所は喰われた灯の火と口の奥の灯だけ（発光マスク）。
"""
from __future__ import annotations

import math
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
    1: {'name': '1 煤の黒・灰の糸・琥珀の灯',
        'sb': [(16, 14, 16), (30, 26, 28), (48, 42, 42), (70, 62, 58), (96, 86, 78)],
        'as': [(104, 98, 92), (140, 134, 126), (176, 170, 160)],
        'sk': [(6, 4, 6), (14, 10, 12)],
        'th': [(110, 106, 100), (150, 146, 138), (190, 186, 176)],
        'ir': [(40, 30, 22), (66, 50, 34), (96, 74, 48), (130, 102, 66)],
        'gl': [(240, 150, 50), (255, 200, 110), (255, 240, 190)]},
    2: {'name': '2 墨の紺黒・白い糸・青白い灯',
        'sb': [(12, 14, 22), (24, 28, 40), (40, 46, 62), (60, 68, 88), (84, 94, 116)],
        'as': [(110, 116, 128), (148, 154, 166), (186, 192, 202)],
        'sk': [(4, 4, 8), (10, 12, 18)],
        'th': [(150, 156, 166), (196, 200, 208), (232, 234, 238)],
        'ir': [(36, 34, 38), (58, 56, 60), (86, 84, 88), (118, 116, 120)],
        'gl': [(120, 200, 255), (180, 230, 255), (235, 250, 255)]},
    3: {'name': '3 焦げ茶の傘・骨色の糸・黄緑の灯',
        'sb': [(24, 16, 12), (42, 28, 20), (64, 44, 30), (90, 64, 44), (118, 88, 62)],
        'as': [(120, 108, 90), (160, 146, 122), (196, 184, 158)],
        'sk': [(8, 4, 2), (18, 10, 6)],
        'th': [(160, 150, 126), (196, 186, 160), (226, 218, 194)],
        'ir': [(34, 34, 28), (56, 56, 46), (82, 82, 66), (112, 112, 90)],
        'gl': [(190, 230, 70), (226, 250, 130), (248, 255, 210)]},
}


def _lv(n, steps, bias=0.0):
    lum = 0.40 + 0.52 * max(0.0, float(np.dot(n, L))) + 0.10 * float(n[1]) + bias
    return int(np.clip(round(lum * (steps - 1)), 0, steps - 1))


def painter_for(pal):
    ext = {}

    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'sb'
        ramp = pal[mat]
        glow = np.zeros(k, bool)
        if mat == 'gl':
            lv = np.where(d < 0.4, 1, 2)
            if p.name.endswith('_fl'):  # 吊った灯の火は琥珀に濃く（芯だけ明るい）。白っぽいと電球に見える
                lv = np.where(d < 0.45, 0, 1)
            col = np.array(ramp)[lv]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        lv = np.full(k, _lv(n, len(ramp), -0.06 if mat == 'sb' else 0.0))
        wide = d.max() > 1.1 if np.isfinite(d).any() else False
        if wide:
            lv = np.where(d < 0.5, lv - 1, lv)
        if p.name not in ext:
            ext[p.name] = (p.V.min(0), p.V.max(0))
        lo, hi = ext[p.name]
        col = None
        if mat == 'sb':
            ang = np.arctan2(X[:, 0], X[:, 2] - 0.8)
            if p.name == 'bell':
                under = n[1] < -0.2
                gill = (np.abs(np.sin(ang * 14.0)) < 0.18) & under
                lv = np.where(gill, lv - 1, lv)
                rimz = (X[:, 1] < lo[1] + 2.2) & ~under
                lv = np.where(rimz, lv + 1, lv)  # 焦げた縁
            else:
                fuzz = ((X[:, 1] * 1.3 + np.sin(ang * 9.0) * 0.6) % 1.7) < 0.28  # 煤の毛羽
                lv = np.where(fuzz, lv - 1, lv)
            col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
            if p.name == 'bell':
                # 上に積もった灰: 上向きの面の、波打つ帯
                top = (n[1] > 0.45) & (X[:, 1] > 40.5 + 1.2 * np.sin(ang * 5.0) + 0.8 * np.sin(ang * 11.0 + 1.0))  # 頂にだけ積もった灰（縁は波打つ）
                al = np.clip(lv - 2, 0, 2)
                col[top] = np.array(pal['as'])[al[top]]
        if col is None:
            col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        if p.name == 'gut':  # 腹の中で透ける喰った灯 5 つ（丸い光と暗い縁）
            c0 = p.V.mean(0)
            for dv in ((0.55, -0.1, -0.83), (-0.62, 0.15, -0.77), (0.1, -0.55, -0.83), (0.85, -0.3, 0.4), (-0.8, -0.4, 0.45)):
                dv = np.array(dv) / np.linalg.norm(dv)
                dd = (X - c0) / (np.linalg.norm(X - c0, axis=1, keepdims=True) + 1e-9)
                cosv = dd @ dv
                core = cosv > 0.985
                rim_ = (cosv > 0.965) & ~core
                col[rim_] = pal['sk'][0]
                col[core] = pal['gl'][0]
                glow = glow | core
        if p.name == 'bell':  # 焼け穴 4 つ（暗い穴と光る縁）
            for (ax, ay) in ((0.6, 38.0), (2.4, 41.5), (3.9, 35.5), (5.2, 40.0)):
                pa = np.array([math.sin(ax) * 1.0, 0, -math.cos(ax)])
                hor = X[:, [0, 2]] - np.array([0, 0.8])
                hn = hor / (np.linalg.norm(hor, axis=1, keepdims=True) + 1e-9)
                close = (hn @ pa[[0, 2]] > 0.985) & (np.abs(X[:, 1] - ay) < 1.6)
                edge = (hn @ pa[[0, 2]] > 0.975) & (np.abs(X[:, 1] - ay) < 2.3) & ~close
                col[edge] = pal['gl'][0]
                col[close] = pal['sk'][0]
                glow = glow | edge
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(F, out):
    tiles = []
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, (1024, 1024))
        row = [K.render(F, yaw, pit, (360, 440), 4.6, (0, 30, 0), atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255))
               for yaw, pit in ((-30, 8), (150, 10))]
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
    import lash_gen as G
    if sys.argv[1] == 'pal':
        pal_sheet(G.build(), sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/lord_ash_mesh_pal_1204.png'))
