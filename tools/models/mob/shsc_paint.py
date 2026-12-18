# -*- coding: utf-8 -*-
"""影の綴じ手のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/shsc_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め前・斜め後ろ）
体は藍の墨。帯は縁に明るい線、下ほど暗く床の影へ溶ける。胸を巻く帯に銀の縫い目（点線）。
綴じ糸・袖口・針は銀で縁が白い。光る所は輪の中の星の目だけ（淡い青白）。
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
    1: dict(name='1 藍の墨・銀の綴じ糸・青白い星（12/05 skinkit）',
            sk=[(10, 12, 26), (14, 16, 34), (22, 26, 50), (32, 38, 68), (46, 54, 92)],
            bd=[(12, 14, 30), (18, 20, 42), (28, 32, 60), (40, 46, 82), (58, 66, 110)], hem=(70, 80, 130),
            th=[(96, 102, 118), (140, 146, 160), (176, 182, 194), (210, 214, 224), (242, 244, 250)],
            gl=(200, 230, 255)),
}


def _rgba(col):
    return np.concatenate([col, np.full((len(col), 1), 255)], 1).astype(np.uint8)


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'sk'
        nm = p.name
        glow = np.zeros(k, bool)
        if mat == 'gl':
            return _rgba(np.tile(np.array(pal['gl']), (k, 1))), np.ones(k, bool)
        ramp = pal[mat]
        bias = 0.25 if mat == 'th' else 0.0
        lv = SK.level(p, X, fi, len(ramp), bias, 1.0)
        lv = np.where(S.rim(d, 0.3), lv + 0.7, lv)
        col = np.array(ramp)[S.q(lv, len(ramp))]
        if mat == 'bd':
            # 帯: 縁は淡い藍の裾、帯の中に縦の織り目、下ほど暗い（床の影へ溶ける）
            col[d < 0.12] = np.array(pal['hem'])
            col[(np.abs((X[:, 1] * 0.0 + (X[:, 0] * 2.0 + X[:, 2] * 2.0)) % 1.4 - 0.7) < 0.08) & (d > 0.2)] = np.array(ramp[1])
            if nm.startswith('band'):
                col[X[:, 1] < 4.0] = np.array(ramp[0])
                col[(np.abs(X[:, 1] - 13.0) < 0.35) | (np.abs(X[:, 1] - 6.6) < 0.35)] = np.array(ramp[0])  # 綴じ糸の食い込みの影
        if nm.startswith('sash') and abs(n[2]) > 0.5:
            dots = (np.abs((X[:, 1] * 1.6) % 1.0 - 0.5) < 0.22) & (d > 0.3)
            col[dots] = np.array(pal['th'][3])
        if mat == 'sk' and nm == 'chest':
            # 胸の縫い目の両脇の裂け目（暗い縦の線）
            col[(np.abs(np.abs(X[:, 0]) - 0.95) < 0.1) & (X[:, 2] < -1.0) & (X[:, 1] > 21.6) & (X[:, 1] < 29.2)] = np.array(ramp[0])
        if mat == 'th':
            col[d < 0.08] = np.array(ramp[4])
            if nm.startswith('pinhead'):
                col[X[:, 1] > p.V[:, 1].mean() + 0.15] = np.array(ramp[4])
        return _rgba(col), glow
    return paint


def pal_sheet(out):
    import shsc_gen as G
    tiles = []
    F = G.build()
    prepare(F)
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 3.0, (512, 512))
        row = [K.render(F, yaw, pit, (300, 360), 7.6, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((-30, 8), (150, 10))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (610 * 3, 390), (20, 22, 30, 255))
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/shadow_stitcher_mesh_pal_1204.png'))
