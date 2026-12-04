# -*- coding: utf-8 -*-
"""苔石の丸獣のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/mrol_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め前・斜め後ろ）
甲は温かい灰の石で、帯の縁は明るい線、帯の裾は暗い線、面に小さな欠けの点。苔は黄緑で縁が暗い。小花は白で真ん中が黄。
顔・脚は砂色、芯（腹）はもう少し明るい砂色。目は頭の左右に黒い点と白い照り。鼻は桃色。爪は骨の白。光る所はない。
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

ROOT = Path(__file__).resolve().parents[3]
PICK = 1

PALETTES = {
    1: dict(name='1 温かい灰の石・黄緑の苔・砂色',
            st=[(52, 48, 46), (76, 70, 64), (100, 92, 84), (124, 116, 104), (150, 142, 128), (178, 170, 154)],
            ms=[(48, 72, 30), (74, 102, 36), (100, 132, 46), (128, 160, 60), (160, 190, 80)],
            fl=[(230, 230, 224), (250, 250, 246)], fc=(240, 200, 60),
            sk=[(150, 124, 92), (176, 148, 112), (198, 172, 134), (218, 194, 156)],
            bl=[(176, 156, 124), (198, 178, 146), (218, 200, 168), (234, 218, 188)],
            ns=[(200, 120, 130), (226, 150, 160)], dk=(24, 20, 18),
            bn=[(200, 194, 176), (222, 216, 200), (238, 234, 222), (250, 248, 240)]),
}


CRACK = ['......',
         '..#...',
         '...#..',
         '...#..',
         '..#...',
         '......']
TUFT = ['.....',
        '.#...',
        '.....',
        '...#.',
        '.....']
FUR = ['....',
       '.#..',
       '....',
       '....']


def prepare(parts):
    global SK
    SK = S.Skin(parts)


def painter_for(pal, stage=None):
    """12/04 夜 v2（形 E 苔むした岩の塊）: skinkit の滑らかな陰の段。岩は稜が明るく、割れ目の筋、上を向いた面に苔が這い上がる。"""
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'st'
        nm = p.name
        glow = np.zeros(k, bool)
        if mat in ('fl', 'ns'):
            c = p.V.mean(0)
            r = np.linalg.norm(X - c, axis=1)
            col = np.array(pal[mat])[np.where(r < 0.3, 1, 0)]
            if mat == 'fl':
                col[r < 0.22] = np.array(pal['fc'])
            return S.rgba(col), glow
        ramp = pal[mat]
        st = len(ramp)
        lv = SK.level(p, X, fi, st, bias=0.1, ao_w=1.5)
        u, v = S.tri_uv(X, n)
        if mat == 'st':
            lv = np.where(S.rim(d, 0.4), lv + 1.2, lv)  # 岩の稜の照り
            lv = np.where(S.tile(u, v, CRACK, 0.6), lv - 2, lv)
            col = np.array(ramp)[S.q(lv, st)]
            if p.bone.startswith('shell'):
                # 上を向いた面へ苔が這い上がる（縁は段々）
                up = (n[1] + 0.12 * ((np.floor(u * 2) + np.floor(v * 2)) % 3)) > 0.62
                mlv = SK.level(p, X, fi, len(pal['ms']), bias=0.1)
                col[up] = np.array(pal['ms'])[S.q(mlv[up] - 0.5, len(pal['ms']))]
            return S.rgba(col), glow
        if mat == 'ms':
            lv = np.where(S.tile(u, v, TUFT, 0.5), lv + 1, lv)
            lv = np.where(S.rim(d, 0.35), lv - 1, lv)
        elif mat in ('sk', 'bl'):
            lv = np.where(S.tile(u, v, FUR, 0.5), lv - 1, lv)
            lv = np.where(S.rim(d, 0.4), lv - 1, lv)
        elif mat == 'bn':
            tip = np.linalg.norm(X - p.V[-1], axis=1) < 0.5
            lv = np.where(tip, 0, lv)
        col = np.array(ramp)[S.q(lv, st)]
        if nm == 'head_main':
            for sd in (-1, 1):
                side = n[:, 0] * sd > 0.35 if n.ndim == 2 else (n[0] * sd > 0.35)
                r = np.hypot(X[:, 1] - 5.8, X[:, 2] + 7.0)
                eye = (r < 0.55) & (np.sign(X[:, 0]) == sd)
                if np.ndim(side) == 0 and not side:
                    continue
                col[eye] = np.array(pal['dk'])
                col[eye & (np.hypot(X[:, 1] - 6.0, X[:, 2] + 7.15) < 0.18)] = np.array(pal['fl'][1])
        return S.rgba(col), glow
    return paint


def pal_sheet(out):
    import mrol_gen as G
    F = G.build()
    prepare(F)
    pal = PALETTES[PICK]
    atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, (512, 512))
    row = [K.render(F, yaw, pit, (360, 400), 13.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((-35, 15), (90, 5), (160, 25))]
    sheet = Image.new('RGBA', (1080, 430), (20, 22, 30, 255))
    ImageDraw.Draw(sheet).text((6, 4), pal['name'], fill=(230, 230, 230), font=ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 18))
    for j, im in enumerate(row):
        sheet.paste(im, (j * 360, 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    if sys.argv[1] == 'pal':
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/moss_roller_mesh_pal_1204.png'))
