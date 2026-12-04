# -*- coding: utf-8 -*-
"""潮だまり貝のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/tpcl_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め前・斜め後ろ）
殻は灰青で、蝶番から広がる成長の輪（暗い帯）と放射の肋（明るい線）。縁と歯は生成り。
身は青緑で縁が明るく、紫の斑。真珠は淡い桃白で光る。藤壺は白で頂に暗い穴。海藻は茶緑で中に明るい筋。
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
HINGE = np.array((0.0, 4.0, 4.6))

PALETTES = {
    1: dict(name='1 灰青の殻・生成りの肋と縁・青緑の身と目の列・桃白の真珠',
            sh=[(46, 56, 74), (64, 76, 96), (86, 100, 122), (112, 126, 148), (146, 160, 180)],
            ed=[(150, 140, 114), (180, 170, 142), (206, 196, 170), (228, 220, 198), (244, 240, 226)],
            ml=[(24, 84, 90), (36, 110, 114), (54, 138, 138), (86, 170, 164), (130, 204, 192)],
            bc=[(150, 150, 144), (180, 180, 172), (206, 206, 198), (226, 226, 220), (242, 242, 238)],
            sw=[(48, 56, 26), (62, 72, 34), (80, 92, 44), (100, 114, 56), (128, 140, 72)],
            spot=(104, 70, 140), eye=(14, 30, 60), eye2=(150, 200, 255), dark=(20, 22, 28), gl=(255, 228, 236), gl2=(255, 255, 255)),
}


def _rgba(col):
    return np.concatenate([col, np.full((len(col), 1), 255)], 1).astype(np.uint8)


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        nm = p.name
        if p.mat == 'gl':
            col = np.tile(np.array(pal['gl']), (k, 1))
            col[(n[1] > 0.5) & (n[2] < 0.0)] = np.array(pal['gl2'])
            return _rgba(col), np.ones(k, bool)
        mat = p.mat if p.mat in pal else 'sh'
        ramp = pal[mat]
        lv = SK.level(p, X, fi, len(ramp), bias=0.1, ao_w=1.2)
        lv = np.where(S.rim(d, 0.35), lv + 0.7, lv)
        col = np.array(ramp)[S.q(lv, len(ramp))]
        r = np.hypot(X[:, 0] - HINGE[0], X[:, 2] - HINGE[2])
        a = np.degrees(np.arctan2(X[:, 0], -(X[:, 2] - HINGE[2])))
        if nm in ('shell_up', 'shell_lo', 'tier2'):
            col[np.abs((r % 1.9) - 0.95) < 0.16] = np.array(ramp[0])  # 育ちの輪（同心の線）
            if nm == 'shell_lo':  # 下の殻は放射の帯を明暗交互に（上の肋と揃う）
                band = (np.floor((a + 126.0) / 28.0) % 2 == 0) & (r > 2.4)
                col[band] = np.array(ramp)[np.clip(S.q(lv, len(ramp)) + 1, 0, len(ramp) - 1)][band]
        if nm.startswith('rib'):
            col[d < 0.12] = np.array(ramp[0])
            col[np.abs((r % 1.9) - 0.95) < 0.16] = np.array(ramp[1])
        if nm.startswith('ear'):
            col[np.abs((X[:, 2] % 0.9) - 0.45) < 0.12] = np.array(ramp[0])  # 耳の細い筋
        if mat == 'ml':
            col[d < 0.12] = np.array(ramp[4])
            # 外套膜の縁に並ぶ小さな目（帆立の目の列）
            rr = np.hypot(X[:, 0], X[:, 2] + 0.6)
            ring = (rr > 4.6) & (rr < 5.8)
            ang = np.degrees(np.arctan2(X[:, 0], X[:, 2] + 0.6))
            eye = ring & (np.abs(((ang + 180.0) % 22.0) - 11.0) < 3.2) & (np.abs(rr - 5.2) < 0.4)
            col[eye] = np.array(pal['eye'])
            col[eye & (np.abs(((ang + 180.0) % 22.0) - 11.0) < 1.1) & (np.abs(rr - 5.2) < 0.15)] = np.array(pal['eye2'])
        if mat == 'bc' and n[1] > 0.6:
            col[:] = np.array(pal['dark'])
        if mat == 'sw':
            col[d > 0.3] = np.array(ramp[4])
        return _rgba(col), np.zeros(k, bool)
    return paint


def pal_sheet(out):
    import tpcl_gen as G
    tiles = []
    F = G.build()
    prepare(F)
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 6.0, (512, 512))
        row = [K.render(F, yaw, pit, (300, 220), 17.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((-30, -25), (150, -25))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (610 * 3, 250), (20, 22, 30, 255))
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/tidepool_clam_mesh_pal_1204.png'))
