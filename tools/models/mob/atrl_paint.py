# -*- coding: utf-8 -*-
"""灰の這い跡のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/atrl_paint.py pal [<出力.png>]     # 配色 3 案の一覧（形 0・形 2）
体は炭の黒に焼けた木のひび割れ（ひびの縁に灰白）。仮面・爪・背の欠片・尾は灰白で、仮面に一本の割れ目。
光る所は掌（裏と、甲の真ん中の一点）と床の手形の芯だけ（燻る熾）。形 1 は一段暗く胴のひびが光り、形 2 は浮いた欠片の縁も光る。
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
    1: {'name': '1 炭の黒・灰白・橙の熾',
        'co': [(14, 12, 12), (28, 24, 24), (44, 38, 36), (62, 54, 50)],
        'cl': [(150, 144, 136), (184, 178, 170), (212, 208, 200), (234, 232, 226)],
        'pr': [(70, 66, 62), (96, 90, 84)],
        'edge': (120, 112, 104),
        'dk': [(4, 4, 4), (12, 10, 10)],
        'gl': [(255, 100, 24), (255, 160, 60), (255, 220, 140)]},
    2: {'name': '2 青い炭・青白・青い熾',
        'co': [(14, 16, 24), (26, 30, 42), (42, 48, 62), (60, 68, 84)],
        'cl': [(140, 150, 160), (174, 184, 194), (204, 212, 220), (230, 236, 242)],
        'pr': [(60, 66, 76), (84, 92, 104)],
        'edge': (110, 120, 132),
        'dk': [(4, 4, 8), (10, 12, 18)],
        'gl': [(70, 150, 255), (140, 200, 255), (215, 238, 255)]},
    3: {'name': '3 赤茶の炭・骨色・赤い熾',
        'co': [(34, 16, 12), (54, 28, 22), (76, 42, 32), (100, 58, 44)],
        'cl': [(160, 146, 120), (192, 178, 150), (218, 206, 178), (238, 228, 204)],
        'pr': [(80, 60, 50), (106, 82, 68)],
        'edge': (150, 120, 96),
        'dk': [(6, 2, 2), (16, 8, 8)],
        'gl': [(240, 50, 30), (255, 110, 70), (255, 190, 150)]},
}


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        import atrl_gen as G
        st = G.STAGE if stage is None else stage
        k = len(X)
        mat = p.mat if p.mat in pal else 'co'
        ramp = pal[mat]
        g = np.array(pal['gl'])
        glow = np.zeros(k, bool)
        nm = p.name
        if mat == 'dk':
            col = np.array(ramp)[np.where(d < 0.2, 1, 0)]
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        if mat == 'pr':  # 床の手形: 縁は灰、芯は燻る熾
            c = p.V.mean(0)
            r = np.linalg.norm((X - c)[:, [0, 2]], axis=1)
            col = np.array(ramp)[np.where(r < 0.9, 1, 0)]
            hot = (r < 0.6) & ('_f' not in nm)
            col[hot] = g[0]
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), hot
        lv = np.full(k, _lv(n, len(ramp), -0.1 * (1 if st >= 1 else 0)))
        hot = np.zeros(k, bool)
        if mat == 'co':
            u = np.abs(np.sin(X[:, 0] * 2.1 + X[:, 2] * 0.7) + np.sin(X[:, 2] * 1.9 - X[:, 1] * 1.3))
            crack = u < 0.18  # 焼けた木のひび
            edge = (u >= 0.18) & (u < 0.32)
            col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
            col[edge] = np.array(pal['edge'])
            col[crack] = np.array(ramp[0])
            if st >= 1 and nm == 'torso':
                hot = hot | crack
            if nm.endswith('_palm'):
                c = p.V.mean(0)
                hot = hot | (n[1] < -0.5) | ((n[1] > 0.5) & (np.linalg.norm((X - c)[:, [0, 2]], axis=1) < 0.45))
        else:
            lv = np.where(d < 0.2, lv + 1, lv)
            if nm == 'mask':
                lv = np.where(np.abs(X[:, 0] - 0.35 + (X[:, 1] - 3.6) * 0.5) < 0.12, 0, lv)  # 仮面の割れ目
            col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
            if st >= 2 and nm in ('mask_chip', 'shard2'):
                hot = hot | (d < 0.15)
        col[hot] = g[0]
        glow = glow | hot
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import atrl_gen as G
    tiles = []
    for key, pal in PALETTES.items():
        row = []
        for st in (0, 2):
            F = G.build(None, st)
            atlas, glow, uvs = K.bake(F, painter_for(pal, st), 4.0, (1024, 1024))
            row.append(K.render(F, -35, 25, (360, 300), 13.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)))
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (730 * 3, 330), (20, 22, 30, 255))
    dr = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 18)
    for i, (nm, row) in enumerate(tiles):
        dr.text((i * 730 + 6, 4), nm + '（形 0・形 2）', fill=(230, 230, 230), font=font)
        for j, im in enumerate(row):
            sheet.paste(im, (i * 730 + j * 360, 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    if sys.argv[1] == 'pal':
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/ash_trail_mesh_pal_1204.png'))
