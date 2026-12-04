# -*- coding: utf-8 -*-
"""崖這い cliff_creeper のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/ccrp_gen.py sil [<出力.png>]                # シルエット 3 案
  python -I tools/models/mob/ccrp_gen.py bb <案> <出力.bbmodel> [<段>]    # 段 1・2 = 形 2 歪み・形 3 崩れ（cliff_creeper_s1・_s2）
モチーフ（cliff_creeper_final.py）: 上弦の崖の「岩背負いの蟹」。崖に張り付いて登り、背の岩（骨 rock。技で外れて飛ぶ）を落とす。
小さく丸い玄武岩の殻の上に、殻より大きな月の岩。殻の左右から高い膝で張り出す 3 対の細い登りの脚、前へ構えた 2 つの銀の鋏、柄の上の小さな目。
遠目の影は「岩の塊の下に脚の傘」。前は -Z、左は -X（arm_l・leg_l が -X）。骨は今の geo のまま。
形の段（doc 36 の 4.2）: 歪み = 岩の頂が少し傾く。崩れ = 岩の頂が割れて浮き、脇の岩が外へずれ、右の鋏の指の先が欠ける。
光る所は背の岩の割れ目だけ（淡い月の金。表と裏・左右に同じ割れ目。段が進むほど増える）。
材質: sh 暗い青灰の玄武岩の殻 / rk 灰褐の月の石 / sv 銀の鋏と脚の先 / dk 目。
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
SKEL = json.loads((ROOT / 'tools/sources/cliff_creeper_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 6.0, 0)
PICK_V = 'B'
STAGE = 0


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def _lumps(c, amp, seed):
    def fn(p, d):
        w = math.sin(d[0] * 3.1 + seed) * math.cos(d[2] * 2.7 - seed * 0.7) + 0.6 * math.sin(d[1] * 4.3 + seed * 1.3)
        return c + (p - c) * (1.0 + amp * w)
    return fn


def shell(k):
    out = []
    c = P(0, 3.6, 0.2)
    out.append(K.blob('shell', 'body', 'sh', c, [3.9, 2.3, 4.2], 9, 5))
    out.append(K.blob('shell_rim', 'body', 'sh', c + P(0, -0.6, 0), [4.4, 1.0, 4.6], 10, 3))
    # 頭: 殻の前の小さな口元と、柄の上の目
    h = PIV['head']
    out.append(K.blob('face', 'head', 'sh', h + P(0, -0.2, 0.6), [2.0, 1.2, 1.3], 7, 3))
    for s in (-1, 1):
        sd = 'l' if s < 0 else 'r'
        b = h + P(s * 0.9, 0.3, 0.8)
        t = h + P(s * 1.4, 2.1, -0.3)
        out.append(K.tube('stalk_' + sd, 'head', 'sh', [b, t], [0.32, 0.26], 4))
        out.append(K.blob('eye_' + sd, 'head', 'dk', t + P(0, 0.35, 0), [0.45, 0.45, 0.45], 5, 3))
    return out


def rock(k):
    v, st = k['v'], k['st']
    out = []
    r0 = PIV['rock']
    if v == 'A':  # 丸い岩
        c = r0 + P(0, 1.5, 0.4)
        out.append(K.blob('boulder', 'rock', 'rk', c, [5.0, 3.6, 5.2], 9, 5, fn=_lumps(c, 0.09, 1.0)))
        cap_c, cap_r = c + P(0.6, 3.0, -0.4), [2.6, 1.6, 2.6]
    elif v == 'B':  # 頂が三日月に反る月の岩
        c = r0 + P(0, 1.7, 0.6)
        out.append(K.blob('boulder', 'rock', 'rk', c, [5.2, 3.8, 5.4], 8, 5, fn=_lumps(c, 0.12, 2.2)))
        cap_c, cap_r = c + P(0.4, 3.4, -0.2), [3.0, 1.9, 2.8]
    else:  # 平たい張り出した岩の板
        c = r0 + P(0, 1.2, 0.4)
        out.append(K.blob('boulder', 'rock', 'rk', c, [6.4, 2.6, 6.2], 9, 4, fn=_lumps(c, 0.08, 0.4)))
        cap_c, cap_r = c + P(-0.8, 2.2, 0.6), [2.8, 1.4, 2.4]
    cap_rot = K.rot_m(8, 20, -6)
    cap_off = P(0, 0, 0)
    if st == 1:
        cap_rot = K.rot_m(14, 30, -12)
    if st >= 2:  # 崩れ: 頂が割れて浮く
        cap_rot = K.rot_m(14, 38, 22)
        cap_off = P(0.6, 2.2, 0)
    out.append(K.blob('boulder_cap', 'rock', 'rk', cap_c + cap_off, cap_r, 7, 4, rot=cap_rot, fn=_lumps(cap_c + cap_off, 0.1, 3.3)))
    if v == 'B':  # 三日月の角（頂から後ろへ反る 2 本）
        for s in (-1, 1):
            b = cap_c + cap_off + P(s * 1.4, 0.6, 0.4)
            out.append(K.tube('horn_%s' % ('l' if s < 0 else 'r'), 'rock', 'rk', [b, b + P(s * 1.6, 2.2, 1.4), b + P(s * 1.2, 3.4, 3.4)], [1.0, 0.7, 0.0], 5, tip1=True))
    # 脇の岩（左右）
    for s, nm in ((-1, 'boulder_side'), (1, 'boulder_side2')):
        sc = c + P(s * 4.4, -1.4, -0.6)
        rot = K.rot_m(0, 10 * s, 14 * s)
        if st >= 2 and nm == 'boulder_side2':
            sc = sc + P(1.4, 0.6, 0)
            rot = K.rot_m(0, -18, 40)
        out.append(K.blob(nm, 'rock', 'rk', sc, [2.0, 1.8, 2.2], 6, 4, rot=rot, fn=_lumps(sc, 0.1, 4.0 + s)))
    return out


def arms(k):
    st = k['st']
    out = []
    for bone, s in (('arm_l', -1), ('arm_r', 1)):
        sd = 'l' if s < 0 else 'r'
        a = PIV[bone]
        el = a + P(s * 2.4, 1.4, -1.6)
        wr = a + P(s * 1.6, 1.0, -4.4)
        out.append(K.tube('upper_' + sd, bone, 'sh', [a + P(-s * 2.2, 0, 0), a, el], [0.8, 0.75, 0.6], 5))
        out.append(K.tube('fore_' + sd, bone, 'sh', [el, wr], [0.6, 0.65], 5))
        # 鋏: 太い掌と、上の指（動かない）と下の指
        out.append(K.blob('palm_' + sd, bone, 'sv', wr + P(0, 0, -1.0), [1.15, 1.0, 1.6], 6, 3))
        tip_up = wr + P(s * 0.2, 0.7, -4.0)
        if not (st >= 2 and s > 0):
            out.append(K.tube('dact_' + sd, bone, 'sv', [wr + P(0, 0.4, -2.0), wr + P(s * 0.3, 0.9, -3.0), tip_up], [0.6, 0.45, 0.0], 5, tip1=True))
        else:  # 崩れ: 右の上の指の先が欠ける
            out.append(K.tube('dact_' + sd, bone, 'sv', [wr + P(0, 0.4, -2.0), wr + P(s * 0.3, 0.9, -3.0)], [0.6, 0.42], 5))
        out.append(K.tube('poll_' + sd, bone, 'sv', [wr + P(0, -0.3, -2.0), wr + P(s * 0.1, -0.5, -3.4)], [0.45, 0.0], 4, tip1=True))
    return out


def legs(k):
    out = []
    for bone, s in (('leg_l', -1), ('leg_r', 1)):
        sd = 'l' if s < 0 else 'r'
        for i, dz in enumerate((-4.6, -1.6, 1.4)):
            a = P(s * 2.6, 3.4, dz + 0.4)
            kn = P(s * 5.6, 7.6, dz * 1.15)
            f = P(s * 7.6, 0.1, dz * 1.45)
            out.append(K.tube('fem%d_%s' % (i, sd), bone, 'sh', [a, kn], [0.5, 0.4], 5))
            out.append(K.tube('tib%d_%s' % (i, sd), bone, 'sh', [kn, (kn + f) / 2 + P(s * 0.2, 0, 0), f + P(0, 0.9, 0)], [0.4, 0.34, 0.3], 5))
            out.append(K.tube('dact%d_%s' % (i, sd), bone, 'sv', [f + P(0, 1.1, 0), f], [0.3, 0.0], 4, tip1=True))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=STAGE if st is None else st)
    return shell(k) + rock(k) + arms(k) + legs(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 丸い岩（ラフ）', 'B': 'B 頂が三日月の角に反る月の岩', 'C': 'C 平たく張り出した岩の板'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', -35, 20)]
    W, H = 280, 240
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('ABC'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 9.0, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/cliff_creeper_mesh_sil_1204.png'))
    elif cmd == 'bb':
        st = int(sys.argv[4]) if len(sys.argv) > 4 else 0
        F = build(sys.argv[2], st)
        K.to_bb(F, skeleton(), sys.argv[3], name='cliff_creeper' + ('_s%d' % st if st else ''))
        print('parts', len(F), 'tris', tri_count(F))
