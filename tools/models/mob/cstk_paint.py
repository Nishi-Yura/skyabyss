# -*- coding: utf-8 -*-
"""淵の杭のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/cstk_paint.py pal [<出力.png>]     # 配色 3 案の一覧（段 0・段 2）
杭は紫がかった黒い石で、縦の鑿の跡（暗い筋）。淵の紫の割れ目が頭から下へ走り、姿の段が進むほど長い（段 0 短い・_s1 中・_s2 根もとまで）。
結晶は淵の紫で芯が明るい。鎖は錆の茶、骨の破片は生成り、小石は灰、盛り土は灰の黒。光る所は割れ目と結晶だけ（同じ一つの色）。
TEX_STAGES: lordmesh が _s1・_s2 の絵を同じ UV で焼いて入れる（形は同じ）。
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
TEX_STAGES = ('_s1', '_s2')
CRACK_LEN = (9.0, 22.0, 40.0)  # 段ごとの割れ目の長さ（頭 y 37 から下へ）

PALETTES = {
    1: dict(name='1 紫がかった黒い石・淵の紫・錆の鎖',
            st=[(18, 14, 22), (28, 22, 34), (40, 32, 48), (54, 44, 64)],
            cr=[(120, 50, 200), (170, 90, 240), (210, 150, 255), (240, 210, 255)], glow=(190, 110, 255),
            ch=[(70, 34, 20), (96, 48, 28), (124, 64, 36), (150, 82, 46)],
            bn=[(176, 166, 140), (204, 194, 168), (226, 218, 196), (242, 236, 218)],
            pb=[(70, 70, 72), (96, 96, 98), (120, 120, 122), (146, 146, 148)],
            dt=[(22, 20, 22), (32, 30, 32), (44, 40, 42), (58, 54, 54)]),
    2: dict(name='2 灰の黒石・赤い淵・黒い鎖',
            st=[(30, 30, 32), (44, 44, 46), (60, 60, 62), (78, 78, 80)],
            cr=[(160, 20, 40), (210, 40, 60), (250, 90, 100), (255, 170, 170)], glow=(240, 60, 70),
            ch=[(24, 22, 22), (36, 34, 34), (50, 48, 48), (66, 62, 62)],
            bn=[(176, 166, 140), (204, 194, 168), (226, 218, 196), (242, 236, 218)],
            pb=[(70, 70, 72), (96, 96, 98), (120, 120, 122), (146, 146, 148)],
            dt=[(22, 20, 20), (32, 30, 30), (44, 40, 40), (58, 54, 54)]),
    3: dict(name='3 青黒い石・青白い淵・銅の鎖',
            st=[(14, 18, 28), (22, 28, 42), (32, 40, 58), (44, 54, 76)],
            cr=[(40, 120, 220), (80, 170, 250), (150, 215, 255), (220, 245, 255)], glow=(110, 200, 255),
            ch=[(110, 66, 34), (140, 86, 46), (170, 108, 60), (196, 132, 78)],
            bn=[(176, 166, 140), (204, 194, 168), (226, 218, 196), (242, 236, 218)],
            pb=[(70, 70, 72), (96, 96, 98), (120, 120, 122), (146, 146, 148)],
            dt=[(18, 20, 24), (28, 30, 34), (40, 42, 46), (54, 56, 60)]),
}

# 割れ目の筋: 杭の周りの角度（ラジアン）と、ジグザグの振れ
CRACKS = ((-1.9, 0.35), (-0.6, 0.28), (1.2, 0.4), (2.6, 0.3))


def _crack_mask(X, stage):
    y = X[:, 1]
    ang = np.arctan2(X[:, 2] - y * -0.05, X[:, 0])
    ln = CRACK_LEN[stage]
    m = np.zeros(len(X), bool)
    for i, (a0, amp) in enumerate(CRACKS):
        L = ln * (1.0 if i % 2 == 0 else 0.7)
        zig = a0 + amp * np.sign(np.sin(y * 0.9 + i)) * np.abs(((y * 0.45 + i) % 2) - 1)
        da = np.abs(((ang - zig + math.pi) % (2 * math.pi)) - math.pi)
        m |= (da < 0.13) & (y > 37.0 - L) & (y < 37.5)
    return m


def painter_for(pal, stage=None):
    stage = 0 if stage is None else stage

    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'st'
        nm = p.name
        glow = np.zeros(k, bool)
        ramp = pal[mat]
        lv = np.full(k, _lv(n, len(ramp), 0.0))
        lv = np.where(d < 0.15, lv + 1, lv)
        if mat == 'cr':
            c = p.V.mean(0)
            core = np.linalg.norm((X - c)[:, [0, 2]], axis=1) < 0.45
            lv = np.where(core, 3, np.clip(lv, 0, 2))
            glow[:] = True
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        if mat == 'st' and (nm.startswith('tier') or nm.startswith('lip')):
            ang = np.arctan2(X[:, 2], X[:, 0])
            chisel = (np.abs(((ang * 6 / math.pi) % 1.0) - 0.5) < 0.07) & (X[:, 1] % 5.0 < 3.6)
            col[chisel] = np.array(ramp[0])
            cr = _crack_mask(X, stage)
            col[cr] = np.array(pal['glow'])
            glow |= cr
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import cstk_gen as G
    tiles = []
    F = G.build()
    for key, pal in PALETTES.items():
        row = []
        for st in (0, 2):
            atlas, glow, uvs = K.bake(F, painter_for(pal, st), 2.0, (512, 512))
            row.append(K.render(F, -35, 10, (300, 420), 7.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)))
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (610 * 3, 450), (20, 22, 30, 255))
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/circuit_stake_mesh_pal_1204.png'))
