# -*- coding: utf-8 -*-
"""落ち羽のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。
  python -I tools/models/mob/fpl_paint.py pal [<出力.png>]     # 配色 3 案の一覧
羽は白で、段の向き（外へ上がる斜め）に冷たい灰の羽枝の線。段の縁はうすい青灰の影、段の先は明るい白。
軸と輪は金で縁が暗い金。軸の芯の一筋（gl）は朝の光で光る。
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
    1: dict(name='1 白い羽・青灰の影・焦げ茶の先帯・金の軸・朝の光',
            fe=[(150, 160, 182), (186, 196, 214), (214, 222, 234), (236, 240, 246), (252, 252, 254)], line=(158, 170, 192), edge=(112, 126, 156),
            band=[(70, 58, 56), (98, 82, 76), (126, 108, 98)], bar=(200, 208, 224),
            gd=[(112, 74, 24), (156, 110, 40), (204, 156, 66), (236, 196, 102), (250, 228, 150)], gl=(255, 240, 180), gl2=(255, 252, 230)),
}


def _rgba(col):
    return np.concatenate([col, np.full((len(col), 1), 255)], 1).astype(np.uint8)


def painter_for(pal, stage=None):
    import fpl_gen as G

    def paint(p, X, n, d, fi):
        k = len(X)
        nm = p.name
        glow = np.zeros(k, bool)
        if p.mat == 'gl':
            col = np.tile(np.array(pal['gl']), (k, 1))
            col[d > 0.2] = np.array(pal['gl2'])
            return _rgba(col), np.ones(k, bool)
        mat = p.mat if p.mat in pal else 'fe'
        ramp = pal[mat]
        lv = SK.level(p, X, fi, len(ramp), bias=0.15, ao_w=1.0)
        lv = np.where(S.rim(d, 0.35), lv + 0.7, lv)
        col = np.array(ramp)[S.q(lv, len(ramp))]
        if mat == 'gd':
            col[d < 0.1] = np.array(ramp[0])  # 金の縁は暗く
            if nm.startswith('ring'):
                col[(d > 0.25) & (d < 0.4)] = np.array(ramp[4])  # 輪の中ほどに細い照り
            return _rgba(col), glow
        y = X[:, 1]
        if nm.startswith('vane_') and nm != 'vane_tip':
            cxs = np.array([G.cx(G.PICK_V, float(t)) for t in y])
            ax = np.abs(X[:, 0] - cxs)
            u = y - ax * 0.42
            col[((u % 1.6) < 0.32) & (ax > 0.6)] = np.array(pal['line'])  # 外へ上がる羽枝の線
            far = ax > ax.max() - 0.5
            col[far & (d >= 0.1)] = np.array(ramp[4])  # 羽枝の先は明るい
            for yb in (22.0, 30.5):  # 淡い横縞 2 本（羽らしさ）
                col[(np.abs(u - yb) < 0.45) & (ax > 0.8)] = np.array(pal['bar'])
            tb = y > G.Y1 - 7.0  # 先の焦げ茶の帯（遠目にも羽の向きが分かる）
            bl = np.clip(S.q(lv, 3), 0, 2)
            col[tb] = np.array(pal['band'])[bl[tb]]
            col[tb & (((u % 1.6) < 0.32))] = np.array(pal['band'][0])
            col[d < 0.1] = np.array(pal['edge'])
        elif nm == 'vane_tip':
            col[:] = np.array(pal['band'])[np.clip(S.q(lv, 3), 0, 2)]
            col[d < 0.1] = np.array(pal['band'][0])
        elif nm.startswith('down'):
            col[d < 0.08] = np.array(pal['edge'])
        elif nm.startswith('q'):
            col[d < 0.08] = np.array(pal['edge'])
            col[(y > X[:, 1].max() - 0.6)] = np.array(pal['band'][1])
        return _rgba(col), glow
    return paint


def pal_sheet(out):
    import fpl_gen as G
    tiles = []
    F = G.build()
    prepare(F)
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, (512, 512))
        row = [K.render(F, yaw, pit, (300, 360), 6.2, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((25, 8), (205, 10))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (610 * 3, 390), (20, 22, 30, 255))
    dr = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for i, (nm, row) in enumerate(tiles):
        dr.text((i * 610 + 6, 4), nm, fill=(230, 230, 230), font=font)
        for j, im in enumerate(row):
            sheet.paste(im, (i * 610 + j * 300, 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    if sys.argv[1] == 'pal':
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/fallen_plume_mesh_pal_1204.png'))
