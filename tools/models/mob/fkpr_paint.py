# -*- coding: utf-8 -*-
"""望の灯守のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。
  python -I tools/models/mob/fkpr_paint.py pal [<出力.png>]     # 配色 3 案の一覧
長衣は青灰で、各段の裾の帯に満ち欠けの円の列（白い円に影の弦）。影の布は紺で縦の襞の筋。銀は縁が暗い。
黒い硝子は黒に斜めの映り込みの筋（青灰）。満月の珠（gl）だけ光る: 外は淡い金、芯は白、薄い海の影の斑。
段の絵 _s1・_s2（TEX_STAGES）は始祖と同じ式で暗くした写し（光る画素はそのまま）。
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
from fndr_paint import STAGE_TINT  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
PICK = 1
ATLAS = (1024, 2048)
TEX_STAGES = ('_s1', '_s2')
HEMS = (23.0, 12.5, 0.6)

PALETTES = {
    1: dict(name='1 青灰の長衣・紺の影・銀・淡い金の満月',
            rb=[(70, 82, 104), (96, 110, 134), (124, 138, 162), (150, 164, 186)], moon=(226, 230, 238),
            sh=[(18, 22, 40), (26, 32, 56), (36, 44, 72), (48, 58, 90)],
            sv=[(110, 116, 130), (156, 162, 176), (196, 202, 214), (230, 234, 242)],
            gs=[(8, 10, 16), (14, 16, 24)], ref=(70, 84, 110),
            gl=(255, 236, 170), gl2=(255, 252, 236), sea=(230, 206, 140)),
    2: dict(name='2 白い長衣・墨の影・銀・青白い満月',
            rb=[(150, 156, 168), (186, 190, 200), (214, 216, 224), (236, 238, 242)], moon=(90, 100, 130),
            sh=[(14, 14, 20), (22, 22, 30), (32, 32, 42), (44, 44, 56)],
            sv=[(110, 116, 130), (156, 162, 176), (196, 202, 214), (230, 234, 242)],
            gs=[(8, 10, 16), (14, 16, 24)], ref=(70, 84, 110),
            gl=(200, 230, 255), gl2=(245, 250, 255), sea=(150, 190, 230)),
    3: dict(name='3 紫の長衣・黒の影・金・橙の満月',
            rb=[(70, 54, 96), (96, 76, 126), (124, 100, 154), (150, 126, 180)], moon=(230, 220, 240),
            sh=[(14, 10, 20), (22, 16, 32), (32, 24, 46), (44, 34, 60)],
            sv=[(130, 100, 50), (180, 144, 76), (216, 184, 110), (240, 216, 150)],
            gs=[(8, 8, 12), (14, 14, 20)], ref=(90, 70, 110),
            gl=(255, 190, 110), gl2=(255, 236, 200), sea=(230, 150, 90)),
}


def _base(pal):
    def paint(p, X, n, d, fi):
        k = len(X)
        nm = p.name
        mat = p.mat if p.mat in pal else 'rb'
        ramp = pal[mat]
        if mat == 'gl':
            c = X.mean(0)
            q = X - c
            col = np.tile(np.array(pal['gl']), (k, 1))
            sea = (np.sin(q[:, 0] * 1.4 + q[:, 1] * 0.9) + np.sin(q[:, 1] * 1.7 - q[:, 2])) > 1.1
            col[sea] = np.array(pal['sea'])
            col[d > 0.5] = np.array(pal['gl2'])
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), np.ones(k, bool)
        if mat == 'gs':
            col = np.tile(np.array(ramp[0]), (k, 1))
            col[((X[:, 1] + X[:, 0] * 0.9) % 3.6) < 0.45] = np.array(pal['ref'])
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), np.zeros(k, bool)
        lv = np.full(k, _lv(n, len(ramp), 0.0))
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        if mat == 'sv':
            col[d < 0.1] = np.array(ramp[0])
        if mat == 'sh':
            ang = np.arctan2(X[:, 0], X[:, 2] - 1.0)
            col[np.abs((ang * 5.0) % 1.0 - 0.5) < 0.06] = np.array(ramp[0])  # 縦の襞
        if mat == 'rb' and nm.startswith('tier') and abs(n[1]) < 0.7:
            y1 = HEMS[int(nm[-1])]
            band = (X[:, 1] > y1 + 0.9) & (X[:, 1] < y1 + 3.3)
            ang = np.arctan2(X[:, 0], X[:, 2] - 1.0)
            r = np.linalg.norm(X[:, [0, 2]] - np.array([0.0, 1.0]), axis=1)
            seg = 2 * math.pi / 14
            a0 = (np.floor(ang / seg) + 0.5) * seg
            du = (ang - a0) * r
            dv = X[:, 1] - (y1 + 2.1)
            disc = band & (du * du + dv * dv < 0.95)
            ph = np.floor(ang / seg) % 8  # 満ち欠け: 影の円をずらす
            sh = (ph - 4.0) * 0.4
            shade = disc & ((du - sh) ** 2 + dv * dv < 0.95) & (ph != 0)
            col[disc] = np.array(pal['moon'])
            col[shade] = np.array(ramp[0])
            col[band & ~disc & ((np.abs(dv) > 1.05))] = np.array(ramp[0])
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), np.zeros(k, bool)
    return paint


def painter_for(pal, stage=None):
    inner = _base(pal)
    st = 0 if stage is None else int(stage)
    if st == 0:
        return inner
    mul, tint = STAGE_TINT[st]

    def paint(p, X, n, d, fi):
        rgba, glow = inner(p, X, n, d, fi)
        rgba = rgba.copy()
        dark = np.clip(rgba[:, :3].astype(float) * mul * np.array(tint), 0, 255).astype(np.uint8)
        rgba[~glow, :3] = dark[~glow]
        return rgba, glow
    return paint


def pal_sheet(out):
    import fkpr_gen as G
    tiles = []
    F = G.build()
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, ATLAS)
        row = [K.render(F, yaw, pit, (300, 440), 4.6, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((35, 8), (215, 10))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (610 * 3, 470), (20, 22, 30, 255))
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/full_keeper_mesh_pal_1204.png'))
