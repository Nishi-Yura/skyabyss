# -*- coding: utf-8 -*-
"""避雷の像のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/lidol_paint.py pal [<出力.png>]     # 配色 3 案の一覧（形 1・形 3）
凝灰を積んだ石の段（横の目地）、角は鑿の明るい縁。銅は緑青の斑。胸の板に稲妻の筋が光る。
光るのは胸の筋・眼・棒の先だけ。段 2 は胴に割れ目の光が増え、段 3 は胸が裂けて光る。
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
    1: {'name': '1 青い凝灰・緑青の銅・白い雷',
        'tf': [(58, 64, 72), (84, 92, 102), (114, 122, 132), (146, 154, 162)],
        'cu': [(52, 92, 80), (74, 128, 108), (104, 164, 138), (150, 200, 172)],
        'dk': [(6, 8, 12), (14, 18, 26)],
        'gl': [(130, 190, 255), (200, 232, 255), (248, 252, 255)]},
    2: {'name': '2 黒い玄武岩・赤銅・黄の雷',
        'tf': [(30, 30, 34), (48, 48, 54), (70, 70, 78), (96, 96, 104)],
        'cu': [(110, 58, 32), (150, 84, 48), (190, 116, 70), (224, 156, 104)],
        'dk': [(4, 4, 6), (12, 12, 16)],
        'gl': [(250, 210, 70), (255, 236, 140), (255, 250, 215)]},
    3: {'name': '3 白い石灰岩・青銅・紫の雷',
        'tf': [(136, 132, 124), (170, 166, 156), (204, 200, 190), (230, 228, 220)],
        'cu': [(84, 72, 40), (120, 104, 58), (160, 140, 80), (196, 178, 110)],
        'dk': [(14, 10, 18), (28, 20, 34)],
        'gl': [(170, 110, 255), (210, 170, 255), (240, 225, 255)]},
}


def _bolt(X, x0=0.0, w=0.45):
    """縦に走る稲妻のジグザグ（y で左右に折れる）"""
    y = X[:, 1]
    zig = np.abs(((y / 1.6) % 2.0) - 1.0) * 1.6 - 0.8
    return np.abs(X[:, 0] - x0 - zig) < w


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        import lidol_gen as G
        st = stage or G.STAGE or 1
        k = len(X)
        mat = p.mat if p.mat in pal else 'tf'
        ramp = pal[mat]
        glow = np.zeros(k, bool)
        g = np.array(pal['gl'])
        if mat == 'gl':
            col = g[np.where(d < 0.25, 1, 2)]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        lv = np.full(k, _lv(n, len(ramp), -0.08 * (st - 1)))
        if mat == 'tf':
            course = (X[:, 1] % 3.2) < 0.4  # 積んだ石の目地
            lv = np.where(course, lv - 1, lv)
            lv = np.where(d < 0.2, lv + 1, lv)  # 鑿の明るい角
        if mat == 'cu':
            if n[1] > 0.5:  # 雨を受ける上の面ほど緑青が明るい
                lv = lv + 1
            lv = np.where(d < 0.15, lv - 1, lv)
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        b = G.PIV['body']
        hot = np.zeros(k, bool)
        if p.name == 'disc' and n[2] < -0.6:  # 胸の銅の皿に刻んだ稲妻
            hot = _bolt((X - np.array([0, b[1] + 7.0, 0])) * np.array([1.0, 1.9, 0]), 0.0, 0.34) & (np.abs(X[:, 1] - b[1] - 7.0) < 1.9)
        if st >= 2 and p.name == 'trunk':  # 胴の割れ目が光る（左肩から腰へ一本）
            t = (X[:, 1] - b[1]) / 11.0
            hot = hot | ((np.abs(X[:, 0] - (-3.0 + t * 2.2)) < 0.3) & (t > 0.2) & (t < 0.95))
        if st >= 3 and p.name == 'trunk':  # 胸が裂ける: 横の割れ目も
            hot = hot | ((np.abs(X[:, 1] - b[1] - 7.6) < 0.35) & (np.abs(X[:, 0]) < 3.6))
        if st >= 3 and p.name in ('skull', 'skulltop', 'arm_r_f', 'arm_r_u'):  # 割れ口（向かい合う面）が光る
            if p.name == 'skull':
                hot = hot | (n[1] > 0.6)
            elif p.name == 'skulltop':
                hot = hot | (n[1] < -0.6)
            elif p.name == 'arm_r_f':
                hot = hot | (n[1] > 0.5)
            else:
                hot = hot | (n[1] < -0.5)
        col[hot] = g[0]
        glow = glow | hot
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import lidol_gen as G
    tiles = []
    for key, pal in PALETTES.items():
        row = []
        for st in (1, 3):
            F = G.build(None, st)
            atlas, glow, uvs = K.bake(F, painter_for(pal, st), 6.0, (1024, 1024))
            row.append(K.render(F, -30, 10, (360, 400), 8.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)))
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (730 * 3, 430), (20, 22, 30, 255))
    dr = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 18)
    for i, (nm, row) in enumerate(tiles):
        dr.text((i * 730 + 6, 4), nm + '（形 1・形 3）', fill=(230, 230, 230), font=font)
        for j, im in enumerate(row):
            sheet.paste(im, (i * 730 + j * 360, 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    if sys.argv[1] == 'pal':
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/abyss_lightning_idol_mesh_pal_1204.png'))
