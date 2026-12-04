# -*- coding: utf-8 -*-
"""骸の歩兵のメッシュの絵（12/04）。骸の兵の共通の色（bbow_paint の配色）に、鎖・刃・木・盾の印を足す。

  python -I tools/models/mob/bfoot_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め・後ろ）
鎖帷子は細かい格子（明暗の点）。剣は刃が明るく、刃先に刃こぼれ（暗い欠け）。盾の板は藍に塗った木で、真ん中に金の鐘の印、割れ目 1 本。
前垂れにも金の鐘の印。光る所は目の火だけ。
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402
import bbow_paint as BP  # noqa: E402
from abfl_paint import _lv  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
PICK = 1

_X = {
    'ml': [(40, 38, 36), (60, 56, 52), (84, 78, 72), (110, 104, 96)],
    'st': [(80, 82, 88), (120, 122, 128), (164, 166, 172), (210, 212, 216)],
    'lt': [(52, 36, 24), (74, 52, 34), (96, 70, 46), (120, 90, 62)],
}
PALETTES = {i: dict(_X, **p) for i, p in BP.PALETTES.items()}


def _bell(u, v):
    """金の鐘の印（u, v は印の中心からのずれ、単位はブロックの 1/16）"""
    body = (np.abs(u) < 0.6 + (v + 1.2) * 0.35) & (v > -1.2) & (v < 0.9)
    lip = (np.abs(u) < 1.4) & (np.abs(v + 1.3) < 0.2)
    top = (np.abs(u) < 0.25) & (v >= 0.9) & (v < 1.4)
    return body | lip | top


def painter_for(pal, stage=None):
    base = BP.painter_for(pal, stage)

    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat
        nm = p.name
        if mat not in ('ml', 'st', 'wd', 'lt', 'tb'):
            return base(p, X, n, d, fi)
        glow = np.zeros(k, bool)
        ramp = pal['tb'] if mat == 'wd' else pal[mat]
        lv = np.full(k, _lv(n, len(ramp), 0.0))
        lv = np.where(d < 0.2, lv + 1, lv)
        if mat == 'ml':
            lv = np.where(((np.round(X[:, 0] * 2.5) + np.round(X[:, 1] * 2.5)) % 2) == 0, lv - 1, lv)  # 鎖の目
        if mat == 'st':
            edge = X[:, 2] < p.V[:, 2].min() + 0.35
            lv = np.where(edge, 3, lv)
            chip = edge & ((np.round(X[:, 1] * 1.3) % 3) == 0)
            lv = np.where(chip, 0, lv)  # 刃こぼれ
        if mat == 'lt':
            lv = np.where(((X[:, 1] + X[:, 2]) % 0.9) < 0.28, lv - 1, lv)
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        if nm == 'shield':
            front = n[2] < -0.5
            u, v = X[:, 0] - 6.2, X[:, 1] - 12.9
            col[front & _bell(u, v - 2.5)] = np.array(pal['gd'][2])
            crack = front & (np.abs(u - 1.8 - (v + 1.5) * 0.5) < 0.12) & (v > -4.2) & (v < -1.2)
            col[crack] = np.array(pal['tb'][0])
        if nm == 'tabard':
            front = n[2] < -0.5
            u, v = X[:, 0], X[:, 1] - 10.2
            col[front & _bell(u, v)] = np.array(pal['gd'][2])
        if mat == 'tb' and nm in ('tabard', 'tabard_back'):
            col[X[:, 1] < p.V[:, 1].min() + 0.5] = np.array(pal['gd'][1])
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import bfoot_gen as G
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/bone_footman_mesh_pal_1204.png'))
