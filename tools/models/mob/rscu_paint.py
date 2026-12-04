# -*- coding: utf-8 -*-
"""磯走りのメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/rscu_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め前・斜め後ろ）
甲・脚・はさみは珊瑚の赤で、腹（下向き）は明るい橙。甲の縁は暗い線。はさみと脚の先は生成り。
瓦は暗い灰青で、棟から軒へ縦の瓦の筋（明暗の交互）と軒の丸い瓦の端（明るい点の列）。苔は青緑、珊瑚の枝は桃。目は黒に白い点。光る所はない。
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

PALETTES = {
    1: dict(name='1 珊瑚の赤・灰青の瓦・青緑の苔',
            rd=[(120, 36, 30), (156, 52, 40), (190, 72, 52), (218, 98, 70)], belly=(236, 150, 96),
            cr=[(186, 172, 146), (210, 198, 174), (230, 220, 200), (244, 238, 224)],
            tl=[(40, 46, 60), (56, 64, 82), (74, 84, 104), (96, 106, 128)],
            ms=[(40, 90, 80), (56, 116, 100), (76, 140, 120), (100, 164, 140)],
            pk=[(196, 96, 120), (220, 124, 144), (238, 154, 170), (250, 184, 196)],
            ey=[(12, 12, 16), (18, 18, 24), (26, 26, 32), (36, 36, 44)]),
    2: dict(name='2 橙の甲・赤茶の瓦・黄緑の苔',
            rd=[(150, 70, 24), (190, 96, 34), (222, 126, 50), (240, 156, 76)], belly=(250, 206, 140),
            cr=[(186, 172, 146), (210, 198, 174), (230, 220, 200), (244, 238, 224)],
            tl=[(80, 40, 30), (104, 54, 40), (130, 70, 52), (156, 90, 68)],
            ms=[(90, 110, 40), (114, 136, 54), (140, 162, 70), (166, 186, 92)],
            pk=[(196, 96, 120), (220, 124, 144), (238, 154, 170), (250, 184, 196)],
            ey=[(12, 12, 16), (18, 18, 24), (26, 26, 32), (36, 36, 44)]),
    3: dict(name='3 紫の甲・黒い瓦・白い珊瑚',
            rd=[(70, 40, 90), (94, 56, 118), (120, 76, 146), (148, 100, 172)], belly=(196, 160, 214),
            cr=[(186, 172, 146), (210, 198, 174), (230, 220, 200), (244, 238, 224)],
            tl=[(22, 24, 30), (34, 36, 44), (48, 50, 60), (66, 68, 80)],
            ms=[(40, 90, 80), (56, 116, 100), (76, 140, 120), (100, 164, 140)],
            pk=[(206, 206, 214), (226, 226, 232), (240, 240, 244), (252, 252, 254)],
            ey=[(12, 12, 16), (18, 18, 24), (26, 26, 32), (36, 36, 44)]),
}


def painter_for(pal, stage=None):
    import rscu_gen as G

    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'rd'
        nm = p.name
        glow = np.zeros(k, bool)
        ramp = pal[mat]
        lv = np.full(k, _lv(n, len(ramp), 0.0))
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        if mat == 'rd':
            if n[1] < -0.4:
                col[:] = np.array(pal['belly'])
            col[d < 0.08] = np.array(ramp[0])
        if nm == 'carapace' and n[1] > 0.2:
            # 甲の上の縁の線（前の縁に沿う弧）
            col[np.abs(np.hypot(X[:, 0] / 5.8, (X[:, 2] - 0.8) / 4.6) - 0.82) < 0.05] = np.array(ramp[0])
        if nm.startswith('roof'):
            # 瓦の筋: z に沿った縦の列（明暗の交互）、軒の丸い瓦の端（明るい点）
            zz = (X[:, 2] + 10.0) % 1.6
            col[zz < 0.5] = np.array(ramp[max(0, int(np.median(lv)) - 1)])
            eave = X[:, 1] < 5.6
            col[eave & (zz > 0.6) & (zz < 1.3)] = np.array(ramp[3])
        if nm.startswith('eye_'):
            c = p.V.mean(0)
            col[(X[:, 1] > c[1] + 0.2) & (X[:, 2] > c[2] + 0.1)] = np.array((236, 236, 236))
        if mat in ('cr', 'tl') and not nm.startswith('roof'):
            col[d < 0.08] = np.array(ramp[0])
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import rscu_gen as G
    tiles = []
    F = G.build()
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 4.0, (512, 512))
        row = [K.render(F, yaw, pit, (300, 260), 12.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((150, 15), (-30, 15))]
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/reef_scuttler_mesh_pal_1204.png'))
