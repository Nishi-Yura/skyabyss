# -*- coding: utf-8 -*-
"""焦げた鳥の影のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/sbird_paint.py pal [<出力.png>]     # 配色 3 案の一覧（形 1・形 3）
炭の羽に明るい羽軸の一本線、羽先が熾で光る。胸と嘴と脚は熾の茶。段 2 は胴と翼の付け根に光る割れ目、
段 3 は千切れた羽の切り口が光る。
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
    1: {'name': '1 青黒い炭・熾の茶・橙の熾',
        'ch': [(18, 20, 26), (32, 34, 44), (50, 52, 64), (72, 74, 88)],
        'em': [(70, 36, 22), (106, 56, 32), (146, 82, 46), (186, 112, 64)],
        'dk': [(6, 6, 8), (14, 14, 18)],
        'gl': [(255, 120, 30), (255, 178, 80), (255, 228, 160)]},
    2: {'name': '2 灰の炭・白い灰・赤い熾',
        'ch': [(44, 42, 42), (70, 66, 64), (100, 94, 90), (134, 128, 122)],
        'em': [(150, 144, 136), (186, 180, 170), (214, 208, 198), (236, 232, 224)],
        'dk': [(10, 8, 8), (22, 18, 18)],
        'gl': [(230, 40, 30), (255, 100, 70), (255, 190, 160)]},
    3: {'name': '3 紫がかった炭・銅・青い火',
        'ch': [(26, 18, 32), (42, 30, 52), (62, 46, 76), (86, 66, 104)],
        'em': [(96, 58, 34), (136, 86, 52), (176, 118, 74), (210, 154, 102)],
        'dk': [(8, 4, 10), (18, 10, 22)],
        'gl': [(60, 150, 255), (130, 200, 255), (210, 236, 255)]},
}


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        import sbird_gen as G
        st = stage or G.STAGE or 1
        k = len(X)
        mat = p.mat if p.mat in pal else 'ch'
        ramp = pal[mat]
        glow = np.zeros(k, bool)
        g = np.array(pal['gl'])
        if mat == 'gl':
            col = g[np.where(d < 0.2, 1, 2)]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        lv = np.full(k, _lv(n, len(ramp), -0.08 * (st - 1)))
        hot = np.zeros(k, bool)
        feather = p.name.startswith(('fth', 'tf', 'crest'))
        if feather:
            a, b = p.V[0], p.V[-1]
            ab = b - a
            t = np.clip(((X - a) @ ab) / max(1e-6, ab @ ab), 0, 1)
            q = a + t[:, None] * ab
            rach = np.linalg.norm((X - q)[:, [0, 2]], axis=1) < 0.2  # 羽軸
            lv = np.where(rach, lv + 1, lv)
            hot = t > 0.74  # 羽先が熾
            if st >= 3 and p.name in ('fth3_l', 'fth4_l'):
                hot = hot | (t < 0.12)  # 千切れた付け根の切り口
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        if st >= 2 and p.name in ('torso', 'arm_l', 'arm_r'):
            u = X[:, 2] * 0.9 + np.abs(X[:, 0]) * 0.5
            hot = hot | ((np.abs((u % 2.6) - 1.3) < 0.14) & (n[1] > -0.3))  # 炭の割れ目
        col[hot] = g[0]
        glow = glow | hot
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import sbird_gen as G
    tiles = []
    for key, pal in PALETTES.items():
        row = []
        for st in (1, 3):
            F = G.build(None, st)
            atlas, glow, uvs = K.bake(F, painter_for(pal, st), 4.0, (1024, 1024))
            row.append(K.render(F, -30, 35, (360, 400), 10.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)))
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/abyss_scorched_bird_mesh_pal_1204.png'))
