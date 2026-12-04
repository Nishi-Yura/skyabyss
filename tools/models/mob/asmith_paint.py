# -*- coding: utf-8 -*-
"""灰の鍛え手のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/asmith_paint.py pal [<出力.png>]     # 配色 3 案の一覧（前・後ろ）
鉄は玄武の青黒で、角は一段明るく、面の縁に鋲の列。青銅の箍と鋲。焦げた革は巻きの段。鞴の板は煤けた木の木目。
光る所は腹の炉の焚き口だけ（格子の奥が橙〜黄）。鞴の口は暗いまま。部屋で沈まないよう基の色はやや明るめ。
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402
from abfl_paint import _lv  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
PICK = 1
ATLAS = (1024, 1024)  # 体が大きく 512 に収まらない

PALETTES = {
    1: {'name': '1 玄武の青黒・青銅・焦げ革・煤けた木',
        'ir': [(40, 46, 58), (60, 68, 84), (84, 94, 112), (118, 128, 146)],
        'br': [(110, 70, 34), (150, 100, 50), (190, 138, 72), (224, 178, 104)],
        'le': [(56, 36, 26), (80, 54, 38), (106, 74, 52), (134, 98, 70)],
        'wd': [(58, 44, 34), (82, 64, 48), (108, 86, 64), (136, 110, 82)],
        'dk': [(8, 8, 12), (20, 20, 26)],
        'gl': [(255, 110, 24), (255, 176, 60), (255, 232, 150)]},
    2: {'name': '2 煤けた黒鉄・銅・黒革・赤い木',
        'ir': [(34, 32, 32), (54, 50, 50), (78, 72, 70), (108, 100, 96)],
        'br': [(120, 56, 34), (164, 84, 52), (204, 118, 76), (232, 156, 108)],
        'le': [(30, 26, 24), (46, 40, 36), (64, 56, 50), (86, 76, 68)],
        'wd': [(80, 36, 28), (108, 52, 38), (136, 70, 50), (164, 92, 66)],
        'dk': [(8, 6, 6), (20, 16, 16)],
        'gl': [(255, 80, 30), (255, 140, 70), (255, 210, 150)]},
    3: {'name': '3 灰の白鉄・金・茶革・灰の木',
        'ir': [(84, 84, 88), (114, 114, 118), (146, 146, 150), (180, 180, 184)],
        'br': [(140, 104, 30), (186, 146, 50), (222, 186, 80), (246, 220, 130)],
        'le': [(70, 48, 32), (98, 70, 48), (126, 94, 66), (156, 120, 86)],
        'wd': [(70, 66, 60), (96, 90, 82), (124, 118, 108), (152, 146, 134)],
        'dk': [(10, 10, 12), (24, 24, 28)],
        'gl': [(255, 120, 40), (255, 186, 80), (255, 236, 170)]},
}


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'ir'
        ramp = pal[mat]
        g = np.array(pal['gl'])
        glow = np.zeros(k, bool)
        nm = p.name
        if mat == 'gl':
            r = np.hypot(X[:, 0], X[:, 1] - 27.0)
            col = g[np.where(r < 1.6, 2, np.where(r < 3.2, 1, 0))]  # 奥ほど明るい
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        if mat == 'dk':
            col = np.array(ramp)[np.where(d < 0.3, 1, 0)]
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        lv = np.full(k, _lv(n, len(ramp), 0.0))
        col = None
        if mat == 'ir':
            lv = np.where(d < 0.3, lv + 1, lv)  # 角が光る
            big = nm in ('helm', 'gaunt_r') or nm.startswith('plate')
            if big:
                riv = (d > 0.9) & (d < 1.5) & ((np.round(X[:, 0] * 0.5) + np.round(X[:, 1] * 0.5) + np.round(X[:, 2] * 0.5)) % 4 == 0)
                lv = np.where(riv, lv + 1, lv)
                col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
                col[riv] = np.array(pal['br'][2])  # 青銅の鋲
            if nm == 'furnace':  # 焚き口のまわりが熱で赤らむ
                hot = (np.hypot(X[:, 0], X[:, 1] - 27.0) < 9.0) & (X[:, 2] > 12)
                col = col if col is not None else np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
                col[hot] = (col[hot] * 0.6 + np.array(pal['br'][0]) * 0.4).astype(int)
        if mat == 'le':
            wrap = (X[:, 1] % 2.4) < 0.5  # 巻きの段
            if nm.startswith('apron'):
                wrap = (np.abs(X[:, 0]) % 6.0) < 0.5  # 前掛けの縫い目
            lv = np.where(wrap, lv - 1, lv)
        if mat == 'wd':
            grain = (np.abs(X[:, 0] * 0.3 + X[:, 2] * 1.0) % 3.0) < 0.45
            lv = np.where(grain, lv - 1, lv)
            lv = np.where(d < 0.25, lv + 1, lv)
            soot = X[:, 1] < 40  # 下は煤ける
            lv = np.where(soot, lv - 1, lv)
        if mat == 'br':
            lv = np.where(d < 0.25, lv + 1, lv)
        if col is None:
            col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import asmith_gen as G
    tiles = []
    F = G.build()
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, (1024, 1024))
        row = [K.render(F, yaw, 12, (360, 420), 3.2, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw in (150, -30)]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (730 * 3, 450), (20, 22, 30, 255))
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/ash_smith_mesh_pal_1204.png'))
