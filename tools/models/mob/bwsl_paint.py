# -*- coding: utf-8 -*-
"""雷尾の鼬のメッシュの絵（12/04 夜 v2: skinkit の肌。形 E = 尾そのものが折れた稲妻・背の逆立つ稜）。

  python -I tools/models/mob/bwsl_paint.py pal [<出力.png>]
毛: 青みの灰の滑らかな陰 5 段（影は紺へ）、毛先の小さな印の繰り返し（上の面だけ）、脇の白いジグザグの毛、黒い仮面。
背の稜は根が灰で先ほど暗く、先の 1 画素だけ白い（静電の点）。尾は折れ目ごとに暗い帯、尾の上の稜線に沿って黄の稲妻の筋が光る（先は全部光る）。
光るのは尾の筋だけ（1 系統）。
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
    1: {'name': '1 青みの灰・生成りの腹・黄の稲妻',
        'fu': [(22, 26, 44), (44, 52, 72), (70, 80, 100), (100, 110, 130), (136, 146, 164)],
        'bl': [(120, 112, 104), (170, 162, 142), (210, 202, 182), (236, 230, 212)],
        'bn': [(180, 174, 160), (232, 228, 216)],
        'dk': [(10, 10, 14), (28, 28, 36)],
        'zig': (206, 212, 226), 'mask': (16, 16, 24), 'spark': (240, 244, 255),
        'cl': [(255, 206, 50), (255, 246, 170)]},
}

FUR = ['.....',
       '.....',
       '.#...',
       '#....',
       '.....']

# 尾の上の稜線（gen の tail_a・tail_b の中心線を少し上へ）
BOLT = [(0, 5.9, 5.0), (0, 8.9, 8.0), (0, 8.5, 10.4), (0, 11.4, 10.4), (0, 13.7, 12.6), (0, 13.2, 14.6), (0, 16.2, 15.4), (0, 17.6, 17.2)]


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
        if mat == 'cl':
            glow[:] = True
            return S.rgba(np.array(ramp)[np.where(d < 0.2, 0, 1)]), glow
        if mat in ('dk', 'bn'):
            return S.rgba(np.array(ramp)[S.q(SK.level(p, X, fi, 2, ao_w=0), 2)]), glow
        st = len(ramp)
        lv = SK.level(p, X, fi, st, bias=0.18, ao_w=1.1)
        lv = np.where(S.rim(d, 0.45), lv - 1, lv)
        if mat == 'fu':
            u, v = S.tri_uv(X, n)
            lv = np.where(S.tile(u, v, FUR) & (n[1] > 0.1), lv - 1, lv)
            if nm.startswith('crest'):
                ys = p.V[:, 1]
                t = (X[:, 1] - ys.min()) / max(ys.max() - ys.min(), 1e-6)
                lv = lv - 2.2 * t
            if nm.startswith('tail'):
                # 折れ目ごとの暗い帯
                for kz in ((8.4, 7.6), (10.4, 7.2), (12.8, 12.4), (14.6, 12.0)):
                    lv = np.where(np.hypot(X[:, 2] - kz[0], X[:, 1] - kz[1]) < 0.7, lv - 1.5, lv)
        col = np.array(ramp)[S.q(lv, st)]
        if mat == 'fu' and nm == 'torso':
            zz = 4.6 + 0.6 * np.where((np.floor(X[:, 2] / 1.6) % 2) == 0, (X[:, 2] % 1.6) / 1.6, 1 - (X[:, 2] % 1.6) / 1.6)
            zig = (np.abs(X[:, 1] - zz) < 0.25) & (np.abs(n[0]) > 0.5) & (X[:, 2] > -6.0) & (X[:, 2] < 5.6)
            col[zig] = np.array(pal['zig'])
        if mat == 'fu' and nm == 'skull':
            mask = (np.abs(X[:, 1] - 6.6) < 0.55) & (n[2] < -0.1) & (np.abs(X[:, 0]) > 0.5)
            col[mask] = np.array(pal['mask'])
        if mat == 'fu' and nm.startswith('crest'):
            tip = X[:, 1] > p.V[:, 1].max() - 0.45
            col[tip] = np.array(pal['spark'])
        if mat == 'fu' and nm.startswith('tail'):
            db = S.dist_poly(X, BOLT)
            line = (db < 0.75) & (n[1] > -0.2)
            tip = X[:, 2] > 15.8
            g = line | tip
            col[g] = np.array(pal['cl'][1])
            col[line & (db > 0.45)] = np.array(pal['cl'][0])
            glow |= g
        return S.rgba(col), glow
    return paint


def pal_sheet(out):
    import bwsl_gen as G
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/bolt_weasel_mesh_pal_1204.png'))
