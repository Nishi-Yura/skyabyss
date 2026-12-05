# -*- coding: utf-8 -*-
"""雷の王のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/kstm_paint.py pal [<出力.png>]     # 配色 3 案の一覧
光源は左上・前（全部位で同じ）。鉄は 5 段（影の側を青紫へ）、鋭い辺は 1 段暗い線（広い面だけ）。
雲の胴には白い稲妻の筋（折れ線、光る）と緑青の斑。銅は 4 段で、拳と冠の根元は擦れて明るい。
光る所は目・胸の芯・浮く板の筋・雲の稲妻の筋・稲妻の脚（芯）だけ（発光マスク）。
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

PALETTES = {
    1: {'name': '1 濃紺の鉄・銅・白い雷',
        'ir': [(16, 20, 38), (28, 34, 58), (44, 52, 82), (66, 76, 108), (92, 104, 136)],
        'ir2': [(12, 14, 28), (22, 26, 44), (34, 40, 62), (50, 58, 84)],
        'cd': [(26, 30, 46), (42, 48, 70), (62, 70, 96), (88, 98, 126), (120, 130, 158), (156, 166, 190)],  # 12/05 雲: 鉄より灰に寄せた青、上の湧きは明るい
        'cu': [(84, 40, 20), (134, 70, 34), (184, 110, 56), (222, 156, 90)],
        'pt': [(40, 96, 88), (70, 140, 122)],
        'wh': [(150, 190, 230), (200, 228, 250), (240, 250, 255)],
        'sk': [(6, 8, 14), (14, 18, 28)],
        'gl': [(140, 200, 255), (200, 236, 255), (250, 254, 255)]},
    2: {'name': '2 鉛色の雲・真鍮・黄の雷',
        'ir': [(34, 36, 42), (54, 56, 64), (78, 80, 90), (106, 108, 118), (138, 140, 148)],
        'ir2': [(24, 26, 30), (40, 42, 48), (60, 62, 70), (82, 84, 92)],
        'cd': [(40, 42, 48), (58, 60, 68), (80, 82, 92), (106, 108, 118), (136, 138, 148), (168, 170, 178)],
        'cu': [(90, 70, 24), (140, 112, 40), (190, 160, 70), (228, 204, 110)],
        'pt': [(60, 90, 70), (90, 130, 100)],
        'wh': [(220, 200, 110), (246, 230, 150), (255, 248, 210)],
        'sk': [(10, 10, 12), (22, 22, 26)],
        'gl': [(255, 220, 90), (255, 240, 160), (255, 252, 230)]},
    3: {'name': '3 紫の雲・銅・紫の雷',
        'ir': [(26, 16, 40), (44, 30, 66), (66, 48, 94), (92, 72, 124), (122, 100, 154)],
        'ir2': [(18, 10, 28), (32, 20, 48), (48, 34, 68), (68, 52, 92)],
        'cd': [(40, 42, 48), (58, 60, 68), (80, 82, 92), (106, 108, 118), (136, 138, 148), (168, 170, 178)],
        'cu': [(84, 40, 20), (134, 70, 34), (184, 110, 56), (222, 156, 90)],
        'pt': [(60, 70, 110), (90, 104, 150)],
        'wh': [(190, 150, 250), (220, 196, 255), (246, 236, 255)],
        'sk': [(8, 4, 12), (18, 10, 26)],
        'gl': [(190, 130, 255), (226, 196, 255), (250, 244, 255)]},
}


def _lv(n, steps, bias=0.0):
    lum = 0.40 + 0.52 * max(0.0, float(np.dot(n, L))) + 0.10 * float(n[1]) + bias
    return int(np.clip(round(lum * (steps - 1)), 0, steps - 1))


def _zig(y, x0, w=1.6, per=2.6):
    t = (y / per) % 2.0
    return x0 + w * (np.abs(t - 1.0) * 2 - 1)


def painter_for(pal):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'ir'
        ramp = pal[mat]
        glow = np.zeros(k, bool)
        if mat == 'gl':
            lv = np.where(d < 0.45, 1, 2) if p.name in ('eyeL', 'eyeR', 'core') else np.where(d < 0.45, 0, 1)
            col = np.array(ramp)[lv]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        if mat == 'wh' and p.name.startswith('tl'):
            # 稲妻の脚: 縁は淡い青、芯は白く光る
            lv = np.where(d < 0.45, 0, 2)
            col = np.array(ramp)[lv]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        bias = -0.05 if mat == 'ir2' else 0.0
        lv = np.full(k, _lv(n, len(ramp), bias))
        wide = d.max() > 1.1 if np.isfinite(d).any() else False
        if wide:
            lv = np.where(d < 0.5, lv - 1, lv)
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        if mat == 'cd':
            # 12/05 雲: 上の湧き（puff）は 1 段明るく、下を向いた面は 2 段暗い（雲底）。岩に見せない
            lv = np.full(k, _lv(n, len(ramp), 0.10 if '_pf' in p.name or p.name.startswith('puff') else 0.0))
            lv = np.where(n[1] < -0.45, lv - 2, lv)
            col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        if mat == 'cd' and p.name.startswith('cloud'):
            # 緑青の斑（上を向いた面の窪み）と、白い稲妻の筋（前と横の面、x 3 本の折れ線）
            ln = np.zeros(k, bool)
            for x0 in (-6.0, 0.8, 6.4):
                ln |= np.abs(X[:, 0] - _zig(X[:, 1], x0)) < 0.32
            ln &= n[1] < 0.6
            col[ln] = pal['gl'][1]
            glow |= ln
        if mat == 'cu' and p.name.endswith('fist'):
            col[X[:, 1] < p.V[:, 1].min() + 1.2] = pal['cu'][3]  # 拳の底は擦れて明るい
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(F, out):
    tiles = []
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, (1024, 1024))
        row = [K.render(F, yaw, pit, (360, 440), 5.0, (0, 32, 0), atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255))
               for yaw, pit in ((-28, 8), (152, 10))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (730 * 3, 470), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 18)
    for i, (nm, row) in enumerate(tiles):
        d.text((i * 730 + 6, 4), nm, fill=(230, 230, 230), font=font)
        for j, im in enumerate(row):
            sheet.paste(im, (i * 730 + j * 360, 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    import kstm_gen as G
    if sys.argv[1] == 'pal':
        pal_sheet(G.build('B'), sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/king_storm_mesh_pal_1204.png'))
