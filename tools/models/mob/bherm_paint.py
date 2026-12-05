# -*- coding: utf-8 -*-
"""鐘負いの大寄居蟹のメッシュの絵（12/04 夜）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/bherm_paint.py pal [<出力.png>]     # 配色 3 案の一覧
鐘: 緑青の青銅。出っ張り（帯・乳・縁・竜頭）は擦れて地の青銅が出る。下ほど緑青が濃く、潮の白い筋。
蟹: 鮭色の殻、白い粒の点、関節の内は淡い。藤壺は白、イソギンチャクは桃色。光は撞座の芯と鐘の口の縁（水色 1 色）。
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
L = K._unit([-0.45, 0.8, -0.55])
PICK = 1

PALETTES = {
    1: {'name': '1 緑青の鐘・鮭色の蟹・水色の光（今の色）',
        'bz': [(34, 70, 58), (52, 104, 84), (80, 140, 112), (120, 176, 144)],
        'bzr': [(110, 74, 36), (160, 112, 54), (204, 156, 80)],
        'cr': [(110, 44, 40), (156, 70, 60), (196, 102, 86), (226, 140, 120)],
        'sh': [(170, 166, 156), (210, 206, 196), (236, 234, 226)],
        'an': [(150, 60, 110), (196, 96, 150), (232, 140, 186)],
        'sk': [(10, 10, 14), (40, 40, 48)],
        'wd': [(70, 56, 44), (100, 82, 64), (130, 110, 88)],
        'gl': [(120, 240, 230), (180, 252, 244), (236, 255, 252)]},
    2: {'name': '2 黒い鉄の鐘・紫の蟹・金の光',
        'bz': [(30, 30, 36), (48, 48, 56), (70, 70, 80), (98, 98, 110)],
        'bzr': [(90, 70, 40), (130, 104, 60), (170, 140, 84)],
        'cr': [(70, 40, 90), (104, 62, 128), (140, 90, 164), (176, 126, 196)],
        'sh': [(170, 166, 156), (210, 206, 196), (236, 234, 226)],
        'an': [(200, 120, 60), (230, 160, 90), (250, 200, 130)],
        'sk': [(10, 10, 14), (40, 40, 48)],
        'wd': [(70, 56, 44), (100, 82, 64), (130, 110, 88)],
        'gl': [(255, 210, 110), (255, 232, 170), (255, 248, 226)]},
    3: {'name': '3 金の鐘・青い蟹・白い光',
        'bz': [(110, 82, 30), (156, 120, 48), (198, 160, 74), (230, 200, 116)],
        'bzr': [(80, 60, 24), (120, 90, 36), (160, 124, 52)],
        'cr': [(30, 60, 100), (46, 88, 140), (70, 120, 176), (110, 158, 206)],
        'sh': [(170, 166, 156), (210, 206, 196), (236, 234, 226)],
        'an': [(150, 60, 110), (196, 96, 150), (232, 140, 186)],
        'sk': [(10, 10, 14), (40, 40, 48)],
        'wd': [(70, 56, 44), (100, 82, 64), (130, 110, 88)],
        'gl': [(220, 240, 255), (240, 248, 255), (255, 255, 255)]},
}
RAISED = ('band', 'vband', 'nub', 'boss', 'ryuzu', 'ryuzub')


def _lv(n, steps, bias=0.0):
    lum = 0.40 + 0.52 * max(0.0, float(np.dot(n, L))) + 0.10 * float(n[1]) + bias
    return int(np.clip(round(lum * (steps - 1)), 0, steps - 1))


def painter_for(pal):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'cr'
        ramp = pal[mat]
        glow = np.zeros(k, bool)
        if mat == 'gl':
            col = np.array(pal['gl'])[np.where(d < 0.4, 1, 2)]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        lv = np.full(k, _lv(n, len(ramp)))
        fin = np.isfinite(d)
        dm = d[fin].max() if fin.any() else 0.0
        if mat == 'bz':
            raised = any(p.name.startswith(r) for r in RAISED)
            if raised:  # 擦れて地の青銅が出る（上を向く面ほど）
                rr = np.array(pal['bzr'])
                col = np.array(ramp)[np.clip(lv, 0, 3)]
                rub = n[1] > -0.2
                col[rub] = rr[np.clip(lv[rub] - 1, 0, 2)]
                return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
            lv = np.where(X[:, 1] < 10.0, lv - 1, lv)  # 下ほど緑青が濃い
            streak = (np.abs((X[:, 0] * 0.8 + X[:, 2] * 0.5) % 5.0 - 2.5) < 0.3) & (X[:, 1] > 12.0)  # 潮の白い筋（縦）
            col = np.array(ramp)[np.clip(lv, 0, 3)]
            col[streak] = ramp[3]
            if p.name == 'bell' and dm > 0.8:  # 鐘の口の厚い縁は擦れた青銅
                rim = d < 0.35
                col[rim & (n[1] < -0.5)] = pal['bzr'][1]
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        if mat == 'cr':
            dots = ((np.abs((X[:, 0] * 1.1 + X[:, 1] * 0.3) % 2.4 - 1.2) < 0.2) & (np.abs((X[:, 2] * 1.1 - X[:, 1] * 0.4) % 2.4 - 1.2) < 0.2)) & (n[1] > -0.3)
            lv = np.where(n[1] < -0.5, lv + 1, lv)  # 腹側・関節の内は淡い
            col = np.array(ramp)[np.clip(lv, 0, 3)]
            col[dots] = pal['sh'][2]
            # 12/05: 背（上を向く面）は 1 段濃く、脚と腕は関節ごとに暗い帯（箱の寄せ集めに見せず、節のある一つの体に）
            top = n[1] > 0.45
            col[top & ~dots] = np.array(ramp)[np.clip(lv[top & ~dots] - 1, 0, 3)]
            if p.bone.startswith('legs') or p.name.endswith('_arm'):
                t = np.linalg.norm(X - p.V[0], axis=1)
                band = (t % 7.0) < 0.9
                col[band] = pal['cr'][0]
            if p.name == 'ceph':  # 頭胸甲の溝（横の V）と縁の暗い線
                c0 = p.V.mean(0)
                groove = np.abs((X[:, 2] - c0[2]) - 0.35 * np.abs(X[:, 0] - c0[0])) < 0.45
                col[groove & (n[1] > 0)] = pal['cr'][0]
            if p.name.endswith('_fix') or p.name.endswith('_dac'):  # 鋏の先は黒い
                tip = np.linalg.norm(X - p.V[-1], axis=1) < 2.4
                col[tip] = pal['cr'][0]
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        if mat == 'an':
            lv = np.where(np.linalg.norm(X - p.V[-1], axis=1) < 0.6, lv + 1, lv)
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(F, out):
    tiles = []
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, (1024, 1024))
        row = [K.render(F, yaw, pit, (360, 360), 5.0, (0, 14, 2), atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255))
               for yaw, pit in ((-35, 12), (140, 18))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (730 * 3, 390), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 18)
    for i, (nm, row) in enumerate(tiles):
        d.text((i * 730 + 6, 4), nm, fill=(230, 230, 230), font=font)
        for j, im in enumerate(row):
            sheet.paste(im, (i * 730 + j * 360, 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    import bherm_gen as G
    if sys.argv[1] == 'pal':
        pal_sheet(G.build(), sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/bell_hermit_mesh_pal_1204.png'))
