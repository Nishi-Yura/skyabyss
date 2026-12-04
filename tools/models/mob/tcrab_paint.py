# -*- coding: utf-8 -*-
"""潮招きの大蟹のメッシュの絵（12/04 夜）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/tcrab_paint.py pal [<出力.png>]     # 配色 3 案の一覧
甲: 縁へ明るくなる色、細かな粒の点、前縁の暗い帯。大鋏: 甲と違う鮮やかな色（潮招きの印）、上の稜と歯は白。
藤壺は白灰で口が暗い。海藻は暗い緑。光は目の先だけ（潮の土地の野の獣）。鐘の大寄居蟹（赤い脚・緑青の鐘）と違う色にする。
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
L = K._unit([-0.45, 0.8, -0.55])
PICK = 1

import skinkit as S  # noqa: E402
SK = None


def prepare(parts):
    global SK
    SK = S.Skin(parts)


PALETTES = {
    1: {'name': '1 深い青紫の甲・橙の大鋏・生成りの歯',
        'sh': [(24, 24, 50), (38, 40, 74), (56, 60, 102), (80, 86, 136), (112, 120, 170)],
        'cl': [(118, 40, 16), (168, 70, 26), (214, 108, 42), (242, 152, 72), (252, 200, 128)],
        'tp': [(168, 162, 148), (204, 200, 188), (232, 230, 222), (250, 250, 246)],
        'bn': [(96, 96, 90), (128, 128, 120), (170, 168, 158), (210, 208, 198)],
        'kp': [(24, 48, 32), (30, 60, 40), (44, 86, 56), (62, 112, 74)],
        'bl': [(96, 92, 116), (120, 116, 140), (156, 152, 176), (190, 188, 206)],
        'bk': [(16, 14, 20), (34, 30, 40)],
        'spot': (20, 18, 40), 'cspot': (98, 30, 14), 'rim': (130, 140, 190),
        'gl': [(140, 240, 255), (200, 250, 255), (240, 255, 255)]},
}


def _rgba(col):
    return np.concatenate([col, np.full((len(col), 1), 255)], 1).astype(np.uint8)


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'sh'
        nm = p.name
        ramp = pal[mat]
        glow = np.zeros(k, bool)
        g = np.array(pal['gl'])
        if mat == 'gl':
            col = g[np.where(d < 0.4, 1, 2)]
            glow[:] = True
            return _rgba(col), glow
        if mat == 'bk':
            col = np.tile(np.array(ramp[0]), (k, 1))
            col[(n[1] > 0.3) & (n[2] < 0)] = np.array(ramp[1])
            return _rgba(col), glow
        lv = SK.level(p, X, fi, len(ramp), bias=0.1, ao_w=1.1)
        lv = np.where(S.rim(d, 0.4), lv + 0.7, lv)
        col = np.array(ramp)[S.q(lv, len(ramp))]
        if mat == 'sh':
            # 甲のまだら（暗い紺の斑）と、前の縁の暗い帯・縁の照り
            m = np.sin(X[:, 0] * 0.9) * np.sin(X[:, 2] * 1.1 + 1.3) + 0.5 * np.sin(X[:, 0] * 2.3 + X[:, 2] * 1.7)
            col[(m > 0.8) & (d > 0.15)] = np.array(pal['spot'])
            if nm == 'cara':
                r = np.hypot(X[:, 0] / 15.0, X[:, 2] / 10.0)
                col[(r > 0.86) & (r < 0.92)] = np.array(pal['rim'])
                col[(X[:, 2] < -8.6) & (X[:, 1] < 15.0)] = np.array(ramp[0])
        if mat == 'cl':
            m = np.sin(X[:, 0] * 1.4 + 0.5) * np.sin(X[:, 1] * 1.6) * np.sin(X[:, 2] * 1.2)
            col[(m > 0.62) & (d > 0.2) & (n[1] > 0.2)] = np.array(pal['cspot'])  # 鋏の赤茶の斑
            col[d < 0.1] = np.array(ramp[4])  # 稜は明るい橙
        if mat == 'tp':
            col[d < 0.1] = np.array(ramp[0])
        if mat == 'bn':
            top = X[:, 1] > p.V[:, 1].max() - 0.5
            col[top] = np.array(ramp[0])  # 藤壺の口
        return _rgba(col), glow
    return paint


def pal_sheet(F, out):
    prepare(F)
    tiles = []
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, (1024, 1024))
        row = [K.render(F, yaw, pit, (360, 400), 5.0, (0, 14, -6), atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255))
               for yaw, pit in ((-30, 16), (150, 24))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (730 * 3, 430), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 18)
    for i, (nm, row) in enumerate(tiles):
        d.text((i * 730 + 6, 4), nm, fill=(230, 230, 230), font=font)
        for j, im in enumerate(row):
            sheet.paste(im, (i * 730 + j * 360, 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    import tcrab_gen as G
    if sys.argv[1] == 'pal':
        pal_sheet(G.build(), sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/tide_crab_mesh_pal_1204.png'))
