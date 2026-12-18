# -*- coding: utf-8 -*-
"""殻背の兎 shell_hare のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/shhr_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/shhr_gen.py bb <案> <出力.bbmodel> [段]
モチーフ（shell_hare_final.py）: 新月の谷の敵（欠けた三日月の兎）。群れで星の穴の巣を守り、近くは後ろ足で蹴り、
離れると高く跳んで宙で裏返り、三日月の殻を下にして落ちて押し潰す。前は -Z、左は -X。
背に厚い三日月の殻板（骨 shell。肩から尻へ大きく弧を描き、角は下へ。前の角は欠けて短い）・縁は銀・面にあばたの穴。
丸い胴と大きな後ろの腿・長い後ろ足・小さな前足・立った長い耳（先に星の光）・白い丸い尾。
段（STAGE）: 1 = 殻の頂に光る割れ目（絵）、2 = 割れ目が長くなり、殻の後ろが割れて欠け、後ろの角の先は離れて浮く。
関節: 殻の根の玉は胴の背に、頭の根は首の塊に、耳の根は頭の中、前足・腿の根は胴の中。
材質: fu 月の岩の灰の毛 / lt 淡い灰白 / sh 玄武岩の殻 / ag 銀 / st 星の光。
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
SKEL = json.loads((ROOT / 'tools/sources/shell_hare_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 5, 0)
PICK_V = 'C'
STAGE = 0
UX = np.array((1.0, 0.0, 0.0))
UY = np.array((0.0, 1.0, 0.0))
UZ = np.array((0.0, 0.0, 1.0))
CY, CZ, RIN = 2.3, 0.8, 3.5


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def arc_pt(a, r):
    t = math.radians(a)
    return P(0, CY + r * math.cos(t), CZ + r * math.sin(t))


def shell(k):
    v = k['v']
    st = k['st']
    TH = 1.0 if v == 'A' else 1.15
    out = [K.blob('sk', 'shell', 'sh', PIV['shell'] + P(0, -0.5, 0), [1.6, 1.0, 1.8], 7, 3)]
    a1 = 76 if st < 2 else 52
    secs = []
    for a in np.linspace(-55, a1, 12):
        t = math.radians(a)
        thick = (1.0 + 3.4 * math.cos(math.radians(a * 1.05)) ** 2) * TH
        hw = 1.2 + 0.6 * math.cos(t)
        cm = arc_pt(a, RIN + thick / 2)
        rad = P(0, math.cos(t), math.sin(t))
        secs.append([cm + UX * hw * math.cos(b) + rad * (thick / 2) * math.sin(b) for b in np.linspace(0, 2 * math.pi, 9)[:-1]])
    out.append(K.loft('moon', 'shell', 'sh', secs))
    # 前の角の欠け口（銀）
    out.append(K.blob('chip', 'shell', 'ag', arc_pt(-60, RIN + 0.7), [1.3, 0.7, 0.8], 6, 3))
    # 後ろの角の先（銀の尖り）。段 2 では割れて離れ、傾いて浮く
    if st < 2:
        b = arc_pt(74, RIN + 0.7)
        out.append(K.tube('tip', 'shell', 'ag', [b + P(0, 0.4, -0.6), b + P(0, -0.6, 1.2), b + P(0, -2.0, 2.0)], [0.9, 0.6, 0.0], 6, tip1=True))
    else:
        b = arc_pt(74, RIN + 0.7) + P(0.4, 0.4, 1.8)
        out.append(K.tube('tip', 'shell', 'ag', [b + P(0.3, 0.4, -0.6), b + P(0, -0.6, 1.2), b + P(-0.4, -2.0, 2.0)], [0.9, 0.6, 0.0], 6, tip1=True))
        out.append(K.blob('shard', 'shell', 'sh', arc_pt(64, RIN + 2.2) + P(-0.5, 0.6, 0.9), [1.1, 0.9, 0.8], 5, 2, rot=K.rot_m(rx=30, rz=20)))
    if v == 'C':  # 殻の両の縁の銀の線
        for s in (1, -1):
            pts = []
            for a in np.linspace(-55, a1, 9):
                t = math.radians(a)
                thick = (1.0 + 3.4 * math.cos(math.radians(a * 1.05)) ** 2) * TH
                hw = 1.2 + 0.6 * math.cos(t)
                pts.append(arc_pt(a, RIN + thick * 0.55) + UX * s * (hw - 0.1))
            out.append(K.tube('rim_' + ('r' if s > 0 else 'l'), 'shell', 'ag', pts, 0.28, 4))
    return out


def body(k):
    out = [K.blob('torso', 'body', 'fu', P(0, 3.9, -0.2), [2.3, 2.1, 3.6], 9, 5)]
    out.append(K.blob('rump', 'body', 'fu', P(0, 3.8, 2.6), [2.7, 2.1, 2.2], 9, 4))
    out.append(K.blob('belly', 'body', 'lt', P(0, 2.4, -0.4), [1.8, 1.0, 3.0], 8, 3))
    out.append(K.blob('neck', 'body', 'fu', P(0, 5.0, -3.0), [1.6, 1.6, 1.5], 7, 3))
    out.append(K.blob('tail', 'body', 'lt', P(0, 4.4, 5.0), [1.1, 1.1, 1.0], 6, 3))
    return out


def head(k):
    v = k['v']
    hp = PIV['head']
    out = [K.blob('hk', 'head', 'fu', hp + P(0, -0.2, 0.2), [1.1, 1.0, 1.0], 6, 3)]
    out.append(K.blob('skull', 'head', 'fu', P(0, 6.0, -4.5), [1.8, 1.5, 1.9], 9, 4))
    out.append(K.blob('snout', 'head', 'lt', P(0, 5.5, -6.2), [1.2, 0.9, 0.8], 7, 3))
    for s in (1, -1):
        out.append(K.blob('cheek_' + ('r' if s > 0 else 'l'), 'head', 'fu', P(s * 1.5, 5.4, -4.6), [0.7, 0.8, 1.1], 6, 3))
    return out


def ear(k, bone):
    v = k['v']
    pv = PIV[bone]
    s = 1 if pv[0] > 0 else -1
    L = 1.0 if v == 'A' else 1.2
    out = [K.blob('ek_' + bone[-1], bone, 'fu', pv + P(0, -0.2, 0), [0.65, 0.6, 0.6], 6, 3)]
    tip = pv + P(s * 0.8 * L, 5.4 * L, 0.8)
    out.append(K.tube('ear_' + bone[-1], bone, 'fu', [pv, pv + P(s * 0.3, 2.6 * L, 0.3), tip], [0.55, 0.65, 0.35], 6, flat=0.45, up=UZ))
    c = tip + P(s * 0.1, 0.6, 0.05)
    out.append(K.tube('starv_' + bone[-1], bone, 'st', [c + P(0, -0.9, 0), c, c + P(0, 0.9, 0)], [0.0, 0.35, 0.0], 4, flat=0.5, up=UX, tip0=True, tip1=True))
    out.append(K.tube('starh_' + bone[-1], bone, 'st', [c + P(-0.9, 0, 0), c, c + P(0.9, 0, 0)], [0.0, 0.35, 0.0], 4, flat=0.5, up=UY, tip0=True, tip1=True))
    return out


def arm(k, bone):
    pv = PIV[bone]
    s = 1 if pv[0] > 0 else -1
    paw = pv + P(s * 0.1, -2.9, -1.0)
    return [K.blob('ak_' + bone[-1], bone, 'fu', pv, [0.75, 0.75, 0.75], 6, 3),
            K.tube('arm_' + bone[-1], bone, 'fu', [pv, paw], [0.55, 0.5], 6),
            K.blob('paw_' + bone[-1], bone, 'lt', paw + P(0, -0.1, -0.2), [0.6, 0.35, 0.75], 6, 3)]


def leg(k, bone):
    pv = PIV[bone]
    s = 1 if pv[0] > 0 else -1
    out = [K.blob('thigh_' + bone[-1], bone, 'fu', pv + P(s * 0.3, -0.2, -0.1), [1.1, 1.8, 2.0], 8, 4)]
    out.append(K.tube('foot_' + bone[-1], bone, 'fu', [pv + P(s * 0.4, -2.2, 1.6), pv + P(s * 0.4, -2.9, 0.4), pv + P(s * 0.4, -3.1, -3.4)], [0.75, 0.65, 0.45], 6, flat=0.55, up=UX))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    st = STAGE if st is None else st
    k = dict(v=v, st=st)
    out = body(k) + head(k) + shell(k) + ear(k, 'ear_l') + ear(k, 'ear_r')
    out += arm(k, 'arm_l') + arm(k, 'arm_r') + leg(k, 'leg_l') + leg(k, 'leg_r')
    return out


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 殻背の兎（ラフ）', 'B': 'B 殻を厚く、耳を長く', 'C': 'C B に殻の両の縁の銀の線'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', -35, 15)]
    W, H = 300, 260
    sheet = Image.new('RGBA', (W * 4, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('ABC'):
        F = build(v, 0)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形（右端は段 2）' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 16.0, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
        sheet.paste(K.render(build(v, 2), 90, 5, (W, H), 16.0, VIEW_C, flat=(200, 190, 180)), (3 * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/shell_hare_mesh_sil_1204.png'))
    elif cmd == 'bb':
        st = int(sys.argv[4]) if len(sys.argv) > 4 else STAGE
        F = build(sys.argv[2], st)
        K.to_bb(F, skeleton(), sys.argv[3], name='shell_hare')
        print('parts', len(F), 'tris', tri_count(F))
