# -*- coding: utf-8 -*-
"""鞴の小鬼のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/bimp_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め・後ろ）
肌は煤けた赤茶で腹が明るく、背と頭の上に煤の斑。前掛け・蛇腹・負い紐は焦げ茶の革で縫い目。鞴の板は木目（横の筋）、筒と棒は黒い鉄で縁が明るく、
筒の口の内側は熱で赤い輪。歯・爪・角は骨の白、目は黄（光らない）。光る所は筒の口の熾と火掻き棒の焼けた鉤だけ。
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

_C = {
    'lt': [(50, 32, 22), (72, 48, 32), (96, 66, 44), (122, 88, 60)],
    'wd': [(84, 56, 32), (112, 78, 46), (140, 100, 62), (166, 124, 80)],
    'fe': [(28, 28, 32), (44, 44, 50), (64, 64, 72), (100, 100, 110)],
    'bn': [(170, 160, 136), (200, 190, 166), (224, 216, 194), (240, 234, 216)],
    'ey': [(220, 180, 40), (250, 220, 90)],
    'dk': [(12, 6, 4), (30, 12, 8)],
    'heat': (150, 50, 24),
    'gl': [(255, 110, 24), (255, 170, 60), (255, 230, 140)],
    'ht': [(255, 90, 30), (255, 150, 60), (255, 210, 120)],
}

PALETTES = {
    1: dict(_C, name='1 煤けた赤茶の肌・焦げ茶の革・黒い鉄',
            sk=[(96, 44, 32), (128, 62, 44), (160, 84, 60), (188, 110, 82)],
            bl=[(170, 110, 80), (196, 136, 104), (216, 160, 128), (232, 184, 152)], soot=(54, 30, 26)),
    2: dict(_C, name='2 灰色の肌・赤い革・黒い鉄',
            sk=[(70, 70, 74), (96, 96, 100), (124, 124, 128), (150, 150, 154)],
            bl=[(140, 136, 130), (166, 162, 156), (190, 186, 180), (212, 208, 200)], soot=(36, 36, 40),
            lt=[(80, 26, 20), (108, 38, 28), (136, 54, 40), (162, 74, 56)]),
    3: dict(_C, name='3 黄土の肌・焦げ茶の革・銅の筒',
            sk=[(130, 92, 46), (164, 120, 64), (192, 148, 86), (216, 176, 112)],
            bl=[(196, 164, 110), (218, 190, 140), (234, 212, 168), (246, 232, 196)], soot=(70, 50, 30),
            fe=[(90, 46, 26), (128, 70, 40), (166, 98, 58), (204, 134, 86)]),
}


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'sk'
        ramp = pal[mat]
        nm = p.name
        glow = np.zeros(k, bool)
        if mat in ('gl', 'ht'):
            if mat == 'gl':
                col = np.array(ramp)[np.where(d < 0.3, 1, 2)]
            else:
                zs = X[:, 2]
                col = np.array(ramp)[np.where(zs < -20.6, 2, np.where(zs < -20.0, 1, 0))]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        if mat in ('dk', 'ey'):
            col = np.array(ramp)[np.where(d < 0.2, 1, 0)]
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        lv = np.full(k, _lv(n, len(ramp), 0.0))
        lv = np.where(d < 0.2, lv + 1, lv)
        if mat == 'lt':
            lv = np.where((d > 0.25) & (d < 0.45), lv - 1, lv)  # 縫い目
        if mat == 'wd':
            lv = np.where((X[:, 1] * 1.3) % 1.0 < 0.2, lv - 1, lv)  # 木目
        if mat == 'fe':
            lv = np.where(d < 0.22, len(ramp) - 1, lv)
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        if mat == 'sk':
            soot = (n[1] > 0.4) & (((np.round(X[:, 0] * 1.2) + np.round(X[:, 2] * 1.2)) % 3) == 0)
            col[soot] = np.array(pal['soot'])
        if mat == 'fe' and nm == 'pipe_mouth':
            ring = X[:, 2] < p.V[:, 2].min() + 0.5
            col[ring & (d > 0.15)] = np.array(pal['heat'])
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import bimp_gen as G
    tiles = []
    F = G.build()
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 4.0, (1024, 1024))
        row = [K.render(F, yaw, pit, (360, 400), 9.6, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((-30, 10), (150, 10))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (730 * 3, 430), (20, 22, 30, 255))
    dr = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 18)
    for i, (nm, row) in enumerate(tiles):
        dr.text((i * 730 + 6, 4), nm, fill=(230, 230, 230), font=font)
        for j, im in enumerate(row):
            sheet.paste(im, (i * 730 + j * 360, 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    if sys.argv[1] == 'pal':
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/bellows_imp_mesh_pal_1204.png'))
