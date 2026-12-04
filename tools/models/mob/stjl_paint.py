# -*- coding: utf-8 -*-
"""雷雲くらげのメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/stjl_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め前・下から）
雲は暗い青灰で、上を向く面ほど明るい灰白（こぶの頂）、下を向く面は暗い。傘の裏は濃紺。糸の根の鞘は淡い灰青。
芯は淡い黄白で光り、中に白い稲妻の筋。稲妻の糸は淡い黄白で光る（雲の青灰と離す）。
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
    1: dict(name='1 暗い青灰の雷雲・白く照る金床・濃紺の裏と雨・淡い黄白の稲妻',
            cl=[(40, 46, 64), (58, 66, 88), (82, 92, 116), (116, 126, 150), (164, 172, 190)],
            ud=[(14, 18, 38), (20, 26, 50), (28, 36, 64), (40, 50, 84), (56, 68, 104)],
            sh=[(96, 110, 134), (122, 136, 158), (150, 162, 182), (176, 186, 202), (200, 208, 220)],
            rain=(84, 100, 132), gl=(252, 246, 196), gl2=(255, 255, 250)),
}


def _rgba(col):
    return np.concatenate([col, np.full((len(col), 1), 255)], 1).astype(np.uint8)


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        nm = p.name
        if p.mat == 'gl':
            col = np.tile(np.array(pal['gl']), (k, 1))
            if nm == 'core':
                zz = np.abs(X[:, 0] - 0.6 * np.abs(((X[:, 1] * 0.8) % 2.0) - 1.0) + 0.3) < 0.28
                col[zz] = np.array(pal['gl2'])
            else:
                col[d < 0.14] = np.array(pal['gl2'])
            return _rgba(col), np.ones(k, bool)
        mat = p.mat if p.mat in pal else 'cl'
        ramp = pal[mat]
        glow = np.zeros(k, bool)
        lv = SK.level(p, X, fi, len(ramp), bias=0.05, ao_w=1.3)
        nrm = SK.normal(p, X, fi)
        if mat == 'cl':
            lv = lv + np.clip(nrm[:, 1], 0, 1) * 0.9 - (X[:, 1] < 38.5) * 0.8  # 上は照り、下の段は沈む
            if nm.startswith('anvil'):
                lv = lv + 0.6  # 金床は高く日を受けて明るい
        lv = np.where(S.rim(d, 0.35), lv + 0.6, lv)
        col = np.array(ramp)[S.q(lv, len(ramp))]
        if mat == 'cl' and nm.startswith('lump') and nm not in ('lump5', 'lump6'):
            # 雲の中で光る稲妻（塔の下の段だけ、外を向く面に 1 筋ずつ）
            h = (X[:, 1] * 1.3 + np.arctan2(X[:, 0], X[:, 2]) * 3.0)
            zig = np.abs(((h % 2.4) - 1.2)) * 0.9 + np.arctan2(X[:, 0], X[:, 2]) * 2.2
            ln = (np.abs((zig % 5.0) - 2.5) < 0.16) & (nrm[:, 1] < 0.4) & (nrm[:, 1] > -0.5)
            col[ln] = np.array(pal['gl'])
            glow |= ln
        if nm.startswith('rain'):
            col[((X[:, 0] * 2.1 + X[:, 2] * 2.1) % 1.3) < 0.3] = np.array(pal['rain'])  # 雨の筋
        return _rgba(col), glow
    return paint


def pal_sheet(out):
    import stjl_gen as G
    tiles = []
    F = G.build()
    prepare(F)
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 3.0, (512, 512))
        row = [K.render(F, yaw, pit, (300, 360), 7.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((-30, 12), (150, -20))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (610 * 3, 390), (20, 22, 30, 255))
    dr = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for i, (nm, row) in enumerate(tiles):
        dr.text((i * 610 + 6, 4), nm, fill=(230, 230, 230), font=font)
        for j, im in enumerate(row):
            sheet.paste(im, (i * 610 + j * 300, 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    if sys.argv[1] == 'pal':
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/storm_jelly_mesh_pal_1204.png'))
