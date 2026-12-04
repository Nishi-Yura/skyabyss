# -*- coding: utf-8 -*-
"""崖這いのメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/ccrp_paint.py pal [<出力.png>]     # 配色 3 案の一覧（段 0・段 2）
殻は暗い青灰の玄武岩で、縁に銀の線、上に上弦の三日月の紋（明るい線）。岩は灰褐の月の石で、面ごとの濃淡と小さな窪み。
鋏と脚の先は銀（先ほど明るい）。光る所は背の岩の割れ目だけ（淡い月の金。表と裏・左右に同じ）。
形の段（G.STAGE）: 歪み = 全体を暗く・割れ目が増える。崩れ = さらに暗く・割れ目が全面に。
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
    1: dict(name='1 青灰の玄武岩・灰褐の月の石・月の金',
            sh=[(30, 36, 46), (42, 50, 62), (56, 66, 80), (72, 84, 100)], rim=(170, 180, 192),
            rk=[(92, 84, 74), (118, 108, 96), (144, 134, 120), (170, 160, 144)],
            sv=[(140, 146, 156), (172, 178, 188), (204, 208, 216), (232, 236, 240)],
            dk=[(8, 8, 10), (20, 20, 24)], gl=(250, 214, 120)),
    2: dict(name='2 黒い殻・白い月の石・青白い光',
            sh=[(16, 16, 20), (26, 26, 32), (38, 38, 46), (52, 52, 62)], rim=(150, 160, 176),
            rk=[(150, 150, 150), (180, 180, 178), (206, 206, 202), (228, 228, 224)],
            sv=[(120, 130, 146), (152, 162, 178), (184, 194, 208), (214, 222, 232)],
            dk=[(8, 8, 10), (20, 20, 24)], gl=(150, 220, 255)),
    3: dict(name='3 紫灰の殻・赤茶の岩・金',
            sh=[(42, 34, 50), (56, 46, 66), (72, 60, 84), (90, 76, 104)], rim=(196, 170, 120),
            rk=[(96, 58, 44), (122, 76, 58), (148, 96, 74), (172, 118, 92)],
            sv=[(160, 140, 110), (190, 170, 136), (216, 198, 162), (238, 224, 192)],
            dk=[(8, 8, 10), (20, 20, 24)], gl=(255, 190, 80)),
}

DARK = (1.0, 0.82, 0.66)


def _cracks(X, st):
    """岩の割れ目: 斜めの 2 方向の線。左右・表裏で同じ（|x| と |z| で見る）"""
    ax, az = np.abs(X[:, 0]), np.abs(X[:, 2])
    y = X[:, 1]
    a = np.abs(((ax * 0.9 + y * 0.7) % 4.2) - 2.1) < 0.2
    b = np.abs(((az * 0.8 - y * 0.6) % 4.8) - 2.4) < 0.2
    if st == 0:
        return a & (y > 10.0) & (ax < 3.5)
    if st == 1:
        return (a | b) & (y > 8.5)
    return (a | b) & ((y > 8.0) | (ax > 3.0))


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        import ccrp_gen as G
        st = G.STAGE if stage is None else stage
        k = len(X)
        mat = p.mat if p.mat in pal else 'sh'
        nm = p.name
        glow = np.zeros(k, bool)
        ramp = pal[mat]
        if mat == 'dk':
            col = np.array(ramp)[np.where(d < 0.25, 1, 0)]
        else:
            lv = np.full(k, _lv(n, len(ramp), 0.0))
            lv = np.where(d < 0.15, lv + 1, lv)
            if mat == 'sv':
                lv = np.where(X[:, 2] < -7.5, lv + 1, lv)
            if mat == 'rk':
                pit = (np.abs(((X[:, 0] * 1.3 + X[:, 2] * 0.7) % 2.6) - 1.3) < 0.3) & (np.abs(((X[:, 1] * 1.1 - X[:, 2] * 0.5) % 2.9) - 1.45) < 0.3)
                lv = np.where(pit, lv - 1, lv)
            col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
            if nm == 'shell_rim':
                col[np.abs(X[:, 1] - 3.0) < 0.3] = np.array(pal['rim'])
            if nm == 'shell':
                r = np.hypot(X[:, 0] + 0.6, X[:, 2] - 0.2)
                moon = (np.abs(r - 2.1) < 0.28) & (X[:, 0] > -1.2) & (X[:, 1] > 5.0)
                col[moon] = np.array(pal['rim'])
        col = (col.astype(float) * DARK[st]).astype(int)
        if mat == 'rk':
            cr = _cracks(X, st) & (d > 0.2)
            col[cr] = np.array(pal['gl'])
            glow |= cr
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import ccrp_gen as G
    tiles = []
    for key, pal in PALETTES.items():
        row = []
        for st in (0, 2):
            F = G.build(None, st)
            atlas, glow, uvs = K.bake(F, painter_for(pal, st), 2.0, (512, 512))
            row.append(K.render(F, -35, 15, (330, 300), 12.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)))
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (670 * 3, 330), (20, 22, 30, 255))
    dr = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 18)
    for i, (nm, row) in enumerate(tiles):
        dr.text((i * 670 + 6, 4), nm, fill=(230, 230, 230), font=font)
        for j, im in enumerate(row):
            sheet.paste(im, (i * 670 + j * 330, 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    if sys.argv[1] == 'pal':
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/cliff_creeper_mesh_pal_1204.png'))
