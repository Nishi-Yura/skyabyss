# -*- coding: utf-8 -*-
"""骨拾いのメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/abpk_paint.py pal [<出力.png>]     # 配色 3 案の一覧（形 1・形 3）
骨の層の仲間なので色の系統は骨笛と同じ 3 案（象牙・方解石・洞の黒・熾）。模様は骨笛と変える:
甲は放射の溝（上から見て扇の筋）、束の骨は両端が明るく真ん中が煤ける。形 2・3 は甲の縁の割れ目が光る。
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402
from abfl_paint import PALETTES, _lv  # noqa: E402  骨の層の配色は共通

ROOT = Path(__file__).resolve().parents[3]
PICK = 1


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        import abpk_gen as G
        st = stage or G.STAGE or 1
        k = len(X)
        mat = p.mat if p.mat in pal else 'bn'
        ramp = pal[mat]
        glow = np.zeros(k, bool)
        g = np.array(pal['gl'])
        if mat == 'gl':
            col = g[np.where(d < 0.2, 1, 2)]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        lv = np.full(k, _lv(n, len(ramp), -0.08 * (st - 1)))
        b = G.PIV['body']
        if p.name == 'shell':
            ang = np.arctan2(X[:, 0] - b[0], X[:, 2] - b[2] - 2.0)
            groove = np.abs(((ang * 6.0 / np.pi) % 1.0) - 0.5) > 0.4  # 後ろの点から広がる扇の溝
            lv = np.where(groove & (n[1] > 0.3), lv - 1, lv)
        if mat == 'ca' and p.name.startswith('bone'):
            t = np.linalg.norm(X - p.V.mean(0), axis=1)
            lv = np.where(t < 1.0, lv - 1, lv)  # 束の骨は真ん中が煤ける
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        if st >= 2 and p.name == 'shell':  # 甲の縁の割れ目が光る（左前と右後ろの 2 本）
            for cx, cz in ((-1.4, -1.6), (1.6, 2.0)):
                cr = (np.abs((X[:, 0] - b[0] - cx) * 0.8 - (X[:, 2] - b[2] - cz) * 0.6) < 0.18) & (np.hypot(X[:, 0] - b[0] - cx, X[:, 2] - b[2] - cz) < 1.4)
                col[cr] = g[0]
                glow = glow | cr
        if st >= 3 and p.name.startswith('shard'):
            cut = n[1] < -0.5
            col[cut] = g[0]
            glow = glow | cut
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import abpk_gen as G
    tiles = []
    for key, pal in PALETTES.items():
        row = []
        for st in (1, 3):
            F = G.build(None, st)
            atlas, glow, uvs = K.bake(F, painter_for(pal, st), 8.0, (512, 512))
            row.append(K.render(F, -35, 25, (360, 400), 40.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)))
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/abyss_bone_picker_mesh_pal_1204.png'))
