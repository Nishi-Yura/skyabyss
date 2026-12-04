# -*- coding: utf-8 -*-
"""熔背の土竜のメッシュの絵（12/04 夜 v2: skinkit の肌。形 E = 背の玄武岩の柱の群れ・大きな鋤の手）。

  python -I tools/models/mob/emol_paint.py pal [<出力.png>]
毛は煤の灰黒の滑らかな陰 5 段（影は赤紫へ）、上の面に毛先の印。
柱は青みの玄武岩: 側面は暗く、横の節理の線（高さ 1.1 ごと）と柱の稜の照り、切り口の天面は明るく縁に濃い線。
柱の下の熔けた層は橙と黄で光る（柱の根もとの 0.4 だけ熾の赤に焼ける）。掌・鼻は灰桃で縁が濃い、爪は骨の白で先が暗い。
光るのは熔けた層の 1 系統。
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
    1: {'name': '1 煤の毛・青い玄武岩・橙の熔け',
        'fr': [(16, 12, 16), (30, 26, 30), (46, 42, 46), (64, 60, 62), (84, 80, 80)],
        'sh': [(20, 22, 32), (34, 40, 54), (52, 60, 78), (74, 84, 104), (100, 112, 132), (136, 148, 166)],
        'pk': [(110, 76, 80), (150, 110, 110), (186, 142, 138), (214, 174, 166)],
        'bn': [(120, 110, 96), (196, 188, 170), (232, 226, 210)],
        'dk': [(8, 6, 8), (24, 20, 22)],
        'scorch': (120, 40, 24),
        'mg': [(220, 80, 24), (255, 136, 40), (255, 206, 90)]},
}

FUR = ['.....',
       '.....',
       '..#..',
       '.#...',
       '.....']


def prepare(parts):
    global SK
    SK = S.Skin(parts)


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'fr'
        nm = p.name
        glow = np.zeros(k, bool)
        if mat == 'mg':
            glow[:] = True
            lv = np.where(d < 0.4, 0, 1) + (X[:, 1] > 8.2)
            return S.rgba(np.array(pal['mg'])[np.clip(lv, 0, 2)]), glow
        if mat == 'dk':
            return S.rgba(np.array(pal['dk'])[S.q(SK.level(p, X, fi, 2, ao_w=0), 2)]), glow
        ramp = pal[mat]
        st = len(ramp)
        lv = SK.level(p, X, fi, st, bias=0.12, ao_w=1.4)
        if mat == 'sh':
            y0 = p.V[:, 1].min()
            top = n[1] > 0.7
            lv = np.where(top, lv + 1.5, lv)
            lv = np.where(S.rim(d, 0.45), np.where(top, lv - 2, lv + 1), lv)  # 天面は縁が濃い・側面は稜が照る
            joint = (~top) & (((X[:, 1] - y0) % 1.1) < 0.22) & (X[:, 1] - y0 > 0.5)
            lv = np.where(joint, lv - 2, lv)
            col = np.array(ramp)[S.q(lv, st)]
            col[(~top) & (X[:, 1] - y0 < 0.4)] = pal['scorch']
            return S.rgba(col), glow
        lv = np.where(S.rim(d, 0.45), lv - 1, lv)
        if mat == 'fr':
            u, v = S.tri_uv(X, n)
            lv = np.where(S.tile(u, v, FUR) & (n[1] > 0.1), lv - 1, lv)
        if mat == 'bn':
            ys = p.V
            tip = np.linalg.norm(X - ys[-1], axis=1) < 0.7
            lv = np.where(tip, 0, lv)
        col = np.array(ramp)[S.q(lv, st)]
        return S.rgba(col), glow
    return paint


def pal_sheet(out):
    import emol_gen as G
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/ember_mole_mesh_pal_1204.png'))
