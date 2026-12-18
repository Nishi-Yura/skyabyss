# -*- coding: utf-8 -*-
"""真珠背の海獺のメッシュの絵（12/04 夜 v2: skinkit の肌。形 D = 背を覆う大きな二枚貝）。

  python -I tools/models/mob/pott_paint.py pal [<出力.png>]
毛は濡れた焦げ茶の滑らかな陰 5 段（影は紺がかる）、後ろへ流れる濡れ毛の筋（体の向きに長い線の繰り返し）。胸と口もとは生成り。
貝の外は砂色: 蝶番から放射する畝（暗い線と明るい稜の組）と、蝶番を中心にした成長の輪（2 本）、縁は濃い線。
貝の内（体の側を向く面と上の殻の裏）は真珠層: 桃と青の帯が蝶番からの距離で交互に替わる。
大きな真珠は光る（白・縁は青白・左上に照り）。小さな真珠は光らない。水かきは暗い茶で指の筋。光るのは真珠の 1 つだけ。
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402
import skinkit as S  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
PICK = 1
SK = None
HINGE = np.array([0.0, 8.2, 4.72])  # gen の D の蝶番（c + (0, 0, rz * 0.95)）

PALETTES = {
    1: {'name': '1 濡れた焦げ茶・砂色の貝・桃と青の真珠層',
        'fu': [(22, 16, 22), (40, 28, 30), (62, 44, 38), (86, 62, 48), (112, 84, 62)],
        'cr': [(142, 122, 100), (186, 168, 138), (214, 200, 172), (236, 226, 204)],
        'sh': [(70, 60, 56), (108, 98, 86), (144, 134, 116), (176, 166, 148), (204, 196, 180), (226, 220, 206)],
        'nac': [(214, 170, 186), (238, 204, 214), (170, 196, 226), (206, 226, 244)],
        'pr': [(170, 166, 178), (226, 222, 228), (248, 246, 250)],
        'wb': [(26, 18, 18), (44, 32, 28), (62, 46, 38), (80, 60, 48)],
        'dk': [(10, 8, 8), (30, 24, 22)],
        'gl': [(180, 200, 240), (236, 240, 252), (255, 255, 255)]},
}

WET = ['........',
       '........',
       '.####...',
       '........',
       '........',
       '....###.',
       '........',
       '........']


def prepare(parts):
    global SK
    SK = S.Skin(parts)


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'fu'
        nm = p.name
        glow = np.zeros(k, bool)
        if mat == 'gl':
            glow[:] = True
            lv = np.where(d < 0.3, 0, 1)
            hi = (n @ S.L) > 0.6
            return S.rgba(np.array(pal['gl'])[np.where(hi, 2, lv)]), glow
        if mat == 'dk':
            return S.rgba(np.array(pal['dk'])[S.q(SK.level(p, X, fi, 2, ao_w=0), 2)]), glow
        ramp = pal[mat]
        st = len(ramp)
        lv = SK.level(p, X, fi, st, bias=0.12, ao_w=1.3)
        if mat == 'sh':
            rel = X - HINGE
            r = np.hypot(rel[:, 0], rel[:, 2])
            # 内（真珠層）: 下の殻は上向きの面、上の殻は前下向きの面（蓋の裏）
            inner = (nm == 'shell_lo' and True) & (n[1] > 0.2) | ((nm == 'shell_up') & (n[1] < -0.1))
            ang = np.degrees(np.arctan2(rel[:, 0], -rel[:, 2]))
            rib = (np.abs(((ang + 90) % 18.0) - 9.0) < 1.6)
            ring = (np.abs(r - 3.0) < 0.22) | (np.abs(r - 6.0) < 0.22)
            lv = np.where(rib, lv - 1.4, lv)
            lv = np.where((np.abs(((ang + 90) % 18.0) - 6.0) < 1.2), lv + 1, lv)  # 畝の明るい稜
            lv = np.where(ring, lv - 1.6, lv)
            lv = np.where(S.rim(d, 0.45), lv - 1.5, lv)
            col = np.array(ramp)[S.q(lv, st)]
            if inner:
                band = (np.floor(r / 0.9) % 2).astype(int) * 2 + (SK.level(p, X, fi, 2) > 0.6)
                col = np.array(pal['nac'])[np.clip(band, 0, 3)]
            return S.rgba(col), glow
        if mat == 'pr':
            return S.rgba(np.array(ramp)[S.q(SK.level(p, X, fi, 3, ao_w=0.5), 3)]), glow
        lv = np.where(S.rim(d, 0.45), lv - 1, lv)
        if mat == 'fu':
            # 濡れ毛の筋: 体の前後に長い線（側面は z と y、上面は x と z）
            a = np.abs(n)
            u, v = (X[:, 2], X[:, 1]) if a[0] >= max(a[1], a[2]) else (X[:, 2], X[:, 0])
            lv = np.where(S.tile(u, v, WET), lv - 1, lv)
        col = np.array(ramp)[S.q(lv, st)]
        if mat == 'fu' and p.bone in ('body', 'head'):
            chest = (n[1] < -0.2) & (X[:, 2] < 1.0) | ((p.bone == 'head') & (n[2] < -0.5) & (X[:, 1] < p.V[:, 1].mean()))
            col[chest] = np.array(pal['cr'])[S.q(lv[chest] - 0.5, 4)]
        if mat == 'wb':
            pass
        return S.rgba(col), glow
    return paint


def pal_sheet(out):
    import pott_gen as G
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/pearl_otter_mesh_pal_1204.png'))
