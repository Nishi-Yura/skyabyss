# -*- coding: utf-8 -*-
"""押し石 push_stone のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/psto_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/psto_gen.py bb <案> <出力.bbmodel> [<段 0〜2>]
モチーフ（tools/rough/lowpoly/moon/push_stone.py の採用案 A 目のある輪石）: 上弦の崖の宙に浮く岩。
縦に浮く岩の輪（骨 ring、Z で回る）の真ん中に銀の芯の球（骨 body）、球の前（-Z）に星の目（骨 core、押す前に大きくなる）。
近づくと押しの波で人を崖の外へ押し出す。押す前に輪が速く回り、目の光が強まるのが予告。
段（姿の段、_s1 / _s2）: 1 歪み = 輪の歯が 2 本欠け、銀の帯が切れる（絵で割れ目が増える）。2 崩れ = 輪の一部が欠けて隙間が開き、歯がさらに欠ける。
関節: 輪は輻（4 本）で真ん中の軸受けにつながり、軸受けは銀の球に埋める。目は球の前に半分埋める。
材質: rk 凝灰岩の輪 / bs 玄武岩の歯 / sv 銀（球・輻・鋲・帯）/ st 星の光（目・割れ目）。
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
SKEL = json.loads((ROOT / 'tools/sources/push_stone_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 14, 0)
PICK_V = 'B'
STAGE = 0
UX = (1, 0, 0)


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}
C0 = PIV['ring']
SPH_R = 3.2
GAP = (200.0, 250.0)  # 段 2 で欠ける輪の角度（度、+X から反時計回り）


def ring_r(v):
    return (7.0, 2.1) if v == 'A' else (7.4, 2.4)


def body(k):
    v = k['v']
    st = k['st']
    out = [K.blob('sphere', 'body', 'sv', C0, [SPH_R, SPH_R, SPH_R * 0.9], 10, 6)]
    # 銀の籠の帯（目の前は開ける）: 縦の帯 1 本（横から後ろを回る）
    bands = [0] if st >= 1 else [0, 1]
    for j in bands:
        a0 = 35 if j == 0 else -55
        pts = []
        for t in np.linspace(a0, a0 + 290 if j == 0 else a0 + 110, 14):
            r = math.radians(t)
            if j == 0:  # Y-Z の面の大円（前は開ける）
                pts.append(C0 + P(0, math.sin(r), math.cos(r)) * (SPH_R + 0.15))
            else:  # 横の帯（後ろ半分）
                pts.append(C0 + P(math.cos(r + math.pi / 2), 0, math.sin(r + math.pi / 2)) * (SPH_R + 0.1))
        out.append(K.tube('band%d' % j, 'body', 'sv', pts, 0.32, 4))
    return out


def core(k):
    v = k['v']
    out = [K.blob('eye', 'core', 'st', C0 + P(0, 0, -2.3), [2.1, 2.1, 1.6], 8, 4)]
    if v != 'A':  # 目の上下の銀の瞼（球から張り出す）
        for s, nm in ((1, 'lid_top'), (-1, 'lid_bot')):
            c = C0 + P(0, s * 1.5, -2.1)
            out.append(K.blob(nm, 'core', 'sv', c, [2.5, 0.9, 1.3], 8, 3, fn=lambda p, d, c=c, s=s: P(p[0], (max(p[1], c[1] - 0.1) if s > 0 else min(p[1], c[1] + 0.1)), p[2])))
    return out


def ring(k):
    v = k['v']
    st = k['st']
    R, rt = ring_r(v)
    out = [K.blob('hub', 'ring', 'sv', C0, [1.5, 1.5, 1.5], 7, 3)]
    gap = st >= 2
    # 輪: 断面は角の立った 6 角（岩の削り出し）、瘤で太さが変わる
    nsec = 6

    def sec(a, bump):
        r = math.radians(a)
        rad = P(math.cos(r), math.sin(r), 0)
        c = C0 + rad * R
        pts = []
        for i in range(nsec):
            b = 2 * math.pi * i / nsec + math.pi / 6
            rr = rt * bump * (1.0 if v == 'A' else (1.15 if i in (0, 5) else 0.95))
            pts.append(c + rad * rr * math.cos(b) + P(0, 0, rr * 0.8 * math.sin(b)))
        return pts
    if v == 'C':  # 6 つの弧の岩が隙間をあけて浮く
        arcs = [(a + 8, a + 52) for a in range(0, 360, 60)]
    else:
        arcs = [(0, 360)]
    if gap:
        new = []
        for a0, a1 in arcs:
            if a1 <= GAP[0] or a0 >= GAP[1]:
                new.append((a0, a1))
            else:
                if a0 < GAP[0]:
                    new.append((a0, GAP[0]))
                if a1 > GAP[1]:
                    new.append((GAP[1], a1))
        arcs = new
    for j, (a0, a1) in enumerate(arcs):
        n = max(4, int((a1 - a0) / 12))
        angs = np.linspace(a0, a1, n + 1)
        if a1 - a0 >= 360:
            angs = angs[:-1]
        secs = [sec(a, 1.0 + 0.16 * math.sin(math.radians(a) * 5 + 0.7)) for a in angs]
        if a1 - a0 >= 360:
            out.append(K.loft('ring%d' % j, 'ring', 'rk', secs + [secs[0]], cap0='flat', cap1='flat'))
        else:
            out.append(K.loft('ring%d' % j, 'ring', 'rk', secs, cap0='flat', cap1='flat'))

    def on_ring(a):
        return any(a0 + 2 < a < a1 - 2 for a0, a1 in arcs)
    # 外の岩の歯（三角に外へ）
    nt = 7 if v == 'A' else 8
    lost = {1: (2, 5), 2: (1, 2, 5, 6)}.get(st, ())
    for j in range(nt):
        if j in lost:
            continue
        a = 360 * j / nt + 20
        if not on_ring(a):
            continue
        r = math.radians(a)
        rad = P(math.cos(r), math.sin(r), 0)
        L = (2.6 if v == 'A' else 3.6) * (1.0 if j % 2 == 0 else 0.7)
        out.append(K.tube('tooth%d' % j, 'ring', 'bs', [C0 + rad * (R + rt * 0.3), C0 + rad * (R + rt + L)], [rt * 0.75, 0.0], 4, tip1=True))
    # 内の銀の鋲
    for j in range(6):
        a = 60 * j + 50
        if not on_ring(a):
            continue
        r = math.radians(a)
        rad = P(math.cos(r), math.sin(r), 0)
        out.append(K.blob('stud%d' % j, 'ring', 'sv', C0 + rad * (R - rt * 0.85), [0.6, 0.6, 0.6], 5, 3))
    # 輻: 軸受けから輪へ（輪のある所だけ）
    for j in range(4):
        a = 90 * j + 45 if v != 'C' else 60 * j * 1.5 + 30
        if not on_ring(a):
            a += 30
        r = math.radians(a)
        rad = P(math.cos(r), math.sin(r), 0)
        out.append(K.tube('spoke%d' % j, 'ring', 'sv', [C0 + rad * 0.8, C0 + rad * (R - rt * 0.3)], [0.42, 0.36], 5))
    if v == 'C':  # 弧ごとに輻（6 本）
        for j in range(6):
            a = 60 * j + 30
            if not on_ring(a):
                continue
            r = math.radians(a)
            rad = P(math.cos(r), math.sin(r), 0)
            out.append(K.tube('spokeb%d' % j, 'ring', 'sv', [C0 + rad * 0.8, C0 + rad * (R - rt * 0.3)], [0.36, 0.3], 5))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    st = STAGE if st is None else st
    k = dict(v=v, st=st)
    return body(k) + core(k) + ring(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 目のある輪石（ラフ）', 'B': 'B 太い削りの輪・大きな歯・瞼', 'C': 'C B の輪を 6 つの弧に割って浮かせる'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', -35, 15)]
    W, H = 300, 300
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('ABC'):
        F = build(v, 0)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 10.0, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


def stage_sheet(out):
    W, H = 300, 300
    sheet = Image.new('RGBA', (W * 3, H + 30), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for st in range(3):
        F = build(PICK_V, st)
        d.text((st * W + 8, 4), '段 %d  %d 三角形' % (st, tri_count(F)), fill=(230, 230, 230), font=font)
        sheet.paste(K.render(F, 0, 5, (W, H), 10.0, VIEW_C, flat=(200, 190, 180)), (st * W, 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/push_stone_mesh_sil_1204.png'))
    elif cmd == 'stages':
        stage_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/push_stone_mesh_stages_1204.png'))
    elif cmd == 'bb':
        st = int(sys.argv[4]) if len(sys.argv) > 4 else STAGE
        F = build(sys.argv[2], st)
        K.to_bb(F, skeleton(), sys.argv[3], name='push_stone')
        print('parts', len(F), 'tris', tri_count(F))
