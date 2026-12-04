# -*- coding: utf-8 -*-
"""灰の打ち手のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/astrk_paint.py pal [<出力.png>]     # 配色 3 案の一覧（形 0・形 2）
体は焼けた灰の布で縦の織り目、前掛けと頭巾は焦げた革（縫い目）、鉄は青みの黒（角が明るい）、青銅の箍、柄は煤けた木。
光る所は大槌の打ち面（前と後ろ）だけで、打ち面の縁から熱の継ぎ目が走る。形 1 は全体が一段暗く、胴に光る割れ目。
形 2 は割れ目が増え、浮いた部品の切り口が光る。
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
PICK = 1

PALETTES = {
    1: {'name': '1 焼けた灰の布・焦げ革・青黒い鉄・橙の熱',
        'cf': [(70, 64, 62), (98, 90, 86), (126, 116, 110), (154, 144, 136)],
        'le': [(54, 34, 24), (78, 50, 34), (104, 70, 48), (132, 92, 64)],
        'ir': [(34, 40, 52), (52, 60, 76), (76, 86, 104), (108, 118, 138)],
        'br': [(110, 70, 34), (150, 100, 50), (190, 138, 72), (224, 178, 104)],
        'wd': [(48, 36, 28), (70, 54, 40), (94, 74, 56), (120, 96, 72)],
        'dk': [(8, 6, 6), (20, 16, 14)],
        'gl': [(255, 110, 30), (255, 176, 70), (255, 230, 150)]},
    2: {'name': '2 煤の黒布・赤茶の革・灰の鉄・赤い熱',
        'cf': [(36, 34, 34), (54, 50, 50), (76, 70, 68), (100, 94, 90)],
        'le': [(90, 40, 28), (120, 58, 38), (150, 80, 52), (180, 106, 70)],
        'ir': [(70, 70, 74), (96, 96, 100), (124, 124, 128), (156, 156, 160)],
        'br': [(120, 56, 34), (164, 84, 52), (204, 118, 76), (232, 156, 108)],
        'wd': [(48, 36, 28), (70, 54, 40), (94, 74, 56), (120, 96, 72)],
        'dk': [(8, 6, 6), (20, 16, 14)],
        'gl': [(240, 50, 30), (255, 110, 70), (255, 190, 150)]},
    3: {'name': '3 白い灰の布・黒革・黒鉄・青い熱',
        'cf': [(130, 126, 120), (164, 160, 152), (194, 190, 182), (220, 216, 208)],
        'le': [(30, 26, 24), (46, 40, 36), (64, 56, 50), (86, 76, 68)],
        'ir': [(24, 26, 30), (40, 42, 48), (60, 62, 70), (86, 88, 98)],
        'br': [(140, 104, 30), (186, 146, 50), (222, 186, 80), (246, 220, 130)],
        'wd': [(48, 36, 28), (70, 54, 40), (94, 74, 56), (120, 96, 72)],
        'dk': [(6, 6, 10), (16, 16, 22)],
        'gl': [(70, 150, 255), (140, 200, 255), (215, 238, 255)]},
}


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        import astrk_gen as G
        st = G.STAGE if stage is None else stage
        k = len(X)
        mat = p.mat if p.mat in pal else 'cf'
        ramp = pal[mat]
        g = np.array(pal['gl'])
        glow = np.zeros(k, bool)
        nm = p.name
        if mat == 'dk':
            col = np.array(ramp)[np.where(d < 0.3, 1, 0)]
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        lv = SK.level(p, X, fi, len(ramp), bias=0.1 - 0.15 * (1 if st >= 1 else 0), ao_w=1.4)
        lv = np.where(S.rim(d, 0.2), lv + 0.6, lv)
        hot = np.zeros(k, bool)
        if mat == 'cf':
            weave = (np.abs(X[:, 0]) % 1.6) < 0.3  # 縦の織り目
            lv = np.where(weave & (abs(n[1]) < 0.6), lv - 1, lv)
            if st >= 1 and nm in ('torso', 'hump', 'arm_r_up', 'arm_l_up', 'arm_l_lo'):
                u = X[:, 1] * 0.8 + X[:, 0] * 0.6 - X[:, 2] * 0.3
                per = 3.4 if st == 1 else 2.2
                hot = hot | ((np.abs((u % per) - per / 2) < 0.14) & (d > 0.3))  # 光る割れ目
        if mat == 'le':
            seam = (np.abs(X[:, 0]) % 3.0) < 0.3 if nm == 'apron' else (X[:, 1] % 2.2) < 0.3
            lv = np.where(seam, lv - 1, lv)
        if mat in ('ir', 'br'):
            lv = np.where(d < 0.25, lv + 1, lv)
        if mat == 'wd':
            lv = np.where((X[:, 1] % 1.8) < 0.3, lv - 1, lv)
        if nm in ('head_lo', 'head_top'):
            face = abs(n[2]) > 0.8 and nm == 'head_lo'  # 打ち面（前と後ろ）。上の張り出し板は光らせない
            if face:
                hot = hot | (d > 1.0)  # 内側だけ光り、縁は鉄のまま
            else:
                ez = np.minimum(np.abs(X[:, 2] - p.V[:, 2].min()), np.abs(X[:, 2] - p.V[:, 2].max()))
                seam = (ez < 1.4) & ((np.abs(X[:, 1] * 1.3 + X[:, 2] * 0.7) % 2.0) < 0.3)  # 縁から走る熱の継ぎ目
                hot = hot | seam
        if nm == 'hatch' and n[2] > 0.4:  # 焚き口の格子: 横の隙間から熾
            hot = hot | ((np.abs(((X[:, 1] - 20.6) % 1.0) - 0.5) < 0.2) & (np.abs(X[:, 0] - 0.8) < 1.8) & (np.abs(X[:, 1] - 20.6) < 1.7))
        if nm == 'chim_cap' and n[1] > 0.6:  # 煙突の口の奥が赤い
            hot = hot | (d > 0.3)
        if nm in ('chimney', 'chim_cap'):
            lv = np.where((X[:, 1] % 2.6) < 0.35, lv - 1, lv)  # 継ぎ目の帯
        if st >= 2 and nm in ('visor', 'pauld_top', 'horn', 'chain1'):
            hot = hot | (d < 0.2)  # 浮いた部品の縁
        col = np.array(ramp)[S.q(lv, len(ramp))]
        col[hot] = g[np.where(d[hot] > 0.8, 1, 0)] if hot.any() else col[hot]
        glow = glow | hot
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import astrk_gen as G
    tiles = []
    for key, pal in [(PICK, PALETTES[PICK])]:
        row = []
        for st in (0, 2):
            F = G.build(None, st)
            prepare(F)
            atlas, glow, uvs = K.bake(F, painter_for(pal, st), 4.0, (1024, 1024))
            row.append(K.render(F, 150, 15, (360, 420), 10.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)))
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (730 * 3, 450), (20, 22, 30, 255))
    dr = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 18)
    for i, (nm, row) in enumerate(tiles):
        dr.text((i * 730 + 6, 4), nm + '（形 0・形 2）', fill=(230, 230, 230), font=font)
        for j, im in enumerate(row):
            sheet.paste(im, (i * 730 + j * 360, 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    if sys.argv[1] == 'pal':
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/ash_striker_mesh_pal_1204.png'))
