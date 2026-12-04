# -*- coding: utf-8 -*-
"""鈴尾の野兎のメッシュの絵（12/04 夜 v2: skinkit の肌）。ノイズ・ぼかし・ディザなし。

  python -I tools/models/mob/bhar_paint.py pal [<出力.png>]
毛: 滑らかな陰の 5 段（影は赤茶へ）、背の上半分に毛先の「く」の字の印（小さく繰り返す）、背骨の濃い筋、腿の外の弧の濃い線、
腹の生成りとの境に濃い線。耳: 先が黒、内は桃で真ん中に濃い筋。尾は巻きに沿った輪。
鈴: 金の 5 段、口の縁は明るく、胴に彫った 2 本の帯と帯の間の点の列、内は黒。光るのは鈴の舌だけ。
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402
import skinkit as S  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
PICK = 1
SK = None

PALETTES = {
    1: {'name': '1 枯れ草の茶・生成り・金の鈴',
        'fu': [(58, 34, 30), (92, 58, 40), (130, 90, 56), (166, 124, 78), (198, 160, 106)],
        'cr': [(128, 108, 98), (172, 156, 134), (210, 198, 172), (236, 228, 206)],
        'pk': [(150, 86, 92), (204, 138, 136)], 'tipk': [(18, 14, 16), (40, 30, 28)],
        'gd': [(86, 50, 22), (140, 94, 26), (194, 146, 42), (232, 192, 76), (252, 232, 140)],
        'dk': [(10, 8, 10), (30, 22, 20)],
        'gl': [(255, 214, 96), (255, 248, 196)]},
}

FUR_TICK = ['......',
            '......',
            '..#...',
            '.#.#..',
            '......',
            '......']


def prepare(parts):
    global SK
    SK = S.Skin(parts)


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'fu'
        ramp = pal[mat]
        nm = p.name
        glow = np.zeros(k, bool)
        if mat == 'gl':
            glow[:] = True
            return S.rgba(np.array(ramp)[np.where(d < 0.3, 1, 0)]), glow
        if mat == 'dk':
            lv = S.q(SK.level(p, X, fi, 2, ao_w=0), 2)
            return S.rgba(np.array(ramp)[lv]), glow
        if mat == 'pk':
            return S.rgba(np.array(ramp)[S.q(SK.level(p, X, fi, 2), 2)]), glow
        st = len(ramp)
        lv = SK.level(p, X, fi, st, bias=0.14, ao_w=1.1)
        if mat == 'fu':
            up = X[:, 1] > 6.2
            u, v = S.tri_uv(X, n)
            tick = S.tile(u, v, FUR_TICK) & up
            lv = np.where(tick, lv - 1, lv)
            if nm in ('torso', 'neck'):
                lv = np.where((np.abs(X[:, 0]) < 0.5) & (X[:, 1] > 6.5), lv - 1.2, lv)  # 背骨の筋
                lv = np.where(np.abs(X[:, 1] - 4.9) < 0.3, lv - 1.5, lv)  # 腹との境の線
            if nm.endswith('_thigh'):
                r = np.hypot(X[:, 1] - 5.6, X[:, 2] - 3.6)
                lv = np.where((np.abs(r - 2.1) < 0.3) & (X[:, 1] > 4.6), lv - 1.5, lv)  # 腿の外の弧
            if nm.startswith('tail'):
                lv = np.where(((X[:, 1] - X[:, 2] * 0.6) * 0.8) % 1.0 < 0.22, lv - 1, lv)  # 尾の輪
        if mat == 'gd':
            lv = np.where(d < 0.35, lv + 1.2, lv)  # 鈴の縁は明るい
            if nm == 'bell':
                ys = p.V[:, 1]
                y0, y1 = ys.min(), ys.max()
                t = (X[:, 1] - y0) / (y1 - y0)
                band = (np.abs(t - 0.30) < 0.045) | (np.abs(t - 0.62) < 0.045)
                lv = np.where(band, lv - 1.5, lv)
                ang = np.arctan2(X[:, 0], X[:, 2] + 12.2)
                dots = (np.abs(t - 0.45) < 0.05) & ((ang * 4 / np.pi) % 1.0 < 0.3)
                lv = np.where(dots, st - 1, lv)
        else:
            lv = np.where(S.rim(d, 0.45) & (d < 1e8), lv - 1, lv)
        col = np.array(ramp)[S.q(lv, st)]
        if mat == 'fu' and nm.startswith('ear'):
            yv = p.V[:, 1]
            tip = X[:, 1] > yv.max() - (yv.max() - yv.min()) * 0.24
            inner = (n[2] < -0.3) & ~tip
            sg = np.sign(X[:, 0])
            vein = inner & (np.abs(X[:, 0] - sg * (1.0 + (X[:, 1] - 10.6) * 0.28)) < 0.3)  # 耳の内の筋
            col[tip] = np.array(pal['tipk'])[S.q(SK.level(p, X, fi, 2)[tip], 2)]
            col[inner] = np.array(pal['pk'][1])
            col[vein] = np.array(pal['pk'][0])
        return S.rgba(col), glow
    return paint


def pal_sheet(out):
    import bhar_gen as G
    F = G.build()
    prepare(F)
    pal = PALETTES[PICK]
    atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, (512, 512))
    row = [K.render(F, yaw, pit, (360, 400), 13.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((-35, 15), (90, 5), (160, 10))]
    sheet = Image.new('RGBA', (1080, 430), (20, 22, 30, 255))
    ImageDraw.Draw(sheet).text((6, 4), pal['name'], fill=(230, 230, 230), font=ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 18))
    for j, im in enumerate(row):
        sheet.paste(im, (j * 360, 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    if sys.argv[1] == 'pal':
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/bell_hare_mesh_pal_1204.png'))
