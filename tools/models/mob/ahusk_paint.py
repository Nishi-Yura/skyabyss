# -*- coding: utf-8 -*-
"""灰被りの屑のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/ahusk_paint.py pal [<出力.png>]     # 配色 3 案の一覧（殻の姿・燃えた姿）
殻は灰を練った土で、指で撫でた斜めの筋。芯は焦げた黒にひびの線。釘は黒い鉄で、刺さった周りの殻だけ熾で光る。
燃えた姿の絵（FLARE = True なので lordmesh が同じ UV でもう一枚焼く）: 芯のひびが光り、炎は根元が赤く先が黄色。
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402
from abfl_paint import _lv  # noqa: E402
import skinkit as S  # noqa: E402

SK = None


def prepare(parts):
    # 12/05: 滑らかな陰と付け根の陰（skinkit）。一覧（pal）では呼ばれないので古い平らな段のまま
    global SK
    SK = S.Skin(parts)

ROOT = Path(__file__).resolve().parents[3]
PICK = 1
FLARE = True

PALETTES = {
    1: {'name': '1 土色の灰・焦げた黒・橙の熾',
        'cl': [(78, 66, 58), (108, 94, 82), (138, 122, 106), (166, 150, 132)],
        'co': [(16, 14, 14), (30, 26, 26), (46, 40, 38), (64, 56, 52)],
        'ir': [(22, 22, 26), (38, 38, 44), (58, 58, 66), (84, 84, 94)],
        'dk': [(10, 8, 8), (24, 18, 16)],
        'cr': (96, 40, 26),
        'gl': [(255, 96, 24), (255, 160, 60), (255, 220, 130)]},
    2: {'name': '2 白い灰・赤茶の芯・赤い熾',
        'cl': [(132, 128, 122), (166, 162, 154), (196, 192, 184), (222, 218, 210)],
        'co': [(40, 20, 16), (62, 32, 24), (86, 46, 34), (112, 62, 46)],
        'ir': [(22, 22, 26), (38, 38, 44), (58, 58, 66), (84, 84, 94)],
        'dk': [(14, 8, 8), (30, 18, 16)],
        'cr': (130, 40, 30),
        'gl': [(230, 40, 24), (255, 100, 60), (255, 180, 130)]},
    3: {'name': '3 黒い灰・灰青の芯・青い火',
        'cl': [(46, 44, 46), (66, 64, 66), (90, 86, 88), (116, 110, 110)],
        'co': [(30, 34, 44), (46, 52, 64), (64, 72, 86), (86, 96, 112)],
        'ir': [(22, 22, 26), (38, 38, 44), (58, 58, 66), (84, 84, 94)],
        'dk': [(6, 6, 10), (16, 16, 22)],
        'cr': (40, 60, 110),
        'gl': [(60, 140, 255), (130, 190, 255), (210, 236, 255)]},
}

NAIL_F, NAIL_B = np.array([0.6, 22.4, 4.6]), np.array([0.3, 21.8, -4.4])  # 釘が殻を抜ける所


def _t(p, X):
    a, b = p.V[0], p.V[-1]
    if p.name.startswith(('fl_', 'poker')):
        a = p.V[np.argmin(p.V[:, 1])]
        b = p.V[np.argmax(p.V[:, 1])]
    ab = b - a
    return np.clip(((X - a) @ ab) / max(1e-6, ab @ ab), 0, 1)


def painter_for(pal, stage=None, flared=False):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'cl'
        ramp = pal[mat]
        g = np.array(pal['gl'])
        glow = np.zeros(k, bool)
        if mat == 'gl':
            t = _t(p, X)
            col = g[np.clip((t * 3).astype(int), 0, 2)]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        if mat == 'dk':
            col = np.array(ramp)[np.where(d < 0.3, 1, 0)]
            if p.name == 'cr_mouth':  # 背の窯の口: 奥で熾がくすぶる（殻の姿の目を引く 1 か所）
                hot = (d > 0.35) & (n[1] > 0.2)
                col[hot] = g[0]
                glow = glow | hot
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        lv = np.full(k, _lv(n, len(ramp), 0.0))
        if SK is not None:
            lv = S.q(SK.level(p, X, fi, len(ramp)), len(ramp))
        hot = np.zeros(k, bool)
        crack = np.zeros(k, bool)
        if mat == 'cl':
            u = X[:, 0] * 0.7 + X[:, 1] + X[:, 2] * 0.5
            streak = (u % 2.2) < 0.35  # 指で撫でた斜めの筋
            lv = np.where(streak & (n[1] < 0.6), lv - 1, lv)
            lv = np.where(d < 0.25, lv + 1, lv)
            near = np.minimum(np.linalg.norm(X - NAIL_F, axis=1), np.linalg.norm(X - NAIL_B, axis=1))
            hot = hot | (near < 1.5)  # 釘の刺さった周りの熾
            ring = (near >= 1.5) & (near < 2.3)
            col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
            col[ring] = np.array(pal['cr'])
        else:
            if mat == 'co':
                u = np.abs(np.sin(X[:, 1] * 1.3 + X[:, 0] * 0.9) + np.sin(X[:, 2] * 1.7 - X[:, 1] * 0.6))
                crack = u < 0.16  # 芯のひび
            if mat == 'ir':
                lv = np.where(d < 0.2, lv + 1, lv)
                if p.name == 'poker':
                    hot = hot | (_t(p, X) > 0.9)  # 先が熱い
            col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
            if flared:
                hot = hot | crack
            else:
                col[crack] = np.array(pal['cr'])
        col[hot] = g[0]
        glow = glow | hot
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import ahusk_gen as G
    tiles = []
    for key, pal in PALETTES.items():
        row = []
        for fl in (False, True):
            F = G.build_view(G.PICK_V, fl)
            atlas, glow, uvs = K.bake(F, painter_for(pal, flared=fl), 4.0, (1024, 1024))
            row.append(K.render(F, 145, 15, (360, 420), 9.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)))
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (730 * 3, 450), (20, 22, 30, 255))
    dr = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 18)
    for i, (nm, row) in enumerate(tiles):
        dr.text((i * 730 + 6, 4), nm + '（殻・燃えた姿）', fill=(230, 230, 230), font=font)
        for j, im in enumerate(row):
            sheet.paste(im, (i * 730 + j * 360, 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    if sys.argv[1] == 'pal':
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/ash_husk_mesh_pal_1204.png'))
