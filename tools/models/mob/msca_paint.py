# -*- coding: utf-8 -*-
"""月秤のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/msca_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め前・斜め後ろ）
石は暗い藤灰で、大きな板の継ぎ目（明るい縁の線）が 6.4 ごとに横に走り、胴だけ縦の継ぎ目が段ごとにずれる。胸と背に三日月の刻み（月の岩の色）。
月の岩と仮面は骨の白で、暗い割れ線。青銅は緑青の斑と明るい縁。鎖は黒い鉄で輪の刻み。皿は灰の岩で縁が月の岩。
拳の前に指の溝。光る所は背の月の結晶だけ（淡い青白、芯が白）。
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
ATLAS = (1024, 1024)

PALETTES = {
    1: dict(name='1 藤灰の石・骨の白の岩・古い青銅・青白い結晶',
            st=[(52, 46, 66), (70, 62, 86), (90, 82, 108), (112, 104, 132)], seam=(130, 122, 150),
            s2=[(36, 32, 48), (50, 44, 64), (64, 58, 80), (80, 74, 98)],
            mr=[(170, 164, 150), (198, 192, 178), (222, 218, 204), (240, 238, 228)], crk=(120, 114, 104),
            mk=[(186, 180, 166), (212, 206, 192), (232, 228, 216), (246, 244, 236)],
            br=[(92, 70, 40), (124, 96, 56), (156, 124, 74), (186, 154, 96)], pat=(80, 140, 120),
            ch=[(24, 24, 28), (38, 38, 44), (54, 54, 62), (72, 72, 82)],
            pr=[(84, 84, 90), (106, 106, 112), (130, 130, 136), (152, 152, 158)],
            cr=[(170, 210, 255), (240, 248, 255)]),
    2: dict(name='2 青黒の石・白い岩・銀・金の結晶',
            st=[(28, 34, 48), (40, 48, 66), (54, 64, 86), (70, 82, 108)], seam=(96, 108, 136),
            s2=[(20, 24, 34), (28, 34, 46), (38, 44, 60), (50, 58, 76)],
            mr=[(190, 190, 186), (214, 214, 210), (234, 234, 230), (248, 248, 246)], crk=(130, 130, 126),
            mk=[(200, 196, 186), (222, 218, 208), (238, 236, 228), (250, 248, 244)],
            br=[(110, 116, 130), (146, 152, 166), (180, 186, 200), (214, 220, 232)], pat=(90, 96, 110),
            ch=[(20, 20, 24), (32, 32, 38), (46, 46, 54), (62, 62, 72)],
            pr=[(70, 76, 88), (92, 98, 110), (116, 122, 134), (140, 146, 158)],
            cr=[(255, 220, 130), (255, 248, 222)]),
    3: dict(name='3 砂の石・黒い仮面・青銅・桃の結晶',
            st=[(96, 84, 70), (122, 108, 90), (148, 134, 112), (172, 158, 134)], seam=(190, 176, 150),
            s2=[(70, 60, 50), (90, 78, 66), (110, 98, 82), (132, 118, 100)],
            mr=[(200, 196, 184), (222, 218, 206), (238, 236, 226), (250, 248, 242)], crk=(140, 134, 120),
            mk=[(30, 28, 34), (44, 42, 50), (60, 58, 68), (80, 78, 90)],
            br=[(92, 70, 40), (124, 96, 56), (156, 124, 74), (186, 154, 96)], pat=(80, 140, 120),
            ch=[(24, 24, 28), (38, 38, 44), (54, 54, 62), (72, 72, 82)],
            pr=[(84, 84, 90), (106, 106, 112), (130, 130, 136), (152, 152, 158)],
            cr=[(255, 170, 210), (255, 236, 246)]),
}


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'st'
        nm = p.name
        glow = np.zeros(k, bool)
        if mat == 'cr':
            c = p.V.mean(0)
            r = np.linalg.norm(X - c, axis=1)
            col = np.array(pal['cr'])[np.where((r < 1.2) | (d < 0.12), 1, 0)]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        ramp = pal[mat]
        lv = np.full(k, _lv(n, len(ramp), 0.0))
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        if mat in ('st', 's2'):
            # 板の継ぎ目: 横は 6.4 ごと、縦（胴だけ）は段ごとにずれる
            row = np.floor(X[:, 1] / 6.4)
            hor = np.abs((X[:, 1] % 6.4) - 3.2) > 2.95
            u = np.arctan2(X[:, 0], -X[:, 2]) * 5.0 + row * 3.1
            ver = (np.abs((u % 7.0) - 3.5) > 3.3) & (nm in ('torso', 'hump'))
            col[hor | ver] = np.array(pal['seam'] if mat == 'st' else ramp[3])
            if nm in ('torso', 'hump') and abs(n[2]) > 0.5:
                cy = 38.5
                d1 = np.hypot(X[:, 0], X[:, 1] - cy)
                d2 = np.hypot(X[:, 0] - 1.8, X[:, 1] - cy - 1.0)
                moon = (d1 < 4.6) & (d2 > 3.9)
                col[moon] = np.array(pal['mr'][2])
            if nm.startswith('fist') and n[2] < -0.3:
                c = p.V.mean(0)
                gro = (X[:, 1] > c[1] - 0.5) & (np.abs((X[:, 0] - c[0]) % 2.0 - 1.0) < 0.22)
                col[gro] = np.array(pal['s2'][0])
        if mat == 'mr':
            t = X[:, 0] * 0.9 + X[:, 1] * 1.3 - X[:, 2] * 0.7
            col[np.abs((t % 3.4) - 1.7) < 0.14] = np.array(pal['crk'])
        if mat == 'mk':
            col[d < 0.12] = np.array(ramp[0])
            # 目の切れ込み（仮面の太い所に 1 本）
            col[(np.abs(X[:, 1] - 41.8) < 0.3) & (X[:, 0] < -5.2) & (X[:, 0] > -7.4) & (n[2] < -0.3)] = np.array(pal['ch'][0])
        if mat == 'br':
            col[d < 0.12] = np.array(ramp[3])
            spot = (np.abs(np.sin(X[:, 0] * 1.7) * np.sin(X[:, 2] * 1.9 + X[:, 1] * 1.3)) > 0.85)
            col[spot & (lv <= 1)] = np.array(pal['pat'])
        if mat == 'ch':
            col[np.abs(((X[:, 1] * 1.4) % 1.6) - 0.8) < 0.12] = np.array(ramp[3])
        if mat == 'pr':
            col[d < 0.12] = np.array(pal['mr'][1])
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import msca_gen as G
    tiles = []
    F = G.build()
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, ATLAS)
        row = [K.render(F, yaw, pit, (300, 320), 4.2, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((-25, 8), (150, 15))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (610 * 3, 350), (20, 22, 30, 255))
    dr = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 18)
    for i, (nm, row) in enumerate(tiles):
        dr.text((i * 610 + 6, 4), nm, fill=(230, 230, 230), font=font)
        for j, im in enumerate(row):
            sheet.paste(im, (i * 610 + j * 300, 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    if sys.argv[1] == 'pal':
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/moon_scale_mesh_pal_1204.png'))

TEX_STAGES = ('_s1', '_s2')  # 月の段の絵（描き手が段 2・3 で <名前>_s1/_s2.png を読む。今は段で肌を変えない）
