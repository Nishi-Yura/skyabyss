# -*- coding: utf-8 -*-
"""影の竹馬のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/shst_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め前・斜め後ろ）
胴と布は紫がかった影の黒、布の裾ほど暗い。脚は青い艶の黒硝子で、縁と脛の前に明るい艶の線。
仮面と膝の輪は月の銀で縁が白い。光る所は仮面の真ん中の星の一筋（淡い金）だけ。背の真ん中に小さな銀の三日月（上と下の両面）。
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
    1: dict(name='1 紫の影・青い艶の黒硝子・月の銀・淡い金の星（12/05 skinkit）',
            sh=[(12, 10, 20), (18, 14, 28), (28, 22, 42), (40, 32, 58), (56, 46, 80)],
            gs=[(8, 10, 18), (14, 18, 30), (22, 28, 46), (34, 44, 70), (56, 74, 110)], shine=(110, 140, 190),
            sv=[(96, 102, 116), (130, 138, 152), (168, 176, 190), (204, 210, 222), (240, 244, 250)], crater=(110, 116, 130),
            gl=(255, 230, 150)),
}


def _rgba(col):
    return np.concatenate([col, np.full((len(col), 1), 255)], 1).astype(np.uint8)


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'sh'
        nm = p.name
        glow = np.zeros(k, bool)
        gl = np.array(pal['gl'])
        ramp = pal[mat]
        bias = 0.2 if mat == 'sv' else 0.0
        lv = SK.level(p, X, fi, len(ramp), bias, 1.0)
        lv = np.where(S.rim(d, 0.3), lv + 0.7, lv)
        col = np.array(ramp)[S.q(lv, len(ramp))]
        if mat == 'gs':
            # 黒硝子: 稜に青い艶の線、面の中に斜めの照り 1 本
            col[d < 0.1] = np.array(pal['shine'])
            col[(np.abs(((X[:, 1] + X[:, 0] * 0.6 + X[:, 2] * 0.6) % 7.0) - 3.5) < 0.18) & (d > 0.25)] = np.array(ramp[4])
        if mat == 'sv':
            col[d < 0.1] = np.array(ramp[4])
            if nm == 'mask':
                # 月の面のくぼみ（小さな丸い暗い斑）
                h = np.floor(X * 1.1).astype(int)
                hh = (h[:, 0] * 73856093 ^ h[:, 1] * 19349663 ^ h[:, 2] * 83492791) % 9
                col[(hh == 0) & (d > 0.25)] = np.array(pal['crater'])
        if nm.startswith('rag'):
            col[X[:, 1] < 33.0] = np.array(ramp[0])
            col[(np.abs(((X[:, 0] + X[:, 2]) * 1.3) % 1.8 - 0.9) < 0.1)] = np.array(ramp[0])  # 裂け目の縦の線
        if nm == 'mask' and n[2] < -0.2:
            star = (np.abs(X[:, 0]) < 0.35) & (X[:, 1] > 41.0)
            col[star] = gl
            glow |= star
        if nm == 'hump' and abs(n[1]) > 0.5:
            r = np.hypot(X[:, 0], X[:, 2] - 1.0)
            r2 = np.hypot(X[:, 0] - 0.7, X[:, 2] - 1.4)
            moon = (r < 1.4) & (r2 > 1.2)
            col[moon] = np.array(pal['sv'][3])
        return _rgba(col), glow
    return paint


def pal_sheet(out):
    import shst_gen as G
    tiles = []
    F = G.build()
    prepare(F)
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 3.0, (512, 512))
        row = [K.render(F, yaw, pit, (300, 320), 4.6, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((-30, 8), (150, 20))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (610 * 3, 350), (20, 22, 30, 255))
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/shade_strider_mesh_pal_1204.png'))
