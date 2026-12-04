# -*- coding: utf-8 -*-
"""戻し手のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/rwnd_paint.py pal [<出力.png>]     # 配色 3 案の一覧（前・後ろ斜め）
体は灰の雲（明暗の段）、顔は前に暗い目の穴 2 つ。前掛け・帽子・手袋・長靴は深い灰青の革で縁は暗い線、前掛けに焼け焦げの斑。
髭は雲の白で縦の毛の筋。輪と眼鏡と帯の留め金は淡い金で縁は暗い金。槌・火箸・肩当ては灰青の鉄。
光るのは背の輪の目盛り（両面の放射の白い刻み）だけ。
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

PALETTES = {
    1: dict(name='1 灰の雲・深い灰青の革・淡い金・白い刻み',
            cl=[(112, 114, 128), (146, 148, 162), (178, 180, 192), (206, 208, 218)],
            lt=[(34, 40, 54), (48, 56, 74), (64, 74, 96), (84, 96, 120)],
            wh=[(196, 196, 204), (220, 220, 228), (238, 238, 244), (250, 250, 252)],
            gd=[(170, 130, 60), (206, 168, 84), (232, 202, 120), (248, 228, 168)],
            ir=[(52, 60, 76), (72, 82, 100), (96, 108, 128), (124, 136, 156)],
            dk=(30, 30, 40), burn=(26, 24, 30), gl=(250, 250, 255)),
    2: dict(name='2 煤の灰・赤茶の革・赤銅・橙の刻み',
            cl=[(70, 66, 66), (96, 90, 88), (124, 116, 112), (150, 142, 136)],
            lt=[(90, 40, 28), (116, 54, 38), (142, 72, 52), (166, 92, 68)],
            wh=[(196, 196, 204), (220, 220, 228), (238, 238, 244), (250, 250, 252)],
            gd=[(150, 80, 50), (184, 104, 64), (212, 132, 84), (234, 162, 112)],
            ir=[(40, 40, 46), (58, 58, 66), (78, 78, 88), (100, 100, 112)],
            dk=(20, 16, 16), burn=(30, 16, 12), gl=(255, 190, 110)),
    3: dict(name='3 白い雲・紺の革・白金・青い刻み',
            cl=[(170, 174, 188), (198, 202, 214), (222, 226, 236), (242, 244, 250)],
            lt=[(24, 30, 60), (34, 42, 80), (48, 58, 104), (64, 76, 128)],
            wh=[(196, 196, 204), (220, 220, 228), (238, 238, 244), (250, 250, 252)],
            gd=[(160, 166, 178), (192, 198, 210), (220, 224, 234), (242, 244, 250)],
            ir=[(52, 60, 76), (72, 82, 100), (96, 108, 128), (124, 136, 156)],
            dk=(30, 30, 50), burn=(20, 22, 40), gl=(150, 210, 255)),
}


def painter_for(pal, stage=None):
    import rwnd_gen as G

    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'cl'
        nm = p.name
        glow = np.zeros(k, bool)
        ramp = pal[mat]
        lv = np.full(k, _lv(n, len(ramp), 0.0))
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        dk = np.array(pal['dk'])
        if nm == 'skull' and n[2] < -0.3:
            hc = G.P(0, 50.2, -3.4)
            for s in (1, -1):
                col[np.hypot(X[:, 0] - s * 1.0, X[:, 1] - (hc[1] + 0.3)) < 0.5] = dk
        if mat == 'lt':
            col[d < 0.1] = np.array(ramp[0])
            if nm == 'apron':
                for c in ((0.8, 33.0), (-1.6, 24.0), (1.4, 17.0)):
                    col[np.hypot(X[:, 0] - c[0], X[:, 1] - c[1]) < 0.9] = np.array(pal['burn'])
        if mat == 'wh':
            col[np.abs((X[:, 0] * 2.2) % 1.6 - 0.8) < 0.14] = np.array(ramp[0])
        if mat in ('gd', 'ir'):
            col[d < 0.08] = np.array(ramp[0])
        if nm == 'ring' and abs(n[2]) > 0.6:
            q = X - G.WC
            ang = np.degrees(np.arctan2(q[:, 1], q[:, 0]))
            tick = np.abs(((ang + 180) % 12.0) - 6.0) < 0.9
            col[tick] = np.array(pal['gl'])
            glow |= tick
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import rwnd_gen as G
    tiles = []
    F = G.build()
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, (1024, 1024))
        row = [K.render(F, yaw, pit, (300, 330), 5.4, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((-25, 8), (150, 10))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (610 * 3, 360), (20, 22, 30, 255))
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/rewinder_mesh_pal_1204.png'))

TEX_STAGES = ('_s1', '_s2')  # 月の段の絵（描き手が段 2・3 で <名前>_s1/_s2.png を読む。今は段で肌を変えない）
