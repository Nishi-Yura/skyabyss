# -*- coding: utf-8 -*-
"""穂かじり鼠のメッシュの絵（12/04 夜 v2: skinkit の肌。形 D = 背に束ねた麦わら・縄の帯）。

  python -I tools/models/mob/grat_paint.py pal [<出力.png>]
毛は灰がかった土色（藁の金が浮くように暗め）。滑らかな陰 5 段（影は紫がかった焦げ茶へ）、上の面に毛先の印、
背骨の濃い筋、腹のクリームとの境の線。頬はクリームで縁に濃い線。
藁は根が暗く先ほど明るい金、1 本ごとに節の暗い点 2 つ。縄は撚りの斜めの線。耳・鼻・足・尾は桃で尾には輪の段。光る所はない。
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
    1: {'name': '1 灰土の鼠・金の藁・桃',
        'fr': [(40, 30, 36), (66, 52, 50), (96, 80, 68), (126, 108, 88), (154, 136, 110)],
        'cr': [(150, 128, 104), (196, 178, 146), (226, 212, 180), (244, 236, 212)],
        'pk': [(120, 64, 70), (166, 102, 104), (204, 140, 136), (230, 174, 164)],
        'st': [(96, 64, 22), (150, 108, 34), (200, 158, 56), (232, 198, 92), (250, 230, 150)],
        'gd': [(120, 80, 24), (180, 132, 40), (226, 182, 72), (248, 222, 126)],
        'rp': [(62, 40, 26), (100, 70, 42), (140, 104, 66)],
        'ey': [(8, 6, 8), (230, 220, 200)]},
}

FUR = ['......',
       '......',
       '..#...',
       '.#....',
       '......',
       '......']


def prepare(parts):
    global SK
    SK = S.Skin(parts)


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'fr'
        ramp = pal[mat]
        nm = p.name
        glow = np.zeros(k, bool)
        if mat == 'ey':
            col = np.repeat(np.array(ramp[0])[None], k, 0)
            hi = (X[:, 1] > p.V[:, 1].max() - 0.35) & (n[2] < -0.2)
            col[hi] = ramp[1]  # 目の上の 1 点の照り
            return S.rgba(col), glow
        st = len(ramp)
        lv = SK.level(p, X, fi, st, bias=0.14, ao_w=1.2)
        lv = np.where(S.rim(d, 0.45), lv - 1, lv)
        if mat == 'fr':
            u, v = S.tri_uv(X, n)
            lv = np.where(S.tile(u, v, FUR) & (n[1] > 0.15), lv - 1, lv)
            if nm in ('rump', 'front'):
                lv = np.where((np.abs(X[:, 0]) < 0.5) & (n[1] > 0.4), lv - 1.2, lv)  # 背骨の筋
                lv = np.where(np.abs(X[:, 1] - 3.0) < 0.28, lv - 1.4, lv)  # 腹との境
        if mat == 'st':
            ys = p.V[:, 1]
            t = (X[:, 1] - ys.min()) / max(ys.max() - ys.min(), 1e-6)
            lv = lv + 1.6 * t - 0.6
            node = np.zeros(k, bool)
            for tt in (0.35, 0.7):
                node |= np.abs(t - tt) < 0.05
            lv = np.where(node, lv - 2, lv)
        if mat == 'rp':
            twist = ((X[:, 1] * 1.2 + np.arctan2(X[:, 0], X[:, 1] - 4.9) * 1.1) % 1.0) < 0.35
            lv = np.where(twist, lv - 1, lv)
        if mat == 'pk' and nm == 'tail':
            lv = np.where((X[:, 2] * 1.6) % 1.0 < 0.2, lv - 1, lv)
        col = np.array(ramp)[S.q(lv, st)]
        if mat == 'cr' and nm.startswith('cheek'):
            pass
        return S.rgba(col), glow
    return paint


def pal_sheet(out):
    import grat_gen as G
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/grain_rat_mesh_pal_1204.png'))
