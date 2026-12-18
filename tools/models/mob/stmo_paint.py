# -*- coding: utf-8 -*-
"""雷蛾のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/stmo_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め前・上）
胴は青灰の綿毛、腹に紺の縞 3 本。襟は白。複眼は黒に白い光の点。翅は鈍い青で、縁は紺、外の縁に白い房の点。
前翅を横切る稲妻のジグザグの帯（淡い黄）と、後翅の目玉の輪（紺に淡い黄の芯）。光るのは稲妻の帯と後翅の芯だけ。
帯電の絵（stage='charge'）: 翅の面を淡い黄に、帯は白く（光らない所は lordmesh が黒にする）。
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
CHARGE = True

PALETTES = {
    1: dict(name='1 青灰の綿毛・鈍い青の翅・紺の縁・淡い黄の稲妻',
            fz=[(66, 76, 96), (88, 100, 120), (112, 124, 144), (138, 150, 168), (166, 176, 192)],
            wh=[(196, 200, 208), (218, 222, 228), (234, 236, 240), (246, 247, 250)],
            wg=[(40, 58, 92), (54, 76, 114), (72, 96, 138), (92, 118, 160), (116, 142, 182)],
            vn=[(20, 26, 52), (28, 36, 68), (38, 48, 86), (52, 64, 106)],
            ey=[(8, 8, 12), (14, 14, 20), (22, 22, 30), (34, 34, 44)],
            lg=[(40, 46, 62), (56, 62, 80), (72, 80, 100), (92, 100, 120)],
            bolt=(250, 236, 150), fringe=(232, 236, 244), charge=(255, 244, 190)),
}


def painter_for(pal, stage=None):
    import stmo_gen as G
    charge = stage == 'charge'

    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'fz'
        nm = p.name
        glow = np.zeros(k, bool)
        ramp = pal[mat]
        lv = SK.level(p, X, fi, len(ramp), bias=0.1, ao_w=0.8)
        if mat != 'wg':
            lv = np.where(S.rim(d, 0.15), lv + 0.7, lv)
        col = np.array(ramp)[S.q(lv, len(ramp))]
        if nm.startswith('tuft'):  # 逆立つ毛の先は帯電して淡い黄
            c = p.V.mean(0)
            far = np.linalg.norm(X - c, axis=1) > 0.55
            tip = far & ((X - c) @ (p.V[-1] - c) > 0)
            col[tip] = np.array(pal['bolt'])
        if mat == 'wg':
            ax = np.abs(X[:, 0])
            col[d < 0.35] = np.array(pal['vn'][2])
            if nm.startswith('fore'):
                # 外の縁の白い房（点）
                fr = (d < 0.35) & (ax > 9.0) & (np.abs((ax * 1.3) % 1.6 - 0.8) < 0.35) & (X[:, 2] < 6.0)
                col[fr] = np.array(pal['fringe'])
                # 稲妻のジグザグの帯（根から翼端へ）
                zc = 1.2 + 0.32 * (ax - 1.0) + 1.0 * np.abs(((ax * 0.55) % 2.0) - 1.0) - 0.5
                bolt = (np.abs(X[:, 2] - zc) < 0.55) & (ax > 2.5) & (d >= 0.35)
                col[bolt] = np.array(pal['bolt'])
                glow |= bolt
            elif nm.startswith('hind'):
                q = np.hypot(ax - 6.6, X[:, 2] + 6.0)
                col[(q < 1.7) & (q > 0.8)] = np.array(pal['vn'][1])
                core = q < 0.8
                col[core] = np.array(pal['bolt'])
                glow |= core
            if charge:
                body = ~glow & (d >= 0.35)
                col[body] = np.array(pal['charge'])
                col[glow] = (255, 255, 255)
                glow |= body
        elif charge:
            pass
        if nm == 'abdomen':
            r = np.abs(((X[:, 2] + 0.8) % 2.4) - 1.2) < 0.32
            col[r & (X[:, 2] < -1.5)] = np.array(pal['vn'][1])
        if nm.startswith('eye_'):
            s = 1 if nm.endswith('l') else -1
            col[np.hypot(X[:, 0] - s * 1.35, X[:, 1] - 8.0) < 0.3] = np.array(pal['wh'][3])
        if nm.startswith('comb'):
            stripe = np.abs((np.linalg.norm(X - G.PIV['antennae'], axis=1) * 2.4) % 1.0 - 0.5) < 0.18
            col[stripe] = np.array(ramp[0])
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import stmo_gen as G
    tiles = []
    F = G.build()
    prepare(F)
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 4.0, (512, 512))
        row = [K.render(F, yaw, pit, (300, 260), 8.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((145, 20), (180, 70))]
        tiles.append((pal['name'], row))
    at, gl, uvs = K.bake(F, painter_for(PALETTES[PICK], 'charge'), 4.0, (512, 512))
    a = np.asarray(at).copy()
    a[~gl] = (0, 0, 0, 255)
    chg = K.render(F, 180, 70, (300, 260), 8.0, G.VIEW_C, atlas=Image.fromarray(a, 'RGBA'), uvs=uvs, bg=(0, 0, 0, 255))
    sheet = Image.new('RGBA', (610 * 3 + 310, 290), (20, 22, 30, 255))
    dr = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for i, (nm, row) in enumerate(tiles):
        dr.text((i * 610 + 6, 4), nm, fill=(230, 230, 230), font=font)
        for j, im in enumerate(row):
            sheet.paste(im, (i * 610 + j * 300, 30))
    dr.text((1830 + 6, 4), '帯電の足す光（案 %d）' % PICK, fill=(230, 230, 230), font=font)
    sheet.paste(chg, (1830, 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    if sys.argv[1] == 'pal':
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/static_moth_mesh_pal_1204.png'))
