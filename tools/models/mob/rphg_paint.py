# -*- coding: utf-8 -*-
"""縄の人のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/rphg_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め前・斜め後ろ）
地は黒いタール。巻いた縄は麻の黄土で、斜めのより目（明るい線と暗い溝）。縄の溝の奥はタールの黒が覗く。
結び目は濃い麻で、巻きの横線。頭の俵の前に顔のない暗い裂け目（縦）。手首の結び目は淡い黄の灯り（光る。左右とも）。
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402
import skinkit as S  # noqa: E402
SK = None


def prepare(parts):
    global SK
    SK = S.Skin(parts)


ROOT = Path(__file__).resolve().parents[3]
PICK = 1
TEX_STAGES = ('_s1', '_s2')  # 月の段の絵（描き手が段 2・3 で <名前>_s1/_s2.png を読む。今は段で肌を変えない）

PALETTES = {
    1: dict(name='1 黒いタールの体・麻の縄・濃い麻の結び目・手首の灯り',
            rp=[(104, 82, 50), (140, 112, 70), (176, 146, 96), (206, 180, 128), (228, 208, 160)],
            kn=[(58, 42, 26), (80, 60, 36), (104, 80, 50), (132, 104, 66), (160, 130, 88)],
            tr=[(10, 9, 10), (18, 16, 18), (28, 26, 30), (44, 42, 48), (92, 92, 104)],
            slit=(2, 2, 3), gl=(255, 236, 160), gl2=(255, 252, 230)),
}


def _rgba(col):
    return np.concatenate([col, np.full((len(col), 1), 255)], 1).astype(np.uint8)


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'rp'
        nm = p.name
        glow = np.zeros(k, bool)
        if mat == 'gl':
            col = np.tile(np.array(pal['gl']), (k, 1))
            col[d > 0.3] = np.array(pal['gl2'])
            col[np.abs((X[:, 1] * 1.6) % 1.0 - 0.5) > 0.42] = np.array(pal['kn'][2])  # 灯りに巻いた縄
            return _rgba(col), np.ones(k, bool)
        ramp = pal[mat]
        lv = SK.level(p, X, fi, len(ramp), bias=0.1, ao_w=1.1)
        if mat != 'tr':
            lv = np.where(S.rim(d, 0.35), lv + 0.6, lv)
        col = np.array(ramp)[S.q(lv, len(ramp))]
        if mat in ('rp', 'kn'):
            # 縄の撚り（斜めの筋）: 暗い溝と明るい山
            w = (X[:, 1] * 1.0 + X[:, 0] * 0.45 + X[:, 2] * 0.45) % 1.2
            col[w < 0.26] = np.array(ramp[0])
            col[(w > 0.6) & (w < 0.78) & (lv > 1.5)] = np.array(ramp[4])
        if mat == 'tr':
            nrm = SK.normal(p, X, fi)
            wet = (nrm[:, 1] > 0.55) & (nrm[:, 2] < 0.1)  # 濡れたタールの照り（上を向いた所に細く）
            col[wet & (((X[:, 0] * 1.3 + X[:, 2]) % 2.2) < 0.5)] = np.array(ramp[4])
            drip = (np.abs(((X[:, 0] * 2.0 + X[:, 2] * 2.0) % 3.1) - 1.5) < 0.16) & (nrm[:, 1] < 0.2)  # 垂れる筋
            col[drip] = np.array(ramp[2])
        if nm == 'bale':
            fr = (X[:, 2] < -2.0) & (np.abs(X[:, 0]) < 0.5) & (X[:, 1] > 24.6) & (X[:, 1] < 28.6)
            col[fr] = np.array(pal['slit'])  # 顔のない縦の裂け目
        return _rgba(col), glow
    return paint


def pal_sheet(out):
    import rphg_gen as G
    tiles = []
    F = G.build()
    prepare(F)
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 3.0, (512, 512))
        row = [K.render(F, yaw, pit, (300, 380), 6.4, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((-30, 8), (150, 10))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (610 * 3, 410), (20, 22, 30, 255))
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/rope_hanger_mesh_pal_1204.png'))
