# -*- coding: utf-8 -*-
"""月秤 moon_scale のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/msca_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/msca_gen.py bb <案> <出力.bbmodel>
モチーフ（moon_scale_final.py）: 月の土地・上弦の崖の主。天秤を担ぐ巨人。皿を傾けて人を滑らせ、錘を落とし、跳んで皿を叩き割る。前は -Z、左は -X。
前かがみの石の巨人。胸と肩が高く、頭は肩より低く前へ突き出る。肩に長い棹（骨 beam）を担ぎ、真ん中に天秤の針、両端から鎖で岩の皿。
腕は長く垂れ、拳は大きい（右の拳がより大きい）。顔は三日月の仮面（左へ張り出す非対称）。肩・腕・膝に淡い月の岩（左肩が大きい）。
材質: st 暗い藤灰の石 / s2 より暗い石（関節・顎）/ mr 月の岩（骨の白）/ mk 仮面 / br 古い青銅（棹・針）/ ch 鎖 / pr 皿の岩 / cr 背の月の結晶（光る）。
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
SKEL = json.loads((ROOT / 'tools/sources/moon_scale_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 32, 0)
PICK_V = 'B'
STAGE = 0
UZ = (0, 0, 1)


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def ell(y, rx, rz, cz=0.0, n=14):
    return [P(rx * math.sin(2 * math.pi * i / n), y, cz - rz * math.cos(2 * math.pi * i / n)) for i in range(n)]


def rock(name, bone, c, r, seed=0):
    """面の粗い月の岩（低い分割の球を頂点ごとに少し押し引き）"""
    rng = np.random.RandomState(seed)
    k = rng.uniform(0.82, 1.12, 64)

    def fn(p, d, c=np.asarray(c, float)):
        i = int(abs(d[0] * 7 + d[1] * 13 + d[2] * 17) * 10) % 64
        return c + (p - c) * k[i]
    return K.blob(name, bone, 'mr', c, r, 6, 4, fn=fn)


def body(k):
    v = k['v']
    out = []
    rings = [ell(19.0, 7.4, 5.2, 0.5), ell(24.0, 8.6, 6.2, 0.4), ell(30.0, 9.6, 7.0, 0.0), ell(36.0, 11.4, 8.2, -1.2),
             ell(42.0, 12.0, 8.4, -2.0), ell(46.0, 10.4, 7.2, -1.0), ell(48.6, 7.6, 6.0, -0.4), ell(50.8, 4.6, 4.4, -0.8)]
    out.append(K.loft('torso', 'body', 'st', rings))
    out.append(K.blob('hump', 'body', 'st', P(0, 46.0, 6.2), [7.6, 4.0, 3.6], 10, 4))
    out.append(K.loft('belt', 'body', 's2', [ell(22.6, 8.5, 6.1, 0.4), ell(25.4, 8.9, 6.4, 0.4)]))
    # 背の月の結晶（中心から右へずれた大小）
    cry = [(2.5, 6.0, 11.0, 1.6, -18, -8), (-1.5, 6.4, 7.5, 1.3, -24, 14), (5.8, 4.6, 6.0, 1.1, -8, -26), (0.5, 8.2, 5.0, 1.0, -40, 4)]
    if v == 'B':
        cry += [(-4.6, 5.2, 8.6, 1.3, -14, 26), (3.6, 8.8, 7.0, 1.2, -46, -10)]
    for i, (x, z, h, w, rx, rz) in enumerate(cry):
        a, b = math.radians(rx), math.radians(rz)
        d = np.array([-math.sin(b), math.cos(a) * math.cos(b), -math.sin(a) * math.cos(b) * -1.0])
        d = d / np.linalg.norm(d)
        base = P(x, 47.6, z)
        out.append(K.tube('cry%d' % i, 'body', 'cr', [base - d * 1.4, base + d * h * 0.7, base + d * h], [w, w * 0.9, 0.0], 5, tip1=True))
    out.append(rock('back_rock', 'body', P(-4.5, 48.4, 4.4), [2.8, 1.9, 2.8], 1))
    return out


def head(k):
    out = []
    # 首は支点の近く（胸の上の奥）から出す（咆哮で 30° 上を向いても胸に埋まる）。後ろは棹の軸受けと重ねない
    out.append(K.tube('neck', 'head', 'st', [P(0, 48.4, -3.4), P(0, 46.2, -8.0), P(0, 44.2, -12.6)], [2.6, 3.2, 3.2], 8))
    out.append(K.blob('skull', 'head', 'st', P(0, 42.6, -15.6), [5.2, 4.8, 5.4], 10, 5))
    out.append(K.blob('brow', 'head', 'st', P(0, 45.8, -19.2), [5.8, 1.8, 2.4], 10, 3))
    out.append(K.blob('jaw', 'head', 's2', P(0, 37.8, -16.0), [4.4, 1.5, 4.2], 8, 3))
    # 三日月の仮面（左へ張り出す弧。太い真ん中・細い先）
    cx, cy, R = 1.6, 42.0, 8.4
    angs = np.linspace(100, 268, 9)
    th = [0.6, 1.1, 1.5, 1.75, 1.8, 1.75, 1.5, 1.1, 0.6]
    pts = [P(cx + R * math.cos(math.radians(a)), cy + R * math.sin(math.radians(a)), -21.4 + 0.9 * abs(math.cos(math.radians(a)))) for a in angs]
    out.append(K.tube('mask', 'head', 'mk', pts, th, 6, flat=0.6, up=UZ))
    out.append(K.tube('mask_strap', 'head', 'mk', [P(-6.0, 43.8, -19.8), P(-4.8, 44.0, -16.4)], [0.6, 0.6], 4))
    return out


def arms(k):
    v = k['v']
    out = []
    for bone in ('arm_l', 'arm_r'):
        s = -1 if PIV[bone][0] < 0 else 1
        sd = '_l' if s < 0 else '_r'
        out.append(K.blob('shoulder' + sd, bone, 'st', P(s * 11.4, 41.0, -1.6), [4.6, 4.4, 5.4], 9, 4))
        out.append(K.tube('upper' + sd, bone, 'st', [P(s * 12.4, 40.0, -2.0), P(s * 15.0, 34.0, -2.0), P(s * 16.0, 29.6, -2.0)], [3.6, 3.3, 3.1], 8))
        out.append(K.blob('elbow' + sd, bone, 's2', P(s * 16.0, 29.6, -2.0), [3.5, 3.2, 3.8], 8, 4))
        out.append(K.tube('fore' + sd, bone, 'st', [P(s * 16.0, 29.6, -2.0), P(s * 16.3, 23.0, -6.4), P(s * 16.4, 17.6, -10.6)], [3.8, 3.7, 3.4], 8))
        big = 1.2 if s > 0 else 1.0
        out.append(K.blob('fist' + sd, bone, 'st', P(s * 16.3, 14.6 - (big - 1) * 2, -12.2), [4.3 * big, 4.0 * big, 4.3 * big], 9, 4))
        out.append(rock('fore_rock' + sd, bone, P(s * 19.4, 24.4, -4.6), [1.8, 2.8, 2.2], 3 + (s > 0)))
        out.append(rock('sh_rock' + sd, bone, P(s * 13.4, 45.2, -1.6), [4.6, 3.2, 5.0] if s < 0 else [3.4, 2.4, 3.8], 5 + (s > 0)))
        if s < 0:
            out.append(rock('sh_rock2_l', bone, P(-16.4, 47.6, 1.0), [2.6, 2.2, 2.6], 7))
        if v == 'B' and s > 0:
            out.append(rock('sh_rock2_r', bone, P(14.8, 47.4, 2.4), [1.8, 1.6, 1.8], 8))
    return out


def legs(k):
    out = []
    for bone in ('leg_l', 'leg_r'):
        s = -1 if PIV[bone][0] < 0 else 1
        sd = '_l' if s < 0 else '_r'
        out.append(K.tube('thigh' + sd, bone, 'st', [P(s * 5.6, 24.0, 0.4), P(s * 6.4, 18.0, -0.6), P(s * 6.6, 13.0, -1.6)], [4.3, 4.2, 3.9], 8))
        out.append(K.blob('knee' + sd, bone, 's2', P(s * 6.6, 12.8, -1.8), [3.7, 3.4, 3.8], 8, 4))
        out.append(K.tube('shin' + sd, bone, 'st', [P(s * 6.6, 12.8, -1.4), P(s * 6.7, 7.4, -0.4), P(s * 6.8, 3.0, 0.2)], [3.8, 3.6, 3.3], 8))
        out.append(K.blob('foot' + sd, bone, 's2', P(s * 6.8, 2.0, -2.6), [4.8, 2.1, 6.8], 9, 4, fn=lambda p, d: P(p[0], max(p[1], 0.0), p[2])))
        for j, dx in enumerate((-3.2, 0.0, 3.2)):
            out.append(K.tube('toe%d%s' % (j, sd), bone, 'mr', [P(s * 6.8 + dx, 1.2, -7.4), P(s * 6.8 + dx, 1.0, -10.4)], [1.2, 0.8], 5))
        out.append(rock('knee_rock' + sd, bone, P(s * 6.8, 12.4, -5.4), [3.0, 2.4, 1.6], 9 + (s > 0)))
    return out


def beam(k):
    v = k['v']
    out = []
    y = 46.2
    out.append(K.tube('pole', 'beam', 'br', [P(-32.4, y, 0), P(-16, y, 0), P(0, y, 0), P(16, y, 0), P(32.4, y, 0)], 1.35, 6, up=(0, 1, 0)))
    out.append(K.blob('hub', 'beam', 'br', P(0, y, 0), [2.5, 2.4, 1.6], 8, 4))
    out.append(K.tube('needle', 'beam', 'br', [P(0, y + 1.6, 0), P(0, 57.4, 0)], [0.7, 0.55], 6))
    arc = [P(3.2 * math.cos(math.radians(a)), 60.6 + 3.2 * math.sin(math.radians(a)), 0) for a in np.linspace(200, 340, 7)]
    out.append(K.tube('needle_moon', 'beam', 'br', arc, [0.3, 0.6, 0.8, 0.85, 0.8, 0.6, 0.3], 5, flat=0.6, up=UZ))
    out.append(K.tube('needle_stem', 'beam', 'br', [P(0, 57.0, 0), P(0, 57.8, 0)], [0.6, 0.6], 5))
    for s in (-1, 1):
        sd = '_l' if s < 0 else '_r'
        X = s * 32.0
        out.append(K.blob('knob' + sd, 'beam', 'br', P(X + s * 0.6, y, 0), [2.2, 2.3, 2.2], 8, 4))
        top = P(X, y - 1.6, 0)
        for j, (bx, bz) in enumerate(((-4.6, 0.0), (4.6, 0.0), (0.0, -4.6), (0.0, 4.6))):
            out.append(K.tube('chain%d%s' % (j, sd), 'beam', 'ch', [top, P(X + bx, 37.2, bz)], [0.4, 0.4], 4))
        out.append(K.loft('pan' + sd, 'beam', 'pr', [[P(X + r * math.cos(2 * math.pi * i / 12), yy, r * math.sin(2 * math.pi * i / 12)) for i in range(12)]
                                                       for yy, r in ((33.2, 3.6), (35.0, 5.2), (36.8, 6.2), (37.6, 6.4))]))
        out.append(K.tube('pan_rim' + sd, 'beam', 'mr', [P(X + 6.2 * math.cos(2 * math.pi * i / 16), 37.4, 6.2 * math.sin(2 * math.pi * i / 16)) for i in range(17)], 0.55, 4))
        if v == 'C':  # 皿の下の錘
            out.append(K.tube('wchain' + sd, 'beam', 'ch', [P(X, 33.6, 0), P(X, 29.0, 0)], [0.4, 0.4], 4))
            out.append(rock('weight' + sd, 'beam', P(X, 27.0, 0), [2.4, 2.4, 2.4], 11 + (s > 0)))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return body(k) + head(k) + arms(k) + legs(k) + beam(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 天秤を担ぐ巨人（ラフ）', 'B': 'B 背の結晶と肩の岩を増やす', 'C': 'C 皿の下に錘'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', -35, 15)]
    W, H = 300, 300
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('ABC'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 3.6, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/moon_scale_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='moon_scale')
        print('parts', len(F), 'tris', tri_count(F))
