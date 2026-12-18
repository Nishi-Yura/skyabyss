# -*- coding: utf-8 -*-
"""珊瑚憑きのメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/cthr_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め・像）
肌は水死の灰青で、肋の白い線と頬のくぼみ。腰布と巻き布は暗い青緑で裂け目の暗い筋。珊瑚は紅で先が橙、扇は紫で網の目の筋。
銛の柄は白い骨、帯は布、穂先は珊瑚。藤壺は灰白。光る所は眼窩の奥の 1 画素ずつだけ（溺れた目に残る海の光）。
像の絵（_statue）: 同じ UV のまま、明るさを白い石の 4 段へ置き換える（光なし）。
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
TEX_STAGES = (('_statue', 'statue'),)

_C = {
    'dk': [(8, 10, 12), (18, 22, 26)],
    'wt': [(200, 200, 190), (226, 226, 216), (242, 242, 234), (250, 250, 246)],
    'sp': [(176, 168, 150), (204, 196, 178), (226, 220, 204), (242, 238, 226)],
    'bc': [(120, 124, 120), (150, 154, 150), (180, 184, 178), (206, 208, 202)],
}
STONE = [(170, 168, 160), (198, 196, 188), (222, 220, 212), (240, 238, 232)]

PALETTES = {
    1: dict(_C, name='1 水死の灰青・青緑の布・紅い珊瑚',
            sk=[(78, 92, 100), (100, 116, 124), (124, 140, 146), (150, 164, 168)],
            cl=[(16, 42, 44), (24, 58, 60), (34, 76, 76), (46, 96, 94)],
            co=[(150, 34, 40), (190, 50, 52), (226, 80, 64), (250, 130, 80)],
            fn=[(70, 40, 100), (96, 56, 132), (124, 76, 162), (152, 100, 188)], gl=(120, 255, 230)),
    2: dict(_C, name='2 白っぽい水死・黒い布・橙の珊瑚',
            sk=[(130, 136, 134), (156, 162, 158), (180, 186, 182), (202, 208, 204)],
            cl=[(18, 20, 24), (28, 30, 36), (40, 42, 50), (54, 56, 66)],
            co=[(170, 70, 20), (210, 100, 30), (240, 140, 50), (255, 180, 90)],
            fn=[(40, 90, 110), (56, 116, 138), (76, 142, 164), (100, 168, 188)], gl=(200, 255, 120)),
    3: dict(_C, name='3 緑灰の水死・紫の布・桃色の珊瑚',
            sk=[(80, 96, 80), (102, 120, 100), (126, 144, 122), (150, 168, 146)],
            cl=[(44, 24, 56), (62, 34, 78), (82, 46, 100), (104, 60, 124)],
            co=[(180, 70, 110), (214, 100, 140), (240, 136, 170), (255, 176, 200)],
            fn=[(160, 120, 40), (196, 150, 56), (226, 180, 76), (246, 206, 104)], gl=(255, 230, 120)),
}


def painter_for(pal, stage=None):
    statue = stage == 'statue'

    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'sk'
        nm = p.name
        glow = np.zeros(k, bool)
        ramp = pal[mat]
        if mat == 'dk':
            lvv = np.where(d < 0.2, 1, 0)
            col = np.array(ramp)[lvv]
            if nm.startswith('sock'):
                c = p.V.mean(0)
                eye = (np.abs(X[:, 0] - c[0]) < 0.28) & (np.abs(X[:, 1] - c[1]) < 0.28) & (X[:, 2] > c[2])
                col[eye] = np.array(pal['gl'])
                glow[eye] = True
        else:
            lv = np.full(k, _lv(n, len(ramp), 0.0))
            lv = np.where(d < 0.15, lv + 1, lv)
            if mat == 'cl':
                lv = np.where((X[:, 0] * 1.7 % 1.5) < 0.25, lv - 1, lv)
            if mat == 'co':
                tip = np.zeros(k, bool)
                if p.V[:, 1].max() - p.V[:, 1].min() > 1.0:
                    tip = X[:, 1] > p.V[:, 1].max() - 0.9
                lv = np.where(tip, 3, lv)
            if mat == 'fn':
                net = (np.abs(((X[:, 1] * 1.3 + X[:, 2]) % 1.4) - 0.7) < 0.15) | (np.abs(((X[:, 1] * 1.3 - X[:, 2]) % 1.4) - 0.7) < 0.15)
                lv = np.where(net, lv - 1, lv + 0)
            col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
            if nm == 'chest' and n[2] > 0.2:
                rib = (np.abs(((X[:, 1] - 19.0) % 1.5) - 0.75) < 0.2) & (np.abs(X[:, 0]) > 0.6)
                col[rib] = np.array(ramp[3])
        if statue:
            lum = col.astype(float) @ np.array([0.3, 0.55, 0.15])
            lvs = np.clip(((lum - 20) / 60).astype(int), 0, 3)
            col = np.array(STONE)[lvs]
            glow[:] = False
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import cthr_gen as G
    tiles = []
    F = G._posed(G.build())
    for key, pal in PALETTES.items():
        row = []
        for st in (None, 'statue'):
            atlas, glow, uvs = K.bake(F, painter_for(pal, st), 2.0, (512, 512))
            row.append(K.render(F, -35, 10, (300, 420), 8.0, (0, 22, 0), atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)))
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (610 * 3, 450), (20, 22, 30, 255))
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/coral_thrall_mesh_pal_1204.png'))
