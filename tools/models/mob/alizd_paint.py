# -*- coding: utf-8 -*-
"""灰被りの大蜥蜴のメッシュの絵（12/04 夜）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/alizd_paint.py pal [<出力.png>]     # 配色 3 案の一覧
皮: 灰を被った鱗（上を向く面ほど白い灰）、粒の鱗の点、背に横の帯。棘: 根が皮の色、先ほど黒い（焦げ）。
腹は明るい。光は熾の 1 色（目・口の奥・背の灰の割れ目）。晶の大蜥蜴（青い晶）と違う色にする。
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
L = K._unit([-0.45, 0.8, -0.55])
PICK = 1

PALETTES = {
    1: {'name': '1 炭の皮・灰の殻の板・焦げた棘・熾の噴き口と割れ目',
        'sk': [(34, 28, 26), (52, 44, 40), (74, 64, 56), (100, 88, 78)],
        'ash': [(118, 112, 106), (146, 140, 132)],
        'pl': [(92, 88, 84), (128, 124, 118), (166, 162, 154), (204, 200, 192)],
        'vt': [(30, 24, 22), (48, 38, 34), (68, 56, 50), (90, 76, 68)],
        'heat': [(110, 36, 20), (170, 60, 24)],
        'bl': [(130, 104, 80), (166, 136, 106), (198, 170, 138)],
        'sp': [(30, 26, 24), (70, 60, 52), (120, 106, 92)],
        'tp': [(200, 190, 170), (228, 220, 204), (246, 242, 232)],
        'gl': [(255, 110, 30), (255, 170, 70), (255, 230, 150)]},
    2: {'name': '2 黒い皮・白い灰・赤い熾',
        'sk': [(24, 22, 22), (40, 36, 36), (60, 56, 54), (86, 80, 76)],
        'ash': [(196, 194, 190), (226, 224, 220)],
        'bl': [(70, 60, 56), (96, 84, 78), (124, 110, 102)],
        'sp': [(14, 12, 12), (40, 36, 34), (80, 74, 70)],
        'tp': [(200, 190, 170), (228, 220, 204), (246, 242, 232)],
        'gl': [(255, 60, 40), (255, 120, 90), (255, 200, 170)]},
    3: {'name': '3 赤錆の皮・灰の背・黄の熾',
        'sk': [(90, 44, 28), (124, 64, 40), (160, 90, 58), (194, 122, 82)],
        'ash': [(150, 146, 140), (182, 178, 172)],
        'bl': [(170, 140, 100), (200, 172, 130), (224, 202, 164)],
        'sp': [(36, 24, 18), (80, 50, 34), (130, 88, 60)],
        'tp': [(200, 190, 170), (228, 220, 204), (246, 242, 232)],
        'gl': [(255, 210, 80), (255, 236, 150), (255, 250, 220)]},
}


def painter_for(pal):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'sk'
        ramp = pal[mat]
        g = np.array(pal['gl'])
        glow = np.zeros(k, bool)
        nm = p.name
        if mat == 'gl':
            col = g[np.where(d < 0.35, 1, 2)]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        lv = SK.level(p, X, fi, len(ramp), bias=0.0, ao_w=1.6)
        ny = SK.normal(p, X, fi)[:, 1]
        if mat == 'sk':
            grain = ((np.floor(X[:, 0] * 0.9) + np.floor(X[:, 2] * 0.9) * 3) % 7) == 0  # 粒の鱗
            lv = np.where(grain, lv - 0.6, lv)
            if nm.startswith(('fore', 'hind')) and '_toe' not in nm:  # 脚の横の帯（鱗の段）
                lv = np.where((np.floor(X[:, 1] * 0.8) % 2) == 0, lv - 0.5, lv)
        if mat == 'pl':  # 灰の殻の板: 縁を黒い線で囲み、真ん中の稜を明るく
            lv = lv + 0.3
            lv = np.where(np.abs(X[:, 0] - p.V[:, 0].mean()) < 0.35, lv + 0.7, lv)
        col = np.array(ramp)[S.q(lv, len(ramp))]
        if mat == 'pl':
            rim = S.rim(d, 0.3)
            col[rim] = pal['sp'][0]
            seam = S.rim(d, 0.55) & (X[:, 1] < p.V[:, 1].mean() + 0.2)  # 12/05: 板の下の縁（皮との継ぎ目）から熾が漏れる
            col[seam] = g[0]
            glow = glow | seam
        if mat == 'sk':
            ash = ny > 0.8
            col[ash] = np.array(pal['ash'])[np.where(ny[ash] > 0.94, 1, 0)]  # 上を向く面に積もる灰
            if nm in ('disc', 'tail1'):  # 殻の板のあいだの皮に熾の割れ（細い折れ線を 3 本に 1 本だけ）
                u = X[:, 0] * 0.55 + np.sin(X[:, 2] * 0.9) * 0.8
                line = np.abs((u % 3.0) - 1.5) < 0.32
                hot = (np.floor(u / 3.0) % 2) == 0
                crack = line & hot & (ny > 0.3)
                col[crack] = g[0]
                glow = glow | crack
        if mat == 'sp':  # 棘: 根は皮の色、先ほど焦げて黒い
            t = np.linalg.norm(X - p.V[0], axis=1)
            col = np.array(ramp)[np.clip(2 - (t / 2.0).astype(int), 0, 2)]
        if mat == 'vt':  # 噴き口: 上へいくほど赤く焼け、口の縁が光る
            y0, y1 = p.V[:, 1].min(), p.V[:, 1].max()
            t = (X[:, 1] - y0) / max(1e-6, y1 - y0)
            col[t > 0.62] = pal['heat'][0]
            col[t > 0.8] = pal['heat'][1]
            m = t > 0.92
            col[m] = g[0]
            glow = glow | m
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import alizd_gen as G
    F = G.build()
    prepare(F)
    pal = PALETTES[PICK]
    atlas, glow, uvs = K.bake(F, painter_for(pal), 4.0, (1024, 1024))
    row = [K.render(F, yaw, pit, (480, 400), 5.0, (0, 10, 4), atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255))
           for yaw, pit in ((-30, 24), (150, 30), (90, 6))]
    sheet = Image.new('RGBA', (480 * 3, 430), (20, 22, 30, 255))
    dr = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 18)
    dr.text((6, 4), pal['name'], fill=(230, 230, 230), font=font)
    for j, im in enumerate(row):
        sheet.paste(im, (j * 480, 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    if sys.argv[1] == 'pal':
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/ash_lizard_mesh_pal_1204.png'))
