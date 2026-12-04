# -*- coding: utf-8 -*-
"""灯蛾のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/lmth_paint.py pal [<出力.png>]     # 配色 3 案の一覧（上・斜め後ろ）
毛は白〜灰青で、短い毛の筋（斜めの細い線）。腹は節の暗い輪。翅は淡い灰青で縁が白金、前翅の真ん中に灯の紋（白金の輪と中の点）、
後翅に細い同心の筋。複眼は暗い灰青で上が明るい。白金は縁が明るい。光る所は腹の先の灯籠の灯だけ（真ん中が明るい）。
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
    1: dict(name='1 白い毛・白金の翅に灯台のレンズの輪・暗い縁・暖かい灯',
            fu=[(130, 140, 160), (164, 174, 192), (200, 206, 220), (228, 232, 240), (248, 249, 252)], hair=(120, 130, 150),
            wg=[(150, 160, 180), (182, 190, 206), (210, 216, 228), (232, 236, 244), (248, 250, 252)],
            band=[(44, 52, 74), (64, 74, 100)], spot=(236, 240, 248),
            au=[(150, 118, 56), (190, 156, 80), (222, 190, 112), (244, 220, 150), (252, 240, 196)],
            ey=[(24, 30, 44), (52, 62, 84)], gl=[(255, 210, 120), (255, 248, 220)]),
}


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'fu'
        nm = p.name
        glow = np.zeros(k, bool)
        if mat == 'gl':
            c = p.V.mean(0)
            r = np.hypot(X[:, 0] - c[0], X[:, 1] - c[1])
            col = np.array(pal['gl'])[np.where(r < 0.5, 1, 0)]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        ramp = pal[mat]
        if mat == 'ey':
            col = np.array(ramp)[np.where(n[1] > 0.3, 1, 0) * np.ones(k, int)]
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        lv = SK.level(p, X, fi, len(ramp), bias=0.15, ao_w=0.8)
        lv = np.where(S.rim(d, 0.15), lv + 0.7, lv)
        col = np.array(ramp)[S.q(lv, len(ramp))]
        if mat == 'fu':
            if nm == 'abdomen':
                col[np.abs(((X[:, 2] - 2.6) % 1.5) - 0.75) < 0.16] = np.array(pal['hair'])
            elif nm.startswith('ruff'):
                col[d < 0.2] = np.array(ramp[4])
        if mat == 'wg':
            ax = np.abs(X[:, 0])
            up = n[1] > 0
            if nm.startswith('fore'):
                r = np.hypot(ax - 0.9, X[:, 2] + 0.6)
                ang = np.arctan2(X[:, 2] + 0.6, ax - 0.9)
                for rr in (4.4, 7.2):  # 灯台のレンズの輪（金）
                    col[np.abs(r - rr) < 0.32] = np.array(pal['au'][3])
                for a0 in (-0.55, -0.15, 0.25):  # 根から放つ金の翅脈
                    col[(np.abs(ang - a0) < 0.035) & (r < 10.0)] = np.array(pal['au'][2])
                outer = r > 10.0
                col[outer] = np.array(pal['band'])[np.where(up[None] if np.ndim(up) == 0 else up, 1, 0) * np.ones(k, int)][outer]
                sp = outer & (np.abs(((ang + 1.2) % 0.42) - 0.21) < 0.07) & (np.abs(r - 11.4) < 0.5)
                col[sp] = np.array(pal['spot'])
            else:
                r = np.hypot(ax - 4.4, X[:, 2] - 5.6)  # 後翅の目玉（金の輪に暗い芯）
                col[np.abs(r - 1.3) < 0.3] = np.array(pal['au'][3])
                col[r < 0.7] = np.array(pal['band'][0])
                col[X[:, 2] > 9.0] = np.array(pal['band'][1])
            col[d < 0.14] = np.array(pal['au'][3])
        if mat == 'au':
            col[d < 0.12] = np.array(ramp[4])
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import lmth_gen as G
    tiles = []
    F = G.build()
    prepare(F)
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, (512, 512))
        row = [K.render(F, yaw, pit, (300, 260), 10.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((-25, 45), (150, 30))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (610 * 3, 290), (20, 22, 30, 255))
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/lamp_moth_mesh_pal_1204.png'))
