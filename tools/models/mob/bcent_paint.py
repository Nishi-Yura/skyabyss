# -*- coding: utf-8 -*-
"""骨殻の大百足のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/bcent_paint.py pal [<出力.png>]     # 配色 3 案の一覧
骨の板: 5 段、節の前後の端は 1 段暗い、板を横切る成長の線。背の正中線に割れ目が走って光る（板ごとに切れる点線）。
肉: 暗い節の芯に横の皺。唇: 色の違う肉。光る所は背の割れ目と口の奥だけ（発光マスク）。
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
    1: {'name': '1 古い鯨骨・煤の肉・紫の光',
        'bn': [(84, 74, 80), (136, 124, 116), (184, 172, 152), (216, 204, 180), (236, 228, 206)],
        'fl': [(26, 18, 22), (44, 30, 34), (66, 46, 48), (90, 64, 62)],
        'lp': [(70, 54, 60), (104, 82, 84), (140, 112, 110), (172, 142, 134)],
        'sk': [(8, 4, 8), (20, 10, 18)],
        'gl': [(170, 100, 255), (210, 160, 255), (240, 220, 255)]},
    2: {'name': '2 黄ばんだ骨・錆の肉・橙の光',
        'bn': [(92, 78, 56), (146, 126, 90), (194, 174, 128), (222, 204, 160), (240, 228, 190)],
        'fl': [(48, 20, 12), (76, 34, 20), (106, 52, 30), (138, 74, 44)],
        'lp': [(110, 40, 30), (150, 64, 44), (186, 94, 64), (214, 128, 90)],
        'sk': [(10, 4, 2), (24, 10, 6)],
        'gl': [(255, 140, 40), (255, 190, 90), (255, 236, 180)]},
    3: {'name': '3 灰白の骨・青黒の肉・青緑の光',
        'bn': [(78, 84, 92), (130, 136, 140), (178, 182, 180), (210, 212, 206), (234, 234, 228)],
        'fl': [(14, 20, 28), (24, 34, 46), (38, 52, 66), (56, 74, 90)],
        'lp': [(40, 60, 76), (60, 88, 106), (86, 118, 136), (116, 150, 166)],
        'sk': [(4, 6, 8), (10, 16, 20)],
        'gl': [(60, 230, 200), (130, 250, 225), (210, 255, 245)]},
}


def _lv(n, steps, bias=0.0):
    lum = 0.40 + 0.52 * max(0.0, float(np.dot(n, L))) + 0.10 * float(n[1]) + bias
    return int(np.clip(round(lum * (steps - 1)), 0, steps - 1))


def painter_for(pal):
    import bcent_gen as G

    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'bn'
        ramp = pal[mat]
        glow = np.zeros(k, bool)
        if mat == 'gl':
            col = np.array(ramp)[np.where(d < 0.4, 1, 2)]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        lv = np.full(k, _lv(n, len(ramp), -0.03 if mat == 'fl' else 0.0))
        wide = d.max() > 1.1 if np.isfinite(d).any() else False
        if wide:
            lv = np.where(d < 0.5, lv - 1, lv)
        seg = p.bone in G.FRONT or p.bone in G.REAR or p.bone == 'body'
        t = side = None
        if seg:
            a, e = G.seg_span(p.bone)
            T = K._unit(e - a)
            Ln = np.linalg.norm(e - a)
            t = (X - a) @ T / Ln
            B = K._unit(np.cross(T, np.array([0, 1.0, 0])))
            side = (X - a) @ B
        if mat == 'bn' and seg and p.name.endswith('_plate'):
            lv = np.where((t < 0.0) | (t > 1.05), lv - 1, lv)  # 板の端
            lv = np.where((np.abs((t * 3.0) % 1.0 - 0.5) < 0.05) & (np.abs(side) > 2.0), lv - 1, lv)  # 成長の線
        if p.name.endswith('_belly'):
            lv = np.where(((t * 2.0) % 1.0) < 0.12, lv - 1, lv + 1)  # 腹は下向きでゲームの光で暗く沈むので 1 段明るく、継ぎ目だけ暗く
        if mat == 'fl' and seg:
            lv = np.where(((t * 6.0) % 1.0) < 0.2, lv - 1, lv)  # 皺
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        if mat == 'bn' and seg and p.name.endswith('_plate'):
            crack = (np.abs(side + 0.35 * np.sin(t * 9.0)) < 0.85) & (n[1] > 0.5) & (t > 0.12) & (t < 0.9)
            col[crack] = pal['gl'][0]
            glow = crack
        if p.name in ('ant0', 'ant1', 'cerc0', 'cerc1'):  # 触角と尾の鬚は節の縞（暗い帯）
            r0 = p.V[0]
            dist = np.linalg.norm(X - r0, axis=1)
            col[(dist % 3.2) < 0.7] = pal['fl'][1]
        if mat == 'bn' and seg and p.name.endswith('_plate'):  # 板の後ろの縁は暗い帯（節の律動）
            col[(t > 0.9) & (n[1] > -0.2)] = pal['fl'][2]
        if p.name.endswith('_spine') or p.name.startswith('crest') or p.name.endswith('_barb') or (p.bone.startswith('leg') and p.name.endswith('_l')):  # 棘の先は煤けて暗い
            r0 = p.V[0]
            tipp = p.V[-1]
            tt = (X - r0) @ (tipp - r0) / max(1e-6, float((tipp - r0) @ (tipp - r0)))
            col[tt > 0.62] = pal['fl'][1]
        if p.name == 'maw':
            col[:] = pal['sk'][0]
            inner = d > 0.9
            col[inner] = pal['gl'][0]
            glow = inner
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(F, out):
    tiles = []
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, (1024, 1024))
        row = [K.render(F, yaw, pit, (360, 360), 3.0, (2, 18, 14), atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255))
               for yaw, pit in ((-40, 18), (130, 22))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (730 * 3, 390), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 18)
    for i, (nm, row) in enumerate(tiles):
        d.text((i * 730 + 6, 4), nm, fill=(230, 230, 230), font=font)
        for j, im in enumerate(row):
            sheet.paste(im, (i * 730 + j * 360, 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    import bcent_gen as G
    if sys.argv[1] == 'pal':
        pal_sheet(G.build(), sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/bone_centipede_mesh_pal_1204.png'))
