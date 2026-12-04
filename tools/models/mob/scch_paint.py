# -*- coding: utf-8 -*-
"""煤の子のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/scch_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め前・形 2 の斜め後ろ）
体は煤の黒茶で、蓋の縁と棘の縁に一段明るい線。腹は灰白の帯。目は蓋の前の灰白の点（光らない）。歯と爪は骨の白。口の中は暗い赤。
光るのは頭の上の燠だけ。煙は灰で先ほど淡い。形 1 は全体を一段暗くし、体と蓋に燠の色の割れ目（光る）。形 2 は割れ目が長い。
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
    1: dict(name='1 煤の黒茶・灰白の腹・骨の白・橙の燠',
            st=[(18, 16, 14), (30, 27, 23), (45, 40, 35), (68, 61, 54)],
            ab=[(98, 91, 84), (126, 118, 108), (158, 150, 141), (190, 184, 174)],
            bn=[(160, 152, 132), (200, 192, 172), (226, 220, 202), (247, 243, 230)],
            mo=[(42, 8, 6), (58, 12, 8), (90, 22, 14), (124, 35, 22)],
            sm=[(70, 66, 62), (96, 92, 86), (124, 120, 114), (156, 152, 146)],
            em=(240, 125, 28), em2=(255, 195, 94), eye=(200, 194, 184)),
    2: dict(name='2 灰黒・赤茶の腹・黄ばんだ骨・赤い燠',
            st=[(24, 24, 26), (38, 38, 42), (56, 56, 60), (80, 80, 86)],
            ab=[(96, 60, 44), (122, 80, 60), (150, 104, 80), (178, 130, 104)],
            bn=[(150, 132, 96), (184, 166, 124), (210, 194, 152), (232, 220, 182)],
            mo=[(30, 4, 4), (48, 8, 8), (76, 14, 12), (110, 24, 20)],
            sm=[(60, 60, 64), (84, 84, 90), (110, 110, 118), (140, 140, 148)],
            em=(220, 60, 30), em2=(255, 150, 90), eye=(230, 200, 160)),
    3: dict(name='3 焦げ茶・砂の腹・白い骨・黄の燠',
            st=[(36, 24, 16), (52, 36, 24), (72, 52, 36), (98, 72, 50)],
            ab=[(150, 132, 104), (176, 158, 128), (200, 184, 154), (222, 210, 182)],
            bn=[(180, 176, 166), (214, 210, 200), (234, 232, 224), (250, 249, 244)],
            mo=[(50, 14, 8), (70, 20, 12), (100, 32, 18), (136, 48, 28)],
            sm=[(84, 78, 70), (110, 104, 96), (140, 134, 126), (170, 166, 158)],
            em=(250, 190, 50), em2=(255, 236, 150), eye=(220, 214, 200)),
}


def _crack(X, axis_a, axis_b, period, w):
    zz = 0.35 * np.abs(((X[:, axis_a] * 0.9) % 2.0) - 1.0)
    return np.abs(((X[:, axis_b] + zz) % period) - period / 2) < w


def painter_for(pal, stage=None):
    import scch_gen as G
    st = G.STAGE if stage is None else stage

    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if (p.mat in pal or p.mat == 'em') else 'st'
        nm = p.name
        glow = np.zeros(k, bool)
        if mat == 'em':
            col = np.tile(np.array(pal['em']), (k, 1))
            col[(n[1] > 0.4) | (d < 0.06)] = np.array(pal['em2'])
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), np.ones(k, bool)
        ramp = pal[mat]
        lv = np.full(k, _lv(n, len(ramp), -0.12 if (st >= 1 and mat == 'st') else 0.0))
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        if mat == 'st' and (nm == 'rim' or nm.startswith('fluff')):
            col[d < 0.08] = np.array(ramp[3])
        if mat == 'sm':
            t = (X[:, 1] - X[:, 1].min()) / max(1e-6, X[:, 1].max() - X[:, 1].min())
            col[t > 0.6] = np.array(ramp[3])
        if nm == 'lid' and n[2] < -0.3:   # 目
            for s in (1, -1):
                col[np.hypot(X[:, 0] - s * 1.0, (X[:, 1] - 3.85) * 1.2) < 0.28] = np.array(pal['eye'])
        if st >= 1 and nm in ('ball', 'lid'):   # 光る割れ目
            per = 2.6 if st == 1 else 1.6
            cr = _crack(X, 1, 0, per, 0.09) & (X[:, 1] > (2.6 if nm == 'ball' else 4.2))
            col[cr] = np.array(pal['em'])
            glow |= cr
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import scch_gen as G
    tiles = []
    for key, pal in PALETTES.items():
        row = []
        for yaw, pit, st in ((-35, 12, 0), (140, 14, 2)):
            F = G.build(None, st)
            atlas, glow, uvs = K.bake(F, painter_for(pal, st), 8.0, (512, 512))
            row.append(K.render(F, yaw, pit, (300, 260), 28.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)))
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (610 * 3, 290), (20, 22, 30, 255))
    dr = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for i, (nm, row) in enumerate(tiles):
        dr.text((i * 610 + 6, 4), nm + '（右は形 2）', fill=(230, 230, 230), font=font)
        for j, im in enumerate(row):
            sheet.paste(im, (i * 610 + j * 300, 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    if sys.argv[1] == 'pal':
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/soot_child_mesh_pal_1204.png'))
