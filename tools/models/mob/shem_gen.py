# -*- coding: utf-8 -*-
"""影抱き shadow_embracer のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/shem_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/shem_gen.py bb <案> <出力.bbmodel>
モチーフ（shadow_embracer_final.py）: 新月の谷の主（影の母）。影に潜って床を走り、暗がりから四本の腕で掴む・影を投げる・影の波。
前は -Z、左は -X。背の高い頭巾の影。12 枚の垂れ布が円に並んで下ほど開く裾になり、床の影だまり（root）へ溶ける。
頭巾の口は左右が前へ張り出し、奥に新月の仮面（暗い月の岩に左の縁だけ細い三日月、斜めの目の切れ目。右上が欠け、欠片が浮く）。
四本の長い腕が胸の前で黒い珠（抱いた影）を上下から抱える。左肩に大きな月の岩の塊と浮く欠片、右肩は小さな塊（左右非対称）。
頭巾の先は左後ろへ折れる。背骨に沿って月の岩の板が並ぶ。
関節: 腕の根の玉は肩の岩・胸・裾の中。頭巾の根の玉は首の中。
材質: ink 藍の墨 / mr 月の岩の白灰 / ob 黒い珠 / gl 星灯りの輪。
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
SKEL = json.loads((ROOT / 'tools/sources/shadow_embracer_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 34, -4)
PICK_V = 'C'
STAGE = 0
UX = np.array((1.0, 0.0, 0.0))
UY = np.array((0.0, 1.0, 0.0))
UZ = np.array((0.0, 0.0, 1.0))
OC = (0.0, 35.0, -20.5)


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def fold_ring(y, rx, rz, cz, amp, n=24, ph=0.0):
    out = []
    for i in range(n):
        t = 2 * math.pi * i / n
        f = 1.0 + amp * math.cos(12 * t + ph)
        out.append(P(rx * f * math.sin(t), y, cz - rz * f * math.cos(t)))
    return out


def body(k):
    v = k['v']
    out = []
    # 裾: 12 の襞が下ほど開く
    out.append(K.loft('skirt', 'body', 'ink', [fold_ring(44.0, 8.6, 7.6, -1.0, 0.03), fold_ring(32.0, 9.8, 8.6, -1.0, 0.06),
                                                fold_ring(16.0, 12.0, 10.6, -0.6, 0.09), fold_ring(2.0, 15.4, 13.6, -0.4, 0.12)]))
    out.append(K.blob('chest', 'body', 'ink', P(0, 43.0, -4.0), [9.6, 6.6, 7.0], 11, 5))
    out.append(K.tube('neck', 'body', 'ink', [P(0, 46.0, -4.0), P(0, 53.0, -4.6)], [5.0, 4.4], 9))
    # 背骨に沿う月の岩の板
    n = 5 if v == 'A' else 7
    for j in range(n):
        y = 30.0 + j * (20.0 / (n - 1))
        s = 2.0 - 0.6 * abs(j - (n - 1) / 2) / ((n - 1) / 2)
        b = P(0, y, 6.4 + 0.1 * j)
        out.append(K.tube('spine%d' % j, 'body', 'mr', [b, b + P(0, 0.6, s * 1.6)], [s, 0.2], 4, flat=0.45, phase=math.pi / 4, up=UX))
    # 左肩の大きな月の岩（+ 浮く欠片）、右肩の小さな塊
    C = 1.0 if v == 'A' else 1.2
    out.append(K.blob('crag_l', 'body', 'mr', P(-11.5, 46.6, -0.6), [4.6 * C, 4.2 * C, 5.2 * C], 7, 4, rot=K.rot_m(rx=8, ry=-12, rz=14)))
    out.append(K.blob('crag_l2', 'body', 'mr', P(-11.0, 51.4, 0.0), [2.8 * C, 2.6 * C, 2.8 * C], 6, 3, rot=K.rot_m(rx=-10, ry=20, rz=-8)))
    nf = 3 if v != 'C' else 5
    for j in range(nf):
        a = j * 2.1
        c = P(-11.5 - 6.0 * math.cos(a) * 0.6, 53.0 + 2.5 * j - 1.0 * (j > 2) * 6, -0.6 + 5.0 * math.sin(a) * 0.6)
        s = 1.4 - 0.15 * j
        out.append(K.blob('float%d' % j, 'body', 'mr', c, [s, s, s], 4, 2, rot=K.rot_m(rx=20 * j, ry=35, rz=10 * j)))
    out.append(K.blob('crag_r', 'body', 'mr', P(10.4, 45.6, -0.6), [3.2, 3.0, 4.2], 6, 3, rot=K.rot_m(rx=-6, ry=10, rz=-12)))
    # 抱いた黒い珠と星灯りの輪（光る）
    oc = P(*OC)
    out.append(K.blob('orb', 'body', 'ob', oc, [4.8, 4.8, 4.8], 10, 6))
    R = 7.4
    ring = [oc + P(R * math.cos(t), R * math.sin(t), 0) for t in np.linspace(0, 2 * math.pi, 25)]
    out.append(K.tube('halo', 'body', 'gl', ring[:-1] + [ring[0] + P(0, 0.001, 0)], 0.45, 4, phase=math.pi / 4, up=UZ))
    return out


def pool(k):
    return [K.blob('pool', 'root', 'ink', P(0, 0.15, -1.0), [20.0, 0.3, 18.0], 16, 2)]


def head(k):
    v = k['v']
    pv = PIV['head']
    out = [K.blob('hk', 'head', 'ink', pv + P(0, 0.2, 1.0), [3.2, 2.6, 3.2], 7, 3)]
    out.append(K.blob('hood', 'head', 'ink', P(0, 54.6, -3.0), [7.0, 6.6, 7.4], 11, 6))
    # 口の左右へ前に張り出す縁
    for s in (1, -1):
        out.append(K.tube('flap_' + ('r' if s > 0 else 'l'), 'head', 'ink', [P(s * 5.6, 60.0, -5.4), P(s * 6.6, 54.0, -10.6), P(s * 5.4, 48.0, -12.6)], [2.2, 2.4, 1.6], 4,
                          flat=0.4, phase=math.pi / 4, up=UX))
    out.append(K.tube('brim', 'head', 'ink', [P(-6.0, 60.2, -8.6), P(0, 61.4, -12.4), P(6.0, 60.2, -8.6)], [1.6, 1.8, 1.6], 5))
    # 左後ろへ折れる頭巾の先
    T = 1.0 if v == 'A' else 1.2
    out.append(K.tube('hood_tip', 'head', 'ink', [P(0, 59.0, -2.4), P(-2.4, 65.0 * 1.0, 1.0), P(-5.4, 68.6 + 1.5 * (T - 1) * 4, 4.6), P(-9.4, 69.0 + 1.5 * (T - 1) * 4, 9.0)],
                          [4.6, 3.0 * T, 1.8, 0.0], 7, tip1=True))
    # 奥の新月の仮面と、右上から離れて浮く欠片
    out.append(K.blob('mask', 'head', 'mr', P(-0.2, 53.4, -10.8), [4.4, 5.0, 1.1], 10, 4, fn=lambda p, d: P(p[0], p[1], p[2]) if not (p[0] > 2.6 and p[1] > 56.4) else P(2.6 + 0.3 * (p[0] - 2.6), 56.4 + 0.3 * (p[1] - 56.4), p[2])))
    out.append(K.blob('mask_chip', 'head', 'mr', P(6.6, 59.6, -13.4), [1.2, 1.1, 0.8], 5, 2, rot=K.rot_m(rx=10, ry=-20, rz=25)))
    return out


ARMS = (('arm_l', P(-16.0, 41.0, -12.5), P(-6.0, 41.2, -20.5), 2.8, -1),
        ('arm_l2', P(-14.5, 28.5, -12.0), P(-5.6, 28.6, -20.5), 2.4, 1))


def arms(k):
    v = k['v']
    out = []
    Lc = 1.0 if v == 'A' else 1.3
    for bone0, el0, hd0, t, sgn in ARMS:
        for side in (1, -1):        # 1 = 左（-X、そのまま）、-1 = 右（鏡）
            bone = bone0 if side > 0 else bone0.replace('_l', '_r')
            m = P(side, 1, 1)
            sh = PIV[bone]
            el, hd = el0 * m, hd0 * m
            nm = bone[4:]
            out.append(K.blob('sk_' + nm, bone, 'ink', sh, [t * 0.8, t * 0.8, t * 0.8], 7, 3))
            out.append(K.tube('up_' + nm, bone, 'ink', [sh, el], [t * 0.62, t * 0.5], 7))
            out.append(K.blob('elb_' + nm, bone, 'ink', el, [t * 0.55, t * 0.55, t * 0.55], 6, 3))
            out.append(K.tube('lo_' + nm, bone, 'ink', [el, hd], [t * 0.48, t * 0.42], 7))
            a = el + (hd - el) * 0.3
            b = el + (hd - el) * 0.72
            out.append(K.tube('bracer_' + nm, bone, 'mr', [a, b], [t * 0.58, t * 0.55], 6))
            out.append(K.blob('palm_' + nm, bone, 'ink', hd, [1.6, 1.0, 2.0], 6, 3))
            # 長い指 3 本（白い爪先）: 上の手は珠の上へ、下の手は珠の下から沿う
            for j, dz in enumerate((-1.4, 0.0, 1.4)):
                f0 = hd + P(-side * 1.2, 0, dz)
                f1 = f0 + P(-side * 2.6, sgn * 1.6, dz * 0.3)
                f2 = f1 + P(-side * 1.4 * Lc, sgn * 2.2 * Lc, 0)
                out.append(K.tube('fing%d_%s' % (j, nm), bone, 'ink', [f0, f1], [0.5, 0.42], 5))
                out.append(K.tube('claw%d_%s' % (j, nm), bone, 'mr', [f1, f2], [0.42, 0.0], 5, tip1=True))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return pool(k) + body(k) + head(k) + arms(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 影抱き（ラフ）', 'B': 'B 肩の岩を大きく、背の板 7 枚、長い爪、高い頭巾の先', 'C': 'C B に浮く欠片 5 つ'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', -35, 15)]
    W, H = 300, 380
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('ABC'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 4.4, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/shadow_embracer_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='shadow_embracer')
        print('parts', len(F), 'tris', tri_count(F))
