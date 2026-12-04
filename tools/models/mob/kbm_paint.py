# -*- coding: utf-8 -*-
"""骨の王のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/kbm_paint.py pal [<案>]       # 配色 3 案の一覧 docs/review/mob_rebuild/king_bone_mesh_pal_1204.png
光源は左上・前（全部位で同じ）。面ごとに 5 段の陰（影の側は色相をずらす）。鋭い辺は 1 段暗い線（広い面だけ）。
光る所は目・胸の灯・背骨の継ぎ目の円板だけ（発光マスク）。
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
L = K._unit([-0.45, 0.8, -0.55])

# 段は暗い → 明るい。影の側は赤紫・青へずらす
PALETTES = {
    1: {'name': '1 骨と煤・紅',
        'bn': [(74, 52, 58), (122, 96, 88), (170, 150, 128), (208, 194, 168), (234, 226, 204)],
        'bd': [(40, 30, 38), (66, 50, 56), (96, 78, 76), (126, 108, 98)],
        'cl': [(14, 14, 22), (24, 24, 36), (36, 36, 52), (52, 50, 70), (70, 66, 88)],
        'rd': [(70, 14, 24), (112, 24, 34), (150, 38, 42)],
        'sk': [(12, 6, 12), (30, 14, 22)],
        'gl': [(196, 38, 40), (255, 84, 64), (255, 168, 132)]},
    2: {'name': '2 灰の古骨・墨紅',
        'bn': [(58, 56, 66), (100, 98, 104), (146, 144, 142), (186, 184, 176), (216, 214, 204)],
        'bd': [(34, 32, 40), (56, 54, 62), (84, 82, 88), (110, 108, 112)],
        'cl': [(22, 10, 16), (36, 16, 26), (54, 24, 36), (74, 34, 48), (96, 46, 60)],
        'rd': [(60, 12, 20), (96, 20, 30), (132, 30, 38)],
        'sk': [(10, 6, 10), (26, 12, 18)],
        'gl': [(200, 70, 30), (255, 128, 60), (255, 200, 140)]},
    3: {'name': '3 焼けた黄骨・炭',
        'bn': [(78, 50, 40), (128, 90, 60), (176, 136, 88), (212, 178, 120), (236, 212, 160)],
        'bd': [(44, 30, 28), (72, 50, 42), (104, 74, 56), (134, 100, 72)],
        'cl': [(18, 18, 18), (30, 30, 30), (44, 42, 42), (60, 58, 56), (78, 74, 70)],
        'rd': [(78, 18, 30), (120, 30, 44), (164, 46, 58)],
        'sk': [(14, 8, 8), (34, 16, 14)],
        'gl': [(210, 40, 70), (255, 80, 110), (255, 170, 190)]},
}


LINING = [(30, 10, 18), (46, 14, 26), (64, 18, 32)]


def _lv(n, steps, bias=0.0):
    lum = 0.40 + 0.52 * max(0.0, float(np.dot(n, L))) + 0.10 * float(n[1]) + bias
    return int(np.clip(round(lum * (steps - 1)), 0, steps - 1))


def _dist_poly(X, pts):
    d = np.full(len(X), 1e9)
    for a, b in zip(pts[:-1], pts[1:]):
        a, b = np.asarray(a, float), np.asarray(b, float)
        e = b - a
        t = np.clip(((X - a) @ e) / max(e @ e, 1e-9), 0, 1)
        d = np.minimum(d, np.linalg.norm(X - a - np.outer(t, e), axis=1))
    return d


def painter_for(pal, crack=None):
    """crack: 頭蓋の赤い割れ目の折れ線（無ければ描かない）。"""
    ymin = {}

    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'bn'
        if mat == 'bn' and p.name.startswith('tail_'):
            mat = 'bd'  # 尾は暗い骨にして、明るい骨を胸と頭に集める
        ramp = pal[mat]
        glow = np.zeros(k, bool)
        if mat == 'gl':
            lv = np.where(d < 0.45, 0, 1)
            if p.name == 'core':
                lv = np.zeros(k, int)
            col = np.array(ramp)[lv]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        bias = -0.08 if mat in ('cl', 'bd') else 0.0
        if mat == 'bn' and (p.bone in ('arm_l', 'arm_r', 'fore_l', 'fore_r', 'body') or p.name.startswith('fan')):
            bias = -0.14  # 腕・腰・扇は 1 段暗く。いちばん明るい骨は頭蓋と肋の前に集める
        base = _lv(n, len(ramp), bias)
        lv = np.full(k, base)
        wide = d.max() > 1.1 if np.isfinite(d).any() else False
        if wide:
            lv = np.where(d < 0.5, lv - 1, lv)
        if mat == 'cl':
            if p.name not in ymin:
                ymin[p.name] = p.V[:, 1].min()
            # 縦のひだの線（布の幅方向に 2.2 単位ごと）
            ph = (X[:, 0] * 0.45 + X[:, 2] * 0.12) % 1.0
            lv = np.where(ph < 0.12, lv - 1, lv)
            col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
            if n[2] < -0.35:
                # 裏地（体の側を向く面）は暗い葡萄色。前から見ると肋の後ろに暗い紅の地ができる
                col = np.array(LINING)[np.clip(lv // 2, 0, len(LINING) - 1)]
            # 裾の上の紅の帯
            hb = X[:, 1] - ymin[p.name]
            band = (hb > 1.2) & (hb < 2.0)
            col[band] = pal['rd'][1]
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        if mat in ('bn', 'bd') and p.name == 'sk_cran':
            # 頭頂の縫合線（ジグザグ）
            zz = X[:, 0] - 0.35 * np.sign(np.sin(X[:, 2] * 2.2))
            lv = np.where((np.abs(zz) < 0.22) & (X[:, 1] > 46.0), lv - 2, lv)
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        if crack is not None and p.bone == 'head' and mat == 'bn':
            dc = _dist_poly(X, crack)
            col[dc < 0.28] = pal['rd'][0]
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(F, out, title='A'):
    tiles = []
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, (1024, 1024))
        row = []
        for yaw, pit in ((-28, 8), (152, 8)):
            row.append(K.render(F, yaw, pit, (360, 440), 6.0, (0, 30, 0), atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)))
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (720 * 3 + 20, 470), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 18)
    for i, (nm, row) in enumerate(tiles):
        x = i * 730
        d.text((x + 6, 4), nm, fill=(230, 230, 230), font=font)
        for j, im in enumerate(row):
            sheet.paste(im, (x + j * 360, 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    import kbm_gen as G
    if sys.argv[1] == 'pal':
        v = sys.argv[2] if len(sys.argv) > 2 else 'A'
        pal_sheet(G.build(v), str(ROOT / 'docs/review/mob_rebuild/king_bone_mesh_pal_1204.png'), v)
