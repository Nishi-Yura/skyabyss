# -*- coding: utf-8 -*-
"""霞鳥のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/mbrd_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め前・斜め後ろ）
白い羽は影が冷たい青灰で、翼の上は根元から先へ鱗のような羽の段の線。雲の房は真っ白で縁だけ 1 段暗い。霞は淡い青灰で先ほど明るい。
嘴と脚は鈍い金。目は金の縁と黒い瞳（頭の左右）。光る所は尾の吹き流しの先だけ。
段: 歪み（_s1）は翼の腕に光る割れ目、崩れ（_s2）は翼の手と胴の上にも割れ目が増え、羽の段の線が暗くなる。
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402
import mbrd_gen as G  # noqa: E402
import skinkit as S  # noqa: E402
SK = None


def prepare(parts):
    global SK
    SK = S.Skin(parts)

ROOT = Path(__file__).resolve().parents[3]
PICK = 1

PALETTES = {
    1: dict(name='1 白い羽・青灰の影・鈍い金・淡い金の光',
            wh=[(150, 162, 186), (180, 190, 210), (208, 216, 230), (232, 236, 244), (248, 250, 253)], line=(140, 152, 178),
            cw=[(214, 220, 232), (236, 240, 246), (250, 251, 253), (255, 255, 255)],
            cl=[(130, 148, 176), (158, 174, 198), (186, 200, 220), (212, 222, 236), (234, 240, 248)],
            gd=[(132, 104, 52), (164, 132, 70), (194, 162, 92), (220, 192, 120)], dk=(30, 30, 40),
            gl=[(255, 226, 140), (255, 250, 220)]),
}


def _seg_d(X, a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    ab = b - a
    t = np.clip(((X - a) @ ab) / (ab @ ab), 0, 1)
    return np.linalg.norm(X - (a + t[:, None] * ab), axis=1)


# 割れ目（左の翼の上。x は -X 側の値。右は鏡）: 段 1 は腕、段 2 は手と胴にも
CRACK1 = [((-3.0, 1.6), (-4.6, 0.8)), ((-4.6, 0.8), (-6.2, 1.8)), ((-6.2, 1.8), (-7.4, 1.2))]
CRACK2 = [((-11.0, 2.6), (-12.6, 1.8)), ((-12.6, 1.8), (-14.0, 3.0)), ((-14.0, 3.0), (-15.6, 2.6)),
          ((0.4, -1.6), (-0.6, -0.2)), ((-0.6, -0.2), (0.4, 1.2))]


def painter_for(pal, stage=None):
    st = G.STAGE if stage is None else stage

    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'wh'
        nm = p.name
        glow = np.zeros(k, bool)
        if mat == 'gl':
            c = p.V.mean(0)
            r = np.linalg.norm(X - c, axis=1)
            col = np.array(pal['gl'])[np.where(r < 0.6, 1, 0)]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        if mat == 'dk':
            mat = 'gd'
        ramp = pal[mat]
        lv = SK.level(p, X, fi, len(ramp), bias=0.15, ao_w=0.8)
        lv = np.where(S.rim(d, 0.14), lv + 0.6, lv)
        col = np.array(ramp)[S.q(lv, len(ramp))]
        if nm.startswith('cov') or nm.startswith('prim'):  # 羽軸（真ん中の濃い線）
            a0, a1 = p.V[0], p.V[-1]
            col[_seg_d(X, a0, a1) < 0.14] = np.array(pal['line'])
        if mat == 'wh' and nm.startswith('wing') and n[1] > 0.3:
            # 羽の段の線（根元から先へ、後ろへ反る弧）
            ax = np.abs(X[:, 0])
            arc = X[:, 2] - 0.06 * (ax - 8.0) ** 2 * 0.2
            line = (np.abs((ax % 3.0) - 1.5) < 0.18) & (arc > 0.4)
            col[line] = np.array(pal['line'] if st < 2 else ramp[0])
        if mat == 'wh' and nm == 'skull':
            for s in (-1, 1):
                if n[0] * s > 0.5:
                    r = np.hypot(X[:, 1] - 10.4, X[:, 2] + 6.6)
                    col[r < 0.6] = np.array(pal['gd'][2])
                    col[r < 0.32] = np.array(pal['dk'])
        if mat == 'cw':
            col[d < 0.12] = np.array(ramp[0])
        if mat == 'cl':  # 風切りは先ほど霞にほどけて淡くなる（根の 1/3 は白い羽の色）
            t = np.linalg.norm(X - p.V[0], axis=1) / max(np.linalg.norm(p.V[-1] - p.V[0]), 1e-6)
            col[t < 0.35] = np.array(pal['wh'])[S.q(lv, 5)][t < 0.35]
            col[t > 0.75] = np.array(ramp[4])
            col[(t > 0.55) & (t <= 0.75)] = np.array(ramp[3])
        if st >= 1 and mat == 'wh' and n[1] > 0.3:
            segs = list(CRACK1) + (list(CRACK2) if st >= 2 else [])
            XZ = np.stack([-np.abs(X[:, 0]), X[:, 2]], 1)
            dd = np.min([_seg_d(XZ, a, b) for a, b in segs], axis=0)
            if nm == 'torso':
                dd = np.min([_seg_d(X[:, [0, 2]], a, b) for a, b in CRACK2[3:]], axis=0) if st >= 2 else np.full(k, 9.0)
            hit = dd < 0.2
            col[hit] = np.array(pal['gl'][0])
            glow |= hit
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    tiles = []
    for key, pal in PALETTES.items():
        row = []
        for st, (yaw, pit) in ((0, (-30, 25)), (2, (150, 35))):
            F = G.build(None, st)
            prepare(F)
            atlas, glow, uvs = K.bake(F, painter_for(pal, st), 2.0, (512, 512))
            row.append(K.render(F, yaw, pit, (300, 260), 6.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)))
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/mist_bird_mesh_pal_1204.png'))
