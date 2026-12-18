# -*- coding: utf-8 -*-
"""巡礼者の目のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/peye_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め前・斜め後ろ）
雲は生成りの白で、下向きの面は藤色の陰、平らな底に藤色の線。白目は白で、縁へ向けて藤色の細い血の筋（放射の線 8 本）。
虹彩は金の段で、段ごとに明るさを変え、縁に暗い線。瞳は縦長の暗い紫。輪と菱と睫毛は金（縁は暗い金）。
光るのは虹彩と涙だけ（涙は白い芯の水色）。
"""
from __future__ import annotations

import math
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
    1: dict(name='1 生成りの雲・藤色の陰・金の虹彩',
            cl=[(156, 140, 178), (206, 196, 214), (236, 230, 232), (250, 246, 240)],
            wh=[(214, 208, 222), (234, 230, 238), (246, 244, 248), (254, 254, 255)], vein=(186, 160, 206),
            ir=[(196, 140, 40), (232, 180, 60), (255, 216, 100), (255, 240, 170)],
            pu=[(40, 20, 56), (56, 30, 76), (72, 40, 96), (90, 52, 116)],
            gd=[(150, 104, 30), (190, 140, 44), (224, 178, 70), (248, 214, 120)],
            tr=[(170, 220, 250), (240, 252, 255)]),
    2: dict(name='2 灰の雲・青い陰・白金の虹彩',
            cl=[(110, 124, 150), (166, 176, 196), (204, 210, 224), (232, 236, 244)],
            wh=[(206, 212, 222), (228, 232, 240), (242, 244, 250), (252, 252, 255)], vein=(150, 170, 206),
            ir=[(170, 180, 200), (210, 218, 232), (236, 240, 248), (252, 252, 255)],
            pu=[(20, 24, 40), (30, 36, 56), (42, 48, 72), (56, 62, 90)],
            gd=[(130, 136, 150), (166, 172, 186), (200, 206, 218), (230, 234, 242)],
            tr=[(200, 230, 255), (250, 252, 255)]),
    3: dict(name='3 桃の雲・紫の陰・朱の虹彩',
            cl=[(150, 110, 150), (214, 174, 196), (240, 210, 220), (252, 236, 238)],
            wh=[(226, 210, 220), (242, 230, 236), (250, 244, 248), (255, 252, 254)], vein=(214, 140, 170),
            ir=[(190, 70, 40), (226, 104, 56), (250, 146, 80), (255, 196, 140)],
            pu=[(40, 10, 20), (56, 16, 30), (72, 22, 40), (90, 30, 52)],
            gd=[(150, 104, 30), (190, 140, 44), (224, 178, 70), (248, 214, 120)],
            tr=[(255, 200, 220), (255, 246, 250)]),
}


def painter_for(pal, stage=None):
    import peye_gen as G

    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'cl'
        nm = p.name
        glow = np.zeros(k, bool)
        if mat == 'tr':
            c = p.V.mean(0)
            r = np.linalg.norm(X - c, axis=1)
            rm = np.linalg.norm(p.V - c, axis=1).max()
            col = np.array(pal['tr'])[np.where(r < rm * 0.55, 1, 0)]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        ramp = pal[mat]
        lv = np.full(k, _lv(n, len(ramp), 0.0))
        if mat == 'cl':
            lv = np.full(k, 0 if n[1] < -0.55 else (1 if n[1] < -0.1 else (2 if n[1] < 0.5 else 3)))
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        if mat == 'cl':
            if n[1] < -0.9:  # 平らな底: 藤色の地に濃い線 1 本
                c = p.V.mean(0)
                col[:] = np.array(ramp[1])
            col[d < 0.08] = np.array(ramp[1])
        if mat == 'wh':
            q = X - G.EC
            ang = np.arctan2(q[:, 1], q[:, 0])
            rr = np.hypot(q[:, 0], q[:, 1])
            vein = (np.abs(((ang / (2 * math.pi) * 8) % 1.0) - 0.5) < 0.04) & (rr > 5.0) & (q[:, 2] < -2.0)
            col[vein] = np.array(pal['vein'])
        if mat == 'ir':
            j = int(nm[-1]) if nm[-1].isdigit() else 0
            col[:] = np.array(ramp[min(3, 1 + j)])
            if n[2] > -0.5:  # 段の側面は暗く
                col[:] = np.array(ramp[0])
            q = X - G.EC
            rr = np.hypot(q[:, 0], q[:, 1])
            rmax = np.hypot(p.V[:, 0] - G.EC[0], p.V[:, 1] - G.EC[1]).max()
            col[(rr > rmax - 0.3) & (n[2] < -0.5)] = np.array(ramp[0])
            glow[:] = True
        if mat == 'gd':
            col[d < 0.08] = np.array(ramp[0])
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import peye_gen as G
    tiles = []
    F = G.build()
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, ATLAS)
        row = [K.render(F, yaw, pit, (300, 300), 6.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((-25, 8), (150, 12))]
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/pilgrim_eye_mesh_pal_1204.png'))

TEX_STAGES = ('_s1', '_s2')  # 月の段の絵（描き手が段 2・3 で <名前>_s1/_s2.png を読む。今は段で肌を変えない）
