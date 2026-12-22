# -*- coding: utf-8 -*-
"""塩の抜け殻 abyss_salt_husk のメッシュの出発点（12/04。道具は lordmesh.py。段は abyss_salt_husk_s1〜s3）。

  python -I tools/models/mob/shusk_gen.py sil [<出力.png>]          # シルエット 3 案（形 1）
  python -I tools/models/mob/shusk_gen.py bb <案> <出力.bbmodel> [段]
モチーフ（abyss_salt_husk_final.py・ラフ A「割れた人形」）: 塩の層の、ひび割れた塩の人形。伏せて待ち、近づくと起きる。
前は -Z、arm_l は -X 側。骨は今の geo のまま（root > body > head / arm_l / arm_r / leg_l / leg_r）。
段: 1 猫背の塩の人形・胸と顔の黒い割れ目・肩と背の塩の結晶・長い腕 / 2 結晶が頭にも増え、眼の奥が光る /
3 胴が上下に割れてずれ、頭の上が浮き、右腕の先が欠けて浮く。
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
SKEL = json.loads((ROOT / 'tools/sources/abyss_salt_husk_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 15, 0)
PICK_V = 'B'
STAGE = 1
UX = (1, 0, 0)


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def crystal(nm, bone, base, direc, ln, r, out, sides=5, mat='cr'):
    d = np.array(direc, float)
    d = d / np.linalg.norm(d)
    out.append(K.tube(nm, bone, mat, [base - d * r * 0.8, base + d * ln * 0.75, base + d * ln], [r, r * 0.95, 0.0], sides, tip1=True))


def torso(k):
    v, st = k['v'], k['st']
    out = []
    b = PIV['body']
    out.append(K.blob('pelvis', 'body', 'sa', b + P(0, 0.2, 0.6), [3.4, 2.2, 2.4], 8, 3))
    if v == 'A':
        pts, rad = [b + P(0, 0, 0.6), b + P(0, 5, 0.8), b + P(0, 9.6, 0.2)], [3.2, 3.8, 4.2]
    else:  # 背が丸く盛り上がる
        pts, rad = [b + P(0, 0, 0.8), b + P(0, 5, 1.8), b + P(0, 9.4, 0.8)], [3.2, 4.2, 4.6]
    if st >= 3:  # 胴が上下に割れて、上の半分が右へずれて傾く
        out.append(K.tube('trunk', 'body', 'sa', pts[:2], rad[:2], 7, flat=0.78, up=UX))
        off = P(0.9, 1.0, -0.4)
        out.append(K.blob('lshb', 'body', 'sa', b + P(-3.6, 8.4, 0.4), [2.4, 2.6, 2.4], 6, 3))  # ずれた上半身と左肩をつなぐ塩の塊
        out.append(K.tube('trunkup', 'body', 'sa', [pts[1] + off, pts[2] + off + P(0.4, 0, 0)], [rad[1] * 0.96, rad[2]], 7, flat=0.78, up=UX))
    else:
        out.append(K.tube('trunk', 'body', 'sa', pts, rad, 7, flat=0.78, up=UX))
    if v == 'C':  # 胸に抜けた穴（中は洞の黒）、穴の縁から結晶
        out.append(K.blob('hole', 'body', 'dk', b + P(0, 6.0, -2.6), [2.0, 2.4, 1.0], 8, 3))
    if v != 'A':
        out.append(K.blob('hump', 'body', 'sa', b + P(0, 7.2, 2.6), [3.8, 3.4, 2.6], 8, 4))
    # 背と肩の結晶（大小。背の筋に沿って並ぶ）
    cs = [((-3.4, 9.4, 1.0), (-1, 0.9, 0.3), 6.2, 1.4), ((3.6, 9.0, 1.0), (1, 0.7, 0.2), 4.6, 1.1),
          ((0.6, 8.6, 4.4), (0.1, 0.8, 1), 5.0, 1.2), ((-1.4, 6.0, 4.6), (-0.4, 0.5, 1), 3.4, 0.9),
          ((1.6, 4.4, 4.0), (0.5, 0.3, 1), 2.6, 0.7)]
    if v == 'B':
        cs += [((0.0, 10.6, 3.0), (0, 1, 0.6), 3.6, 0.9), ((-2.6, 7.8, 3.8), (-0.6, 0.6, 1), 2.8, 0.7)]
    if st >= 2:
        cs += [((2.6, 6.6, 4.0), (0.6, 0.6, 1), 3.0, 0.8)]
    for i, (o, dv, ln, r) in enumerate(cs):
        if st >= 3 and o[1] > 5:
            o = tuple(np.array(o) + np.array([0.9, 1.0, -0.4]))
        crystal('cr%d' % i, 'body', b + P(*o), dv, ln, r, out)
    return out


def head(k):
    v, st = k['v'], k['st']
    out = []
    h = PIV['head']
    lean = P(0, -1.6, -2.8) if v != 'A' else P(0, 0.4, -0.6)
    c = h + P(0, 1.6, 0) + lean
    if st >= 3:
        c = c + P(0.9, 0.6, -0.4)
    out.append(K.tube('neck', 'head', 'sa', [h + P(0, -3.2, 1.6), h + P(0, -0.6, 0.6), c + P(0, -1.0, 0.6)], [1.8, 1.5, 1.2], 6))
    if st >= 3:  # 頭の上が割れて浮く
        out.append(K.blob('skull', 'head', 'sa', c + P(0, -0.6, 0), [2.3, 1.7, 2.4], 8, 3))
        out.append(K.blob('skulltop', 'head', 'sa', c + P(-0.4, 2.6, 0.3), [2.2, 1.1, 2.3], 6, 3, rot=K.rot_m(-12, 16, 18)))
    else:
        out.append(K.blob('skull', 'head', 'sa', c, [2.3, 2.6, 2.4], 8, 4))
    out.append(K.blob('jaw', 'head', 'sa', c + P(0, -1.9, -0.6), [1.7, 0.9, 1.6], 6, 3))
    er = 0.55 if st == 1 else 0.8
    for s in (-1, 1):  # 眼は左右で大きさが違う（右が大きく下がる）
        e = er * (1.25 if s > 0 else 0.9)
        out.append(K.blob('sock%d' % (s > 0), 'head', 'dk', c + P(s * 0.95, -0.1 - (0.3 if s > 0 else 0), -2.05), [e, e * 0.8, 0.5], 6, 3))
        out.append(K.blob('eye%d' % (s > 0), 'head', 'gl', c + P(s * 0.95, -0.1 - (0.3 if s > 0 else 0), -2.4), [0.22, 0.22, 0.15], 4, 2))
    if st >= 2:
        crystal('hcr0', 'head', c + P(-1.2, 1.8, 0.4), (-0.5, 1, 0.2), 2.8, 0.7, out)
        crystal('hcr1', 'head', c + P(0.8, 2.0, 0.8), (0.3, 1, 0.5), 2.0, 0.55, out)
    return out


def arms(k):
    v, st = k['v'], k['st']
    out = []
    for nm in ('arm_l', 'arm_r'):
        a = PIV[nm]
        s = -1 if a[0] < 0 else 1
        ln = 18.0 if v == 'B' else 14.0  # 長い腕（猫背だと地に届く）
        el = a + P(s * 1.8, -ln * 0.45, -0.8)
        wr = a + P(s * 2.0, -ln, -1.6)
        out.append(K.blob(nm + '_sh', nm, 'sa', a + P(s * 0.6, 0.2, 0), [2.2, 2.0, 2.2], 6, 3))
        out.append(K.tube(nm + '_u', nm, 'sa', [a + P(-s * 1.8, -0.6, 0.4), a + P(s * 0.2, 0.0, 0), el], [1.7, 1.5, 1.2], 6))
        cut = st >= 3 and s > 0
        if cut:  # 右の前腕の先が欠けて浮く
            mid = el + (wr - el) * 0.45
            out.append(K.tube(nm + '_f', nm, 'sa', [el, mid], [1.2, 1.1], 6))
            off = P(1.2, -1.0, -1.0)
            out.append(K.tube(nm + '_ff', nm, 'sa', [mid + off + P(0, -0.6, 0), wr + off], [1.0, 1.1], 6))
            hb = wr + off
        else:
            out.append(K.tube(nm + '_f', nm, 'sa', [el, wr], [1.2, 1.0], 6))
            hb = wr
        crystal(nm + '_cr', nm, el + (wr - el) * 0.4 + P(s * 1.0, 0, 0.3), (s, 0.5, 0.4), 3.0, 0.8, out)  # 前腕の外の結晶
        out.append(K.blob(nm + '_h', nm, 'sa', hb + P(0, -0.8, -0.2), [1.4, 1.2, 1.5], 6, 3))
        for i, dx in enumerate((-0.7, 0.0, 0.7)):  # 細く長い指
            out.append(K.tube(nm + '_d%d' % i, nm, 'sa', [hb + P(dx, -1.4, -0.4), hb + P(dx * 1.4, -3.2, -1.2)], [0.35, 0.0], 4, tip1=True))
    return out


def legs(k):
    v = k['v']
    out = []
    for nm in ('leg_l', 'leg_r'):
        l = PIV[nm]
        s = -1 if l[0] < 0 else 1
        kn = l + P(s * 0.6, -5.4, -1.4)
        an = l + P(s * 0.8, -10.6, 0.6)
        out.append(K.tube(nm + '_t', nm, 'sa', [l + P(0, 3.0, 0.4), kn], [1.9, 1.4], 6))
        out.append(K.tube(nm + '_s', nm, 'sa', [kn, an], [1.4, 1.1], 6))
        out.append(K.tube(nm + '_ft', nm, 'sa', [an + P(0, 0.2, 1.0), an + P(0, -0.6, -2.6)], [1.2, 0.9], 6, flat=0.55, up=UX))
    return out


def build(v=None, st=None):
    if v is None:  # 12/23: the shape in use lives in abyss_forms.py; a / b / c below are the 12/04 roughs
        import abyss_forms
        return abyss_forms.build('salt_husk', PIV, st or STAGE or 1)
    v = v or PICK_V
    k = dict(v=v, st=st or STAGE or 1)
    return torso(k) + head(k) + arms(k) + legs(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 直立の割れた人形', 'B': 'B 背の盛り上がる猫背・地に届く腕・背の結晶の列', 'C': 'C 胸の抜けた穴・猫背'}


def sil_sheet(out):
    views = [('前', 0, 0), ('横', 90, 0), ('斜め', -35, 15)]
    W, H = 300, 300
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('ABC'):
        F = build(v, 1)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 6.5, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/abyss_salt_husk_mesh_sil_1204.png'))
    elif cmd == 'bb':
        st = int(sys.argv[4]) if len(sys.argv) > 4 else 1
        F = build(sys.argv[2], st)
        K.to_bb(F, skeleton(), sys.argv[3], name='abyss_salt_husk_s%d' % st)
        print('parts', len(F), 'tris', tri_count(F))
