# -*- coding: utf-8 -*-
"""光の群れのメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/lswm_paint.py pal [<出力.png>]     # 配色 3 案の一覧（前・斜め後ろ）
結晶は白い石英で、影は淡い藤色、縁（面の向きが変わる所）は明るい白、根もと寄りに内の割れの細い線。
輪と芯は銀で縁が明るい。光る所は星の目だけ（淡い金、真ん中が白）。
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
TEX_STAGES = ('_s1', '_s2')  # 月の段の絵（描き手が段 2・3 で <名前>_s1/_s2.png を読む。今は段で肌を変えない）

PALETTES = {
    1: dict(name='1 白い石英・藤の影・銀・淡い金の星',
            qz=[(168, 156, 196), (198, 190, 220), (226, 222, 240), (246, 244, 252)], flaw=(186, 176, 214),
            sv=[(110, 116, 130), (146, 152, 166), (182, 188, 200), (220, 224, 232)],
            gl=[(255, 226, 140), (255, 252, 230)]),
    2: dict(name='2 水色の石英・青の影・白金・白い星',
            qz=[(120, 160, 200), (156, 194, 226), (194, 222, 242), (232, 244, 252)], flaw=(140, 180, 214),
            sv=[(150, 136, 100), (184, 170, 130), (214, 202, 164), (240, 232, 200)],
            gl=[(240, 248, 255), (255, 255, 255)]),
    3: dict(name='3 桃の石英・紫の影・銀・橙の星',
            qz=[(170, 130, 170), (204, 166, 200), (230, 200, 224), (248, 232, 244)], flaw=(190, 150, 190),
            sv=[(100, 104, 118), (136, 140, 156), (172, 176, 190), (210, 214, 226)],
            gl=[(255, 176, 90), (255, 236, 200)]),
}


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'qz'
        glow = np.zeros(k, bool)
        if mat == 'gl':
            r = np.hypot(X[:, 0], X[:, 1] - 21.0)
            col = np.array(pal['gl'])[np.where(r < 1.0, 1, 0)]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        ramp = pal[mat]
        lv = np.full(k, _lv(n, len(ramp), 0.0))
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        if mat == 'qz':
            c = p.V[0]
            t = np.linalg.norm(X - c, axis=1)
            col[np.abs(t - 1.4) < 0.12] = np.array(pal['flaw'])
            col[d < 0.12] = np.array(ramp[3])
        if mat == 'sv':
            col[d < 0.12] = np.array(ramp[3])
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import lswm_gen as G
    tiles = []
    F = G.build()
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, (512, 512))
        row = [K.render(F, yaw, pit, (300, 260), 9.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((-20, 8), (140, 15))]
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/light_swarm_mesh_pal_1204.png'))
