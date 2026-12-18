# -*- coding: utf-8 -*-
"""月の欠片の盾のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/cshd_paint.py pal [<出力.png>]     # 配色 3 案の一覧（外・内）
外（+Z）は月の砂の岩肌に、クレーターの輪（暗い輪と明るい縁）。瘤は玄武岩の青黒。内（-Z）の鏡は銀で、星の点と線（淡い金）が光る。
形の段（深淵の歪み・崩れ）は meshstage.staged（暗く・光る割れ目が増える）。
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402
import meshstage  # noqa: E402
import skinkit as S  # noqa: E402
SK = None


def prepare(parts):
    global SK
    SK = S.Skin(parts)


ROOT = Path(__file__).resolve().parents[3]
PICK = 1
TEX_STAGES = ('_s1', '_s2')

PALETTES = {
    1: dict(name='1 月の砂の灰・青黒の縁取り・銀の鏡・金の星',
            rk=[(92, 90, 88), (118, 116, 110), (144, 142, 134), (170, 168, 158), (196, 194, 184)],
            bs=[(24, 28, 38), (36, 42, 56), (52, 60, 76), (70, 80, 98), (94, 104, 124)],
            mr=[(118, 126, 144), (150, 158, 174), (186, 192, 206), (218, 222, 232), (244, 246, 250)],
            crack=(70, 68, 66), gl=(255, 220, 130), gl2=(255, 246, 210)),
}

CRATERS = ((-4.2, 27.4, 1.3), (-4.6, 20.2, 1.0), (-1.6, 30.4, 0.8), (-2.2, 17.6, 1.1), (-5.4, 24.0, 0.7))
STARS = ((-4.6, 24.8), (-3.6, 28.6), (-2.6, 19.2), (-0.6, 30.0), (-4.0, 21.0), (1.0, 17.8))


def _rgba(col):
    return np.concatenate([col, np.full((len(col), 1), 255)], 1).astype(np.uint8)


def _painter_for(pal, stage=None):
    import cshd_gen as G

    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'rk'
        nm = p.name
        glow = np.zeros(k, bool)
        ramp = pal[mat]
        lv = SK.level(p, X, fi, len(ramp), bias=0.1, ao_w=1.0)
        lv = np.where(S.rim(d, 0.4), lv + 0.8, lv)
        col = np.array(ramp)[S.q(lv, len(ramp))]
        nrm = SK.normal(p, X, fi)
        if nm == 'band':
            out = nrm[:, 2] > 0.3
            for cx, cy, r in CRATERS:
                dist = np.hypot(X[:, 0] - cx, X[:, 1] - cy)
                col[out & (np.abs(dist - r) < 0.26)] = np.array(ramp[0])
                col[out & (np.abs(dist - r - 0.35) < 0.16)] = np.array(ramp[4])
            ang = np.degrees(np.arctan2(X[:, 1] - G.CY, X[:, 0] - G.CX))
            rr = np.hypot(X[:, 0] - G.CX, X[:, 1] - G.CY)
            zz = rr - G.R - 0.9 * np.sin(np.radians(ang) * 7.0)  # 帯をはしる稲妻形のひび
            col[out & (np.abs(zz) < 0.16) & (np.abs(ang - 180) < 50)] = np.array(pal['crack'])
        elif nm.startswith('crater'):
            rr = np.hypot(X[:, 0] - p.V[:, 0].mean(), X[:, 1] - p.V[:, 1].mean())
            rmax = np.hypot(p.V[:, 0] - p.V[:, 0].mean(), p.V[:, 1] - p.V[:, 1].mean()).max()
            col[rr < rmax * 0.62] = np.array(ramp[0])  # 底は暗い
            col[(rr < rmax * 0.62) & (X[:, 1] > p.V[:, 1].mean() + rmax * 0.2)] = np.array(ramp[1])
            col[(rr > rmax * 0.62) & (rr < rmax * 0.8) & (X[:, 1] > p.V[:, 1].mean())] = np.array(ramp[4])  # 縁の上が光る
        elif mat == 'bs':
            col[d < 0.1] = np.array(ramp[4])  # 玄武岩の面の稜は明るく
        if mat == 'mr':
            band = np.clip((nrm[:, 1] * 0.7 + nrm[:, 0] * 0.3 + 1) * 2.4, 0, 4.99).astype(int)  # 鏡は空を映した帯
            col = np.array(ramp)[band]
            col[d < 0.1] = np.array(ramp[0])
            if n[2] < -0.3:
                st = np.zeros(k, bool)
                for i, (sx, sy) in enumerate(STARS):
                    core = (np.abs(X[:, 0] - sx) < 0.55) & (np.abs(X[:, 1] - sy) < 0.55)
                    st |= core
                    if i + 1 < len(STARS) and i % 2 == 0:  # 星座の線
                        ex, ey = STARS[i + 1]
                        v = np.array([ex - sx, ey - sy])
                        L = np.linalg.norm(v)
                        v = v / L
                        q = np.stack([X[:, 0] - sx, X[:, 1] - sy], 1)
                        tt = q @ v
                        perp = np.abs(q[:, 0] * v[1] - q[:, 1] * v[0])
                        st |= (perp < 0.26) & (tt > 0) & (tt < L)
                col[st] = np.array(pal['gl'])
                for sx, sy in STARS:
                    col[(np.abs(X[:, 0] - sx) < 0.22) & (np.abs(X[:, 1] - sy) < 0.22)] = np.array(pal['gl2'])
                glow |= st
        return _rgba(col), glow
    return paint


painter_for = meshstage.staged(_painter_for, 'gl')


def pal_sheet(out):
    import cshd_gen as G
    tiles = []
    F = G.build()
    prepare(F)
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, (512, 512))
        row = [K.render(F, yaw, 8, (300, 300), 13.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw in (160, -20)]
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/core_shard_mesh_pal_1204.png'))
