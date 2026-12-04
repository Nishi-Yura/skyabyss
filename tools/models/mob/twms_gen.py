# -*- coding: utf-8 -*-
"""あいだに座すもの tower_master（塔の主）のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/twms_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/twms_gen.py bb <案> <出力.bbmodel>
モチーフ（tower_master_final.py）: 塔の頂の橋の北の端に座る、淵から生えた巨人。前は -Z、ゲームでは 5 倍。骨は今の geo のまま。
目のない白い大きな面に縦に裂ける口（金の歯）・前へ反る長い角（右 金 / 左 黒）と金の棘の冠・前へ傾いた黒い石の厚い胸に金の肋の籠と奥の核・
右腕は白い衣と金の籠手（人さし指は別の骨）・左腕は黒い石と紫の筋・金の枷と垂れる鎖・脚の代わりに黒い石の根と折れた白い柱・
背に大きな輪の門（羽 16 枚が長短交互、内に夜空）。合図の印（sigil・palm_l）は青白く光る線の輪。
関節: 頭は肩の段に、腕は肩の段に、前腕は肘の塊に、手は前腕の先に、指は手の甲に沈める。palm の印は手の下へ光の脚で届く。
材質: bk 黒い石 / bd 暗い石 / wh 白い面 / cw 白い衣 / gd 金 / ir 鉄 / mo 口の中 / st 星の傷（光る） / sk 夜空。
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
SKEL = json.loads((ROOT / 'tools/sources/tower_master_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 80, 40)
PICK_V = 'C'
STAGE = 0
UX = np.array((1.0, 0.0, 0.0))
UY = np.array((0.0, 1.0, 0.0))
UZ = np.array((0.0, 0.0, 1.0))
RC = np.array((0.0, 112.8, 98.4))   # 門の中心


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


def tf(pts, rot=None, pivot=None):
    if rot is None:
        return pts
    R = K.rot_m(*rot)
    pv = np.asarray(pivot, float)
    return [pv + R @ (np.asarray(p) - pv) for p in pts]


def oct_ring(y, x0, x1, z0, z1, ch):
    return [P(x0 + ch, y, z0), P(x1 - ch, y, z0), P(x1, y, z0 + ch), P(x1, y, z1 - ch),
            P(x1 - ch, y, z1), P(x0 + ch, y, z1), P(x0, y, z1 - ch), P(x0, y, z0 + ch)]


def cbox(name, bone, mat, lo, hi, ch=1.5, rot=None, pivot=None):
    """角を落とした箱（上下も面取り）"""
    x0, y0, z0 = lo
    x1, y1, z1 = hi
    c = min(ch, (x1 - x0) / 3, (y1 - y0) / 3, (z1 - z0) / 3)
    rings = [oct_ring(y0, x0 + c, x1 - c, z0 + c, z1 - c, c), oct_ring(y0 + c, x0, x1, z0, z1, c * 1.4),
             oct_ring(y1 - c, x0, x1, z0, z1, c * 1.4), oct_ring(y1, x0 + c, x1 - c, z0 + c, z1 - c, c)]
    return K.loft(name, bone, mat, [tf(r, rot, pivot) for r in rings])


def ering(y, cx, cz, rx, rz, n=8, rot=22.5, wob=None):
    out = []
    for i in range(n):
        t = math.radians(rot + 360.0 * i / n)
        k = 1.0 + (wob[i % len(wob)] if wob else 0.0)
        out.append(P(cx + rx * k * math.sin(t), y, cz - rz * k * math.cos(t)))
    return out


def link_chain(tag, bone, a, c, n, s, mat):
    a, c = P(*a), P(*c)
    d = (c - a) / n
    side = np.cross(K._unit(d), UY)
    if np.linalg.norm(side) < 1e-3:
        side = UX
    out = []
    for i in range(n):
        p, q = a + d * i, a + d * (i + 1.15)
        up = side if i % 2 == 0 else np.cross(K._unit(d), side)
        out.append(K.tube('%s%d' % (tag, i), bone, mat, [p, q], s * 0.5, 4, flat=0.45, up=up, phase=math.pi / 4))
    return out


# ---- 脚の代わり（骨 legs） ----

def legs(k):
    v = k['v']
    out = []
    out.append(K.loft('hip', 'legs', 'bk', [ering(20, 0, 39, 27, 21, wob=[0.0, 0.05, -0.04, 0.03]), ering(34, 0, 39, 32, 24),
                                           ering(48, 0, 39, 30, 23, wob=[0.02, -0.03, 0.04, 0.0])]))
    out.append(K.loft('trunk', 'legs', 'bk', [ering(24, 0, 39, 25, 19), ering(-4, 0, 39, 24, 18, wob=[0.06, -0.05, 0.02, -0.04]),
                                             ering(-22, -1, 38, 22, 17), ering(-44, -2.5, 37, 19, 15, wob=[-0.05, 0.04, 0.05, -0.03]),
                                             ering(-64, -4.5, 36, 17, 13)]))
    roots = [
        ('ra', [(-22, 12, 30), (-46, -24, 10), (-54, -62, -2), (-58, -66, -10)], (10, 7, 4.5, 0)),
        ('rb', [(22, 6, 50), (44, -32, 62), (40, -64, 76), (38, -66, 84)], (9, 6, 4, 0)),
        ('rc', [(14, -8, 24), (32, -44, 6), (36, -66, -6), (37, -66, -12)], (7.5, 5, 3, 0)),
        ('rd', [(-14, -16, 54), (-30, -50, 72), (-26, -66, 84), (-25, -66, 90)], (7.5, 5, 3, 0)),
        ('re', [(-6, -40, 26), (-8, -66, 10), (-9, -66, 4)], (6, 3.5, 0)),
    ]
    if v != 'A':
        roots.append(('rf', [(18, -30, 30), (40, -58, 28), (52, -66, 20), (58, -66, 16)], (7, 4.5, 2.5, 0)))
    for tag, pts, ws in roots:
        out.append(K.tube(tag, 'legs', 'bk', [P(*p) for p in pts], list(ws), 6, phase=0.3, tip1=True))
    # 折れた白い柱（左の後ろ）と金の帯
    rot, pv = (0, 0, -6), (-52, -64, 52)
    out.append(K.loft('pillar', 'legs', 'wh', [tf(ering(y, -52, 52, 8, 8), rot, pv) for y in (-64, 22)] +
                      [tf([p + P(0, 2.5 * ((i * 5) % 3) - 1.0, 0) for i, p in enumerate(ering(24, -52, 52, 7.6, 7.6))], rot, pv)]))
    out.append(K.loft('pillar_band', 'legs', 'gd', [tf(ering(y, -52, 52, 9.6, 9.6), rot, pv) for y in (6, 10)]))
    out.append(K.loft('pillar_band2', 'legs', 'gd', [tf(ering(y, -52, 52, 9.6, 9.6), rot, pv) for y in (-50, -46)]))
    rt, pt = (4, 0, -24), (-50, 24, 52)
    off = P(0, 4.0 if v == 'C' else 0.0, 0)
    out.append(K.loft('pillar_top', 'legs', 'wh', [tf([p + off + P(0, 2.0 * ((i * 7) % 3) - 1.0, 0) for i, p in enumerate(ering(24.6, -51, 52, 7, 7))], rt, pt),
                                                   tf([p + off for p in ering(38, -51, 52, 6.4, 6.4)], rt, pt),
                                                   tf([p + off + P(0, 1.6 * ((i * 3) % 3) - 0.6, 0) for i, p in enumerate(ering(40, -51, 52, 5.8, 5.8))], rt, pt)]))
    out.append(K.loft('stump', 'legs', 'wh', [tf(ering(y, 48, 40, 6, 6), (0, 0, 8), (48, -64, 40)) for y in (-64, -16)] +
                      [tf([p + P(0, 2.4 * ((i * 5) % 3) - 1.2, 0) for i, p in enumerate(ering(-14, 48, 40, 5.6, 5.6))], (0, 0, 8), (48, -64, 40))]))
    out += link_chain('lchain', 'legs', (26, 30, 24), (40, -56, 10), 9, 6, 'ir')
    return out


# ---- 胴（骨 body）・核（骨 core） ----

def chest_z(y):
    return 38.0 - (y - 64.0) * 0.176


def body(k):
    v = k['v']
    out = []
    W = 1.0 if v == 'A' else 1.06
    out.append(K.loft('chest', 'body', 'bk', [ering(62, 0, chest_z(62), 30, 20), ering(74, 0, chest_z(74), 38 * W, 24, wob=[0.0, 0.04, -0.02, 0.03]),
                                             ering(90, 0, chest_z(90), 42 * W, 25), ering(104, 0, chest_z(104), 39 * W, 23, wob=[0.03, -0.02, 0.0, 0.02])]))
    out.append(K.loft('waist', 'body', 'bk', [ering(40, 0, 41, 25, 17), ering(56, 0, 41, 23, 16), ering(68, 0, 40, 27, 18)]))
    out.append(K.loft('trap', 'body', 'bk', [ering(96, 0, 39, 34, 18), ering(104, 0, 38, 38, 19), ering(112, 0, 39, 28, 16)]))
    out.append(K.loft('collar', 'body', 'bd', [ering(104, 0, 38, 19, 13), ering(115, 0, 38, 17, 12)]))
    out.append(K.blob('niche', 'body', 'bd', P(0, 83, 14.5), [14, 15, 4.5], 8, 4))
    out.append(K.blob('sternum', 'body', 'gd', P(0, 63.5, 16.5), [4, 3.4, 3.5], 6, 3))
    R = 1.8 if v == 'A' else 2.2
    for i, y in enumerate((92, 84, 76, 68)):
        for s in (1, -1):
            pts = [P(s * 9, y + 1, 10.5 + i * 0.8), P(s * 20, y - 4, 3 + i), P(s * 33, y - 9, 12 + i), P(s * 38, y - 11, 20 + i)]
            out.append(K.tube('rib%d%s' % (i, 'r' if s > 0 else 'l'), 'body', 'gd', pts, [R * 0.8, R, R, R * 0.8], 5, flat=0.7, up=UZ))
    out.append(K.tube('rib_spine', 'body', 'gd', [P(0, 96, 11), P(0, 80, 9.5), P(0, 64, 13.5)], [2.2, 2.4, 2.0], 6))
    out += link_chain('belt', 'body', (-27, 52, 23.5), (27, 46, 23.5), 10, 5, 'gd')
    out += link_chain('beltb', 'body', (27, 46, 58.5), (-27, 52, 58.5), 10, 5, 'gd')
    out += link_chain('gch_l', 'body', (-30, 108, 52), (-54, 166, 97), 11, 7, 'ir')
    out += link_chain('gch_r', 'body', (28, 92, 52), (66, 75, 97), 10, 7, 'ir')
    if v != 'A':   # 胸の左右上の角の石の段（胸当ての重なり）
        for s in (1, -1):
            out.append(K.loft('plate_%s' % ('r' if s > 0 else 'l'), 'body', 'bk',
                              [[P(s * x, y, chest_z(y) - z) for x, z in ((14, 23), (36, 20), (40, 12), (20, 18))] for y in (96, 106)]))
    return out


def core(k):
    c = P(0, 78.8, 9.0)
    out = [K.blob('core', 'core', 'st', c, [6.2, 6.2, 3.6], 4, 2, rot=K.rot_m(rz=45))]
    pts = [c + P(9.5 * math.sin(math.radians(a)), 9.5 * math.cos(math.radians(a)), 1.4) for a in range(0, 361, 90)]
    pts[-1] = pts[0] + P(0.001, 0, 0)
    out.append(K.tube('core_frame', 'core', 'gd', pts, 1.2, 4, phase=math.pi / 4))
    return out


# ---- 頭（骨 head・jaw・sigil） ----

def head(k):
    v = k['v']
    out = []
    # 目のない面: 前へ張り出し、頬はこける
    out.append(K.loft('mask', 'head', 'wh', [ering(104, 0, 22, 15, 15), ering(114, 0, 22, 21, 17.5, wob=[0.0, 0.03, -0.06, 0.03]),
                                            ering(128, 0, 22, 23, 18.5, wob=[0.02, 0.0, -0.05, 0.0]), ering(140, 0, 22, 22, 18), ering(146, 0, 22, 19, 16)]))
    out.append(K.loft('brow', 'head', 'wh', [[P(x, y, z + (0.0 if abs(x) < 15 else 2.0)) for y, z in ((136, 6), (138, 1.0), (146, 1.5), (148, 9))]
                                            for x in (-21, -12, 12, 21)]))
    out.append(K.loft('hood', 'head', 'bk', [ering(108, 0, 41, 24, 13), ering(126, 0, 40, 27, 15, wob=[0.0, 0.04, -0.03, 0.02]),
                                            ering(144, 0, 38, 26, 16), ering(152, 0, 34, 18, 13)]))
    out.append(K.blob('mouth_in', 'head', 'mo', P(0, 115, 15), [4, 11, 10], 6, 4))
    for s in (1, -1):
        out.append(cbox('cheek_%s' % ('r' if s > 0 else 'l'), 'head', 'wh', (s * 24 - 3, 105, 8), (s * 24 + 3, 132, 32), 1.5, (0, -10 * s, 0), (s * 23, 118, 20)))
    # 角: 右は金、左は黒
    HS = 1.0 if v == 'A' else 1.15
    for side, mat, rmat in ((1, 'gd', 'bk'), (-1, 'bk', 'gd')):
        nm = 'hr' if side > 0 else 'hl'
        pts = [P(side * 16, 136, 28), P(side * 33, 149 + 3 * (HS - 1) * 10, 31), P(side * 46 * HS, 154 + (HS - 1) * 40, 22),
               P(side * 55 * HS, 155 + (HS - 1) * 30, 6), P(side * 58 * HS, 149, -8 * HS), P(side * 56 * HS, 141, -16 * HS)]
        out.append(K.tube(nm, 'head', mat, pts, [7.2, 5.6, 4.6, 3.4, 2.0, 0.0], 6, tip1=True))
        a, c = pts[1], pts[2]
        out.append(K.tube(nm + '_ring', 'head', rmat, [a + (c - a) * 0.3, a + (c - a) * 0.55], [7.2, 6.8], 8))
    # 金の棘の冠と星の宝石
    out.append(K.loft('crown_band', 'head', 'gd', [ering(y, 0, 21, 19, 15, n=12, rot=0) for y in (143, 148)]))
    spikes = ((0, 22, 0), (8, 16, 9), (15, 11, 16))
    if v != 'A':
        spikes += ((19, 8, 22),)
    for i, (x, hgt, lean) in enumerate(spikes):
        for s in ((1, -1) if x else (1,)):
            b = P(s * x * 0.95, 146, 9 + i * 3)
            t = P(s * (x * 1.3 + 0.01), 146 + hgt * (1.0 if v == 'A' else 1.25), 8 + i * 3 - lean * 0.3)
            out.append(K.tube('crown%d%s' % (i, 'r' if s > 0 else 'l'), 'head', 'gd', [b, b + (t - b) * 0.4, t], [2.2, 1.7, 0.0], 5, tip1=True))
    out.append(K.blob('crown_gem', 'head', 'st', P(0, 153, 8.5), [3.4, 3.8, 2.0], 4, 2))
    return out


def jaw(k):
    return [K.loft('chin', 'jaw', 'wh', [ering(92, 0, 20, 12, 13), ering(97, 0, 20, 16.5, 15), ering(107, 0, 20, 17, 15)]),
            K.blob('jaw_in', 'jaw', 'mo', P(0, 104, 17), [4, 5, 10], 6, 3)]


def circle(c, r, n, plane='xy', a0=0.0):
    pts = []
    for i in range(n + 1):
        t = math.radians(a0 + 360.0 * i / n)
        d = P(math.sin(t), math.cos(t), 0) if plane == 'xy' else P(math.sin(t), 0, -math.cos(t))
        pts.append(c + d * r)
    pts[-1] = pts[0] + (pts[1] - pts[0]) * 0.001
    return pts


def sigil(k):
    c = P(0, 156.8, 30.3)
    out = [K.tube('sig_ring', 'sigil', 'st', circle(c, 16.5, 16), 0.9, 4, up=UZ)]
    out.append(K.tube('sig_ring2', 'sigil', 'st', circle(c, 11.0, 12, a0=15), 0.6, 4, up=UZ))
    for j in range(2):
        tri = [c + P(15.5 * math.sin(math.radians(a)), 15.5 * math.cos(math.radians(a)), 0) for a in (j * 60 + 0, j * 60 + 120, j * 60 + 240, j * 60 + 360)]
        tri[-1] = tri[0] + (tri[1] - tri[0]) * 0.001
        out.append(K.tube('sig_tri%d' % j, 'sigil', 'st', tri, 0.55, 4, up=UZ))
    out.append(K.blob('sig_eye', 'sigil', 'st', c, [2.6, 2.6, 1.0], 4, 2))
    return out


def palm(k):
    c = P(-42, -4.0, -38.6)
    out = [K.tube('palm_ring', 'palm_l', 'st', circle(c, 10.5, 12, 'xz'), 0.6, 4)]
    for j, a in enumerate((45, 165, 285)):
        t = math.radians(a)
        p = c + P(10.5 * math.sin(t), 0, -10.5 * math.cos(t))
        out.append(K.tube('palm_ray%d' % j, 'palm_l', 'st', [p, c + P(6 * math.sin(t), 4.0, -6 * math.cos(t)), c + P(3 * math.sin(t), 6.5, -3 * math.cos(t))], [0.6, 0.5, 0.45], 4))
    out.append(K.blob('palm_drop', 'palm_l', 'st', c + P(0, 2.5, 0), [2.2, 4.2, 2.2], 4, 3))
    return out


# ---- 右腕（天の手） ----

def arm_r(k):
    out = []
    rot, pv = (0, 0, -16), (30, 110, 36)
    out.append(cbox('pau_r', 'arm_r', 'cw', (16, 106, 16), (56, 119, 58), 3.0, rot, pv))
    out.append(cbox('pau_r_rim', 'arm_r', 'gd', (18, 101, 14), (60, 107, 60), 1.5, rot, pv))
    out.append(K.tube('ua_r', 'arm_r', 'cw', [P(30, 104, 38), P(36, 80, 28), P(41, 56, 16)], [12, 11.5, 11], 7))
    out.append(cbox('cuff_r', 'arm_r', 'cw', (29, 48, 3), (53, 64, 27), 2.5))
    out.append(cbox('cuff_r_rim', 'arm_r', 'gd', (28, 46, 2), (54, 50, 28), 1.0))
    a, b = P(41, 58, 17), P(42, 8, -28)
    out.append(K.tube('fa_r', 'fore_r', 'gd', [a, a + (b - a) * 0.5, b], [7.6, 7.0, 6.6], 6))
    for i, (t0, t1) in enumerate(((0.14, 0.24), (0.78, 0.88))):
        out.append(K.tube('brace_r%d' % i, 'fore_r', 'gd', [a + (b - a) * t0, a + (b - a) * t1], [9.6, 9.6], 8))
    out.append(cbox('hand_r', 'hand_r', 'gd', (29, 1, -50), (55, 14, -20), 2.5))
    out.append(K.tube('thumb_r', 'hand_r', 'gd', [P(31, 8, -30), P(24, 4, -40), P(23, 1, -48), P(22.5, 0, -51)], [3.6, 3.0, 2.4, 0.0], 5, tip1=True))
    out.append(K.tube('idx', 'index_r', 'gd', [P(33.2, 4.5, -44), P(33.2, 2.5, -60), P(33.2, 0.5, -70)], [3.6, 3.2, 2.8], 5))
    out.append(K.tube('idx_tip', 'index_r', 'wh', [P(33.2, 0.6, -69), P(33.2, -1.5, -76), P(33.2, -2.0, -78)], [2.6, 1.6, 0.0], 5, tip1=True))
    for i, (x, ln) in enumerate(((39.5, 1.0), (45.5, 1.06), (51, 0.9))):
        z1, z2, z3 = -44, -46 - 13 * ln, -46 - 23 * ln
        out.append(K.tube('fg%d' % i, 'fingers_r', 'gd', [P(x, 4.5, z1), P(x, 2.5, z2), P(x, 0.5, z3)], [3.3, 2.9, 2.6], 5))
        out.append(K.tube('fg%d_tip' % i, 'fingers_r', 'wh', [P(x, 0.6, z3 + 1), P(x, -1.5, z3 - 6), P(x, -2.0, z3 - 8)], [2.3, 1.4, 0.0], 5, tip1=True))
    return out


# ---- 左腕（淵の手） ----

def arm_l(k):
    v = k['v']
    out = []
    rot, pv = (0, 0, 18), (-30, 110, 36)
    out.append(cbox('pau_l', 'arm_l', 'bk', (-62, 104, 12), (-16, 122, 60), 3.0, rot, pv))
    out.append(cbox('pau_l2', 'arm_l', 'bk', (-58, 114, 18), (-26, 128, 54), 2.5, (0, 0, 24), (-34, 118, 36)))
    out.append(cbox('pau_l_rim', 'arm_l', 'gd', (-62, 101, 11), (-18, 105, 61), 1.5, rot, pv))
    spikes = [((-48, 120, 40), (-66, 144, 46), 5.5), ((-38, 122, 26), (-50, 138, 18), 4.2)]
    if v != 'A':
        spikes = [((-48, 120, 40), (-72, 152, 48), 6.2), ((-38, 122, 26), (-54, 144, 14), 4.8), ((-52, 116, 52), (-64, 132, 64), 3.8)]
    for j, (a, c, r) in enumerate(spikes):
        a, c = P(*a), P(*c)
        out.append(K.tube('spk_l%d' % j, 'arm_l', 'bk', [a, a + (c - a) * 0.5, c], [r, r * 0.65, 0.0], 5, tip1=True, phase=0.4))
    out.append(K.tube('ua_l', 'arm_l', 'bk', [P(-30, 104, 38), P(-36, 80, 28), P(-41, 56, 16)], [10.5, 10, 9.6], 6, phase=0.3))
    out.append(cbox('elbow_l', 'arm_l', 'bd', (-50, 46, 4), (-31, 62, 25), 2.5))
    a, b = P(-41, 58, 17), P(-42, 8, -28)
    out.append(K.tube('fa_l', 'fore_l', 'bk', [a, a + (b - a) * 0.5, b], [8.2, 7.4, 7.0], 6, phase=0.3))
    out.append(K.tube('shackle', 'fore_l', 'gd', [a + (b - a) * 0.66, a + (b - a) * 0.86], [11.5, 11.5], 8))
    out += link_chain('shch', 'fore_l', (-53, 18, -16), (-64, -40, -4), 9, 6, 'ir')
    out.append(cbox('hand_l', 'hand_l', 'bk', (-56, 0, -50), (-28, 14, -20), 2.5))
    out.append(K.tube('thumb_l', 'hand_l', 'bk', [P(-31, 8, -30), P(-23, 3, -40), P(-21, -1, -48), P(-20.5, -2, -51)], [3.6, 3.0, 2.4, 0.0], 5, tip1=True))
    for i, (x, ln, dip) in enumerate(((-34, 0.95, 4), (-40, 1.08, 5), (-46.5, 1.04, 5), (-52.5, 0.86, 3))):
        z1, z2, z3 = -46, -48 - 12 * ln, -48 - 21 * ln
        out.append(K.tube('cl%d' % i, 'hand_l', 'bk', [P(x, 5, z1), P(x, 5.5, z2), P(x, 1, z3)], [3.0, 2.7, 2.4], 5))
        out.append(K.tube('cl%d_tip' % i, 'hand_l', 'wh', [P(x, 1.2, z3 + 1), P(x, -dip, z3 - 6), P(x, -dip - 2.5, z3 - 9)], [2.1, 1.3, 0.0], 5, tip1=True))
    return out


# ---- 背の門（骨 rift） ----

def rift(k):
    v = k['v']
    out = []
    R, Ri = 76.0, 67.0
    ring = circle(RC, R, 24)
    out.append(K.tube('rring', 'rift', 'bk', ring, 5.6, 6, up=UZ))
    out.append(K.tube('gring', 'rift', 'gd', circle(RC, Ri, 24), 2.4, 4, up=UZ, phase=math.pi / 4))
    disc = [RC + P(66.5 * math.sin(2 * math.pi * i / 24), 66.5 * math.cos(2 * math.pi * i / 24), 0) for i in range(24)]
    out.append(K.loft('sky', 'rift', 'sk', [[p + P(0, 0, -0.6) for p in disc], [p + P(0, 0, 0.6) for p in disc]]))
    LS = 1.0 if v == 'A' else 1.25
    for i in range(16):
        ln, wd = (34 * LS, 16) if i % 2 == 0 else (20 * LS, 11)
        t = 2 * math.pi * (i + 0.5) / 16
        d = P(math.sin(t), math.cos(t), 0)
        tg = P(math.cos(t), -math.sin(t), 0)
        b = RC + d * (R - 2)
        pts = [b, b + d * (ln * 0.3 + 2), b + d * (ln * 0.75 + 2), b + d * (ln + 4)]
        out.append(K.tube('fth%d' % i, 'rift', 'wh', pts, [wd * 0.28, wd * 0.5, wd * 0.42, 0.0], 6, flat=0.18, up=tg, tip1=True))
    if v == 'C':   # 輪のまわりに浮く砕けた黒い石（塔の砕けた欠片）
        for j in range(8):
            t = 2 * math.pi * (j + 0.25) / 8 + 0.2
            d = P(math.sin(t), math.cos(t), 0)
            c = RC + d * (R + 10 + 6 * (j % 3)) + P(0, 0, 6 if j % 2 else -6)
            s = 4.0 + 1.5 * (j % 3)
            out.append(K.blob('frag%d' % j, 'rift', 'bk', c, [s, s * 1.4, s * 0.9], 4, 2, rot=K.rot_m(rz=math.degrees(t) + 20, rx=15 * (j % 2))))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return legs(k) + body(k) + core(k) + head(k) + jaw(k) + sigil(k) + palm(k) + arm_r(k) + arm_l(k) + rift(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 塔の主（ラフ）', 'B': 'B 角・冠・羽・左肩の棘を大きく、根を 1 本・胸当て', 'C': 'C B に門のまわりの砕けた石と浮く柱の頭'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', -35, 12)]
    W, H = 340, 400
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('ABC'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 1.25, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/tower_master_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='tower_master')
        print('parts', len(F), 'tris', tri_count(F))
