# -*- coding: utf-8 -*-
"""巡礼者の手のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/phnd_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め前・斜め後ろ）
肌は雲の白で、陰は藤色。縫い目は紫黒の線で、その中に光る筋（甲は手首から指の付け根へ 4 本、掌は皺の 3 本）。
縫い目には短い横の綴じ目。継ぎ当ては縁が紫黒。雲の根元は灰で、下向きの面は濃い。腕輪・指輪・爪の縁は淡い金。針は鉄で目の縁が明るい。
光るのは縫い目の中の筋だけ。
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
    1: dict(name='1 雲の白・紫黒の縫い目・金の光',
            sk=[(170, 158, 190), (210, 204, 222), (236, 232, 238), (250, 248, 246)],
            cg=[(120, 120, 138), (152, 152, 170), (182, 182, 198), (206, 206, 220)],
            gd=[(170, 130, 60), (206, 168, 84), (232, 202, 120), (248, 228, 168)],
            nl=[(214, 208, 220), (232, 228, 236), (244, 242, 246), (252, 252, 252)],
            ir=[(60, 62, 70), (84, 86, 96), (112, 114, 126), (146, 148, 160)],
            th=[(150, 40, 60), (176, 54, 74), (200, 72, 90), (220, 96, 110)],
            seam=(44, 26, 56), gl=[(255, 220, 120), (255, 248, 210)]),
    2: dict(name='2 灰白・黒い縫い目・青白い光',
            sk=[(130, 136, 150), (172, 178, 190), (204, 208, 216), (228, 230, 236)],
            cg=[(80, 84, 100), (108, 112, 128), (136, 140, 156), (164, 168, 184)],
            gd=[(130, 136, 150), (166, 172, 186), (200, 206, 218), (230, 234, 242)],
            nl=[(200, 206, 216), (222, 226, 234), (238, 240, 246), (250, 252, 254)],
            ir=[(40, 42, 50), (60, 62, 72), (84, 86, 98), (112, 114, 128)],
            th=[(30, 40, 80), (40, 54, 104), (54, 70, 128), (72, 90, 150)],
            seam=(18, 18, 26), gl=[(160, 220, 255), (230, 248, 255)]),
    3: dict(name='3 象牙・赤黒の縫い目・朱の光',
            sk=[(176, 156, 136), (214, 198, 176), (236, 224, 204), (250, 242, 228)],
            cg=[(140, 120, 120), (170, 150, 150), (196, 178, 178), (218, 202, 202)],
            gd=[(170, 130, 60), (206, 168, 84), (232, 202, 120), (248, 228, 168)],
            nl=[(230, 220, 206), (242, 234, 222), (250, 244, 236), (255, 252, 246)],
            ir=[(60, 62, 70), (84, 86, 96), (112, 114, 126), (146, 148, 160)],
            th=[(40, 40, 46), (56, 56, 64), (72, 72, 82), (90, 90, 100)],
            seam=(60, 20, 24), gl=[(255, 130, 70), (255, 210, 170)]),
}


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'sk'
        nm = p.name
        glow = np.zeros(k, bool)
        ramp = pal[mat]
        lv = np.full(k, _lv(n, len(ramp), 0.0))
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        seam = np.zeros(k, bool)
        core = np.zeros(k, bool)
        if nm in ('palm', 'forearm') and n[2] > 0.4:
            # 甲: 手首から指の付け根へ 4 本の縫い目（x が上へ向けて広がる）
            for x0 in (-5.4, -1.8, 1.8, 5.4):
                xc = x0 * (0.45 + 0.55 * np.clip((X[:, 1] - 30.0) / 20.0, 0, 1))
                dx = np.abs(X[:, 0] - xc)
                seam |= (dx < 0.7) & (X[:, 1] > 33.0)
                core |= (dx < 0.3) & (X[:, 1] > 33.0)
                stitch = (dx < 1.3) & (np.abs((X[:, 1] % 2.4) - 1.2) < 0.3) & (X[:, 1] > 33.0)
                seam |= stitch
        if nm == 'palm' and n[2] < -0.4:
            # 掌の皺 3 本（斜めの線）
            for a, b0 in ((0.35, 47.5), (-0.25, 44.6), (0.9, 41.0)):
                dy = np.abs(X[:, 1] - (b0 + a * X[:, 0] * 0.5))
                m = np.abs(X[:, 0]) < 7.2
                seam |= (dy < 0.7) & m
                core |= (dy < 0.3) & m
        if nm.startswith('patch'):
            c = p.V.mean(0)
            r = np.hypot((X[:, 0] - c[0]) / (p.V[:, 0].max() - c[0]), (X[:, 1] - c[1]) / (p.V[:, 1].max() - c[1]))
            seam |= r > 0.8
        col[seam] = np.array(pal['seam'])
        col[core] = np.array(pal['gl'][0])
        glow |= core
        if mat == 'cg':
            col[d < 0.08] = np.array(ramp[0])
        if mat == 'nl':
            col[d < 0.12] = np.array(pal['gd'][2])
        if mat in ('gd', 'ir'):
            col[d < 0.08] = np.array(ramp[0])
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import phnd_gen as G
    tiles = []
    F = G.build()
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, ATLAS)
        row = [K.render(F, yaw, pit, (300, 320), 6.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((-25, 8), (155, 12))]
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/pilgrim_hand_mesh_pal_1204.png'))

TEX_STAGES = ('_s1', '_s2')  # 月の段の絵（描き手が段 2・3 で <名前>_s1/_s2.png を読む。今は段で肌を変えない）
