# -*- coding: utf-8 -*-
"""骨負いのメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/bhaul_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め・後ろ）
苔の毛はオリーブ（苔這いの青緑とは分ける）で、毛の筋（縦の暗い線）と、房の先は 1 段明るい。毛の奥（下向きの面）は濃い。
鼻づらは茶、蹄と鼻は黒っぽい。目は黒に白い光の点 1 つ。籠は明るい木で編み目（横の段と縦の目が交互）。帯は革で縁が明るい。骨は象牙。光る所はない。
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
    'hf': [(24, 20, 18), (38, 32, 28), (54, 46, 40), (72, 62, 54)],
    'ey': [(8, 8, 10), (14, 14, 18)],
    'le': [(60, 40, 26), (84, 58, 38), (108, 76, 50), (134, 98, 66)],
    'bn': [(150, 140, 112), (184, 176, 146), (212, 206, 180), (234, 230, 210)],
}

PALETTES = {
    1: dict(_C, name='1 オリーブの苔・茶の鼻・明るい籠',
            ms=[(46, 52, 22), (66, 74, 32), (90, 100, 44), (118, 128, 60)],
            mz=[(76, 50, 32), (100, 68, 44), (126, 88, 58), (150, 110, 76)],
            wk=[(120, 88, 48), (156, 120, 70), (190, 154, 96), (216, 184, 124)]),
    2: dict(_C, name='2 枯れ草の黄土・灰の鼻・暗い籠',
            ms=[(84, 70, 34), (112, 96, 48), (142, 124, 66), (170, 152, 88)],
            mz=[(70, 66, 62), (94, 88, 82), (118, 112, 104), (140, 134, 126)],
            wk=[(70, 50, 30), (94, 68, 42), (120, 90, 58), (146, 112, 74)]),
    3: dict(_C, name='3 深い苔の緑・赤茶の鼻・白っぽい籠',
            ms=[(28, 46, 26), (40, 64, 36), (56, 86, 48), (76, 110, 62)],
            mz=[(96, 50, 34), (124, 68, 46), (150, 88, 60), (174, 110, 78)],
            wk=[(150, 136, 104), (180, 166, 132), (206, 194, 160), (228, 218, 188)]),
}


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'ms'
        nm = p.name
        glow = np.zeros(k, bool)
        ramp = pal[mat]
        if mat == 'ey':
            col = np.array(ramp)[np.zeros(k, int)]
            hi = (n[1] > 0.3) & (n[2] < -0.3)
            col[hi] = np.array((230, 230, 220))
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        lv = np.full(k, _lv(n, len(ramp), 0.0))
        lv = np.where(d < 0.2, lv + 1, lv)
        if mat == 'ms':
            # 毛の筋: 横へ 0.8 ごとの縦の暗い線。下向きの面は 1 段暗い。房の先は明るい
            stripe = ((X[:, 0] * 1.25 + X[:, 2] * 1.25) % 1.0) < 0.22
            lv = np.where(stripe, lv - 1, lv)
            lv = np.where(n[1] < -0.4, lv - 1, lv)
            if nm.startswith(('fr', 'bib', 'forelock', 'tail')) or nm.endswith('_fur'):
                lo = X[:, 1] < p.V[:, 1].min() + 0.9
                lv = np.where(lo, lv + 1, lv)
        if mat == 'wk':
            row = (np.floor(X[:, 1] / 0.75) % 2).astype(int)
            ang = np.arctan2(X[:, 2] - p.V[:, 2].mean(), X[:, 0] - p.V[:, 0].mean())
            colm = (np.floor(ang / (np.pi / 8)) % 2).astype(int)
            lv = np.where(row ^ colm, lv - 1, lv)
            lv = np.where((X[:, 1] / 0.75) % 1.0 < 0.18, lv - 1, lv)
        if mat == 'le':
            lv = np.where(np.abs(X[:, 2] - p.V[:, 2].mean()) > 0.28, lv + 1, lv)
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import bhaul_gen as G
    tiles = []
    F = G.build()
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 4.0, (1024, 1024))
        row = [K.render(F, yaw, pit, (360, 360), 9.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((-35, 12), (145, 12))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (730 * 3, 390), (20, 22, 30, 255))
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/bone_hauler_mesh_pal_1204.png'))
