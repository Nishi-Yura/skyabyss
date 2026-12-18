# -*- coding: utf-8 -*-
"""巡礼者の目 pilgrim_eye のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/peye_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/peye_gen.py bb <案> <出力.bbmodel>
モチーフ（pilgrim_eye_final.py）: 終章のラスボス「雲上の巡礼者」の第 2 形態。座の真ん中に浮かび、光の筋・凝視の柱・光の雨。前は -Z。
丸く段を付けた大きな白目に金の虹彩。上下の瞼は膨らんだ雲の塊で、縁に金の睫毛の歯。半ば閉じた目。
目の左右に大きさの違う雲の岸（骨 body、左 = -X が大きい）・背に大きな金の輪と浮く菱形 8 つ（骨 halo、Z で回る）・
下の瞼から 7 本の光る涙の連なり（骨 sw_tear0〜6、長さふぞろい）。
関節: 瞼は左右に通した 1 本の雲の筒（閉じた 1 枚。上に乗せる小さな雲は涙の根から離す）。涙の根の玉は支点を中心に瞼の底へ半分埋める。
輪は支点を中心にした円なので Z で回っても雲の岸に掛かったまま。
材質: cl 雲（生成りの白・藤色の陰）/ wh 白目 / ir 金の虹彩（光る）/ pu 瞳 / gd 金（睫毛・輪・菱）/ tr 光る涙。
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
SKEL = json.loads((ROOT / 'tools/sources/pilgrim_eye_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 30, 0)
PICK_V = 'C'
STAGE = 0
UX = (1, 0, 0)


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}
EC = PIV['eye']
ER = 7.6


def ring_yz(x, cy, cz, ry, rz, n=12):
    return [P(x, cy + ry * math.cos(2 * math.pi * i / n), cz - rz * math.sin(2 * math.pi * i / n)) for i in range(n)]


def lid(name, bone, top, k):
    """瞼: 左右に通した雲の筒。目の球の前を半ば覆う弧（top=True で上、False で下）"""
    v = k['v']
    sg = 1 if top else -1
    rings = []
    xs = np.linspace(-8.8, 8.8, 9)
    for i, x in enumerate(xs):
        t = x / 8.8
        # 目の球の面に沿う弧: 中ほどは目の前へ張り出し、端は目の横へ回り込む
        cy = EC[1] + sg * (6.0 - 1.4 * t * t)
        cz = -4.4 + 4.6 * t * t
        bump = 1.0 + (0.18 if i % 2 else -0.06) * (1.2 if v != 'A' else 0.6)
        ry = (2.6 - 0.6 * t * t) * bump
        rz = (3.4 - 1.2 * t * t) * bump
        rings.append(ring_yz(x, cy, cz, ry, rz))
    # 根: 胴の雲の芯へ差し込む平たい塊（瞼が閉じる向きに回っても芯の中に残る）
    root = [K.blob(name + '_root', bone, 'cl', P(0, EC[1] + sg * 4.6, 3.6), [5.4, 2.2, 2.6], 10, 4)]
    out = root + [K.loft(name, bone, 'cl', rings, cap0='tip', tip0=P(-9.6, EC[1] + sg * 4.8, 0.6), cap1='tip', tip1=P(9.6, EC[1] + sg * 4.8, 0.6))]
    # 縁の金の睫毛の歯（目の側の縁から目へ向けて）
    n = 9 if v != 'A' else 7
    for j in range(n):
        t = (j - (n - 1) / 2) / ((n - 1) / 2) * 0.82
        x = t * 8.8
        cy = EC[1] + sg * (6.0 - 1.4 * t * t)
        cz = -4.4 + 4.6 * t * t
        ry = 2.6 - 0.6 * t * t
        rz = 3.4 - 1.2 * t * t
        b = P(x, cy - sg * ry * 0.75, cz - rz * 0.55)
        tip = b + P(x * 0.04, -sg * (1.7 if v != 'A' else 1.2), -1.4)
        out.append(K.tube('%s_lash%d' % (name, j), bone, 'gd', [b + P(0, sg * 0.4, 0.3), tip], [0.42, 0.0], 4, flat=0.4, up=UX, tip1=True))
    # 上に乗る小さな雲（瞼の外の面に。涙の根から離す）
    puffs = [(-5.0, 0.9), (-0.5, 1.15), (4.2, 0.95)] if v != 'A' else [(-3.5, 0.9), (3.5, 0.9)]
    for j, (x, s) in enumerate(puffs):
        t = x / 8.8
        cy = EC[1] + sg * (6.0 - 1.4 * t * t + 2.2)
        cz = -2.6 + 4.6 * t * t
        out.append(K.blob('%s_puff%d' % (name, j), bone, 'cl', P(x, cy, cz), [2.6 * s, 1.9 * s, 2.4 * s], 8, 4))
    return out


def eye(k):
    v = k['v']
    out = [K.blob('ball', 'eye', 'wh', EC, [ER, ER, ER], 14, 9)]
    # 軸: 支点を中心にした小さな塊（球の中で見えない。胴の雲の芯へ深く埋まり、目が回っても外れない）
    out.append(K.blob('axle', 'eye', 'wh', EC + P(0, 0, 1.2), [2.2, 2.2, 2.2], 8, 4))
    # 前の虹彩の段: 白目から張り出す 2 段の金の円盤と瞳
    steps = [(4.2, 0.0), (3.0, 0.45)] if v != 'C' else [(4.6, 0.0), (3.4, 0.5), (2.2, 1.0)]
    for j, (r, dz) in enumerate(steps):
        z0 = EC[2] - math.sqrt(max(ER * ER - r * r, 0)) - dz
        rings = [[EC + P(r * math.cos(a), r * math.sin(a), 0) + P(0, 0, z0 + 0.9) for a in np.linspace(0, 2 * math.pi, 17)[:-1]],
                 [EC + P(r * math.cos(a), r * math.sin(a), 0) + P(0, 0, z0 - 0.5) for a in np.linspace(0, 2 * math.pi, 17)[:-1]]]
        out.append(K.loft('iris%d' % j, 'eye', 'ir', rings, cap0='flat', cap1='flat'))
    zp = EC[2] - ER - 0.5 - (0.7 if v == 'C' else 0.2)
    out.append(K.blob('pupil', 'eye', 'pu', P(EC[0], EC[1], zp), [0.9, 2.2, 0.6], 8, 4))
    return out


def banks(k):
    v = k['v']
    out = []
    big = 1.0 if v == 'A' else 1.2
    # 左（-X）が大きい雲の岸: 大中小の塊を 1 つの骨に。互いに重ねない（輪の掛かる所は 1 枚）
    L = [(P(-15.0, 33.0, 1.0), [5.2, 4.4, 4.6]), (P(-21.0, 29.6, 2.0), [3.4, 2.8, 3.2]), (P(-14.6, 39.0, 2.6), [2.6, 2.0, 2.4])]
    R = [(P(14.2, 34.0, 1.0), [4.0, 3.4, 3.6]), (P(19.0, 31.0, 1.6), [2.4, 2.0, 2.2])]
    for j, (c, r) in enumerate(L + R):
        cc = P(c[0] * (1 if abs(c[0]) < 15 else big), c[1], c[2])
        rr = [x * big for x in r]
        out.append(K.blob('bank%d' % j, 'body', 'cl', cc, rr, 10, 6, fn=lambda p, d, cc=cc, rr=rr: P(p[0], max(p[1], cc[1] - rr[1] * 0.4), p[2])))
    # 目と岸をつなぐ雲の帯（目の後ろ）
    out.append(K.blob('core', 'body', 'cl', P(0, 34.0, 4.0), [10.2, 6.4, 6.0], 12, 6))
    return out


def halo(k):
    v = k['v']
    c = PIV['halo'] + P(0, 0, 5.6)
    R = 15.5 if v == 'A' else 17.0
    out = []
    n = 28
    rings = []
    for i in range(n):
        a = 2 * math.pi * i / n
        d = P(math.cos(a), math.sin(a), 0)
        rings.append([c + d * (R + 0.7 * math.cos(b)) + P(0, 0, 0.5 * math.sin(b)) for b in np.linspace(0, 2 * math.pi, 7)[:-1]])
    out.append(K.loft('halo_ring', 'halo', 'gd', rings + [rings[0]], cap0='flat', cap1='flat'))
    # 軸受けと 4 本の輻: 軸受けは支点を中心に芯の背へ埋める（Z で回っても同じ所）
    hub = P(0, 34.0, 7.2)
    out.append(K.blob('halo_hub', 'halo', 'gd', hub, [2.6, 2.6, 1.3], 10, 4))
    for j in range(4):
        a = 2 * math.pi * j / 4 + math.pi / 4
        d = P(math.cos(a), math.sin(a), 0)
        out.append(K.tube('spoke%d' % j, 'halo', 'gd', [hub + d * 1.8, c + d * (R - 0.4)], [0.32, 0.28], 4))
    # 浮く菱形 8 つ（輪の外）
    for j in range(8):
        a = 2 * math.pi * (j + 0.5) / 8
        d = P(math.cos(a), math.sin(a), 0)
        s = (1.4 if j % 2 else 1.0) * (1.0 if v == 'A' else 1.25)
        m = c + d * (R + 2.6 * s)
        out.append(K.tube('diamond%d' % j, 'halo', 'gd', [m - d * 1.4 * s, m, m + d * 1.4 * s], [0.0, 0.9 * s, 0.0], 4, flat=0.45, up=(0, 0, 1)))
    return out


def tears(k):
    v = k['v']
    out = []
    lens = (2, 3, 2, 4, 2, 3, 2) if v != 'A' else (1, 2, 2, 3, 2, 2, 1)
    for i in range(7):
        pv = PIV['sw_tear%d' % i]
        bone = 'sw_tear%d' % i
        out.append(K.blob('tear%d_root' % i, bone, 'tr', pv + P(0, 0.1, 0), [0.75, 0.9, 0.75], 6, 4))
        y = pv[1] - 1.6
        for j in range(lens[i]):
            r = 0.8 - 0.1 * j
            out.append(K.blob('tear%d_%d' % (i, j), bone, 'tr', P(pv[0], y, pv[2]), [r, r * 1.35, r], 6, 3))
            y -= 2.6 + 0.3 * j
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return banks(k) + eye(k) + lid('lid_t', 'lid_top', True, k) + lid('lid_b', 'lid_bottom', False, k) + halo(k) + tears(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 雲の瞼の一つ目（ラフ）', 'B': 'B 雲を膨らませ、輪と菱・涙を大きく', 'C': 'C B に虹彩を 3 段に張り出す'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', -35, 15)]
    W, H = 320, 300
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('ABC'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 6.0, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/pilgrim_eye_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='pilgrim_eye')
        print('parts', len(F), 'tris', tri_count(F))
