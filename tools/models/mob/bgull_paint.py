# -*- coding: utf-8 -*-
"""骨鳥のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/bgull_paint.py pal [<出力.png>]     # 配色 3 案の一覧（上・斜め）
骨は象牙で縁が明るく、あばらの上の面が明るい。羽は白〜薄い灰で、翼の外 1/3 と尾の先は黒（鴎の翼の先）。羽の筋（軸）を 1 本ずつ。
嘴は黄ばんだ骨で、下の嘴の先に赤い点。眼窩は黒、奥に小さな青白い点（光る所はここだけ）。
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
    'dk': [(6, 6, 10), (16, 18, 26)],
    'gl': [(120, 200, 255), (220, 245, 255)],
    'red': (190, 40, 34),
    'ba': [(70, 72, 74), (104, 106, 106), (140, 142, 138), (176, 178, 172)],
}

PALETTES = {
    1: dict(_C, name='1 象牙の骨・白い羽に黒い翼先・黄の嘴',
            bn=[(118, 108, 84), (152, 142, 114), (190, 182, 152), (222, 216, 192)],
            fw=[(150, 154, 160), (186, 190, 196), (216, 220, 224), (240, 242, 244)],
            fk=[(22, 22, 26), (36, 36, 42), (54, 54, 60), (74, 74, 82)],
            bk=[(130, 104, 46), (170, 140, 64), (204, 176, 90), (226, 204, 124)]),
    2: dict(_C, name='2 灰の骨・灰色の羽に黒い翼先・骨色の嘴',
            bn=[(96, 96, 92), (128, 128, 122), (160, 160, 152), (190, 190, 182)],
            fw=[(104, 110, 118), (132, 138, 146), (160, 166, 174), (186, 192, 198)],
            fk=[(20, 20, 24), (32, 32, 38), (48, 48, 54), (66, 66, 74)],
            bk=[(120, 116, 100), (150, 146, 128), (180, 176, 156), (206, 202, 182)]),
    3: dict(_C, name='3 黄ばんだ骨・潮で黄ばんだ羽に茶の翼先・橙の嘴',
            bn=[(120, 100, 66), (156, 134, 94), (190, 168, 122), (218, 200, 154)],
            fw=[(150, 140, 112), (184, 174, 144), (212, 204, 174), (234, 228, 200)],
            fk=[(48, 34, 24), (68, 48, 34), (90, 66, 46), (114, 86, 60)],
            bk=[(150, 80, 30), (190, 110, 44), (220, 140, 60), (240, 170, 90)]),
}


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'bn'
        nm = p.name
        glow = np.zeros(k, bool)
        if mat == 'gl':
            col = np.array(pal['gl'])[np.where(d < 0.12, 0, 1)]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        if mat == 'dk':
            col = np.array(pal['dk'])[np.where(d < 0.15, 1, 0)]
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        ramp = pal[mat]
        lv = SK.level(p, X, fi, len(ramp), bias=0.0, ao_w=1.0)
        lv = np.where(S.rim(d, 0.12), lv + 0.7, lv)
        if mat == 'ba':  # 藤壺: 縁は白く、口（端の面）は暗い穴
            mouth = np.linalg.norm(X - p.V[-1], axis=1) < 0.18
            col = np.array(ramp)[S.q(lv, len(ramp))]
            col[mouth] = np.array(pal['dk'][0])
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        if mat == 'bn' and nm in ('skull', 'keel', 'pelvis', 'spine'):  # 骨のひび（斜めの細い線）
            crack = np.abs(((X[:, 0] * 1.3 + X[:, 1] * 0.7 + X[:, 2] * 1.1) % 2.6) - 1.3) < 0.06
            lv = np.where(crack, lv - 2, lv)
        if mat == 'bn' and nm.startswith('rib'):
            lv = np.where(n[1] > 0.3, lv + 1, lv)
        if mat == 'fw':
            # 羽の軸: 羽の真ん中の線（付け根から先へ）を 1 段明るく
            c0 = p.V.mean(0)
            ax = p.V[np.argmax(np.linalg.norm(p.V - p.V[0], axis=1))] - p.V[0]
            ax = ax / (np.linalg.norm(ax) + 1e-9)
            rel = X - p.V[0]
            side = rel - np.outer(rel @ ax, ax)
            sd = np.linalg.norm(side * np.array([1, 0, 1]), axis=1)
            lv = np.where(sd < 0.09, lv + 1, lv)
            lv = np.where((sd > 0.09) & (sd < 0.16), lv - 1, lv)  # 軸の脇の影で羽の筋を締める
            tipw = (np.abs(X[:, 0]) > 7.0) & ~nm.startswith('cov')  # 翼の外 1/3 は黒（雨覆いは白のまま）
            tipt = nm.startswith('tf') & (X[:, 2] > 5.4)  # 尾の先も黒
            black = tipw | tipt
            col = np.where(black[:, None], np.array(pal['fk'])[S.q(lv, 4)], np.array(ramp)[S.q(lv, 4)])
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        col = np.array(ramp)[S.q(lv, len(ramp))]
        if nm == 'jaw_bone':
            red = X[:, 2] < p.V[:, 2].min() + 0.7
            col[red] = np.array(pal['red'])
        if nm == 'beak':
            col[X[:, 2] < p.V[:, 2].min() + 0.5] = np.array(ramp[3])
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import bgull_gen as G
    tiles = []
    F = G.build()
    prepare(F)
    for key, pal in [(PICK, PALETTES[PICK])]:
        atlas, glow, uvs = K.bake(F, painter_for(pal), 8.0, (1024, 1024))
        row = [K.render(F, yaw, pit, (360, 300), 14.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((0, 65), (-35, 20))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (730 * 3, 330), (20, 22, 30, 255))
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/bone_gull_mesh_pal_1204.png'))
