# -*- coding: utf-8 -*-
"""熾り蟲のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/cmite_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め・後ろ）
体と脚は煤の黒で、節（脚の両端）と縁は錆の赤茶。大あごは骨の白。腹は炭で、網の目の割れ目が熾の橙、割れ目の交わる所は芯の黄（光る所はここだけ）。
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

PALETTES = {
    1: dict(name='1 煤の黒・錆の赤茶・熾の橙',
            sb=[(20, 18, 18), (32, 28, 28), (46, 40, 38), (62, 54, 50)], rust=(112, 52, 30),
            cl=[(26, 22, 22), (38, 32, 30), (52, 44, 40), (68, 58, 52)],
            wt=[(200, 194, 180), (222, 218, 206), (240, 236, 226), (250, 248, 242)],
            ember=(240, 110, 30), core=(255, 220, 90), ash=[(96, 92, 88), (128, 124, 118)]),
    2: dict(name='2 灰の白・黒い節・赤い熾',
            sb=[(90, 88, 86), (118, 116, 112), (146, 144, 138), (172, 170, 164)], rust=(40, 36, 36),
            cl=[(70, 68, 66), (96, 94, 90), (120, 118, 114), (146, 144, 138)],
            wt=[(30, 28, 28), (44, 42, 42), (60, 58, 56), (78, 76, 74)],
            ember=(220, 40, 30), core=(255, 150, 80)),
    3: dict(name='3 赤黒・金の節・青白い熾',
            sb=[(40, 16, 16), (58, 24, 22), (78, 34, 30), (100, 46, 40)], rust=(170, 130, 50),
            cl=[(30, 16, 18), (44, 24, 26), (60, 34, 36), (78, 46, 48)],
            wt=[(210, 200, 170), (228, 220, 194), (242, 236, 214), (250, 248, 236)],
            ember=(90, 180, 255), core=(220, 245, 255)),
}


def _cracks(X):
    """網の目の割れ目: 3 方向の帯の線（それぞれ 1.1 ごと）。返り値は (割れ目, 交わり)"""
    a = np.abs(((X[:, 0] * 0.8 + X[:, 1] * 0.6) % 3.4) - 1.7) < 0.24
    b = np.abs(((X[:, 2] * 0.85 - X[:, 1] * 0.5 + X[:, 0] * 0.3) % 3.8) - 1.9) < 0.24
    n = a.astype(int) + b.astype(int)
    return n >= 1, n >= 2


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'sb'
        nm = p.name
        glow = np.zeros(k, bool)
        ramp = pal[mat]
        lv = SK.level(p, X, fi, len(ramp), bias=0.05, ao_w=1.0)
        lv = np.where(S.rim(d, 0.15), lv + 0.7, lv)
        col = np.array(ramp)[S.q(lv, len(ramp))]
        if mat == 'sb' and ('_fem' in nm or '_tib' in nm):
            e0 = np.linalg.norm(X - p.V[0], axis=1) < 0.45
            col[e0] = np.array(pal['rust'])
        if mat == 'sb' and nm.startswith('rim'):
            col[:] = np.array(pal['rust'])
        if mat == 'cl' and 'ash' in pal:  # 炭の腹: 黒い炭に灰をかぶり、大きな割れ目 4 本だけが熾で光る。後ろの先は燃える炭のように赤い
            c0 = np.array([0.0, 3.8, 3.6])
            rel = X - c0
            u = rel / np.maximum(np.linalg.norm(rel, axis=1), 1e-6)[:, None]
            ny = SK.normal(p, X, fi)[:, 1]
            ash = (ny > 0.62) & (u[:, 2] < 0.55)
            col[ash] = np.array(pal['ash'])[np.where(ny[ash] > 0.86, 1, 0)]
            seam = np.zeros(k, bool)
            for ax, lim in (((0.9, 0.2, 0.38), 0.2), ((-0.5, 0.35, 0.8), 0.35), ((0.2, 0.95, -0.25), -0.2), ((-0.85, -0.1, 0.5), 0.0)):
                a = np.array(ax) / np.linalg.norm(ax)
                seam = seam | ((np.abs(u @ a) < 0.07) & (u[:, 2] > lim))  # 大きな円の一部だけ（後ろ寄り）
            hot = u[:, 2] > 0.72  # 後ろの先
            col[hot] = np.array(pal['ember'])
            col[u[:, 2] > 0.88] = np.array(pal['core'])
            col[seam] = np.array(pal['ember'])
            seam = seam | hot
            if nm.startswith('flake'):  # 剥がれた殻の縁の下側が熾で光る
                under = SK.normal(p, X, fi)[:, 1] < -0.2
                col[under] = np.array(pal['ember'])
                seam = seam | under
            glow[seam] = True
        elif mat == 'cl':
            cr, core = _cracks(X)
            col[cr] = np.array(pal['ember'])
            col[core] = np.array(pal['core'])
            glow[cr] = True
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import cmite_gen as G
    tiles = []
    F = G.build()
    prepare(F)
    for key, pal in [(PICK, PALETTES[PICK])]:
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, (512, 512))
        row = [K.render(F, yaw, pit, (360, 300), 22.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((-35, 20), (145, 20))]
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/cinder_mite_mesh_pal_1204.png'))
