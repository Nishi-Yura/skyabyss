# -*- coding: utf-8 -*-
"""雷蛾 static_moth のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/stmo_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/stmo_gen.py bb <案> <出力.bbmodel>
モチーフ（static_moth_final.py）: 雷の背の飛ぶ敵。宙を舞い、4 秒かけて帯電し（翅の模様が明るくなる）放電を人から人へ跳ばす。
座標は geo のまま: root が Y に 180° 回るので、前は +Z（触角の骨が z +5）、翅 wing_l は +X。
綿毛の胸（前に白い襟巻き）・大きな黒い複眼の小さな頭・羽毛の櫛の触角 2 本・下へ反る 3 節の縞の腹・
大きく張った三角の前翅と丸い後翅（薄い板。翼端はやや上がる）・前翅の前の縁に暗い翅脈の太い線・細い脚 3 対。
関節: 翅の根の玉は胸の中、触角の根の玉は頭の中。
材質: fz 青灰の綿毛 / wh 白の襟 / wg 鈍い青の翅（縁・稲妻は絵）/ vn 紺の翅脈 / ey 黒い複眼 / lg 細い脚。
光る所は翅の稲妻のジグザグの帯だけ。帯電の絵（painter_for の stage='charge'）は翅の面を明るくする。
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
SKEL = json.loads((ROOT / 'tools/sources/static_moth_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 7, 0)
PICK_V = 'D'
STAGE = 0
UX = np.array((1.0, 0.0, 0.0))
UY = np.array((0.0, 1.0, 0.0))
UZ = np.array((0.0, 0.0, 1.0))
LIFT = 0.25      # 翼端の上がり（x 1 につき y）
FORE = ([1.0, 4.0, 8.0, 12.0, 15.0, 16.5], [4.0, 5.0, 6.0, 6.8, 7.2, 7.0], [-1.5, -2.2, -2.4, -0.6, 3.6, 6.6])
FORE_D = ([1.0, 3.5, 6.0, 8.0, 10.0, 12.0, 14.0, 15.6, 17.0], [4.0, 5.2, 6.2, 6.8, 7.2, 7.4, 7.2, 6.4, 5.0], [-1.6, -3.0, -1.6, -3.8, -1.4, -3.0, 0.4, -0.6, 3.0])
HIND_D = ([1.0, 2.6, 4.6, 6.4, 8.0, 9.4, 10.4], [-0.8, -1.0, -1.4, -1.8, -2.4, -3.0, -3.6], [-3.0, -6.4, -5.0, -8.8, -6.8, -9.6, -5.4])
HIND = ([1.0, 3.0, 6.0, 9.0, 11.0, 12.0], [-0.8, -1.0, -1.6, -2.4, -3.6, -5.0], [-3.0, -6.0, -8.6, -9.4, -8.4, -6.0])


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def wing_y(x, y0):
    return y0 + LIFT * (abs(x) - 1.0)


def slab(nm, bone, xs, zf, zb, s, y0, S, t=0.16):
    secs = []
    for x, a, b in zip(xs, zf, zb):
        X = s * (1.0 + (x - 1.0) * S)
        a, b = a * S, b * S
        y = wing_y(X, y0)
        secs.append([P(X, y + t, a), P(X, y + t, b), P(X, y - t, b), P(X, y - t, a)])
    return K.loft(nm, bone, 'wg', secs)


def wings(k, bone):
    v = k['v']
    pv = PIV[bone]
    s = 1 if pv[0] > 0 else -1
    S = 1.0 if v == 'A' else 1.12
    sd = bone[-1]
    out = [K.blob('wk_' + sd, bone, 'fz', pv + P(-s * 0.3, 0, 0), [1.1, 1.0, 1.6], 6, 3)]
    FO, HI = (FORE_D, HIND_D) if v == 'D' else (FORE, HIND)
    out.append(slab('fore_' + sd, bone, *FO, s, 7.4, S))
    out.append(slab('hind_' + sd, bone, *HI, s, 7.0, S))
    # 前の縁の翅脈
    xs, zf, _ = FO
    pts = [P(s * (1.0 + (x - 1.0) * S), wing_y(s * (1.0 + (x - 1.0) * S), 7.4) + 0.1, a * S - 0.15) for x, a in zip(xs[:-1], zf[:-1])]
    out.append(K.tube('vein_' + sd, bone, 'vn', pts, [0.42] + [0.38 - 0.3 * i / max(len(pts) - 2, 1) for i in range(len(pts) - 2)] + [0.0], 5, tip1=True))
    if v == 'C':  # 後翅の燕尾
        b = P(s * (1.0 + 10.0 * S), wing_y(s * (1.0 + 10.0 * S), 7.0), -8.8 * S)
        out.append(K.tube('tail_' + sd, bone, 'wg', [b + P(-s * 0.6, 0, 0.6), b + P(s * 0.4, -0.6, -1.6), b + P(s * 0.8, -1.2, -3.4)], [0.5, 0.4, 0.0], 4, flat=0.3, up=UY, tip1=True))
    return out


def body(k):
    out = []
    if k['v'] == 'D':  # 静電気で逆立つ毛の房（胸と襟から四方へ）
        for i, (c, d, m) in enumerate(((P(0, 9.4, 1.0), (0, 1, -0.2), 'fz'), (P(1.8, 8.8, 0.2), (0.6, 1, -0.3), 'fz'), (P(-1.8, 8.8, 0.2), (-0.6, 1, -0.3), 'fz'),
                                       (P(2.4, 7.4, 3.6), (1, 0.5, 0.3), 'wh'), (P(-2.4, 7.4, 3.6), (-1, 0.5, 0.3), 'wh'), (P(0, 8.8, 3.8), (0, 1, 0.5), 'wh'),
                                       (P(1.2, 9.0, -1.4), (0.4, 1, -0.8), 'fz'), (P(-1.2, 9.0, -1.4), (-0.4, 1, -0.8), 'fz'))):
            d = np.array(d, float) / np.linalg.norm(d)
            out.append(K.tube('tuft%d' % i, 'body', m, [c - d * 0.6, c + d * 1.9], [0.75, 0.0], 4, tip1=True, phase=0.5 * i))
    out += [K.blob('thorax', 'body', 'fz', P(0, 7.0, 1.2), [2.7, 2.6, 3.0], 9, 5)]
    out.append(K.blob('collar', 'body', 'wh', P(0, 7.0, 3.9), [2.9, 2.3, 1.3], 9, 4))
    out.append(K.blob('head', 'body', 'fz', P(0, 7.3, 5.6), [1.5, 1.4, 1.3], 7, 3))
    for s in (1, -1):
        out.append(K.blob('eye_' + ('l' if s > 0 else 'r'), 'body', 'ey', P(s * 1.2, 7.5, 6.0), [0.95, 1.0, 0.9], 7, 3))
    out.append(K.tube('abdomen', 'body', 'fz', [P(0, 6.6, -0.8), P(0, 5.7, -4.4), P(0, 4.2, -7.0), P(0, 2.8, -8.6)], [2.3, 2.1, 1.45, 0.3], 8))
    for j, z in enumerate((3.0, 1.2, -0.6)):
        for s in (1, -1):
            a = P(s * 1.3, 5.2, z)
            out.append(K.tube('leg%d_%s' % (j, 'l' if s > 0 else 'r'), 'body', 'lg', [a, a + P(s * 1.8, -2.0, 0.5), a + P(s * 2.4, -3.8, 1.0 - 0.5 * j)], [0.3, 0.24, 0.0], 4, tip1=True))
    return out


def antennae(k):
    v = k['v']
    pv = PIV['antennae']
    L = 1.0 if v == 'A' else 1.2
    out = [K.blob('ak', 'antennae', 'fz', pv + P(0, -0.3, 0.2), [1.0, 0.7, 0.8], 6, 3)]
    for s in (1, -1):
        sd = 'l' if s > 0 else 'r'
        a = pv + P(s * 0.4, 0.1, 0.3)
        m = a + P(s * 1.8 * L, 3.2 * L, 2.6 * L)
        t = a + P(s * 3.4 * L, 5.4 * L, 3.4 * L)
        out.append(K.tube('ant_' + sd, 'antennae', 'vn', [a, m, t], [0.25, 0.2, 0.0], 4, tip1=True))
        out.append(K.tube('comb_' + sd, 'antennae', 'fz', [a + (m - a) * 0.15, m, t + (m - t) * 0.15], [0.5, 1.4 * L, 0.3], 5, flat=0.18, up=UZ))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return body(k) + antennae(k) + wings(k, 'wing_l') + wings(k, 'wing_r')


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 雷蛾（ラフ）', 'B': 'B 翅と櫛の触角を大きく', 'C': 'C B に後翅の燕尾', 'D': 'D 稲妻の鋸歯の翅・静電気で逆立つ毛の房'}


def sil_sheet(out):
    views = [('前', 180, 5), ('上', 180, 70), ('斜め', 145, 20)]   # geo の前は +Z
    W, H = 340, 280
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('BD'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 8.0, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/static_moth_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='static_moth')
        print('parts', len(F), 'tris', tri_count(F))
