# -*- coding: utf-8 -*-
"""影の王のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/kshm_paint.py pal [<出力.png>]     # 配色 3 案の一覧
光源は左上・前（全部位で同じ）。影は 5 段（真っ黒にしない。影の側を紫へ）。鋭い辺は 1 段暗い線（広い面だけ）。
影の肌は縦に流れる筋（煙の垂れ）。脚の先と節は紅。腹の背に紅の砂時計（光る）。面は骨の白で、縦の紅の筋。
光る所は目・胸の裂け目・腹の砂時計・脚の先だけ（発光マスク）。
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

PALETTES = {
    1: {'name': '1 黒影・紅・骨白',
        'sh': [(14, 12, 24), (26, 22, 40), (42, 36, 60), (62, 54, 84), (86, 76, 108)],
        'sh2': [(10, 8, 16), (20, 16, 30), (32, 26, 46), (48, 40, 64)],
        'cr': [(80, 10, 24), (140, 20, 36), (196, 40, 52), (232, 82, 84)],
        'ms': [(132, 120, 116), (180, 170, 160), (220, 212, 200), (244, 238, 226)],
        'gy': [(52, 52, 62), (84, 84, 96), (120, 120, 132), (160, 160, 170)],
        'sk': [(6, 4, 8), (16, 10, 16)],
        'gl': [(220, 30, 50), (255, 90, 90), (255, 190, 180)]},
    2: {'name': '2 藍の影・朱・灰白',
        'sh': [(10, 16, 30), (20, 30, 50), (34, 48, 74), (52, 70, 100), (76, 96, 126)],
        'sh2': [(8, 12, 22), (16, 24, 38), (26, 38, 56), (40, 54, 76)],
        'cr': [(110, 34, 10), (170, 60, 20), (220, 100, 40), (250, 150, 80)],
        'ms': [(120, 124, 128), (166, 170, 172), (206, 210, 210), (234, 236, 234)],
        'gy': [(46, 54, 64), (76, 86, 98), (110, 120, 132), (150, 160, 170)],
        'sk': [(4, 6, 10), (12, 16, 24)],
        'gl': [(255, 110, 40), (255, 170, 90), (255, 230, 190)]},
    3: {'name': '3 紫黒・血紅・象牙',
        'sh': [(20, 10, 26), (36, 18, 44), (56, 30, 66), (80, 46, 92), (106, 66, 118)],
        'sh2': [(14, 6, 18), (26, 12, 32), (40, 20, 48), (58, 32, 66)],
        'cr': [(90, 6, 16), (150, 14, 30), (200, 34, 44), (236, 80, 80)],
        'ms': [(140, 124, 100), (188, 172, 140), (226, 212, 178), (246, 238, 212)],
        'gy': [(60, 50, 60), (92, 80, 92), (128, 116, 126), (166, 156, 162)],
        'sk': [(6, 2, 8), (18, 8, 18)],
        'gl': [(230, 20, 60), (255, 80, 110), (255, 180, 190)]},
}


def _lv(n, steps, bias=0.0):
    lum = 0.40 + 0.52 * max(0.0, float(np.dot(n, L))) + 0.10 * float(n[1]) + bias
    return int(np.clip(round(lum * (steps - 1)), 0, steps - 1))


def painter_for(pal):
    ext = {}

    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'sh'
        ramp = pal[mat]
        glow = np.zeros(k, bool)
        if mat == 'gl':
            lv = np.where(d < 0.45, 1, 2) if p.name in ('eyeL', 'eyeR') else np.where(d < 0.45, 0, 1)
            col = np.array(ramp)[lv]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        bias = -0.05 if mat == 'sh2' else 0.0
        lv = np.full(k, _lv(n, len(ramp), bias))
        wide = d.max() > 1.1 if np.isfinite(d).any() else False
        if wide:
            lv = np.where(d < 0.5, lv - 1, lv)
        if mat == 'sh' and p.name in ('torso', 'abd', 'robe_f0', 'robe_b0', 'hood'):
            # 煙の垂れ: 縦の細い筋（x と z で位相をずらす）
            ph = (X[:, 0] * 0.55 + X[:, 2] * 0.31 + 0.13 * X[:, 1]) % 1.0
            lv = np.where(ph < 0.12, lv - 1, lv)
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        if p.name.startswith('tr'):
            # 脚: 先の 22% は紅、節（中ほど）に紅の輪
            if p.name not in ext:
                ext[p.name] = (p.V[0], np.linalg.norm(p.V - p.V[0], axis=1).max())
            piv, rm = ext[p.name]
            r = np.linalg.norm(X - piv, axis=1) / rm
            col[r > 0.78] = pal['cr'][1]
            col[r > 0.9] = pal['cr'][2]
            col[(r > 0.44) & (r < 0.5)] = pal['cr'][0]
            tipg = r > 0.93  # 先の燠（夜も脚の輪郭が読める）
            col[tipg] = pal['gl'][0]
            glow |= tipg
        if p.name == 'abd':
            # 腹の背の砂時計（光る）: 上の面の中央、z に沿う 2 つの三角
            c = p.V.mean(0)
            zz = (X[:, 2] - c[2]) / 8.0
            hg = (np.abs(X[:, 0] - c[0]) < 0.6 + 3.0 * np.abs(zz)) & (np.abs(zz) < 0.8) & (X[:, 1] > c[1] + 2.0)
            col[hg] = pal['gl'][0]
            glow |= hg
        if p.name == 'hood' and n[2] < -0.3:
            col = np.array(pal['sh2'])[np.clip(lv - 1, 0, 3)]  # 頭巾の内側は暗く（面を浮かせる）
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(F, out):
    tiles = []
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, (1024, 1024))
        row = [K.render(F, yaw, pit, (360, 440), 4.5, (0, 30, 0), atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255))
               for yaw, pit in ((-28, 10), (152, 18))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (730 * 3, 470), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 18)
    for i, (nm, row) in enumerate(tiles):
        d.text((i * 730 + 6, 4), nm, fill=(230, 230, 230), font=font)
        for j, im in enumerate(row):
            sheet.paste(im, (i * 730 + j * 360, 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    import kshm_gen as G
    if sys.argv[1] == 'pal':
        pal_sheet(G.build('C'), sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/king_shadow_mesh_pal_1204.png'))
