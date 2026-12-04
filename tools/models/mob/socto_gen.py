# -*- coding: utf-8 -*-
"""殻の大蛸 shell_octopus のメッシュの出発点（12/04、docs/STYLE.md。道具は lordmesh.py）。

  python -I tools/models/mob/socto_gen.py sil [<出力.png>]        # シルエット 3 案（殻の作りが違う 3 つ）
  python -I tools/models/mob/socto_gen.py bb <案> <出力.bbmodel>
モチーフ: 潮の洞の主。殻を背負う蛸。白殻の主（渦巻きの巻貝）と同じに見えないよう、殻は渦にしない。
頭は人の顔にしない: 前は嘴（beak_u/d）とそのまわりの口の肉、眼は横に 1 つだけ大きく（右は潰れた傷）。
骨の名前と支点は今の geo と同じ（前 = -Z）。腕 5 本 = arm<i> → arm<i>_m → arm<i>_tip。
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
SKEL = json.loads((ROOT / 'tools/sources/shell_octopus_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 18, 2)
PICK_V = 'A'


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def bez(a, b, c, n):
    return [a * (1 - t) ** 2 + b * 2 * t * (1 - t) + c * t * t for t in np.linspace(0, 1, n)]


# ---- 殻 ----------------------------------------------------------------
def shell_A(k):
    """直角石: まっすぐな長い円錐が後ろ上へ。先は折れて欠け、節の締まりと縦の稜。"""
    out = []
    ap = P(0, 16.5, 1.0)  # 口（外套が入る）
    pts = bez(ap, ap + P(0, 7.0, 18.0), ap + P(2.0, 22.0, 34.0), 12)
    rad = []
    for i in range(12):
        t = i / 11
        r = 12.0 * (1 - t) + 3.4 * t
        if i % 3 == 2 and 0 < i < 11:
            r *= 0.9  # 節の締まり
        rad.append(r)
    out.append(K.tube('shell', 'shell', 'sh', pts, rad, 10, phase=0.3))
    # 口の縁（厚い唇）
    out.append(K.tube('lip', 'shell', 'sh', [pts[0] + P(0, 0, -1.2), pts[0] + P(0, 0, 1.6)], [12.9, 12.4], 10, phase=0.3))
    # 折れた先: ぎざぎざの欠け 3 本
    e = pts[-1]
    d = K._unit(pts[-1] - pts[-2])
    for j, (a, ln) in enumerate(((0.4, 3.6), (2.6, 2.2), (4.4, 2.9))):
        o = P(math.cos(a) * 2.6, math.sin(a) * 2.6, 0)
        out.append(K.tube('brk%d' % j, 'shell', 'sh', [e + o - d * 1.5, e + o + d * ln], [1.2, 0.0], 4, tip1=True))
    out.append(K.blob('siph', 'shell', 'sk', e + d * 0.2, [1.6, 1.6, 0.6], 6, 3))
    # 付着物: 藤壺の群れ（殻の上・横）と光る珊瑚の枝
    for j, (i, ang, s) in enumerate(((3, 0.3, 1.6), (4, -0.9, 1.2), (6, 0.8, 1.3), (5, 2.0, 1.0), (8, 0.1, 0.9))):
        c = pts[i]
        n = K._unit(P(math.sin(ang), math.cos(ang), -0.25))
        base = c + n * (rad[i] - 0.8)
        out.append(K.tube('barn%d' % j, 'shell', 'br', [base - n * 1.2, base + n * s * 1.6], [s * 1.5, s * 0.9], 6, tip1=False))
    for j, (i, ang, ln) in enumerate(((2, -0.5, 9.0), (5, 0.7, 6.5), (7, -1.2, 5.0))):
        c = pts[i]
        n = K._unit(P(math.sin(ang), math.cos(ang), 0.15))
        base = c + n * (rad[i] - 1.5)
        mid = base + n * ln * 0.55 + P(0.8, 0, 0.6)
        tip = base + n * ln
        out.append(K.tube('coral%d' % j, 'shell', 'cr', [base, mid, tip], [1.2, 0.8, 0.0], 5, tip1=True))
        out.append(K.tube('coralb%d' % j, 'shell', 'cr', [mid, mid + K._unit(n + P(0.9, 0.2, 0)) * ln * 0.4], [0.7, 0.0], 4, tip1=True))
    return out


def shell_B(k):
    """二枚貝の片殻を背に立てる: 扇の放射の稜、縁は波。"""
    out = []
    hinge = P(0, 17.0, 6.0)
    for j in range(9):
        a = -1.25 + j * 2.5 / 8
        tip = hinge + P(math.sin(a) * 20.0, 6.0 + math.cos(a) * 15.0, 9.0 + math.cos(a) * 4.0)
        out.append(K.tube('rib%d' % j, 'shell', 'sh', [hinge + P(0, 0, -1.0), (hinge + tip) / 2 + P(0, 1.5, 1.6), tip],
                          [1.6, 3.2, 2.6], 5, flat=0.5))
    out.append(K.blob('fan', 'shell', 'sh', hinge + P(0, 13.0, 9.0), [18.0, 13.5, 2.6], 12, 6, rot=K.rot_m(rx=-0.35)))
    return out


def shell_C(k):
    """瓦の甲: 外套の背に 6 枚の弧の板が瓦のように重なる。"""
    out = []
    for j in range(6):
        c = P(0, 22.0 - j * 0.8, -2.0 + j * 4.2)
        w = 12.5 - abs(j - 2) * 1.0
        out.append(K.blob('plate%d' % j, 'shell', 'sh', c, [w, 4.2, 3.4], 10, 4, rot=K.rot_m(rx=-0.45)))
    return out


# ---- 胴・頭 ------------------------------------------------------------
def body(k):
    out = []
    v = k['v']
    if v == 'A':
        out.append(K.blob('mantle', 'body', 'fl', P(0, 16.5, 3.0), [10.4, 8.6, 9.0], 12, 6))
    else:
        out.append(K.blob('mantle', 'body', 'fl', P(0, 18.0, 6.0), [10.6, 9.4, 11.0], 12, 6))
    out.append(K.blob('web', 'body', 'fl', P(0, 9.6, -9.5), [9.6, 3.2, 7.6], 10, 4))  # 腕の付け根の膜
    return out


def head(k):
    out = []
    h = PIV['head']
    out.append(K.blob('hd', 'head', 'fl', h + P(0, -0.4, -2.4), [8.2, 6.8, 7.4], 12, 6))
    # 口の肉の輪（嘴を囲む）
    bu, bd = PIV['beak_u'], PIV['beak_d']
    mc = (bu + bd) / 2 + P(0, 0, 0.6)
    out.append(K.blob('buccal', 'head', 'lp', mc, [5.0, 4.4, 2.6], 10, 4))
    for j in range(7):
        a = 2 * math.pi * j / 7 + 0.2
        b0 = mc + P(math.cos(a) * 3.6, math.sin(a) * 3.2, -0.6)
        out.append(K.tube('pap%d' % j, 'head', 'lp', [b0, b0 + P(math.cos(a) * 1.6, math.sin(a) * 1.4, -1.8)], [1.0, 0.0], 4, tip1=True))
    # 嘴: 上は鉤、下は短い受け
    out.append(K.tube('beaku', 'beak_u', 'bk', [bu + P(0, -0.4, 2.0), bu + P(0, 0.4, -1.8), bu + P(0, -1.0, -4.4), bu + P(0, -3.6, -5.2)],
                      [2.6, 2.2, 1.3, 0.0], 6, flat=0.7, tip1=True))
    out.append(K.tube('beakd', 'beak_d', 'bk', [bd + P(0, 0.4, 2.0), bd + P(0, 0.2, -1.6), bd + P(0, 1.6, -3.2)],
                      [2.2, 1.7, 0.0], 6, flat=0.7, tip1=True))
    # 眼: 左に 1 つだけ大きく（横の細い瞳が光る）、右は潰れた傷の畝
    e = h + P(-7.0, 2.4, -3.0)
    out.append(K.blob('eyelid', 'head', 'fl', e, [2.6, 3.0, 3.2], 8, 4))
    out.append(K.blob('eye', 'head', 'ey', e + P(-1.6, 0.2, -0.2), [1.6, 2.2, 2.4], 8, 4))
    out.append(K.tube('pupil', 'head', 'gl', [e + P(-2.9, 0.2, -1.6), e + P(-2.9, 0.2, 1.4)], [0.45, 0.45], 4))
    # 眼の上の角のようなひげ（3 本、後ろへ反る。大きい順）
    for j, (dz, L) in enumerate(((-1.0, 4.6), (1.0, 3.4), (2.8, 2.4))):
        q = e + P(0.6, 2.4, dz)
        out.append(K.tube('cirr%d' % j, 'head', 'fl', [q - P(-0.4, 1.2, 0), q + P(-0.8, L * 0.6, L * 0.25), q + P(-1.4, L * 0.9, L * 0.75)], [0.9, 0.6, 0.0], 5, tip1=True))
    # 頭頂の疣（大小 3 つ、右へ寄る）
    for j, (o, r) in enumerate((((2.6, 6.0, -1.0), 1.5), ((4.4, 5.0, 1.6), 1.1), ((0.8, 6.2, 2.0), 0.9))):
        out.append(K.blob('wart%d' % j, 'head', 'lp', h + P(*o), [r, r * 0.7, r], 6, 3))
    s = h + P(6.6, 2.6, -3.4)
    out.append(K.tube('scar', 'head', 'lp', [s + P(0.4, 1.8, -1.2), s, s + P(0.6, -1.6, 1.4)], [0.8, 1.0, 0.7], 5))
    # 漏斗（左の首の後ろ下へ）
    f0 = h + P(-5.0, -3.0, 3.0)
    out.append(K.tube('funnel', 'head', 'fl', [f0 + P(3.0, 1.0, -1.0), f0, f0 + P(-3.0, -1.4, 3.0)], [2.0, 1.7, 1.4], 6))
    out.append(K.blob('funnelh', 'head', 'sk', f0 + P(-3.1, -1.4, 3.1), [1.2, 1.2, 1.2], 6, 3))
    return out


# ---- 腕 ----------------------------------------------------------------
CURL = [(-1, 1.0), (1, 0.6), (-1, 1.3), (1, 0.8), (1, 1.1)]  # 腕ごとの巻きの向きと強さ（左右をそろえない）
THICK = [1.0, 0.85, 1.12, 0.8, 0.95]


def arms(k):
    out = []
    for i in range(5):
        r0, rm, rt = PIV['arm%d' % i], PIV['arm%d_m' % i], PIV['arm%d_tip' % i]
        d = K._unit(rt - rm)
        side = K._unit(np.cross(d, P(0, 1, 0)))
        cs, cw = CURL[i]
        th = THICK[i]
        root = r0 + K._unit(P(0, 12, 0) - r0) * 4.0 + P(0, 2.0, 0)  # 胴の芯まで深く
        # 腕は S 字にうねる（両端の関節の位置は変えない）。根は太く、先へ強く細る
        sd = K._unit(np.cross(K._unit(rm - r0), P(0, 1, 0)))
        out.append(K.tube('a%d' % i, 'arm%d' % i, 'fl', [root, r0, r0 + (rm - r0) * 0.36 + sd * cs * 1.6 + P(0, 1.8, 0), r0 + (rm - r0) * 0.7 - sd * cs * 0.9 + P(0, 1.0, 0), rm + d * 1.5],
                          [4.8 * th, 4.4 * th, 3.6 * th, 3.0 * th, 2.7 * th], 7, flat=0.75))
        out.append(K.tube('a%dm' % i, 'arm%d_m' % i, 'fl', [rm - d * 1.5, rm + (rt - rm) * 0.38 - side * cs * 1.3 + P(0, 1.1, 0), rm + (rt - rm) * 0.72 + side * cs * 0.8 + P(0, 0.4, 0), rt + d * 1.2],
                          [2.6 * th, 2.25 * th, 1.95 * th, 1.75 * th], 7, flat=0.75))
        if i in (1, 3):  # 内の 2 本は先を持ち上げて前で鉤に巻く（構え）
            p1 = rt + d * 3.0 + P(0, 4.5, 0)
            p2 = p1 + d * 1.5 + P(0, 6.5, 0) - side * cs * 1.0
            p3 = p2 - d * 2.5 + P(0, 3.0, 0) - side * cs * 1.5
            p4 = p3 - d * 3.0 + P(0, -2.0, 0)
            p5 = p4 - d * 0.8 + P(0, -2.6, 0) + side * cs * 0.8
            pts = [rt - d * 1.2, p1, p2, p3, p4, p5]
            rr = [1.9 * th, 1.6 * th, 1.25 * th, 0.9 * th, 0.55 * th, 0.0]
        else:  # 外と中の 3 本は地を這い、先が横へ渦に巻く
            p1 = rt + d * 5.0 + P(0, -3.4, 0)
            p2 = p1 + d * 4.0 + side * cs * 1.5 * cw
            pts = [rt - d * 1.2, p1, p2]
            c = p2 + side * cs * 2.4 * cw
            for j, a in enumerate(np.linspace(0.0, 1.6 * math.pi, 5)[1:]):
                rr_ = 2.4 * cw * (1 - 0.18 * j)
                pts.append(c - side * cs * math.cos(a) * rr_ + d * math.sin(a) * rr_ + P(0, 0.5 + 0.6 * j, 0))
            rr = [1.9 * th, 1.5 * th, 1.15 * th, 0.9 * th, 0.7 * th, 0.45 * th, 0.0]
        out.append(K.tube('a%dt' % i, 'arm%d_tip' % i, 'fl', pts, rr, 6, flat=0.75, tip1=True))
    return out


def build(v=None):
    v = v or PICK_V
    k = dict(v=v)
    sh = {'A': shell_A, 'B': shell_B, 'C': shell_C}[v](k)
    return sh + body(k) + head(k) + arms(k)


def tri_count(F):
    return sum(len(f) - 2 for p in F for f in p.F)


NAMES = {'A': 'A 直角石の殻（まっすぐな長い円錐が後ろ上へ、先は折れて欠ける・藤壺と珊瑚）',
         'B': 'B 二枚貝の片殻（扇の殻を帆のように背に立てる）',
         'C': 'C 瓦の甲（外套の背に弧の板 6 枚が重なる）'}


def sil_sheet(out):
    views = [('前', 0, 0), ('横', 90, 0), ('斜め上', -40, 30)]
    W, H = 380, 320
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    res = []
    for r, v in enumerate('ABC'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            im = K.render(F, yaw, pit, (W, H), 3.6, VIEW_C, flat=(200, 190, 180))
            pl = K.render([], yaw, pit, (W, H), 3.6, VIEW_C, bg=(0, 0, 0, 0), extra=[(p, (90, 130, 200)) for p in K.player_box(-34, -6)])
            im.alpha_composite(pl)
            sheet.paste(im, (i * W, y + 30))
        res.append((v, tri_count(F)))
    sheet.save(out)
    print(out, res)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/shell_octopus_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='shell_octopus_' + sys.argv[2])
        print('parts', len(F), 'tris', tri_count(F))
