# -*- coding: utf-8 -*-
"""雷石投げのメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/bslg_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め・後ろ）
頭は灰白の山羊で鼻筋に明るい筋。外套と襟巻きは嵐の青灰の毛で毛並みの筋。胴と脚は焦げ茶の毛。帯・袋・紐は革で縫い目。
角は象牙に暗い節（輪）。目は琥珀に横長の暗い瞳（光らない）。光る所は紐の雷石（黄と白）と火花だけ。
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

_C = {
    'le': [(60, 38, 24), (84, 54, 34), (108, 72, 46), (134, 94, 62)],
    'hn': [(150, 136, 110), (184, 170, 140), (212, 200, 170), (234, 226, 200)],
    'ey': [(200, 140, 40), (230, 176, 70)],
    'dk': [(10, 8, 6), (26, 20, 14)],
    'st': [(255, 220, 60), (255, 245, 170), (255, 255, 240)],
    'sp': [(255, 240, 120), (255, 255, 230)],
    'rk': [(58, 62, 70), (84, 90, 100), (112, 118, 128), (142, 148, 158)],
}

PALETTES = {
    1: dict(_C, name='1 灰白の山羊・嵐の青灰の外套・焦げ茶の毛',
            hd=[(150, 146, 138), (180, 176, 168), (206, 202, 194), (228, 226, 218)],
            gr=[(50, 60, 74), (68, 80, 96), (90, 104, 120), (116, 130, 146)],
            fu=[(62, 44, 32), (84, 60, 42), (108, 80, 58), (134, 102, 76)],
            cl=[(80, 84, 90), (106, 110, 116), (132, 136, 142), (160, 164, 170)]),
    2: dict(_C, name='2 黒い山羊・灰の外套・黒茶の毛',
            hd=[(36, 34, 34), (54, 52, 50), (76, 72, 70), (102, 98, 94)],
            gr=[(84, 86, 90), (110, 112, 116), (138, 140, 144), (166, 168, 172)],
            fu=[(40, 30, 24), (58, 44, 34), (78, 60, 46), (100, 78, 60)],
            cl=[(120, 122, 126), (146, 148, 152), (172, 174, 178), (198, 200, 204)]),
    3: dict(_C, name='3 赤茶の山羊・藍の外套・砂色の毛',
            hd=[(120, 66, 40), (152, 88, 56), (180, 114, 76), (206, 142, 100)],
            gr=[(34, 44, 72), (48, 60, 96), (66, 80, 122), (88, 104, 148)],
            fu=[(130, 106, 72), (160, 134, 96), (186, 160, 120), (210, 186, 146)],
            cl=[(170, 160, 140), (196, 186, 166), (218, 210, 190), (236, 230, 212)]),
}


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'fu'
        ramp = pal[mat]
        nm = p.name
        glow = np.zeros(k, bool)
        if mat in ('st', 'sp'):
            col = np.array(ramp)[np.where(d < 0.25, 0, len(ramp) - 1)]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        if mat in ('dk', 'ey'):
            col = np.array(ramp)[np.where(d < 0.2, 1, 0)]
            if mat == 'ey':
                pupil = np.abs(X[:, 1] - 25.8) < 0.12
                col[pupil] = np.array(pal['dk'][0])  # 横長の瞳
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        lv = SK.level(p, X, fi, len(ramp), bias=0.0, ao_w=1.4)
        lv = np.where(S.rim(d, 0.2), lv + 0.7, lv)
        if mat in ('gr', 'fu', 'cl'):
            lv = np.where(((X[:, 0] * 1.8 + X[:, 1] * 0.6) % 1.0) < 0.22, lv - 1, lv)  # 毛並み
        if mat == 'hd' and nm == 'snout':
            lv = np.where((np.abs(X[:, 0]) < 0.4) & (n[1] > 0.3), len(ramp) - 1, lv)  # 鼻筋の明るい筋
        if mat == 'hd' and nm in ('skull', 'snout'):  # 目のまわりの暗い隈（横の帯）、鼻面の先は黒い
            mask = (np.abs(X[:, 1] - 25.8) < 0.9) & (X[:, 2] < -1.2) & (np.abs(X[:, 0]) > 0.9)
            mask = mask | (X[:, 2] < -6.8)
        if mat == 'gr' and (nm == 'cloak' or nm.startswith('hem')):  # 外套の裾に織った稲妻の帯（明るい折れ線）
            zz = 9.4 + np.abs(((X[:, 0] * 0.9) % 2.0) - 1.0) * 1.2
            bolt = np.abs(X[:, 1] - zz) < 0.28
            lv = np.where(bolt, len(ramp) + 1, lv)
        if mat == 'hn':
            lv = np.where(((X[:, 0] * 0.0 + np.linalg.norm(X - X.mean(0), axis=1)) * 1.6) % 1.0 < 0.22, lv - 2, lv)  # 角の節
        if mat == 'le':
            lv = np.where((d > 0.25) & (d < 0.45), lv - 1, lv)
        col = np.array(ramp)[S.q(lv, len(ramp))]
        if mat == 'gr' and (nm == 'cloak' or nm.startswith('hem')):
            col[bolt] = pal['cl'][3]
        if mat == 'hd' and nm in ('skull', 'snout'):
            col[mask] = (np.array(pal['fu'][0]) * 0.8 + np.array(pal['hd'][0]) * 0.2).astype(int)
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import bslg_gen as G
    tiles = []
    F = G.build()
    prepare(F)
    for key, pal in [(PICK, PALETTES[PICK])]:
        atlas, glow, uvs = K.bake(F, painter_for(pal), 4.0, (1024, 1024))
        row = [K.render(F, yaw, pit, (360, 400), 9.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((-30, 10), (150, 10), (20, 4))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (730 * 3, 430), (20, 22, 30, 255))
    dr = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 18)
    for i, (nm, row) in enumerate(tiles):
        dr.text((i * 730 + 6, 4), nm, fill=(230, 230, 230), font=font)
        for j, im in enumerate(row):
            sheet.paste(im, (i * 730 + j * 360, 30))  # 3 枚目は次の列にはみ出す（1 配色だけ描く）
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    if sys.argv[1] == 'pal':
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/bolt_slinger_mesh_pal_1204.png'))
