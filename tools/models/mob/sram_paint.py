# -*- coding: utf-8 -*-
"""雷角の大羊のメッシュの絵（12/04 夜）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/sram_paint.py pal [<出力.png>]     # 配色 3 案の一覧
毛: 雷雲の灰、房の下が暗く上が明るい、細かな縮れの点。毛の中を走る稲妻の筋が光る。
角: 巻きに沿った輪の稜（年輪）が明るい、根は黒く先が淡い。顔と脚は黒。光は目と毛の稲妻（1 色）。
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
    1: {'name': '1 雷雲の灰の毛・黒い顔・水色の稲妻',
        'wl': [(118, 120, 128), (158, 160, 166), (194, 196, 200), (226, 226, 228)],  # 12/05: 胴の毛は明るい灰に（雷雲のたてがみと分ける）
        'cd': [(66, 70, 84), (98, 104, 120), (136, 142, 158), (180, 186, 200)],  # 雷雲のたてがみ
        'fc': [(22, 22, 26), (38, 38, 44), (60, 60, 68)],
        'hn': [(40, 36, 32), (92, 84, 70), (150, 140, 118), (204, 196, 172)],
        'hf': [(16, 14, 14), (30, 28, 26)],
        'gl': [(140, 220, 255), (200, 240, 255), (240, 252, 255)]},
    2: {'name': '2 白い毛・灰の顔・黄の稲妻',
        'wl': [(160, 160, 160), (196, 196, 194), (226, 226, 222), (246, 246, 242)],
        'fc': [(70, 70, 74), (100, 100, 104), (130, 130, 134)],
        'hn': [(60, 50, 40), (120, 104, 80), (176, 160, 128), (220, 208, 180)],
        'hf': [(16, 14, 14), (30, 28, 26)],
        'gl': [(255, 220, 80), (255, 240, 160), (255, 252, 226)]},
    3: {'name': '3 藍の毛・黒い顔・紫の稲妻',
        'wl': [(30, 36, 70), (46, 54, 100), (68, 78, 134), (100, 110, 170)],
        'fc': [(18, 18, 24), (32, 32, 42), (52, 52, 66)],
        'hn': [(30, 28, 30), (80, 76, 80), (136, 130, 136), (190, 186, 192)],
        'hf': [(16, 14, 14), (30, 28, 26)],
        'gl': [(200, 140, 255), (226, 190, 255), (248, 236, 255)]},
}


import skinkit as S  # noqa: E402

SK = None
CLOUD = ('mane', 'billow')  # 雲のたてがみ（12/05 の G）。上が明るく腹が暗く、腹の縁を稲妻の筋が走る
# 毛の巻き（1 字 = 1 画素、くり返し）: 小さな「の」の字の縮れ
CURL = ['.##...',
        '#..#..',
        '#.#...',
        '.#....',
        '......',
        '...##.',
        '..#..#',
        '..#.#.',
        '...#..',
        '......']
BOLT_L = [(4.6, 33.0, -3.0), (5.6, 30.4, -1.0), (4.2, 28.6, -1.6), (6.2, 26.0, -1.6), (5.0, 23.6, -1.8), (6.6, 21.4, -3.0)]  # たてがみの背側（角に隠れない）
BOLT_R = [(-x, y + (0.8 if y < 30 else 0.0), z) for x, y, z in BOLT_L]  # 右は少しずらす（鏡の写しにしない）
BOLT_SL = [(10.2, 31.0, -6.0), (11.6, 28.0, -5.0), (10.6, 26.4, -7.0), (12.4, 23.4, -6.4), (11.0, 21.0, -8.0)]  # 12/05: 横から見える脇の稲妻
BOLT_SR = [(-x, y - 0.6, z - 1.0) for x, y, z in BOLT_SL]
BOLT = ['##.....',  # 雲の腹の稲妻: 折れて下る線（7 画素おき）
        '.##....',
        '..##...',
        '.##....',
        '##.....',
        '.##....']
CURLED = ('bib', 'fore_l_wool', 'fore_r_wool', 'hind_l_wool', 'hind_r_wool', 'tail', 'hsock')  # 巻きの模様は胸・腿・尾・首だけ（胴は休ませる）


def _closest_on_tri(x, a, b, c):
    # 三角 abc 上で x にいちばん近い点（重心座標を切り詰める簡単な版）
    ab, ac = b - a, c - a
    nrm = np.cross(ab, ac)
    nn = nrm @ nrm
    if nn < 1e-12:
        return a
    q = x - ((x - a) @ nrm) / nn * nrm
    v2 = q - a
    d00, d01, d11 = ab @ ab, ab @ ac, ac @ ac
    d20, d21 = v2 @ ab, v2 @ ac
    den = d00 * d11 - d01 * d01
    v = (d11 * d20 - d01 * d21) / den
    w = (d00 * d21 - d01 * d20) / den
    v, w = max(v, 0.0), max(w, 0.0)
    if v + w > 1:
        v, w = v / (v + w), w / (v + w)
    return a + v * ab + w * ac


def _snap(line, parts):
    # 折れ線を細かく分け、雲の部品のいちばん近い面へ吸い付ける（描く線が面から浮かないように）
    tris = []
    for p in parts:
        if p.name.startswith(CLOUD):
            for f in p.F:
                for k in range(1, len(f) - 1):
                    tris.append((p.V[f[0]], p.V[f[k]], p.V[f[k + 1]]))
    out = []
    for a, b in zip(line[:-1], line[1:]):
        a, b = np.array(a, float), np.array(b, float)
        for t in np.linspace(0, 1, 8, endpoint=False):
            x = a + (b - a) * t
            out.append(min((_closest_on_tri(x, *tr) for tr in tris), key=lambda y: float((y - x) @ (y - x))))
    return out


def prepare(parts):
    global SK, BOLT_L, BOLT_R, BOLT_SL, BOLT_SR
    SK = S.Skin(parts)
    BOLT_L, BOLT_R = _snap(BOLT_L, parts), _snap(BOLT_R, parts)
    BOLT_SL, BOLT_SR = _snap(BOLT_SL, parts), _snap(BOLT_SR, parts)


def _lv(n, steps, bias=0.0):
    lum = 0.40 + 0.52 * max(0.0, float(np.dot(n, L))) + 0.10 * float(n[1]) + bias
    return int(np.clip(round(lum * (steps - 1)), 0, steps - 1))


def painter_for(pal):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'wl'
        ramp = pal[mat]
        if p.name.startswith(CLOUD) and 'cd' in pal:
            ramp = pal['cd']
        steps = len(ramp)
        glow = np.zeros(k, bool)
        g = np.array(pal['gl'])
        if mat == 'gl':
            col = g[np.where(d < 0.4, 1, 2)]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        if SK is None:  # 一覧（pal）では prepare がないので古い平らな段
            lv = np.full(k, float(_lv(n, steps)))
        else:
            lv = SK.level(p, X, fi, steps)
        u, v = S.tri_uv(X, n)
        cloud = p.name.startswith(CLOUD)
        if mat == 'wl':
            if cloud:  # 雷雲は胴の毛より 1 段半暗い。頂だけ明るい
                lv = lv - 0.8 + np.where(n[1] > 0.45, 1.0, 0.0) - np.where(n[1] < -0.25, 1.0, 0.0)
            elif p.name in CURLED:
                lv = np.where(S.tile(u, v, CURL), lv - 1.0, lv)  # 毛の巻き
            lv = np.where(S.rim(d, 0.25), lv + 0.7, lv)
        elif mat in ('fc', 'hf'):
            lv = np.where(S.rim(d, 0.2), lv + 1.0, lv)  # 黒い顔・蹄の縁の線
        col = np.array(ramp)[S.q(lv, steps)]
        if mat == 'wl' and cloud:  # たてがみの両脇を 1 本ずつ稲妻が下る（手で置いた折れ線。光は 1 系統）
            dd = np.minimum.reduce([S.dist_poly(X, b) for b in (BOLT_L, BOLT_R, BOLT_SL, BOLT_SR)])
            bolt = dd < 0.9
            col[bolt] = g[0]
            col[dd < 0.35] = g[2]
            glow = glow | bolt
        if mat == 'hn':  # 巻きに沿った年輪の稜。根は黒く先へ淡く、陰は面の向きで
            t = np.linalg.norm(X - p.V[0], axis=1)
            ring = (t % 1.6) < 0.5  # 年輪は暗い溝の線、間は面の向きで 2 段
            base = np.where(lv > (steps - 1) * 0.55, 3, 2)
            col = np.array(ramp)[np.where(ring, 1, base)]
            col[t < 1.6] = ramp[0]
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(F, out):
    tiles = []
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, (1024, 1024))
        row = [K.render(F, yaw, pit, (360, 400), 6.0, (0, 18, 0), atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255))
               for yaw, pit in ((-40, 12), (140, 20))]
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
    import sram_gen as G
    if sys.argv[1] == 'pal':
        pal_sheet(G.build(), sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/storm_ram_mesh_pal_1204.png'))
