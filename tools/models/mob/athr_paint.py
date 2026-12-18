# -*- coding: utf-8 -*-
"""灰被りのメッシュの絵（12/04）。屑の絵（ahusk_paint）を元に、殻だけ灰被りの描き方にする。

  python -I tools/models/mob/athr_paint.py pal [<出力.png>]     # 配色 3 案の一覧（殻の姿・燃えた姿）
殻は白っぽい灰で、段（高さ 2.4 ごと）の上の縁が明るく、段の間に暗い割れ目。割れ目はふだん暗い赤、燃えた姿では殻ごと隠れる。
芯・火掻き棒・炎は屑と同じ描き方（芯のひびは燃えた姿で光る）。FLARE = True で lordmesh が燃えた姿の絵も焼く。
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402
import ahusk_paint as HP  # noqa: E402
from abfl_paint import _lv  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
PICK = 1
FLARE = True

PALETTES = {
    1: dict(HP.PALETTES[1], name='1 白っぽい灰・炭の芯・橙の熾',
            cl=[(122, 116, 110), (156, 150, 142), (188, 182, 174), (216, 212, 204)], cr=(110, 40, 30)),
    2: dict(HP.PALETTES[1], name='2 黄ばんだ灰・炭の芯・赤い熾',
            cl=[(130, 118, 96), (164, 150, 124), (194, 180, 152), (220, 208, 182)], cr=(120, 30, 24),
            gl=[(240, 60, 30), (255, 120, 70), (255, 196, 150)]),
    3: dict(HP.PALETTES[3], name='3 青い灰・灰青の芯・青い火',
            cl=[(96, 104, 116), (126, 136, 148), (158, 168, 180), (190, 198, 208)], cr=(40, 50, 90)),
}


def painter_for(pal, stage=None, flared=False):
    base = HP.painter_for(pal, stage, flared)

    def paint(p, X, n, d, fi):
        if p.mat != 'cl':
            return base(p, X, n, d, fi)
        k = len(X)
        ramp = pal['cl']
        lv = np.full(k, _lv(n, len(ramp), 0.0))
        t = X[:, 1] % 2.4
        lv = np.where(t > 2.0, lv + 1, lv)  # 段の上の縁
        crack = t < 0.3  # 段の間の割れ目
        lv = np.where(d < 0.25, lv + 1, lv)
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        col[crack & (n[1] < 0.6)] = np.array(pal['cr'])
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), np.zeros(k, bool)
    return paint


def pal_sheet(out):
    import athr_gen as G
    tiles = []
    for key, pal in PALETTES.items():
        row = []
        for fl in (False, True):
            F = G.build_view(G.PICK_V, fl)
            atlas, glow, uvs = K.bake(F, painter_for(pal, flared=fl), 4.0, (1024, 1024))
            row.append(K.render(F, 145, 15, (360, 420), 8.4, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)))
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (730 * 3, 450), (20, 22, 30, 255))
    dr = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 18)
    for i, (nm, row) in enumerate(tiles):
        dr.text((i * 730 + 6, 4), nm + '（殻・燃えた姿）', fill=(230, 230, 230), font=font)
        for j, im in enumerate(row):
            sheet.paste(im, (i * 730 + j * 360, 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    if sys.argv[1] == 'pal':
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/ash_thrall_mesh_pal_1204.png'))
