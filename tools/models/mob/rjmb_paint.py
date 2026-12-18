# -*- coding: utf-8 -*-
"""雷獣のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/rjmb_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め前・斜め後ろ）
毛は暗い灰青で、腹（下向きの面）は青白い毛。脇腹と腿に稲妻の縞（青白いジグザグ 3 本）。背の線は 1 段暗い。
頭は目が青白く（光らない）、右の目に古い雷の傷（斜めの暗い線）。角は黒鉄で縁が暗い。牙と爪は骨の白。
光るのは鬣の棘・浮く欠片・尾の先の稲妻だけ（中の線が白）。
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
    1: dict(name='1 暗い灰青の毛・青白い縞・水色の光',
            fr=[(28, 33, 48), (40, 46, 66), (54, 62, 86), (70, 80, 106)],
            pf=[(140, 152, 178), (170, 182, 204), (200, 210, 228), (226, 234, 246)],
            bn=[(172, 168, 148), (198, 194, 176), (222, 220, 204), (240, 239, 228)],
            hn=[(16, 18, 24), (26, 30, 38), (40, 46, 56), (58, 64, 78)],
            mo=[(50, 18, 30), (70, 28, 42), (92, 40, 56), (114, 52, 70)],
            gl=[(90, 200, 240), (230, 250, 255)], eye=(210, 236, 255), scar=(12, 14, 20)),
    2: dict(name='2 黒い毛・黄の縞・黄の光',
            fr=[(20, 20, 24), (32, 32, 38), (46, 46, 54), (62, 62, 72)],
            pf=[(180, 150, 60), (210, 180, 80), (232, 206, 110), (246, 228, 150)],
            bn=[(172, 168, 148), (198, 194, 176), (222, 220, 204), (240, 239, 228)],
            hn=[(60, 40, 30), (80, 54, 40), (104, 72, 54), (130, 94, 72)],
            mo=[(50, 18, 30), (70, 28, 42), (92, 40, 56), (114, 52, 70)],
            gl=[(255, 210, 80), (255, 248, 210)], eye=(255, 236, 150), scar=(12, 10, 8)),
    3: dict(name='3 白い毛・灰青の縞・紫の光',
            fr=[(150, 154, 170), (178, 182, 196), (204, 208, 220), (228, 230, 240)],
            pf=[(60, 70, 96), (80, 92, 122), (102, 116, 148), (126, 140, 172)],
            bn=[(172, 168, 148), (198, 194, 176), (222, 220, 204), (240, 239, 228)],
            hn=[(16, 18, 24), (26, 30, 38), (40, 46, 56), (58, 64, 78)],
            mo=[(50, 18, 30), (70, 28, 42), (92, 40, 56), (114, 52, 70)],
            gl=[(190, 140, 255), (245, 230, 255)], eye=(200, 170, 255), scar=(40, 40, 56)),
}


def painter_for(pal, stage=None):
    import rjmb_gen as G

    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'fr'
        nm = p.name
        glow = np.zeros(k, bool)
        if mat == 'gl':
            col = np.tile(np.array(pal['gl'][0]), (k, 1))
            col[d > 0.35] = np.array(pal['gl'][1])
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        ramp = pal[mat]
        lv = np.full(k, _lv(n, len(ramp), 0.0))
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        pf = np.array(pal['pf'])
        if nm in ('torso', 'chest') or nm.startswith(('shoulder_', 'haunch_', 'neck')):
            if n[1] < -0.45:
                col[:] = pf[min(3, max(0, int(np.median(lv))))]
            # 稲妻の縞（脇腹と腿）: z に沿ってジグザグの帯
            if abs(n[0]) > 0.5:
                for z0 in (-16.0, -4.0, 9.0):
                    zz = z0 + 1.6 * np.abs(((X[:, 1] * 0.55) % 2.0) - 1.0) - 0.8 + (X[:, 1] - 24) * 0.25
                    col[(np.abs(X[:, 2] - zz) < 0.7) & (X[:, 1] < 30) & (X[:, 1] > 17)] = pf[2]
            if n[1] > 0.7:
                col[:] = np.array(ramp[0])
        if nm == 'cranium':
            for s in (1, -1):
                e = np.array([s * 2.7, 37.8, 37.4])
                q = X - e
                eye = (np.abs(q[:, 1]) < 0.45) & (np.abs(q[:, 2]) < 0.9) & (s * X[:, 0] > 1.6)
                col[eye] = np.array(pal['eye'])
                if s < 0:  # 右の目の古い傷
                    sc = (np.abs((q[:, 1] - 0.9 * q[:, 2])) < 0.22) & (np.abs(q[:, 2]) < 2.2) & (X[:, 0] < -1.4)
                    col[sc] = np.array(pal['scar'])
        if mat in ('hn', 'bn'):
            col[d < 0.08] = np.array(ramp[0])
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import rjmb_gen as G
    tiles = []
    F = G.build()
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 1.6, ATLAS)
        row = [K.render(F, yaw, pit, (300, 300), 3.6, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((140, 10), (-40, 12))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (610 * 3, 330), (20, 22, 30, 255))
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/raiju_mesh_pal_1204.png'))
