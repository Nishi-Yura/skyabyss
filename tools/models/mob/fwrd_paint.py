# -*- coding: utf-8 -*-
"""羽守のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。
  python -I tools/models/mob/fwrd_paint.py pal [<出力.png>]     # 配色 3 案の一覧
銅は磨いた銅で縁が暗く、上を向く面に緑青の斑。衣は暗い灰青。羽は灰青で軸の暗い線、先の 1.4 は白。
胸当ての前の真ん中を縦に稲妻の裂け目（ジグザグ、光る）。兜の奥（dk）は黒。焼けた羽守（swrd）と違い焦げも燠もない。
geo の向き（前 +Z）で描く。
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
    1: dict(name='1 磨いた銅・緑青・灰青の衣と羽・白い稲妻',
            cu=[(120, 62, 34), (166, 92, 52), (204, 126, 72), (232, 164, 104)], vg=(84, 150, 132),
            ch=[(30, 36, 46), (42, 50, 62), (56, 66, 80), (72, 84, 100)],
            fe=[(78, 92, 112), (104, 120, 142), (132, 148, 170), (160, 176, 196)], tip=(236, 240, 246),
            ir=[(24, 24, 30), (38, 38, 46), (54, 54, 64), (72, 72, 84)],
            bn=[(196, 190, 170), (220, 214, 196), (236, 232, 216), (248, 246, 236)],
            dk=[(6, 6, 10), (12, 12, 18)], gl=(200, 230, 255), gl2=(255, 255, 255)),
    2: dict(name='2 赤銅・青い衣・白い羽・水色の稲妻',
            cu=[(100, 40, 26), (140, 62, 40), (176, 88, 58), (206, 118, 82)], vg=(96, 140, 140),
            ch=[(22, 34, 60), (32, 48, 82), (44, 64, 104), (60, 84, 128)],
            fe=[(150, 160, 176), (182, 190, 204), (208, 214, 224), (232, 236, 242)], tip=(255, 255, 255),
            ir=[(24, 24, 30), (38, 38, 46), (54, 54, 64), (72, 72, 84)],
            bn=[(196, 190, 170), (220, 214, 196), (236, 232, 216), (248, 246, 236)],
            dk=[(6, 6, 10), (12, 12, 18)], gl=(120, 220, 255), gl2=(230, 250, 255)),
    3: dict(name='3 真鍮・灰の衣・黒い羽・黄の稲妻',
            cu=[(120, 96, 40), (164, 134, 62), (200, 170, 90), (228, 204, 128)], vg=(110, 140, 100),
            ch=[(40, 40, 42), (56, 56, 58), (74, 74, 76), (94, 94, 96)],
            fe=[(30, 32, 38), (46, 48, 56), (64, 66, 76), (86, 88, 100)], tip=(210, 214, 220),
            ir=[(24, 24, 30), (38, 38, 46), (54, 54, 64), (72, 72, 84)],
            bn=[(196, 190, 170), (220, 214, 196), (236, 232, 216), (248, 246, 236)],
            dk=[(6, 6, 10), (12, 12, 18)], gl=(255, 230, 120), gl2=(255, 250, 220)),
}


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        nm = p.name
        mat = p.mat if p.mat in pal else 'ch'
        ramp = pal[mat]
        glow = np.zeros(k, bool)
        if mat == 'dk':
            col = np.tile(np.array(ramp[0]), (k, 1))
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        lv = np.full(k, _lv(n, len(ramp), 0.0))
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        if mat in ('cu', 'ir'):
            col[d < 0.1] = np.array(ramp[0])
        if mat == 'cu' and n[1] > 0.45:
            m = (np.sin(X[:, 0] * 1.7 + X[:, 2]) + np.sin(X[:, 2] * 1.3 - X[:, 0] * 0.5)) > 1.2
            col[m] = np.array(pal['vg'])
        if mat == 'fe':
            col[np.abs(X[:, 0] - X[:, 0].mean()) < 0.12] = np.array(ramp[0])
            if nm.startswith(('crest', 'row')):
                ys = p.V[:, 1]
                tipm = X[:, 1] < ys.min() + 1.4 if nm.startswith('row') else np.linalg.norm(X - p.V[np.argmax(np.abs(p.V[:, 0]) + p.V[:, 1])], axis=1) < 1.6
                col[tipm] = np.array(pal['tip'])
        if nm == 'breast' and n[2] > 0.3:
            zz = np.abs(((X[:, 1] * 0.8) % 2.0) - 1.0) * 1.0 - 0.5  # ジグザグ
            seam = np.abs(X[:, 0] - zz) < 0.32
            col[seam] = np.array(pal['gl'])
            col[np.abs(X[:, 0] - zz) < 0.12] = np.array(pal['gl2'])
            glow |= seam
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import fwrd_gen as G
    tiles = []
    F = G.build()
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 3.0, (1024, 1024))
        row = [K.render(F, yaw, pit, (300, 400), 7.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((150, 8), (-30, 10))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (610 * 3, 430), (20, 22, 30, 255))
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/feather_warden_mesh_pal_1204.png'))
