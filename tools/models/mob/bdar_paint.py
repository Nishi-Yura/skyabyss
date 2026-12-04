# -*- coding: utf-8 -*-
"""野盗の弓手のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/bdar_paint.py pal [<出力.png>]     # 配色 3 案の一覧（前・後ろ）
笠は編み目（斜めの格子）と縁の暗い輪。首巻きは野盗の頭巾と同じ色（仲間の印）。外套は草色で裾が暗い。矢筒は革に縄の口、
矢羽は白と首巻きの色の交互。弓は木で節ごとに明暗、握りは革巻き、弦は明るい。脚絆は斜めの巻き。光る所はない。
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

_BASE = {
    'sk': [(150, 104, 80), (182, 132, 104), (208, 160, 128), (226, 186, 154)],
    'hr': [(30, 22, 18), (46, 34, 26), (62, 46, 36), (80, 60, 46)],
    'le': [(60, 38, 24), (84, 54, 34), (108, 72, 46), (134, 94, 62)],
    'rp': [(110, 92, 60), (142, 122, 84), (172, 152, 108), (198, 180, 134)],
    'wd': [(70, 46, 28), (98, 66, 40), (126, 88, 56), (154, 112, 74)],
    'bt': [(36, 26, 20), (52, 38, 28), (70, 52, 38), (92, 70, 52)],
    'bn': [(170, 160, 136), (200, 190, 166), (224, 216, 194), (240, 234, 216)],
    'sg': [(200, 196, 180), (220, 216, 200), (236, 232, 218), (248, 246, 236)],
    'dk': [(10, 8, 8), (24, 18, 16)],
}

PALETTES = {
    1: dict(_BASE, name='1 草色の外套・煤けた赤の首巻き・明るい笠',
            st=[(150, 124, 70), (184, 156, 92), (212, 186, 118), (232, 212, 148)],
            gr=[(30, 38, 22), (44, 54, 30), (60, 72, 40), (78, 92, 52)],
            rd=[(70, 30, 26), (96, 42, 36), (122, 58, 48), (148, 78, 64)],
            tn=[(70, 70, 66), (94, 94, 88), (120, 120, 112), (146, 146, 136)],
            sh=[(84, 80, 70), (110, 104, 92), (136, 130, 116), (160, 154, 140)],
            tr=[(40, 36, 34), (58, 52, 48), (78, 70, 64), (100, 90, 82)],
            wr=[(110, 100, 80), (138, 128, 104), (164, 154, 128), (188, 180, 152)],
            fe=[(200, 196, 184), (230, 226, 214)]),
    2: dict(_BASE, name='2 茶の外套・赤の首巻き・暗い笠',
            st=[(84, 66, 40), (110, 88, 54), (136, 110, 70), (160, 134, 90)],
            gr=[(64, 44, 28), (88, 62, 40), (112, 82, 54), (138, 104, 70)],
            rd=[(90, 24, 20), (124, 36, 30), (158, 54, 44), (190, 78, 62)],
            tn=[(52, 54, 50), (72, 74, 68), (94, 96, 88), (118, 120, 110)],
            sh=[(70, 66, 58), (94, 88, 78), (118, 112, 100), (142, 136, 122)],
            tr=[(52, 54, 50), (72, 74, 68), (94, 96, 88), (118, 120, 110)],
            wr=[(110, 100, 80), (138, 128, 104), (164, 154, 128), (188, 180, 152)],
            fe=[(200, 196, 184), (230, 226, 214)]),
    3: dict(_BASE, name='3 苔色の外套・藍の首巻き・明るい笠',
            st=[(150, 124, 70), (184, 156, 92), (212, 186, 118), (232, 212, 148)],
            gr=[(46, 58, 34), (64, 78, 46), (84, 100, 60), (106, 122, 76)],
            rd=[(38, 50, 70), (54, 70, 94), (74, 92, 118), (98, 118, 144)],
            tn=[(82, 54, 32), (110, 76, 46), (138, 100, 64), (164, 126, 86)],
            sh=[(120, 106, 84), (148, 132, 106), (174, 158, 130), (198, 184, 156)],
            tr=[(60, 50, 40), (82, 70, 56), (106, 92, 74), (130, 114, 94)],
            wr=[(110, 100, 80), (138, 128, 104), (164, 154, 128), (188, 180, 152)],
            fe=[(200, 196, 184), (230, 226, 214)]),
}


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'tn'
        ramp = pal[mat]
        nm = p.name
        glow = np.zeros(k, bool)
        if mat == 'dk':
            col = np.array(ramp)[np.where(d < 0.2, 1, 0)]
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        if mat == 'fe':  # 矢羽: 白と首巻きの色の交互
            i = int(nm[-1])
            col = np.tile(np.array(pal['rd'][2] if i == 1 else ramp[1]), (k, 1))
            col[d < 0.15] = np.array(ramp[0])
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        lv = SK.level(p, X, fi, len(ramp), bias=0.15, ao_w=1.4)
        lv = np.where(S.rim(d, 0.2), lv + 0.8, lv)
        if nm.startswith('fringe'):  # 藁の簾: 縦の藁の筋、先へ暗く
            y0, y1 = p.V[:, 1].min(), p.V[:, 1].max()
            t = (y1 - X[:, 1]) / max(y1 - y0, 1e-6)
            lv = lv - t * 1.4
            lv = np.where(((X[:, 0] + X[:, 2]) * 2.6) % 1.0 < 0.3, lv - 1, lv)
            col = np.array(ramp)[S.q(lv, len(ramp))]
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        if mat == 'sk' and nm == 'face':
            lv = lv - 1.6  # 笠の影
        if mat == 'st':
            lv = np.where((((X[:, 0] + X[:, 2]) * 1.4) % 1.0 < 0.22) | (((X[:, 0] - X[:, 2]) * 1.4) % 1.0 < 0.22), lv - 1, lv)  # 編み目
            r = np.hypot(X[:, 0], X[:, 2])
            lv = np.where(r > r.max() - 0.6, 0, lv)  # 縁の輪
        if mat == 'gr':
            lv = np.where(X[:, 1] < p.V[:, 1].min() + 0.8, lv - 1, lv)  # 裾
            lv = np.where((X[:, 0] * 2.0) % 2.0 < 0.25, lv - 1, lv)  # 縦の折り目
        if mat in ('wr', 'rp'):
            lv = np.where(((X[:, 0] + X[:, 1] * 1.4 + X[:, 2]) % 1.0) < 0.3, lv - 1, lv)  # 斜めの巻き
        if mat == 'le':
            if nm == 'bow_grip':
                lv = np.where(((X[:, 2] + X[:, 1] * 0.8) % 0.8) < 0.25, lv - 1, lv)
            else:
                lv = np.where((d > 0.25) & (d < 0.45), lv - 1, lv)  # 縫い目
        if mat == 'wd' and nm.startswith('bow'):
            seg = np.floor(np.abs(X[:, 2] + 0.4) / 2.6)
            lv = np.where(seg % 2 == 0, lv, lv - 1)  # 節ごとの明暗
        if mat == 'tn':
            lv = np.where((d > 0.25) & (d < 0.5), lv - 1, lv)
        if mat == 'sk' and nm == 'face':
            beard = (X[:, 1] < 26.2) & (n[2] < -0.2)
            col_b = beard  # 無精ひげ
        col = np.array(ramp)[S.q(lv, len(ramp))]
        if mat == 'sk' and nm == 'face':
            col[col_b & (((X[:, 0] * 3).round() + (X[:, 1] * 3).round()) % 2 == 0)] = np.array(pal['hr'][2])
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import bdar_gen as G
    tiles = []
    F = G.build()
    prepare(F)
    for key, pal in [(PICK, PALETTES[PICK])]:
        atlas, glow, uvs = K.bake(F, painter_for(pal), 4.0, (1024, 1024))
        row = [K.render(F, yaw, 10, (360, 400), 9.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw in (-30, 150)]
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/bandit_archer_mesh_pal_1204.png'))
