# -*- coding: utf-8 -*-
"""肋の番のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/rguard_paint.py pal [<出力.png>]     # 配色 3 案の一覧（形 1・形 3）
骨の層の仲間なので色の系統は骨笛と同じ 3 案。模様は骨笛と変える: 肋は外の面が明るく内が煤ける、盾は縁が一段暗い帯と
中心から放射の溝。檻の中は洞の黒。段 2 は肋と盾に光る割れ目、段 3 は背骨が光る。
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
        import rguard_gen as G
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
        hot = np.zeros(k, bool)
        if p.name.startswith('rib'):
            out = (X[:, 0] * n[0] + X[:, 2] * n[2]) > 0  # 外を向く面は明るく、内は煤ける
            lv = np.where(out, lv, lv - 1)
            if st >= 2:  # 肋の横の一番張った所に縦の割れ目
                hot = (np.abs(np.abs(X[:, 0]) - np.abs(p.V[:, 0]).max() * 0.97) < 0.22) & (n[2] < 0.3)
        if p.name.startswith(('shield', 'shieldf')):
            lv = np.where(d < 0.35, lv - 1, lv)  # 縁の帯
            c = p.V.mean(0)
            ang = np.arctan2(X[:, 1] - c[1], X[:, 0] - c[0])
            groove = np.abs(((ang * 5.0 / np.pi) % 1.0) - 0.5) > 0.44
            lv = np.where(groove & (n[2] < -0.5), lv - 1, lv)
            if st >= 2:
                hot = hot | ((np.abs((X[:, 0] - c[0]) * 0.7 + (X[:, 1] - c[1]) * 0.3 - 0.6) < 0.2) & (n[2] < -0.5))
        if mat == 'bn' and p.name.split('_')[-1] in ('u', 't', 's', 'f0', 'f1'):
            ring = (np.linalg.norm(X - p.V[0], axis=1) % 2.0) < 0.35  # 手足の骨の節の輪
            lv = np.where(ring, lv - 1, lv)
        if st >= 3 and p.name in ('spine', 'skull', 'skulltop'):
            if p.name == 'spine':
                hot = hot | (n[2] > 0.3) & ((X[:, 1] % 1.8) < 0.6)  # 背骨の節の間が光る
            elif p.name == 'skull':
                hot = hot | (n[1] > 0.6) & (X[:, 1] > p.V[:, 1].max() - 0.9) & (X[:, 2] > -4.0)  # 割れ口だけ（鼻先の上まで光らせない）
            else:
                hot = hot | (n[1] < -0.6)
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        col[hot] = g[0]
        glow = glow | hot
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import rguard_gen as G
    tiles = []
    for key, pal in PALETTES.items():
        row = []
        for st in (1, 3):
            F = G.build(None, st)
            atlas, glow, uvs = K.bake(F, painter_for(pal, st), 4.0, (1024, 1024))
            row.append(K.render(F, -30, 10, (360, 400), 8.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)))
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/abyss_rib_guard_mesh_pal_1204.png'))
