# -*- coding: utf-8 -*-
"""牛頭の鍛冶番のメッシュの絵（12/04 夜）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/oxs_paint.py pal [<出力.png>]     # 配色 3 案の一覧
毛: 煤けた黒茶、毛並みの短い筋、背の瘤に焦げた禿げ。革: 焼け焦げの縁。角: 象牙色、先ほど黒い。
焼けた鉄（盾・火ばさみの先）: 縁が黒く、中ほど赤から橙に光る。光は熾の橙 1 色（眼・焼けた鉄・鞴の口）。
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
    1: {'name': '1 煤の黒茶・象牙の角・熾の橙（12/05 skinkit）',
        'hd': [(34, 22, 18), (50, 34, 28), (78, 54, 42), (110, 78, 58), (146, 108, 80)],
        'le': [(36, 22, 14), (56, 34, 22), (86, 54, 34), (116, 76, 48), (146, 100, 66)],
        'wd': [(40, 28, 18), (60, 42, 28), (90, 64, 42), (120, 90, 60), (150, 116, 80)],
        'ir': [(18, 18, 22), (30, 30, 34), (52, 52, 58), (84, 84, 92), (120, 120, 130)],
        'hn': [(70, 60, 48), (140, 126, 102), (178, 164, 136), (214, 200, 172), (240, 232, 212)],
        'sk': [(10, 8, 8), (14, 10, 10), (24, 18, 16), (34, 26, 24), (48, 38, 34)],
        'hf': [(18, 14, 12), (28, 22, 20), (48, 38, 34), (72, 60, 52), (96, 82, 72)],
        'hot': [(60, 16, 10), (140, 34, 16), (210, 80, 24)],
        'soot': (24, 18, 16), 'stitch': (150, 118, 80), 'rust': (110, 56, 30),
        'gl': [(255, 120, 30), (255, 180, 70), (255, 230, 150)]},
}


def _rgba(col):
    return np.concatenate([col, np.full((len(col), 1), 255)], 1).astype(np.uint8)


def painter_for(pal):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'hd'
        nm = p.name
        ramp = pal[mat]
        glow = np.zeros(k, bool)
        g = np.array(pal['gl'])
        if mat == 'gl':
            col = g[np.where(d < 0.4, 1, 2)]
            return _rgba(col), np.ones(k, bool)
        fin = np.isfinite(d)
        dm = d[fin].max() if fin.any() else 0.0
        if mat == 'hot':
            lv0 = SK.level(p, X, fi, 3, 0.0, 1.0)
            col = np.array(ramp)[S.q(lv0, 3)]
            if dm > 0.8:
                col[d < dm * 0.25] = pal['ir'][1]
                core = fin & (d > dm * 0.5)
                col[core] = g[0]
                glow = glow | core
            else:
                col[:] = g[0]
                glow[:] = True
            return _rgba(col), glow
        lv = SK.level(p, X, fi, len(ramp), 0.15 if mat == 'hn' else 0.0, 1.0)
        if mat == 'hd':
            # 毛の房: 斜めにずれる短い筋が 1 段暗い、房の上は 1 段明るい
            u = (X[:, 1] * 0.7 + X[:, 0] * 0.3) % 2.0
            fur = (u < 0.4) & (((X[:, 2] * 0.9 - X[:, 0] * 0.4) % 2.8) < 1.1)
            lv = np.where(fur, lv - 1.0, np.where((u > 0.4) & (u < 0.7), lv + 0.5, lv))
        if mat == 'hn':
            tipd = np.linalg.norm(X - p.V[-1], axis=1)
            lv = np.where(tipd < 2.6, 0, np.maximum(lv, 1.5))
        lv = np.where(S.rim(d, 0.3), lv + 0.7, lv)
        col = np.array(ramp)[S.q(lv, len(ramp))]
        if mat == 'le':
            if dm > 0.6:
                col[d < 0.4] = np.array(pal['soot'])  # 焼け焦げの縁
            col[(np.abs((X[:, 1] % 1.4) - 0.7) < 0.1) & (d > 0.5) & (d < 0.75)] = np.array(pal['stitch'])  # 縫い目
        if mat == 'ir':
            col[d < 0.08] = np.array(ramp[4])
            h = np.floor(X * 1.3).astype(int)
            hh = (h[:, 0] * 73856093 ^ h[:, 1] * 19349663 ^ h[:, 2] * 83492791) % 11
            col[(hh == 0) & (d > 0.2)] = np.array(pal['rust'])  # 錆の点
        if mat == 'wd':
            col[(np.abs(((X[:, 0] + X[:, 2]) * 0.0 + X[:, 1] * 2.2) % 1.6 - 0.8) < 0.1)] = np.array(ramp[0])  # 木目
        if mat == 'hn':
            col[(np.abs((np.linalg.norm(X - p.V[0], axis=1) % 1.5) - 0.75) < 0.1) & (d > 0.2)] = np.array(ramp[1])  # 角の年輪
        return _rgba(col), glow
    return paint


def pal_sheet(F, out):
    prepare(F)
    tiles = []
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, (1024, 1024))
        row = [K.render(F, yaw, pit, (360, 400), 5.0, (0, 24, -2), atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255))
               for yaw, pit in ((-35, 10), (140, 18))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (730, 430), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 18)
    for i, (nm, row) in enumerate(tiles):
        d.text((i * 730 + 6, 4), nm, fill=(230, 230, 230), font=font)
        for j, im in enumerate(row):
            sheet.paste(im, (i * 730 + j * 360, 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    import oxs_gen as G
    if sys.argv[1] == 'pal':
        pal_sheet(G.build(), sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/ox_smith_mesh_pal_1204.png'))
