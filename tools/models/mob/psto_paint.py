# -*- coding: utf-8 -*-
"""押し石のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/psto_paint.py pal [<出力.png>]     # 配色 3 案の一覧（前・斜め後ろ）＋段 1・2
輪は凝灰岩で、外の面は明るく内は暗い。輪に光る割れ目（ジグザグ、段ごとに 2 → 4 → 6 本）。段 2 は欠けた断面も光る。
歯は玄武岩で縁は暗い線。銀（球・輻・鋲・帯）は縁が暗い線、球に横の刻み線 2 本。
目は星の光で、真ん中に縦の暗い瞳（光らない）。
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

PALETTES = {
    1: dict(name='1 青灰の凝灰岩・黒い歯・銀・星の白',
            rk=[(48, 54, 70), (72, 80, 98), (100, 108, 126), (130, 138, 154)],
            bs=[(26, 28, 36), (40, 42, 52), (58, 60, 72), (78, 80, 94)],
            sv=[(120, 126, 140), (156, 162, 176), (192, 198, 210), (226, 230, 240)],
            st=[(90, 170, 255), (220, 240, 255)], pupil=(20, 24, 50)),
    2: dict(name='2 白い月の石・灰の歯・金・金の光',
            rk=[(130, 128, 122), (164, 162, 154), (196, 194, 186), (222, 220, 214)],
            bs=[(70, 70, 74), (96, 96, 100), (124, 124, 128), (150, 150, 156)],
            sv=[(170, 130, 60), (206, 168, 84), (232, 202, 120), (248, 228, 168)],
            st=[(255, 220, 130), (255, 250, 220)], pupil=(70, 40, 20)),
    3: dict(name='3 紫黒の石・黒い歯・銀・紫の光',
            rk=[(40, 30, 54), (60, 46, 78), (84, 66, 104), (110, 90, 130)],
            bs=[(20, 16, 28), (32, 26, 42), (46, 40, 58), (62, 56, 76)],
            sv=[(120, 126, 140), (156, 162, 176), (192, 198, 210), (226, 230, 240)],
            st=[(210, 160, 255), (246, 230, 255)], pupil=(30, 16, 46)),
}

CRACKS = [(30, 0), (160, 0), (95, 1), (290, 1), (215, 2), (345, 2)]  # (角度, 現れる段)


def painter_for(pal, stage=None):
    import psto_gen as G
    st = G.STAGE if stage is None else stage

    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'rk'
        nm = p.name
        glow = np.zeros(k, bool)
        if mat == 'st':
            col = np.tile(np.array(pal['st'][1]), (k, 1))
            q = X - (G.C0 + G.P(0, 0, -2.3))
            col[np.hypot(q[:, 0], q[:, 1]) > 1.2] = np.array(pal['st'][0])
            pup = (np.abs(q[:, 0]) < 0.34) & (np.abs(q[:, 1]) < 1.15) & (q[:, 2] < 0)
            col[pup] = np.array(pal['pupil'])
            glow[~pup] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        ramp = pal[mat]
        lv = np.full(k, _lv(n, len(ramp), 0.0))
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        q = X - G.C0
        if nm.startswith('ring'):
            rr = np.hypot(q[:, 0], q[:, 1])
            R, rt = G.ring_r(G.PICK_V)
            col[rr < R - rt * 0.55] = np.array(ramp[max(0, int(np.median(lv)) - 1)])
            ang = np.degrees(np.arctan2(q[:, 1], q[:, 0])) % 360
            crack = np.zeros(k, bool)
            for a, s0 in CRACKS:
                if s0 > st:
                    continue
                zig = a + 3.0 * np.sign(np.sin(rr * 2.2)) * (np.abs(((rr * 1.1) % 2.0) - 1.0))
                crack |= np.abs(((ang - zig + 180) % 360) - 180) < 1.6
            if st >= 2:  # 欠けた断面
                ga, gb = G.GAP
                near = (np.abs(((ang - ga + 180) % 360) - 180) < 2.5) | (np.abs(((ang - gb + 180) % 360) - 180) < 2.5)
                crack |= near & (abs(n[2]) < 0.9)
            col[crack] = np.array(pal['st'][0])
            glow |= crack
        if mat == 'bs':
            col[d < 0.1] = np.array(ramp[0])
        if mat == 'sv':
            col[d < 0.08] = np.array(ramp[0])
            if nm == 'sphere':
                col[(np.abs(np.abs(q[:, 1]) - 1.6) < 0.16)] = np.array(ramp[0])
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import psto_gen as G
    tiles = []
    for key, pal in PALETTES.items():
        F = G.build(None, 0)
        atlas, glow, uvs = K.bake(F, painter_for(pal, 0), 2.5, (512, 512))
        row = [K.render(F, yaw, pit, (300, 300), 10.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((-20, 8), (150, 12))]
        tiles.append((pal['name'], row))
    pal = PALETTES[PICK]
    srow = []
    for st in (1, 2):
        F = G.build(None, st)
        atlas, glow, uvs = K.bake(F, painter_for(pal, st), 2.5, (512, 512))
        srow.append(K.render(F, -20, 8, (300, 300), 10.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)))
    sheet = Image.new('RGBA', (610 * 3, 330 * 2), (20, 22, 30, 255))
    dr = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 18)
    for i, (nm, row) in enumerate(tiles):
        dr.text((i * 610 + 6, 4), nm, fill=(230, 230, 230), font=font)
        for j, im in enumerate(row):
            sheet.paste(im, (i * 610 + j * 300, 30))
    dr.text((6, 334), '配色 %d の段 1・段 2' % PICK, fill=(230, 230, 230), font=font)
    for j, im in enumerate(srow):
        sheet.paste(im, (j * 300, 360))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    if sys.argv[1] == 'pal':
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/push_stone_mesh_pal_1204.png'))
