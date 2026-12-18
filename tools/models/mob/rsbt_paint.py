# -*- coding: utf-8 -*-
"""岩殻虫のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/rsbt_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め前・斜め後ろ）
盾は灰青（主題の色）で縁は暗い線、面の右半分にだけ傷のひび（暗い線。傷が半分になる所）。
甲は焦げ茶の岩で、横の層の段の暗い線と、背の真ん中の合わせ目の線。脚と腹は黒茶。苔は青緑。大顎と爪は骨の白。目は琥珀の点 2 つ。光る所はない。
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
    1: dict(name='1 灰青の盾・焦げ茶の岩の甲・青緑の苔・骨の鋲',
            sh=[(52, 64, 82), (70, 86, 104), (94, 112, 132), (120, 138, 158), (156, 172, 190)],
            cp=[(40, 30, 24), (56, 42, 34), (76, 58, 46), (98, 76, 60), (128, 102, 80)],
            lg=[(18, 14, 12), (26, 20, 18), (38, 30, 26), (52, 42, 36), (72, 60, 52)],
            ms=[(28, 74, 66), (40, 96, 86), (56, 122, 106), (76, 146, 126), (104, 174, 150)],
            bn=[(150, 142, 122), (176, 168, 146), (206, 198, 178), (228, 222, 204), (244, 240, 228)],
            crack=(26, 32, 42), carve=(36, 44, 58), eye=(230, 170, 60)),
}

CRACKS = (((0.6, 9.4), (1.8, 7.6), (3.0, 7.9), (4.4, 6.0), (6.0, 5.6)), ((3.0, 7.9), (3.6, 9.6)), ((2.4, 4.4), (4.0, 5.2), (4.4, 6.0)))
TAIL = (((0.0, 5.0), (0.0, 6.6)), ((0.0, 6.6), (-1.4, 7.8)), ((0.0, 6.6), (1.4, 7.8)), ((-1.4, 7.8), (-0.6, 7.4)), ((1.4, 7.8), (0.6, 7.4)))  # 鯨の尾の彫り


def _seg_dist(X, pts):
    dm = np.full(len(X), 9.0)
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        ax, ay = X[:, 0] - x0, X[:, 1] - y0
        bx, by = x1 - x0, y1 - y0
        t = np.clip((ax * bx + ay * by) / (bx * bx + by * by), 0, 1)
        dm = np.minimum(dm, np.hypot(ax - t * bx, ay - t * by))
    return dm


def _rgba(col):
    return np.concatenate([col, np.full((len(col), 1), 255)], 1).astype(np.uint8)


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'cp'
        nm = p.name
        glow = np.zeros(k, bool)
        ramp = pal[mat]
        lv = SK.level(p, X, fi, len(ramp), bias=0.1, ao_w=1.2)
        lv = np.where(S.rim(d, 0.35), lv + 0.7, lv)
        col = np.array(ramp)[S.q(lv, len(ramp))]
        if mat in ('sh', 'cp'):
            col[d < 0.08] = np.array(ramp[0])
        if nm == 'shield_face' and n[2] < -0.2:
            for pts in CRACKS:  # 右半分（+X）にだけ傷のひび
                col[_seg_dist(X, pts) < 0.3] = np.array(pal['crack'])
            col[(np.abs(((X[:, 0] * 0.8 + X[:, 1] * 0.3) % 2.7) - 1.35) < 0.12) & (X[:, 0] < -0.5)] = np.array(ramp[1])  # 左は鑿の跡
        if nm == 'boss':
            dm = np.min(np.stack([_seg_dist(X, sg) for sg in TAIL]), 0)
            col[dm < 0.32] = np.array(pal['carve'])
            col[(dm >= 0.32) & (dm < 0.5) & (X[:, 1] > 6.0)] = np.array(ramp[4])  # 彫りの上の縁は光る
        if nm == 'shell':
            col[np.abs(((X[:, 1] - 5.6) % 1.6) - 0.8) > 0.66] = np.array(ramp[0])  # 岩の層
            col[(np.abs(X[:, 0]) < 0.2) & (X[:, 1] > 8.0)] = np.array(ramp[0])  # 背の割れ目
            sp = (((np.floor(X[:, 0] * 1.4) * 5 + np.floor(X[:, 2] * 1.4) * 3 + np.floor(X[:, 1] * 1.4) * 7) % 11) == 0)
            col[sp] = np.array(ramp[3])
        if mat == 'ms':
            col[np.abs(((X[:, 0] + X[:, 2]) % 0.8) - 0.4) < 0.1] = np.array(ramp[4])
        if mat == 'lg':
            col[d < 0.1] = np.array(ramp[3])
        if mat == 'bn':
            col[d < 0.08] = np.array(ramp[0])
        if nm == 'headb' and n[2] < -0.2:
            for sx in (1, -1):
                col[np.hypot(X[:, 0] - sx * 1.3, X[:, 1] - 3.6) < 0.4] = np.array(pal['eye'])
        return _rgba(col), glow
    return paint


def pal_sheet(out):
    import rsbt_gen as G
    tiles = []
    F = G.build()
    prepare(F)
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 4.0, (512, 512))
        row = [K.render(F, yaw, pit, (300, 260), 10.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((-30, 12), (150, 16))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (610 * 3, 290), (20, 22, 30, 255))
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/rock_shell_beetle_mesh_pal_1204.png'))
