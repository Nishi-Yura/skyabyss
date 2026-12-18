# -*- coding: utf-8 -*-
"""洞の水母のメッシュの絵（12/04、形 D）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/cjel_paint.py pal [<出力.png>]     # 決めた配色の一覧（斜め・下から）
傘は洞の淡い青で、8 本の太い濃紺の筋が縁から上へ細って消える。筋の間の 4 か所に藍紫の四つ葉（生殖腺）が濃い縁取りで透ける。
縁のすぐ上に濃い帯。傘の内（下向きの面）は暗い紺。頂の切り株と瘤は洞の石（灰茶）で、切り株には垂れ石の段の線。
縁の房・口腕は藍紫で縁が明るい。糸は淡い水色、糸の玉は水色に光る（光る所はここだけ）。
"""
from __future__ import annotations

import math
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
    1: dict(name='1 洞の淡い青・濃紺の筋・藍紫の四つ葉・石の切り株',
            bl=[(70, 108, 140), (96, 140, 170), (130, 174, 200), (168, 206, 226), (200, 230, 242)], stripe=(36, 56, 96), inner=(22, 30, 56),
            petal=(150, 124, 196), petal_hi=(186, 164, 222),
            fr=[(52, 40, 92), (72, 56, 122), (96, 78, 150), (124, 104, 178), (154, 134, 204)],
            rk=[(62, 58, 56), (84, 78, 72), (108, 100, 92), (134, 126, 114), (160, 152, 138)], rk_line=(44, 40, 40),
            th=[(130, 180, 204), (160, 210, 228), (194, 234, 246), (226, 248, 255)],
            gl=[(90, 220, 255), (200, 250, 255)]),
}


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'bl'
        glow = np.zeros(k, bool)
        if mat == 'gl':
            col = np.array(pal['gl'])[np.where(d < 0.15, 0, 1)]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        ramp = pal[mat]
        lv = SK.level(p, X, fi, len(ramp), bias=0.1, ao_w=0.8)
        lv = np.where(S.rim(d, 0.18), lv + 0.8, lv)
        col = np.array(ramp)[S.q(lv, len(ramp))]
        if mat == 'bl':
            nrm = SK.normal(p, X, fi)
            y = X[:, 1]
            ang = np.arctan2(X[:, 2], X[:, 0])
            seg = 2 * math.pi / 8
            fa = ((ang / seg) % 1.0) - 0.5  # 筋の中心が 0
            w = np.clip((23.5 - y) / 9.0, 0, 1) * 0.14  # 縁で太く、上で消える
            col[np.abs(fa) < w] = np.array(pal['stripe'])
            # 四つ葉: 筋と筋の間（45° ずれ）を 1 つおきに、高さ 16.5〜21.5 の楕円
            a2 = ((ang - seg / 2) / (2 * seg)) % 1.0 - 0.5
            r = np.hypot(X[:, 0], X[:, 2])
            e = np.hypot(a2 * 2 * seg * r / 2.3, (y - 19.0) / 2.4)
            col[(e < 1.0) & (e >= 0.72)] = np.array(pal['stripe'])
            col[e < 0.72] = np.array(pal['petal'])
            col[e < 0.36] = np.array(pal['petal_hi'])
            col[(y < 14.9) & (y > 14.1)] = np.array(pal['stripe'])  # 縁の上の濃い帯
            col[nrm[:, 1] < -0.4] = np.array(pal['inner'])
        if mat == 'rk' and p.name == 'stump':  # 垂れ石の段の線
            col[np.abs(((X[:, 1] - 25.0) % 1.2) - 0.6) < 0.16] = np.array(pal['rk_line'])
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import cjel_gen as G
    F = G.build()
    prepare(F)
    pal = PALETTES[PICK]
    atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, (512, 512))
    row = [K.render(F, yaw, pit, (360, 360), 10.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((-35, 15), (20, -25))]
    sheet = Image.new('RGBA', (730, 390), (20, 22, 30, 255))
    dr = ImageDraw.Draw(sheet)
    dr.text((6, 4), pal['name'], fill=(230, 230, 230), font=ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 18))
    for j, im in enumerate(row):
        sheet.paste(im, (j * 360, 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    if sys.argv[1] == 'pal':
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/cave_jelly_mesh_pal_1204.png'))
