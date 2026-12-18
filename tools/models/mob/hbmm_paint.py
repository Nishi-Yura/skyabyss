# -*- coding: utf-8 -*-
"""鼓動もどきのメッシュの絵（12/04、形 D）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/hbmm_paint.py pal [<出力.png>]     # 決めた配色の一覧（前・斜め後ろ）
袋は心臓の筋（濃い赤）で、心房と心室の境に黄ばんだ脂の帯（縁が波打つ）、前の面に縦の溝（暗い線）、上の濡れた光り（白い点）。
心房の耳と大動脈の弓・枝・動脈の筋は明るい赤い肉、肺の幹と静脈の筋は青紫。切り口は暗い穴。花弁の内側は暗い。歯は骨の白。
根は暗い紫で節に細い輪。光る所は口の奥の偽の心臓だけ（淡い薔薇色、真ん中が明るい）。三段の姿の絵は meshstage（暗く・割れ目が増える）。
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402
import meshstage  # noqa: E402
import skinkit as S  # noqa: E402
SK = None


def prepare(parts):
    global SK
    SK = S.Skin(parts)


ROOT = Path(__file__).resolve().parents[3]
PICK = 1

PALETTES = {
    1: dict(name='1 心臓の濃い赤・脂の帯・青い静脈・薔薇色の心臓',
            dk=[(14, 6, 10), (24, 10, 16)],
            bn=[(200, 192, 176), (222, 216, 202), (240, 236, 226), (250, 248, 242)],
            mb=[(64, 14, 24), (88, 22, 34), (114, 32, 44), (140, 46, 56), (166, 66, 72)], groove=(40, 8, 16),
            fat=[(186, 150, 96), (214, 182, 122), (236, 210, 150)], wet=(244, 214, 218),
            fl=[(96, 24, 34), (126, 36, 46), (156, 52, 60), (184, 74, 78), (208, 104, 104)],
            pv=[(44, 40, 92), (60, 56, 120), (80, 76, 148), (104, 100, 174), (132, 128, 198)],
            rt=[(36, 22, 44), (50, 32, 60), (66, 44, 78), (84, 58, 98)],
            cr=[(255, 140, 170), (255, 210, 224)]),
}

GROOVE_N = np.array([0.0, 0.62, 0.78]) / np.linalg.norm([0.0, 0.62, 0.78])
GROOVE_P = np.array([0.0, 7.0, 1.6])
LIGHT = np.array([-0.3, 0.85, -0.45]) / np.linalg.norm([-0.3, 0.85, -0.45])


def _base(pal):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'mb'
        nm = p.name
        glow = np.zeros(k, bool)
        if mat == 'cr':
            c = p.V.mean(0)
            r = np.hypot(X[:, 0] - c[0], X[:, 1] - c[1])
            col = np.array(pal['cr'])[np.where(r < 0.6, 1, 0)]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        ramp = pal[mat]
        if mat == 'dk':
            col = np.tile(np.array(ramp[0]), (k, 1))
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        lv = SK.level(p, X, fi, len(ramp), bias=0.08, ao_w=1.0)
        lv = np.where(S.rim(d, 0.16), lv + 0.7, lv)
        col = np.array(ramp)[S.q(lv, len(ramp))]
        nrm = SK.normal(p, X, fi)
        if mat == 'mb':
            rel = X - GROOVE_P
            h = rel @ GROOVE_N
            ang = np.arctan2(rel[:, 0], rel[:, 2])
            edge = 0.55 + 0.3 * np.sin(ang * 6.0)
            fat = np.abs(h) < edge
            fl = np.clip(S.q(lv, 3), 0, 2)
            col[fat] = np.array(pal['fat'])[fl[fat]]
            # 前の縦の溝（心室の間）: 左寄りの子午線
            col[(np.abs(X[:, 0] + 0.6 - 0.25 * (X[:, 1] - 6.0)) < 0.28) & (X[:, 2] < -1.0) & (h < -0.6)] = np.array(pal['groove'])
            col[(nrm @ LIGHT > 0.95) & ~fat] = np.array(pal['wet'])
        if mat in ('fl', 'pv'):
            col[(nrm @ LIGHT > 0.97)] = np.array(pal['wet'])
        if mat == 'fl' and nm.startswith('atrium'):  # 心房の耳: 縁のしわ（暗い短い線）
            c = p.V.mean(0)
            a = np.arctan2(X[:, 1] - c[1], X[:, 2] - c[2])
            col[(np.abs(np.sin(a * 5.0)) < 0.18) & (nrm[:, 1] > -0.2)] = np.array(ramp[0])
        if mat == 'fl' and nm.endswith('_leaf'):
            c = np.array([0.0, 5.2, -4.0])
            inward = (c - p.V.mean(0))
            inward[2] = 0
            col[(nrm @ inward) > 0] = np.array(ramp[0])
        if mat == 'rt':
            col[np.abs(((X[:, 1] + 0.2) % 1.6) - 0.8) < 0.1] = np.array(ramp[0])
        if mat == 'bn':
            col[d < 0.15] = np.array(ramp[3])
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


TEX_STAGES = ('_s1', '_s2')
painter_for = meshstage.staged(_base, 'cr', skip=('dk', 'bn'))


def pal_sheet(out):
    import hbmm_gen as G
    F = G.build()
    prepare(F)
    pal = PALETTES[PICK]
    rows = []
    for st in (None, 2):
        atlas, glow, uvs = K.bake(F, painter_for(pal, st), 2.0, (512, 512))
        rows += [K.render(F, yaw, pit, (300, 260), 13.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((-20, 10), (150, 15))]
    sheet = Image.new('RGBA', (1210, 290), (20, 22, 30, 255))
    dr = ImageDraw.Draw(sheet)
    dr.text((6, 4), pal['name'] + '（右 2 枚は三段目）', fill=(230, 230, 230), font=ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 18))
    for j, im in enumerate(rows):
        sheet.paste(im, (j * 302, 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    if sys.argv[1] == 'pal':
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/heartbeat_mimic_mesh_pal_1204.png'))
