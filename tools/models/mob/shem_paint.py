# -*- coding: utf-8 -*-
"""影抱きのメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/shem_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め前・斜め後ろ）
体は藍の墨で、裾の襞の谷は暗い。裾の下ほど床の影へ溶けて暗くなる。頭巾の口の奥（仮面のまわり）は闇。
月の岩は白灰で、丸い窪み（クレーター）の暗い輪。仮面は暗い月の岩に左の縁だけ細い三日月（白）、斜めの目の切れ目（闇）。
黒い珠は深い黒に艶の点。光る所は珠を囲む星灯りの輪だけ（淡い青白）。
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402
from abfl_paint import _lv  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
PICK = 1
ATLAS = (1024, 1024)

PALETTES = {
    1: dict(name='1 藍の墨・白灰の月の岩・青白い星灯り',
            ink=[(14, 16, 34), (22, 26, 50), (32, 38, 68), (44, 52, 88)],
            mr=[(120, 120, 126), (152, 152, 158), (184, 184, 190), (212, 212, 218)],
            mk=[(40, 42, 50), (54, 56, 66), (70, 72, 84), (88, 90, 104)],
            ob=[(6, 6, 10), (10, 10, 16), (16, 16, 24), (90, 96, 130)],
            void=(4, 4, 8), gl=(200, 230, 255)),
    2: dict(name='2 黒紫の墨・砂色の月の岩・紫の星灯り',
            ink=[(22, 12, 30), (34, 20, 46), (48, 30, 64), (64, 42, 84)],
            mr=[(150, 136, 110), (180, 166, 138), (206, 192, 164), (228, 216, 190)],
            mk=[(60, 52, 44), (76, 68, 58), (94, 84, 72), (114, 102, 88)],
            ob=[(8, 4, 10), (14, 8, 18), (22, 12, 28), (120, 90, 150)],
            void=(6, 2, 8), gl=(220, 180, 255)),
    3: dict(name='3 灰の墨・青白い月の岩・金の星灯り',
            ink=[(30, 30, 34), (42, 42, 48), (56, 56, 64), (72, 72, 82)],
            mr=[(130, 150, 170), (160, 180, 200), (190, 208, 224), (216, 230, 242)],
            mk=[(44, 52, 62), (58, 68, 80), (74, 86, 100), (92, 106, 122)],
            ob=[(6, 6, 8), (10, 10, 14), (16, 16, 22), (110, 110, 120)],
            void=(4, 4, 6), gl=(255, 230, 150)),
}

CRATERS = [(0.6, 0.3, 0.8), (-0.5, -0.4, 0.55), (0.2, -0.8, 0.4), (-0.7, 0.6, 0.35)]


def painter_for(pal, stage=None):
    import shem_gen as G

    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'ink'
        nm = p.name
        glow = np.zeros(k, bool)
        gl = np.array(pal['gl'])
        if mat == 'gl':
            return np.concatenate([np.tile(gl, (k, 1)), np.full((k, 1), 255)], 1).astype(np.uint8), np.ones(k, bool)
        ramp = pal['mk'] if nm == 'mask' else pal[mat]
        lv = np.full(k, _lv(n, len(ramp), 0.0))
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        if nm == 'skirt':
            th = np.arctan2(X[:, 0], -(X[:, 2] + 1.0))
            valley = np.cos(12 * th) < -0.6
            col[valley] = np.array(ramp[0])
            col[X[:, 1] < 6.0] = np.array(ramp[0])
        if nm == 'pool':
            col[:] = np.array(pal['void'])
        if nm == 'hood' and n[2] < -0.4:
            col[(np.abs(X[:, 0]) < 5.2) & (X[:, 1] < 59.0)] = np.array(pal['void'])
        if nm.startswith('flap') and n[0] * (1 if 'r' in nm[-1] else -1) < -0.3:
            col[:] = np.array(pal['void'])
        if nm in ('crag_l', 'crag_r') and abs(n[2]) > 0.3:
            c = G.P(-11.5, 46.6, -0.6) if nm == 'crag_l' else G.P(10.4, 45.6, -0.6)
            sc = 2.4 if nm == 'crag_l' else 1.5
            for cx, cy, r in CRATERS:
                rr = np.hypot(X[:, 0] - c[0] - cx * sc * 1.6, X[:, 1] - c[1] - cy * sc * 1.6)
                col[(rr < r * sc) & (rr > r * sc - 0.45)] = np.array(ramp[0])
        if nm == 'mask' and n[2] < -0.3:
            cx, cy = -0.2, 53.4
            u, w = (X[:, 0] - cx) / 4.4, (X[:, 1] - cy) / 5.0
            r = np.hypot(u, w)
            moon = (r > 0.78) & (r < 0.96) & (u < -0.25)
            col[moon] = np.array(pal['mr'][3])
            for s in (1, -1):
                ey = 54.4 + 0.25 * s * (X[:, 0] - s * 1.6)
                slit = (np.abs(X[:, 1] - ey) < 0.3) & (np.abs(X[:, 0] - s * 1.6) < 1.1)
                col[slit] = np.array(pal['void'])
        if mat == 'ob':
            hl = np.hypot(X[:, 0] - (G.OC[0] - 1.6), X[:, 1] - (G.OC[1] + 1.8)) < 0.9
            col[hl & (n[2] < -0.3)] = np.array(ramp[3])
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import shem_gen as G
    tiles = []
    F = G.build()
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, (1024, 1024))
        row = [K.render(F, yaw, pit, (300, 380), 4.4, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((-25, 8), (150, 10))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (610 * 3, 410), (20, 22, 30, 255))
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/shadow_embracer_mesh_pal_1204.png'))

TEX_STAGES = ('_s1', '_s2')  # 月の段の絵（描き手が段 2・3 で <名前>_s1/_s2.png を読む。今は段で肌を変えない）
