# -*- coding: utf-8 -*-
"""野盗の頭目のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/bdch_paint.py pal [<出力.png>]     # 配色 3 案の一覧（前・後ろ）
兜と胸の鉄板は古い鉄で縁が明るく、錆の点。角は骨色で根元が暗い（折れた右は割れ口が白い）。岩殻は灰の岩で層の筋と苔。
毛皮は毛並みの縦筋で先が明るい。腰帯は野盗の頭巾と同じ赤（頭目の印）。斧は刃が明るく、刃と頬の境に暗い線。光る所はない。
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
PICK = 3

_BASE = {
    'sk': [(140, 94, 70), (172, 122, 94), (198, 150, 118), (218, 176, 144)],
    'hr': [(46, 30, 22), (66, 44, 32), (88, 60, 44), (112, 78, 58)],
    'le': [(60, 38, 24), (84, 54, 34), (108, 72, 46), (134, 94, 62)],
    'wd': [(70, 46, 28), (98, 66, 40), (126, 88, 56), (154, 112, 74)],
    'bt': [(36, 26, 20), (52, 38, 28), (70, 52, 38), (92, 70, 52)],
    'bn': [(150, 136, 110), (184, 170, 140), (212, 200, 170), (234, 226, 200)],
    'mt': [(70, 72, 76), (110, 112, 116), (156, 158, 162), (204, 206, 210)],
    'rust': (128, 70, 40), 'moss': (70, 92, 50),
    'dk': [(10, 8, 8), (24, 18, 16)],
}

PALETTES = {
    1: dict(_BASE, name='1 黒い鉄・灰の岩殻・灰色の狼・赤の腰帯',
            ir=[(30, 30, 34), (48, 48, 54), (70, 70, 78), (104, 104, 112)],
            rk=[(70, 68, 64), (96, 92, 86), (124, 120, 112), (152, 148, 138)],
            fr=[(70, 66, 60), (100, 96, 88), (134, 128, 118), (170, 164, 152)],
            rd=[(90, 24, 20), (124, 36, 30), (158, 54, 44), (190, 78, 62)],
            tn=[(70, 70, 66), (94, 94, 88), (120, 120, 112), (146, 146, 136)],
            tr=[(40, 36, 34), (58, 52, 48), (78, 70, 64), (100, 90, 82)]),
    2: dict(_BASE, name='2 錆びた鉄・茶の岩殻・茶の狼・赤の腰帯',
            ir=[(60, 34, 24), (86, 50, 34), (114, 70, 48), (150, 98, 70)],
            rk=[(84, 66, 48), (112, 90, 66), (140, 116, 88), (168, 144, 112)],
            fr=[(66, 46, 30), (94, 68, 46), (124, 94, 66), (156, 124, 92)],
            rd=[(90, 24, 20), (124, 36, 30), (158, 54, 44), (190, 78, 62)],
            tn=[(52, 54, 50), (72, 74, 68), (94, 96, 88), (118, 120, 110)],
            tr=[(52, 54, 50), (72, 74, 68), (94, 96, 88), (118, 120, 110)]),
    3: dict(_BASE, name='3 青黒い鉄・青灰の岩殻・白い狼・赤の腰帯',
            ir=[(20, 24, 34), (34, 40, 54), (54, 62, 80), (90, 100, 120)],
            rk=[(64, 72, 84), (88, 98, 112), (114, 124, 138), (142, 152, 166)],
            fr=[(150, 150, 146), (184, 184, 178), (212, 212, 206), (236, 236, 230)],
            rd=[(90, 24, 20), (124, 36, 30), (158, 54, 44), (190, 78, 62)],
            tn=[(82, 54, 32), (110, 76, 46), (138, 100, 64), (164, 126, 86)],
            tr=[(60, 50, 40), (82, 70, 56), (106, 92, 74), (130, 114, 94)]),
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
        lv = SK.level(p, X, fi, len(ramp), bias=0.15, ao_w=1.3)
        lv = np.where(S.rim(d, 0.2), lv + 0.8, lv)
        spot = {}
        if mat == 'ir':
            lv = np.where(d < 0.25, len(ramp) - 1, lv)  # 縁の明るい線
            spot['rust'] = ((np.round(X[:, 0] * 2) + np.round(X[:, 1] * 2) + np.round(X[:, 2] * 2)) % 23 == 0) & (d > 0.3)
        if mat == 'bn':
            base = p.V[:, 1].min()
            lv = np.where(X[:, 1] < base + 1.0, lv - 1, lv)
            if nm == 'horn_r':
                tipx = p.V[:, 0].min()
                lv = np.where(X[:, 0] < tipx + 0.5, 3, lv)  # 折れ口
        if mat == 'rk':
            lv = np.where((X[:, 1] * 1.6) % 1.0 < 0.2, lv - 1, lv)  # 層の筋
            spot['moss'] = (n[1] > 0.6) & (((np.round(X[:, 0] * 1.5) + np.round(X[:, 2] * 1.5)) % 3) == 0)
        if mat == 'fr':
            lv = np.where(((X[:, 0] + X[:, 2]) * 2.2) % 1.0 < 0.3, lv - 1, lv)  # 毛並み
            lv = np.where(X[:, 1] < p.V[:, 1].min() + 0.6, lv + 1, lv)
        if mat == 'rd':
            lv = np.where((d > 0.25) & (d < 0.45), lv - 1, lv)
            if nm == 'banner' or nm.startswith('tail'):  # 旗: 縦の糸目・下へ暗く・裾のほつれ
                lv = np.where((X[:, 0] * 2.0) % 1.0 < 0.15, lv - 1, lv)
                lv = np.where(X[:, 1] < p.V[:, 1].min() + 0.6, lv - 1.5, lv)
        if mat == 'le':
            lv = np.where((d > 0.25) & (d < 0.45), lv - 1, lv)
            if nm == 'haft_wrap' or nm.endswith('_wrap'):
                lv = np.where(((X[:, 2] + X[:, 1]) % 0.9) < 0.28, lv - 1, lv)
        if mat == 'mt':
            lv = np.where(d < 0.3, 3, lv)  # 刃先
        if mat == 'tn':
            lv = np.where((d > 0.25) & (d < 0.5), lv - 1, lv)
        if mat == 'hr':
            lv = np.where((X[:, 0] * 2.5) % 1.0 < 0.3, lv - 1, lv)  # ひげの筋
        col = np.array(ramp)[S.q(lv, len(ramp))]
        if nm == 'banner' and abs(n[2]) > 0.5:  # 頭目の印: 白い輪に斜めの切り傷
            q = np.hypot(X[:, 0] + 1.6, X[:, 1] - 38.0)
            mark = ((q < 1.7) & (q > 1.1)) | ((np.abs((X[:, 0] + 1.6) + (X[:, 1] - 38.0)) < 0.35) & (q < 2.2))
            col[mark] = np.array(pal['bn'][2])
        for key, m in spot.items():
            col[m] = np.array(pal[key])
        if mat == 'ir' and nm == 'axe_blade':
            col[X[:, 2] < p.V[:, 2].min() + 0.4] = np.array(pal['dk'][1])  # 刃と頬の境
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import bdch_gen as G
    tiles = []
    F = G.build()
    prepare(F)
    for key, pal in [(PICK, PALETTES[PICK])]:
        atlas, glow, uvs = K.bake(F, painter_for(pal), 4.0, (1024, 1024))
        row = [K.render(F, yaw, 10, (360, 400), 7.8, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw in (-30, 150)]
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/bandit_chief_mesh_pal_1204.png'))
