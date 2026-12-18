# -*- coding: utf-8 -*-
"""塩の抜け殻のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/shusk_paint.py pal [<出力.png>]     # 配色 3 案の一覧（形 1・形 3）
塩の肌に黒い割れ目（胸と顔を斜めに走る折れ線）、結晶は面ごとに明暗をはっきり、角が明るい。
光るのは眼の奥だけ。段 2 は割れ目が増え、段 3 は割れ目が冷たく光る。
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
    1: {'name': '1 青白い塩・水色の結晶・冷たい白',
        'sa': [(120, 132, 146), (164, 176, 188), (204, 214, 222), (232, 238, 242)],
        'cr': [(96, 150, 176), (140, 196, 214), (186, 226, 238), (228, 246, 252)],
        'dk': [(8, 10, 16), (20, 24, 34)],
        'gl': [(170, 230, 255), (220, 246, 255), (255, 255, 255)]},
    2: {'name': '2 灰の塩・桃色の岩塩・赤い光',
        'sa': [(116, 110, 112), (156, 148, 150), (196, 188, 188), (226, 220, 218)],
        'cr': [(170, 100, 110), (210, 140, 146), (236, 180, 182), (250, 220, 220)],
        'dk': [(14, 8, 10), (30, 18, 22)],
        'gl': [(255, 90, 80), (255, 160, 140), (255, 230, 220)]},
    3: {'name': '3 黄ばんだ塩・白い結晶・青い光',
        'sa': [(140, 128, 100), (180, 168, 136), (214, 204, 174), (238, 232, 208)],
        'cr': [(160, 170, 180), (200, 208, 216), (230, 236, 240), (250, 252, 254)],
        'dk': [(12, 10, 8), (28, 24, 18)],
        'gl': [(100, 170, 255), (170, 210, 255), (235, 245, 255)]},
}


def _crack(X, seed, amp=0.9, per=1.3, w=0.3):
    """斜めに走る折れ線の割れ目（seed で位置と向きを変える）"""
    a = 0.6 + seed * 0.7
    u = X[:, 0] * np.cos(a) + X[:, 1] * np.sin(a)
    t = -X[:, 0] * np.sin(a) + X[:, 1] * np.cos(a)
    zig = np.abs(((u / per) % 2.0) - 1.0) * amp
    return np.abs(t - (seed * 2.3 % 3.0 - 1.5) - zig) < w


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        import shusk_gen as G
        st = stage or G.STAGE or 1
        k = len(X)
        mat = p.mat if p.mat in pal else 'sa'
        ramp = pal[mat]
        glow = np.zeros(k, bool)
        g = np.array(pal['gl'])
        if mat == 'gl':
            col = g[np.where(d < 0.2, 1, 2)]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        lv = np.full(k, _lv(n, len(ramp), -0.08 * (st - 1)))
        if mat == 'cr':
            lv = np.where(d < 0.2, lv + 1, lv)  # 結晶の角が明るい
        if mat == 'sa':
            crust = (((X[:, 1] + 0.35 * np.sin(X[:, 0] * 0.9)) % 3.6) < 0.45) & (p.name in ('trunk', 'trunkup', 'hump', 'pelvis'))  # 胴だけに塩の層の筋
            lv = np.where(crust, lv - 1, lv)
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        cr = np.zeros(k, bool)
        if mat == 'sa' and n[2] < -0.2 and p.name in ('trunk', 'trunkup', 'skull', 'jaw', 'arm_l_u', 'arm_r_u'):
            Y = X - G.PIV['body']
            seeds = (0, 1) if st == 1 else (0, 1, 2, 3)
            for sd in seeds:
                cr = cr | _crack(Y, sd)
        if mat == 'sa' and p.name.endswith(('_t', '_f')) and st >= 2:
            cr = cr | _crack(X, 5, 0.6, 1.0, 0.18)
        if st >= 3:
            col[cr] = g[0]
            glow = glow | cr
            if p.name in ('trunk',):  # 割れた胴の断面
                cut = n[1] > 0.5
                col[cut] = g[0]
                glow = glow | cut
            if p.name == 'trunkup':
                cut = n[1] < -0.5
                col[cut] = g[0]
                glow = glow | cut
        else:
            col[cr] = np.array(pal['dk'][0])
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import shusk_gen as G
    tiles = []
    for key, pal in PALETTES.items():
        row = []
        for st in (1, 3):
            F = G.build(None, st)
            atlas, glow, uvs = K.bake(F, painter_for(pal, st), 4.0, (1024, 1024))
            row.append(K.render(F, -30, 10, (360, 400), 8.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)))
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (730 * 3, 430), (20, 22, 30, 255))
    dr = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 18)
    for i, (nm, row) in enumerate(tiles):
        dr.text((i * 730 + 6, 4), nm + '（形 1・形 3）', fill=(230, 230, 230), font=font)
        for j, im in enumerate(row):
            sheet.paste(im, (i * 730 + j * 360, 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    if sys.argv[1] == 'pal':
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/abyss_salt_husk_mesh_pal_1204.png'))
