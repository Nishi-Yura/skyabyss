# -*- coding: utf-8 -*-
"""縄の人 rope_hanger のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/rphg_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/rphg_gen.py bb <案> <出力.bbmodel>
モチーフ（rope_hanger_final.py）: 深淵だけの者。吹き抜けの闇から縄で垂れ下がり、人を真ん中の吹き抜けへ引く。
前は -Z（この geo は左 = +X）。上から垂れる 1 本の太い縄（骨 rope）が頭の後ろの大きな結び目に入り、背を下りて胴に埋まる。
頭は縄を巻いた俵で顔のない暗い裂け目・前へうなだれて肩がいかる・胴は縄を幾重にも巻いた束・腰から下へ縄のほつれの房・
腕は膝まで届く長い縄の束で、手首の結び目（光る）から投げ縄の輪が下がる・脚は垂れて先がほつれる。
関節: 腕の根の玉は肩の塊に、脚の根の玉は腰の結び目（骨 figure。脚は root の子で figure と兄弟）に埋める。
材質: rp 麻の縄 / kn 濃い麻の結び目 / tr 黒いタール / gl 手首の灯り。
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
SKEL = json.loads((ROOT / 'tools/sources/rope_hanger_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 22, 0)
PICK_V = 'D'
STAGE = 0
UX = np.array((1.0, 0.0, 0.0))
UZ = np.array((0.0, 0.0, 1.0))


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def strands(name, bone, mat, top, n, L, spread, r=0.45, seed=0):
    out = []
    for j in range(n):
        a = 2 * math.pi * j / n + seed
        o = P(spread * math.cos(a), 0, spread * math.sin(a))
        l = L * (0.75 + 0.25 * ((j * 5 + seed * 3) % 4) / 3)
        b = top + o
        out.append(K.tube('%s%d' % (name, j), bone, mat, [b, b + o * 0.25 + P(0, -l * 0.5, 0), b + o * 0.45 + P(0, -l, 0)], [r, r * 0.8, 0.0], 4, tip1=True))
    return out


def rloop(name, bone, mat, c, rx, rz, r, n=8, tilt=0.0):
    """閉じた縄の輪（水平、tilt で X まわりに傾ける）"""
    R = K.rot_m(rx=tilt)
    pts = [c + R @ P(rx * math.cos(2 * math.pi * j / n), 0, rz * math.sin(2 * math.pi * j / n)) for j in range(n)]
    return K.tube(name, bone, mat, pts + [pts[0] + P(0, 0.01, 0)], r, 3)


def rope(k):
    v = k['v']
    out = [K.tube('rope_main', 'rope', 'rp', [P(0, 48, 0.8), P(0, 36, 1.2), P(0, 29.6, 2.2), P(0, 24.0, 2.4), P(0, 20.4, 1.4)], [0.9, 0.9, 1.0, 1.0, 0.9], 6)]
    K_ = 1.0 if v == 'A' else 1.25
    out.append(K.blob('rope_knot', 'rope', 'kn', P(0, 28.4, 2.6), [2.0 * K_, 1.9 * K_, 1.6 * K_], 8, 4))
    if v == 'D':  # 首吊りの結び目: 縄に巻いた 6 重の巻き（頭の後ろの上）
        for j in range(4):
            y = 30.6 + 1.25 * j
            z = 2.2 + (1.2 - 2.2) * (y - 29.6) / (36 - 29.6)
            out.append(rloop('coil%d' % j, 'rope', 'rp', P(0, y, z), 1.45, 1.45, 0.55, 7))
    if v != 'A':
        out.append(K.blob('rope_knot2', 'rope', 'kn', P(0, 40.0, 1.0), [1.3, 1.5, 1.3], 6, 3))
    return out


def figure(k):
    v = k['v']
    S = 1.0 if v == 'A' else 1.15
    body = 'tr' if v == 'D' else 'rp'  # D はタールの黒い体に縄が要所だけ巻く
    out = [K.blob('shoulders', 'figure', body, P(0, 22.0, 0.2), [4.6 * S, 2.6, 2.7], 10, 4)]
    out.append(K.tube('chest', 'figure', body, [P(0, 22.4, 0.2), P(0, 17.0, 0.1), P(0, 13.0, 0.0)], [3.0 * S, 3.0, 2.6], 8))
    out.append(K.blob('waist', 'figure', 'kn', P(0, 13.6, 0.0), [2.9, 1.9, 2.2], 9, 4))
    out.append(K.blob('back_knot', 'figure', 'kn', P(0, 17.6, 2.4), [1.5, 1.6, 1.0], 6, 3))
    # 腰から下へ縄のほつれの房（脚の付け根を隠す）
    n = 8 if v in 'AD' else 11
    out += strands('fray', 'figure', 'rp', P(0, 12.6, 0), n, 7.0 if v == 'A' else 8.4, 2.4, 0.55)
    if v == 'D':  # 胴に 3 重の縄の輪と前で交わる 2 本のたすき
        for j, (y, rr) in enumerate(((20.6, 3.35), (18.2, 3.3), (15.6, 3.1))):
            out.append(rloop('wrap%d' % j, 'figure', 'rp', P(0, y, 0.15), rr * S + 0.1, 2.95 if j < 2 else 2.75, 0.5, 8))
        for sx in (-1, 1):
            out.append(K.tube('sash%s' % ('l' if sx < 0 else 'r'), 'figure', 'kn', [P(sx * 3.8, 21.6, -1.2), P(sx * 1.0, 18.0, -3.05), P(-sx * 2.8, 14.2, -2.3)], 0.55, 5))
    if v == 'C':  # 胴に斜めに巻いた縄
        out.append(K.tube('sash', 'figure', 'kn', [P(-3.6, 21.0, -1.6), P(0, 17.4, -2.9), P(3.4, 14.0, -2.0)], 0.6, 5))
    return out


def head(k):
    v = k['v']
    hp = PIV['head']
    rot = K.rot_m(rx=22.0)
    c = hp + P(0, 2.4, -1.2)
    out = [K.blob('hk', 'head', 'rp', hp, [1.5, 1.4, 1.5], 7, 3)]
    out.append(K.blob('bale', 'head', 'tr' if v == 'D' else 'rp', c, [2.6, 3.1, 2.5], 9, 5, rot=rot))
    if v == 'D':  # 首の輪（垂れ下がる縄の輪が首を締める）と頭の 2 重の巻き
        out.append(rloop('noose', 'head', 'rp', hp + P(0, 0.6, -0.2), 2.3, 2.1, 0.6, 8, tilt=-18))
        out.append(rloop('hwrap0', 'head', 'rp', c + P(0, 0.4, 0.15), 2.62, 2.52, 0.42, 8, tilt=22))
    out.append(K.blob('cap', 'head', 'kn', c + P(0, 2.9, 0.9), [2.0, 0.8, 1.8], 8, 3, rot=rot))
    return out


def arm(k, bone):
    v = k['v']
    pv = PIV[bone]
    s = 1 if pv[0] > 0 else -1
    out = [K.blob('ak_' + bone[-1], bone, 'rp', pv, [1.5, 1.5, 1.5], 7, 3)]
    elbow = pv + P(s * 1.1, -6.6, -0.6)
    wrist = pv + P(s * 1.0, -13.4, -1.2)
    out.append(K.tube('arm_' + bone[-1], bone, 'tr' if v == 'D' else 'rp', [pv, elbow, wrist], [1.25, 1.1, 0.95], 7))
    if v == 'D':  # 肘と手首の手前に縄の巻き
        for j, f in enumerate((0.85,)):
            c = pv + (wrist - pv) * f if f > 0.5 else pv + (elbow - pv) * (f / 0.5)
            out.append(rloop('awrap_%s%d' % (bone[-1], j), bone, 'rp', c, 1.25, 1.25, 0.4, 6))
    out.append(K.blob('wrist_' + bone[-1], bone, 'gl', wrist, [1.2, 1.0, 1.2], 7, 3))
    out += strands('fing_' + bone[-1] + '_', bone, 'rp', wrist + P(0, -0.6, 0), 4, 4.6, 0.6, 0.35, seed=1 + (s > 0))
    if v != 'A' or s > 0:  # 投げ縄の輪（縦の輪。手首から下がる）
        cen = wrist + P(s * 0.6, -4.6, -1.0)
        R = 2.6 if v == 'D' else 2.0
        ring = [cen + P(s * 0.3 * math.sin(math.radians(a)), R * math.cos(math.radians(a)), R * 0.9 * math.sin(math.radians(a))) for a in range(0, 361, 30)]
        out.append(K.tube('lasso_' + bone[-1], bone, 'kn', [wrist + P(0, -0.4, -0.4)] + ring[:-1] + [ring[0] + P(0, 0.01, 0)], 0.32, 4))
    return out


def leg(k, bone):
    v = k['v']
    pv = PIV[bone]
    out = [K.blob('lk_' + bone[-1], bone, 'rp', pv + P(0, 0.2, 0), [1.4, 1.4, 1.4], 7, 3)]
    knee = pv + P(0, -6.6, 0.5)
    ank = pv + P(0, -11.6, -0.6)
    out.append(K.tube('legt_' + bone[-1], bone, 'tr' if v == 'D' else 'rp', [pv, knee, ank], [1.2, 1.05, 0.9], 7))
    out += strands('lfray_' + bone[-1] + '_', bone, 'rp', ank, 4, 3.8, 0.5, 0.4, seed=2)
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return rope(k) + figure(k) + head(k) + arm(k, 'arm_l') + arm(k, 'arm_r') + leg(k, 'leg_l') + leg(k, 'leg_r')


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 縄の人（ラフ）', 'B': 'B 肩を広く、結び目を大きく、投げ縄を両手に、房を増やす', 'C': 'C B に胴へ斜めに巻いた縄', 'D': 'D タールの黒い体に縄が要所だけ巻く・首吊りの 6 重の巻き・首の輪・胴の 3 重の輪とたすき・大きな投げ縄'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', -35, 15)]
    W, H = 300, 380
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('CD'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 6.4, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/rope_hanger_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='rope_hanger')
        print('parts', len(F), 'tris', tri_count(F))
