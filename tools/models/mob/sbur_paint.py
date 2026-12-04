# -*- coding: utf-8 -*-
"""砂潜りのメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/sbur_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め前・斜め後ろ）
体は砂色で、背に暗い焦げ茶の横縞。腹は明るい生成り。鰭の膜と棘は潮の青緑（差し色）で縁が明るい。
歯・爪は骨の白。下あごと鼻の縁に白い唇の線。口の中は暗い赤。目は淡い青緑で光り、真ん中に縦の瞳。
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
    1: dict(name='1 砂色に砂紋の縞・生成りの腹・青緑のひれ・骨の歯',
            sd=[(120, 92, 58), (150, 120, 80), (180, 150, 104), (206, 178, 130), (228, 206, 162)], stripe=(86, 62, 40),
            bl=[(176, 164, 136), (196, 184, 156), (218, 208, 182), (234, 226, 204), (246, 240, 224)],
            fn=[(20, 84, 86), (30, 110, 110), (44, 140, 136), (64, 170, 160), (100, 200, 186)],
            bn=[(170, 164, 146), (196, 190, 170), (220, 214, 196), (236, 232, 216), (248, 246, 236)],
            mo=[(50, 12, 16), (70, 20, 24), (90, 28, 32), (110, 36, 40), (130, 46, 50)],
            speck=(240, 222, 180), gill=(70, 46, 30), gl=(170, 255, 230), pupil=(20, 40, 40)),
}


def _rgba(col):
    return np.concatenate([col, np.full((len(col), 1), 255)], 1).astype(np.uint8)


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'sd'
        nm = p.name
        glow = np.zeros(k, bool)
        if mat == 'gl':
            col = np.tile(np.array(pal['gl']), (k, 1))
            pu = (np.abs(X[:, 0] - X[:, 0].mean()) < 0.12) & (n[2] < -0.2)
            col[pu] = np.array(pal['pupil'])
            return _rgba(col), ~pu
        ramp = pal[mat]
        lv = SK.level(p, X, fi, len(ramp), bias=0.1, ao_w=1.1)
        lv = np.where(S.rim(d, 0.35), lv + 0.6, lv)
        col = np.array(ramp)[S.q(lv, len(ramp))]
        if mat == 'sd':
            nrm = SK.normal(p, X, fi)
            belly = nrm[:, 1] < -0.35  # 腹側は生成りへ（砂に潜る魚の陰影の逆）
            col[belly] = np.array(pal['bl'])[np.clip(S.q(lv, 5), 0, 4)][belly]
            back = nrm[:, 1] > 0.0
            rip = np.abs(((X[:, 2] + 0.6 * np.sin(X[:, 0] * 1.2)) % 2.4) - 1.2) < 0.28  # 背の砂紋の縞（波打つ）
            col[back & rip & (X[:, 1] > 3.6)] = np.array(pal['stripe'])
            sp = (((np.floor(X[:, 0] * 1.7) * 7 + np.floor(X[:, 2] * 1.7) * 3 + np.floor(X[:, 1] * 1.7)) % 13) == 0) & back
            col[sp & ~rip] = np.array(pal['speck'])  # 砂粒の白い点
            if nm == 'skull':
                for zg in (-4.4, -5.0, -5.6):  # えらの切れ目 3 本
                    col[(np.abs(X[:, 2] - zg) < 0.16) & (np.abs(X[:, 0]) > 3.2)] = np.array(pal['gill'])
        if mat == 'fn':
            col[d < 0.12] = np.array(ramp[4])
            col[(np.abs((X[:, 0] + X[:, 2]) % 1.4 - 0.7) < 0.12) & (d > 0.2)] = np.array(ramp[1])  # ひれの筋
        if mat == 'bn':
            col[d < 0.1] = np.array(ramp[0])
        if nm in ('lower_jaw', 'snout'):
            col[d < 0.12] = np.array(pal['bn'][3])
        return _rgba(col), glow
    return paint


def pal_sheet(out):
    import sbur_gen as G
    tiles = []
    F = G.build()
    prepare(F)
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 4.0, (512, 512))
        row = [K.render(F, yaw, pit, (300, 240), 7.5, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((-35, 14), (140, 16))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (610 * 3, 270), (20, 22, 30, 255))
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/sand_burrower_mesh_pal_1204.png'))
