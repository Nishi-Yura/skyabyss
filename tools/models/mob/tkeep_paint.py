# -*- coding: utf-8 -*-
"""神殿の守り手のメッシュの絵（12/04 夜）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/tkeep_paint.py pal [<出力.png>]     # 配色 3 案の一覧
衣: 水に朽ちた長衣。縦の襞と、裾ほど暗い藻の染み。珊瑚: 先ほど明るく、小さな穴の点。殻: 放射の肋と同心の成長の筋。
金: 擦れて明るい縁と黒ずんだ溝。肌: 溺れた青白い肌、触手の裏は吸盤の点。光は一つ目と壁龕の肋の谷の筋だけ（今の白い光）。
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
    1: {'name': '1 深い青緑の衣・赤い珊瑚・象牙の殻',
        'cl': [(20, 40, 46), (30, 58, 64), (44, 80, 86), (62, 104, 110), (86, 130, 132)],
        'co': [(110, 30, 30), (150, 48, 42), (190, 76, 60), (222, 116, 90)],
        'sh': [(120, 108, 92), (168, 156, 136), (206, 196, 176), (232, 224, 206)],
        'au': [(96, 70, 26), (146, 110, 44), (190, 150, 64), (226, 192, 104)],
        'bn': [(120, 112, 100), (164, 156, 140), (204, 196, 180)],
        'sk2': [(58, 72, 80), (84, 100, 106), (114, 130, 134), (146, 160, 160)],
        'sk': [(6, 10, 12), (14, 22, 26)],
        'fl': [(110, 44, 60), (150, 70, 84), (190, 104, 112)],
        'gl': [(200, 240, 255), (232, 250, 255), (250, 255, 255)]},
    2: {'name': '2 黒紫の衣・橙の珊瑚・灰白の殻',
        'cl': [(28, 20, 36), (42, 30, 54), (60, 44, 76), (82, 62, 100), (108, 86, 124)],
        'co': [(140, 60, 20), (190, 92, 34), (226, 130, 56), (246, 172, 96)],
        'sh': [(110, 110, 112), (156, 156, 158), (198, 198, 198), (226, 226, 224)],
        'au': [(80, 72, 50), (124, 112, 78), (166, 152, 108), (204, 190, 144)],
        'bn': [(110, 104, 96), (154, 148, 138), (196, 190, 178)],
        'sk2': [(70, 66, 80), (98, 94, 108), (128, 124, 138), (160, 156, 168)],
        'sk': [(8, 6, 10), (18, 14, 22)],
        'fl': [(110, 44, 60), (150, 70, 84), (190, 104, 112)],
        'gl': [(255, 200, 120), (255, 226, 170), (255, 246, 220)]},
    3: {'name': '3 藍の衣・白い珊瑚・金の殻',
        'cl': [(16, 24, 56), (24, 38, 80), (36, 54, 106), (52, 74, 130), (74, 98, 152)],
        'co': [(170, 170, 176), (204, 204, 208), (228, 228, 230), (246, 246, 246)],
        'sh': [(120, 92, 36), (170, 132, 54), (210, 172, 80), (236, 206, 120)],
        'au': [(96, 70, 26), (146, 110, 44), (190, 150, 64), (226, 192, 104)],
        'bn': [(120, 112, 100), (164, 156, 140), (204, 196, 180)],
        'sk2': [(60, 70, 90), (86, 96, 116), (116, 126, 144), (148, 156, 172)],
        'sk': [(6, 8, 14), (14, 18, 30)],
        'fl': [(110, 44, 60), (150, 70, 84), (190, 104, 112)],
        'gl': [(140, 220, 255), (190, 236, 255), (236, 250, 255)]},
}


def _lv(n, steps, bias=0.0):
    lum = 0.40 + 0.52 * max(0.0, float(np.dot(n, L))) + 0.10 * float(n[1]) + bias
    return int(np.clip(round(lum * (steps - 1)), 0, steps - 1))


def painter_for(pal):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'cl'
        ramp = pal[mat]
        glow = np.zeros(k, bool)
        if mat == 'gl':
            col = np.array(ramp)[np.where(d < 0.4, 1, 2)]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        lv = np.full(k, _lv(n, len(ramp), {'cl': -0.02}.get(mat, 0.0)))
        wide = d.max() > 1.1 if np.isfinite(d).any() else False
        if wide:
            lv = np.where(d < 0.5, lv - 1, lv)
        if mat == 'cl':
            ang = np.arctan2(X[:, 0], -X[:, 2])
            fold = np.abs(((ang * 7.0 + X[:, 1] * 0.08) % 2.0) - 1.0) < 0.16  # 縦の襞
            lv = np.where(fold, lv - 1, lv)
            weed = (X[:, 1] < 9.0 + 2.0 * np.sin(ang * 5.0)) & (p.name == 'robe')  # 裾の藻の染み
            lv = np.where(weed, lv - 1, lv)
        if mat == 'co':
            tipv = p.V[-1]
            hi = np.linalg.norm(X - tipv, axis=1) < 1.6
            lv = np.where(hi, lv + 1, lv)
            pore = (np.abs((X[:, 0] * 1.3 + X[:, 1] * 0.7) % 1.7 - 0.85) < 0.18) & (np.abs((X[:, 2] * 1.1 - X[:, 1] * 0.5) % 1.7 - 0.85) < 0.18)
            lv = np.where(pore, lv - 1, lv)
        if mat == 'au':
            lv = np.where(d < 0.45, lv + 1, lv - 1)
        if mat == 'sk2' and p.name.startswith('tent'):
            under = n[1] < -0.3
            suck = under & ((np.linalg.norm(X - p.V[0], axis=1) % 2.2) < 0.8)
            lv = np.where(suck, lv + 1, lv)
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        if p.name == 'chest':  # 殻の段の谷（くびれ）に白い光の筋
            gv = np.zeros(k, bool)
            for yv in (28.5, 34.5, 40.5):
                gv |= np.abs(X[:, 1] - yv) < 0.55
            col[gv] = pal['gl'][0]
            glow = glow | gv
        if p.name in ('niche',) or p.name.endswith('_s'):  # 殻: 放射の肋の谷は暗く、同心の筋。壁龕の谷の外側の半分が白く光る
            c = p.V.min(0) * 0 + np.array([0.0, p.V[:, 1].min(), p.V[:, 2].mean()])
            if p.name == 'niche':
                c = np.array([0.0, 41.0, 6.6])
                rel = X - c
                a = np.arctan2(rel[:, 0], rel[:, 1])
                rr = np.hypot(rel[:, 0], rel[:, 1]) / 15.0
                valley = np.abs(((a / 3.5 * 18) % 2.0) - 1.0) > 0.78
                ringl = np.abs(((rr * 7.0) % 1.0) - 0.5) < 0.06
                col[valley] = np.array(ramp)[0]  # 表も裏も
                col[ringl & ~valley] = np.array(ramp)[1]
                g = valley & (rr > 0.3) & (rr < 0.96) & ((n[2] < 0) | (rr > 0.62))  # 裏は外の輪だけ光る
                col[g] = pal['gl'][0]
                glow = glow | g
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(F, out):
    tiles = []
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, (1024, 1024))
        row = [K.render(F, yaw, pit, (360, 420), 4.4, (0, 28, 0), atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255))
               for yaw, pit in ((-30, 10), (150, 15))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (730 * 3, 450), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 18)
    for i, (nm, row) in enumerate(tiles):
        d.text((i * 730 + 6, 4), nm, fill=(230, 230, 230), font=font)
        for j, im in enumerate(row):
            sheet.paste(im, (i * 730 + j * 360, 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    import tkeep_gen as G
    if sys.argv[1] == 'pal':
        pal_sheet(G.build(), sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/temple_keeper_mesh_pal_1204.png'))
