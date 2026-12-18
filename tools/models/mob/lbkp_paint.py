# -*- coding: utf-8 -*-
"""最後の鐘守のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/lbkp_paint.py pal [<出力.png>]     # 配色 3 案の一覧（前・斜め後ろ）
「雲の喪章」: 外套は雲の白から下へ深い灰青へ段で沈む（高さで 1 段ずつ）。裾の上に深い灰青の雲の紋（渦の弧の帯）、縦の襞の線。
帯・垂れ布・笠は深い灰青で、垂れ布の裾に雲の白の細い線。木（枠・撞木の柄）は深い灰青で木目の縦線、金物は灰で縁が明るく、
大鐘の胴に横の帯 2 本と銘の四角。光る所は大鐘の舌だけ（白、真ん中が明るい）。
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

_C = {'dk': [(10, 12, 18), (16, 18, 26)]}

PALETTES = {
    1: dict(_C, name='1 雲の白・深い灰青・灰の金物・白い舌',
            cl=[(150, 158, 174), (184, 190, 204), (212, 216, 226), (236, 238, 244)], fold=(132, 140, 158),
            ft=[(30, 38, 56), (42, 52, 74), (56, 68, 94), (72, 86, 116)], cloud=(206, 212, 224),
            wd=[(34, 40, 54), (46, 54, 70), (60, 70, 88), (76, 88, 108)],
            mt=[(96, 100, 108), (124, 128, 136), (152, 156, 164), (182, 186, 192)],
            gl=[(230, 240, 255), (255, 255, 255)]),
    2: dict(_C, name='2 生成り・墨・青銅・淡い金の舌',
            cl=[(160, 150, 130), (192, 184, 164), (218, 212, 194), (240, 236, 222)], fold=(140, 130, 112),
            ft=[(22, 22, 26), (32, 32, 38), (44, 44, 52), (58, 58, 68)], cloud=(210, 204, 186),
            wd=[(40, 30, 24), (54, 42, 32), (70, 56, 44), (88, 72, 56)],
            mt=[(70, 84, 66), (92, 108, 86), (116, 134, 108), (144, 162, 134)],
            gl=[(255, 236, 170), (255, 252, 230)]),
    3: dict(_C, name='3 灰紫の雲・紺・黒い鉄・青白い舌',
            cl=[(130, 126, 150), (160, 156, 180), (188, 184, 206), (214, 212, 230)], fold=(112, 108, 134),
            ft=[(18, 20, 46), (26, 30, 64), (36, 42, 84), (48, 56, 106)], cloud=(190, 188, 212),
            wd=[(24, 22, 34), (34, 32, 46), (46, 44, 60), (60, 58, 76)],
            mt=[(50, 52, 60), (68, 70, 80), (88, 90, 102), (112, 114, 128)],
            gl=[(170, 220, 255), (240, 250, 255)]),
}


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'cl'
        nm = p.name
        glow = np.zeros(k, bool)
        if mat == 'gl':
            c = p.V.mean(0)
            r = np.hypot(X[:, 0] - c[0], X[:, 2] - c[2])
            col = np.array(pal['gl'])[np.where(r < 0.7, 1, 0)]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        ramp = pal[mat]
        lv = np.full(k, _lv(n, len(ramp), 0.0))
        if mat == 'dk':
            lv = np.zeros(k, int)
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        if mat == 'cl':
            if nm == 'cloak':
                # 高さで下へ沈む段（裾ほど暗い）
                drop = np.where(X[:, 1] < 14.0, 2, np.where(X[:, 1] < 24.0, 1, 0))
                col = np.array(ramp)[np.clip(lv - drop, 0, len(ramp) - 1)]
                ang = np.arctan2(X[:, 0], -X[:, 2])
                fold = (np.abs(((ang * 16 / np.pi) % 2.0) - 1.0) < 0.1) & (X[:, 1] < 37.0)
                col[fold] = np.array(pal['fold'])
                # 裾の雲の紋（弧が並ぶ帯）
                u = ang * 7.0 / np.pi
                edge = 10.2 + 1.1 * np.abs(np.sin(u * np.pi))
                col[X[:, 1] < edge] = np.array(pal['ft'][1])
                col[np.abs(X[:, 1] - edge) < 0.2] = np.array(pal['ft'][3])
                col[np.abs(X[:, 1] - 13.0) < 0.2] = np.array(pal['ft'][1])
            if nm.startswith('sleeve'):
                col[X[:, 1] < 34.0] = np.array(ramp[max(0, int(lv[0]) - 1)])
        if mat == 'ft':
            if nm == 'veil':
                col[np.abs(X[:, 1] - (54.2 if X[:, 1].min() > 52 else 51.4)) < 0.2] = np.array(pal['cloud'])
            if nm == 'hat':
                col[np.abs(X[:, 1] - 62.1) < 0.18] = np.array(pal['cloud'])
            col[d < 0.1] = np.array(ramp[3])
        if mat == 'wd':
            col[np.abs(((X[:, 0] + X[:, 2]) * 1.3 % 1.6) - 0.8) < 0.08] = np.array(ramp[0])
            col[d < 0.1] = np.array(ramp[3])
        if mat == 'mt':
            if nm == 'bell':
                col[(np.abs(X[:, 1] - 44.0) < 0.3) | (np.abs(X[:, 1] - 54.0) < 0.3)] = np.array(ramp[0])
                plate = (np.abs(X[:, 1] - 49.0) < 2.4) & (np.abs(X[:, 0]) < 1.6) & (X[:, 2] > 12.0)
                col[plate] = np.array(ramp[3])
                col[plate & ((np.abs(np.abs(X[:, 0]) - 1.6) < 0.25) | (np.abs(np.abs(X[:, 1] - 49.0) - 2.4) < 0.25))] = np.array(ramp[0])
            col[d < 0.12] = np.array(ramp[3])
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import lbkp_gen as G
    tiles = []
    F = G.build()
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, ATLAS)
        row = [K.render(F, yaw, pit, (300, 400), 4.6, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((-25, 8), (150, 12))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (610 * 3, 430), (20, 22, 30, 255))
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/last_bellkeeper_mesh_pal_1204.png'))

TEX_STAGES = ('_s1', '_s2')  # 月の段の絵（描き手が段 2・3 で <名前>_s1/_s2.png を読む。今は段で肌を変えない）
