# -*- coding: utf-8 -*-
"""野盗のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/bndt_paint.py pal [<出力.png>]     # 配色 3 案の一覧（前・後ろ）
頭巾は布で、両脇に色の違う継ぎ当てと後ろの縫い目。覆面は横の皺。胴着は縁の縫い目と背の継ぎ当て。縄はより目。袖口はほつれ（暗い段）。
左の眉に古傷。鉈は刃が明るく峰が暗く、刃こぼれ（刃の縁の欠け）と錆の点、柄は革巻き。光る所はない。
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
PICK = 2

PALETTES = {
    1: {'name': '1 焦げ茶の頭巾・墨の覆面・革の胴着',
        'cl': [(56, 40, 30), (78, 58, 42), (102, 78, 58), (128, 100, 76)],
        'patch': (98, 92, 60),
        'ms': [(30, 30, 34), (46, 46, 52), (64, 64, 72), (84, 84, 94)],
        'tn': [(82, 54, 32), (110, 76, 46), (138, 100, 64), (164, 126, 86)],
        'rp': [(110, 92, 60), (142, 122, 84), (172, 152, 108), (198, 180, 134)],
        'sk': [(150, 104, 80), (182, 132, 104), (208, 160, 128), (226, 186, 154)],
        'tr': [(52, 54, 50), (72, 74, 68), (94, 96, 88), (118, 120, 110)],
        'bt': [(36, 26, 20), (52, 38, 28), (70, 52, 38), (92, 70, 52)],
        'le': [(60, 38, 24), (84, 54, 34), (108, 72, 46), (134, 94, 62)],
        'mt': [(96, 98, 104), (140, 142, 148), (180, 182, 188), (222, 224, 228)],
        'rust': (128, 70, 40),
        'st': [(150, 124, 70), (184, 156, 92), (212, 186, 118), (232, 212, 148)],
        'fr': [(70, 58, 46), (98, 84, 68), (128, 112, 92), (158, 142, 118)],
        'dk': [(10, 8, 8), (24, 18, 16)]},
    2: {'name': '2 煤けた赤の頭巾・黒の覆面・灰の胴着',
        'cl': [(70, 30, 26), (96, 42, 36), (122, 58, 48), (148, 78, 64)],
        'patch': (60, 60, 64),
        'ms': [(20, 20, 22), (34, 34, 38), (50, 50, 56), (68, 68, 76)],
        'tn': [(70, 70, 66), (94, 94, 88), (120, 120, 112), (146, 146, 136)],
        'rp': [(110, 92, 60), (142, 122, 84), (172, 152, 108), (198, 180, 134)],
        'sk': [(150, 104, 80), (182, 132, 104), (208, 160, 128), (226, 186, 154)],
        'tr': [(40, 36, 34), (58, 52, 48), (78, 70, 64), (100, 90, 82)],
        'bt': [(36, 26, 20), (52, 38, 28), (70, 52, 38), (92, 70, 52)],
        'le': [(60, 38, 24), (84, 54, 34), (108, 72, 46), (134, 94, 62)],
        'mt': [(96, 98, 104), (140, 142, 148), (180, 182, 188), (222, 224, 228)],
        'rust': (128, 70, 40),
        'st': [(150, 124, 70), (184, 156, 92), (212, 186, 118), (232, 212, 148)],
        'fr': [(70, 58, 46), (98, 84, 68), (128, 112, 92), (158, 142, 118)],
        'dk': [(10, 8, 8), (24, 18, 16)]},
    3: {'name': '3 色褪せた藍の頭巾・生成りの覆面・茶の胴着',
        'cl': [(38, 50, 70), (54, 70, 94), (74, 92, 118), (98, 118, 144)],
        'patch': (120, 96, 60),
        'ms': [(150, 142, 124), (180, 172, 152), (206, 198, 178), (226, 220, 202)],
        'tn': [(82, 54, 32), (110, 76, 46), (138, 100, 64), (164, 126, 86)],
        'rp': [(110, 92, 60), (142, 122, 84), (172, 152, 108), (198, 180, 134)],
        'sk': [(150, 104, 80), (182, 132, 104), (208, 160, 128), (226, 186, 154)],
        'tr': [(60, 50, 40), (82, 70, 56), (106, 92, 74), (130, 114, 94)],
        'bt': [(36, 26, 20), (52, 38, 28), (70, 52, 38), (92, 70, 52)],
        'le': [(60, 38, 24), (84, 54, 34), (108, 72, 46), (134, 94, 62)],
        'mt': [(96, 98, 104), (140, 142, 148), (180, 182, 188), (222, 224, 228)],
        'rust': (128, 70, 40),
        'st': [(150, 124, 70), (184, 156, 92), (212, 186, 118), (232, 212, 148)],
        'fr': [(70, 58, 46), (98, 84, 68), (128, 112, 92), (158, 142, 118)],
        'dk': [(10, 8, 8), (24, 18, 16)]},
}


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'cl'
        ramp = pal[mat]
        nm = p.name
        glow = np.zeros(k, bool)
        if mat == 'dk':
            col = np.array(ramp)[np.where(d < 0.2, 1, 0)]
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        lv = SK.level(p, X, fi, len(ramp), bias=0.15, ao_w=1.3)
        lv = np.where(S.rim(d, 0.2), lv + 0.8, lv)
        if nm.startswith('rag') or nm.startswith('cape'):  # 千切れた布: 先へ暗く、縦の糸の筋と先のほつれ
            y0, y1 = p.V[:, 1].min(), p.V[:, 1].max()
            t = (y1 - X[:, 1]) / max(y1 - y0, 1e-6)
            lv = lv - t * 1.2
            lv = np.where(((X[:, 0] * 2.2) % 1.0) < 0.18, lv - 1, lv)
            lv = np.where((t > 0.8) & ((np.round(X[:, 0] * 3 + X[:, 2] * 3) % 2) == 0), lv - 2, lv)
        extra = {}
        if mat == 'cl':
            if nm == 'hood':
                side = (np.abs(X[:, 0]) > 2.4) & (X[:, 1] > 27.2) & (X[:, 1] < 29.6) & (X[:, 2] > -1.0) & (X[:, 2] < 1.6)
                extra['patch'] = side  # 両脇の継ぎ当て
                lv = np.where((np.abs(X[:, 0]) < 0.18) & (X[:, 2] > 0.8), lv - 1, lv)  # 後ろの縫い目
            if nm.endswith('_lo'):
                fray = (np.abs(X[:, 1] - (p.V[:, 1].min() + 0.5)) < 0.35) & ((np.round(X[:, 0] * 3 + X[:, 2] * 3) % 2) == 0)
                lv = np.where(fray, lv - 2, lv)  # 袖口のほつれ
        if mat == 'ms':
            lv = np.where((X[:, 1] % 0.9) < 0.22, lv - 1, lv)  # 覆面の皺
        if mat == 'tn':
            lv = np.where((d > 0.25) & (d < 0.5), lv - 1, lv)  # 縁の縫い目
            if nm == 'torso':
                extra['patch'] = (X[:, 2] > 1.6) & (np.abs(X[:, 0] - 1.2) < 1.3) & (np.abs(X[:, 1] - 18.0) < 1.4)  # 背の継ぎ当て
            if nm.startswith('skirt'):
                rag = (X[:, 1] < 9.4) & ((np.round(X[:, 0] * 1.3) % 2) == 0)
                lv = np.where(rag, lv - 2, lv)  # 裾の破れ
        if mat == 'rp':
            lv = np.where(((X[:, 0] + X[:, 1] * 1.5) % 0.9) < 0.3, lv - 1, lv)  # より目
        if mat == 'sk' and nm == 'face':
            extra['scar'] = (np.abs(X[:, 0] - 1.2 - (X[:, 1] - 28.6) * 0.6) < 0.14) & (np.abs(X[:, 1] - 28.6) < 0.7) & (n[2] < -0.4)  # 左の眉の古傷
        if mat == 'le':
            lv = np.where(((X[:, 2] + X[:, 1] * 0.8) % 0.8) < 0.25, lv - 1, lv)  # 革巻き
        if mat == 'mt':
            spine = X[:, 1] > p.V[:, 1].max() - 0.35
            lv = np.where(spine, 0, lv)  # 峰
            edge = X[:, 1] < p.V[:, 1].min() + 0.35
            lv = np.where(edge, 3, lv)
            chip = edge & ((np.round(X[:, 2] * 1.2) % 4) == 0)
            lv = np.where(chip, 1, lv)  # 刃こぼれ
            extra['rust'] = ((np.round(X[:, 2] * 2.0) + np.round(X[:, 1] * 2.0)) % 19 == 0) & ~edge & ~spine
        col = np.array(ramp)[S.q(lv, len(ramp))]
        if 'patch' in extra:
            col[extra['patch']] = (col[extra['patch']] * 0.4 + np.array(pal['patch']) * 0.6).astype(int)
        if 'scar' in extra:
            col[extra['scar']] = np.array(ramp[0])
        if 'rust' in extra:
            col[extra['rust']] = np.array(pal['rust'])
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import bndt_gen as G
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/bandit_mesh_pal_1204.png'))
