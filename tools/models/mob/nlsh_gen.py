# -*- coding: utf-8 -*-
"""名のない形 nameless_shape のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/nlsh_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/nlsh_gen.py bb <案> <出力.bbmodel>
モチーフ（nameless_shape_final.py）: 深みの敵。宙に浮いて人との距離を保ち、狙いの線を見せてから欠片を撃つ。前は -Z。
中身の抜けた卵形の殻が上で折れ、折れた上の蓋は椀から離れて浮き、前へ口を開くように傾く（骨 core）。口の奥に光る核。
殻の縁は不揃いに欠けた歯（骨 shard。歯の根は殻の壁の中）。殻の下から黒い膜が千切れて垂れ（骨 cloth・hem）、
まわりを殻の欠片が大小ふぞろいに回る（骨 ring）。
材質: sh 古い骨の灰白の殻 / cl 深みの青黒の膜 / co 核（冷たい藤色、光る）。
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
SKEL = json.loads((ROOT / 'tools/sources/nameless_shape_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 11, 0)
PICK_V = 'D'
STAGE = 0


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}
N = 14


def ring(y, r, jag=0.0, n=N, ph=0.0):
    return [P(r * (1 + (jag if i % 2 else -jag)) * math.sin(2 * math.pi * i / n + ph), y, -r * (1 + (jag if i % 2 else -jag)) * math.cos(2 * math.pi * i / n + ph)) for i in range(n)]


def ring_y(y, r, jag=0.0, n=N, ph=0.0):
    """縁の輪: 高さが上下にふぞろいに欠ける（割れた殻の縁）。"""
    dy = [0.0, 0.9, -0.2, 0.5, 1.2, -0.1, 0.7, 0.2, 1.0, -0.2, 0.4, 0.9, 0.0, 0.6]
    return [P(r * math.sin(2 * math.pi * i / n + ph), y + jag * dy[i % len(dy)], -r * math.cos(2 * math.pi * i / n + ph)) for i in range(n)]


# 椀の外の形（y, 外の半径）。内は外より 0.8 内側
CUP = [(5.6, 1.6), (6.6, 3.0), (8.2, 4.0), (10.4, 4.5), (12.6, 4.4)]


def cup(k):
    jg = 1.0 if k['v'] == 'D' else 0.0  # D: 割れた縁は高さがふぞろい
    outer = [ring_y(y, r, jg if y == CUP[-1][0] else 0.0) for y, r in CUP[1:]]
    inner = [ring_y(y, max(r - 0.8, 0.4), jg if y == CUP[-1][0] else 0.0) for y, r in reversed(CUP[1:])]
    inner[-1] = ring(CUP[1][0] + 0.8, 2.0)
    return K.loft('cup', 'core', 'sh', outer + inner, cap0='tip', tip0=P(0, 5.0, 0), cap1='tip', tip1=P(0, 6.6, 0))


def lid(k):
    """浮いた蓋: 下が開いた伏せた椀（内と外の 2 枚）を前へ口を開くように傾ける"""
    prof = [(15.2, 4.4), (17.2, 4.2), (18.8, 3.2), (19.8, 1.8)]
    # 外の輪（上→下）から縁で折り返して内の輪（下→上）。頂は外の天辺と内の天辺
    jg = -0.9 if k['v'] == 'D' else 0.0  # 蓋の縁は下へ欠ける
    rings = [ring_y(y, r, jg if y == prof[0][0] else 0.0) for y, r in reversed(prof)] + [ring_y(y, max(r - 0.8, 0.4), jg if y == prof[0][0] else 0.0) for y, r in prof[:-1]]
    part = K.loft('lid', 'core', 'sh', rings, cap0='tip', tip0=P(0, 20.6, 0), cap1='tip', tip1=P(0, 18.4, 0))
    piv = P(0, 15.2, 4.6)
    ax, az = math.radians(44), math.radians(10)  # 後ろの縁を支点に前を持ち上げる
    Rx = np.array([[1, 0, 0], [0, math.cos(ax), -math.sin(ax)], [0, math.sin(ax), math.cos(ax)]])
    Rz = np.array([[math.cos(az), -math.sin(az), 0], [math.sin(az), math.cos(az), 0], [0, 0, 1]])
    part.V = (part.V - piv) @ (Rz @ Rx).T + piv + P(0, 1.4, 0.4)
    return part


def core(k):
    out = [cup(k), lid(k)]
    out.append(K.blob('core_orb', 'core', 'co', P(0, 11.6, 0), [2.3, 2.3, 2.3], 8, 5))
    out.append(K.blob('core_in', 'core', 'co', P(0, 14.0, -0.2), [1.4, 1.0, 1.4], 6, 3))
    if k['v'] == 'D':
        # 殻の外を走る割れの稜（盛り上がった細い筋 3 本。口の縁から下へ枝分かれ）
        for j, (deg, y0, y1, bend) in enumerate(((-20, 12.4, 6.8, 18), (110, 12.4, 7.6, -22), (220, 12.2, 8.2, 14))):
            pts = []
            for t in np.linspace(0, 1, 4):
                y = y0 + (y1 - y0) * t
                r = np.interp(y, [c[0] for c in CUP], [c[1] for c in CUP]) + 0.12
                a = math.radians(deg + bend * t * (1 if int(t * 3) % 2 else -0.5))
                pts.append(P(r * math.sin(a), y, -r * math.cos(a)))
            out.append(K.tube('crack%d' % j, 'core', 'sh', pts, [0.32, 0.28, 0.24, 0.0], 4, tip1=True))
    return out


def teeth(k):
    v = k['v']
    out = []
    t = [(-30, 2.6), (40, 1.4), (95, 2.0), (150, 1.0), (205, 2.4), (265, 1.2), (320, 1.8)]
    if v in ('B', 'D'):
        t = [(a, h * 1.35) for a, h in t]
    for i, (deg, h) in enumerate(t):
        a = math.radians(deg)
        d = P(math.sin(a), 0, -math.cos(a))
        tg = P(math.cos(a), 0, math.sin(a))
        b = d * 4.0 + P(0, 11.0, 0)
        tip = d * (4.0 + 0.5) + P(0, 12.6 + h, 0) + tg * (0.4 if i % 2 else -0.4)
        out.append(K.tube('tooth%d' % i, 'shard', 'sh', [b, b + P(0, 1.6, 0), tip], [0.6, 0.55, 0.0], 4, flat=0.42, up=tuple(tg), tip1=True))
    return out


def cloth(k):
    out = []
    for j, a in enumerate((0, 60, 120, 180, 240, 300)):
        t = math.radians(a + 15)
        d = P(math.sin(t), 0, -math.cos(t))
        ln = (5.2, 3.6, 4.6, 3.0, 5.6, 4.0)[j] * (1.35 if k['v'] == 'D' else 1.0)
        top = d * 1.6 + P(0, 6.4, 0)
        out.append(K.tube('cloth%d' % j, 'cloth', 'cl', [top, top + d * 0.6 + P(0, -ln * 0.5, 0), top + d * 0.9 + P(0.2, -ln, 0)], [1.1, 1.0, 0.0], 4, flat=0.2, up=tuple(np.cross(d, P(0, 1, 0))), tip1=True))
    for j, a in enumerate((45, 225)):
        t = math.radians(a)
        d = P(math.sin(t), 0, -math.cos(t))
        top = d * 0.8 + P(0, 4.0, 0)
        out.append(K.tube('hem%d' % j, 'hem', 'cl', [top, top + d * 0.5 + P(0, -2.6, 0), top + d * 0.8 + P(0, -4.6, 0)], [0.9, 0.8, 0.0], 4, flat=0.2, up=tuple(np.cross(d, P(0, 1, 0))), tip1=True))
    return out


def frags(k):
    v = k['v']
    out = []
    fr = [(0, 7.4, 14.0, 2.3, 2.0), (62, 8.2, 17.4, 1.3, 1.2), (118, 7.2, 11.6, 1.8, 1.5), (176, 8.4, 15.6, 2.6, 1.7), (236, 7.6, 9.6, 1.1, 1.3), (298, 8.0, 12.8, 1.6, 2.2)]
    if v == 'D':  # 大きな欠片を 2 枚足し、全体を少し大きく
        fr = [(a, r * 1.08, y, w * 1.2, h * 1.2) for a, r, y, w, h in fr] + [(90, 9.4, 20.0, 3.0, 2.4), (210, 9.0, 7.0, 2.6, 2.0)]
    if v == 'C':
        fr += [(30, 10.4, 10.4, 0.8, 0.8), (150, 10.8, 18.6, 0.9, 0.7), (270, 10.2, 16.0, 0.7, 0.9)]
    for i, (deg, r, y, w, h) in enumerate(fr):
        a = math.radians(deg)
        c = P(r * math.sin(a), y, -r * math.cos(a))
        d = P(math.sin(a), 0, -math.cos(a))
        tg = P(math.cos(a), 0, math.sin(a))
        # 殻の欠片: 外へ反った薄い板（中が膨らむ）
        pts = [c - tg * w, c - tg * w * 0.3 + d * 0.25, c + tg * w * 0.3 + d * 0.25, c + tg * w]
        out.append(K.tube('frag%d' % i, 'ring', 'sh', pts, [h * 0.45, h, h * 0.9, h * 0.35], 5, flat=0.22, up=(0, 1, 0), twist=0.15 * (1 if i % 2 else -1)))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return core(k) + teeth(k) + cloth(k) + frags(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'D': 'D B に割れた縁のぎざぎざ（椀と蓋）・殻の割れの稜 3 本・大きな欠片 2 枚・長い膜', 'A': 'A 折れた殻（ラフ）', 'B': 'B 長い欠けた歯', 'C': 'C 小さな欠片を増やす'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', -35, 20)]
    W, H = 300, 260
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('BD'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 7.5, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/nameless_shape_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='nameless_shape')
        print('parts', len(F), 'tris', tri_count(F))
