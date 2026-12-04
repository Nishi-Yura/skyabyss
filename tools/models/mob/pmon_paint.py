# -*- coding: utf-8 -*-
"""巡礼者の月のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/pmon_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め前・斜め後ろ）
月は灰の雲で、段の上の面は明るく、壁は暗め。面にいくつかの円いくぼみ（縁が暗い輪・中が少し暗い）。
欠けた穴の内の面は紫黒で、光る割れ目（ジグザグ 3 本）。後ろの面の割れ目は光らない暗い線。
鉄（帯・鎖・歯車）は灰青で縁は暗い。歯車の面に穴の輪。時計は淡い金で縁は暗い金。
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
ATLAS = (1024, 1024)

# 円いくぼみ（月の中心から見た向き、大きさ）
CRATERS = [((-0.5, 0.5, -0.7), 0.22), ((0.2, -0.55, -0.8), 0.16), ((-0.85, -0.2, -0.45), 0.18), ((0.6, 0.6, 0.5), 0.2), ((-0.4, -0.3, 0.85), 0.24), ((0.9, -0.3, 0.3), 0.14)]

PALETTES = {
    1: dict(name='1 灰の雲の月・灰青の鉄・淡い金・紫の光',
            mn=[(118, 120, 134), (152, 154, 168), (184, 186, 198), (212, 214, 224)],
            ir=[(52, 60, 76), (72, 82, 100), (96, 108, 128), (124, 136, 156)],
            gd=[(170, 130, 60), (206, 168, 84), (232, 202, 120), (248, 228, 168)],
            dk=[(26, 16, 36), (36, 22, 50), (48, 30, 64), (60, 40, 80)],
            rk=[(100, 100, 116), (130, 130, 146), (160, 160, 174), (186, 186, 200)],
            gl=[(200, 150, 255), (245, 225, 255)]),
    2: dict(name='2 白い月・黒い鉄・金・青い光',
            mn=[(160, 160, 168), (196, 196, 204), (224, 224, 230), (244, 244, 248)],
            ir=[(30, 32, 40), (44, 46, 56), (62, 64, 76), (84, 86, 100)],
            gd=[(170, 130, 60), (206, 168, 84), (232, 202, 120), (248, 228, 168)],
            dk=[(12, 16, 30), (18, 24, 44), (26, 34, 58), (36, 46, 74)],
            rk=[(150, 150, 160), (180, 180, 190), (206, 206, 214), (228, 228, 236)],
            gl=[(140, 210, 255), (225, 246, 255)]),
    3: dict(name='3 黄ばんだ月・赤錆の鉄・白金・朱の光',
            mn=[(150, 136, 104), (182, 168, 132), (208, 196, 160), (230, 220, 188)],
            ir=[(90, 50, 36), (116, 66, 46), (142, 86, 60), (168, 110, 80)],
            gd=[(170, 176, 186), (200, 206, 216), (226, 230, 238), (246, 248, 252)],
            dk=[(36, 14, 12), (50, 20, 16), (66, 28, 22), (82, 38, 30)],
            rk=[(130, 118, 92), (160, 146, 118), (186, 174, 144), (210, 200, 170)],
            gl=[(255, 140, 70), (255, 220, 180)]),
}


def painter_for(pal, stage=None):
    import pmon_gen as G

    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'mn'
        nm = p.name
        glow = np.zeros(k, bool)
        ramp = pal[mat]
        lv = np.full(k, _lv(n, len(ramp), 0.0))
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        if nm == 'moon_body':
            q = X - G.MC
            r = np.linalg.norm(q, axis=1)
            u = q / np.maximum(r, 1e-6)[:, None]
            b, rb = G.bite_of(G.PICK_V)
            inbite = np.linalg.norm(X - b, axis=1) < rb + 0.05
            if abs(n[1]) > 0.7:
                col[:] = np.array(ramp[3] if n[1] > 0 else ramp[0])
            for cdir, sz in CRATERS:
                cd = np.array(cdir) / np.linalg.norm(cdir)
                ang = np.arccos(np.clip(u @ cd, -1, 1))
                col[(ang < sz) & (ang > sz * 0.72)] = np.array(ramp[0])
                col[ang <= sz * 0.72] = np.array(ramp[1])
            # 後ろの面の割れ目（暗い線）
            back = u[:, 2] > 0.3
            zz = np.abs(((q[:, 1] + np.abs((q[:, 0] % 3.0) - 1.5) * 1.2) % 9.0) - 4.5) < 0.22
            col[back & zz & (np.abs(q[:, 0]) < 8)] = np.array(ramp[0])
            if inbite.any():
                col[inbite] = np.array(pal['dk'][1])
                # 光る割れ目: 穴の内の面にジグザグ 3 本
                w = X - b
                crack = np.zeros(k, bool)
                for ph in (0.0, 2.1, 4.2):
                    a = np.arctan2(w[:, 1], w[:, 0]) + ph
                    crack |= np.abs(((a * 3.0) % (2 * math.pi)) - math.pi) < 0.22
                crack &= inbite
                col[crack] = np.array(pal['gl'][0])
                glow |= crack
        if nm == 'pit':
            w = X - p.V.mean(0)
            a = np.arctan2(w[:, 1], w[:, 0])
            crack = np.abs(((a * 5.0) % (2 * math.pi)) - math.pi) < 0.3
            col[crack] = np.array(pal['gl'][1])
            glow |= crack
        if mat == 'ir':
            col[d < 0.08] = np.array(ramp[0])
            if nm.startswith('cgear') and not nm.endswith('axle') and n[2] < -0.6:
                c = p.V.mean(0)
                rr = np.hypot(X[:, 0] - c[0], X[:, 1] - c[1])
                col[np.abs(rr - 1.8) < 0.3] = np.array(ramp[0])
        if mat == 'gd':
            col[d < 0.08] = np.array(ramp[0])
        if mat == 'rk':
            col[d < 0.1] = np.array(ramp[0])
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import pmon_gen as G
    tiles = []
    F = G.build()
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 1.5, ATLAS)
        row = [K.render(F, yaw, pit, (300, 320), 4.6, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((-40, 8), (150, 12))]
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/pilgrim_moon_mesh_pal_1204.png'))

TEX_STAGES = ('_s1', '_s2')  # 月の段の絵（描き手が段 2・3 で <名前>_s1/_s2.png を読む。今は段で肌を変えない）
