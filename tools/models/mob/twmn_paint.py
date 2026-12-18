# -*- coding: utf-8 -*-
"""落ちる月のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/twmn_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め前・斜め後ろ）
月は生成りの白で、丸い窪み（灰の底と明るい縁）。割れて平らになった面は暗い紫で、縁に光る紫の線。
欠片も割れ口の縁に紫の線。力の芯と糸は紫に光る。時計は古い金で、文字盤は生成りに 12 の刻み（金）。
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
CEN = np.array((0.0, 36.0, 0.0))
N1 = K._unit(np.array((0.75, -0.55, -0.25)))
N2 = K._unit(np.array((-0.6, 0.72, 0.25)))
CRATERS = [K._unit(np.array(v)) for v in ((-0.4, 0.3, -0.85), (0.2, 0.7, -0.6), (-0.8, -0.3, -0.4), (0.5, 0.1, 0.8), (-0.3, -0.6, 0.7),
                                          (0.9, 0.3, 0.1), (-0.2, 0.95, 0.2), (0.1, -0.9, -0.3))]
CR_R = (0.22, 0.14, 0.18, 0.25, 0.16, 0.12, 0.15, 0.2)

PALETTES = {
    1: dict(name='1 生成りの月・暗い紫の割れ口・紫の光・古い金',
            mn=[(146, 138, 120), (190, 182, 160), (222, 216, 196), (242, 238, 224)],
            gd=[(102, 67, 18), (160, 115, 35), (211, 169, 69), (248, 224, 138)],
            dl=[(200, 190, 166), (222, 214, 192), (236, 230, 212), (246, 242, 230)],
            cut=(46, 26, 70), pf=(170, 110, 240), pf2=(232, 206, 255), crater=(160, 152, 134)),
    2: dict(name='2 青白い月・藍の割れ口・青の光・銀',
            mn=[(130, 140, 156), (172, 182, 198), (208, 216, 228), (234, 240, 248)],
            gd=[(96, 102, 112), (140, 146, 156), (186, 192, 200), (228, 232, 238)],
            dl=[(190, 198, 210), (212, 220, 230), (230, 236, 242), (244, 248, 252)],
            cut=(20, 30, 66), pf=(110, 170, 255), pf2=(214, 236, 255), crater=(140, 150, 166)),
    3: dict(name='3 灰の月・黒い割れ口・赤紫の光・金',
            mn=[(100, 98, 96), (140, 138, 134), (176, 174, 170), (206, 204, 200)],
            gd=[(102, 67, 18), (160, 115, 35), (211, 169, 69), (248, 224, 138)],
            dl=[(200, 190, 166), (222, 214, 192), (236, 230, 212), (246, 242, 230)],
            cut=(24, 14, 24), pf=(230, 90, 180), pf2=(255, 200, 236), crater=(112, 110, 106)),
}


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        nm = p.name
        if p.mat == 'pf':
            col = np.tile(np.array(pal['pf']), (k, 1))
            col[d < 0.1] = np.array(pal['pf2'])
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), np.ones(k, bool)
        mat = p.mat if p.mat in pal else 'mn'
        ramp = pal[mat]
        lv = np.full(k, _lv(n, len(ramp), 0.0))
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        glow = np.zeros(k, bool)
        if nm.startswith('moon_'):
            cut = max(abs(np.dot(n, N1)), abs(np.dot(n, N2))) > 0.97
            if cut:
                col[:] = np.array(pal['cut'])
                col[d < 0.06] = np.array(pal['pf'])
                glow |= d < 0.06
            else:
                q = X - CEN
                q = q / (np.linalg.norm(q, axis=1, keepdims=True) + 1e-9)
                for c, r in zip(CRATERS, CR_R):
                    a = np.arccos(np.clip(q @ c, -1, 1))
                    col[(a < r) & (a > r * 0.72)] = np.array(ramp[3])
                    col[a < r * 0.72] = np.array(pal['crater'])
        if nm.startswith('chip'):
            col[d < 0.08] = np.array(pal['pf'])
            glow |= d < 0.08
        if nm == 'dial' and n[2] < -0.5:
            q = X - np.array((0.0, 36.0, 0.0))
            ang = np.degrees(np.arctan2(q[:, 0], q[:, 1])) % 30.0
            rr = np.hypot(q[:, 0], q[:, 1])
            col[(np.minimum(ang, 30 - ang) < 2.5) & (rr > 6.2) & (rr < 7.8)] = np.array(pal['gd'][2])
            col[(rr > 7.9)] = np.array(pal['gd'][1])
        if mat == 'gd':
            col[d < 0.05] = np.array(ramp[3])
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import twmn_gen as G
    tiles = []
    F = G.build()
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, (512, 512))
        row = [K.render(F, yaw, pit, (300, 340), 5.2, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((-25, 8), (150, 10))]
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/tower_moon_mesh_pal_1204.png'))

TEX_STAGES = ('_s1', '_s2')  # 月の段の絵（描き手が段 2・3 で <名前>_s1/_s2.png を読む。今は段で肌を変えない）
