# -*- coding: utf-8 -*-
"""戻り火のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/bkfr_paint.py pal [<出力.png>]     # 配色 3 案の一覧（形 0・形 2）
籠は黒い鉄で縁に明るい線、帯と吊り輪は真鍮。芯の炎は外が橙・内が黄で、上へ行くほど明るい。尾は橙から暗い赤、先は煤の灰（光らない）。
形 1 は格子のひびが光り、形 2 は外れた格子の端も光る。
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
    1: {'name': '1 黒鉄・真鍮・橙の炎',
        'ir': [(22, 22, 26), (38, 38, 44), (58, 58, 66), (96, 96, 106)],
        'br': [(120, 84, 30), (164, 122, 48), (204, 162, 74), (236, 202, 116)],
        'fl': [(120, 30, 20), (190, 70, 30), (240, 130, 40)], 'soot': (70, 66, 64),
        'dk': [(10, 4, 2), (30, 10, 6)],
        'gl': [(255, 110, 24), (255, 170, 60), (255, 230, 140)],
        'fire': [(200, 40, 16), (250, 96, 22), (255, 160, 40), (255, 222, 110), (255, 248, 210)]},
    2: {'name': '2 錆びた鉄・銅・赤い炎',
        'ir': [(60, 34, 24), (86, 50, 34), (114, 70, 48), (150, 98, 70)],
        'br': [(120, 56, 34), (164, 84, 52), (204, 118, 76), (232, 156, 108)],
        'fl': [(100, 16, 16), (170, 40, 30), (230, 80, 50)], 'soot': (60, 54, 52),
        'dk': [(10, 2, 2), (26, 6, 6)],
        'gl': [(240, 50, 30), (255, 110, 70), (255, 190, 150)]},
    3: {'name': '3 青黒い鉄・銀・青い炎',
        'ir': [(20, 24, 34), (34, 40, 54), (54, 62, 80), (90, 100, 120)],
        'br': [(130, 134, 140), (166, 170, 176), (200, 204, 210), (230, 234, 238)],
        'fl': [(20, 40, 110), (40, 90, 190), (90, 160, 250)], 'soot': (64, 66, 72),
        'dk': [(2, 4, 12), (6, 12, 30)],
        'gl': [(70, 150, 255), (140, 200, 255), (215, 238, 255)]},
}


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        import bkfr_gen as G
        st = G.STAGE if stage is None else stage
        k = len(X)
        mat = p.mat if p.mat in pal else 'ir'
        g = np.array(pal['gl'])
        glow = np.zeros(k, bool)
        nm = p.name
        if mat == 'gl' and 'fire' in pal:  # 炎: 芯ほど白く、外と先ほど赤い（芯からの距離で 5 段、舌は根から先へ）
            fr = np.array(pal['fire'])
            if nm.startswith('tongue') or nm == 'flame_tip':
                t = np.linalg.norm(X - p.V[0], axis=1) / max(1e-6, np.linalg.norm(p.V[-1] - p.V[0]))
                lvl = np.clip((3.6 - t * 4.2).astype(int), 0, 3)
            else:
                r = np.linalg.norm((X - np.array([0.0, 10.0, 0.0])) * np.array([1.0, 0.8, 1.0]), axis=1)
                lvl = np.clip((4.6 - r * 1.25).astype(int), 1, 4)
                front = SK.normal(p, X, fi)[:, 2] < -0.55  # 顔の側は明るく（顔の黒が締まる）
                lvl = np.where(front, np.maximum(lvl, 3), lvl)
            lvl = np.where(S.rim(d, 0.2), np.maximum(lvl - 1, 0), lvl)
            col = fr[lvl]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        if mat == 'gl':
            c = np.array([0.0, 10.4, 0.0])
            r = np.hypot(X[:, 0] - c[0], X[:, 2] - c[2])
            lvl = np.where((X[:, 1] > 11.5) | (r < 1.0), 2, np.where(d < 0.25, 0, 1))
            col = g[lvl]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        if mat == 'dk':
            col = np.array(pal['dk'])[np.where(d < 0.2, 1, 0)]
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        if mat == 'fl':  # 尾: 根は橙・中は暗い赤・先は煤
            t = np.clip((X[:, 2] - 0.6) / max(1.0, p.V[:, 2].max() - 0.6), 0, 1)
            fl = np.array(pal['fl'])
            col = np.where((t < 0.3)[:, None], fl[2], np.where((t < 0.62)[:, None], fl[1], np.where((t < 0.8)[:, None], fl[0], np.array(pal['soot']))))
            glow = t < 0.3
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        ramp = pal[mat]
        lv = SK.level(p, X, fi, len(ramp), bias=0.05, ao_w=1.2)
        if mat == 'ir':  # 内の火に照らされる: 籠の中を向く面が赤く焼ける
            nn = SK.normal(p, X, fi)
            inward = (nn[:, 0] * X[:, 0] + nn[:, 2] * X[:, 2]) < -0.5 * np.hypot(X[:, 0], X[:, 2])
            lv = np.where(S.rim(d, 0.18), len(ramp) - 1, lv)
        col = np.array(ramp)[S.q(lv, len(ramp))]
        if mat == 'ir' and (nm.startswith('bar') or nm in ('ring_top', 'dish')):
            col[inward] = (col[inward] * 0.5 + np.array(pal['fl'][1]) * 0.5).astype(int)
        hot = np.zeros(k, bool)
        if mat == 'ir' and nm.startswith('bar'):
            if st >= 1:
                hot = hot | ((np.abs(X[:, 1] - 9.0) < 0.25) | (np.abs(X[:, 1] - 14.2) < 0.2))  # 格子のひび
            if st >= 2 and nm in ('bar2', 'bar6'):
                hot = hot | (np.minimum(np.abs(X[:, 1] - p.V[:, 1].min()), np.abs(X[:, 1] - p.V[:, 1].max())) < 0.5)
        col[hot] = g[0]
        glow = glow | hot
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import bkfr_gen as G
    tiles = []
    for key, pal in [(PICK, PALETTES[PICK])]:
        row = []
        for st in (0, 2):
            F = G.build(None, st)
            prepare(F)
            atlas, glow, uvs = K.bake(F, painter_for(pal, st), 4.0, (1024, 1024))
            row.append(K.render(F, -35, 15, (360, 400), 12.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)))
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (730 * 3, 430), (20, 22, 30, 255))
    dr = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 18)
    for i, (nm, row) in enumerate(tiles):
        dr.text((i * 730 + 6, 4), nm + '（形 0・形 2）', fill=(230, 230, 230), font=font)
        for j, im in enumerate(row):
            sheet.paste(im, (i * 730 + j * 360, 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    if sys.argv[1] == 'pal':
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/backfire_mesh_pal_1204.png'))
