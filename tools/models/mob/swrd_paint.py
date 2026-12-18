# -*- coding: utf-8 -*-
"""焼けた羽守のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/swrd_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め前・斜め後ろ）
鎧は焦げた銅（黒ずんだ茶）で縁は暗い線。兜と右の肩当てに青白い雷の焦げ筋（枝分かれの線。光らない）。
衣と外套は炭の黒で、羽は灰（羽軸の暗い線）。爪は骨の白。兜の前に暗い目の穴 2 つ。
光る所は外套の裾の焦げた羽の先だけ（燠のように橙）。
絵の座標は geo の向き（前 +Z）。雷の筋は面の位置から決める。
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
    1: dict(name='1 焦げた銅・炭の黒・灰の羽・燠の橙',
            cu=[(58, 36, 26), (84, 54, 38), (112, 74, 50), (140, 96, 66)],
            ch=[(20, 18, 20), (30, 28, 30), (42, 40, 42), (56, 54, 56)],
            fe=[(80, 80, 84), (108, 108, 112), (136, 136, 140), (164, 164, 168)],
            ir=[(26, 26, 30), (40, 40, 46), (56, 56, 64), (74, 74, 84)],
            bn=[(196, 190, 170), (220, 214, 196), (236, 232, 216), (248, 246, 236)],
            bolt=(170, 210, 255), hole=(10, 8, 8), gl=(255, 150, 60)),
    2: dict(name='2 錆の赤銅・灰の衣・白い羽・赤い燠',
            cu=[(90, 40, 26), (120, 56, 36), (150, 76, 50), (176, 100, 68)],
            ch=[(50, 50, 54), (66, 66, 70), (84, 84, 88), (104, 104, 108)],
            fe=[(150, 150, 150), (178, 178, 178), (204, 204, 204), (228, 228, 228)],
            ir=[(30, 30, 34), (44, 44, 50), (60, 60, 68), (78, 78, 88)],
            bn=[(196, 190, 170), (220, 214, 196), (236, 232, 216), (248, 246, 236)],
            bolt=(200, 230, 255), hole=(10, 8, 8), gl=(255, 90, 50)),
    3: dict(name='3 黒鉄・紺の衣・黒い羽・青い燠',
            cu=[(34, 34, 40), (50, 50, 58), (68, 68, 78), (88, 88, 100)],
            ch=[(18, 20, 36), (26, 30, 50), (36, 42, 66), (48, 56, 84)],
            fe=[(40, 40, 44), (56, 56, 62), (74, 74, 80), (94, 94, 100)],
            ir=[(22, 22, 26), (34, 34, 40), (48, 48, 56), (64, 64, 74)],
            bn=[(196, 190, 170), (220, 214, 196), (236, 232, 216), (248, 246, 236)],
            bolt=(170, 210, 255), hole=(6, 6, 10), gl=(120, 200, 255)),
}

# 雷の焦げ筋（geo の向き。x, y の折れ線。兜と右肩当ての上で使う）
BOLTS = [((1.2, 35.4), (0.2, 33.6), (1.0, 32.4), (-0.4, 30.4)), ((0.2, 33.6), (-1.6, 32.8)),
         ((-4.6, 26.2), (-6.0, 25.2), (-5.4, 24.0), (-7.4, 22.8)), ((-6.0, 25.2), (-7.6, 25.6))]


def _seg_d(X, pts, ax0=0, ax1=1):
    dm = np.full(len(X), 9.0)
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        ax, ay = X[:, ax0] - x0, X[:, ax1] - y0
        bx, by = x1 - x0, y1 - y0
        t = np.clip((ax * bx + ay * by) / (bx * bx + by * by), 0, 1)
        dm = np.minimum(dm, np.hypot(ax - t * bx, ay - t * by))
    return dm


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'ch'
        nm = p.name
        glow = np.zeros(k, bool)
        ramp = pal[mat]
        lv = np.full(k, _lv(n, len(ramp), 0.0))
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        if mat in ('cu', 'ir'):
            col[d < 0.1] = np.array(ramp[0])
        if (nm == 'helm' or nm.startswith('pauldron')) and abs(n[1]) < 0.9:
            dm = np.min([_seg_d(X, b) for b in BOLTS], axis=0)
            col[dm < 0.22] = np.array(pal['bolt'])
        if nm == 'helm' and n[2] > 0.3:
            for s in (1, -1):
                col[np.hypot(X[:, 0] - s * 1.6, X[:, 1] - 31.4) < 0.55] = np.array(pal['hole'])
        if mat == 'fe':
            col[np.abs(X[:, 0] - X[:, 0].mean()) < 0.12] = np.array(ramp[0])
        if nm.startswith('hem'):
            y0 = X[:, 1].min()
            tip = X[:, 1] < y0 + 1.6
            col[tip] = np.array(pal['gl'])
            glow |= tip
            col[(X[:, 1] >= y0 + 1.6) & (X[:, 1] < y0 + 2.4)] = np.array(pal['ch'][0])
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import swrd_gen as G
    tiles = []
    F = G.build()
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 3.0, (1024, 1024))
        # geo の向き（前 +Z）なので yaw を 180 ずらす
        row = [K.render(F, yaw, pit, (300, 400), 7.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((150, 8), (-30, 10))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (610 * 3, 430), (20, 22, 30, 255))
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/scorched_warden_mesh_pal_1204.png'))
