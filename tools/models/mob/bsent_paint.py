# -*- coding: utf-8 -*-
"""骨の番兵のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/bsent_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め・後ろ）
骨は冷たい生成りで縁が明るい。胸の椎骨の円盤は年輪のような同心の輪。肩・膝・盾の上の上向きの面に苔の点。
腱は焦げ茶で巻いた筋。歯は白。眼窩は黒。胸の椎骨の穴の髄は青緑の火（光る所はここだけ）。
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

_C = {
    'dk': [(8, 10, 12), (18, 22, 26)],
    'tn': [(44, 28, 20), (64, 42, 28), (86, 58, 40), (108, 76, 54)],
}

PALETTES = {
    1: dict(_C, name='1 冷たい生成り・苔の緑・青緑の髄',
            bn=[(118, 118, 108), (154, 154, 142), (190, 190, 176), (220, 220, 208)],
            wt=[(206, 206, 198), (226, 226, 220), (242, 242, 238), (252, 252, 250)],
            moss=[(60, 86, 46), (84, 114, 60)], mr=[(40, 190, 170), (150, 250, 230)]),
    2: dict(_C, name='2 黄ばんだ骨・枯れ苔・橙の髄',
            bn=[(128, 112, 82), (164, 148, 114), (198, 184, 148), (226, 214, 182)],
            wt=[(214, 206, 186), (232, 226, 208), (246, 242, 228), (252, 250, 242)],
            moss=[(98, 92, 48), (126, 118, 62)], mr=[(240, 130, 40), (255, 200, 110)]),
    3: dict(_C, name='3 灰の骨・青い苔・白い髄',
            bn=[(96, 100, 104), (128, 132, 136), (160, 164, 168), (190, 194, 198)],
            wt=[(196, 200, 204), (220, 224, 228), (238, 240, 244), (250, 252, 254)],
            moss=[(50, 80, 90), (70, 106, 118)], mr=[(200, 230, 255), (250, 252, 255)]),
}


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'bn'
        nm = p.name
        glow = np.zeros(k, bool)
        ramp = pal[mat]
        if mat == 'mr':
            r = np.hypot(X[:, 0], X[:, 1] - 19.8)
            col = np.array(ramp)[np.where(r < 0.7, 1, 0)]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        if mat == 'dk':
            col = np.array(ramp)[np.zeros(k, int)]
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        lv = np.full(k, _lv(n, len(ramp), 0.0))
        lv = np.where(d < 0.2, lv + 1, lv)
        if nm == 'disc' and abs(n[2]) > 0.7:
            r = np.hypot(X[:, 0], X[:, 1] - 19.6)
            lv = np.where((r % 1.1) < 0.2, lv - 1, lv)  # 同心の輪
        if mat == 'tn':
            lv = np.where(((X[:, 0] + X[:, 1] + X[:, 2]) % 0.7) < 0.22, lv - 1, lv)
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        if mat == 'bn':
            mossy = nm.startswith(('trans', 'shield', 'leg_l_knee', 'leg_r_knee', 'left_arm_head', 'right_arm_head', 'sail'))
            if mossy and n[1] > 0.35:
                spot = (((np.round(X[:, 0] * 1.4) * 2 + np.round(X[:, 1] * 1.4) + np.round(X[:, 2] * 1.4)) % 3) != 0)
                if nm == 'shield':
                    spot &= X[:, 1] > 14.0
                if nm == 'sail':
                    spot &= X[:, 1] < 26.0
                mc = np.array(pal['moss'])[(np.round(X[:, 0] * 2) % 2).astype(int)]
                col[spot] = mc[spot]
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import bsent_gen as G
    tiles = []
    F = G.build()
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 4.0, (1024, 1024))
        row = [K.render(F, yaw, pit, (360, 400), 8.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((-30, 10), (150, 10))]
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/bone_sentinel_mesh_pal_1204.png'))
