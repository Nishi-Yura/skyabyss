# -*- coding: utf-8 -*-
"""淵の羽影のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/rfwg_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め前・斜め上）
体と翼は影の黒紺で、翼は前の縁ほど紫が差す。翼に小さな星の点（銀）。段が進むほど星の割れ目が増え、三段目は光る。
銀は縁が白い。仮面の面は暗く、真ん中に星の目一つ（光る。物語の印）。光る所は星の目だけ（三段目の割れ目を除く）。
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
    1: dict(name='1 影の黒紺・前の縁に紫・銀・星の目は白青',
            sh=[(12, 12, 26), (22, 22, 44), (34, 32, 64), (50, 46, 88), (70, 62, 114)], edge=(84, 60, 140),
            sv=[(96, 104, 122), (140, 148, 164), (180, 188, 202), (214, 220, 232), (240, 243, 248)],
            mk=[(8, 8, 16), (12, 12, 22), (16, 16, 28), (22, 22, 36)],
            star=(200, 206, 220), gl=(210, 236, 255)),
}


def painter_for(pal, stage=None):
    import rfwg_gen as G
    st = G.STAGE if stage is None else stage

    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'sh'
        nm = p.name
        glow = np.zeros(k, bool)
        gl = np.array(pal['gl'])
        ramp = pal[mat]
        lv = SK.level(p, X, fi, len(ramp), bias=0.1, ao_w=0.8)
        lv = np.where(S.rim(d, 0.15), lv + 0.7, lv)
        col = np.array(ramp)[S.q(lv, len(ramp))]
        if nm.startswith('shard'):  # 浮く欠片は銀の縁
            col[d < 0.18] = np.array(pal['sv'][3])
        if nm.startswith('memb_'):
            x = -np.abs(X[:, 0])
            lf = np.array([G.interp(G.LEAD, max(min(v, -3.0), -23.99)) for v in x])
            col[X[:, 2] - lf < 1.2] = np.array(pal['edge'])
            # 星の点 / 割れ目（段で増える。三段目は光る）
            cell = np.floor(X[:, 0] * 1.0).astype(int) * 7 + np.floor(X[:, 2] * 1.0).astype(int) * 13
            sp = (cell % (41, 23, 13)[st] == 0) & (X[:, 2] - lf > 1.6)
            dot = sp & (np.abs((X[:, 0] % 1.0) - 0.5) < 0.3) & (np.abs((X[:, 2] % 1.0) - 0.5) < 0.3)
            col[dot] = gl if st == 2 else np.array(pal['star'])
            if st == 2:
                glow |= dot
        if nm == 'fan' or nm.startswith('prong'):
            col[np.abs(X[:, 0]) < 0.3] = np.array(ramp[3])
        if nm.startswith('crest'):  # 冠羽の芯は前の縁と同じ紫
            col[d < 0.2] = np.array(pal['edge'])
        if mat == 'sv':
            col[d < 0.1] = np.array(ramp[4])
        if nm == 'mask' and n[2] < -0.3:
            dx, dy = X[:, 0], X[:, 1] - 23.0
            r = np.hypot(dx, dy)
            star = (r < 1.2) & ((np.abs(dx) < 0.22) | (np.abs(dy) < 0.22) | (np.abs(np.abs(dx) - np.abs(dy)) < 0.18) & (r < 0.7))
            col[star] = gl
            glow |= star
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import rfwg_gen as G
    tiles = []
    F = G.build()
    prepare(F)
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 3.0, (512, 512))
        row = [K.render(F, yaw, pit, (300, 300), 5.2, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((-30, 10), (20, 60))]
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/rift_wing_mesh_pal_1204.png'))
