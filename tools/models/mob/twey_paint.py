# -*- coding: utf-8 -*-
"""側の目のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/twey_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め前・斜め後ろ）
白い石は縁が明るく、柱に縦の溝の明るい線。尖塔と欠片と柱の割れ口には紫の割れ目（光らない）。金は上を向く面が明るい。
目玉は白で、前に金の虹彩の輪（光る。光線を撃つ所）、内は明るい金、縦に裂けた黒い瞳孔、左上に白いきらめき。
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
EYE_C = np.array((0.0, 22.0, -0.6))

PALETTES = {
    1: dict(name='1 白い石・金・金の虹彩・紫の割れ目',
            ws=[(134, 126, 110), (178, 171, 151), (216, 210, 191), (242, 236, 221)],
            gd=[(100, 68, 22), (152, 108, 36), (201, 156, 60), (236, 208, 114)],
            ey=[(196, 186, 164), (222, 214, 196), (240, 234, 220), (252, 250, 244)],
            pu=(122, 72, 176), pu2=(60, 32, 88), iris=(240, 196, 70), iris2=(255, 236, 150), pupil=(12, 10, 14)),
    2: dict(name='2 灰青の石・銀・青白の虹彩・紫の割れ目',
            ws=[(90, 98, 112), (124, 132, 146), (160, 168, 180), (196, 202, 212)],
            gd=[(96, 102, 112), (140, 146, 156), (186, 192, 200), (228, 232, 238)],
            ey=[(190, 196, 204), (216, 222, 228), (236, 240, 244), (250, 252, 254)],
            pu=(122, 72, 176), pu2=(60, 32, 88), iris=(120, 210, 255), iris2=(220, 244, 255), pupil=(10, 12, 20)),
    3: dict(name='3 生成りの石・赤銅・赤い虹彩・紫の割れ目',
            ws=[(150, 132, 104), (190, 172, 140), (222, 206, 176), (244, 234, 212)],
            gd=[(96, 44, 26), (140, 70, 40), (184, 104, 62), (222, 146, 96)],
            ey=[(200, 186, 168), (224, 214, 198), (242, 234, 222), (252, 248, 242)],
            pu=(122, 72, 176), pu2=(60, 32, 88), iris=(230, 70, 50), iris2=(255, 170, 120), pupil=(14, 8, 8)),
}


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        nm = p.name
        mat = p.mat if p.mat in pal else 'ws'
        ramp = pal[mat]
        lv = np.full(k, _lv(n, len(ramp), 0.0))
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        glow = np.zeros(k, bool)
        if mat == 'ws':
            col[d < 0.08] = np.array(ramp[3])
            if nm.startswith(('spire', 'shard', 'chip', 'column')):
                ax = 0 if abs(n[2]) >= abs(n[0]) else 2
                c = p.V[:, ax].mean()
                zig = c + 0.45 * (np.abs(((X[:, 1] * 0.8) % 2.0) - 1.0) - 0.5)
                crack = np.abs(X[:, ax] - zig) < 0.2
                if nm.startswith('column'):
                    y0, y1 = p.V[:, 1].min(), p.V[:, 1].max()
                    crack &= (X[:, 1] > y1 - 1.4) if nm == 'column' else (X[:, 1] < y0 + 1.4)
                    a = np.degrees(np.arctan2(X[:, 0], -X[:, 2])) % 45.0
                    col[(np.abs(a - 22.5) < 3.0) & (np.abs(n[1]) < 0.5)] = np.array(ramp[3])
                col[crack] = np.array(pal['pu'])
                col[crack & (np.abs(X[:, ax] - zig) < 0.08)] = np.array(pal['pu2'])
        if mat == 'ey' and nm == 'ball':
            q = X - EYE_C
            front = q[:, 2] < -3.2
            r = np.hypot(q[:, 0], q[:, 1])
            ring = front & (r > 3.4) & (r < 4.4)
            inner = front & (r <= 3.4)
            col[front & (r >= 4.4) & (r < 4.8)] = np.array(pal['gd'][1])
            col[ring] = np.array(pal['iris'])
            col[inner] = np.array(pal['iris2'])
            slit = inner & (np.abs(q[:, 0]) < 0.75 - 0.12 * np.abs(q[:, 1])) & (np.abs(q[:, 1]) < 3.0)
            col[slit] = np.array(pal['pupil'])
            col[inner & (np.hypot(q[:, 0] + 1.6, q[:, 1] - 1.7) < 0.45)] = (255, 255, 255)
            glow |= ring | (inner & ~slit)
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import twey_gen as G
    tiles = []
    F = G.build()
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, (1024, 1024))
        row = [K.render(F, yaw, pit, (300, 340), 5.8, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((-25, 8), (150, 10))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (610 * 3, 370), (20, 22, 30, 255))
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/tower_eye_mesh_pal_1204.png'))

TEX_STAGES = ('_s1', '_s2')  # 月の段の絵（描き手が段 2・3 で <名前>_s1/_s2.png を読む。今は段で肌を変えない）
