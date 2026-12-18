# -*- coding: utf-8 -*-
"""残り鎧 rift_armor のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/rfar_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/rfar_gen.py bb <案> <出力.bbmodel>
モチーフ（rift_armor_final.py）: 月の世界・下弦の淵の敵。前の巡礼の空の鎧に月の砂が詰まったもの。前 120 度の大振り。前は -Z、左（arm_l）は -X。
背を丸めた重い鎧。桶の大兜に折れた三日月の前立て（左の角だけ残る）、左の肩当てだけ大きな重ね（右は小さい）。
胸は継ぎ目で割れた板（継ぎ目から月の砂の光）、腰は横の板の草摺。背と脇に色あせた巡礼の陣羽織（裾は破れ）。右手に三日月の刃の長柄を斜めに構える（骨 glaive）。
関節: 肩は胸の横木の中に支点を収め、芯の玉を置く。肘・膝・手は受けの玉と管を重ねない。長柄は握りの芯と大きな籠手。
材質: ir 暗い青灰の鉄 / cl 色あせた生成りの布 / sv 銀（刃・前立て）/ dk 中の闇 / gl 月の砂の光（絵）。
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
SKEL = json.loads((ROOT / 'tools/sources/rift_armor_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 20, 0)
PICK_V = 'B'
STAGE = 0
UX = np.array((1.0, 0.0, 0.0))
UZ = (0, 0, 1)


# 敵の武器（受け口の骨の形）は体と別のメッシュにする（lordmesh install → install_lowpoly.py --split。LowPolyGeoRenderer の OwnWeaponLayer が描く）
SPLIT = ('glaive',)


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def ell(y, rx, rz, cz=0.0, n=12, cx=0.0):
    return [P(cx + rx * math.sin(2 * math.pi * i / n), y, cz - rz * math.cos(2 * math.pi * i / n)) for i in range(n)]


def body(k):
    out = []
    out.append(K.loft('skirt', 'body', 'ir', [ell(21.6, 4.3, 3.1), ell(19.0, 4.6, 3.3), ell(16.4, 5.0, 3.6), ell(13.4, 5.5, 3.9)]))
    out.append(K.loft('belt', 'body', 'ir', [ell(20.0, 4.55, 3.3), ell(21.0, 4.45, 3.2)]))
    return out


def chest(k):
    v = k['v']
    h = 1.0 if v != 'C' else 1.4
    out = []
    out.append(K.loft('breast', 'chest', 'ir', [ell(19.0, 3.8, 2.8, 0.0), ell(23.0, 4.8, 3.3, -0.2), ell(27.0, 5.8, 3.6, -0.8 * h),
                                               ell(29.6, 5.4, 3.4, -1.2 * h), ell(31.0, 3.0, 2.6, -1.2 * h)]))
    out.append(K.blob('hump', 'chest', 'ir', P(0, 27.0, 2.0 + 0.4 * h), [5.0, 3.8 * h, 3.0], 9, 4))
    out.append(K.blob('yoke', 'chest', 'ir', P(0, 28.8, -0.6), [8.2, 2.6, 3.4], 10, 4))
    # 色あせた陣羽織: 背の板（裾は破れた 3 つの先）と脇の板
    out.append(K.tube('tabard_back', 'chest', 'cl', [P(0, 29.6, 3.8 + 0.4 * h), P(0, 20.0, 4.8), P(0, 11.4, 5.2)], [3.6, 3.9, 4.2], 4, flat=0.1, up=UX))
    for j, x in enumerate((-2.6, 0.0, 2.6)):
        b = P(x, 11.8, 5.2)
        out.append(K.tube('tatter%d' % j, 'chest', 'cl', [b + P(0, 0.6, 0), b + P(x * 0.1, -3.0 - (j % 2) * 1.4, 0.3)], [1.35, 0.0], 4, flat=0.3, up=UX, tip1=True))
    for s in (1, -1):
        out.append(K.tube('tabard_side_' + ('l' if s < 0 else 'r'), 'chest', 'cl', [P(s * 4.9, 26.0, 0.6), P(s * 5.4, 18.0, 0.8), P(s * 5.8, 12.0, 1.0)], [2.4, 2.6, 2.4], 4, flat=0.12, up=UZ))
        out.append(K.tube('side_tip_' + ('l' if s < 0 else 'r'), 'chest', 'cl', [P(s * 5.8, 12.4, 1.0), P(s * 6.0, 9.6, 1.6)], [1.6, 0.0], 4, flat=0.25, up=UZ, tip1=True))
    return out


def head(k):
    v = k['v']
    pv = PIV['head']
    out = [K.tube('neck', 'head', 'dk', [pv + P(0, -1.6, 0.4), pv + P(0, 1.4, -1.0)], [1.6, 1.5], 7)]
    c = P(0, 0, -1.4)
    out.append(K.loft('helm', 'head', 'ir', [ell(31.2, 2.6, 2.8, c[2], 14), ell(33.6, 2.75, 2.95, c[2], 14), ell(36.4, 2.7, 2.9, c[2], 14), ell(36.9, 2.2, 2.4, c[2], 14)], cap0='flat', cap1='flat'))
    # 折れた三日月の前立て（左 = -X の角だけ長い）
    L = 1.0 if v == 'A' else 1.3
    base = P(0, 36.6, -3.6)
    out.append(K.blob('crest_base', 'head', 'sv', base, [1.3, 0.8, 0.6], 7, 3))
    out.append(K.tube('horn_l', 'head', 'sv', [base + P(-0.4, 0.2, 0), base + P(-2.4, 2.6 * L, 0.3), base + P(-3.6, 5.6 * L, 1.0), base + P(-3.2, 7.6 * L, 1.8)], [0.75, 0.6, 0.42, 0.0], 5, flat=0.45, up=UZ, tip1=True))
    out.append(K.tube('horn_r', 'head', 'sv', [base + P(0.4, 0.2, 0), base + P(1.6, 1.6, 0.2), base + P(2.1, 2.4, 0.3)], [0.75, 0.62, 0.55], 5, flat=0.45, up=UZ))
    if v == 'C':  # 折れた右の角の欠片（浮く）
        fb = base + P(3.0, 4.2, 0.6)
        out.append(K.tube('horn_frag', 'head', 'sv', [fb, fb + P(0.6, 1.6, 0.4)], [0.5, 0.0], 4, flat=0.45, up=UZ, tip1=True))
    return out


def arms(k):
    v = k['v']
    out = []
    for bone, s in (('arm_l', -1), ('arm_r', 1)):
        pv = PIV[bone]
        sd = bone[-1]
        fp = PIV['fore_' + sd]
        out.append(K.blob('shcore_' + sd, bone, 'dk', pv, [1.1, 1.1, 1.1], 6, 3))
        out.append(K.tube('upper_' + sd, bone, 'ir', [pv + P(s * 0.4, -1.2, 0), fp + P(0, 1.5, 0.2)], [1.4, 1.2], 7))
        out.append(K.blob('couter_' + sd, bone, 'ir', fp, [1.4, 1.3, 1.4], 7, 3))
        tilt = lambda p, d, x0=pv[0], ss=s: P(p[0], p[1] - 0.45 * max(0.0, ss * (p[0] - x0)), p[2])
        if s < 0:  # 左の大きな重ねの肩当て
            n = 2 if v == 'A' else 3
            for j in range(n):
                out.append(K.blob('pauldron%d_l' % j, bone, 'ir', pv + P(-0.8 - 0.6 * j, 1.0 - 1.4 * j, 0), [3.4 - 0.3 * j, 1.4, 3.4 - 0.2 * j], 9, 4, fn=tilt))
        else:
            out.append(K.blob('pauldron_r', bone, 'ir', pv + P(0.9, 0.8, 0), [2.4, 1.1, 2.4], 8, 3, fn=tilt))
        fb = 'fore_' + sd
        hd = PIV['glaive'] if s > 0 else P(-7.0, 15.4, -2.0)
        dr = (hd - fp) / np.linalg.norm(hd - fp)
        out.append(K.blob('fknob_' + sd, fb, 'dk', fp, [0.85, 0.85, 0.85], 6, 3))
        out.append(K.tube('vamb_' + sd, fb, 'ir', [fp + dr * 1.5, hd - dr * 1.9], [1.15, 1.25], 7))
        out.append(K.blob('gaunt_' + sd, fb, 'ir', hd, [1.6, 1.7, 1.6], 7, 3))
    return out


def glaive(k):
    v = k['v']
    pv = PIV['glaive']
    butt = P(4.6, 8.4, 1.8)
    d = pv - butt
    d /= np.linalg.norm(d)
    L = 15.0 if v == 'A' else 16.5
    top = pv + d * L
    out = [K.blob('gknob', 'glaive', 'dk', pv, [0.55, 0.55, 0.55], 5, 3), K.tube('gaxle', 'glaive', 'ir', [pv + P(-1.3, 0, 0), pv + P(1.3, 0, 0)], [0.55, 0.55], 6)]
    out.append(K.tube('shaft', 'glaive', 'ir', [butt, pv, top], [0.45, 0.45, 0.42], 6))
    out.append(K.blob('butt_cap', 'glaive', 'sv', butt, [0.65, 0.65, 0.65], 5, 3))
    # 三日月の刃（y-z の面、角は前へ）
    e2 = d
    e1 = np.cross(UX, d)
    e1 = e1 if e1[2] < 0 else -e1  # 前（-Z）を向く側
    R = 5.0 if v == 'A' else 6.0
    c0 = top - e1 * (R - 1.6)
    secs = []
    n = 20
    span = 80 if v == 'A' else 95
    for i in range(n + 1):
        t = i / n
        a = math.radians(-span + 2 * span * t)
        rad = e1 * math.cos(a) + e2 * math.sin(a)
        w = 0.2 + (2.4 if v == 'A' else 3.0) * math.sin(math.pi * t) ** 1.2
        cc = c0 + rad * (R - w / 2)
        secs.append([cc + rad * (w / 2) * math.cos(b) + P(0.32, 0, 0) * math.sin(b) for b in np.linspace(0, 2 * math.pi, 7)[:-1]])
    out.append(K.loft('blade', 'glaive', 'sv', secs, cap0='flat', cap1='flat'))
    out.append(K.loft('collar', 'glaive', 'ir', [[top - d * 1.0 + (e1 * math.cos(t) + UX * math.sin(t)) * 0.75 for t in np.linspace(0, 2 * math.pi, 9)[:-1]],
                                                [top + d * 0.8 + (e1 * math.cos(t) + UX * math.sin(t)) * 0.75 for t in np.linspace(0, 2 * math.pi, 9)[:-1]]]))
    return out


def legs(k):
    out = []
    for bone in ('leg_l', 'leg_r'):
        pv = PIV[bone]
        s = 1 if pv[0] > 0 else -1
        sd = bone[-1]
        sp = PIV['shin_' + sd]
        out.append(K.blob('hip_' + sd, bone, 'dk', pv, [1.2, 1.2, 1.2], 6, 3))
        out.append(K.tube('thigh_' + sd, bone, 'ir', [pv + P(0, -1.3, 0), sp + P(0, 1.6, 0.1)], [1.6, 1.4], 7))
        out.append(K.blob('poleyn_' + sd, bone, 'ir', sp + P(0, 0, -0.3), [1.5, 1.4, 1.5], 7, 3))
        sb = 'shin_' + sd
        an = P(s * 3.0, 1.8, 0.0)
        out.append(K.blob('sknob_' + sd, sb, 'dk', sp, [0.9, 0.9, 0.9], 6, 3))
        out.append(K.tube('greave_' + sd, sb, 'ir', [sp + P(0, -1.6, 0), an + P(0, 0.4, 0)], [1.45, 1.3], 7))
        out.append(K.tube('sabaton_' + sd, sb, 'ir', [an + P(0, -0.4, 1.2), an + P(0, -0.9, -1.2), an + P(0, -1.2, -3.4)], [1.5, 1.35, 0.0], 6, flat=0.6, up=UX, tip1=True))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return body(k) + chest(k) + head(k) + arms(k) + glaive(k) + legs(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 背を丸めた空の鎧（ラフ）', 'B': 'B 左の肩当て 3 重ね、角と刃を大きく', 'C': 'C B に強い猫背と浮く角の欠片'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', -35, 12)]
    W, H = 300, 320
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('ABC'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 6.6, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/rift_armor_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='rift_armor')
        print('parts', len(F), 'tris', tri_count(F))
