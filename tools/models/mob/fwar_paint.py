# -*- coding: utf-8 -*-
"""砦の将のメッシュの絵（12/04 夜）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/fwar_paint.py pal [<出力.png>]     # 配色 3 案の一覧
骨: 古い鯨骨。成長の筋と割れ目、下ほど土で汚れる。皮: 鎧の下の黒い皮、横の皺。革: 縫い目の点線。
赤い布: 縦の襞と裂けた暗い裾。鉄: 錆の斑と擦れて明るい縁。光る所は頭骨の眼窩の奥と頭頂の噴気孔の割れ目だけ（今の白い光）。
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
PICK = 1  # 今の色（革の茶・骨・赤い布）に近い

PALETTES = {
    1: {'name': '1 黄ばんだ鯨骨・黒い皮・血の赤の布',
        'bn': [(92, 80, 64), (138, 124, 100), (178, 164, 136), (208, 196, 168), (230, 222, 198)],
        'hd': [(34, 28, 30), (54, 46, 46), (78, 68, 66), (104, 92, 88)],
        'lt': [(48, 30, 20), (74, 48, 32), (102, 70, 46), (128, 94, 64)],
        'rd': [(70, 18, 20), (110, 30, 30), (146, 46, 40), (176, 70, 56)],
        'ir': [(34, 32, 34), (58, 56, 58), (88, 84, 84), (122, 116, 112)],
        'ru': [(96, 46, 24), (132, 68, 34)],
        'sk': [(8, 6, 8), (18, 14, 16)],
        'gl': [(200, 220, 255), (230, 240, 255), (250, 252, 255)]},
    2: {'name': '2 灰白の鯨骨・苔の緑の皮・藍の布',
        'bn': [(84, 86, 84), (128, 132, 126), (170, 174, 166), (204, 206, 198), (228, 230, 222)],
        'hd': [(20, 26, 20), (32, 42, 32), (48, 60, 46), (66, 80, 62)],
        'lt': [(40, 32, 26), (62, 50, 40), (86, 70, 56), (110, 92, 74)],
        'rd': [(24, 30, 70), (36, 46, 100), (54, 66, 130), (80, 92, 156)],
        'ir': [(36, 34, 30), (60, 56, 50), (90, 84, 76), (124, 116, 104)],
        'ru': [(90, 52, 28), (124, 76, 40)],
        'sk': [(6, 8, 6), (14, 18, 14)],
        'gl': [(180, 255, 200), (220, 255, 230), (245, 255, 248)]},
    3: {'name': '3 焦げた骨・赤茶の皮・黄土の布',
        'bn': [(70, 58, 50), (108, 92, 78), (146, 128, 108), (180, 162, 138), (206, 190, 166)],
        'hd': [(40, 20, 16), (62, 32, 24), (86, 46, 34), (110, 64, 46)],
        'lt': [(30, 24, 20), (50, 40, 32), (72, 58, 46), (96, 78, 62)],
        'rd': [(110, 80, 30), (150, 112, 44), (186, 146, 64), (214, 180, 96)],
        'ir': [(30, 30, 34), (52, 52, 58), (80, 80, 86), (112, 112, 118)],
        'ru': [(80, 40, 20), (116, 62, 30)],
        'sk': [(8, 4, 4), (18, 10, 8)],
        'gl': [(255, 150, 60), (255, 200, 120), (255, 240, 200)]},
}


def _lv(n, steps, bias=0.0):
    lum = 0.40 + 0.52 * max(0.0, float(np.dot(n, L))) + 0.10 * float(n[1]) + bias
    return int(np.clip(round(lum * (steps - 1)), 0, steps - 1))


def painter_for(pal):
    import fwar_gen as G

    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'hd'
        ramp = pal[mat]
        glow = np.zeros(k, bool)
        if mat == 'gl':
            col = np.array(ramp)[np.where(d < 0.4, 1, 2)]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        lv = np.full(k, _lv(n, len(ramp), {'hd': -0.02, 'bn': 0.02}.get(mat, 0.0)))
        wide = d.max() > 1.1 if np.isfinite(d).any() else False
        if wide:
            lv = np.where(d < 0.5, lv - 1, lv)
        if mat == 'bn':
            grow = np.abs(((X[:, 0] * 0.35 + X[:, 1] * 0.8 + X[:, 2] * 0.3) % 3.4) - 1.7) < 0.16  # 成長の筋
            lv = np.where(grow & wide, lv - 1, lv)
            lv = np.where((d < 0.9) & wide, lv - 1, lv)  # 板の縁は 1 段暗い（厚みの影）
            lv = np.where(X[:, 1] < 9.0, lv - 1, lv)  # 足もとは土で汚れる
        if mat == 'hd':
            wr = np.abs((X[:, 1] * 1.4 + np.sin(X[:, 0] * 0.6) * 0.8) % 2.2 - 1.1) < 0.18  # 横の皺
            lv = np.where(wr, lv - 1, lv)
        if p.name == 'trunk':  # 皮に縫い付けた革の当て布 2 枚（縁は縫い目の点）
            for cx, cy, cz, hw, hh in ((-7.5, 38.0, -1, 3.2, 2.6), (8.0, 33.0, 1, 2.6, 3.0)):
                inside = (np.abs(X[:, 0] - cx) < hw) & (np.abs(X[:, 1] - cy) < hh) & ((X[:, 2] * cz) <= 0.5 * abs(cz) + 4.0)
                edge = inside & ((np.abs(np.abs(X[:, 0] - cx) - hw) < 0.45) | (np.abs(np.abs(X[:, 1] - cy) - hh) < 0.45))
                lv = np.where(inside, -10, lv)
                lv = np.where(edge, -20, lv)
        if mat == 'lt':
            st = (np.abs((X[:, 0] + X[:, 2]) % 1.6 - 0.8) < 0.22) & (d > 0.35)
            lv = np.where(st, lv + 1, lv)
        if mat == 'rd':
            fold = np.abs(((X[:, 0] * 1.1 + X[:, 2] * 0.4) % 2.6) - 1.3) < 0.35  # 縦の襞
            lv = np.where(fold, lv - 1, lv)
            V0, V1 = p.V.max(0)[1], p.V.min(0)[1]
            hem = X[:, 1] < V1 + (V0 - V1) * 0.18  # 裂けた裾は暗い
            lv = np.where(hem, lv - 1, lv)
        if mat == 'ir':
            lv = np.where(d < 0.5, lv + 1, lv)  # 擦れた縁
        patch, pedge = lv <= -10, lv <= -20
        lv = np.where(patch, _lv(n, 4, 0.0), lv)
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        if patch.any():
            col[patch] = np.array(pal['lt'])[np.clip(lv[patch], 0, 3)]
            st = pedge & ((np.floor((X[:, 0] + X[:, 1]) * 1.4) % 2) == 0)
            col[st] = pal['lt'][3]
        if mat == 'hd':  # war paint: three red claw stripes on the shoulders and upper arms (front and back alike)
            ax0 = np.abs(X[:, 0])
            u = X[:, 1] - ax0 * 0.55
            claw = (np.abs((u % 2.4) - 1.2) < 0.55) & ((u % 9.0) < 7.2) & (X[:, 1] > 26.0) & (X[:, 1] < 50.0) & (ax0 > 2.5) & (ax0 < 15.0)
            col[claw] = np.array(pal['rd'])[np.clip(lv[claw], 1, 3)]
            belly = (n[1] < -0.35)
            col[belly] = np.array(ramp)[np.clip(lv[belly] + 1, 0, 3)]
        if mat == 'ir':
            rust = (np.sin(X[:, 0] * 1.7 + X[:, 1] * 0.9) + np.sin(X[:, 2] * 1.3 - X[:, 1] * 1.1)) > 1.3
            col[rust] = np.array(pal['ru'])[np.clip(lv[rust] - 1, 0, 1)]
        if p.name in ('skull', 'occ'):  # 頭骨の正中の縫合線が白く光る（噴気孔から吻へ）、吻の先は赤い帯
            ax = G.PIV['head'] + np.array([0, -4.0, -9.0])
            zz = X[:, 2] - ax[2]
            mid = ax[0] + np.clip(-zz, 0, None) * 0.25
            seam = (np.abs(X[:, 0] - mid - np.sin(zz * 1.3) * 0.35) < 0.65) & (n[1] > 0.25) & (zz < 6.0) & (zz > -12.0)
            col[seam] = pal['gl'][0]
            glow = glow | seam
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(F, out):
    tiles = []
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, (1024, 1024))
        row = [K.render(F, yaw, pit, (360, 400), 4.2, (0, 30, 0), atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255))
               for yaw, pit in ((-35, 10), (150, 15))]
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
    import fwar_gen as G
    if sys.argv[1] == 'pal':
        pal_sheet(G.build(), sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/fort_warlord_mesh_pal_1204.png'))
