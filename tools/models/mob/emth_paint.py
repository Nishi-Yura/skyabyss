# -*- coding: utf-8 -*-
"""火の粉蛾のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/emth_paint.py pal [<出力.png>]     # 配色 3 案の一覧（上・斜め下）
翅は燃え殻の灰で、根もとから外へ放射する暗い翅脈 4 本と、前翅の真ん中の黒い目玉の紋（白い光の点）。
外形（emth_gen.outline）の外の縁から 0.5 は燠で光り、その内側 0.4 は焦げた黒（根もとの辺は除く）。上下の両面に同じ絵。
体は煤の黒で、腹に灰の白の帯 3 本。襟と触角は灰の白。目は黒に白い光の点。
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

_C = {'ey': [(8, 8, 10), (16, 16, 18)], 'white': (236, 236, 232)}

PALETTES = {
    1: dict(_C, name='1 燃え殻の灰・煤の体・燠の縁',
            wg=[(96, 92, 88), (118, 114, 108), (140, 136, 128), (160, 156, 148)], vein=(70, 66, 62), burnt=(30, 24, 22),
            bk=[(18, 16, 18), (28, 26, 28), (40, 38, 40), (54, 50, 52)],
            ash=[(178, 174, 168), (204, 200, 194), (224, 220, 214), (240, 238, 232)],
            ember=[(255, 90, 30), (255, 170, 60)]),
    2: dict(_C, name='2 白い灰・赤茶の体・赤い縁',
            wg=[(170, 166, 160), (196, 192, 186), (216, 212, 206), (232, 228, 222)], vein=(140, 134, 126), burnt=(50, 30, 26),
            bk=[(60, 34, 28), (80, 46, 38), (102, 60, 50), (126, 76, 64)],
            ash=[(200, 196, 190), (220, 216, 210), (236, 232, 226), (248, 246, 240)],
            ember=[(220, 30, 20), (255, 110, 50)]),
    3: dict(_C, name='3 黒い翅・灰の体・青白い縁',
            wg=[(34, 34, 38), (46, 46, 52), (60, 60, 68), (76, 76, 84)], vein=(20, 20, 24), burnt=(10, 10, 12),
            bk=[(70, 70, 74), (90, 90, 94), (112, 112, 116), (134, 134, 138)],
            ash=[(178, 174, 168), (204, 200, 194), (224, 220, 214), (240, 238, 232)],
            ember=[(90, 170, 255), (190, 230, 255)]),
}


def _edge_dist(pts, poly):
    """(|x|, z) の点から多角形の辺（最後の根もとの辺を除く）までの距離。"""
    best = np.full(len(pts), 1e9)
    for i in range(len(poly) - 1):
        a, b = poly[i], poly[i + 1]
        ab = b - a
        t = np.clip(((pts - a) @ ab) / max(1e-9, ab @ ab), 0, 1)
        q = a + t[:, None] * ab
        best = np.minimum(best, np.hypot(*(pts - q).T))
    return best


def painter_for(pal, stage=None):
    import emth_gen as G

    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'bk'
        nm = p.name
        glow = np.zeros(k, bool)
        ramp = pal[mat]
        lv = np.full(k, _lv(n, len(ramp), 0.0))
        if mat == 'ey':
            lv = np.zeros(k, int)
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        if mat == 'wg':
            col[:] = np.array(ramp[2 if n[1] > 0 else 1])
            ax = np.abs(X[:, 0])
            pts = np.stack([ax, X[:, 2]], 1)
            ang = np.arctan2(X[:, 2] - (2.0 if nm.startswith('fore') else -0.5), ax - 1.0)
            col[np.abs(((ang * 4.0 / np.pi) % 1.0) - 0.5) < 0.05] = np.array(pal['vein'])
            if nm.startswith('fore'):
                r = np.hypot(ax - 6.0, X[:, 2] - 3.8)
                col[r < 1.4] = np.array(pal['burnt'])
                col[r < 0.4] = np.array(_C['white'])
            dd = _edge_dist(pts, G.outline(nm))
            col[(dd < 0.9) & (dd >= 0.5)] = np.array(pal['burnt'])
            hot = dd < 0.5
            col[hot] = np.array(pal['ember'])[np.where(dd[hot] < 0.22, 1, 0)]
            glow |= hot
        if mat == 'bk' and nm == 'abd':
            col[np.abs(((X[:, 2] + 1.6) % 2.4) - 1.2) < 0.35] = np.array(pal['ash'][1])
        if mat == 'ey':
            c = p.V.mean(0)
            col[np.hypot(X[:, 1] - c[1] - 0.3, X[:, 2] - c[2] - 0.2) < 0.25] = np.array(_C['white'])
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import emth_gen as G
    tiles = []
    F = G.build()
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, (512, 512))
        row = [K.render(F, yaw, pit, (300, 260), 10.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((0, 80), (145, -25))]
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/ember_moth_mesh_pal_1204.png'))
