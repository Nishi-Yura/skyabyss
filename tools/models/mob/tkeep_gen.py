# -*- coding: utf-8 -*-
"""神殿の守り手 temple_keeper のメッシュの出発点（12/04 夜、docs/STYLE.md。道具は lordmesh.py）。

  python -I tools/models/mob/tkeep_gen.py sil [<出力.png>]        # シルエット 3 案（頭と衣の作りが違う 3 つ）
  python -I tools/models/mob/tkeep_gen.py bb <案> <出力.bbmodel>
モチーフ（TempleKeeper.java）: 珊瑚に呑まれた祭司。長衣の亡骸に珊瑚と貝、三叉の槍。仮面が左右に割れて奥の一つ目が開く。
人の形にしない: 脚はなく、衣は裾から 4 本の触手へ溶ける珊瑚の柱。頭は人の頭でなく、二枚貝の仮面（mask_l/r = 左右の殻）の奥の一つ目。
骨の名前と支点は今の geo と同じ（前 = -Z、右 = -X）。右手 = 三叉の槍、左手 = 珊瑚の指を垂らす。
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
SKEL = json.loads((ROOT / 'tools/sources/temple_keeper_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 28, 0)
PICK_V = 'A'


# 敵の武器（受け口の骨の形）は体と別のメッシュにする（lordmesh install → install_lowpoly.py --split。LowPolyGeoRenderer の OwnWeaponLayer が描く）
SPLIT = ('socket_main',)


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def ring(c, rx, rz, n=12, ph=0.0, wob=0.0, seed=0):
    return [c + P(math.sin(2 * math.pi * i / n + ph) * rx * (1 + wob * math.sin(i * 2.3 + seed)), 0,
                  -math.cos(2 * math.pi * i / n + ph) * rz * (1 + wob * math.sin(i * 2.3 + seed))) for i in range(n)]


def coral(name, bone, root, dirv, L, r, forks=2, seed=0, mat='co'):
    """枝珊瑚: 太い幹が 2〜3 に分かれ、先は丸く（先細り）。"""
    out = []
    d = K._unit(dirv)
    side = K._unit(np.cross(d, P(0.3, 0.2, 1.0)))
    mid = root + d * L * 0.5
    out.append(K.tube(name, bone, mat, [root - d * 1.5, mid, mid + d * L * 0.15], [r, r * 0.8, r * 0.7], 6, phase=seed))
    for j in range(forks):
        a = (j - (forks - 1) / 2) * 0.9 + 0.2 * math.sin(seed + j)
        dd = K._unit(d + side * math.sin(a) * 0.9)
        tip = mid + dd * L * (0.55 + 0.15 * ((j + seed) % 2))
        out.append(K.tube('%s_%d' % (name, j), bone, mat, [mid - d * 0.8, (mid + tip) / 2 + side * 0.3, tip], [r * 0.7, r * 0.55, r * 0.42], 6, phase=seed + j))
    return out


# ---- 衣の柱と触手 ----------------------------------------------------------
def robe(k):
    v = k['v']
    out = []
    b = PIV['body']
    prof = {'A': [(24.0, 7.0, 5.6, 0.0), (19.0, 8.4, 6.8, 0.2), (13.0, 9.6, 8.0, 0.4), (7.0, 10.8, 9.2, 0.4), (3.2, 9.4, 8.2, 0.3)],  # 裾の広がる鐘
            'B': [(24.0, 6.6, 5.6, -0.5), (18.0, 7.0, 6.0, 0.0), (12.0, 7.4, 6.4, 0.8), (6.0, 7.6, 6.6, 1.4), (3.2, 7.0, 6.2, 1.6)],  # 細い柱
            'C': [(24.0, 7.6, 6.0, 0.0), (18.0, 10.0, 8.2, 0.0), (12.0, 12.0, 10.0, 0.0), (6.0, 13.0, 11.0, 0.0), (3.2, 11.0, 9.6, 0.0)]}[v]  # 広い礁の裾
    rings = [ring(P(0, y, cz), rx, rz, 14, wob=0.07, seed=i) for i, (y, rx, rz, cz) in enumerate(prof)]
    out.append(K.loft('robe', 'robe', 'cl', rings))
    # 裾の裂け目の帯（金の縁の名残）と、裾を這う珊瑚の瘤
    y0 = prof[-1][0] + 1.6
    rx0, rz0 = prof[-1][1] + 0.5, prof[-1][2] + 0.5
    pts = [P(math.sin(a) * rx0, y0 + 0.5 * math.sin(a * 3), -math.cos(a) * rz0) for a in np.linspace(0, 2 * math.pi, 17)]
    out.append(K.tube('hem', 'robe', 'au', pts, 0.6, 4, flat=0.6))
    for j, (a, y, r) in enumerate(((0.7, 10.0, 1.8), (2.4, 7.0, 2.2), (3.6, 13.0, 1.5), (5.0, 8.5, 2.0), (5.8, 15.0, 1.3))):
        rr = [x for x in prof if x[0] <= y + 3][0]
        c = P(math.sin(a) * rr[1] * 0.98, y, -math.cos(a) * rr[2] * 0.98)
        out.append(K.blob('knob%d' % j, 'robe', 'co', c, [r, r * 1.1, r], 6, 3))
    if v == 'A':  # 裾の縁の短い触手の房 10 本（磯巾着の口の縁）
        for j in range(10):
            a = 2 * math.pi * (j + 0.5) / 10
            o = P(math.sin(a), 0, -math.cos(a))
            q = P(0, 4.2, 0.3) + P(o[0] * prof[-1][1], 0, o[2] * prof[-1][2]) * 0.95
            ln = 3.2 + (j * 7 % 3) * 0.9
            out.append(K.tube('fringe%d' % j, 'robe', 'sk2', [q + P(0, 1.2, 0) - o * 1.2, q + o * ln * 0.6 + P(0, -1.0, 0), q + o * ln + P(0, 0.4, 0)], [1.1, 0.8, 0.0], 5, tip1=True))
    # 触手 4 本: 裾の下から外へ這い、先は上へ巻く
    for i in range(4):
        t = PIV['tent%d' % i]
        o = K._unit(P(t[0], 0, t[2]))
        side = K._unit(np.cross(o, P(0, 1, 0)))
        s = 1 if i % 2 == 0 else -1
        pts = [t + P(0, 3.0, 0) - o * 3.0, t, t + o * 5.0 + P(0, -2.2, 0), t + o * 10.0 + side * s * 2.0 + P(0, -2.6, 0),
               t + o * 13.4 + side * s * 4.4 + P(0, -1.0, 0), t + o * 13.0 + side * s * 6.6 + P(0, 1.6, 0), t + o * 10.8 + side * s * 6.4 + P(0, 2.8, 0)]
        out.append(K.tube('tent%d_t' % i, 'tent%d' % i, 'sk2', pts, [2.6, 2.6, 2.2, 1.7, 1.2, 0.8, 0.0], 6, flat=0.8, tip1=True))
    return out


# ---- 胴 ------------------------------------------------------------------
def torso(k):
    v = k['v']
    out = []
    t = PIV['torso']
    lean = {'A': 0.0, 'B': -2.0, 'C': 0.0}[v]
    prof = ((23.0, 5.6, 4.6, 0.0), (29.0, 6.0, 4.8, 0.2), (35.0, 8.6, 6.0, 0.6), (40.0, 11.0, 7.4, 1.0), (43.0, 10.0, 6.8, 1.2), (44.5, 6.0, 4.6, 1.0)) if v == 'A' else         ((23.0, 6.8, 5.4, 0.0), (29.0, 7.6, 5.8, 0.2), (35.0, 9.0, 6.4, 0.6), (39.5, 8.6, 6.2, 0.8), (42.0, 5.0, 4.4, 0.6))
    rings = [ring(P(0, y, cz + lean * (y - 24) / 16), rx, rz, 12, wob=0.05, seed=i) for i, (y, rx, rz, cz) in enumerate(prof)]
    if v == 'A':  # 胴は人の胸でなく、巻貝の螺塔のような象牙の殻の段（肩を作らない）
        prof = ((23.0, 6.4, 5.2, 0.0), (26.5, 8.2, 6.4, 0.2), (28.5, 6.2, 5.0, 0.3), (32.5, 8.4, 6.4, 0.6), (34.5, 6.4, 5.2, 0.7),
                (38.5, 8.6, 6.4, 1.0), (40.5, 6.6, 5.2, 1.1), (43.5, 7.6, 5.6, 1.2), (45.0, 4.6, 3.8, 1.0))
        rings = [ring(P(0, y, cz), rx, rz, 12, wob=0.06, seed=i) for i, (y, rx, rz, cz) in enumerate(prof)]
        out.append(K.loft('chest', 'torso', 'sh', rings))
        for j, (y, a, ln) in enumerate(((27.0, 0.5, 2.6), (27.0, 2.6, 2.2), (33.0, -0.9, 2.8), (33.0, 3.6, 2.4), (39.0, 0.2, 2.6), (39.0, -2.4, 2.2))):
            o = P(math.sin(a), 0, -math.cos(a))
            q = P(0, y, 0.6) + o * 7.6
            out.append(K.tube('whorl%d' % j, 'torso', 'sh', [q - o * 1.4, q + o * ln + P(0, 1.2, 0)], [1.0, 0.0], 5, tip1=True))
    else:
        out.append(K.loft('chest', 'torso', 'cl', rings))
    # 胸に垂れる祭司の帯（金の縁）と、胸に食い込む貝
    if v != 'A':
      out.append(K.tube('stole', 'torso', 'au', [P(-4.6, 41.0, -4.0 + lean), P(-3.0, 33.0, -6.6 + lean * 0.6), P(-1.6, 25.0, -6.0 + lean * 0.2), P(-1.4, 17.0, -7.6)], [1.4, 1.3, 1.2, 1.0], 5, flat=0.35, up=(0, 0, 1)))
      out.append(K.tube('stole2', 'torso', 'au', [P(4.6, 41.0, -4.0 + lean), P(3.4, 33.0, -6.6 + lean * 0.6), P(2.4, 27.0, -6.2 + lean * 0.3)], [1.4, 1.3, 1.1], 5, flat=0.35, up=(0, 0, 1)))
      out.append(K.blob('shellc', 'torso', 'sh', P(2.6, 31.0, -6.6 + lean * 0.5), [2.4, 2.2, 1.0], 8, 3, rot=K.rot_m(0, 0, 20)))
    if v == 'A':  # 背の壁龕: 頭の後ろを囲む大きな帆立の殻（神殿の龕。凹みが前を向き、放射の肋が波打つ）
        out.append(niche('niche', 'torso', P(0, 41.0, 6.6), 15.0))
        out.append(K.blob('nichebase', 'torso', 'sh', P(0, 40.6, 6.4), [4.0, 2.4, 2.4], 8, 3))
    # 肩から生える珊瑚の枝（左右で数と長さが違う）
    out += coral('corL', 'torso', P(7.0, 40.0, 1.6), P(0.6, 1.0, 0.4), 9.0, 1.4, 3, seed=1)
    out += coral('corR', 'torso', P(-6.6, 40.6, 2.4), P(-0.3, 1.0, 0.6), 6.0, 1.1, 2, seed=2)
    out += coral('corB', 'torso', P(1.0, 36.0, 5.6), P(0.1, 0.8, 1.0), 7.0, 1.2, 2, seed=3)
    return out


def niche(name, bone, c, R, ribs=9):
    """帆立の殻の壁龕: c は蝶番（下の中心）、扇は上へ開き、凹みが前（-Z）を向く。厚み 1.2。"""
    angs = np.linspace(-1.75, 1.75, ribs * 2 + 1)
    front, back = [], []
    for rr in (0.1, 0.45, 0.78, 1.0):
        fr, bk = [], []
        for i, a in enumerate(angs):
            wav = (0.6 if i % 2 == 0 else -0.6) * rr
            q = c + P(math.sin(a) * R * rr, math.cos(a) * R * rr * 0.95, (1.0 - rr * rr) * 3.8 + wav)
            fr.append(q)
            bk.append(q + P(0, 0, 1.3))
        front.append(fr)
        back.append(bk)
    rows = front + back[::-1]
    return K.loft(name, bone, 'sh', [list(col) for col in zip(*rows)])


# ---- 頭（二枚貝の仮面と一つ目） -----------------------------------------------
def scallop(name, bone, hinge_x, side, c, R, ribs=7, mat='sh'):
    """帆立の殻の半分: 正中の縦の線（蝶番の側）から外へ開く扇。放射の肋が波打つ。"""
    pts_rings = []
    angs = np.linspace(-1.35, 1.35, ribs * 2 + 1)
    for rr in (0.15, 0.55, 1.0):
        row = []
        for a in angs:
            rad = R * rr
            x = math.cos(a) * rad * 0.5
            y = math.sin(a) * rad
            wav = 0.35 * R * 0.12 * (1 if int((a + 1.35) / (2.7 / (ribs * 2))) % 2 == 0 else -1) * rr
            row.append(c + P(side * (x + 0.2), y, -0.8 * (1 - rr) * R * 0.35 - wav))
        pts_rings.append(row)
    # 厚み: 裏の面を少し後ろへ
    back = [[q + P(0, 0, 0.9) for q in row] for row in pts_rings[::-1]]
    rings = [list(col) for col in zip(*(pts_rings + back))]
    return K.loft(name, bone, mat, rings)


def head(k):
    v = k['v']
    out = []
    h = PIV['head']
    ml, mr = PIV['mask_l'], PIV['mask_r']
    if v == 'A':  # 珊瑚に覆われた丸い頭殻の前に帆立の仮面 2 枚。奥に一つ目
        out.append(K.blob('dome', 'head', 'sh', h + P(0, 3.2, 1.2), [5.0, 4.6, 5.2], 10, 5))
        out.append(K.blob('socket', 'head', 'fl', h + P(0, 5.0, -4.0), [3.6, 4.4, 1.8], 8, 4))  # 殻の奥の桃色の外套膜
        out.append(K.blob('eye', 'head', 'gl', h + P(0, 5.0, -5.0), [1.2, 3.0, 0.9], 8, 4))  # 縦に長い一つの光
        for s, nm, piv in ((1, 'mask_l', ml), (-1, 'mask_r', mr)):
            out.append(scallop(nm + '_s', nm, piv[0], s, piv + P(-s * 1.4, -0.6, -1.2), 6.2))
            out.append(K.blob(nm + '_hg', nm, 'au', piv + P(-s * 1.0, -6.2, -1.0), [1.2, 1.0, 1.0], 6, 3))
        # 頭殻に付く珊瑚の冠（後ろへ低く広がる）と藤壺
        out += coral('crown0', 'head', h + P(-2.6, 9.2, 2.0), P(-0.5, 1.0, 0.7), 6.6, 1.1, 3, seed=4)
        out += coral('crown1', 'head', h + P(3.0, 9.0, 2.8), P(0.6, 0.8, 0.9), 5.0, 0.9, 2, seed=5)
        for j, (o, r) in enumerate((((4.6, 3.0, 2.4), 1.0), ((-4.8, 4.4, 1.2), 0.8), ((1.6, 9.8, -0.6), 0.7))):
            out.append(K.tube('barn%d' % j, 'head', 'sh', [h + P(*o) - P(0, 0.6, 0), h + P(*o) + P(0, 0.8, 0)], [r, r * 0.6], 6))
    elif v == 'B':  # 法螺貝の頭: 前へ尖る巻貝。仮面は殻の口の唇 2 枚
        pts = [h + P(0, 6.0, 5.0), h + P(0, 6.4, 1.0), h + P(0, 5.6, -3.0), h + P(0, 4.6, -7.0), h + P(0, 3.6, -11.0)]
        out.append(K.tube('conch', 'head', 'sh', pts, [5.6, 6.2, 5.2, 3.0, 0.0], 9, tip1=True))
        for j, t in enumerate((0.2, 0.45, 0.7)):
            q = pts[0] + (pts[-1] - pts[0]) * t
            out.append(K.tube('knob%d' % j, 'head', 'sh', [q + P(0, 4.0 - 1.6 * t, 0), q + P(0, 6.4 - 2.4 * t, 0)], [1.0, 0.0], 5, tip1=True))
        out.append(K.blob('eye', 'head', 'gl', h + P(0, 3.0, -4.2), [1.4, 1.6, 0.8], 8, 4))
        for s, nm, piv in ((1, 'mask_l', ml), (-1, 'mask_r', mr)):
            out.append(K.blob(nm + '_s', nm, 'sh', piv + P(-s * 0.6, -3.0, -1.4), [3.0, 4.2, 1.2], 8, 4))
    else:  # C 頭巾の頭と珊瑚の樹の冠（角のように大きく枝分かれ）
        out.append(K.blob('hood', 'head', 'cl', h + P(0, 4.6, 0.8), [6.0, 6.4, 6.6], 10, 5))
        out.append(K.blob('eye', 'head', 'gl', h + P(0, 5.0, -4.6), [1.4, 1.8, 0.8], 8, 4))
        for s, nm, piv in ((1, 'mask_l', ml), (-1, 'mask_r', mr)):
            out.append(K.blob(nm + '_s', nm, 'bn', piv + P(-s * 1.6, -1.0, -1.4), [2.2, 4.2, 1.0], 8, 4))
        out += coral('antl0', 'head', h + P(-3.0, 9.0, 1.0), P(-0.8, 1.0, 0.2), 13.0, 1.5, 3, seed=6)
        out += coral('antl1', 'head', h + P(3.0, 9.0, 1.0), P(0.8, 1.0, 0.3), 11.0, 1.4, 3, seed=7)
    return out


# ---- 腕と槍 ---------------------------------------------------------------
def arms(k):
    out = []
    for s, side in ((-1, 'r'), (1, 'l')):
        a, f = PIV['arm_' + side], PIV['fore_' + side]
        sh = a + P(-s * 3.4, 0.6, 0.4)
        out.append(K.tube('sleeve_' + side, 'arm_' + side, 'sk2', [sh, a, (a + f) / 2 + P(s * 0.8, 0, 0), f + P(0, -0.6, 0)], [3.0, 2.6, 2.0, 1.9], 8, flat=0.9))  # 袖でなく細い触腕
        w = f + P(s * 0.6, -14.0, -2.4)  # 前腕は細く長い（手は裾の下まで垂れる）
        out.append(K.tube('fore_' + side + '_t', 'fore_' + side, 'sk2', [f + P(0, 2.0, 0.4), f, (f + w) / 2 + P(s * 0.5, 0, 0), w], [2.2, 1.9, 1.6, 1.2], 7))
        # 袖口の垂れ（袖の布が前腕の上に垂れる）
        out.append(K.blob('elb_' + side, 'fore_' + side, 'sh', f + P(s * 0.6, 0.6, 0.6), [2.2, 2.0, 2.2], 6, 3))  # 肘に付く貝
        if False: out.append(K.tube('cuff_' + side, 'fore_' + side, 'cl', [f + P(0, 2.4, 0.6), f + P(s * 0.4, -3.0, 0.8), f + P(s * 0.6, -6.6, 1.8)], [3.4, 3.0, 1.0], 7, flat=0.8))
        # 指: 長い 3 本（珊瑚の枝のように先が分かれる）
        for j, a_ in enumerate((-0.5, 0.0, 0.5)):
            c0 = w + P(0, -0.6, 0)
            d = K._unit(P(math.sin(a_) * 0.7, -1.0, -0.3))
            out.append(K.tube('fing_%s%d' % (side, j), 'fore_' + side, 'sk2', [c0, c0 + d * 2.8, c0 + d * 4.8 + P(0, 0, -1.0 if side == 'r' else 0.6)], [0.7, 0.55, 0.0], 5, tip1=True))
    # 三叉の槍（右手）: 柄は骨、穂は金の三叉、穂元に貝
    f = PIV['fore_r']
    g = f + P(-0.6, -15.0, -3.4)
    shaft = [g + P(0, -14.0, 1.6), g, g + P(0, 16.0, -1.8), g + P(0, 24.0, -2.6)]
    out.append(K.tube('shaft', 'socket_main', 'bn', shaft, [0.8, 0.8, 0.75, 0.7], 6))
    hd = shaft[-1]
    out.append(K.blob('ferrule', 'socket_main', 'sh', hd + P(0, 0.4, 0), [1.6, 1.4, 1.6], 8, 3))
    out.append(K.tube('prong1', 'socket_main', 'au', [hd + P(0, 0.6, 0), hd + P(0, 8.6, -0.6)], [0.8, 0.0], 5, tip1=True))
    for s in (-1, 1):
        out.append(K.tube('prong%d' % (2 if s > 0 else 0), 'socket_main', 'au', [hd + P(0, 0.8, 0), hd + P(s * 3.0, 2.6, -0.2), hd + P(s * 3.2, 6.8, -0.4)], [0.7, 0.6, 0.0], 5, tip1=True))
    out.append(K.tube('crossbar', 'socket_main', 'au', [hd + P(-3.2, 1.6, -0.1), hd + P(3.2, 1.6, -0.1)], 0.6, 5))
    return out


def build(v=None):
    v = v or PICK_V
    k = dict(v=v)
    return robe(k) + torso(k) + head(k) + arms(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 帆立の仮面と珊瑚の柱（裾の広がる珊瑚の柱、頭は帆立 2 枚の奥に一つ目）',
         'B': 'B 法螺貝の頭（細い柱が前へ傾き、頭は前へ尖る巻貝）',
         'C': 'C 珊瑚の樹の冠（広い礁の裾、頭巾の頭に角のような大きな珊瑚）'}


def sil_sheet(out):
    views = [('前', 0, 0), ('横', 90, 0), ('後ろ斜め', 150, 20)]
    W, H = 380, 340
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    res = []
    for r, v in enumerate('ABC'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            im = K.render(F, yaw, pit, (W, H), 4.6, VIEW_C, flat=(200, 190, 180))
            pl = K.render([], yaw, pit, (W, H), 4.6, VIEW_C, bg=(0, 0, 0, 0), extra=[(p, (90, 130, 200)) for p in K.player_box(-24, -6)])
            im.alpha_composite(pl)
            sheet.paste(im, (i * W, y + 30))
        res.append((v, tri_count(F)))
    sheet.save(out)
    print(out, res)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/temple_keeper_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='temple_keeper_' + sys.argv[2])
        print('parts', len(F), 'tris', tri_count(F))
