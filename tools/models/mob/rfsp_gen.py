# -*- coding: utf-8 -*-
"""逆さ砂の蛇 rift_serpent のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/rfsp_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/rfsp_gen.py bb <案> <出力.bbmodel>
モチーフ（rift_serpent_final.py）: 月の世界・下弦の淵の敵。割れた砂時計からこぼれた月の砂が蛇の形になったもの。動かず、砂の礫を吐き、寄られると潜る。
前は -Z、左は -X。横に倒れて半ば埋もれた銀の砂時計（骨 base。左の玉は無事で砂が下に溜まる。右の玉は割れて硝子の破片が立つ）。
割れた玉から砂の胴が 3 節で S に立ち上がり（骨 seg1〜3）、頭は三日月の嘴（上あごの先が下へ、下あご = 骨 jaw の先が上へ反る）・銀の角 2 本・星の目。
割れ目のまわりに浮く硝子の欠片。
関節: 節の管は次の支点より先まで伸ばし、子の支点の玉をその中に埋める。割れた玉の椀に 1 節目の玉を埋める。
材質: sd 青灰の月の砂 / mn 灰の砂の山 / sv 銀 / gs 淡い水色の硝子 / gl 光る砂の流れ。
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
SKEL = json.loads((ROOT / 'tools/sources/rift_serpent_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (-5, 14, 0)
PICK_V = 'D'
STAGE = 0
UX = (1, 0, 0)


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}
BR = P(-3.4, 5.0, 0.0)   # 割れた玉の中心
IN = P(-12.8, 5.0, 0.0)  # 無事な玉の中心


def ext(a, b, L):
    d = (b - a) / np.linalg.norm(b - a)
    return b + d * L


def base(k):
    v = k['v']
    out = []
    out.append(K.blob('mound', 'base', 'mn', P(-8.0, 0.6, 0.2), [12.0, 2.6, 6.4], 12, 4, fn=lambda p, d: P(p[0], max(p[1], 0.0), p[2])))
    # 無事な玉と首
    out.append(K.blob('bulb_in', 'base', 'gs', IN, [4.2, 3.6, 3.6], 10, 5))
    out.append(K.tube('neck', 'base', 'sv', [IN + P(3.4, 0, 0), BR + P(-3.2, 0, 0)], [1.1, 1.1], 8))
    # 割れた玉: 下の椀だけ、縁に立つ硝子の破片
    out.append(K.blob('bulb_br', 'base', 'gs', BR, [3.8, 3.4, 3.4], 10, 5, fn=lambda p, d: P(p[0], min(p[1], BR[1] + 0.8), p[2])))
    ns = 5 if v == 'A' else 7
    for j in range(ns):
        a = 2 * math.pi * j / ns + 0.3
        b = BR + P(3.0 * math.cos(a), 0.5, 2.9 * math.sin(a))
        L = (1.8 + 1.2 * ((j * 7) % 3) / 2) * (1.0 if v == 'A' else 1.3)
        out.append(K.tube('shard%d' % j, 'base', 'gs', [b, b + P(0.3 * math.cos(a), L, 0.3 * math.sin(a))], [0.55, 0.0], 4, flat=0.35, up=(-math.sin(a), 0, math.cos(a)), tip1=True))
    # 枠: 両端の円板と上の柱 2 本（下の柱は砂に埋まる）
    for j, x in enumerate((IN[0] - 4.8, BR[0] + 4.4)):
        out.append(K.tube('plate%d' % j, 'base', 'sv', [P(x - 0.45, 5.0, 0), P(x + 0.45, 5.0, 0)], [4.6, 4.6], 10))
    for z in (-3.4, 3.4):
        out.append(K.tube('post%d' % (z > 0), 'base', 'sv', [P(IN[0] - 4.8, 8.6, z), P(BR[0] + 4.4, 8.6, z)], [0.5, 0.5], 6))
    # 浮く硝子の欠片
    nf = 3 if v != 'C' else 5
    for j in range(nf):
        a = 2 * math.pi * j / nf + 0.8
        c = BR + P(4.6 * math.cos(a), 5.2 + 1.2 * (j % 2), 4.2 * math.sin(a))
        out.append(K.tube('float%d' % j, 'base', 'gs', [c + P(0, -1.6, 0), c, c + P(0.3, 1.6, 0.1)], [0.0, 1.0, 0.0], 4, flat=0.4, up=UX, tip0=True, tip1=True))
    if v == 'C':  # 割れた玉からこぼれる砂の流れ（光る）
        for j, (dx, dz) in enumerate(((3.2, -1.6), (2.4, 2.0))):
            b = BR + P(dx, 0.4, dz)
            out.append(K.tube('stream%d' % j, 'base', 'gl', [b, b + P(0.8, -1.8, 0.2), b + P(1.2, -4.2, 0.3)], [0.4, 0.34, 0.5], 5))
    return out


def body(k):
    v = k['v']
    T = 1.0 if v == 'A' else 1.15
    out = []
    s1, s2, s3, hd = PIV['seg1'], PIV['seg2'], PIV['seg3'], PIV['head']
    out.append(K.blob('k1', 'seg1', 'sd', s1, [1.5, 1.5, 1.5], 7, 3))
    m1 = P(-0.4, 8.6, 1.0)
    out.append(K.tube('body1', 'seg1', 'sd', [s1 + P(0, -0.6, 0), m1, s2, ext(m1, s2, 2.4)], [2.4 * T, 2.6 * T, 2.3 * T, 1.9 * T], 8))
    out.append(K.blob('k2', 'seg2', 'sd', s2, [1.3, 1.3, 1.3], 7, 3))
    m2 = P(1.8, 17.0, -1.6)
    out.append(K.tube('body2', 'seg2', 'sd', [s2, m2, s3, ext(m2, s3, 2.2)], [2.2 * T, 2.2 * T, 2.0 * T, 1.6 * T], 8))
    out.append(K.blob('k3', 'seg3', 'sd', s3, [1.2, 1.2, 1.2], 7, 3))
    m3 = P(-2.4, 24.6, -1.0)
    out.append(K.tube('body3', 'seg3', 'sd', [s3, m3, hd, ext(m3, hd, 2.0)], [1.9 * T, 1.8 * T, 1.6 * T, 1.3 * T], 8))
    if v == 'D':
        # 背の三日月の銀の鰭（節ごとに 1 枚、上ほど小さい。月の欠けの形）
        for j, (bone, a, b, r, sz) in enumerate((('seg1', s1, s2, 2.6, 1.8), ('seg2', s2, s3, 2.3, 1.5), ('seg3', s3, hd, 1.9, 1.2))):
            m = (a + b) / 2
            ax = (b - a) / np.linalg.norm(b - a)
            bk = np.cross(ax, UX)
            bk = bk if bk[2] > 0 else -bk
            root0, root1 = m - ax * 1.6 * sz + bk * (r - 0.5), m + ax * 1.6 * sz + bk * (r - 0.5)
            out.append(K.tube('fin%d' % j, bone, 'sv', [root0, m - ax * 0.6 * sz + bk * (r + 2.2 * sz), m + ax * 1.2 * sz + bk * (r + 3.0 * sz) + ax * 0.6, m + ax * 2.6 * sz + bk * (r + 2.4 * sz)],
                               [0.7 * sz, 0.75 * sz, 0.5 * sz, 0.0], 4, flat=0.3, up=tuple(ax), tip1=True))
            out.append(K.tube('finr%d' % j, bone, 'sv', [root0, root1], [0.6 * sz, 0.6 * sz], 4))
        # 胴の節ごとに砂がこぼれる段（胴の太さの輪の縁: 砂がずり落ちて溜まった襞）
        for j, (bone, c, nx, rr) in enumerate((('seg1', s2 + P(0, -1.2, 0), (s2 - m1), 2.5 * T), ('seg2', s3 + P(0, -1.0, 0), (s3 - m2), 2.2 * T))):
            ax = nx / np.linalg.norm(nx)
            out.append(K.tube('lip%d' % j, bone, 'sd', [c - ax * 0.5, c + ax * 0.3], [rr + 0.5, rr + 0.1], 8))
    return out


def head(k):
    v = k['v']
    hd = PIV['head']
    B = 1.0 if v == 'A' else 1.25
    hc = P(-1.0, 29.0, -3.8)
    out = [K.blob('hk', 'head', 'sd', hd, [1.1, 1.1, 1.1], 6, 3)]
    out.append(K.blob('skull', 'head', 'sd', hc, [2.7, 2.3, 3.2], 9, 4))
    # 上あご: 前へ出て先が下へ反る（銀）
    out.append(K.tube('beak_up', 'head', 'sv', [hc + P(0, 0.6, -2.0), hc + P(0, 0.7, -4.2 * B), hc + P(0, -0.6, -5.8 * B), hc + P(0, -2.4, -6.4 * B)], [1.2, 0.95, 0.6, 0.0], 6, flat=0.7, up=UX, tip1=True))
    for s in (1, -1):
        b = hc + P(s * 1.3, 1.4, 0.4)
        out.append(K.tube('horn_' + ('r' if s > 0 else 'l'), 'head', 'sv', [b, b + P(s * 0.8, 1.8 * B, 2.0 * B), b + P(s * 1.0, 2.4 * B, 4.4 * B)], [0.55, 0.4, 0.0], 5, tip1=True))
    return out


def jaw(k):
    v = k['v']
    B = 1.0 if v == 'A' else 1.25
    pv = PIV['jaw']
    out = [K.blob('jk', 'jaw', 'sv', pv, [0.75, 0.7, 0.75], 6, 3)]
    out.append(K.tube('beak_lo', 'jaw', 'sv', [pv + P(0, -0.3, -0.2), pv + P(0, -1.2, -2.2 * B), pv + P(0, -0.6, -3.6 * B), pv + P(0, 1.0, -4.2 * B)], [0.8, 0.7, 0.45, 0.0], 6, flat=0.7, up=UX, tip1=True))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return base(k) + body(k) + head(k) + jaw(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'D': 'D C に背の三日月の銀の鰭 3 枚と、節ごとの砂の襞', 'A': 'A 割れた砂時計の砂の蛇（ラフ）', 'B': 'B 胴と嘴を太く、破片を多く', 'C': 'C B にこぼれる砂の流れと浮く欠片 5 つ'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', -35, 15)]
    W, H = 300, 300
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('CD'):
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
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/rift_serpent_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='rift_serpent')
        print('parts', len(F), 'tris', tri_count(F))
