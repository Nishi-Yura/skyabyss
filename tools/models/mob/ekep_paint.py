# -*- coding: utf-8 -*-
"""燠の番人のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/ekep_paint.py pal [<出力.png>]     # 配色 3 案の一覧（前・斜め後ろ）
衣は灰の白で、縦の襞の暗い線と、裾へ向かって煤けて暗くなる段。肩掛けと袖口は煤の灰黒。焼け縁と手足は焦げた黒。
香炉は黒い鉄で、胴の窓（横の帯）は光らない鈍い橙。数珠は暗い赤、縄は麻。頭巾の穴は真っ暗で目は鈍い橙の点。
光る所は胸の V と背の焼け穴の燠だけ（中ほどが黄、外が橙）。三段の姿の絵は meshstage（暗く・燠の割れ目が増える）。
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402
import meshstage  # noqa: E402
from abfl_paint import _lv  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
PICK = 1

_C = {'dk': [(6, 4, 4), (12, 8, 8)],
      'ch': [(16, 12, 12), (26, 20, 18), (38, 30, 26), (50, 40, 34)],
      'ir': [(26, 26, 30), (38, 38, 44), (54, 54, 60), (72, 72, 78)],
      'rp': [(110, 92, 64), (136, 116, 82), (160, 138, 100), (182, 160, 120)],
      'eo': [(170, 96, 40), (196, 120, 54)]}

PALETTES = {
    1: dict(_C, name='1 灰の白の衣・煤の肩掛け・橙の燠',
            rb=[(132, 128, 122), (160, 156, 148), (186, 182, 174), (208, 204, 196)], fold=(110, 106, 100),
            mt=[(40, 38, 38), (54, 52, 50), (70, 68, 64), (86, 84, 80)],
            bd=[(90, 24, 22), (116, 36, 30), (140, 50, 40), (164, 66, 52)],
            em=[(255, 110, 30), (255, 180, 60), (255, 236, 140)]),
    2: dict(_C, name='2 黒い衣・赤茶の肩掛け・赤い燠',
            rb=[(40, 38, 40), (54, 52, 54), (70, 68, 70), (88, 86, 88)], fold=(28, 26, 28),
            mt=[(80, 40, 28), (102, 54, 38), (124, 70, 50), (146, 88, 64)],
            bd=[(160, 140, 100), (184, 164, 120), (204, 186, 140), (222, 206, 162)],
            em=[(230, 40, 20), (255, 100, 40), (255, 190, 110)]),
    3: dict(_C, name='3 生成りの衣・灰青の肩掛け・青白い燠',
            rb=[(170, 158, 130), (196, 184, 156), (218, 208, 182), (236, 228, 206)], fold=(146, 134, 108),
            mt=[(50, 60, 72), (66, 78, 92), (84, 98, 114), (104, 118, 136)],
            bd=[(60, 40, 90), (80, 54, 116), (100, 70, 140), (122, 90, 164)],
            em=[(90, 170, 255), (160, 210, 255), (230, 246, 255)]),
}


def _base(pal):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'rb'
        nm = p.name
        glow = np.zeros(k, bool)
        if mat == 'em':
            c = p.V.mean(0)
            r = np.hypot((X[:, 0] - c[0]) / max(0.4, np.ptp(p.V[:, 0]) / 2), (X[:, 1] - c[1]) / max(0.4, np.ptp(p.V[:, 1]) / 2))
            col = np.array(pal['em'])[np.where(r < 0.35, 2, np.where(r < 0.7, 1, 0))]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        ramp = pal[mat]
        lv = np.full(k, _lv(n, len(ramp), 0.0))
        if mat in ('dk', 'eo'):
            lv = np.zeros(k, int)
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        if mat == 'rb':
            if abs(n[1]) < 0.6:  # 縦の襞
                ang = np.arctan2(X[:, 2] - 0.2, X[:, 0])
                col[np.abs(((ang * 2.4) % 1.0) - 0.5) < 0.07] = np.array(pal['fold'])
            if nm in ('robe',) or nm.startswith('fray'):  # 裾へ向かって煤ける
                low = X[:, 1] < 3.0
                col[low] = np.array(ramp)[np.clip(lv[low] - 1, 0, 3)]
                col[X[:, 1] < 1.2] = np.array(pal['mt'][1])
        if mat == 'ir' and nm == 'censer':
            c = p.V.mean(0)
            win = (np.abs(X[:, 1] - c[1]) < 0.35) & (np.abs(((np.arctan2(X[:, 2] - c[2], X[:, 0] - c[0]) * 3 / np.pi) % 1.0) - 0.5) < 0.25)
            col[win] = np.array(pal['eo'][1])
        if mat == 'rp':
            tw = np.abs((((X[:, 0] + X[:, 1] + X[:, 2]) * 1.4) % 1.0) - 0.5) < 0.12
            col[tw] = np.array(ramp[0])
        if mat == 'bd':
            col[d < 0.15] = np.array(ramp[3])
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


TEX_STAGES = ('_s1', '_s2')
painter_for = meshstage.staged(_base, 'em', skip=('dk', 'eo', 'ch'))


def pal_sheet(out):
    import ekep_gen as G
    tiles = []
    F = G.build()
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, (512, 512))
        row = [K.render(F, yaw, pit, (300, 360), 6.4, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((-20, 5), (150, 10))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (610 * 3, 390), (20, 22, 30, 255))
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/ember_keeper_mesh_pal_1204.png'))
