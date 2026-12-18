# -*- coding: utf-8 -*-
"""雷雲くらげ storm_jelly のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/stjl_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/stjl_gen.py bb <案> <出力.bbmodel>
モチーフ（storm_jelly_final.py）: 嵐の高地の漂う敵。浮いた傘が人へ寄り、近いと縮んで光を強め（予告 1.2 秒）、まわりへ放電する。
前は -Z。骨は今の geo のまま（bell の下に core と触手 t0〜t5。傘の支点は y40）。
横に広い雷雲の傘（平たい土台の上に大小のこぶを不揃いに重ねる）・傘の下に吊られた光る芯・縁から垂れるちぎれ雲の房・
芯のまわりから垂れる 6 本の稲妻の糸（t0・t2・t4 は床近くまで長く、t1・t3・t5 は短い。外へ少し開く）。
糸は根もとだけ淡い灰青の鞘で、その先は光るジグザグの線。
関節: 芯の吊り紐と糸の根の玉は傘の土台の中に沈める。
材質: cl 雲の青灰（下ほど暗い・こぶの上は灰白）/ ud 傘の裏の濃紺 / sh 糸の根の鞘 / gl 芯と稲妻の糸（光る）。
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
SKEL = json.loads((ROOT / 'tools/sources/storm_jelly_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 25, 0)
PICK_V = 'D'
STAGE = 0
UX = np.array((1.0, 0.0, 0.0))
UY = np.array((0.0, 1.0, 0.0))
UZ = np.array((0.0, 0.0, 1.0))


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def bell_d():
    # 雷雲の金床（かなとこ）: 丸い積雲の塔の上に、後ろへ流れる平たい金床。下は濃紺の裏と、縁から垂れる雨の幕
    out = [K.blob('base', 'bell', 'cl', P(0, 38.0, 0), [8.0, 2.2, 8.0], 12, 5)]
    out.append(K.blob('under', 'bell', 'ud', P(0, 35.9, 0), [6.8, 1.9, 6.8], 12, 4))  # 裏を厚くして糸の根を包む
    tower = [(P(0, 41.2, 0.2), 4.8), (P(3.6, 40.2, -2.2), 3.2), (P(-3.8, 40.4, 1.6), 3.4), (P(1.0, 40.0, 4.0), 3.0), (P(-1.8, 39.8, -4.2), 2.8),
             (P(0.6, 44.6, 0.8), 3.6), (P(-1.6, 46.2, 2.0), 2.8)]
    for j, (c, r) in enumerate(tower):
        out.append(K.blob('lump%d' % j, 'bell', 'cl', c, [r, r * 0.9, r], 9, 5))
    out.append(K.blob('anvil', 'bell', 'cl', P(0, 48.4, 2.6), [8.6, 1.5, 9.6], 12, 4))
    out.append(K.blob('anvil_lip', 'bell', 'cl', P(0, 47.6, 9.4), [6.0, 1.1, 3.2], 8, 3))
    for j, a in enumerate(range(10, 360, 40)):  # 雨の幕（縁から垂れる、長さは不揃い）
        t = math.radians(a)
        ln = 2.4 + 1.6 * (math.sin(j * 2.7) ** 2)
        c = P(6.6 * math.sin(t), 36.4 - ln * 0.6, 6.6 * math.cos(t))
        out.append(K.blob('rain%d' % j, 'bell', 'ud', c, [1.5, ln, 0.4], 5, 3, rot=K.rot_m(ry=a)))
    return out


def bell(k):
    v = k['v']
    if v == 'D':
        return bell_d()
    S = 1.0 if v == 'A' else 1.1
    out = [K.blob('base', 'bell', 'cl', P(0, 38.2, 0), [8.4 * S, 2.4, 8.4 * S], 12, 5)]
    out.append(K.blob('under', 'bell', 'ud', P(0, 36.6, 0), [6.6 * S, 1.0, 6.6 * S], 10, 3))
    lumps = [(P(0, 41.6, 0.4), 4.6), (P(4.2, 40.6, -1.6), 3.4), (P(-4.0, 40.8, 1.8), 3.6), (P(-1.6, 40.2, -4.6), 3.0),
             (P(2.2, 40.0, 4.4), 3.0), (P(5.6, 39.6, 3.2), 2.4), (P(-5.8, 39.4, -2.6), 2.4)]
    if v != 'A':
        lumps += [(P(1.4, 44.6, -1.0), 2.6), (P(-2.6, 43.4, 2.4), 2.2)]
    for j, (c, r) in enumerate(lumps):
        c = P(c[0] * S, c[1], c[2] * S)
        out.append(K.blob('lump%d' % j, 'bell', 'cl', c, [r, r * 0.85, r], 9, 4))
    # 縁から垂れるちぎれ雲
    for j, a in enumerate(range(15, 360, 50)):
        t = math.radians(a)
        c = P(7.4 * S * math.sin(t), 36.2 - 0.4 * (j % 2), 7.4 * S * math.cos(t))
        out.append(K.blob('rag%d' % j, 'bell', 'cl', c, [1.5, 1.1 + 0.4 * (j % 2), 1.5], 7, 3))
    if v == 'C':  # まわりに浮く小さな雲
        for j, (x, y, z) in enumerate(((10.6, 42.0, 3.0), (-10.0, 40.6, -4.4), (3.0, 45.4, 9.0))):
            out.append(K.blob('puff%d' % j, 'bell', 'cl', P(x, y, z), [1.5, 1.2, 1.5], 7, 3))
    return out


def core(k):
    v = k['v']
    R = 2.6 if v == 'A' else 3.0
    out = [K.tube('stalk', 'core', 'sh', [P(0, 38.4, 0), P(0, 35.4, 0)], [0.9, 0.7], 6)]
    out.append(K.blob('core', 'core', 'gl', P(0, 34.2, 0), [R, R * 0.95, R], 8, 4, rot=K.rot_m(ry=22)))
    if v == 'D':  # 芯から四方へ跳ねる短い稲妻の棘（芯の中から生やす）
        for j in range(4):
            a = math.radians(45 + 90 * j)
            d = P(math.sin(a), -0.35, math.cos(a))
            c0 = P(0, 34.2, 0)
            out.append(K.tube('spark%d' % j, 'core', 'gl', [c0 + d * 1.5, c0 + d * 3.6 + P(0, 0.8, 0), c0 + d * 5.0 - P(0, 0.4, 0)], [0.55, 0.4, 0.0], 4, tip1=True))
    return out


def tendril(k, bone):
    v = k['v']
    pv = PIV[bone]
    i = int(bone[1])
    longer = i % 2 == 0
    y1 = 8.0 if longer else 16.0
    d = P(pv[0], 0, pv[2])
    d = d / np.linalg.norm(d)
    perp = np.cross(d, UY)
    A = {'A': 0.9, 'D': 1.9}.get(v, 1.3)
    out = [K.blob('tk%d' % i, bone, 'sh', pv + P(0, 1.5, 0) - d * 0.5, [1.6, 2.1, 1.6], 6, 3)]
    sheath_end = pv + P(0, -6.0, 0) + d * 0.6
    out.append(K.tube('sheath%d' % i, bone, 'sh', [pv + P(0, 0.2, 0), sheath_end], [0.85, 0.55], 6))
    n = 7 if longer else 4
    pts = [sheath_end + P(0, 0.6, 0)]
    for j in range(1, n + 1):
        f = j / n
        y = sheath_end[1] + (y1 - sheath_end[1]) * f
        base = sheath_end + d * (math.tan(math.radians(10)) * (sheath_end[1] - y)) + P(0, y - sheath_end[1], 0)
        pts.append(base + perp * (A if j % 2 else -A) * (0.5 + 0.5 * f) * (1 if j < n else 0.3))
    rad = [0.42] + [0.38 - 0.25 * j / n for j in range(1, n)] + [0.0]
    if v == 'D':
        rad = [0.62] + [0.58 - 0.3 * j / n for j in range(1, n)] + [0.0]
    out.append(K.tube('bolt%d' % i, bone, 'gl', pts, rad, 4, tip1=True))
    if v == 'D' and longer:  # 長い糸は途中で枝分かれする
        b0 = pts[3]
        side = perp * (1 if pts[3][0] * perp[0] + pts[3][2] * perp[2] >= 0 else -1)
        out.append(K.tube('fork%d' % i, bone, 'gl', [b0 + P(0, 0.3, 0), b0 + side * 1.8 + d * 0.8 - P(0, 2.2, 0), b0 + side * 1.0 + d * 2.2 - P(0, 4.6, 0)], [0.42, 0.3, 0.0], 4, tip1=True))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    out = bell(k) + core(k)
    for i in range(6):
        out += tendril(k, 't%d' % i)
    return out


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 雷雲くらげ（ラフ）', 'B': 'B 傘とこぶ・芯・稲妻の振れを大きく', 'C': 'C B にまわりに浮く小さな雲', 'D': 'D 丸い積雲の塔と後ろへ流れる金床・雨の幕・芯の棘・太く枝分かれする稲妻'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め上', -35, 30)]
    W, H = 300, 360
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('BD'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 7.0, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/storm_jelly_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='storm_jelly')
        print('parts', len(F), 'tris', tri_count(F))
