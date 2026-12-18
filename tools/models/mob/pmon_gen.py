# -*- coding: utf-8 -*-
"""巡礼者の月 pilgrim_moon のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/pmon_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/pmon_gen.py bb <案> <出力.bbmodel>
モチーフ（pilgrim_moon_final.py）: 終章のラスボス「雲上の巡礼者」の第 3 形態。鎖に縛られて引き寄せられる月と、逆に回る時計の輪。前は -Z。
段の板を重ねた丸い月（半径 16）。前の右（+X）が大きく欠け（かじられた穴）、穴の奥で二つの歯車が回り（sw_cgear0・1、Z で回る）、欠けた岩が三つ浮く。
腰に鉄の帯を巻き、帯の四隅から 4 本の鎖がまっすぐ上へ張る（骨 chains、月と別に揺れる。帯は Y で回っても同じ形の輪）。
前に浮く時計（骨 clock、Z で回る）は中の空いた金の輪と 3 本の針（sw_hand0〜2）。針の根は輪の真ん中の小さな軸に刺す。
関節: 歯車は支点を中心にした円盤と、後ろへ月の中まで通した軸（Z で回っても同じ所）。
材質: mn 灰の雲の月 / ir 灰青の鉄（帯・鎖・歯車）/ gd 淡い金（時計）/ dk 穴の奥の紫黒 / rk 欠けた岩。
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
SKEL = json.loads((ROOT / 'tools/sources/pilgrim_moon_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 40, 0)
PICK_V = 'B'
STAGE = 0
UX = (1, 0, 0)


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}
MC = PIV['moon']
MR = 16.0


def bite_of(v):
    return (P(9.0, 38.0, -19.0), 9.0) if v == 'A' else (P(9.4, 37.2, -18.2), 10.4)


def carve(p, v):
    b, rb = bite_of(v)
    q = p - b
    d = np.linalg.norm(q)
    if d < rb:
        return b + q / max(d, 1e-6) * rb
    return p


def moon(k):
    v = k['v']
    out = []
    # 段の板を重ねた月: 高さの帯ごとに垂直の壁と水平の段
    steps = 14 if v != 'C' else 10
    n = 40
    rings = []
    ys = np.linspace(-MR, MR, steps + 1)
    for i in range(steps):
        y0, y1 = ys[i], ys[i + 1]
        ym = (y0 + y1) / 2
        r = math.sqrt(max(MR * MR - ym * ym, 0.5)) * (1.02 if i % 2 else 0.98)
        for y in (y0 + 0.05, y1 - 0.05):
            rings.append([MC + P(r * math.sin(2 * math.pi * j / n), y, -r * math.cos(2 * math.pi * j / n)) for j in range(n)])
    rings = [[carve(p_, v) for p_ in rg] for rg in rings]
    out.append(K.loft('moon_body', 'moon', 'mn', rings, cap0='tip', tip0=MC + P(0, -MR, 0), cap1='tip', tip1=MC + P(0, MR, 0)))
    # 穴の奥の紫黒の底（割れ目の光は絵で）
    b, rb = bite_of(v)
    dirb = (b - MC) / np.linalg.norm(b - MC)
    floor = b - dirb * rb
    out.append(K.blob('pit', 'moon', 'dk', floor + dirb * 0.3, [5.6, 5.6, 1.4], 10, 4, fn=lambda p, d: carve(p, v)))
    # 鉄の帯（Y で回っても同じ輪）
    out.append(K.loft('belt', 'moon', 'ir', [[MC + P((MR + 0.5) * math.sin(2 * math.pi * j / n), y, -(MR + 0.5) * math.cos(2 * math.pi * j / n)) for j in range(n)] for y in (-1.4, 1.4)]))
    # 欠けた岩 3 つ（穴の前に浮く）
    for j, (off, r) in enumerate(((P(-1.6, 4.2, -2.0), 1.6), (P(3.4, -3.0, -3.4), 1.2), (P(-2.8, -4.6, -1.2), 0.9))):
        c = b + off - dirb * (rb * 0.55)
        rng = np.random.RandomState(11 + j)
        kk = rng.uniform(0.75, 1.2, 64)
        out.append(K.blob('rock%d' % j, 'moon', 'rk', c, [r * 1.2, r, r * 0.9], 6, 3, fn=lambda p, d, c=c, kk=kk: c + (p - c) * kk[int(abs(d[0] * 7 + d[1] * 13 + d[2] * 17) * 10) % 64]))
    return out


def gear(name, bone, c, r, teeth, k):
    out = []
    n = teeth * 4
    outline = []
    for i in range(n):
        a = 2 * math.pi * i / n
        rr = r + (0.9 if (i % 4) in (1, 2) else 0.0)
        outline.append((rr * math.cos(a), rr * math.sin(a)))
    front = [c + P(x, y, -0.6) for x, y in outline]
    back = [c + P(x, y, 0.6) for x, y in outline]
    out.append(K.loft(name, bone, 'ir', [front, back], cap0='flat', cap1='flat'))
    # 軸: 支点の真後ろへ月の中まで
    out.append(K.tube(name + '_axle', bone, 'ir', [c + P(0, 0, -0.9), c + P(0, 0, 9.0)], [1.1, 1.1], 8))
    return out


def gears(k):
    v = k['v']
    out = []
    out += gear('cgear0', 'sw_cgear0', PIV['sw_cgear0'], 3.4 if v == 'A' else 3.9, 10, k)
    out += gear('cgear1', 'sw_cgear1', PIV['sw_cgear1'], 2.6 if v == 'A' else 3.0, 8, k)
    return out


def chains(k):
    v = k['v']
    out = []
    link = 3.0
    nl = 8 if v == 'A' else 10
    for c_i, a in enumerate((45, 135, 225, 315)):
        t = math.radians(a)
        base = MC + P((MR + 0.4) * math.sin(t), 0.6, -(MR + 0.4) * math.cos(t))
        side = P(math.cos(t), 0, math.sin(t))
        outv = P(math.sin(t), 0, -math.cos(t))
        for j in range(nl):
            cy = base + P(0, 1.0 + j * link * 0.82, 0)
            ax1 = side if j % 2 == 0 else outv
            ring = []
            for b in np.linspace(0, 2 * math.pi, 9)[:-1]:
                ring.append(cy + P(0, math.cos(b) * link * 0.55, 0) + ax1 * math.sin(b) * 0.9)
            # 輪の針金: 輪郭に沿って 4 角の断面の筒
            out.append(K.tube('chain%d_%d' % (c_i, j), 'chains', 'ir', ring + [ring[0]], 0.32, 4))
    return out


def clock(k):
    v = k['v']
    c = PIV['clock']
    out = []
    R = 9.0 if v == 'A' else 10.5
    n = 32
    rings = []
    for i in range(n):
        a = 2 * math.pi * i / n
        d = P(math.cos(a), math.sin(a), 0)
        rings.append([c + d * (R + 0.9 * math.cos(b)) + P(0, 0, 0.45 * math.sin(b)) for b in np.linspace(0, 2 * math.pi, 7)[:-1]])
    out.append(K.loft('clock_ring', 'clock', 'gd', rings + [rings[0]], cap0='flat', cap1='flat'))
    # 時の目盛り 12（外へ突き出る小さな菱）
    for j in range(12):
        a = 2 * math.pi * j / 12
        d = P(math.cos(a), math.sin(a), 0)
        L = 1.8 if j % 3 == 0 else 1.0
        m = c + d * (R + 0.9 + L * 0.5)
        out.append(K.tube('tick%d' % j, 'clock', 'gd', [m - d * L * 0.8, m + d * L * 0.6], [0.55 if j % 3 == 0 else 0.4, 0.0], 4, flat=0.5, up=(0, 0, 1), tip1=True))
    # 真ん中の軸と、軸から輪へ渡す 3 本の細い支え（針の根を受ける）
    out.append(K.blob('clock_hub', 'clock', 'gd', c + P(0, 0, -1.6), [1.7, 1.7, 1.3], 8, 4))
    for j in range(3):
        a = 2 * math.pi * j / 3 + math.pi / 2
        d = P(math.cos(a), math.sin(a), 0)
        out.append(K.tube('stay%d' % j, 'clock', 'gd', [c + d * 1.0 + P(0, 0, -0.8), c + d * (R - 0.4)], [0.22, 0.18], 4))
    # 針 3 本（長・中・短）
    for j, (L, w) in enumerate(((R * 0.92, 0.42), (R * 0.7, 0.55), (R * 0.45, 0.7))):
        pv = PIV['sw_hand%d' % j]
        out.append(K.blob('hand%d_root' % j, 'sw_hand%d' % j, 'gd', pv, [0.75, 0.75, 0.6], 6, 3))
        out.append(K.tube('hand%d' % j, 'sw_hand%d' % j, 'gd', [pv, pv + P(0, L * 0.7, 0), pv + P(0, L, 0)], [w, w * 1.6, 0.0], 4, flat=0.3, up=UX, tip1=True))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return moon(k) + gears(k) + chains(k) + clock(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 鎖の月と時計（ラフ）', 'B': 'B 大きな欠け・大きな歯車・長い鎖', 'C': 'C B の段を太く（8 段）'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', -35, 15)]
    W, H = 320, 320
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('ABC'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 4.6, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/pilgrim_moon_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='pilgrim_moon')
        print('parts', len(F), 'tris', tri_count(F))
