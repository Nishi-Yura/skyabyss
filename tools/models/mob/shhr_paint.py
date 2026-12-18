# -*- coding: utf-8 -*-
"""殻背の兎のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/shhr_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め前・斜め後ろ）
毛は月の岩の灰、腹・鼻づら・尾・足先は淡い灰白。目は黒い点（白い光の点つき）。
殻は暗い玄武岩の灰で、あばたの穴は 2 か所だけ（暗い輪）。殻の縁と欠け口・角の先は銀。耳の先の星だけ光る。
段 1 は殻の頂に光る割れ目、段 2 は割れ目が長い（どちらも星の光の色で光る）。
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

PALETTES = {
    1: dict(name='1 夜の藍灰の毛・月の白い殻（あばた）・銀の縁・青白の星',
            fu=[(30, 32, 46), (46, 48, 66), (66, 68, 88), (90, 92, 112), (116, 118, 138)],
            lt=[(150, 152, 166), (182, 184, 196), (210, 212, 222), (236, 238, 244)],
            sh=[(92, 94, 108), (128, 128, 136), (164, 162, 160), (196, 192, 182), (222, 218, 204), (242, 238, 226)],
            ag=[(120, 128, 150), (164, 172, 190), (204, 210, 224), (240, 244, 252)],
            eye=(10, 10, 16), gl=(200, 230, 255), gl2=(250, 252, 255)),
}
SK = None
FUR = ['.....',
       '.#...',
       '.....',
       '...#.',
       '.....']
CRATERS = ((-30.0, 0.6, 0.6), (-8.0, -0.5, 0.75), (16.0, 0.3, 0.5), (36.0, -0.6, 0.65), (56.0, 0.4, 0.45))


def prepare(parts):
    global SK
    SK = S.Skin(parts)


def painter_for(pal, stage=None):
    """12/04 夜 v2: skinkit の滑らかな陰。殻は月の白（上を向く外の面が明るく、内の面は暗い）、あばたは輪（下の縁が暗く上の縁が明るい）、
    縁は銀。毛は夜の藍灰で毛先の点、胸と口もとは淡い。段 1・2 は殻の頂の割れ目が光る（青白、芯が白）。"""
    import shhr_gen as G
    st = G.STAGE if stage is None else stage

    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if (p.mat in pal or p.mat == 'st') else 'fu'
        nm = p.name
        glow = np.zeros(k, bool)
        gl = np.array(pal['gl'])
        if mat == 'st':
            return S.rgba(np.tile(gl, (k, 1))), np.ones(k, bool)
        ramp = pal[mat]
        nst = len(ramp)
        lv = SK.level(p, X, fi, nst, bias=0.12, ao_w=1.2)
        u, v = S.tri_uv(X, n)
        if mat == 'ag':
            lv = np.where(S.rim(d, 0.25), lv + 1, lv)
        elif mat == 'fu':
            lv = np.where(S.tile(u, v, FUR, 0.4), lv - 1, lv)
            lv = np.where(S.rim(d, 0.3), lv - 1, lv)
        if nm == 'moon':
            ang = np.degrees(np.arctan2(X[:, 2] - G.CZ, X[:, 1] - G.CY))
            rr = np.hypot(X[:, 2] - G.CZ, X[:, 1] - G.CY)
            outer = rr > G.RIN + 1.0
            lv = np.where(outer, lv + 0.6, lv - 1.5)
            for a0, x0, r0 in CRATERS:
                q = np.hypot(X[:, 0] - x0, (ang - a0) * 0.09)
                ring = (q < r0) & (q > r0 - 0.22)
                upper = (ang - a0) < 0
                lv = np.where(ring & upper, lv + 1.5, np.where(ring, lv - 2, lv))
                lv = np.where(q <= r0 - 0.22, lv - 0.6, lv)
            lv = np.where(S.rim(d, 0.3), lv - 1, lv)
        col = np.array(ramp)[S.q(lv, nst)]
        if nm == 'moon' and st >= 1:      # 頂の光る割れ目（ジグザグ）
            half = 12.0 if st == 1 else 34.0
            zz = 0.35 * np.abs(((ang * 0.25) % 2.0) - 1.0) - 0.17
            crack = (np.abs(ang - 8.0) < half) & (np.abs(X[:, 0] - zz) < 0.22)
            col[crack] = gl
            col[crack & (np.abs(X[:, 0] - zz) < 0.09)] = np.array(pal['gl2'])
            glow |= crack
        if nm == 'skull' and n[2] < -0.2:
            for sg in (1, -1):
                e = np.hypot(X[:, 0] - sg * 1.15, X[:, 1] - 6.4)
                col[e < 0.42] = np.array(pal['eye'])
                col[np.hypot(X[:, 0] - sg * 1.15 + 0.15, X[:, 1] - 6.55) < 0.13] = np.array(pal['lt'][3])
        if nm.startswith('ear_') and n[2] < -0.3:
            inner = np.abs(X[:, 0] - X[:, 0].mean()) < 0.25
            col[inner] = np.array(pal['lt'][1])
        return S.rgba(col), glow
    return paint


def pal_sheet(out):
    import shhr_gen as G
    tiles = []
    for key, pal in [(PICK, PALETTES[PICK])]:
        row = []
        for yaw, pit, st in ((-35, 12, 0), (140, 14, 2)):
            F = G.build(None, st)
            prepare(F)
            atlas, glow, uvs = K.bake(F, painter_for(pal, st), 6.0, (512, 512))
            row.append(K.render(F, yaw, pit, (300, 260), 16.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)))
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (610 * 3, 290), (20, 22, 30, 255))
    dr = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for i, (nm, row) in enumerate(tiles):
        dr.text((i * 610 + 6, 4), nm + '（右は段 2）', fill=(230, 230, 230), font=font)
        for j, im in enumerate(row):
            sheet.paste(im, (i * 610 + j * 300, 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    if sys.argv[1] == 'pal':
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/shell_hare_mesh_pal_1204.png'))
