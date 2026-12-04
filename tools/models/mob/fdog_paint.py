# -*- coding: utf-8 -*-
"""野犬のメッシュの絵（12/04 夜 v2: skinkit の肌。形 D = 飢え）。

  python -I tools/models/mob/fdog_paint.py pal [<出力.png>]
毛は埃っぽい灰茶の滑らかな陰 5 段（影は紫がかった焦げ茶へ）、上の面に毛先の印。背の鞍は濃く、首の逆毛は先ほど暗い。
背骨の突起・あばら・腰骨は毛の薄い張った皮（明るい灰茶で上に照り、下に濃い線）。あばらの間は 1 段暗い溝になる（付け根の陰）。
脇腹と腿に毛の抜けた禿げの斑 3 つ（灰桃・縁が濃い）、鼻づらに古い傷 1 本。目は琥珀の 1 点。縄は撚りの斜めの線、ほつれは明るい。光る所はない。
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
    1: {'name': '1 埃っぽい灰茶・濃い鞍・張った皮',
        'fr': [(36, 28, 32), (62, 52, 50), (92, 80, 68), (122, 108, 90), (150, 136, 114)],
        'sd': [(18, 14, 18), (32, 26, 28), (48, 40, 40), (66, 56, 52)],
        'bn': [(70, 60, 56), (112, 100, 86), (150, 138, 116), (184, 172, 148), (208, 198, 174)],
        'rp': [(60, 44, 28), (100, 80, 50), (140, 118, 80), (178, 158, 114)],
        'dk': [(10, 8, 8), (28, 24, 22)],
        'bald': [(120, 86, 88), (156, 118, 114)], 'eye': (236, 168, 44), 'scar': (176, 128, 118)},
}

FUR = ['.....',
       '.....',
       '..#..',
       '.#...',
       '.....']

# 禿げの斑（中心・半径）と鼻づらの傷（折れ線）
BALD = [((2.0, 9.6, 1.4), 0.9), ((-1.9, 10.4, 0.2), 0.7), ((2.8, 7.4, 6.4), 0.75)]
SCAR = [(-0.9, 14.4, -11.4), (0.2, 13.8, -12.6), (0.9, 13.5, -13.4)]


def prepare(parts):
    global SK
    SK = S.Skin(parts)


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'fr'
        nm = p.name
        glow = np.zeros(k, bool)
        if mat == 'dk':
            col = np.array(pal['dk'])[S.q(SK.level(p, X, fi, 2, ao_w=0), 2)]
            if nm.startswith('eye'):
                col[:] = pal['eye']
                col[X[:, 1] < p.V[:, 1].mean() - 0.1] = pal['dk'][0]  # 下半分は瞳の黒
            return S.rgba(col), glow
        ramp = pal[mat]
        st = len(ramp)
        lv = SK.level(p, X, fi, st, bias=0.12, ao_w=1.3)
        lv = np.where(S.rim(d, 0.45), lv - 1, lv)
        if mat in ('fr', 'sd'):
            u, v = S.tri_uv(X, n)
            lv = np.where(S.tile(u, v, FUR) & (n[1] > 0.1), lv - 1, lv)
            if nm.startswith('hackle'):
                ys = p.V[:, 1]
                lv = lv - 1.5 * (X[:, 1] - ys.min()) / max(ys.max() - ys.min(), 1e-6)
        if mat == 'bn':
            lv = np.where(n[1] < -0.3, lv - 1.5, lv)  # 骨の下の濃い線
        if mat == 'rp':
            twist = ((X[:, 1] + X[:, 2]) * 1.4 % 1.0) < 0.3
            lv = np.where(twist, lv - 1, lv)
            if nm.startswith('fray'):
                lv = lv + 1
        col = np.array(ramp)[S.q(lv, st)]
        if mat == 'fr':
            for c, r in BALD:
                dd = np.linalg.norm(X - np.array(c), axis=1)
                col[dd < r] = pal['bald'][1]
                col[(dd >= r) & (dd < r + 0.3)] = pal['bald'][0]
            if p.bone == 'head':
                col[S.dist_poly(X, SCAR) < 0.25] = pal['scar']
        return S.rgba(col), glow
    return paint


def pal_sheet(out):
    import fdog_gen as G
    F = G.build()
    prepare(F)
    pal = PALETTES[PICK]
    atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, (512, 512))
    row = [K.render(F, yaw, pit, (360, 400), 9.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((-35, 15), (90, 5), (160, 10))]
    sheet = Image.new('RGBA', (1080, 430), (20, 22, 30, 255))
    ImageDraw.Draw(sheet).text((6, 4), pal['name'], fill=(230, 230, 230), font=ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 18))
    for j, im in enumerate(row):
        sheet.paste(im, (j * 360, 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    if sys.argv[1] == 'pal':
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/feral_dog_mesh_pal_1204.png'))
