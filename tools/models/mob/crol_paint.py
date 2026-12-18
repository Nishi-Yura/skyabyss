# -*- coding: utf-8 -*-
"""燠虫のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/crol_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め・腹）
殻は玄武岩の黒灰で、天板の後ろの自由な縁に錆の赤の線、殻の上に細い横の筋。節の間の膜は暗い茶。脚と触角は黒。
腹（下向きの面）は暗い膜の上に熾の橙の帯（節ごとに 1 本）。光る所は腹の帯だけ。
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
PICK = 1

PALETTES = {
    1: dict(name='1 玄武岩の黒灰・錆の縁・熾の腹',
            sh=[(26, 22, 20), (38, 33, 30), (52, 46, 41), (68, 60, 54)], line=(150, 58, 26),
            mb=[(24, 14, 10), (34, 20, 14), (46, 28, 20), (58, 36, 26)],
            dk=[(14, 11, 10), (24, 20, 18), (36, 30, 26), (48, 40, 36)],
            rs=[(96, 36, 16), (122, 48, 22), (150, 62, 28), (176, 78, 36)],
            ember=(246, 120, 34), core=(255, 200, 80), ash=[(88, 82, 76), (112, 106, 98)]),
    2: dict(name='2 灰の白い殻・黒い縁・赤い腹',
            sh=[(110, 106, 100), (138, 134, 126), (164, 160, 152), (190, 186, 178)], line=(30, 26, 24),
            mb=[(40, 34, 32), (54, 46, 42), (70, 60, 54), (86, 74, 66)],
            dk=[(30, 26, 24), (44, 40, 36), (58, 52, 48), (74, 66, 60)],
            rs=[(40, 34, 32), (56, 48, 44), (72, 62, 56), (90, 78, 70)],
            ember=(230, 50, 30), core=(255, 150, 90)),
    3: dict(name='3 鉄の青黒・銅の縁・黄の腹',
            sh=[(22, 26, 34), (32, 38, 50), (44, 52, 66), (58, 68, 84)], line=(180, 110, 60),
            mb=[(16, 18, 24), (24, 28, 36), (34, 38, 48), (44, 50, 62)],
            dk=[(12, 14, 18), (20, 22, 28), (30, 34, 42), (42, 46, 56)],
            rs=[(130, 76, 40), (160, 96, 52), (186, 118, 66), (208, 140, 82)],
            ember=(255, 200, 60), core=(255, 245, 170)),
}


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'sh'
        nm = p.name
        glow = np.zeros(k, bool)
        ramp = pal[mat]
        lv = SK.level(p, X, fi, len(ramp), bias=0.05, ao_w=1.0)
        lv = np.where(S.rim(d, 0.15), lv + 0.7, lv)
        if nm.startswith('plate') and n[1] > -0.6:  # 玄武岩の小さな穴（粒）
            pit = (((np.floor(X[:, 0] * 1.1) * 7 + np.floor(X[:, 2] * 1.1) * 3 + np.floor(X[:, 1] * 1.1) * 5) % 9) == 0)
            lv = np.where(pit, lv - 1.2, lv)
        col = np.array(ramp)[S.q(lv, len(ramp))]
        belly = n[1] < -0.6
        if nm.startswith('plate') or nm.startswith('memb') or nm == 'brow':
            if belly:
                col[:] = np.array(pal['mb'][1])
                c = p.V.mean(0)
                band = np.abs(X[:, 2] - c[2]) < (0.55 if nm.startswith('plate') else 0.3)
                band &= np.abs(X[:, 0]) < 3.0
                col[band] = np.array(pal['ember'])
                mid = band & (np.abs(X[:, 0]) < 0.8)
                col[mid] = np.array(pal['core'])
                glow[band] = True
            elif nm.startswith('plate'):
                c = p.V.mean(0)
                rel = X[:, 2] - c[2]
                edge = rel < -0.8
                ny = SK.normal(p, X, fi)[:, 1]
                if 'ash' in pal:  # 天板に積もる灰（真ん中の筋だけ）
                    ash = (ny > 0.72) & (np.abs(X[:, 0]) < 2.4) & ~edge & (((np.floor(X[:, 0] * 1.4) + np.floor(X[:, 2] * 1.4)) % 3) != 0)
                    col[ash] = np.array(pal['ash'])[np.where(ny[ash] > 0.93, 1, 0)]
                    lip = rel < -1.05  # 持ち上がった後ろの縁の裏は熾で光る（節ごとの光る筋）
                    col[edge] = np.array(pal['line'])
                    col[lip] = np.array(pal['ember'])
                    glow[lip] = True
                else:
                    col[edge] = np.array(pal['line'])
                groove = (np.abs(rel - 0.35) < 0.22) & (X[:, 1] > 2.0)
                col[groove & ~edge] = np.array(ramp[0])
            elif nm.startswith('memb') and 'ash' in pal:  # 節の間の膜: 上の継ぎ目から熾が覗く（歩いているときも見える光）
                hot = X[:, 1] > 1.9
                col[hot] = np.array(pal['ember'])
                col[hot & (X[:, 1] > 3.4)] = np.array(pal['core'])
                glow[hot] = True
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import crol_gen as G
    tiles = []
    F = G.build()
    prepare(F)
    for key, pal in [(PICK, PALETTES[PICK])]:
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, (512, 512))
        row = [K.render(F, yaw, pit, (360, 280), 13.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((145, 25), (90, -20))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (730 * 3, 310), (20, 22, 30, 255))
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/cinder_roller_mesh_pal_1204.png'))
