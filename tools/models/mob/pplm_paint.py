# -*- coding: utf-8 -*-
"""巡礼者の羽のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/pplm_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め前・斜め後ろ）
羽は雲の白で、先の 3 割が灰、真ん中に淡い金の軸の線 1 本、縁は藤色の線。前縁の骨・輪・鈴は淡い金で縁は暗い金。
鎖と釘は灰青の鉄。札は雲の白に紫黒の字（縦の短い線 3 本）。光るのは付け根の珠だけ（真ん中が白）。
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
ATLAS = (1024, 1024)

PALETTES = {
    1: dict(name='1 雲の白・灰の先・淡い金・朝の光',
            fe=[(196, 190, 210), (222, 218, 232), (240, 238, 244), (252, 250, 250)], tip=[(150, 150, 166), (176, 176, 190)], edge=(176, 164, 200),
            gd=[(170, 130, 60), (206, 168, 84), (232, 202, 120), (248, 228, 168)],
            ir=[(52, 60, 76), (72, 82, 100), (96, 108, 128), (124, 136, 156)],
            pp=[(220, 214, 200), (236, 232, 220), (246, 244, 236), (252, 252, 248)], ink=(44, 26, 56),
            gl=[(255, 226, 150), (255, 252, 230)]),
    2: dict(name='2 灰の羽・黒い先・白金・青い光',
            fe=[(140, 146, 160), (170, 176, 190), (196, 202, 214), (220, 224, 234)], tip=[(50, 54, 66), (70, 74, 88)], edge=(110, 116, 140),
            gd=[(170, 176, 186), (200, 206, 216), (226, 230, 238), (246, 248, 252)],
            ir=[(30, 32, 40), (44, 46, 56), (62, 64, 76), (84, 86, 100)],
            pp=[(220, 214, 200), (236, 232, 220), (246, 244, 236), (252, 252, 248)], ink=(20, 20, 30),
            gl=[(160, 220, 255), (235, 250, 255)]),
    3: dict(name='3 白い羽・朱の先・金・朱の光',
            fe=[(206, 196, 190), (228, 220, 214), (244, 238, 234), (254, 250, 248)], tip=[(200, 90, 60), (226, 120, 84)], edge=(210, 150, 130),
            gd=[(170, 130, 60), (206, 168, 84), (232, 202, 120), (248, 228, 168)],
            ir=[(60, 40, 36), (80, 54, 48), (104, 72, 64), (130, 94, 84)],
            pp=[(220, 214, 200), (236, 232, 220), (246, 244, 236), (252, 252, 248)], ink=(90, 20, 20),
            gl=[(255, 170, 110), (255, 236, 210)]),
}


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'fe'
        nm = p.name
        glow = np.zeros(k, bool)
        if mat == 'gl':
            c = p.V.mean(0)
            r = np.linalg.norm(X - c, axis=1)
            col = np.array(pal['gl'])[np.where(r < 2.0, 1, 0)]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        ramp = pal[mat]
        lv = np.full(k, _lv(n, len(ramp), 0.0))
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        if mat == 'fe':
            # 根から先への割合（羽の板の 1 本目の点 = 根、最後 = 先）
            v0 = p.V[: max(1, len(p.V) // 3)].mean(0)
            v1 = p.V[-max(1, len(p.V) // 3):].mean(0)
            ax = v1 - v0
            L = max(np.linalg.norm(ax), 1e-3)
            t = (X - v0) @ (ax / L) / L
            col[t > 0.8] = np.array(pal['tip'][min(1, int(np.median(lv)) // 2)])
            # 軸の線: 根から先への線からの距離
            perp = (X - v0) - np.outer((X - v0) @ (ax / L), ax / L)
            dist = np.linalg.norm(perp, axis=1)
            col[(dist < 0.28) & (t < 0.85)] = np.array(pal['gd'][2])
            col[d < 0.12] = np.array(pal['edge'])
        if mat in ('gd', 'ir'):
            col[d < 0.08] = np.array(ramp[0])
        if mat == 'pp':
            c = p.V.mean(0)
            for dx in (-0.6, 0.0, 0.6):
                col[(np.abs(X[:, 0] - c[0] - dx) < 0.16) & (np.abs(X[:, 1] - c[1]) < 1.2)] = np.array(pal['ink'])
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import pplm_gen as G
    tiles = []
    F = G.build()
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, ATLAS)
        row = [K.render(F, yaw, pit, (300, 320), 3.0, (-14, 42, 0), atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((-20, 8), (160, 10))]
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/pilgrim_plume_mesh_pal_1204.png'))

TEX_STAGES = ('_s1', '_s2')  # 月の段の絵（描き手が段 2・3 で <名前>_s1/_s2.png を読む。今は段で肌を変えない）
