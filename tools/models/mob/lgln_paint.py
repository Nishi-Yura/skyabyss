# -*- coding: utf-8 -*-
"""雷拾いのメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/lgln_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め前・斜め後ろ）
胴と頭は白で、翼に灰の鱗の縁（半円の弧の列）。頭の目は黒い点と銅の縁。首・脚・飾り羽は墨で、飾り羽に羽軸の明るい線。
銅は縁が明るく、巻きは横の細い線。布は焦げ茶で縁が暗い。嘴は骨の黄で先が暗い。光る所は荷の空石だけ（淡い青、真ん中が白）。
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
    1: dict(name='1 白い胴・墨・銅・淡い青の空石',
            wh=[(170, 172, 176), (204, 206, 210), (228, 230, 232), (246, 246, 248)], scale=(150, 154, 162),
            ink=[(14, 14, 18), (24, 24, 30), (36, 36, 44), (50, 50, 60)],
            cu=[(120, 60, 30), (160, 88, 44), (196, 120, 64), (226, 156, 96)],
            cl=[(50, 34, 24), (66, 46, 32), (84, 60, 42), (102, 76, 54)],
            bk=[(186, 160, 90), (214, 190, 116), (234, 214, 146), (246, 232, 176)],
            gl=[(150, 220, 255), (240, 250, 255)]),
    2: dict(name='2 灰の胴・藍・真鍮・黄の空石',
            wh=[(130, 134, 140), (160, 164, 170), (186, 190, 196), (210, 214, 220)], scale=(110, 114, 122),
            ink=[(16, 20, 40), (24, 30, 56), (34, 42, 74), (46, 56, 94)],
            cu=[(130, 104, 40), (170, 140, 60), (204, 174, 86), (232, 206, 120)],
            cl=[(40, 40, 36), (56, 56, 50), (72, 72, 66), (90, 90, 82)],
            bk=[(60, 56, 50), (82, 76, 68), (104, 98, 88), (128, 120, 108)],
            gl=[(255, 236, 120), (255, 252, 220)]),
    3: dict(name='3 生成りの胴・焦げ茶・赤銅・白い空石',
            wh=[(176, 164, 140), (206, 196, 172), (228, 220, 198), (244, 238, 222)], scale=(156, 144, 120),
            ink=[(34, 22, 16), (48, 32, 24), (64, 44, 32), (82, 58, 42)],
            cu=[(110, 40, 30), (150, 60, 42), (186, 84, 58), (216, 112, 80)],
            cl=[(60, 60, 64), (78, 78, 84), (98, 98, 104), (120, 120, 126)],
            bk=[(200, 180, 120), (224, 206, 148), (240, 226, 176), (250, 242, 206)],
            gl=[(230, 240, 255), (255, 255, 255)]),
}


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'wh'
        nm = p.name
        glow = np.zeros(k, bool)
        if mat == 'gl':
            c = p.V.mean(0)
            r = np.linalg.norm(X - c, axis=1)
            col = np.array(pal['gl'])[np.where(r < 0.35, 1, 0)]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        ramp = pal[mat]
        lv = np.full(k, _lv(n, len(ramp), 0.0))
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        if mat == 'wh':
            if nm.startswith('wing'):
                col[d < 0.16] = np.array(pal['scale'])
            if nm == 'head' and abs(n[0]) > 0.5:
                c = P0 = np.array([np.sign(n[0]) * 1.2, 23.3, -5.2])
                r = np.hypot(X[:, 1] - c[1], X[:, 2] - c[2])
                col[r < 0.55] = np.array(pal['cu'][2])
                col[r < 0.3] = np.array(pal['ink'][0])
        if mat == 'ink' and nm.startswith('plume'):
            c = p.V.mean(0)
            col[np.abs(X[:, 0] - c[0]) < 0.1] = np.array(ramp[3])
        if mat == 'cu':
            if nm == 'coil':
                col[np.abs(((X[:, 1] - 17.8) % 0.6) - 0.3) < 0.08] = np.array(ramp[0])
            col[d < 0.12] = np.array(ramp[3])
        if mat == 'cl':
            col[d < 0.15] = np.array(ramp[0])
        if mat == 'bk':
            col[X[:, 2] < -9.4] = np.array(ramp[0])
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import lgln_gen as G
    tiles = []
    F = G.build()
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, (512, 512))
        row = [K.render(F, yaw, pit, (300, 260), 8.5, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((-40, 12), (140, 15))]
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/lightning_gleaner_mesh_pal_1204.png'))
