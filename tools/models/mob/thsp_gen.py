# -*- coding: utf-8 -*-
"""雷乞い thunder_supplicant のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/thsp_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/thsp_gen.py bb <案> <出力.bbmodel>
モチーフ（thunder_supplicant_final.py）: 雷翼の背の敵。間合いを保ち、杖を頭上へ掲げて人の足もとに雷の輪を呼ぶ。
座標は geo のまま: root が Y に 180° 回るので前は +Z、左（arm_l）は +X。杖は別の模型で socket_main に付くので作らない。
頭は銅の鳥籠（風見の籠）: 台の輪・8 本の格子・上の輪と丸屋根・てっぺんに風見の矢。格子の中に黒い頭巾の頭と骨の面、
その上に捕らえた雷の玉（光る）。細い胴は前へ屈み、羊皮紙色の肩掛け。広い袖（前腕は口の開いた釣鐘の袖に布巻きの手）。
裾の広がった長い衣（後ろへ流れ、裾はぎざぎざのぼろ）。脚は無く衣だけ。
関節: 頭の根の玉は首の中、衣の根の玉は胴の下の中、腕の根の玉は肩掛けの中、前腕の根の玉は上の袖の端の中。
材質: rb 暗い藍の衣 / pc 羊皮紙 / cu 銅 / hd 黒い頭巾 / bm 骨の面 / gl 雷の玉（光る）。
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
SKEL = json.loads((ROOT / 'tools/sources/thunder_supplicant_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 20, 0)
PICK_V = 'C'
STAGE = 0
UX = np.array((1.0, 0.0, 0.0))
UY = np.array((0.0, 1.0, 0.0))
UZ = np.array((0.0, 0.0, 1.0))
CZ = 3.2     # 籠の中心の z


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def ell(y, rx, rz, cz=0.0, n=12, cx=0.0):
    return [P(cx + rx * math.sin(2 * math.pi * i / n), y, cz + rz * math.cos(2 * math.pi * i / n)) for i in range(n)]


def body(k):
    out = [K.loft('torso', 'body', 'rb', [ell(11.6, 3.0, 2.8, 0.0), ell(15.6, 3.2, 3.0, 0.7), ell(18.8, 3.8, 3.4, 1.4), ell(21.6, 2.0, 1.9, 2.1)])]
    out.append(K.loft('shawl', 'body', 'pc', [ell(17.6, 4.2, 3.8, 1.3), ell(19.4, 5.4, 4.6, 1.5), ell(20.9, 4.4, 3.8, 1.7), ell(21.8, 2.6, 2.4, 2.0)]))
    for nm, z, s in (('drape_f', 5.6, 1), ('drape_b', -2.6, -1)):
        out.append(K.tube(nm, 'body', 'pc', [P(0, 19.6, z - s * 0.9), P(0, 17.0, z), P(0, 14.8, z + s * 0.2)], [2.6, 1.8, 0.0], 4, flat=0.25, phase=math.pi / 4, up=UX, tip1=True))
    return out


def head(k):
    v = k['v']
    pv = PIV['head']
    S = 1.0 if v == 'A' else 1.1
    c = P(0, 0, CZ)
    out = [K.blob('neck', 'head', 'hd', pv + P(0, 0.4, 0), [1.6, 1.4, 1.6], 6, 3)]
    out.append(K.tube('base_ring', 'head', 'cu', [P(0, 22.0, CZ) + P(4.4 * S * math.sin(t), 0, 4.4 * S * math.cos(t)) for t in np.linspace(0, 2 * math.pi, 13)], 0.55, 4))
    out.append(K.blob('base_plate', 'head', 'cu', P(0, 21.6, CZ), [4.0 * S, 0.5, 4.0 * S], 10, 2))
    top_y = 36.6 * 1.0 + (1.2 if v != 'A' else 0.0)
    out.append(K.tube('top_ring', 'head', 'cu', [P(0, top_y, CZ) + P(4.2 * S * math.sin(t), 0, 4.2 * S * math.cos(t)) for t in np.linspace(0, 2 * math.pi, 13)], 0.5, 4))
    for j in range(8):
        t = 2 * math.pi * (j + 0.5) / 8
        d = P(math.sin(t), 0, math.cos(t))
        out.append(K.tube('bar%d' % j, 'head', 'cu', [P(0, 22.0, CZ) + d * 4.4 * S, P(0, 29.0, CZ) + d * 4.7 * S, P(0, top_y, CZ) + d * 4.2 * S], 0.28, 4))
    out.append(K.blob('dome', 'head', 'cu', P(0, top_y + 0.4, CZ), [3.4 * S, 1.6, 3.4 * S], 9, 4))
    # 風見の矢
    vb = P(0, top_y + 1.6, CZ)
    H = 5.0 if v == 'A' else 6.4
    out.append(K.tube('vane_pole', 'head', 'cu', [vb, vb + P(0, H, 0)], [0.35, 0.25], 4))
    ay = vb + P(0, H * 0.75, 0)
    out.append(K.tube('vane_arrow', 'head', 'cu', [ay + P(0, 0, -2.6), ay + P(0, 0, 2.8)], [0.25, 0.25], 4))
    out.append(K.tube('vane_tip', 'head', 'cu', [ay + P(0, 0, 2.4), ay + P(0, 0, 4.0)], [0.75, 0.0], 4, flat=0.3, up=UX, tip1=True))
    out.append(K.tube('vane_fin', 'head', 'cu', [ay + P(0, 0, -3.0), ay + P(0, 0, -1.6)], [1.3, 0.3], 4, flat=0.15, up=UX))
    # 籠の中: 頭巾の頭と骨の面、上に雷の玉
    out.append(K.blob('hood', 'head', 'hd', P(0, 25.8, CZ - 0.4), [2.8, 3.6, 3.0], 9, 4))
    out.append(K.blob('mask', 'head', 'bm', P(0, 25.6, CZ + 2.5), [2.1, 2.6, 0.7], 8, 3))
    R = 1.5 if v == 'A' else 1.8
    out.append(K.blob('ball', 'head', 'gl', P(0, 32.6, CZ), [R, R, R], 7, 4))
    if v == 'C':  # 台の輪から下がる小さな銅の鈴
        for j, t in enumerate((0.6, 2.7, 4.8)):
            d = P(math.sin(t), 0, math.cos(t))
            b = P(0, 22.0, CZ) + d * 4.4 * S
            out.append(K.tube('chime_cord%d' % j, 'head', 'cu', [b, b + P(0, -1.6, 0)], 0.15, 3))
            out.append(K.blob('chime%d' % j, 'head', 'cu', b + P(0, -2.2, 0), [0.6, 0.8, 0.6], 6, 3))
    return out


def robe(k):
    v = k['v']
    F = 1.0 if v == 'A' else 1.12
    pv = PIV['robe']
    out = [K.blob('rk', 'robe', 'rb', pv + P(0, 0.4, 0), [3.0, 1.6, 2.8], 8, 3)]
    hem = []
    n = 16
    for i in range(n):
        t = 2 * math.pi * i / n
        r = (7.4 if i % 2 == 0 else 6.3) * F
        y = (0.0 if i % 2 == 0 else 1.6) - (0.8 * max(0.0, -math.cos(t)) if i % 2 == 0 else 0.0)
        hem.append(P(r * math.sin(t), y, -2.6 * F + r * 0.92 * math.cos(t)))
    out.append(K.loft('robe', 'robe', 'rb', [ell(13.2, 3.4, 3.2, 0.3, n), ell(8.2, 4.6, 4.3, -0.4, n), ell(3.8, 6.4 * F, 5.8 * F, -1.6 * F, n), hem]))
    return out


def arm(k, bone):
    v = k['v']
    pv = PIV[bone]
    s = 1 if pv[0] > 0 else -1
    W = 1.0 if v == 'A' else 1.15
    sd = bone[-1]
    el = P(s * 5.4, 13.2, 1.8)
    out = [K.blob('ak_' + sd, bone, 'rb', pv + P(-s * 0.4, 0.4, 0.4), [1.9, 1.9, 1.9], 7, 3)]
    out.append(K.tube('sleeve_' + sd, bone, 'rb', [pv + P(s * 0.4, 0.6, 0.3), el], [1.8, 2.2 * W], 7))
    fa = PIV['forearm_' + sd]
    hand = fa + P(0, -3.4, 3.4) if s < 0 else fa + P(s * 0.3, -4.2, 2.2)
    mouth = fa + (hand - fa) * 0.78
    out.append(K.blob('fk_' + sd, 'forearm_' + sd, 'rb', fa + P(s * 0.4, 0.2, 0), [1.7, 1.7, 1.7], 7, 3))
    out.append(K.tube('cuff_' + sd, 'forearm_' + sd, 'rb', [fa + P(s * 0.4, 0.2, 0), fa + (mouth - fa) * 0.5, mouth], [1.8, 2.3 * W, 2.9 * W], 8))
    out.append(K.blob('hand_' + sd, 'forearm_' + sd, 'pc', hand, [1.1, 1.3, 1.1], 6, 3))
    out.append(K.tube('wrist_' + sd, 'forearm_' + sd, 'pc', [mouth - (hand - mouth) * 0.6, hand], [1.0, 0.9], 6))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return body(k) + head(k) + robe(k) + arm(k, 'arm_l') + arm(k, 'arm_r')


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 雷乞い（ラフ）', 'B': 'B 籠と風見・衣の裾・袖を大きく', 'C': 'C B に籠の台から下がる銅の鈴'}


def sil_sheet(out):
    views = [('前', 180, 5), ('横', 90, 5), ('斜め', 145, 15)]   # geo の前は +Z
    W, H = 300, 400
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('ABC'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 7.6, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/thunder_supplicant_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='thunder_supplicant')
        print('parts', len(F), 'tris', tri_count(F))
