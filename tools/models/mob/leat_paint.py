# -*- coding: utf-8 -*-
"""灯喰いのメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/leat_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め前・斜め後ろ）
煤は青みの黒で、うねる暗い煤の段（横の波線）と縁の 1 段明るい線。口の奥は真っ黒。唇・牙・翼の指は骨の白で、縁が明るい。
翼の膜は暗い灰紫で、破れた縁が 1 段暗い。目は灰で上の面が明るい。光る所は口の奥の呑んだ灯だけ（桃色、真ん中が明るい）。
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

_C = {'dk': [(4, 4, 6), (8, 8, 10)]}

PALETTES = {
    1: dict(_C, name='1 青みの煤・灰紫の膜・桃色の灯',
            sh=[(14, 14, 22), (22, 22, 34), (32, 32, 48), (44, 44, 64)], ridge=(8, 8, 14), rim=(66, 66, 90),
            bn=[(186, 178, 160), (210, 204, 186), (230, 226, 210), (246, 244, 234)],
            wg=[(40, 32, 50), (54, 44, 66), (70, 58, 84), (88, 74, 104)],
            ey=[(110, 110, 116), (160, 160, 166)], gl=[(255, 150, 120), (255, 226, 200)]),
    2: dict(_C, name='2 茶の煤・錆の膜・橙の灯',
            sh=[(24, 18, 14), (36, 28, 22), (50, 40, 32), (66, 54, 44)], ridge=(14, 10, 8), rim=(96, 80, 64),
            bn=[(196, 184, 150), (220, 208, 176), (236, 228, 202), (248, 244, 228)],
            wg=[(64, 30, 20), (84, 42, 28), (106, 56, 38), (128, 72, 50)],
            ey=[(170, 150, 60), (220, 200, 100)], gl=[(255, 140, 40), (255, 220, 140)]),
    3: dict(_C, name='3 墨の黒・灰の膜・白い灯',
            sh=[(10, 10, 10), (18, 18, 18), (28, 28, 28), (40, 40, 40)], ridge=(4, 4, 4), rim=(80, 80, 80),
            bn=[(200, 200, 196), (222, 222, 218), (238, 238, 234), (250, 250, 248)],
            wg=[(60, 60, 64), (78, 78, 84), (98, 98, 104), (120, 120, 126)],
            ey=[(150, 40, 40), (210, 80, 70)], gl=[(230, 240, 255), (255, 255, 255)]),
}


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'sh'
        glow = np.zeros(k, bool)
        if mat == 'gl':
            c = p.V.mean(0)
            r = np.hypot(X[:, 0] - c[0], X[:, 1] - c[1])
            col = np.array(pal['gl'])[np.where(r < 0.45, 1, 0)]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        ramp = pal[mat]
        lv = np.full(k, _lv(n, len(ramp), 0.0))
        if mat == 'dk':
            lv = np.zeros(k, int)
        if mat == 'ey':
            lv = np.where(n[1] > 0.3, 1, 0) * np.ones(k, int)
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        if mat == 'sh':
            w = (X[:, 1] + 0.6 * np.sin(X[:, 0] * 1.2 + X[:, 2] * 0.8)) % 2.2
            col[w < 0.28] = np.array(pal['ridge'])
            col[d < 0.12] = np.array(pal['rim'])
        if mat == 'bn':
            col[d < 0.12] = np.array(ramp[3])
        if mat == 'wg':
            col[d < 0.18] = np.array(ramp[0])
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import leat_gen as G
    tiles = []
    F = G.build()
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, (512, 512))
        row = [K.render(F, yaw, pit, (300, 260), 8.5, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((-25, 10), (150, 15))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (610 * 3, 290), (20, 22, 30, 255))
    dr = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 18)
    for i, (nm, row) in enumerate(tiles):
        dr.text((i * 610 + 6, 4), nm, fill=(230, 230, 230), font=font)
        for j, im in enumerate(row):
            sheet.paste(im, (i * 610 + j * 300, 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    if sys.argv[1] == 'pal':
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/lamp_eater_mesh_pal_1204.png'))

TEX_STAGES = ('_s1', '_s2')  # 月の段の絵（描き手が段 2・3 で <名前>_s1/_s2.png を読む。今は段で肌を変えない）
