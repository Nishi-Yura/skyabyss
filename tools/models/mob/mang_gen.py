# -*- coding: utf-8 -*-
"""霧の漁り火 mist_angler のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/mang_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/mang_gen.py bb <案> <出力.bbmodel>
モチーフ（mist_angler_final.py）: 潮の浜・沼の夜の敵。沈んだ漁師の霊が提げる灯。距離をとって漂い、網を投げ、竿の灯を揺らして霧を呼ぶ。
前は -Z。この敵だけ左は +X（骨 left_arm の支点 x +5）。
大きな平たい円錐の菅笠（縁から濡れた海藻が垂れる）・肩から裾へ三段に広がる蓑・脚の無い霧の下半身（後ろへ細く流れる）・
痩せた青白い腕・右手（-X）に前へ傾けた長い竹竿（骨 weapon）と、その先に吊る鉄の籠の灯（骨 lantern。竿の先の鉤から下がる）・左手に丸めた投げ網。
材質: st 濡れた藁 / sk 青白い灰緑の肌 / ms 冷たい灰青の霧 / sw 暗い緑の海藻 / bm 古い竹 / fe 黒い鉄 / nt 網 / gl 漁り火（青緑、光る）。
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
SKEL = json.loads((ROOT / 'tools/sources/mist_angler_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 18, -2)
PICK_V = 'C'
STAGE = 0


# 敵の武器（受け口の骨の形）は体と別のメッシュにする（lordmesh install → install_lowpoly.py --split。LowPolyGeoRenderer の OwnWeaponLayer が描く）
SPLIT = ('weapon', 'lantern', 'socket_off')


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def ell(y, rx, rz, n=14, cz=0.0, jag=0.0):
    out = []
    for i in range(n):
        a = 2 * math.pi * i / n
        w = 1.0 + (jag if i % 2 == 0 else -jag)
        out.append(P(rx * w * math.sin(a), y, cz - rz * w * math.cos(a)))
    return out


def body(k):
    out = []
    tiers = [((25.0, 3.0, 2.6), (20.4, 6.4, 4.6)), ((21.4, 5.0, 3.8), (15.6, 6.8, 5.0)), ((16.6, 5.4, 4.2), (9.4, 7.0, 5.0))]
    for i, (a, b) in enumerate(tiers):
        out.append(K.loft('mino%d' % i, 'body', 'st', [ell(a[0], a[1], a[2], 14, 0.3), ell(b[0], b[1], b[2], 14, 0.3, 0.06)]))
    return out


def tail(k):
    v = k['v']
    out = []
    if v == 'C':
        for i, x in enumerate((-1.8, 0.0, 1.8)):
            out.append(K.tube('mist%d' % i, 'tail', 'ms', [P(x * 0.4, 13.0, 0.4), P(x * 0.8, 7.4, 2.0), P(x * 1.2, 3.0, 5.6), P(x * 1.8, 0.0, 10.0 + abs(x) * -0.8)],
                              [2.8, 2.6, 1.6, 0.0], 8, tip1=True))
    else:
        out.append(K.tube('mist', 'tail', 'ms', [P(0, 13.0, 0.4), P(0, 8.0, 1.8), P(0, 3.6, 4.8), P(0, 0.4, 9.0), P(0, -0.4, 12.0)], [4.4, 4.2, 3.0, 1.5, 0.0], 10, tip1=True, flat=0.75, up=(1, 0, 0)))
    return out


def head(k):
    v = k['v']
    out = []
    out.append(K.tube('neck', 'head', 'sk', [P(0, 23.8, 0.2), P(0, 25.6, 0.0)], [1.1, 1.0], 6))
    out.append(K.blob('face', 'head', 'sk', P(0, 26.8, -0.4), [2.1, 2.4, 2.1], 8, 4))
    out.append(K.loft('hat', 'head', 'st', [ell(28.4, 7.0, 7.0, 16), ell(29.0, 6.8, 6.8, 16), ell(31.6, 3.4, 3.4, 16)], cap1='tip', tip1=P(0, 34.2, 0)))
    ln = 1.4 if v == 'B' else 1.0
    for i, a in enumerate((20, 75, 140, 200, 250, 315)):
        t = math.radians(a)
        d = P(math.sin(t), 0, -math.cos(t))
        top = d * 6.3 + P(0, 28.6, 0)
        out.append(K.tube('weed%d' % i, 'head', 'sw', [top, top + d * 0.4 + P(0, -2.6 * ln, 0), top + d * 0.2 + P(0.3, -5.0 * ln + (i % 2) * 0.8, 0)], [0.55, 0.45, 0.0], 4, tip1=True, flat=0.4, up=tuple(np.cross(d, P(0, 1, 0)))))
    if v == 'B':  # 笠の破れ目
        out.append(K.tube('tear', 'head', 'st', [P(4.8, 29.4, -4.0), P(6.6, 29.0, -5.6)], [0.6, 0.0], 4, tip1=True))
    return out


def arms(k):
    out = []
    for s, up, fore in ((1, 'left_arm', 'left_forearm'), (-1, 'right_arm', 'right_forearm')):
        out.append(K.tube('upper_' + up[0], up, 'sk', [P(s * 3.4, 23.6, 0.0), P(s * 5.0, 21.0, 0.0), P(s * 5.6, 17.8, 0.0)], [0.95, 0.8, 0.7], 6))
        hand = P(-6.0, 12.4, -1.0) if s < 0 else P(s * 5.8, 12.2, -0.6)
        out.append(K.tube('fore_' + up[0], fore, 'sk', [P(s * 5.6, 18.4, 0.0), P(s * 5.8, 15.6, -0.4), hand + P(0, 1.25, 0)], [0.75, 0.65, 0.6], 6))
        out.append(K.blob('hand_' + up[0], fore, 'sk', hand + P(0, -0.1, 0), [1.45, 1.6, 1.45], 6, 3))
    # 左手の丸めた投げ網
    out.append(K.blob('net', 'socket_off', 'nt', P(5.8, 9.6, -0.6), [1.8, 2.6, 1.8], 8, 4))
    out.append(K.tube('net_tail', 'socket_off', 'nt', [P(5.8, 7.4, -0.6), P(6.2, 5.2, 0.4), P(6.0, 3.4, 1.8)], [1.0, 0.6, 0.0], 5, tip1=True, flat=0.4, up=(1, 0, 0)))
    return out


def rod(k):
    out = []
    piv, tip = PIV['weapon'], P(-6.0, 31.2, -10.2)
    dv = tip - piv
    pts = [piv - dv * 0.16, piv - dv * 0.06, piv, piv + dv * 0.06, piv + dv * 0.4, piv + dv * 0.7, tip]
    out.append(K.tube('rod', 'weapon', 'bm', pts, [0.5, 0.5, 0.5, 0.48, 0.42, 0.32, 0.2], 6))
    out.append(K.blob('hook', 'weapon', 'fe', PIV['lantern'], [0.6, 0.6, 0.6], 6, 3))
    # 鉄の籠の灯（鉤から下がる）
    c = PIV['lantern']
    out.append(K.tube('cord', 'lantern', 'fe', [c + P(0, 0.2, 0), c + P(0, -2.4, 0)], [0.18, 0.18], 4))
    out.append(K.blob('cap', 'lantern', 'fe', c + P(0, -2.6, 0), [1.3, 0.45, 1.3], 8, 2))
    out.append(K.blob('fire', 'lantern', 'gl', c + P(0, -4.6, 0), [1.0, 1.6, 1.0], 7, 4))
    out.append(K.blob('base', 'lantern', 'fe', c + P(0, -6.6, 0), [1.3, 0.45, 1.3], 8, 2))
    for i in range(4):
        a = math.radians(45 + i * 90)
        d = P(math.cos(a) * 1.15, 0, math.sin(a) * 1.15)
        out.append(K.tube('bar%d' % i, 'lantern', 'fe', [c + d + P(0, -2.7, 0), c + d * 1.12 + P(0, -4.6, 0), c + d + P(0, -6.5, 0)], [0.16, 0.16, 0.16], 4))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return body(k) + tail(k) + head(k) + arms(k) + rod(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 菅笠と蓑と霧の尾（ラフ）', 'B': 'B 破れた笠と長い海藻', 'C': 'C 三つに裂けた霧の尾'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', -35, 15)]
    W, H = 300, 280
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('ABC'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 6.5, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/mist_angler_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='mist_angler')
        print('parts', len(F), 'tris', tri_count(F))
