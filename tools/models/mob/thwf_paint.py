# -*- coding: utf-8 -*-
"""雷狼のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/thwf_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め前・斜め後ろ）
体は青みの灰で、背は黒に近い鞍（境はジグザグ）。胸・腹・頬・顎は灰白。脇腹に雷のジグザグの淡い帯。
目は黄色（光らない）に黒い瞳。爪と牙は骨の白。鬣と尾の稲妻は根が黒で、先の 3 割が雷の黄（光る）。
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402
import skinkit as S  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
PICK = 1

PALETTES = {
    1: dict(name='1 青みの灰・黒い鞍・雷雲の襟と黄の稲妻',
            fu=[(40, 46, 60), (58, 66, 82), (80, 90, 108), (104, 114, 132), (130, 140, 158)],
            lt=[(130, 136, 148), (160, 166, 176), (190, 194, 202), (220, 224, 230)],
            bn=[(150, 142, 120), (196, 190, 170), (228, 224, 208), (246, 244, 234)],
            dk=[(14, 16, 22), (22, 24, 32), (32, 36, 46), (44, 48, 60)],
            cl=[(26, 28, 40), (40, 44, 60), (60, 66, 86), (86, 92, 114), (118, 124, 146), (150, 156, 176)],
            mn=[(18, 20, 28), (26, 30, 40), (36, 40, 54), (50, 56, 72)],
            eye=(250, 214, 60), pupil=(10, 10, 12), gl=(255, 220, 70), gl1=(255, 240, 140), gl2=(255, 252, 220)),
}
SK = None
FLOW = ['.......',
        '.##....',
        '...##..',
        '.......',
        '....##.',
        '......#',
        '.......']
PUFF = ['......',
        '.#....',
        '......',
        '...#..',
        '......',
        '......']


def prepare(parts):
    global SK
    SK = S.Skin(parts)


def painter_for(pal, stage=None):
    """12/04 夜 v2（形 D 雷雲の襟）: skinkit の滑らかな陰。毛は後ろへ流れる筋、背は黒い鞍（縁はギザギザ）、
    雲は上が明るく下が暗い塊・縁に濃い線・小さな照りの点、稲妻は全部光る（芯が白・縁が黄）。光るのは稲妻の 1 系統と目。"""
    def paint(p, X, n, d, fi):
        k = len(X)
        nm = p.name
        mat = p.mat if p.mat in pal else 'fu'
        glow = np.zeros(k, bool)
        if mat == 'mn':
            glow[:] = True
            lv = np.where(d < 0.25, 0, np.where(d < 0.5, 1, 2))
            return S.rgba(np.array([pal['gl'], pal['gl1'], pal['gl2']])[lv]), glow
        ramp = pal[mat]
        st = len(ramp)
        lv = SK.level(p, X, fi, st, bias=0.1, ao_w=1.4)
        u, v = S.tri_uv(X, n)
        if mat == 'cl':
            lv = np.where(S.tile(u, v, PUFF, 0.5), lv + 1, lv)
            lv = np.where(S.rim(d, 0.4), lv - 1.5, lv)
            return S.rgba(np.array(ramp)[S.q(lv, st)]), glow
        if mat == 'fu':
            lv = np.where(S.tile(u, v, FLOW, 0.4), lv - 1, lv)
        lv = np.where(S.rim(d, 0.3), lv - 1, lv)
        col = np.array(ramp)[S.q(lv, st)]
        if nm == 'torso':
            saddle_y = 16.2 + 0.5 * np.abs(((X[:, 2] * 0.7) % 2.0) - 1.0)
            sd = X[:, 1] > saddle_y
            col[sd] = np.array(pal['dk'])[S.q(lv[sd] - 1, 4)]
            bl = (X[:, 1] < 11.6) & (n[1] < -0.3)
            col[bl] = np.array(pal['lt'])[S.q(lv[bl], 4)]
        if nm == 'skull':
            for sg in (1, -1):
                if n[0] * sg > 0.2 and n[2] < 0.2:
                    e = np.hypot(X[:, 2] + 12.6, (X[:, 1] - 15.2) * 1.4)
                    col[e < 0.6] = np.array(pal['eye'])
                    glow |= e < 0.6
                    col[np.hypot(X[:, 2] + 12.7, (X[:, 1] - 15.2) * 1.4) < 0.25] = np.array(pal['pupil'])
        if nm == 'muzzle' and n[1] < -0.2:
            col[:] = np.array(pal['lt'][1])
        return S.rgba(col), glow
    return paint


def pal_sheet(out):
    import thwf_gen as G
    F = G.build()
    prepare(F)
    pal = PALETTES[PICK]
    atlas, glow, uvs = K.bake(F, painter_for(pal), 4.0, (512, 512))
    row = [K.render(F, yaw, pit, (360, 400), 11.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((-35, 12), (90, 5), (150, 16))]
    sheet = Image.new('RGBA', (1080, 430), (20, 22, 30, 255))
    ImageDraw.Draw(sheet).text((6, 4), pal['name'], fill=(230, 230, 230), font=ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 18))
    for j, im in enumerate(row):
        sheet.paste(im, (j * 360, 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    if sys.argv[1] == 'pal':
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/thunder_wolf_mesh_pal_1204.png'))
