# -*- coding: utf-8 -*-
"""熾吐きのメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/espt_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め前・斜め後ろ）
皮は煤の黒で、上を向く面に灰色の斑（格子からずらした丸）。腹と顎の下（下を向く面）は灰の明るい色。
頭と顎の口の合わせ目に骨の白の唇の線。口の中は暗い赤、目は濁った黄に縦の黒い瞳。耳腺と疣は灰の明るい色で縁が明るい。
袋（頬と喉）は暗い煤で、熾の裂け目のジグザグが光る（光る所はここだけ。左右・喉で同じ式）。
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

_C = {'bn': [(200, 194, 180), (222, 218, 206), (240, 238, 230), (250, 249, 244)],
      'mo': [(60, 14, 16), (84, 22, 24)], 'pupil': (14, 10, 8)}

PALETTES = {
    1: dict(_C, name='1 煤の黒・灰の斑・橙の熾',
            sk=[(22, 20, 22), (32, 30, 32), (46, 42, 44), (60, 56, 56)], spot=(88, 84, 80),
            pg=[(110, 106, 100), (136, 132, 124), (160, 156, 148), (182, 178, 170)],
            ey=[(170, 150, 70), (200, 180, 90)],
            sc=[(30, 22, 20), (42, 30, 26)], ember=[(255, 110, 30), (255, 200, 80)]),
    2: dict(_C, name='2 赤茶の皮・黒の斑・黄の熾',
            sk=[(70, 34, 24), (92, 46, 32), (116, 60, 42), (140, 76, 54)], spot=(40, 20, 16),
            pg=[(150, 120, 90), (176, 144, 110), (198, 166, 130), (218, 188, 150)],
            ey=[(220, 200, 90), (240, 222, 120)],
            sc=[(50, 24, 18), (66, 32, 24)], ember=[(255, 190, 40), (255, 240, 140)]),
    3: dict(_C, name='3 灰青の皮・白い斑・赤い熾',
            sk=[(44, 50, 58), (58, 66, 76), (74, 84, 96), (92, 104, 118)], spot=(140, 146, 152),
            pg=[(140, 144, 148), (164, 168, 172), (186, 190, 194), (206, 210, 214)],
            ey=[(160, 170, 80), (190, 200, 100)],
            sc=[(30, 30, 36), (42, 42, 50)], ember=[(230, 40, 30), (255, 120, 60)]),
}


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'sk'
        nm = p.name
        glow = np.zeros(k, bool)
        ramp = pal[mat]
        lv = np.full(k, _lv(n, len(ramp), 0.0))
        if mat in ('mo', 'ey', 'sc'):
            lv = np.where(n[1] > 0.2, 1, 0) * np.ones(k, int)
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        if mat == 'sk':
            if n[1] > 0.3:
                gx, gz = X[:, 0] * 0.55 + X[:, 2] * 0.12, X[:, 2] * 0.55 - X[:, 0] * 0.12
                spot = np.hypot((gx % 2.2) - 1.1, (gz % 2.6) - 1.3) < 0.45
                col[spot] = np.array(pal['spot'])
            if n[1] < -0.3:
                col[:] = np.array(pal['pg'])[np.clip(lv, 0, 3)]
            if nm in ('skull', 'jawbar'):
                lip = np.abs(X[:, 1] - (7.05 if nm == 'skull' else 6.75)) < 0.2
                lip &= X[:, 2] < -6.0
                col[lip] = np.array(_C['bn'][2])
        if mat == 'pg':
            col[d < 0.15] = np.array(ramp[3])
        if mat == 'ey':
            c = p.V.mean(0)
            col[(np.abs(X[:, 0] - c[0]) < 0.22) & (np.abs(X[:, 1] - c[1]) < 0.7)] = np.array(_C['pupil'])
        if mat == 'sc':
            u = X[:, 0] * 0.9 + X[:, 2] * 0.5
            zig = np.abs(((u + 0.6 * np.abs(((X[:, 1] * 1.3) % 2.0) - 1.0)) % 1.8) - 0.9) < 0.16
            col[zig] = np.array(pal['ember'][0])
            core = zig & (np.abs(((u + 0.6 * np.abs(((X[:, 1] * 1.3) % 2.0) - 1.0)) % 1.8) - 0.9) < 0.07)
            col[core] = np.array(pal['ember'][1])
            glow |= zig
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import espt_gen as G
    tiles = []
    F = G.build()
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, (512, 512))
        row = [K.render(F, yaw, pit, (300, 260), 11.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((-35, 15), (145, 20))]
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/ember_spitter_mesh_pal_1204.png'))
