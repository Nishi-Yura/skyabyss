# -*- coding: utf-8 -*-
"""岩背の大猪のメッシュの絵（12/04 夜）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/rboar_paint.py pal [<出力.png>]     # 配色 3 案の一覧
毛皮: 短い剛毛の斜めの筋、背の剛毛は黒。岩: 上を向く面に苔、横の層の筋、欠けた縁が明るい。
牙: 根が黄ばみ先が白い。光は目の琥珀だけ（岩鯨の土地の野の獣、光りすぎない）。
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
L = K._unit([-0.45, 0.8, -0.55])
PICK = 1

PALETTES = {
    1: {'name': '1 焦げ茶の剛毛・層の灰岩と苔・琥珀の目',
        'hd': [(30, 20, 16), (48, 34, 26), (70, 50, 36), (96, 70, 50), (124, 94, 68)],
        'rk': [(40, 42, 46), (60, 62, 66), (84, 86, 88), (110, 112, 110), (138, 140, 134), (166, 166, 156)],
        'ms': [(40, 62, 28), (62, 88, 38), (86, 116, 50), (112, 142, 64)],
        'mn': [(12, 10, 10), (24, 20, 18), (38, 32, 28)],
        'sn': [(96, 60, 58), (130, 88, 82), (162, 118, 108), (190, 148, 134)],
        'bk': [(14, 12, 12), (28, 24, 22), (44, 38, 34)],
        'tk': [(140, 120, 80), (184, 168, 126), (220, 210, 176), (244, 240, 224)],
        'gl': [(255, 170, 60), (255, 210, 120), (255, 240, 200)]},
}
SK = None
BRISTLE = ['......',
           '.#....',
           '..#...',
           '......',
           '....#.',
           '.....#']
CRACK = ['.......',
         '...#...',
         '..#....',
         '..#....',
         '...#...',
         '....#..',
         '.......']


def prepare(parts):
    global SK
    SK = S.Skin(parts)


def painter_for(pal, stage=None):
    """12/04 夜 v2: skinkit の滑らかな陰。剛毛の斜めの筋・腹の泥、岩は層の筋と割れ目・稜の照り・上の面に苔（縁は段）、牙は根から先へ明るく輪の筋。"""
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'hd'
        glow = np.zeros(k, bool)
        if mat == 'gl':
            glow[:] = True
            return S.rgba(np.array(pal['gl'])[np.where(d < 0.4, 1, 2)]), glow
        ramp = pal[mat]
        st = len(ramp)
        lv = SK.level(p, X, fi, st, bias=0.1, ao_w=1.4)
        u, v = S.tri_uv(X, n)
        if mat == 'hd':
            lv = np.where(S.tile(u, v, BRISTLE, 0.6), lv - 1, lv)
            lv = np.where(X[:, 1] < 13.0, lv - 1, lv)  # 腹と脚の下は泥
            lv = np.where(S.rim(d, 0.5), lv - 1, lv)
        elif mat == 'rk':
            y0 = p.V[:, 1].min()
            lv = np.where(((X[:, 1] - y0) % 3.2) < 0.45, lv - 1.5, lv)  # 層の筋
            lv = np.where(S.tile(u, v, CRACK, 1.0), lv - 2, lv)
            lv = np.where(S.rim(d, 0.45), lv + 1.2, lv)
            col = np.array(ramp)[S.q(lv, st)]
            up = (n[1] > 0.55) | ((n[1] > 0.15) & (np.floor(X[:, 0] * 0.7 + X[:, 2] * 0.3) % 3 == 0) & ((X[:, 1] - p.V[:, 1].min()) > 3.0))  # 12/05: 苔を多く、側面にも縦に垂れる
            ml = SK.level(p, X, fi, len(pal['ms']), bias=0.1)
            col[up] = np.array(pal['ms'])[S.q(ml[up], len(pal['ms']))]
            return S.rgba(col), glow
        elif mat == 'tk':
            t = np.linalg.norm(X - p.V[0], axis=1)
            tl = t / max(np.linalg.norm(p.V - p.V[0], axis=1).max(), 1e-6)
            lv = lv * 0.5 + tl * 3.0
            lv = np.where((t % 1.6) < 0.25, lv - 1, lv)
        elif mat in ('mn', 'bk', 'sn'):
            lv = np.where(S.rim(d, 0.4), lv - 1, lv)
        return S.rgba(np.array(ramp)[S.q(lv, st)]), glow
    return paint


def pal_sheet(F, out):
    prepare(F)
    pal = PALETTES[PICK]
    atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, (1024, 1024))
    row = [K.render(F, yaw, pit, (360, 400), 6.0, (0, 16, 0), atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((-40, 12), (90, 5), (150, 20))]
    sheet = Image.new('RGBA', (1080, 430), (20, 22, 30, 255))
    ImageDraw.Draw(sheet).text((6, 4), pal['name'], fill=(230, 230, 230), font=ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 18))
    for j, im in enumerate(row):
        sheet.paste(im, (j * 360, 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    import rboar_gen as G
    if sys.argv[1] == 'pal':
        pal_sheet(G.build(), sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/rock_boar_mesh_pal_1204.png'))
