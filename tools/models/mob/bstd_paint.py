# -*- coding: utf-8 -*-
"""骸の旗手のメッシュの絵（12/04）。骸の兵の共通の色（bbow_paint の配色）に、紅の房・旗・金の縁を足す。

  python -I tools/models/mob/bstd_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め・後ろ）
胸当てと肩当ては錆びた鉄で、縁は金。紅の毛の房は色あせた紅で縦の毛筋。旗は藍で、真ん中に金の鐘、焦げ穴（黒い縁の暗い点）、裾に金の線。
竿は暗い木、竿の先の鐘の飾りは金。剣は明るい刃に刃こぼれ。光る所は目の火だけ。
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402
import bbow_paint as BP  # noqa: E402
import bfoot_paint as FP  # noqa: E402
from abfl_paint import _lv  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
PICK = 1

_X = {
    'st': [(80, 82, 88), (120, 122, 128), (164, 166, 172), (210, 212, 216)],
    'wd': [(40, 28, 20), (58, 42, 30), (78, 58, 42), (100, 76, 56)],
    'burn': (18, 14, 14),
}
_RD = {1: [(96, 30, 30), (128, 44, 40), (160, 62, 54), (186, 86, 72)],
       2: [(60, 60, 66), (84, 84, 92), (110, 110, 118), (140, 140, 148)],
       3: [(120, 60, 30), (154, 82, 42), (184, 108, 60), (210, 138, 84)]}
PALETTES = {i: dict(_X, rd=_RD[i], **p) for i, p in BP.PALETTES.items()}


def painter_for(pal, stage=None):
    base = BP.painter_for(pal, stage)
    foot = FP.painter_for(dict(FP._X, **pal), stage)

    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat
        nm = p.name
        if mat in ('st', 'le'):
            return foot(p, X, n, d, fi)
        if mat not in ('rd', 'wd', 'tb', 'ir'):
            return base(p, X, n, d, fi)
        if mat == 'ir' and nm not in ('cuirass',) and not nm.startswith('pauldron'):
            return base(p, X, n, d, fi)
        glow = np.zeros(k, bool)
        ramp = pal[mat]
        lv = np.full(k, _lv(n, len(ramp), 0.0))
        lv = np.where(d < 0.2, lv + 1, lv)
        if mat == 'rd':
            lv = np.where((X[:, 0] * 2.2 % 1.0) < 0.3, lv - 1, lv)  # 毛筋
        if mat == 'wd':
            lv = np.where((X[:, 1] * 0.8 % 1.0) < 0.15, lv - 1, lv)
        if mat == 'tb':
            lv = np.where((X[:, 0] * 1.1) % 1.6 < 0.22, lv - 1, lv)
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        if mat == 'ir':
            col[d < 0.3] = np.array(pal['gd'][2])  # 金の縁
            rust = ((np.round(X[:, 0] * 2) + np.round(X[:, 1] * 2) + np.round(X[:, 2] * 2)) % 7 == 0) & (d > 0.4)
            col[rust] = np.array(pal['rust'])
        if nm == 'flag':
            u, v = X[:, 0], X[:, 1] - 41.6
            col[FP._bell(u / 1.6, v / 1.6)] = np.array(pal['gd'][2])
            col[np.abs(X[:, 1] - 46.6) < 0.3] = np.array(pal['gd'][1])
            for cx, cy, r in ((-4.4, 37.2, 0.9), (3.8, 44.4, 0.7), (5.2, 36.0, 0.6)):
                dd = np.hypot(u - cx, X[:, 1] - cy)
                col[(dd < r + 0.35) & (dd >= r)] = np.array(pal['tb'][0])
                col[dd < r] = np.array(pal['burn'])
        if nm.startswith('flag_tail') or nm == 'flag':
            col[X[:, 1] < 34.6] = np.array(pal['gd'][1]) if nm == 'flag' else col[X[:, 1] < 34.6]
        if nm.startswith('cape'):
            col[X[:, 1] < 12.0] = np.array(pal['gd'][2]) if nm == 'cape' else col[X[:, 1] < 12.0]
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import bstd_gen as G
    tiles = []
    F = G.build()
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 4.0, (1024, 1024))
        row = [K.render(F, yaw, pit, (360, 460), 6.8, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((-30, 10), (150, 10))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (730 * 3, 490), (20, 22, 30, 255))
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/bone_standard_mesh_pal_1204.png'))
