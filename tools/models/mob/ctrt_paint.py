# -*- coding: utf-8 -*-
"""峰の甲羅のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/ctrt_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め・後ろ）
甲羅は青みの粘板岩で、板の継ぎ目の暗い線と上の縁の明るい線（横の層）。峰の頂（高い所）と上向きの面は雪の白。
肌は暗い焦げ茶（下向きの面は明るい腹の色）。嘴・爪・目は骨の白。光る所は大きな峰の割れ目だけ（雷のジグザグ。四方の面に）。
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
SK = None


def prepare(parts):
    global SK
    SK = S.Skin(parts)


ROOT = Path(__file__).resolve().parents[3]
PICK = 1

PALETTES = {
    1: dict(name='1 青い粘板岩・雪・焦げ茶の肌・黄白の雷',
            sl=[(34, 40, 52), (46, 54, 66), (62, 72, 86), (80, 92, 106), (106, 118, 134)], line=(24, 28, 36), hi=(140, 152, 166),
            snow=[(206, 214, 224), (236, 240, 246)],
            sk=[(32, 22, 18), (44, 32, 26), (60, 44, 34), (78, 58, 44), (104, 80, 60)], belly=(122, 100, 80),
            wt=[(190, 184, 166), (214, 208, 192), (232, 228, 214), (246, 244, 234)], gl=(255, 246, 170)),
    2: dict(name='2 赤茶の岩・雪・灰の肌・青白い雷',
            sl=[(78, 50, 40), (100, 64, 50), (124, 82, 64), (148, 102, 80)], line=(46, 28, 22), hi=(176, 130, 104),
            snow=[(210, 214, 220), (240, 242, 246)],
            sk=[(56, 56, 58), (74, 74, 78), (94, 94, 98), (116, 116, 120)], belly=(140, 140, 136),
            wt=[(190, 184, 166), (214, 208, 192), (232, 228, 214), (246, 244, 234)], gl=(170, 220, 255)),
    3: dict(name='3 苔の緑の岩・雪・黒い肌・金の雷',
            sl=[(44, 60, 46), (58, 78, 58), (74, 98, 72), (92, 118, 88)], line=(26, 36, 28), hi=(124, 150, 112),
            snow=[(214, 220, 214), (240, 244, 240)],
            sk=[(26, 24, 24), (38, 36, 36), (52, 48, 48), (68, 62, 62)], belly=(96, 88, 80),
            wt=[(190, 184, 166), (214, 208, 192), (232, 228, 214), (246, 244, 234)], gl=(255, 210, 90)),
}


def _bolt(X):
    """大きな峰の雷の割れ目: 高さに沿うジグザグを四方の向きに（角度で見る）"""
    import ctrt_gen as G
    ang = np.arctan2(X[:, 2] - 2.4, X[:, 0] - 0.8)
    y = X[:, 1]
    m = np.zeros(len(X), bool)
    for a0 in (0.4, 0.4 + math.pi / 2, 0.4 + math.pi, 0.4 + 3 * math.pi / 2):
        zig = a0 + 0.22 * (np.abs(((y * 0.5) % 2.0) - 1.0) * 2 - 1)
        da = np.abs(((ang - zig + math.pi) % (2 * math.pi)) - math.pi)
        m |= (da < 0.12) & (y > 9.4 - G.DROP + 1.0) & (y < 19.0 - G.DROP)
    return m


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        import ctrt_gen as G
        k = len(X)
        mat = p.mat if p.mat in pal else 'sl'
        nm = p.name
        glow = np.zeros(k, bool)
        ramp = pal[mat]
        lv = SK.level(p, X, fi, len(ramp), bias=0.1, ao_w=1.2)
        lv = np.where(S.rim(d, 0.4), lv + 0.7, lv)
        col = np.array(ramp)[S.q(lv, len(ramp))]
        if mat == 'sl':
            y = X[:, 1] + G.DROP
            seam = (y % 2.6) < 0.24
            col[seam] = np.array(pal['line'])
            col[((y % 2.6) > 0.24) & ((y % 2.6) < 0.44)] = np.array(pal['hi'])
            snow = (y > 16.2) | ((n[1] > 0.75) & (y > 11.2))
            if nm.startswith('peak_'):
                snow = snow | (y > p.V[:, 1].max() + G.DROP - 1.3)
            col[snow] = np.array(pal['snow'][1 if n[1] > 0.4 else 0])
            if nm.startswith('peak') and not nm.startswith('peak_'):
                b = _bolt(X) & ~snow
                col[b] = np.array(pal['gl'])
                glow |= b
        if mat == 'sk':
            nrm = SK.normal(p, X, fi)
            col[nrm[:, 1] < -0.5] = np.array(pal['belly'])
            col[(d < 0.1) & (nrm[:, 1] >= -0.5)] = np.array(ramp[0])  # 肌の皺の稜は暗く
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import ctrt_gen as G
    tiles = []
    F = G.build()
    prepare(F)
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, (512, 512))
        row = [K.render(F, yaw, pit, (360, 300), 13.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((-35, 15), (145, 15))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (730 * 3, 330), (20, 22, 30, 255))
    dr = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 18)
    for i, (nm, row) in enumerate(tiles):
        dr.text((i * 730 + 6, 4), nm, fill=(230, 230, 230), font=font)
        for j, im in enumerate(row):
            sheet.paste(im, (i * 730 + j * 360, 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    if sys.argv[1] == 'pal':
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/crag_tortoise_mesh_pal_1204.png'))
