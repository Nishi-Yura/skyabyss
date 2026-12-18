# -*- coding: utf-8 -*-
"""熔岩の大蛙のメッシュの絵（12/04 夜）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/ltoad_paint.py pal [<出力.png>]     # 配色 3 案の一覧
皮: 斑（大きな丸い暗い斑）、腹は明るく横の皺。疣: 先が熾の色に光る。火山: 玄武岩の層の筋と、斜面を下る熔岩の溝が光る。
光は熾の 1 色（目・火口・垂れる熔岩・疣の先・溝）。同じ坑の溶岩の大蛇（黒い鱗）と違う色の皮にする。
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
    1: {'name': '1 灰の苔色の皮・橙の腹・熾の光',
        'sk': [(48, 50, 34), (72, 74, 50), (100, 102, 70), (132, 134, 94)],
        'bl': [(150, 80, 36), (196, 116, 56), (226, 156, 90)],
        'wt': [(80, 52, 32), (112, 74, 44), (148, 100, 60)],
        'rk': [(26, 22, 22), (44, 38, 36), (66, 58, 54), (92, 82, 76)],
        'tg': [(140, 50, 60), (186, 80, 90), (220, 120, 130)],
        'bk': [(16, 12, 10), (30, 24, 20)],
        'gl': [(255, 120, 30), (255, 186, 70), (255, 236, 160)]},
    2: {'name': '2 辰砂の赤い皮・黒い疣・黄の光',
        'sk': [(90, 26, 20), (130, 40, 28), (168, 62, 40), (200, 96, 62)],
        'bl': [(200, 160, 110), (226, 194, 146), (244, 222, 184)],
        'wt': [(24, 20, 20), (42, 36, 34), (64, 56, 52)],
        'rk': [(22, 20, 20), (38, 34, 34), (58, 52, 50), (82, 76, 72)],
        'tg': [(160, 60, 80), (200, 96, 116), (232, 140, 156)],
        'bk': [(16, 12, 10), (30, 24, 20)],
        'gl': [(255, 210, 80), (255, 236, 150), (255, 250, 220)]},
    3: {'name': '3 硫黄の黄の皮・茶の斑・緑の光',
        'sk': [(120, 106, 30), (164, 148, 48), (204, 190, 76), (232, 222, 120)],
        'bl': [(226, 214, 160), (240, 232, 192), (250, 246, 222)],
        'wt': [(90, 64, 30), (124, 90, 44), (160, 122, 64)],
        'rk': [(40, 40, 36), (62, 62, 56), (88, 88, 80), (118, 118, 108)],
        'tg': [(140, 50, 60), (186, 80, 90), (220, 120, 130)],
        'bk': [(16, 12, 10), (30, 24, 20)],
        'gl': [(170, 255, 90), (210, 255, 160), (240, 255, 220)]},
}


def _lv(n, steps, bias=0.0):
    lum = 0.40 + 0.52 * max(0.0, float(np.dot(n, L))) + 0.10 * float(n[1]) + bias
    return int(np.clip(round(lum * (steps - 1)), 0, steps - 1))


def painter_for(pal):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'sk'
        ramp = pal[mat]
        glow = np.zeros(k, bool)
        g = np.array(pal['gl'])
        if mat == 'gl':
            col = g[np.where(d < 0.4, 1, 2)]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        lv = np.full(k, _lv(n, len(ramp)))
        if mat == 'sk':
            # 大きな丸い斑: 格子の点のまわりの円（列ごとに半分ずらす）
            row = np.floor(X[:, 2] / 6.0)
            u = (X[:, 0] + (row % 2) * 3.0) % 6.0 - 3.0
            w = X[:, 2] % 6.0 - 3.0
            spot = (u * u + w * w < 4.0) & (X[:, 1] > 12.0)
            lv = np.where(spot, lv - 1, lv)
        if mat == 'bl':
            lv = np.where((X[:, 1] % 1.6) < 0.4, lv - 1, lv)  # 腹の横の皺
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        if mat == 'wt':
            tipd = np.linalg.norm(X - p.V[-1], axis=1)
            hot = tipd < 0.9
            col[hot] = g[0]
            glow = glow | hot
        if mat == 'rk' and p.name.startswith('volc'):
            col[(X[:, 1] % 2.4) < 0.5] = ramp[0]  # 玄武岩の層
            ang = np.arctan2(X[:, 0], X[:, 2] - 6.0)
            zz = np.abs(((X[:, 1] * 0.4) % 2.0) - 1.0) * 0.25
            groove = (np.abs(((ang / (2 * np.pi) * 7 + zz) % 1.0) - 0.5) < 0.05) & (n[1] > -0.2)
            col[groove] = g[0]  # 斜面を下る熔岩の溝
            glow = glow | groove
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(F, out):
    tiles = []
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, (1024, 1024))
        row = [K.render(F, yaw, pit, (360, 400), 5.0, (0, 14, 0), atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255))
               for yaw, pit in ((-30, 14), (150, 22))]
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
    import ltoad_gen as G
    if sys.argv[1] == 'pal':
        pal_sheet(G.build(), sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/lava_toad_mesh_pal_1204.png'))
