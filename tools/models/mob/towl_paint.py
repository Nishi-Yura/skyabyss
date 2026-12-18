# -*- coding: utf-8 -*-
"""雷の大梟のメッシュの絵（12/04 夜）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/towl_paint.py pal [<出力.png>]     # 配色 3 案の一覧
羽: 鱗のように重なる羽の縁（横にずれる段の弧）。胸は明るく縦の矢羽の斑。翼と尾は横縞の帯と稲妻の光る筋。
顔盤: 目を中心にした同心の輪。耳羽の先と目が光る。光は 1 色。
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
    1: {'name': '1 雷雲の灰青・白い顔盤・黄の雷（12/05 skinkit）',
        'fe': [(32, 36, 50), (46, 52, 68), (66, 74, 94), (94, 104, 128), (130, 140, 164)],
        'fc': [(140, 146, 160), (176, 180, 192), (206, 210, 220), (230, 232, 238), (248, 248, 252)],
        'wg': [(24, 28, 40), (36, 40, 54), (54, 60, 78), (80, 88, 110), (110, 120, 144)],
        'wt': [(20, 24, 34), (32, 36, 48), (50, 56, 72), (74, 82, 102), (100, 108, 130)],
        'fd': [(150, 152, 162), (180, 182, 190), (208, 210, 216), (232, 232, 238), (248, 248, 252)],
        'ft': [(28, 32, 44), (42, 46, 60), (64, 70, 88), (92, 100, 122), (120, 128, 150)],
        'bk': [(14, 14, 18), (24, 24, 28), (40, 40, 46), (62, 62, 70), (86, 86, 96)],
        'sk': [(112, 92, 40), (150, 128, 60), (190, 166, 86), (222, 200, 120), (244, 228, 160)],
        'edge': (18, 20, 30), 'chev': (66, 74, 94), 'cloud': (196, 202, 216),
        'gl': [(255, 226, 90), (255, 242, 160), (255, 252, 226)]},
}


def _rgba(col):
    return np.concatenate([col, np.full((len(col), 1), 255)], 1).astype(np.uint8)


def painter_for(pal):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'fe'
        nm = p.name
        ramp = pal[mat]
        glow = np.zeros(k, bool)
        g = np.array(pal['gl'])
        if mat == 'gl':
            col = g[np.where(d < 0.4, 1, 2)]
            return _rgba(col), np.ones(k, bool)
        bias = {'fc': 0.25, 'fd': 0.3, 'sk': 0.15}.get(mat, 0.05)
        lv = SK.level(p, X, fi, len(ramp), bias, 1.0)
        if mat in ('fe', 'wg'):
            # 羽の鱗: 段ごとに横へ半分ずれる弧の縁が 1 段暗い、弧の上は 1 段明るい
            row = np.floor(X[:, 1] / 2.6)
            u = (X[:, 0] + X[:, 2] * 0.5 + (row % 2) * 1.6) % 3.2
            yy = (X[:, 1] % 2.6) + 0.5 * ((u - 1.6) / 1.6) ** 2
            lv = np.where(yy < 0.5, lv - 1.0, np.where(yy < 1.0, lv + 0.6, lv))
        lv = np.where(S.rim(d, 0.3), lv + 0.7, lv)
        col = np.array(ramp)[S.q(lv, len(ramp))]
        if mat in ('fe', 'wg', 'wt', 'ft'):
            col[d < 0.06] = np.array(pal['edge'])
        if mat == 'fc':
            # 白い胸に紺の小さな V の横斑（12/02 の決め）。雲の房は縁だけ雲の灰
            ch = (np.abs(((X[:, 0] + 0.4 * np.abs((X[:, 1] % 3.0) - 1.5)) % 2.8) - 1.4) < 0.3) & ((X[:, 1] % 3.0) < 1.6)
            col[ch] = np.array(pal['chev'])
            if nm.startswith('cloud'):
                col[d < 0.12] = np.array(pal['cloud'])
        if mat in ('wg', 'wt'):
            # 翼と尾: 横縞の帯 + 稲妻の筋（光る）
            band = (X[:, 1] % 4.0) < 0.7
            col[band] = np.array(ramp[0])
            zz = np.abs(((X[:, 1] * 0.45) % 2.0) - 1.0) * 2.4
            bolt = (np.abs(((X[:, 2] + X[:, 0] * 0.3) % 11.0) - (3.0 + zz)) < 0.34) & (np.abs(n[0]) > 0.5)
            col[bolt] = g[0]
            glow = glow | bolt
            if mat == 'wt':
                tipd = np.linalg.norm(X - p.V[np.argmax(np.linalg.norm(p.V - p.V[0], axis=1))], axis=1)
                col[(tipd < 1.6) & ~bolt] = np.array(ramp[4])  # 羽の先は明るい
        if mat == 'fd':
            # 顔盤: 目を中心にした同心の輪（陰は skinkit の段で、輪だけ暗く）
            cx = np.sign(X[:, 0]) * np.abs(p.V[:, 0]).mean()
            r = np.hypot(X[:, 0] - cx, X[:, 1] - p.V[:, 1].mean())
            col[(r % 1.6) < 0.4] = np.array(ramp[max(0, int(np.median(S.q(lv, len(ramp)))) - 2)])
        if mat == 'ft':
            tipd = np.linalg.norm(X - p.V[-1], axis=1)
            tipm = tipd < 3.0
            col[tipm] = g[0]
            glow = glow | tipm
        if mat == 'sk':
            # 黄の鱗の趾: 横の鱗の線
            col[(X[:, 1] % 0.9) < 0.18] = np.array(ramp[0])
        if mat == 'bk' and nm == 'beak':
            col[d > 0.3] = np.array(ramp[2])
        return _rgba(col), glow
    return paint


def pal_sheet(F, out):
    prepare(F)
    tiles = []
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, (1024, 1024))
        row = [K.render(F, yaw, pit, (360, 400), 5.0, (0, 26, 0), atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255))
               for yaw, pit in ((-30, 10), (150, 18))]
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
    import towl_gen as G
    if sys.argv[1] == 'pal':
        pal_sheet(G.build(), sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/thunder_owl_mesh_pal_1204.png'))
