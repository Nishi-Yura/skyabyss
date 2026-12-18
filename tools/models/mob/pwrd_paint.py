# -*- coding: utf-8 -*-
"""羽の番人のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/pwrd_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め前・斜め後ろ）
鎧の板は暗めの金で、胸と草摺に横・縦の板の継ぎ目（暗い線）。縁と飾りは淡い金で縁は暗い金。
兜の前に横の切れ目 1 本（朝の光、光る）。羽は雲の白で先の 2 割が灰、真ん中に軸の線、縁は藤色の線。
下の布は紫がかった灰。槍の柄は木の茶で木目の線。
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

PALETTES = {
    1: dict(name='1 暗い金の板・淡い金・白い羽・朝の光',
            pl=[(132, 100, 52), (166, 128, 66), (196, 156, 84), (220, 182, 108)],
            gd=[(176, 138, 64), (210, 172, 90), (236, 206, 128), (250, 232, 176)],
            fe=[(196, 190, 210), (222, 218, 232), (240, 238, 244), (252, 250, 250)], tip=(160, 160, 176), edge=(176, 164, 200),
            ud=[(64, 56, 76), (82, 72, 96), (102, 90, 118), (122, 110, 140)],
            wd=[(96, 64, 40), (120, 82, 52), (146, 102, 66), (170, 122, 82)],
            dk=(70, 48, 22), gl=[(255, 214, 130), (255, 250, 220)]),
    2: dict(name='2 白金の板・金・白い羽・青い光',
            pl=[(150, 156, 168), (180, 186, 198), (208, 212, 222), (230, 234, 242)],
            gd=[(176, 138, 64), (210, 172, 90), (236, 206, 128), (250, 232, 176)],
            fe=[(196, 200, 214), (222, 226, 236), (240, 242, 248), (252, 252, 254)], tip=(130, 140, 170), edge=(150, 160, 200),
            ud=[(40, 46, 66), (54, 62, 86), (70, 80, 108), (88, 100, 130)],
            wd=[(80, 60, 46), (102, 78, 60), (126, 98, 78), (150, 118, 96)],
            dk=(70, 76, 92), gl=[(150, 220, 255), (235, 250, 255)]),
    3: dict(name='3 金の板・朱の布・白い羽・朱の光',
            pl=[(150, 112, 48), (188, 144, 62), (220, 176, 84), (242, 206, 118)],
            gd=[(196, 190, 176), (222, 216, 202), (240, 236, 224), (252, 250, 242)],
            fe=[(206, 196, 190), (228, 220, 214), (244, 238, 234), (254, 250, 248)], tip=(200, 120, 90), edge=(210, 150, 130),
            ud=[(110, 36, 32), (138, 48, 42), (164, 64, 54), (188, 84, 70)],
            wd=[(84, 56, 34), (106, 72, 44), (130, 90, 56), (152, 110, 70)],
            dk=(80, 50, 20), gl=[(255, 160, 100), (255, 232, 200)]),
}


def painter_for(pal, stage=None):
    import pwrd_gen as G

    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'pl'
        nm = p.name
        glow = np.zeros(k, bool)
        if mat == 'gl':
            col = np.tile(np.array(pal['gl'][1]), (k, 1))
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        ramp = pal[mat]
        lv = np.full(k, _lv(n, len(ramp), 0.0))
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        dk = np.array(pal['dk'])
        if mat == 'fe':
            v0 = p.V[: max(1, len(p.V) // 3)].mean(0)
            v1 = p.V[-max(1, len(p.V) // 3):].mean(0)
            ax = v1 - v0
            L = max(np.linalg.norm(ax), 1e-3)
            t = (X - v0) @ (ax / L) / L
            if not nm.startswith('mantle_root'):
                col[t > 0.8] = np.array(pal['tip'])
                perp = (X - v0) - np.outer((X - v0) @ (ax / L), ax / L)
                col[(np.linalg.norm(perp, axis=1) < 0.24) & (t < 0.82)] = np.array(pal['gd'][2])
            col[d < 0.12] = np.array(pal['edge'])
        if mat == 'pl':
            col[d < 0.1] = dk
            if nm == 'breast':
                col[(np.abs(((X[:, 1] - 17.6) % 2.6) - 1.3) > 1.18) & (X[:, 1] < 27.5)] = dk
            if nm == 'skirt':
                ang = np.arctan2(X[:, 0], -X[:, 2])
                col[np.abs(((ang * 8 / np.pi) % 2.0) - 1.0) > 0.9] = dk
            if nm == 'helm' and n[2] < -0.35:
                sl = np.abs(X[:, 1] - G.SLIT_Y) < 0.36
                col[sl] = np.array(pal['gl'][0])
                col[sl & (np.abs(X[:, 0]) < 1.0)] = np.array(pal['gl'][1])
                glow |= sl
                col[(np.abs(X[:, 1] - G.SLIT_Y) >= 0.36) & (np.abs(X[:, 1] - G.SLIT_Y) < 0.6)] = dk
            if nm == 'crescent':
                c = p.V.mean(0)
                col[np.abs(np.linalg.norm(X - c, axis=1) % 2.2 - 1.1) > 1.0] = np.array(ramp[1])
        if mat == 'gd':
            col[d < 0.08] = np.array(ramp[0])
        if mat == 'wd':
            col[np.abs(((X[:, 1] * 1.7 + X[:, 2] * 0.5) % 1.6) - 0.8) < 0.12] = np.array(ramp[0])
        if mat == 'ud':
            col[d < 0.1] = np.array(ramp[0])
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import pwrd_gen as G
    tiles = []
    F = G.build()
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.5, (512, 512))
        row = [K.render(F, yaw, pit, (300, 330), 6.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((-30, 8), (150, 12))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (610 * 3, 360), (20, 22, 30, 255))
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/plume_warden_mesh_pal_1204.png'))

TEX_STAGES = ('_s1', '_s2')  # 月の段の絵（描き手が段 2・3 で <名前>_s1/_s2.png を読む。今は段で肌を変えない）
