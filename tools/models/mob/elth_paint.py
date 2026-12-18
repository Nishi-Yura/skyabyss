# -*- coding: utf-8 -*-
"""古い灰被りのメッシュの絵（12/04）。灰被りの絵（athr_paint）を元に、釜と負い紐を足す。
  python -I tools/models/mob/elth_paint.py pal [<出力.png>]     # 配色 3 案の一覧（殻の姿・燃えた姿）
殻は煤けた灰で段の縁が明るく段の間に暗い割れ目（athr と同じ描き方）。芯は黒い炭でひびは暗い赤（燃えた姿で光る）。
釜は錆びた黒鉄で、腹に鋲の帯（暗い帯に明るい鋲）、下へ垂れる煤の筋。焚き口はいつも光る。負い紐は焦げ茶の革に明るい縫い目。
FLARE = True で lordmesh が燃えた姿の絵も焼く。
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402
import athr_paint as AP  # noqa: E402
from abfl_paint import _lv  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
PICK = 1
FLARE = True

LT = [(40, 26, 18), (60, 40, 28), (84, 58, 40), (108, 78, 54)]
PALETTES = {
    1: dict(AP.PALETTES[1], name='1 煤けた灰・炭の芯・錆びた黒鉄の釜・橙の熾',
            cl=[(84, 78, 74), (116, 110, 102), (148, 142, 132), (178, 171, 159)], cr=(96, 34, 24),
            ir=[(26, 20, 18), (44, 34, 28), (68, 52, 40), (96, 74, 56)], lt=LT),
    2: dict(AP.PALETTES[1], name='2 白っぽい灰・炭の芯・青黒い鉄の釜・橙の熾',
            cl=[(122, 116, 110), (156, 150, 142), (188, 182, 174), (216, 212, 204)], cr=(110, 40, 30),
            ir=[(20, 22, 28), (34, 38, 46), (54, 60, 70), (80, 88, 100)], lt=LT),
    3: dict(AP.PALETTES[2], name='3 黄ばんだ灰・炭の芯・銅の釜・赤い熾',
            cl=[(116, 104, 84), (150, 136, 112), (180, 166, 140), (206, 194, 168)], cr=(120, 30, 24),
            ir=[(60, 30, 20), (96, 50, 30), (134, 74, 44), (170, 104, 64)], lt=LT),
}


def painter_for(pal, stage=None, flared=False):
    base = AP.painter_for(pal, stage, flared)

    def paint(p, X, n, d, fi):
        k = len(X)
        if p.mat == 'lt':
            ramp = pal['lt']
            lv = np.full(k, _lv(n, len(ramp), 0.0))
            col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
            col[(d < 0.12)] = np.array(ramp[3])  # 縫い目
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), np.zeros(k, bool)
        if p.name in ('pot', 'pot_lip'):
            ramp = pal['ir']
            lv = np.full(k, _lv(n, len(ramp), 0.0))
            lv = np.where(d < 0.2, lv + 1, lv)
            col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
            band = np.abs(X[:, 1] - 20.0) < 0.55
            col[band] = np.array(ramp[0])
            ang = np.arctan2(X[:, 2] + 5.2, X[:, 0] - 0.8)
            rivet = band & (np.abs((ang * 9 / (2 * np.pi)) % 1.0 - 0.5) < 0.1) & (np.abs(X[:, 1] - 20.0) < 0.3)
            col[rivet] = np.array(ramp[3])
            drip = (X[:, 1] < 19.4) & ((np.abs(np.sin(ang * 7.0)) * 2.6 + 15.6) > X[:, 1]) & (n[1] > -0.5)
            col[drip & ~band] = np.array((14, 12, 12))  # 下へ垂れる煤
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), np.zeros(k, bool)
        return base(p, X, n, d, fi)
    return paint


def pal_sheet(out):
    import elth_gen as G
    tiles = []
    for key, pal in PALETTES.items():
        row = []
        for fl, yaw in ((False, 145), (False, 35), (True, 145)):
            F = G.build_view(G.PICK_V, fl)
            atlas, glow, uvs = K.bake(F, painter_for(pal, flared=fl), 4.0, (1024, 1024))
            row.append(K.render(F, yaw, 15, (300, 380), 7.6, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)))
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (910 * 3, 410), (20, 22, 30, 255))
    dr = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for i, (nm, row) in enumerate(tiles):
        dr.text((i * 910 + 6, 4), nm + '（殻・背・燃えた姿）', fill=(230, 230, 230), font=font)
        for j, im in enumerate(row):
            sheet.paste(im, (i * 910 + j * 300, 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    if sys.argv[1] == 'pal':
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/elder_thrall_mesh_pal_1204.png'))
