# -*- coding: utf-8 -*-
"""棘うさぎのメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/sphr_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め前・斜め後ろ）
毛は岩の灰茶で、背に濃い縞（岩の層。横に 3 本）。腹・鼻づら・尾・前足の先は薄いクリーム。
棘は象牙で先の 3 割が焦げ茶、返しも先が焦げ茶。耳の内と鼻は桃。目は黒に赤い光の点（光らない）。光る所はない。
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

PALETTES = {
    1: dict(name='1 岩の灰茶・クリーム・象牙の矢に赤茶の矢羽と黒い鏃',
            fu=[(62, 54, 48), (88, 78, 68), (114, 102, 90), (140, 128, 114), (166, 154, 140)],
            lt=[(176, 166, 146), (204, 194, 172), (226, 218, 198), (244, 238, 222)],
            bn=[(150, 140, 112), (190, 180, 150), (220, 212, 186), (242, 236, 214)],
            fe=[(96, 36, 26), (136, 56, 38), (172, 82, 54), (204, 116, 80)],
            ah=[(20, 18, 20), (38, 34, 36), (62, 58, 58), (96, 92, 90)],
            pk=[(150, 86, 88), (186, 118, 116), (214, 150, 144), (234, 180, 172)],
            rk=[(46, 42, 40), (64, 60, 56), (84, 80, 74), (106, 100, 94)],
            stripe=(52, 46, 42), eye=(14, 10, 10), eyeg=(200, 50, 40), band=(240, 232, 214)),
}
SK = None
FUR = ['......',
       '.#....',
       '......',
       '...#..',
       '......',
       '......']


def prepare(parts):
    global SK
    SK = S.Skin(parts)


def painter_for(pal, stage=None):
    """12/04 夜 v2（形 D 背の矢）: skinkit の滑らかな陰。毛は短い毛先の点、背に岩の層の縞。矢の軸は象牙で鏃の手前に黒い糸の巻き、
    矢羽は赤茶で白い帯 1 本と羽の筋、鏃は黒で稜が明るい。耳の内は桃。光る所はない。"""
    import sphr_gen as G

    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'fu'
        nm = p.name
        ramp = pal[mat]
        st = len(ramp)
        lv = SK.level(p, X, fi, st, bias=0.1, ao_w=1.3)
        u, v = S.tri_uv(X, n)
        if mat == 'fu':
            lv = np.where(S.tile(u, v, FUR, 0.4), lv - 1, lv)
        if mat == 'ah':
            lv = np.where(S.rim(d, 0.3), lv + 2, lv)
        else:
            lv = np.where(S.rim(d, 0.3), lv - 1, lv)
        col = np.array(ramp)[S.q(lv, st)]
        if mat == 'fe':
            y0, y1 = p.V[:, 1].min(), p.V[:, 1].max()
            t = (X[:, 1] - y0) / max(y1 - y0, 1e-6)
            col[np.abs(t - 0.55) < 0.08] = np.array(pal['band'])
            col[(np.abs(t - 0.55) >= 0.08) & ((X[:, 1] * 3.0) % 1.0 < 0.25)] = np.array(ramp[0])
        if nm.startswith('spine'):
            i = int(nm[-1])
            pv = G.PIV['spine%d' % i]
            L = G.SPINE_L[i] * 1.15
            h = X[:, 1] - pv[1]
            col[(h > L * 0.66) & (h < L * 0.76) & ((X[:, 1] * 4.0) % 1.0 < 0.5)] = np.array(pal['ah'][1])
        if nm == 'torso' and n[1] > 0.2:   # 背の岩の層の縞
            w = (X[:, 2] + 7.0) % 3.6
            col[(w < 0.7) & (X[:, 1] > 7.6)] = np.array(pal['stripe'])
        if nm == 'skull':
            for sg in (1, -1):
                if n[0] * sg > 0.3:
                    e = np.hypot(X[:, 2] + 8.9, X[:, 1] - 9.6)
                    col[e < 0.55] = np.array(pal['eye'])
                    col[np.hypot(X[:, 2] + 9.05, X[:, 1] - 9.75) < 0.2] = np.array(pal['eyeg'])
        if nm.startswith('ear_') and n[2] < -0.3:
            inner = np.abs(X[:, 0] - X[:, 0].mean()) < 0.28
            col[inner] = np.array(pal['pk'][2])
        return S.rgba(col), np.zeros(k, bool)
    return paint


def pal_sheet(out):
    import sphr_gen as G
    F = G.build()
    prepare(F)
    pal = PALETTES[PICK]
    atlas, glow, uvs = K.bake(F, painter_for(pal), 5.0, (512, 512))
    row = [K.render(F, yaw, pit, (360, 400), 15.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((-40, 12), (90, 5), (150, 16))]
    sheet = Image.new('RGBA', (1080, 430), (20, 22, 30, 255))
    ImageDraw.Draw(sheet).text((6, 4), pal['name'], fill=(230, 230, 230), font=ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 18))
    for j, im in enumerate(row):
        sheet.paste(im, (j * 360, 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    if sys.argv[1] == 'pal':
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/spine_hare_mesh_pal_1204.png'))
