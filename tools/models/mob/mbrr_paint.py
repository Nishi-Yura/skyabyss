# -*- coding: utf-8 -*-
"""鏡背負いのメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/mbrr_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め前・斜め後ろ）
甲羅は玄武岩の青黒で、上から見た六角の甲板を銀の線で描く。縁は 1 段明るい。皮は月の砂の灰で、暗い鱗の点の格子。
銀は縁が明るい。鏡の面は淡い青で、斜めのきらめきの帯 2 本。嘴は白。光る所は星の結晶だけ（淡い金、真ん中が白）。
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
TEX_STAGES = ('_s1', '_s2')  # 月の段の絵（描き手が段 2・3 で <名前>_s1/_s2.png を読む。今は段で肌を変えない）

PALETTES = {
    1: dict(name='1 青黒の玄武岩・灰の皮・銀・淡い青の鏡・月長石（12/05 skinkit）',
            sh=[(16, 20, 30), (24, 30, 42), (34, 42, 58), (46, 56, 76), (62, 74, 98)], line=(170, 178, 196), crack=(10, 12, 20),
            sk=[(80, 80, 86), (102, 102, 108), (126, 126, 132), (150, 150, 156), (176, 176, 182)], scl=(70, 70, 78),
            sv=[(112, 118, 132), (150, 156, 170), (184, 190, 202), (212, 218, 228), (240, 244, 250)],
            mr=[(130, 172, 206), (156, 196, 226), (184, 218, 240), (210, 236, 248), (236, 248, 254)],
            ms=[(110, 130, 170), (140, 162, 200), (170, 192, 224), (200, 218, 240), (230, 240, 252)],
            bn=[(190, 188, 180), (210, 208, 200), (226, 224, 218), (240, 238, 232), (250, 249, 246)],
            gl=[(255, 222, 130), (255, 250, 226)]),
}


def _hex_edge(X):
    q = (np.sqrt(3) / 3.0 * X[:, 0] - X[:, 2] / 3.0) / 3.6
    r_ = (2.0 / 3.0 * X[:, 2]) / 3.6
    cx, cz = q, r_
    cy = -cx - cz
    rx, ry, rz = np.round(cx), np.round(cy), np.round(cz)
    dx, dy, dz = np.abs(rx - cx), np.abs(ry - cy), np.abs(rz - cz)
    fixx = (dx > dy) & (dx > dz)
    fixy = ~fixx & (dy > dz)
    rx = np.where(fixx, -ry - rz, rx)
    ry = np.where(fixy, -rx - rz, ry)
    rz = np.where(~fixx & ~fixy, -rx - ry, rz)
    hd = (np.abs(cx - rx) + np.abs(cy - ry) + np.abs(cz - rz)) / 2.0
    return hd


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'sh'
        nm = p.name
        glow = np.zeros(k, bool)
        if mat == 'gl':
            c = p.V.mean(0)
            r = np.linalg.norm(X - c, axis=1)
            col = np.array(pal['gl'])[np.where(r < 0.6, 1, 0)]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        ramp = pal[mat]
        lv = SK.level(p, X, fi, len(ramp), 0.15 if mat in ('sv', 'mr', 'ms') else 0.0, 1.0)
        lv = np.where(S.rim(d, 0.3), lv + 0.7, lv)
        col = np.array(ramp)[S.q(lv, len(ramp))]
        if mat == 'sh' and nm == 'carapace':
            hd = _hex_edge(X)
            col[(hd > 0.49) & (hd <= 0.555)] = np.array(ramp[2])
            col[(hd > 0.555) & (X[:, 1] > 5.8)] = np.array(pal['line'])
            # 甲板の真ん中の年輪の輪
            col[(np.abs(hd - 0.28) < 0.025) & (X[:, 1] > 6.5)] = np.array(ramp[0])
            # 細いひび（斜めの折れ線）
            cr = np.abs(((X[:, 0] * 1.3 + X[:, 2] * 0.7) % 5.3) - 2.6 + 0.5 * np.sin(X[:, 2] * 1.7)) < 0.09
            col[cr & (hd < 0.49) & (X[:, 1] > 7.0)] = np.array(pal['crack'])
        if mat == 'sh' and nm.startswith('marg'):
            col[d < 0.1] = np.array(ramp[4])
            col[(np.abs(X[:, 1] - 5.0) < 0.12)] = np.array(pal['line'])
        if mat == 'sh' and nm.startswith('brow'):
            col[d < 0.12] = np.array(ramp[4])
        if mat == 'sk':
            g = (np.abs(((X[:, 0] + X[:, 1]) % 1.4) - 0.7) < 0.12) & (np.abs(((X[:, 2] - X[:, 1]) % 1.4) - 0.7) < 0.12)
            col[g] = np.array(pal['scl'])
            if nm in ('wattle', 'neck'):
                col[np.abs((X[:, 1] % 0.8) - 0.4) > 0.34] = np.array(ramp[0])
            if nm == 'skull' and n[2] < -0.3:
                for s_ in (-1, 1):
                    r = np.hypot(X[:, 0] - s_ * 1.5, X[:, 1] - 9.0)
                    col[r < 0.5] = np.array(pal['crack'])
                    col[(r < 0.2)] = np.array(pal['mr'][4])
        if mat in ('sv', 'bn'):
            col[d < 0.12] = np.array(ramp[4])
        if mat == 'sv' and nm == 'cres':
            col[(d > 0.3) & (d < 0.42)] = np.array(ramp[1])
        if mat == 'mr':
            s_ = X[:, 0] * 0.8 + X[:, 1] * 0.6
            col[(np.abs(s_ - 13.0) < 0.35) | (np.abs(s_ - 15.6) < 0.2)] = np.array(ramp[4])
        if mat == 'ms':
            col[(d > 0.3) & (((X[:, 1] * 2.0 + X[:, 0]) % 1.6) < 0.18)] = np.array(ramp[4])
            col[d < 0.1] = np.array(ramp[4])
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import mbrr_gen as G
    tiles = []
    F = G.build()
    prepare(F)
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, (512, 512))
        row = [K.render(F, yaw, pit, (300, 260), 7.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((-30, 20), (140, 25))]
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/mirror_bearer_mesh_pal_1204.png'))
