# -*- coding: utf-8 -*-
"""骸の弓兵のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/bbow_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め・後ろ）
骨は黄ばんだ象牙で縁が明るく、上向きの面に黄ばみの斑（bonemesh.bone_paint）。兜は錆びた鉄で縁が明るく、錆の点。
肩布は色あせた藍で裾に金の縁の線と破れ（暗い段）。革帯・矢筒は革で縫い目。旗の布切れは藍と金。光る所は目の穴の奥の青白い火だけ。
骸の兵（歩兵・旗手）と同じ軍の色にする。
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402
import bonemesh as BM  # noqa: E402
from abfl_paint import _lv  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
PICK = 1

_C = {
    'le': [(52, 36, 24), (74, 52, 34), (96, 70, 46), (120, 90, 62)],
    'sg': [(170, 164, 150), (200, 194, 180), (224, 220, 206), (240, 238, 228)],
    'dk': [(6, 6, 10), (16, 18, 26)],
    'gl': [(120, 200, 255), (220, 245, 255)],
}

PALETTES = {
    1: dict(_C, name='1 黄ばんだ象牙・錆びた鉄・色あせた藍に金',
            bn=[(118, 106, 80), (150, 138, 108), (182, 172, 142), (210, 202, 172)], stain=(132, 112, 70),
            ir=[(46, 30, 20), (66, 44, 28), (92, 62, 38), (124, 88, 56)], rust=(140, 70, 30),
            tb=[(30, 34, 54), (42, 48, 74), (58, 66, 96), (78, 86, 118)],
            gd=[(140, 110, 40), (184, 150, 60), (214, 184, 90), (236, 214, 130)]),
    2: dict(_C, name='2 白い骨・黒い鉄・赤い布に金',
            bn=[(150, 146, 136), (184, 180, 170), (212, 208, 198), (234, 232, 224)], stain=(160, 150, 120),
            ir=[(24, 24, 28), (38, 38, 44), (56, 56, 64), (86, 86, 96)], rust=(90, 50, 30),
            tb=[(70, 24, 22), (96, 34, 30), (124, 48, 42), (150, 66, 58)],
            gd=[(140, 110, 40), (184, 150, 60), (214, 184, 90), (236, 214, 130)]),
    3: dict(_C, name='3 灰の骨・青銅・苔色の布に銀',
            bn=[(100, 100, 94), (130, 130, 122), (160, 160, 150), (188, 188, 178)], stain=(90, 100, 70),
            ir=[(50, 74, 64), (68, 100, 86), (90, 128, 110), (120, 160, 140)], rust=(40, 90, 70),
            tb=[(40, 54, 34), (54, 72, 46), (72, 92, 60), (94, 116, 78)],
            gd=[(130, 134, 140), (166, 170, 176), (200, 204, 210), (230, 234, 238)]),
}


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'bn'
        ramp = pal[mat]
        nm = p.name
        glow = np.zeros(k, bool)
        if mat == 'gl':
            col = np.array(ramp)[np.where(d < 0.15, 0, 1)]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        if mat == 'dk':
            col = np.array(ramp)[np.where(d < 0.2, 1, 0)]
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        if mat == 'bn':
            col = BM.bone_paint(pal, X, n, d, p, _lv)
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        lv = np.full(k, _lv(n, len(ramp), 0.0))
        lv = np.where(d < 0.2, lv + 1, lv)
        extra = None
        if mat == 'ir':
            lv = np.where(d < 0.25, len(ramp) - 1, lv)
            extra = ((np.round(X[:, 0] * 2) + np.round(X[:, 1] * 2) + np.round(X[:, 2] * 2)) % 7 == 0) & (d > 0.3)
        if mat == 'tb':
            lv = np.where((X[:, 0] * 1.3) % 1.4 < 0.2, lv - 1, lv)  # 布の折り目
        if mat == 'le':
            lv = np.where((d > 0.25) & (d < 0.45), lv - 1, lv)
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        if extra is not None:
            col[extra] = np.array(pal['rust'])
        if mat == 'tb' and nm in ('mantle_back', 'mantle_front'):
            lo = X[:, 1] < p.V[:, 1].min() + 0.6
            col[lo] = np.array(pal['gd'][2])  # 裾の金の縁
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import bbow_gen as G
    tiles = []
    F = G.build()
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 4.0, (1024, 1024))
        row = [K.render(F, yaw, pit, (360, 400), 9.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((-30, 10), (150, 10))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (730 * 3, 430), (20, 22, 30, 255))
    dr = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 18)
    for i, (nm, row) in enumerate(tiles):
        dr.text((i * 730 + 6, 4), nm, fill=(230, 230, 230), font=font)
        for j, im in enumerate(row):
            sheet.paste(im, (i * 730 + j * 360, 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    if sys.argv[1] == 'pal':
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/bone_bowman_mesh_pal_1204.png'))
