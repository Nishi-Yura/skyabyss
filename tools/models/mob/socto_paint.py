# -*- coding: utf-8 -*-
"""殻の大蛸のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/socto_paint.py pal [<出力.png>]     # 配色 3 案の一覧
殻: 円錐の軸のまわりのジグザグの縞（直角石の模様）、節の締まりは 1 段暗い、口の奥は暗い。
肉: 背は色素の斑、腕の裏は吸盤の列（明るい丸）。光る所は眼の瞳と珊瑚の枝の先だけ（発光マスク）。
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
    1: {'name': '1 灰青の縞の殻・鮭色の肉・青緑の光',
        'sh': [(52, 64, 78), (82, 98, 112), (118, 134, 142), (156, 170, 172), (190, 200, 196)],
        'st': [(30, 34, 50), (46, 52, 70), (64, 72, 92)],
        'br': [(118, 134, 142), (156, 170, 172), (190, 200, 196)],  # 藤壺は殻と同じ段（色数を 32 以内に）
        'cr': [(150, 60, 70), (196, 92, 92), (230, 134, 120)],
        'fl': [(92, 40, 40), (138, 70, 62), (178, 108, 92), (208, 146, 124), (230, 182, 158)],
        'lp': [(120, 58, 70), (164, 92, 100), (204, 136, 136), (232, 180, 170)],
        'bk': [(16, 14, 18), (34, 30, 34), (58, 52, 56)],
        'ey': [(120, 96, 40), (186, 156, 70), (226, 204, 120)],
        'sk': [(10, 8, 12), (22, 16, 22)],
        'gl': [(60, 220, 210), (130, 246, 232), (210, 255, 248)]},
    2: {'name': '2 赤錆の縞の殻・赤紫の肉・金の光',
        'sh': [(86, 60, 44), (128, 92, 64), (170, 128, 90), (204, 164, 120), (228, 196, 154)],
        'st': [(70, 26, 18), (100, 40, 26), (130, 56, 36)],
        'br': [(110, 104, 94), (150, 142, 128), (188, 180, 162)],
        'cr': [(60, 90, 120), (90, 126, 156), (130, 166, 190)],
        'fl': [(60, 22, 42), (92, 38, 64), (126, 60, 88), (160, 88, 112), (190, 122, 140)],
        'lp': [(110, 50, 70), (150, 80, 98), (190, 120, 132), (220, 166, 170)],
        'bk': [(18, 14, 10), (38, 30, 22), (62, 50, 38)],
        'ey': [(90, 110, 60), (140, 166, 90), (190, 210, 140)],
        'sk': [(10, 6, 6), (22, 14, 12)],
        'gl': [(255, 190, 60), (255, 222, 130), (255, 246, 210)]},
    3: {'name': '3 象牙の殻・藍の肉・桃の光',
        'sh': [(110, 102, 90), (152, 142, 124), (194, 184, 162), (222, 214, 192), (240, 234, 216)],
        'st': [(96, 70, 56), (126, 94, 74), (156, 120, 94)],
        'br': [(100, 104, 110), (140, 144, 150), (180, 184, 188)],
        'cr': [(60, 120, 120), (90, 156, 150), (130, 190, 180)],
        'fl': [(20, 28, 52), (32, 46, 78), (50, 68, 104), (74, 94, 132), (104, 124, 160)],
        'lp': [(60, 60, 110), (90, 90, 146), (126, 126, 180), (166, 166, 210)],
        'bk': [(14, 12, 14), (30, 26, 30), (52, 46, 52)],
        'ey': [(120, 110, 60), (180, 166, 90), (220, 210, 140)],
        'sk': [(6, 6, 10), (14, 14, 22)],
        'gl': [(255, 120, 170), (255, 170, 205), (255, 226, 238)]},
}


def _lv(n, steps, bias=0.0):
    lum = 0.40 + 0.52 * max(0.0, float(np.dot(n, L))) + 0.10 * float(n[1]) + bias
    return int(np.clip(round(lum * (steps - 1)), 0, steps - 1))


_AX = {}


def _axis():
    if 'pts' not in _AX:
        import socto_gen as G
        sh = [p for p in G.shell_A({'v': 'A'}) if p.name == 'shell'][0]
        n = 10
        rings = sh.V[:len(sh.V) - 2].reshape(-1, n, 3)
        c = rings.mean(1)
        _AX.update(c=c, k=len(c))
    return _AX


def _shell_marks(X):
    A = _axis()
    c = A['c']
    D = np.linalg.norm(X[:, None, :] - c[None, :, :], axis=2)
    i = np.argmin(D, 1)
    i2 = np.clip(i + 1, 0, A['k'] - 1)
    i1 = np.clip(i - 1, 0, A['k'] - 1)
    T = c[i2] - c[i1]
    T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9
    v = X - c[i]
    up = np.array([0, 1.0, 0])
    B = np.cross(T, up)
    B /= np.linalg.norm(B, axis=1, keepdims=True) + 1e-9
    N = np.cross(B, T)
    ang = np.arctan2((v * B).sum(1), (v * N).sum(1))
    s = (v * T).sum(1) + i * 3.6  # 軸に沿った長さの代わり
    zig = np.abs(((ang * 1.27 + np.abs(((s * 0.16) % 2.0) - 1.0) * 1.1) % 2.0) - 1.0) < 0.26  # ジグザグの縞
    ring = (i % 3 == 2) & (np.abs((v * T).sum(1)) < 0.9)
    return zig, ring, i


def painter_for(pal):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'fl'
        ramp = pal[mat]
        glow = np.zeros(k, bool)
        if mat == 'gl':
            col = np.array(ramp)[np.where(d < 0.4, 1, 2)]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        lv = np.full(k, _lv(n, len(ramp), {'fl': -0.04, 'bk': 0.05}.get(mat, 0.0)))
        wide = d.max() > 1.1 if np.isfinite(d).any() else False
        if wide:
            lv = np.where(d < 0.5, lv - 1, lv)
        col = None
        if p.name == 'shell':
            zig, ring, i = _shell_marks(X)
            lv = np.where(ring, lv - 1, lv)
            col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
            sl = np.clip(lv - 2, 0, 2)
            col[zig & ~ring] = np.array(pal['st'])[sl[zig & ~ring]]
        if p.name == 'lip':
            inner = n[2] > 0.3
            lv = np.where(inner, 0, lv)
        if mat == 'fl':
            if p.name.startswith('a'):  # 腕: 裏は吸盤、表は斑
                under = n[1] < -0.25
                suck = under & ((((X[:, 0] * 0.7 + X[:, 2]) % 3.0) < 1.3))
                lv = np.where(under, lv + 1, lv)
                dist = np.linalg.norm(X - p.V[0], axis=1)
                band = (~under) & ((dist % 4.4) < 1.1)  # 表は暗い縞（色素の帯）で腕の長さとうねりが読める
                lv = np.where(band, lv - 2, lv)
                col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
                col[suck] = pal['lp'][3]
                ring_ = under & ~suck & ((((X[:, 0] * 0.7 + X[:, 2]) % 3.0) < 1.8))
                col[ring_] = pal['lp'][1]
            else:
                spot = (np.sin(X[:, 0] * 1.3 + X[:, 1] * 0.4) + np.sin(X[:, 2] * 1.1 + X[:, 1] * 0.7)) > 1.25  # 色素の斑
                lv = np.where(spot & (n[1] > -0.2), lv - 1, lv)
        if col is None:
            col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        if mat == 'br':  # 藤壺の口は暗い
            tipv = p.V[-1]
            hole = np.linalg.norm(X - tipv, axis=1) < 0.7
            col[hole] = pal['sk'][0]
        if mat == 'cr':  # 珊瑚の枝の先が光る
            tipv = p.V[-1]
            hot = np.linalg.norm(X - tipv, axis=1) < 2.4
            col[hot] = pal['gl'][0]
            glow = hot
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(F, out):
    tiles = []
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, (1024, 1024))
        row = [K.render(F, yaw, pit, (360, 360), 6.0, (0, 16, 0), atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255))
               for yaw, pit in ((-35, 15), (140, 20))]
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
    import socto_gen as G
    if sys.argv[1] == 'pal':
        pal_sheet(G.build(), sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/shell_octopus_mesh_pal_1204.png'))
