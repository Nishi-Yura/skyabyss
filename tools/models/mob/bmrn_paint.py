# -*- coding: utf-8 -*-
"""鐘の亡者のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/bmrn_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め・横）
衣は色の抜けた喪服の色で、縦の折り目と裾の暗い帯。帳は一段暗い。面と手足は骨の白で、面の頬に涙の筋（暗い縦線）。
鐘は古い真鍮で、縁が明るく、緑青が上から垂れ、正面から斜めに割れ目が走って光る（青緑）。光る所は割れ目だけ。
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
CZ = -5.6

PALETTES = {
    1: {'name': '1 鈍い灰紫の喪服・骨の白・古い真鍮・青緑の割れ目',
        'sh': [(52, 46, 58), (72, 64, 80), (94, 86, 104), (118, 110, 128)],
        'shd': [(36, 32, 42), (50, 44, 58), (66, 60, 76), (84, 78, 96)],
        'bn': [(170, 164, 150), (200, 194, 180), (224, 220, 206), (240, 238, 228)],
        'bz': [(96, 70, 30), (136, 102, 46), (174, 136, 66), (210, 176, 100)],
        'vg': (70, 130, 110),
        'in': [(14, 12, 10), (26, 22, 18)],
        'dk': [(8, 6, 10), (20, 16, 24)],
        'gl': [(60, 220, 200), (160, 255, 240)]},
    2: {'name': '2 煤けた黒の喪服・灰の白・黒い鉄の鐘・青い割れ目',
        'sh': [(30, 30, 34), (44, 44, 50), (60, 60, 68), (80, 80, 90)],
        'shd': [(20, 20, 24), (30, 30, 36), (42, 42, 50), (56, 56, 66)],
        'bn': [(150, 150, 146), (180, 180, 174), (206, 206, 200), (228, 228, 222)],
        'bz': [(40, 40, 46), (60, 60, 68), (84, 84, 94), (114, 114, 126)],
        'vg': (60, 80, 110),
        'in': [(8, 8, 10), (18, 18, 22)],
        'dk': [(6, 6, 8), (16, 16, 20)],
        'gl': [(80, 160, 255), (190, 230, 255)]},
    3: {'name': '3 褪せた藍の喪服・象牙・青銅の鐘・金の割れ目',
        'sh': [(40, 50, 70), (56, 68, 92), (76, 90, 116), (100, 114, 140)],
        'shd': [(28, 34, 50), (40, 48, 68), (54, 64, 88), (70, 82, 108)],
        'bn': [(186, 174, 146), (212, 200, 172), (230, 220, 196), (244, 236, 216)],
        'bz': [(60, 90, 80), (82, 120, 104), (108, 150, 128), (140, 182, 158)],
        'vg': (40, 70, 60),
        'in': [(10, 12, 12), (22, 26, 24)],
        'dk': [(6, 8, 10), (16, 20, 24)],
        'gl': [(255, 210, 90), (255, 240, 180)]},
}


def _crack(X):
    """鐘の正面（-Z）から右上へ斜めに走る割れ目と、枝 1 本"""
    a = np.arctan2(X[:, 0], -(X[:, 2] - CZ))
    y = X[:, 1]
    main = np.abs(a - (0.15 + (y - 13.0) * 0.09)) < 0.11
    br = (np.abs(a - (0.55 - (y - 16.0) * 0.12)) < 0.09) & (y > 15.4) & (y < 18.2)
    return (main | br) & (y < 20.0)


def _painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'sh'
        ramp = pal[mat]
        nm = p.name
        glow = np.zeros(k, bool)
        if mat in ('dk', 'in'):
            col = np.array(ramp)[np.where(d < 0.2, 1, 0)]
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        lv = np.full(k, _lv(n, len(ramp), 0.0))
        if mat in ('sh', 'shd'):
            lv = np.where(d < 0.2, lv + 1, lv)
            lv = np.where((X[:, 0] * 1.4) % 1.6 < 0.22, lv - 1, lv)  # 縦の折り目
            if nm == 'robe':
                lv = np.where(X[:, 1] < p.V[:, 1].min() + 1.0, lv - 1, lv)  # 裾の帯
        if mat == 'bn':
            lv = np.where(d < 0.2, lv + 1, lv)
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        if mat == 'bn' and nm == 'mask':
            tear = (np.abs(np.abs(X[:, 0]) - 0.6) < 0.13) & (X[:, 1] < 27.0) & (X[:, 1] > 25.2)
            col[tear] = np.array(ramp[0])
        if mat == 'bz':
            lv2 = np.where(d < 0.25, 3, lv)
            col = np.array(ramp)[np.clip(lv2, 0, 3)]
            a = np.arctan2(X[:, 0], X[:, 2] - CZ)
            drip = ((np.round(a * 4) % 5) == 1) & (X[:, 1] > 18.0 - (np.round(a * 4) % 3) * 1.2)
            col[drip & (d > 0.25)] = np.array(pal['vg'])  # 緑青の垂れ
            if nm == 'bell_body':
                c = _crack(X)
                col[c] = np.array(pal['gl'][0])
                col[c & (np.abs(X[:, 1] - 16.0) < 1.2)] = np.array(pal['gl'][1])
                glow = c
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


import meshstage  # noqa: E402
TEX_STAGES = ('_s1', '_s2')
painter_for = meshstage.staged(_painter_for, 'gl')


def pal_sheet(out):
    import bmrn_gen as G
    tiles = []
    F = G.build()
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 4.0, (1024, 1024))
        row = [K.render(F, yaw, pit, (360, 400), 9.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((-30, 10), (150, 10))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (730 * 3, 430), (20, 22, 30, 255))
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/bell_mourner_mesh_pal_1204.png'))
