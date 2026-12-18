# -*- coding: utf-8 -*-
"""残月の剣守のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/wnbl_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め前・斜め後ろ）
鎧は藍の黒で、板の縁は銀の線。垂れと外套は藍で、垂れの上は銀の縁と縦の縅の線。胸に欠けた月（下弦）の銀の印。
面は銀で、真ん中に縦の黒い一筋。刀身は淡い青白に光り、刃の縁はさらに白い。柄巻きと帯は暗い。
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
RIMMED = ('paul', 'shikoro', 'vamb', 'knee', 'greave', 'breast', 'helm')

PALETTES = {
    1: dict(name='1 藍の黒の鎧・藍の布・銀・青白の刀',
            ar=[(14, 16, 30), (24, 28, 48), (36, 42, 68), (54, 62, 92)],
            cb=[(22, 30, 70), (32, 44, 96), (46, 60, 124), (66, 82, 152)],
            sv=[(120, 126, 140), (168, 174, 188), (206, 212, 222), (236, 240, 246)],
            wr=[(18, 16, 20), (30, 26, 32), (44, 38, 46), (60, 52, 62)],
            bl=(170, 214, 255), bl2=(238, 248, 255), slit=(8, 8, 14)),
    2: dict(name='2 黒の鎧・紫紺の布・金・白の刀',
            ar=[(14, 14, 16), (26, 26, 30), (40, 40, 46), (58, 58, 66)],
            cb=[(40, 22, 60), (56, 32, 84), (74, 46, 108), (96, 64, 136)],
            sv=[(110, 80, 30), (164, 122, 48), (206, 164, 76), (236, 206, 130)],
            wr=[(18, 16, 20), (30, 26, 32), (44, 38, 46), (60, 52, 62)],
            bl=(232, 236, 255), bl2=(255, 255, 255), slit=(8, 8, 14)),
    3: dict(name='3 灰青の鎧・深緑の布・銀・水色の刀',
            ar=[(40, 48, 60), (60, 70, 84), (84, 94, 110), (112, 122, 138)],
            cb=[(18, 44, 40), (26, 62, 56), (38, 82, 74), (56, 106, 96)],
            sv=[(120, 126, 140), (168, 174, 188), (206, 212, 222), (236, 240, 246)],
            wr=[(18, 16, 20), (30, 26, 32), (44, 38, 46), (60, 52, 62)],
            bl=(140, 232, 240), bl2=(230, 255, 255), slit=(8, 8, 14)),
}


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        nm = p.name
        if p.mat == 'bl':
            col = np.tile(np.array(pal['bl']), (k, 1))
            col[d < 0.12] = np.array(pal['bl2'])
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), np.ones(k, bool)
        mat = p.mat if p.mat in pal else 'ar'
        ramp = pal[mat]
        lv = np.full(k, _lv(n, len(ramp), 0.0))
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        if nm.startswith(RIMMED):
            col[d < 0.06] = np.array(pal['sv'][2])
        if nm.startswith('tasset'):
            y1 = p.V[:, 1].max()
            col[X[:, 1] > y1 - 0.9] = np.array(pal['sv'][2])
            ax = 2 if nm in ('tasset_sl', 'tasset_sr') else 0
            col[(np.abs((X[:, ax] * 1.1) % 1.6 - 0.8) < 0.14) & (X[:, 1] < y1 - 0.9)] = np.array(ramp[3])
            col[d < 0.04] = np.array(ramp[0])
        if nm == 'breast' and n[2] < -0.5:
            # 下弦の欠けた月: 円から右上へずらした円を抜く
            c = np.array((0.0, 39.6))
            r1 = np.hypot(X[:, 0] - c[0], X[:, 1] - c[1])
            r2 = np.hypot(X[:, 0] - c[0] - 0.9, X[:, 1] - c[1] - 0.5)
            col[(r1 < 2.2) & (r2 > 1.9)] = np.array(pal['sv'][3])
        if nm == 'face' and n[2] < -0.3:
            col[(np.abs(X[:, 0]) < 0.3) & (X[:, 1] > 47.2) & (X[:, 1] < 51.6)] = np.array(pal['slit'])
            col[(np.abs(X[:, 1] - 52.2) < 0.25)] = np.array(pal['sv'][3])
        if mat == 'sv':
            col[d < 0.05] = np.array(ramp[3])
        if mat == 'cb' and nm.startswith('cape') and nm != 'cape_sh':
            col[d < 0.05] = np.array(ramp[3])
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), np.zeros(k, bool)
    return paint


def pal_sheet(out):
    import wnbl_gen as G
    tiles = []
    F = G.build()
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, (512, 512))
        row = [K.render(F, yaw, pit, (300, 340), 4.4, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((-30, 6), (150, 8))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (610 * 3, 370), (20, 22, 30, 255))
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/waning_blade_mesh_pal_1204.png'))

TEX_STAGES = ('_s1', '_s2')  # 月の段の絵（描き手が段 2・3 で <名前>_s1/_s2.png を読む。今は段で肌を変えない）
