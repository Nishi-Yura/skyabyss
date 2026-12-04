# -*- coding: utf-8 -*-
"""骨の坑夫のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/pdig_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め前・斜め後ろ）
骨は桃がかった生成りで、あばらの籠に横の暗い隙間（肋の間）を 4 本。頭蓋は前に暗い目の穴 2 つと鼻の穴、歯の線。
革は焦げ茶で縁は暗い線と縫い目の点線なし（線 1 本）。麻と脚絆はくすんだオリーブで、脚絆は斜めの巻きの線。
柄は木の茶で木目の縦線。鶴嘴の頭は鯨骨の白で、鉄の帯は灰。光るのは蝋燭の火だけ。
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

PALETTES = {
    1: dict(name='1 生成りの骨・焦げ茶の革・オリーブの麻（12/05 skinkit）',
            bn=[(140, 116, 98), (176, 150, 130), (204, 180, 158), (226, 206, 184), (244, 230, 212)],
            lt=[(36, 24, 16), (52, 34, 24), (72, 48, 34), (94, 64, 44), (120, 86, 60)],
            cl=[(62, 64, 38), (82, 84, 52), (104, 106, 66), (128, 130, 84), (154, 156, 108)],
            wd=[(64, 42, 26), (84, 56, 34), (106, 72, 44), (130, 90, 56), (156, 114, 72)],
            wb=[(160, 154, 138), (196, 190, 174), (220, 214, 198), (236, 232, 220), (250, 248, 240)],
            ir=[(40, 42, 48), (60, 62, 68), (82, 84, 92), (106, 108, 118), (138, 140, 150)],
            wx=[(200, 190, 160), (220, 210, 180), (234, 226, 200), (244, 238, 220), (252, 250, 240)],
            dk=(36, 24, 22), soil=(84, 66, 50), gl=[(255, 170, 60), (255, 236, 160)]),
}

def painter_for(pal, stage=None):
    import pdig_gen as G

    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'bn'
        nm = p.name
        glow = np.zeros(k, bool)
        if mat == 'gl':
            c = p.V.mean(0)
            col = np.array(pal['gl'])[np.where(X[:, 1] < c[1], 1, 0)]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        ramp = pal[mat]
        lv = SK.level(p, X, fi, len(ramp), 0.1 if mat in ('bn', 'wb', 'wx') else 0.0, 1.0)
        lv = np.where(S.rim(d, 0.3), lv + 0.7, lv)
        col = np.array(ramp)[S.q(lv, len(ramp))]
        dk = np.array(pal['dk'])
        if nm == 'ribs':
            for y0 in (17.6, 19.2, 20.8, 22.4):
                col[(np.abs(X[:, 1] - y0) < 0.28) & (np.abs(X[:, 0]) > 0.7)] = dk
        if nm == 'skull' and n[2] < -0.3:
            sk = G.PIV['head'] + G.P(0, 2.8, -2.0)
            for s in (-1, 1):
                col[np.hypot(X[:, 0] - s * 0.85, X[:, 1] - (sk[1] + 0.1)) < 0.6] = dk
            col[(np.abs(X[:, 0]) < 0.25) & (np.abs(X[:, 1] - (sk[1] - 0.9)) < 0.35)] = dk
        if nm == 'jaw' and n[2] < -0.3:
            col[np.abs(X[:, 1] - (G.PIV['head'][1] + 1.15)) < 0.12] = dk
        if mat == 'lt':
            col[d < 0.1] = np.array(ramp[0])
        if mat == 'cl':
            if nm.startswith('puttee'):
                col[np.abs(((X[:, 1] * 1.2 + X[:, 0] * 0.6 + X[:, 2] * 0.4) % 1.4) - 0.7) < 0.14] = np.array(ramp[0])
            if nm == 'sack':
                col[np.abs(((X[:, 0] * 0.9 + X[:, 1] * 0.3) % 2.4) - 1.2) < 0.12] = np.array(ramp[0])
        if mat == 'wd':
            col[np.abs(((X[:, 0] * 2.1 + X[:, 2] * 1.3) % 1.2) - 0.6) < 0.12] = np.array(ramp[0])
        if mat in ('wb', 'ir'):
            col[d < 0.08] = np.array(ramp[0])
        if mat in ('bn', 'wb') and nm not in ('skull', 'jaw'):
            # 坑の土の汚れ: 下ほど土色の斑（骨の割れの細い線も少し）
            h = np.floor(X * 1.4).astype(int)
            hh = (h[:, 0] * 73856093 ^ h[:, 1] * 19349663 ^ h[:, 2] * 83492791) % 7
            col[(hh == 0) & (X[:, 1] < 12.0) & (d > 0.15)] = np.array(pal['soil'])
        if nm == 'spade':
            # 肩甲骨の鋤: 縁の鋲と、刃の先の削れた明るい帯
            col[(d < 0.25) & (np.abs((X[:, 1] * 2.0) % 1.4 - 0.7) < 0.18)] = np.array(pal['ir'][2])
            col[X[:, 1] < X[:, 1].min() + 1.0] = np.array(ramp[4])
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import pdig_gen as G
    tiles = []
    F = G.build()
    prepare(F)
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.5, (512, 512))
        row = [K.render(F, yaw, pit, (300, 300), 8.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((-30, 8), (150, 12))]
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/pit_digger_mesh_pal_1204.png'))
