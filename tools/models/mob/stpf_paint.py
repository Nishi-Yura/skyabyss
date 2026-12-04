# -*- coding: utf-8 -*-
"""帯電毛玉のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/stpf_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め前・斜め後ろ）
綿は白で、下と房の根もとほど淡い藤色の陰。房の先は白く、房の根は藤色。目は前の黒い丸 2 つに白い光の点、頬に淡い桃。
頂の稲妻の房は藤色に白い縁。光るのは火花の粒（淡い黄）だけ。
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
    1: dict(name='1 白の綿・藤色の陰・淡い黄の火花',
            wt=[(176, 168, 204), (206, 200, 228), (232, 230, 244), (248, 248, 252)],
            lv=[(110, 96, 156), (136, 122, 182), (160, 148, 204), (190, 180, 226)],
            eye=(16, 14, 22), hi=(250, 250, 255), pk=(240, 180, 200), sp=(255, 240, 150)),
    2: dict(name='2 淡い黄の綿・灰の陰・青白い火花',
            wt=[(180, 170, 130), (214, 204, 160), (236, 230, 192), (250, 246, 220)],
            lv=[(110, 108, 100), (138, 136, 126), (164, 162, 150), (190, 188, 176)],
            eye=(20, 16, 10), hi=(255, 255, 250), pk=(240, 170, 150), sp=(200, 236, 255)),
    3: dict(name='3 灰青の綿・紺の陰・白い火花',
            wt=[(120, 132, 160), (150, 162, 188), (182, 192, 214), (210, 218, 234)],
            lv=[(50, 60, 100), (66, 78, 124), (86, 98, 148), (110, 122, 172)],
            eye=(10, 10, 18), hi=(240, 244, 255), pk=(220, 160, 190), sp=(250, 250, 255)),
}


def painter_for(pal, stage=None):
    import stpf_gen as G

    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if (p.mat in pal and p.mat != 'pk') else 'wt'
        nm = p.name
        if p.mat == 'sp':
            return np.concatenate([np.tile(np.array(pal['sp']), (k, 1)), np.full((k, 1), 255)], 1).astype(np.uint8), np.ones(k, bool)
        ramp = pal[mat]
        lv = np.full(k, _lv(n, len(ramp), 0.0))
        if mat == 'wt' and n[1] < -0.4:
            lv = np.minimum(lv, 1)
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        if nm == 'bolt':
            col[d < 0.1] = np.array(pal['wt'][3])
        if nm == 'ball' and n[2] < -0.35:
            for s in (1, -1):
                e = np.hypot(X[:, 0] - s * 1.7, (X[:, 1] - 8.4) * 0.85)
                col[e < 0.75] = np.array(pal['eye'])
                col[np.hypot(X[:, 0] - s * 1.7 + 0.25, X[:, 1] - 8.75) < 0.25] = np.array(pal['hi'])
                col[np.hypot(X[:, 0] - s * 3.3, X[:, 1] - 7.0) < 0.75] = np.array(pal['pk'])
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), np.zeros(k, bool)
    return paint


def pal_sheet(out):
    import stpf_gen as G
    tiles = []
    F = G.build()
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 5.0, (512, 512))
        row = [K.render(F, yaw, pit, (300, 300), 11.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((-30, 10), (150, 12))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (610 * 3, 330), (20, 22, 30, 255))
    dr = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for i, (nm, row) in enumerate(tiles):
        dr.text((i * 610 + 6, 4), nm, fill=(230, 230, 230), font=font)
        for j, im in enumerate(row):
            sheet.paste(im, (i * 610 + j * 300, 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    if sys.argv[1] == 'pal':
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/static_puff_mesh_pal_1204.png'))
