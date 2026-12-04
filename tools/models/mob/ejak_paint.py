# -*- coding: utf-8 -*-
"""熾の山犬のメッシュの絵（12/04 夜 v2: skinkit の肌。形 F = 炭の殻の板・炎の舌の耳）。

  python -I tools/models/mob/ejak_paint.py pal [<出力.png>]
毛は灰の滑らかな陰 5 段（影は赤紫の焦げへ）、上の面に毛先の印、腹は淡い灰白。耳は先へ行くほど黒く焦げ、縁に 1 画素の熾の赤。
炭の板は黒〜炭灰の 4 段で縁が明るい（割れた面の照り）。板ごとに 1〜2 本の割れ目（板の中心を通る決まった向きの折れ線）が熾の橙に光る。
尾の房は熾の橙と芯の黄で光る。光るのは熾の 1 系統だけ（割れ目と房）。
"""
from __future__ import annotations

import math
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
    1: {'name': '1 灰の毛・炭の殻・熾の割れ目',
        'fr': [(40, 30, 36), (68, 60, 62), (98, 92, 90), (128, 122, 118), (158, 152, 146)],
        'sd': [(22, 18, 20), (36, 32, 34), (52, 48, 48), (70, 66, 64)],
        'bl': [(110, 104, 100), (150, 146, 140), (184, 180, 174), (212, 208, 202)],
        'hk': [(22, 18, 20), (36, 32, 34), (52, 48, 48), (70, 66, 64)],
        'cc': [(12, 10, 12), (26, 22, 24), (42, 38, 38), (64, 58, 56), (92, 84, 78)],
        'bn': [(190, 182, 166), (232, 226, 210)],
        'dk': [(10, 8, 8), (28, 22, 20)],
        'char': (16, 12, 14), 'ember_rim': (150, 46, 26),
        'em': [(200, 70, 24), (255, 132, 40), (255, 210, 100), (255, 244, 180)]},
}

FUR = ['.....',
       '.....',
       '..#..',
       '.#...',
       '.....']


def prepare(parts):
    global SK
    SK = S.Skin(parts)


def _crack(p):
    """板の中心を通る割れ目（板の番号で向きを変える。分かれ目を 1 つ）。"""
    c = p.V.mean(0)
    i = int(p.name[4:]) if p.name[4:].isdigit() else 0
    a = math.radians(25 + 47 * i)
    d = np.array([math.cos(a), 0.0, math.sin(a)])
    if abs(c[0]) > 1.0:  # 脇の板は縦向きの面なので y と z に走らせる
        d = np.array([0.0, math.cos(a), math.sin(a)])
    e = np.array([-d[2], d[1] * 0.3, d[0]]) if abs(c[0]) <= 1.0 else np.array([0.0, -d[2], d[1]])
    pts = [c - d * 1.8, c - d * 0.5 + e * 0.35, c + d * 0.4 - e * 0.2, c + d * 1.8]
    br = [c + d * 0.4 - e * 0.2, c + d * 0.9 + e * 1.1]
    return pts, br


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'fr'
        nm = p.name
        glow = np.zeros(k, bool)
        if mat == 'em':
            glow[:] = True
            ys = p.V[:, 1]
            t = (X[:, 1] - ys.min()) / max(ys.max() - ys.min(), 1e-6)
            lv = S.q(3 - t * 3 + np.where(d < 0.3, -1, 0), 4)  # 先（下）ほど明るい芯
            return S.rgba(np.array(pal['em'])[lv]), glow
        if mat in ('dk', 'bn'):
            return S.rgba(np.array(pal[mat])[S.q(SK.level(p, X, fi, 2, ao_w=0), 2)]), glow
        ramp = pal[mat]
        st = len(ramp)
        lv = SK.level(p, X, fi, st, bias=0.12, ao_w=1.2)
        if mat == 'cc':
            lv = np.where(S.rim(d, 0.4), lv + 1.5, lv)  # 割れた面の縁の照り
            col = np.array(ramp)[S.q(lv, st)]
            pts, br = _crack(p)
            dc = np.minimum(S.dist_poly(X, pts), S.dist_poly(X, br) + 0.08)
            col[dc < 0.5] = pal['em'][1]
            col[dc < 0.22] = pal['em'][2]
            glow |= dc < 0.5
            return S.rgba(col), glow
        lv = np.where(S.rim(d, 0.45), lv - 1, lv)
        if mat in ('fr', 'sd'):
            u, v = S.tri_uv(X, n)
            lv = np.where(S.tile(u, v, FUR) & (n[1] > 0.1), lv - 1, lv)
        col = np.array(ramp)[S.q(lv, st)]
        if mat == 'fr' and nm.startswith('ear'):
            ys = p.V[:, 1]
            t = (X[:, 1] - ys.min()) / max(ys.max() - ys.min(), 1e-6)
            col[t > 0.55] = pal['char']
            col[(t > 0.45) & (t <= 0.55)] = pal['ember_rim']
        return S.rgba(col), glow
    return paint


def pal_sheet(out):
    import ejak_gen as G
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/ember_jackal_mesh_pal_1204.png'))
