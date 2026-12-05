# -*- coding: utf-8 -*-
"""大海月の巫女のメッシュの絵（12/04 夜）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/jprie_paint.py pal [<出力.png>]     # 配色 3 案の一覧
傘: 薄紫、放射の水管が明るく、縁の帯が暗い。触手: 紫、刺胞の帯が明るい。繭: 白い薄布の縦のひだ。光は紫 1 色（馬蹄・縁の点・繭の核）。
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
L = K._unit([-0.45, 0.8, -0.55])
PICK = 1

PALETTES = {
    1: {'name': '1 薄紫の傘・紫の触手・白い繭・紫の光（今の色）',
        'je': [(84, 78, 150), (116, 108, 192), (156, 144, 224), (204, 190, 246)],
        'je2': [(60, 56, 110), (80, 76, 136)],
        'tn': [(70, 36, 90), (104, 56, 128), (140, 84, 164), (178, 124, 200)],
        'vl': [(150, 156, 150), (196, 202, 196), (226, 230, 224), (244, 246, 242)],
        'au': [(110, 84, 34), (166, 130, 56), (214, 178, 90)],
        'gl': [(200, 120, 255), (226, 176, 255), (246, 228, 255)]},
    2: {'name': '2 水色の傘・青の触手・金の光',
        'je': [(80, 130, 160), (110, 166, 196), (150, 200, 224), (196, 230, 244)],
        'je2': [(40, 80, 110), (60, 104, 136)],
        'tn': [(30, 60, 110), (46, 86, 150), (70, 120, 190), (110, 160, 220)],
        'vl': [(150, 156, 150), (196, 202, 196), (226, 230, 224), (244, 246, 242)],
        'au': [(110, 84, 34), (166, 130, 56), (214, 178, 90)],
        'gl': [(255, 210, 110), (255, 232, 170), (255, 248, 226)]},
    3: {'name': '3 桃色の傘・赤い触手・白い光',
        'je': [(150, 96, 120), (186, 126, 150), (214, 160, 180), (236, 200, 214)],
        'je2': [(110, 56, 80), (136, 76, 100)],
        'tn': [(110, 30, 40), (150, 46, 56), (190, 70, 80), (220, 110, 116)],
        'vl': [(150, 156, 150), (196, 202, 196), (226, 230, 224), (244, 246, 242)],
        'au': [(110, 84, 34), (166, 130, 56), (214, 178, 90)],
        'gl': [(240, 240, 255), (248, 248, 255), (255, 255, 255)]},
}


def _lv(n, steps, bias=0.0):
    lum = 0.40 + 0.52 * max(0.0, float(np.dot(n, L))) + 0.10 * float(n[1]) + bias
    return int(np.clip(round(lum * (steps - 1)), 0, steps - 1))


def painter_for(pal):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'je'
        ramp = pal[mat]
        glow = np.zeros(k, bool)
        g = np.array(pal['gl'])
        if mat == 'gl':
            col = g[np.where(d < 0.4, 1, 2)]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        lv = np.full(k, _lv(n, len(ramp)))
        fin = np.isfinite(d)
        dm = d[fin].max() if fin.any() else 0.0
        if mat == 'je':
            canal = (np.abs(((np.arctan2(X[:, 0], -X[:, 2]) / (2 * np.pi) * 16) % 1.0) - 0.5) > 0.42)  # 放射の水管
            band = (X[:, 1] < 44.5) & (X[:, 1] > 42.6)  # 縁の帯
            lv = np.where(band, lv - 1, lv)
            col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
            col[canal] = g[0]  # 水管が光る（夜に傘の放射の筋が浮く）
            glow = glow | canal
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        if mat == 'tn':
            seg = (np.linalg.norm(X - p.V[0], axis=1) % 3.0) < 0.7  # 刺胞の帯
            lv = np.where(seg, lv + 1, lv)
            dd = np.linalg.norm(X - p.V[0], axis=1)
            spark = ((dd % 9.0) < 0.8) & (dd > 4.0)  # 3 つおきの刺胞の帯が光る
            col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
            col[spark] = g[0]
            glow = glow | spark
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        if mat == 'vl':
            fold = np.abs(((np.arctan2(X[:, 0], -X[:, 2]) * 5.0) % 2.0) - 1.0) < 0.18  # 薄布の縦のひだ
            lv = np.where(fold, lv - 1, lv)
            if p.name == 'cocoon':  # 12/05: 眼のまわりの繭を紫に沈める（昼でも縦の眼が読める）
                sock = (np.abs(X[:, 0]) < 3.6) & (X[:, 2] < -3.0) & (X[:, 1] > 20.5) & (X[:, 1] < 37.5)
                col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
                col[sock] = pal['tn'][0]
                return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(F, out):
    tiles = []
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, (1024, 1024))
        row = [K.render(F, yaw, pit, (360, 400), 5.0, (0, 30, 0), atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255))
               for yaw, pit in ((-35, 10), (140, 18))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (730 * 3, 430), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 18)
    for i, (nm, row) in enumerate(tiles):
        d.text((i * 730 + 6, 4), nm, fill=(230, 230, 230), font=font)
        for j, im in enumerate(row):
            sheet.paste(im, (i * 730 + j * 360, 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    import jprie_gen as G
    if sys.argv[1] == 'pal':
        pal_sheet(G.build(), sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/jelly_priestess_mesh_pal_1204.png'))
