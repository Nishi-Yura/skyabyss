# -*- coding: utf-8 -*-
"""骨笛のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/abfl_paint.py pal [<出力.png>]     # 配色 3 案の一覧（形 1）
骨は温かい象牙、笛・眉・尾は冷たい方解石の灰白。骨の成長の層（横の帯）、眼窩は洞の黒。
光は眼窩の奥・笛の穴・尾の玉だけ。段 2 は頭蓋に光る割れ目、段 3 は欠片の割れ口が光り、模様が暗くなる。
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
    1: {'name': '1 象牙の骨・方解石の笛・熾',
        'bn': [(120, 104, 82), (168, 150, 120), (206, 190, 158), (232, 220, 192)],
        'ca': [(112, 116, 118), (152, 156, 158), (192, 194, 194), (222, 224, 222)],
        'dk': [(14, 12, 12), (26, 22, 20)],
        'gl': [(255, 140, 40), (255, 190, 90), (255, 232, 170)]},
    2: {'name': '2 煤けた骨・黒い笛・青白い光',
        'bn': [(70, 64, 58), (104, 96, 86), (140, 130, 116), (172, 162, 146)],
        'ca': [(30, 30, 34), (50, 50, 56), (76, 76, 84), (104, 104, 112)],
        'dk': [(8, 8, 12), (18, 18, 24)],
        'gl': [(120, 200, 255), (180, 230, 255), (230, 248, 255)]},
    3: {'name': '3 白い骨・赤錆の笛・紫の光',
        'bn': [(150, 146, 138), (190, 186, 178), (222, 220, 212), (244, 242, 236)],
        'ca': [(96, 50, 34), (130, 72, 48), (164, 100, 70), (196, 132, 98)],
        'dk': [(16, 10, 18), (30, 20, 34)],
        'gl': [(190, 90, 255), (220, 150, 255), (244, 210, 255)]},
}


def _lv(n, steps, bias=0.0):
    lum = 0.40 + 0.52 * max(0.0, float(np.dot(n, L))) + 0.10 * float(n[1]) + bias
    return int(np.clip(round(lum * (steps - 1)), 0, steps - 1))


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        import abfl_gen as G
        st = stage or G.STAGE or 1
        k = len(X)
        mat = p.mat if p.mat in pal else 'bn'
        if p.name == 'brow':
            mat = 'bn'  # 眉は頭蓋と同じ骨の色（灰だと眼窩とつながって眼鏡に見える）
        ramp = pal[mat]
        glow = np.zeros(k, bool)
        g = np.array(pal['gl'])
        if mat == 'gl':
            col = g[np.where(d < 0.3, 1, 2)]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        lv = np.full(k, _lv(n, len(ramp), -0.08 * (st - 1)))
        if mat == 'bn':
            layer = (X[:, 1] % 1.6) < 0.35  # 骨の成長の層
            lv = np.where(layer, lv - 1, lv)
        if mat == 'ca':
            ring = (np.linalg.norm(X - p.V[0], axis=1) % 1.8) < 0.3  # 笛と尾の節の輪
            lv = np.where(ring, lv - 1, lv)
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        if st >= 2 and p.name in ('cran', 'face'):  # 段 2・3: 頭蓋の縫合線が割れて光る（前から後ろへ一本、横へ枝 2 本）
            mid = np.abs(X[:, 0] - 0.25 * np.sin(X[:, 2] * 1.7)) < 0.22
            br = (np.abs(X[:, 2] - 0.6) < 0.2) & (np.abs(X[:, 0]) < 2.4)
            crack = (mid | br) & (n[1] > -0.2)
            col[crack] = g[0]
            glow = glow | crack
        if st >= 3 and p.name.startswith('shard'):  # 浮く欠片の割れ口（下を向く面）が光る
            cut = n[1] < -0.5
            col[cut] = g[0]
            glow = glow | cut
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import abfl_gen as G
    tiles = []
    for key, pal in PALETTES.items():
        row = []
        for st in (1, 3):
            F = G.build(None, st)
            atlas, glow, uvs = K.bake(F, painter_for(pal, st), 4.0, (512, 512))
            row.append(K.render(F, -35, 15, (360, 400), 18.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)))
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (730 * 3, 430), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 18)
    for i, (nm, row) in enumerate(tiles):
        d.text((i * 730 + 6, 4), nm + '（形 1・形 3）', fill=(230, 230, 230), font=font)
        for j, im in enumerate(row):
            sheet.paste(im, (i * 730 + j * 360, 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    if sys.argv[1] == 'pal':
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/abyss_bone_flute_mesh_pal_1204.png'))
