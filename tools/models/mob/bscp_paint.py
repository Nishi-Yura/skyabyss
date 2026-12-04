# -*- coding: utf-8 -*-
"""黒石の甲殻のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/bscp_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め・横）
体は紫がかった黒石で、上の面に六角の継ぎ目（暗い線）、板の縁は明るい線。柱の上の面は明るい六角。板の下と節の間は焦げた錆の赤。
鋏と脚の先・顎は灰白。光る所は尾の針（熾の橙）だけで、根元が赤く先が黄。
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402
from abfl_paint import _lv  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
PICK = 1

PALETTES = {
    1: {'name': '1 紫がかった黒石・錆の赤・灰白・熾の橙',
        'bs': [(26, 22, 30), (40, 34, 46), (58, 50, 66), (82, 72, 92)],
        'bt': [(36, 30, 42), (54, 46, 62), (76, 66, 86), (104, 92, 116)],
        'rs': [(70, 26, 18), (100, 40, 26), (130, 58, 38), (160, 82, 54)],
        'bn': [(130, 124, 116), (164, 158, 148), (196, 190, 178), (222, 218, 206)],
        'dk': [(8, 4, 4), (20, 10, 8)],
        'em': [(220, 60, 20), (255, 130, 40), (255, 220, 120)]},
    2: {'name': '2 青黒い玄武岩・錆の橙・骨色・熾の赤',
        'bs': [(22, 26, 32), (34, 40, 50), (50, 58, 72), (72, 82, 98)],
        'bt': [(30, 36, 44), (46, 54, 66), (66, 76, 92), (92, 104, 122)],
        'rs': [(110, 50, 20), (150, 72, 30), (186, 100, 46), (214, 132, 70)],
        'bn': [(150, 136, 110), (184, 170, 140), (212, 200, 170), (234, 226, 200)],
        'dk': [(6, 4, 4), (16, 10, 8)],
        'em': [(200, 30, 20), (255, 80, 40), (255, 180, 120)]},
    3: {'name': '3 灰の黒石・熔岩の赤・黒い爪・熾の黄',
        'bs': [(46, 44, 44), (66, 64, 62), (90, 88, 84), (118, 114, 108)],
        'bt': [(56, 54, 52), (78, 76, 72), (104, 100, 94), (134, 128, 120)],
        'rs': [(120, 24, 14), (166, 40, 20), (206, 66, 30), (236, 104, 50)],
        'bn': [(18, 16, 16), (30, 28, 28), (46, 42, 40), (66, 62, 58)],
        'dk': [(8, 4, 4), (20, 10, 8)],
        'em': [(255, 150, 30), (255, 200, 70), (255, 240, 160)]},
}


def _hex(X, s=1.6):
    """上の面の六角の継ぎ目（xz 平面の六角の格子の縁）"""
    x, z = X[:, 0] / s, X[:, 2] / s
    q = (2 / 3) * x
    r = (-1 / 3) * x + (math.sqrt(3) / 3) * z
    cq, cr = np.round(q), np.round(r)
    dq, dr = q - cq, r - cr
    ds = -dq - dr
    return np.maximum(np.maximum(np.abs(dq), np.abs(dr)), np.abs(ds)) > 0.4


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'bs'
        ramp = pal[mat]
        nm = p.name
        glow = np.zeros(k, bool)
        if mat == 'em':
            yv = p.V[:, 1]
            t = (X[:, 1] - yv.min()) / max(1e-6, yv.max() - yv.min())
            col = np.array(ramp)[np.where(t < 0.3, 2, np.where(t < 0.7, 1, 0))]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        if mat == 'dk':
            col = np.array(ramp)[np.where(d < 0.2, 1, 0)]
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        lv = np.full(k, _lv(n, len(ramp), 0.0))
        if mat in ('bs', 'bt'):
            lv = np.where(d < 0.22, len(ramp) - 1, lv)  # 板の縁の明るい線
            top = n[1] > 0.5
            lv = np.where(top & _hex(X) & (d >= 0.22), 0, lv)  # 六角の継ぎ目
            if nm.startswith('col'):
                lv = np.where(top & (d >= 0.22), len(ramp) - 2, lv)  # 柱の上の面
            if nm.startswith('plate'):
                lo = X[:, 1] < p.V[:, 1].min() + 0.7
                lv = np.where(lo, -1, lv)
        if mat == 'bn':
            lv = np.where(d < 0.2, lv + 1, lv)
        if mat == 'rs':
            lv = np.where(d < 0.2, lv + 1, lv)
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        if mat in ('bs', 'bt') and nm.startswith('plate'):
            col[lv < 0] = np.array(pal['rs'][1])  # 板の下の錆
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import bscp_gen as G
    tiles = []
    F = G.build()
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 4.0, (1024, 1024))
        row = [K.render(F, yaw, pit, (360, 400), 9.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((-35, 25), (90, 5))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (730 * 3, 430), (20, 22, 30, 255))
    dr = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 18)
    for i, (nm, row) in enumerate(tiles):
        dr.text((i * 730 + 6, 4), nm, fill=(230, 230, 230), font=font)
        for j, im in enumerate(row):
            sheet.paste(im, (i * 730 + j * 360, 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    if sys.argv[1] == 'pal':
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/basalt_scorpion_mesh_pal_1204.png'))
