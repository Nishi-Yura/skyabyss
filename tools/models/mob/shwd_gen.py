# -*- coding: utf-8 -*-
"""潮の番人 shore_warden のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/shwd_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/shwd_gen.py bb <案> <出力.bbmodel>
モチーフ（shore_warden_final.py）: 沈んだ塩の蔵の主（名づき）。珊瑚憑きの変種で、銛を突き（thrust）、満ち潮の輪で床を水に沈める（ring）。
座標は geo のまま: 前は +Z（root が Y に 180° 回る）、左（arm_l）は +X。右の前腕（骨 forearm_r）は休みで前へ 70° 上がる。
ここでは回す前の形（垂れた前腕）で組む。受け口 socket_main の銛は shwd_harpoon_1222.py（取り込みで別のメッシュに分かれる）。
形: まっすぐ立つ太い胴の番人。頭は高い巻貝の兜（螺旋の段が後ろへ上がる。口の暗い覗きに小さな目）・兜の両脇から枝分かれする赤い珊瑚の角
（左が大きく右が小さい）・左肩に大きな二枚貝の肩当て（右は藤壺の小さな肩）・胸に帆立の板・だらりと長い左手（珊瑚の指）・右手は銛を握る拳・
腰布・背の後ろに浮く潮の輪（貝と真珠が 8 つ、体に付かない）。
関節: 前腕の根の玉は肘の塊（上腕の骨）の中、支点の x 軸の上に置く。腿の根は腰（骨 body。脚は root の子で兄弟）の中。
材質: ar 藤壺の灰白の鎧 / cn 貝の生成り / bc 藤壺 / sk 水死の灰青の肌 / cl 暗い青緑の腰布 / co 紅の珊瑚 / gl 真珠。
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
SKEL = json.loads((ROOT / 'tools/sources/shore_warden_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 27, 0)
PICK_V = 'C'
# 敵の武器（受け口の骨の形）は体と別のメッシュにする（lordmesh install → install_lowpoly.py --split。LowPolyGeoRenderer の OwnWeaponLayer が描く）
SPLIT = ('socket_main',)
STAGE = 0
UX = np.array((1.0, 0.0, 0.0))
UY = np.array((0.0, 1.0, 0.0))
UZ = np.array((0.0, 0.0, 1.0))
RING_C = (0.0, 28.0, -9.0)


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def ell(y, rx, rz, cz=0.0, n=12, cx=0.0):
    return [P(cx + rx * math.sin(2 * math.pi * i / n), y, cz + rz * math.cos(2 * math.pi * i / n)) for i in range(n)]


def body(k):
    v = k['v']
    out = [K.loft('hips', 'body', 'cl', [ell(14.6, 5.6, 3.8), ell(18.0, 6.0, 4.0), ell(21.4, 6.2, 4.2)])]
    out.append(K.loft('belt', 'body', 'ar', [ell(19.0, 6.5, 4.5), ell(21.4, 6.6, 4.6)]))
    for nm, z, yb in (('cloth_f', 4.4, 7.6), ('cloth_b', -4.4, 8.6)):
        s = 1 if z > 0 else -1
        out.append(K.tube(nm, 'body', 'cl', [P(0, 20.0, z), P(0, 14.0, z + s * 0.6), P(0, yb, z + s * 1.0)], [4.6, 4.8, 4.4], 4, flat=0.12, phase=math.pi / 4, up=UX))
    out.append(K.loft('chest', 'body', 'ar', [ell(20.8, 6.2, 4.4), ell(24.0, 6.8, 5.0), ell(29.0, 7.4, 5.4), ell(32.6, 7.0, 5.0), ell(34.6, 4.6, 3.8)]))
    # 胸の帆立の板（扇）
    S = 1.0 if v == 'A' else 1.15
    sc = P(0, 27.0, 5.6)
    fan = []
    for a in np.linspace(-62, 62, 9):
        t = math.radians(a)
        fan.append([sc + P(0, -4.2 * S, 0) + P(5.4 * S * math.sin(t) * f, 9.0 * S * math.cos(t) * f, 0.9 * (1 - f) + 0.1) for f in (0.15, 1.0)])
    secs = [[p[0] + P(0, 0, -0.5), p[1] + P(0, 0, -0.5), p[1] + P(0, 0, 0.5), p[0] + P(0, 0, 0.5)] for p in fan]
    out.append(K.loft('scallop', 'body', 'cn', secs))
    out.append(K.loft('collar', 'body', 'bc', [ell(33.6, 5.0, 4.2), ell(35.4, 4.4, 3.8)]))
    out.append(K.blob('back_plate', 'body', 'bc', P(0, 28.0, -5.2), [5.4, 4.8, 1.0], 8, 3))
    if v == 'C':  # 胸と背の藤壺の房
        for j, c in enumerate((P(4.6, 31.4, 4.2), P(-5.4, 24.0, 3.6), P(3.0, 22.6, -4.6), P(-4.0, 32.0, -4.0))):
            out.append(K.tube('barn%d' % j, 'body', 'bc', [c - c * 0.04, c + c * 0.08], [0.9, 0.7], 6))
    # 背の後ろに浮く潮の輪（貝と真珠が 8 つ）
    rc = P(*RING_C)
    R = 9.0 if v == 'A' else 10.0
    for j in range(8):
        t = 2 * math.pi * j / 8
        c = rc + P(R * math.cos(t), R * math.sin(t), 0)
        if j % 2 == 0:
            out.append(K.blob('pearl%d' % j, 'body', 'gl', c, [1.3, 1.3, 1.3], 7, 4))
        else:
            out.append(K.blob('rshell%d' % j, 'body', 'cn', c, [2.0, 2.0, 0.6], 7, 3))
    return out


def head(k):
    v = k['v']
    pv = PIV['head']
    S = 1.0 if v == 'A' else 1.15
    out = [K.blob('hk', 'head', 'sk', pv + P(0, 0.4, 0), [2.4, 1.6, 2.4], 7, 3)]
    out.append(K.blob('helm', 'head', 'cn', P(0, 38.4, 0.2), [4.6, 4.8, 4.8], 11, 6))
    out.append(K.tube('helm_lip', 'head', 'cn', [P(-4.8, 34.6, 3.6), P(0, 34.0, 5.4), P(4.8, 34.6, 3.6)], [0.9, 1.1, 0.9], 5))
    out.append(K.tube('whorl', 'head', 'cn', [P(0, 41.4, 0.0), P(0, 45.4 * 1.0, -1.6), P(0, 48.8, -4.0 * S), P(0, 51.6, -7.4 * S), P(0, 52.6, -9.4 * S)],
                      [3.9, 3.2 * S, 2.2 * S, 1.0, 0.0], 9, tip1=True, twist=40.0))
    # 珊瑚の角: 左 (+X) が大きく枝分かれ、右は小さい
    C = 1.0 if v == 'A' else 1.25
    b = P(4.2, 39.0, 0)
    m = b + P(1.6 * C, 6.0 * C, 0)
    out.append(K.tube('coral_l', 'head', 'co', [b + P(-0.6, -0.4, 0), b + P(0.6, 3.0 * C, 0), m, m + P(0.6, 4.4 * C, -0.2)], [1.1, 0.95, 0.75, 0.0], 6, tip1=True))
    out.append(K.tube('coral_l_a', 'head', 'co', [b + P(1.0, 4.0 * C, 0), b + P(4.0 * C, 5.4 * C, 0.2), b + P(5.2 * C, 9.8 * C, 0.1)], [0.7, 0.6, 0.0], 5, tip1=True))
    out.append(K.tube('coral_l_b', 'head', 'co', [b + P(3.0 * C, 5.0 * C, 0.1), b + P(4.6 * C, 5.8 * C, -0.8), b + P(6.4 * C, 6.4 * C, -1.2)], [0.5, 0.4, 0.0], 4, tip1=True))
    b = P(-4.2, 39.0, 0)
    out.append(K.tube('coral_r', 'head', 'co', [b + P(0.6, -0.4, 0), b + P(-0.8, 3.4 * C, 0), b + P(-1.6, 6.6 * C, 0.2)], [0.95, 0.75, 0.0], 5, tip1=True))
    out.append(K.tube('coral_r_a', 'head', 'co', [b + P(-0.5, 3.0 * C, 0), b + P(-3.2 * C, 4.0 * C, 0.2), b + P(-3.8 * C, 6.4 * C, 0.2)], [0.55, 0.45, 0.0], 4, tip1=True))
    return out


def arms(k):
    v = k['v']
    S = 1.0 if v == 'A' else 1.15
    out = []
    # 左腕 (+X): 二枚貝の肩当てと、だらりと長い珊瑚の指の手
    pv = PIV['arm_l']
    out.append(K.blob('shoulder_l', 'arm_l', 'sk', P(6.4, 29.4, 0), [2.6, 2.4, 2.4], 7, 3))
    out.append(K.blob('sk_l', 'arm_l', 'sk', pv, [1.6, 1.6, 1.6], 6, 3))
    out.append(K.tube('upper_l', 'arm_l', 'sk', [P(7.8, 29.0, 0), P(8.2, 20.4, 0)], [1.8, 1.6], 7))
    out.append(K.blob('elbow_l', 'arm_l', 'sk', P(7.6, 19.8, 0), [2.4, 1.7, 1.9], 7, 3))
    for j, (dy, r) in enumerate(((0.0, 1.0), (-2.2, 0.85))):
        out.append(K.blob('clam_l%d' % j, 'arm_l', 'cn', P(8.6 + 0.4 * j, 33.0 + dy, 0), [5.0 * S * r, 1.4, 5.0 * S * r], 10, 3,
                          fn=lambda p, d, y0=33.0 + dy: P(p[0], p[1] - 0.32 * max(0.0, p[0] - 6.0), p[2])))
    fa = PIV['forearm_l']
    out.append(K.blob('fk_l', 'forearm_l', 'sk', P(7.6, 19.4, 0), [1.6, 1.4, 1.6], 6, 3))
    hand = P(8.0, 7.4, 0.2)
    out.append(K.tube('fore_l', 'forearm_l', 'sk', [P(7.8, 19.6, 0), hand], [1.5, 1.3], 7))
    out.append(K.blob('hand_l', 'forearm_l', 'sk', hand, [1.8, 2.2, 2.0], 7, 3))
    for j, (dx, dz) in enumerate(((-1.0, 1.4), (1.0, 1.2), (0.0, -1.4))):
        b = hand + P(dx, -1.4, dz)
        out.append(K.tube('finger_l%d' % j, 'forearm_l', 'co', [b + P(0, 0.8, 0), b + P(dx * 0.3, -1.8, dz * 0.2), b + P(dx * 0.5, -3.6 * S, dz * 0.1 + 0.4)], [0.6, 0.5, 0.0], 5, tip1=True))
    # 右腕 (-X): 藤壺の小さな肩、銛を握る拳（前腕は休みで 70° 上がる）
    pv = PIV['arm_r']
    out.append(K.blob('shoulder_r', 'arm_r', 'bc', P(-7.4, 31.4, 0), [2.8, 2.4, 3.0], 8, 3))
    out.append(K.blob('sk_r', 'arm_r', 'sk', pv, [1.6, 1.6, 1.6], 6, 3))
    for j, c in enumerate((P(-8.8, 34.6, -0.6), P(-7.0, 34.4, 1.8))):
        out.append(K.tube('barn_r%d' % j, 'arm_r', 'bc', [c + P(0, -0.8, 0), c + P(0, 0.6, 0)], [1.0, 0.8], 6))
    out.append(K.tube('upper_r', 'arm_r', 'sk', [P(-7.6, 30.0, 0), P(-6.8, 20.4, 0.3)], [1.8, 1.6], 7))
    out.append(K.blob('elbow_r', 'arm_r', 'sk', P(-6.0, 19.6, 0.5), [2.4, 1.8, 2.0], 7, 3))
    fa = PIV['forearm_r']
    out.append(K.blob('fk_r', 'forearm_r', 'sk', P(-5.5, 19.2, 0.6), [1.5, 1.3, 1.5], 6, 3))
    fist = P(-5.5, 10.0, 0.6)
    out.append(K.tube('fore_r', 'forearm_r', 'sk', [P(-5.5, 19.4, 0.6), fist], [1.5, 1.35], 7))
    out.append(K.blob('fist_r', 'forearm_r', 'sk', fist, [2.0, 1.8, 2.1], 7, 3))
    return out


def legs(k):
    out = []
    for bone in ('leg_l', 'leg_r'):
        pv = PIV[bone]
        s = 1 if pv[0] > 0 else -1
        sd = bone[-1]
        kn = P(s * 3.8, 10.0, 0.6)
        an = P(s * 3.8, 3.0, 0.0)
        out.append(K.blob('hip_' + sd, bone, 'cl', pv + P(s * 0.6, -0.4, 0), [2.4, 2.2, 2.4], 7, 3))
        out.append(K.tube('thigh_' + sd, bone, 'cl', [pv + P(s * 0.6, 0, 0), kn], [2.4, 2.0], 7))
        out.append(K.blob('knee_' + sd, bone, 'bc', kn + P(0, 0, 1.4), [2.2, 1.8, 1.0], 7, 3))
        out.append(K.tube('shin_' + sd, bone, 'sk', [kn, an], [1.9, 1.6], 7))
        out.append(K.blob('foot_' + sd, bone, 'ar', P(s * 3.8, 1.5, 0.8), [2.8, 1.5, 3.6], 8, 3))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return body(k) + head(k) + arms(k) + legs(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 潮の番人（ラフ）', 'B': 'B 巻貝・珊瑚・二枚貝・帆立・潮の輪を大きく', 'C': 'C B に胸と背の藤壺の房'}


def sil_sheet(out):
    views = [('前', 180, 5), ('横', 90, 5), ('後ろ斜め', -30, 10)]   # geo の前は +Z
    W, H = 300, 400
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('ABC'):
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
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/shore_warden_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='shore_warden')
        print('parts', len(F), 'tris', tri_count(F))
