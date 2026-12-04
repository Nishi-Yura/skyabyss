# -*- coding: utf-8 -*-
"""逆さ砂の蛇のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/rfsp_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め前・斜め後ろ）
砂の胴は青灰で、暗い砂の波の帯（斜めの縞）と、帯の間に光る砂の流れの細い線。砂の山は灰で段の線。
銀の枠・角・嘴は縁が白い。硝子は淡い水色で縁が白く、無事な玉の下半分に砂が溜まる（砂の色）。
頭の目は星の形（暗い穴に光る十字）。こぼれる砂の流れは光る。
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
TEX_STAGES = ('_s1', '_s2')  # 月の段の絵（描き手が段 2・3 で <名前>_s1/_s2.png を読む。今は段で肌を変えない）

PALETTES = {
    1: dict(name='1 青灰の月の砂・銀・淡い水色の硝子・青白い光（12/05 skinkit）',
            sd=[(52, 60, 80), (70, 80, 104), (96, 108, 134), (124, 136, 162), (156, 168, 192)], band=(46, 54, 76),
            mn=[(70, 72, 78), (92, 94, 100), (116, 118, 124), (140, 142, 148), (168, 170, 176)],
            sv=[(112, 118, 132), (150, 156, 170), (184, 190, 202), (212, 218, 228), (240, 244, 250)],
            gs=[(96, 140, 162), (120, 170, 190), (150, 200, 216), (180, 224, 236), (214, 242, 250)],
            hole=(14, 16, 26), gl=(200, 230, 255)),
}


def painter_for(pal, stage=None):
    import rfsp_gen as G

    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'sd'
        nm = p.name
        glow = np.zeros(k, bool)
        gl = np.array(pal['gl'])
        if mat == 'gl':
            return np.concatenate([np.tile(gl, (k, 1)), np.full((k, 1), 255)], 1).astype(np.uint8), np.ones(k, bool)
        ramp = pal[mat]
        lv = SK.level(p, X, fi, len(ramp), 0.15 if mat in ('sv', 'gs') else 0.0, 1.0)
        lv = np.where(S.rim(d, 0.3), lv + 0.7, lv)
        col = np.array(ramp)[S.q(lv, len(ramp))]
        if mat == 'sd' and nm.startswith('body'):
            w = (X[:, 1] + 0.5 * X[:, 0]) % 2.4
            col[w < 0.7] = np.array(pal['band'])
            line = (w > 1.45) & (w < 1.7)
            col[line] = gl
            glow |= line
        if mat == 'mn':
            col[np.abs((X[:, 1] % 0.9) - 0.45) > 0.4] = np.array(ramp[0])
        if mat in ('sv', 'gs'):
            col[d < 0.1] = np.array(ramp[4])
            if nm.startswith('fin') and not nm.startswith('finr'):
                # 三日月の鰭: 外の縁は明るく、内の弧に沿って暗い溝 1 本
                col[(d > 0.35) & (d < 0.5)] = np.array(ramp[1])
        if mat == 'sd' and nm.startswith('lip'):
            # 砂の襞: こぼれた砂粒の点
            col[((X[:, 0] * 3.1 + X[:, 2] * 2.3 + X[:, 1] * 1.7) % 1.3) < 0.18] = np.array(ramp[4])
        if nm == 'bulb_in':
            col[X[:, 1] < G.IN[1] - 1.0] = np.array(pal['sd'][2])
        if nm == 'skull' and n[2] < 0.0:
            for s in (1, -1):
                e = G.P(-1.0 + s * 1.7, 29.6, -5.4)
                dx, dy = X[:, 0] - e[0], X[:, 1] - e[1]
                r = np.hypot(dx, dy)
                col[r < 0.62] = np.array(pal['hole'])
                star = (r < 0.55) & ((np.abs(dx) < 0.14) | (np.abs(dy) < 0.14))
                col[star] = gl
                glow |= star
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import rfsp_gen as G
    tiles = []
    F = G.build()
    prepare(F)
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 3.0, (512, 512))
        row = [K.render(F, yaw, pit, (300, 320), 7.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((-30, 8), (150, 10))]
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/rift_serpent_mesh_pal_1204.png'))
