# -*- coding: utf-8 -*-
"""泡吹きのメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/bpuf_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め・後ろ）
背は潮の青緑に砂色の斑と濃い鞍の帯（背を横切る 2 本）、腹は生成り（境目は 1 段の帯）。棘は骨の白で根が暗い。
ひれは透ける青緑の膜に放射の筋。白目は濁った白で光る（光る所はここだけ）、瞳と口の奥は黒、前歯は白。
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

_C = {
    'dk': [(8, 10, 12), (20, 24, 28)],
    'wt': [(206, 204, 194), (226, 224, 216), (242, 240, 234), (252, 252, 248)],
    'sp': [(150, 146, 128), (186, 182, 164), (214, 210, 194), (236, 234, 222)],
    'ey': [(196, 204, 196), (232, 238, 228)],
}

PALETTES = {
    1: dict(_C, name='1 潮の青緑・砂の斑・生成りの腹',
            sk=[(28, 74, 74), (40, 98, 96), (56, 124, 118), (78, 150, 140)], saddle=(20, 50, 54), spot=(196, 182, 130),
            bl=[(176, 166, 136), (204, 194, 164), (226, 218, 190), (240, 234, 210)],
            fn=[(50, 110, 106), (72, 140, 132), (98, 168, 156), (128, 194, 180)]),
    2: dict(_C, name='2 砂の黄土・茶の鞍・白い腹',
            sk=[(110, 90, 50), (140, 116, 66), (170, 144, 86), (196, 172, 110)], saddle=(70, 52, 30), spot=(226, 214, 170),
            bl=[(196, 194, 184), (220, 218, 208), (238, 236, 228), (250, 250, 244)],
            fn=[(150, 124, 76), (178, 152, 98), (204, 180, 124), (226, 206, 152)]),
    3: dict(_C, name='3 深い藍・橙の斑・灰の腹',
            sk=[(28, 40, 80), (40, 56, 106), (56, 76, 132), (78, 100, 158)], saddle=(18, 24, 50), spot=(230, 140, 60),
            bl=[(136, 140, 148), (164, 168, 176), (190, 194, 200), (214, 216, 222)],
            fn=[(60, 84, 140), (82, 108, 166), (108, 136, 190), (140, 166, 212)]),
}


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'sk'
        nm = p.name
        glow = np.zeros(k, bool)
        if mat == 'ey':
            col = np.array(pal['ey'])[np.where(d < 0.2, 0, 1)]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        if mat == 'dk':
            col = np.array(pal['dk'])[np.zeros(k, int)]
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        ramp = pal[mat]
        lv = np.full(k, _lv(n, len(ramp), 0.0))
        lv = np.where(d < 0.2, lv + 1, lv)
        if mat == 'sk':
            belly = X[:, 1] < 4.6
            band = (X[:, 1] >= 4.6) & (X[:, 1] < 5.3)
            col = np.array(ramp)[np.clip(lv, 0, 3)]
            bcol = np.array(pal['bl'])[np.clip(lv, 0, 3)]
            col[belly] = bcol[belly]
            col[band] = np.array(ramp[0])
            sad = (np.abs(np.abs(X[:, 2] - 0.5) - 2.6) < 0.9) & (X[:, 1] > 7.4)
            col[sad] = np.array(pal['saddle'])
            spot = (X[:, 1] > 5.4) & ~sad & ((((np.round(X[:, 0] * 1.1) * 3 + np.round(X[:, 1] * 1.1) * 5 + np.round(X[:, 2] * 1.1)) % 9) == 0))
            col[spot] = np.array(pal['spot'])
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        if mat == 'sp':
            from_root = np.linalg.norm(X - p.V[0], axis=1)
            lv = np.where(from_root < 1.8, lv - 1, lv + 1)
        if mat == 'fn':
            ang = np.arctan2(X[:, 1] - p.V[0, 1], X[:, 2] - p.V[0, 2])
            lv = np.where((ang * 6 % 1.0) < 0.25, lv - 1, lv)
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import bpuf_gen as G
    tiles = []
    F = G.build()
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 6.0, (1024, 1024))
        row = [K.render(F, yaw, pit, (360, 300), 11.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((145, 15), (-35, 15))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (730 * 3, 330), (20, 22, 30, 255))
    dr = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 18)
    for i, (nm, row) in enumerate(tiles):
        dr.text((i * 730 + 6, 4), nm, fill=(230, 230, 230), font=font)
        for j, im in enumerate(row):
            sheet.paste(im, (i * 730 + j * 360, 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    if sys.argv[1] == 'pal':
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/bubble_puffer_mesh_pal_1204.png'))
