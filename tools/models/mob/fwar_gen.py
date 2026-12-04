# -*- coding: utf-8 -*-
"""砦の将 fort_warlord のメッシュの出発点（12/04 夜、docs/STYLE.md。道具は lordmesh.py）。

  python -I tools/models/mob/fwar_gen.py sil [<出力.png>]        # シルエット 3 案（胴と頭の作りが違う 3 つ）
  python -I tools/models/mob/fwar_gen.py bb <案> <出力.bbmodel>
モチーフ（FortWarlord.java）: 骨鎧の野盗王。岩鯨の骨を打ち付けた鎧と大鉈、角笛、赤い布。
人の形にしない: 鎧の中に人はいない。骨の鎧そのものが前屈みの獣のように歩く。頭は鯨の頭骨（前に顔を描かない）。
炉の巨人（丸い炉の胴）・骨の王（背骨の蛇）・肋の主（肋の籠）と似せない: 肋を使わず、肩甲骨の板・頭骨・顎骨で組む。
骨の名前と支点は今の geo と同じ（前 = -Z、右 = -X）。右の前腕 = 大鉈、左の前腕 = 角笛を提げた骨の爪。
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
SKEL = json.loads((ROOT / 'tools/sources/fort_warlord_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 30, 0)
PICK_V = 'A'  # 鯨の頭骨の兜（B は直立で人の鎧に見える、C は胴の弓が肋の主と近い）


# 敵の武器（受け口の骨の形）は体と別のメッシュにする（lordmesh install → install_lowpoly.py --split。LowPolyGeoRenderer の OwnWeaponLayer が描く）
SPLIT = ('socket_main', 'socket_off')


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def ring(c, rx, rz, n=12, ph=0.0):
    return [c + P(math.sin(2 * math.pi * i / n + ph) * rx, 0, -math.cos(2 * math.pi * i / n + ph) * rz) for i in range(n)]


def strap(name, bone, c, rx, rz, tilt=(0, 0, 0), th=0.7):
    """革の帯（閉じた輪の管）。"""
    R = K.rot_m(*tilt)
    pts = [c + R @ P(math.sin(a) * rx, 0, -math.cos(a) * rz) for a in np.linspace(0, 2 * math.pi, 15)]
    return K.tube(name, bone, 'lt', pts, th, 4, flat=0.55)


# ---- 胴 ------------------------------------------------------------------
def torso(k):
    v = k['v']
    out = []
    b, t = PIV['body'], PIV['torso']
    # 腰: 暗い皮の芯（脚の根を埋める）
    out.append(K.blob('waist', 'body', 'hd', b + P(0, 1.5, 0.5), [9.0, 5.0, 7.0], 10, 4))
    out.append(strap('belt', 'body', b + P(0, 2.5, 0.2), 9.4, 7.4, th=1.1))
    for j, (x, z, ln) in enumerate(((-5.0, -6.4, 11.0), (-1.6, -7.2, 13.0), (2.0, -7.0, 12.0), (5.4, -6.2, 10.0), (-4.0, 6.6, 12.0), (0.4, 7.4, 14.0), (4.6, 6.8, 11.5))):  # 腰の皮の垂れ（前 4・後ろ 3、破れて長さが違う）
        q = b + P(x, 2.0, z)
        out.append(K.tube('flap%d' % j, 'body', 'hd', [q, q + P(x * 0.06, -ln * 0.55, z * 0.08), q + P(x * 0.1, -ln, z * 0.12)], [2.4, 2.1, 0.6], 4, flat=0.4, up=(0, 0, 1)))
    if v == 'A':  # 前屈みの塊: 背の瘤が前へ倒れ、頭は肩の間の前の低い所
        rings = []
        for y, rx, rz, cz in ((29.0, 8.6, 6.6, 1.0), (34.0, 12.6, 9.4, 1.6), (40.0, 15.8, 11.6, 3.0), (46.0, 17.0, 12.6, 5.2), (52.0, 15.2, 11.6, 8.0), (57.5, 10.4, 8.6, 10.6), (60.5, 4.6, 4.4, 12.0)):  # 瘤は後ろ上へ高く、頭はその前の低い所に下がる
            rings.append(ring(t + P(0, y - t[1], cz), rx, rz, 12))
        out.append(K.loft('trunk', 'torso', 'hd', rings))
        # 背の大きな板: 鯨の肩甲骨 2 枚（右が大きい）と背の中央の板
        out.append(K.blob('scapr', 'torso', 'bn', t + P(-9.6, 25.0, 8.6), [10.4, 2.6, 12.4], 10, 4, rot=K.rot_m(-30, -12, 30)))
        out.append(K.blob('scapl', 'torso', 'bn', t + P(9.2, 23.5, 9.0), [8.2, 2.2, 10.0], 10, 4, rot=K.rot_m(-26, 14, -28)))
        out.append(K.blob('dors', 'torso', 'bn', t + P(0, 29.0, 13.0), [5.6, 2.4, 7.6], 8, 4, rot=K.rot_m(-40, 0, 0)))
        # 胸の板（前を守る骨の板 2 段）
        out.append(K.blob('chest', 'torso', 'bn', t + P(0, 11.0, -9.4), [9.4, 6.0, 2.4], 10, 4, rot=K.rot_m(-14, 0, 0)))
        out.append(K.blob('belly', 'torso', 'bn', t + P(0, 4.0, -7.6), [7.2, 3.6, 2.0], 8, 4, rot=K.rot_m(8, 0, 0)))
        out.append(strap('cross', 'torso', t + P(0, 12.0, -0.5), 13.0, 10.4, tilt=(0, 0, 32), th=0.9))
        # 背の瘤の稜に骨の杭の柵（砦の柵）: 尖った杭 7 本が後ろ上へ、縄で縛る
        tops = []
        for j, (x, L) in enumerate(((-11.0, 10.0), (-7.4, 15.0), (-3.6, 19.0), (0.2, 21.0), (3.8, 17.5), (7.6, 13.5), (11.0, 9.0))):
            ang = x / 12.0
            r0 = t + P(x, 27.5 - abs(x) * 0.5, 10.5 + abs(x) * 0.1)
            dv = K._unit(P(ang * 0.6, 1.0, 0.7))
            out.append(K.tube('stake%d' % j, 'torso', 'bn', [r0 - dv * 3.0, r0 + dv * L * 0.75, r0 + dv * L], [1.7, 1.45, 0.0], 6, tip1=True, phase=j * 0.4))
            tops.append(r0 + dv * 3.6)
        out.append(K.tube('lash', 'torso', 'lt', tops, 0.55, 4))
    elif v == 'B':  # 直立の柱の胴、背から背骨の旗竿が高く立つ
        rings = []
        for y, rx, rz, cz in ((29.0, 8.0, 6.4, 0.5), (36.0, 10.4, 7.6, 0.5), (43.0, 12.4, 8.4, 0.5), (48.0, 11.4, 8.0, 0.5), (51.0, 7.0, 5.6, 0.5)):
            rings.append(ring(t + P(0, y - t[1], cz), rx, rz, 12))
        out.append(K.loft('trunk', 'torso', 'hd', rings))
        for j, y in enumerate((33.0, 38.5, 44.0)):
            out.append(K.blob('band%d' % j, 'torso', 'bn', P(0, y, 0.5), [11.0 + j * 0.8, 2.2, 8.4], 12, 3))
        out.append(K.blob('scapr', 'torso', 'bn', t + P(-10.0, 19.5, 0.5), [6.0, 3.0, 7.0], 10, 4, rot=K.rot_m(0, 0, 22)))
        out.append(K.blob('scapl', 'torso', 'bn', t + P(10.0, 19.5, 0.5), [6.0, 3.0, 7.0], 10, 4, rot=K.rot_m(0, 0, -22)))
    else:  # C 顎骨の門: 腰から立つ 2 本の顎骨が頭の上で合わさる弓。間は暗い皮と光る芯
        for s in (-1, 1):
            pts = [P(s * 8.0, 27.0, 0.5), P(s * 13.0, 37.0, 0.0), P(s * 13.6, 46.0, -0.5), P(s * 9.0, 53.0, 0.0), P(s * 1.5, 56.5, 0.5)]
            out.append(K.tube('jawb%d' % (s > 0), 'torso', 'bn', pts, [3.2, 3.6, 3.4, 2.8, 2.2], 7, flat=0.6, up=(0, 0, 1)))
        rings = [ring(t + P(0, y - t[1], 0.8), rx, rz, 10) for y, rx, rz in ((29.0, 8.0, 6.0), (38.0, 11.0, 6.6), (47.0, 10.4, 6.2), (53.0, 5.0, 4.0))]
        out.append(K.loft('trunk', 'torso', 'hd', rings))
        out.append(K.blob('core', 'torso', 'gl', t + P(0, 12.0, -5.8), [2.6, 3.4, 1.4], 8, 4))
    return out


# ---- 頭 ------------------------------------------------------------------
def head(k):
    v = k['v']
    out = []
    h, hj = PIV['head'], PIV['helm_jaw']
    if v in ('A', 'C'):
        # 鯨の頭骨: 平たく長い吻が前へ。前に眼を描かない（眼窩は横で深く暗い、奥に白い光の点ひとつ）
        base = h + (P(0, -4.0, -9.0) if v == 'A' else P(0, 13.0, -1.0))
        sk = [base + P(0, 1.6, 5.0), base + P(0, 1.6, 1.0), base + P(0.6, -0.4, -4.2), base + P(1.8, -3.4, -9.2), base + P(3.2, -7.0, -12.4)]  # 吻は前下へ俯く（正面からは頭頂が見え、顔に読めない）
        out.append(K.tube('skull', 'head', 'bn', sk, [6.0, 6.6, 5.4, 3.6, 1.6], 10, flat=0.62))
        # 後頭の盛り上がり（頭骨の頂）と吻の溝
        out.append(K.blob('occ', 'head', 'bn', base + P(0, 3.2, 3.6), [5.4, 3.2, 3.8], 10, 4))
        if v == 'A':  # 後頭の盾: 頭骨の頂から後ろ上へ反る板（冠の支点まで届く）
            out.append(K.blob('shield', 'head', 'bn', (base + P(0, 3.6, 3.6) + hj) / 2 + P(0, 0.6, 0), [5.6, 2.4, 6.4], 10, 4, rot=K.rot_m(-38, 0, 0)))
        for s in (-1, 1):
            # 眼窩（横）: 暗い穴と奥の光
            e = base + P(s * 6.0, 0.2, 1.6)  # 眼窩は横の後ろ寄り（正面から見えない）
            out.append(K.blob('orb%d' % (s > 0), 'head', 'sk', e, [1.2, 1.6, 2.2], 8, 4))
            if s < 0:
                out.append(K.blob('eyeglow', 'head', 'gl', e + P(s * 0.5, 0.0, -0.2), [0.7, 0.7, 0.7], 6, 3))
            # 吻の縁の小さな歯（上顎の歯の名残、下へ）
            for j, z in enumerate((-6.0, -8.8, -11.2)):
                q = base + P(s * (3.2 - j * 0.6), -3.2 - 1.3 * j, z + 0.6)
                out.append(K.tube('tooth%d%d' % (s > 0, j), 'head', 'bn', [q + P(0, 1.2, 0), q - P(0, 1.8 - 0.3 * j, 0)], [0.6, 0.0], 4, tip1=True))
        # 噴気孔の割れ目（頭頂、光る）
        out.append(K.tube('blow', 'head', 'gl', [base + P(-1.2, 4.9, 1.4), base + P(0.4, 5.2, 3.0), base + P(1.2, 4.8, 4.6)], [0.45, 0.5, 0.4], 4, flat=0.5))
        # 兜の庇（helm_jaw）: 頭骨の頂にかぶせた鉄の冠。叫ぶと持ち上がる。角 2 本は不揃い
        cr = hj + (P(0, -2.2, -2.8) if v == 'A' else P(0, 12.4, -1.0) - (h - hj) * 0.0)
        out.append(K.blob('crown', 'helm_jaw', 'ir', cr, [5.6, 1.6, 5.0], 10, 3))
        out.append(K.tube('hornr', 'helm_jaw', 'bn', [cr + P(-3.0, 0.6, 1.0), cr + P(-6.0, 4.0, 3.4), cr + P(-7.2, 9.0, 7.6)], [1.6, 1.1, 0.0], 6, tip1=True))
        out.append(K.tube('hornl', 'helm_jaw', 'bn', [cr + P(3.0, 0.6, 1.0), cr + P(5.0, 2.6, 3.8), cr + P(5.4, 4.6, 7.0)], [1.4, 0.9, 0.0], 6, tip1=True))
        for j in range(5):
            a = -1.0 + j * 0.5
            out.append(K.tube('spk%d' % j, 'helm_jaw', 'ir', [cr + P(math.sin(a) * 4.6, 0.6, -math.cos(a) * 3.8), cr + P(math.sin(a) * 5.2, 3.0 - abs(j - 2) * 0.6, -math.cos(a) * 4.4)], [0.8, 0.0], 4, tip1=True))
    else:  # B 小さな角の頭骨、首の上に高く
        base = h + P(0, 6.0, -2.0)
        out.append(K.blob('skull', 'head', 'bn', base, [4.6, 4.2, 5.4], 10, 5))
        out.append(K.tube('snout', 'head', 'bn', [base + P(0, -0.6, -3.0), base + P(0, -1.4, -8.0)], [3.0, 1.6], 8, flat=0.6))
        out.append(K.blob('orb0', 'head', 'sk', base + P(-3.6, 0.6, -2.0), [1.0, 1.3, 1.6], 6, 3))
        out.append(K.blob('eyeglow', 'head', 'gl', base + P(-4.0, 0.6, -2.2), [0.6, 0.6, 0.6], 6, 3))
        cr = hj + P(0, 2.0, -2.0)
        out.append(K.blob('crown', 'helm_jaw', 'ir', cr, [4.6, 1.4, 4.8], 10, 3))
        for s in (-1, 1):
            out.append(K.tube('horn%d' % (s > 0), 'helm_jaw', 'bn', [cr + P(s * 3.0, 0.4, 0.6), cr + P(s * 8.0, 3.0, 2.0), cr + P(s * 10.0, 8.0, 0.0)], [1.4, 1.0, 0.0], 6, tip1=True))
    return out


# ---- 背（cape） ------------------------------------------------------------
def cape(k):
    v = k['v']
    c = PIV['cape']
    out = []
    if v == 'B':  # 背骨の旗竿: 背から高く立つ鯨の背骨、赤い旗 2 枚
        pts = [c + P(0, -6.0, -2.0), c + P(0, 6.0, 1.0), c + P(0, 20.0, 2.0), c + P(0, 34.0, 1.0)]
        out.append(K.tube('pole', 'cape', 'bn', pts, [2.0, 1.8, 1.5, 1.2], 6))
        for j, y in enumerate(np.linspace(10.0, 32.0, 6)):
            out.append(K.blob('vert%d' % j, 'cape', 'bn', c + P(0, y, 1.6 - 0.05 * y), [2.8 - 0.2 * j, 0.9, 2.6 - 0.2 * j], 8, 3))
        for j, (y, L) in enumerate(((30.0, 16.0), (20.0, 11.0))):
            q = c + P(0, y, 1.0)
            out.append(K.tube('flag%d' % j, 'cape', 'rd', [q, q + P(L * 0.5, -1.5, 3.0), q + P(L, -3.5, 2.0)], [3.2, 2.8, 1.6], 4, flat=0.12, up=(0, 0, 1)))
        return out
    # A・C: 背の板から垂れる赤い布の裂け 4 本（長さ不揃い、先は切れて細る）
    for j, (x, L, sw) in enumerate(((-6.0, 20.0, 1.0), (-1.6, 26.0, -0.6), (2.8, 17.0, 0.8), (6.6, 22.0, -1.0))):
        top = c + P(x, 6.0 if v == 'A' else 8.0, 0.6)
        pts = [top + P(0, 1.0, -2.0), top + P(sw * 0.6, -L * 0.35, 2.4), top + P(sw * 1.6, -L * 0.7, 3.4), top + P(sw * 2.2, -L, 3.0)]
        out.append(K.tube('rag%d' % j, 'cape', 'rd', pts, [2.6, 2.4, 1.9, 0.8], 4, flat=0.16, up=(1, 0, 0)))  # 平らな面を後ろへ向ける
    if v == 'A':  # 背に立てた野盗の旗: 竿と横木、赤い布は裂けて垂れる（竿の根は背の中）
        out = out[1:3]  # 布の裂けは 2 本だけ残す
        base = c + P(-3.0, 2.0, 1.0)
        top = c + P(-4.0, 34.0, 6.0)
        out.append(K.tube('pole', 'cape', 'lt', [base, (base + top) / 2, top], [1.0, 0.9, 0.8], 6))
        out.append(K.tube('bar', 'cape', 'lt', [top + P(-1.0, -1.0, 0), top + P(11.0, -1.6, 1.4)], 0.6, 5))
        out.append(K.tube('flagtip', 'cape', 'bn', [top - P(0, 0.4, 0), top + P(-0.4, 4.0, 0.4)], [0.9, 0.0], 5, tip1=True))
        rows = []
        for y, sw in ((-1.6, 0.0), (-6.0, 0.8), (-10.5, 1.4), (-14.0, 0.6)):
            rows.append([top + P(x, y - x * 0.05 + (0.0 if x < 5 else -1.4 * (y < -9)), 1.6 + sw * math.sin(x * 0.6)) for x in np.linspace(0.0, 10.0, 5)])
        out.append(K.loft('flag', 'cape', 'rd', [[rows[i][j] for i in range(4)] + [rows[i][j] + P(0, 0, 0.5) for i in range(3, -1, -1)] for j in range(5)]))
    return out


# ---- 腕 ------------------------------------------------------------------
def arms(k):
    v = k['v']
    out = []
    t = PIV['torso']
    for s, side in ((-1, 'r'), (1, 'l')):
        a, f = PIV['arm_' + side], PIV['fore_' + side]
        sh = a + P(-s * 3.0, 0.5, 0.4)  # 肩の根は胴の中へ
        out.append(K.tube('upper_' + side, 'arm_' + side, 'hd', [sh, a, (a + f) / 2 + P(s * 1.4, 0, 0), f + P(0, -1.0, 0)], [4.0, 4.0, 3.6, 3.0], 8, flat=0.85))
        # 肩の骨の板（右は大きく重ねて 2 枚、左は 1 枚）
        if side == 'r':
            out.append(K.blob('paul_r', 'arm_r', 'bn', a + P(-2.2, 2.4, 0.4), [6.4, 2.4, 6.6], 10, 4, rot=K.rot_m(0, 0, 26)))
            out.append(K.blob('paul_r2', 'arm_r', 'bn', a + P(-4.4, -1.6, 0.2), [4.6, 1.8, 5.2], 8, 4, rot=K.rot_m(0, 0, 48)))
        else:
            out.append(K.blob('paul_l', 'arm_l', 'bn', a + P(2.0, 2.0, 0.6), [5.2, 2.0, 5.6], 10, 4, rot=K.rot_m(0, 0, -22)))
        out.append(strap('armstrap_' + side, 'arm_' + side, (a + f) / 2 + P(s * 1.2, -1.0, 0), 3.9, 3.9, th=0.6))
        # 前腕
        w = f + P(s * 1.0, -15.0, -2.4)  # 手首（腕は地に届くほど長い: 拳で歩く獣）
        out.append(K.tube('fore_' + side + '_t', 'fore_' + side, 'hd', [f + P(0, 2.4, 0), f, (f + w) / 2 + P(s * 0.8, 0, -0.4), w], [3.8, 3.8, 3.4, 2.8], 8, flat=0.85))
        out.append(K.blob('vamb_' + side, 'fore_' + side, 'bn', (f + w) / 2 + P(s * 2.2, 0, -0.8), [2.6, 7.6, 3.6], 8, 4, rot=K.rot_m(0, 0, s * 6)))
        out.append(K.blob('fist_' + side, 'fore_' + side, 'hd', w + P(0, -2.4, -0.8), [3.8, 3.4, 4.0], 8, 4))
        if side == 'r':  # 大鉈: 鯨の顎骨の刃。柄は拳を貫き、刃は前へ反って下へ長い
            g = w + P(0, -2.0, -0.6)
            out.append(K.tube('haft', 'socket_main', 'lt', [g + P(0, 5.0, 2.0), g + P(0, -5.0, -1.4)], [1.2, 1.2], 6))
            bl = [g + P(0, -0.6, -3.0), g + P(0, -1.6, -8.6), g + P(-0.4, -1.2, -15.0), g + P(-0.8, 0.8, -21.5), g + P(-1.0, 3.6, -26.0)]  # 前へ低く突き出し、先は上へ反る
            out.append(K.tube('blade', 'socket_main', 'bn', bl, [3.6, 5.0, 5.6, 5.0, 0.0], 8, flat=0.18, tip1=True, up=(0, 1, 0)))
            out.append(K.tube('edge', 'socket_main', 'ir', [q + P(0, -4.6, 0) for q in bl[1:4]] + [bl[4] + P(0, -1.0, -0.6)], [0.9, 1.0, 0.9, 0.0], 4, flat=0.5, tip1=True, up=(0, 1, 0)))
            for j in range(3):
                out.append(K.blob('rivet%d' % j, 'socket_main', 'ir', bl[1 + j] + P(-1.0, 1.0, 0), [0.7, 0.7, 0.7], 6, 3))
        else:  # 左: 骨の爪 3 本と、手首に提げた角笛
            for j, a_ in enumerate((-0.5, 0.0, 0.5)):
                c0 = w + P(0.6, -3.6, -1.0)
                d = P(math.sin(a_) * 0.8, -1.0, -0.6 + math.cos(a_) * 0.0 - 0.4)
                out.append(K.tube('claw%d' % j, 'fore_l', 'bn', [c0, c0 + d * 3.0 + P(math.sin(a_) * 1.2, 0, -1.0), c0 + d * 5.4 + P(math.sin(a_) * 1.6, 0.8, -3.0)], [1.1, 0.8, 0.0], 5, tip1=True))
            hp = w + P(3.8, -1.0, 1.4)
            out.append(K.tube('hornstrap', 'socket_off', 'lt', [w + P(2.6, 1.0, 0), hp + P(0, 1.6, 0)], 0.4, 4))
            out.append(K.tube('warhorn', 'socket_off', 'bn', [hp + P(0, 1.0, -2.6), hp + P(0.8, -1.2, 0.0), hp + P(1.6, -1.0, 3.6), hp + P(1.4, 1.2, 6.0)], [0.6, 1.2, 1.8, 2.2], 7))
            out.append(K.blob('hornmouth', 'socket_off', 'sk', hp + P(1.4, 1.3, 6.3), [1.6, 1.6, 0.5], 8, 3))
    return out


# ---- 脚 ------------------------------------------------------------------
def legs(k):
    out = []
    for s, side in ((-1, 'r'), (1, 'l')):
        u, lo = PIV['leg_' + side], PIV['leg_' + side + '_lo']
        hip = u + P(-s * 2.0, 2.4, 0.4)
        out.append(K.tube('thigh_' + side, 'leg_' + side, 'hd', [hip, u, (u + lo) / 2 + P(s * 3.2, 0.6, -3.4), lo + P(0, 0.6, -2.6)], [5.4, 6.2, 5.6, 4.0], 8, flat=0.9))
        out.append(K.blob('tasset_' + side, 'leg_' + side, 'bn', u + P(s * 2.6, -3.0, -2.6), [4.0, 5.6, 2.0], 8, 4, rot=K.rot_m(10, 0, s * -12)))
        ft = P(lo[0] + s * 0.6, 1.4, lo[2] - 2.6)
        out.append(K.tube('shin_' + side, 'leg_' + side + '_lo', 'hd', [lo + P(0, 2.2, -2.4), lo + P(0, -0.4, -1.6), lo + P(0, -6.6, 3.6), ft + P(0, 1.6, 0.6), ft], [3.8, 3.6, 3.0, 2.6, 2.6], 8, flat=0.9))
        out.append(K.blob('greave_' + side, 'leg_' + side + '_lo', 'bn', (lo + ft) / 2 + P(0, 1.0, -2.2), [3.0, 6.0, 1.8], 8, 4, rot=K.rot_m(-8, 0, 0)))
        out.append(K.blob('knee_' + side, 'leg_' + side + '_lo', 'bn', lo + P(0, 0.6, -2.6), [2.6, 2.4, 1.6], 8, 3))
        out.append(K.blob('foot_' + side, 'leg_' + side + '_lo', 'hd', ft + P(0, -0.2, -1.6), [3.4, 1.6, 4.4], 8, 4))
        for j, a_ in enumerate((-0.45, 0.0, 0.45)):
            c0 = ft + P(math.sin(a_) * 2.0, -0.4, -4.4)
            out.append(K.tube('toe_%s%d' % (side, j), 'leg_' + side + '_lo', 'bn', [c0 + P(0, 0.4, 1.2), c0 + P(math.sin(a_) * 1.4, -0.6, -2.4)], [0.9, 0.0], 5, tip1=True))
    return out


def build(v=None):
    v = v or PICK_V
    k = dict(v=v)
    return torso(k) + head(k) + cape(k) + arms(k) + legs(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 鯨の頭骨の兜（前屈み、頭は肩の間の前で低い、背に肩甲骨の板と赤い布の裂け）',
         'B': 'B 背骨の旗竿（直立、背から鯨の背骨が高く立ち赤い旗、頭は小さな角の頭骨）',
         'C': 'C 顎骨の門（胴は腰から立つ 2 本の顎骨の弓、間に光る芯、頭骨は弓の上）'}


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
            im = K.render(F, yaw, pit, (W, H), 4.2, VIEW_C, flat=(200, 190, 180))
            pl = K.render([], yaw, pit, (W, H), 4.2, VIEW_C, bg=(0, 0, 0, 0), extra=[(p, (90, 130, 200)) for p in K.player_box(-26, -6)])
            im.alpha_composite(pl)
            sheet.paste(im, (i * W, y + 30))
        res.append((v, tri_count(F)))
    sheet.save(out)
    print(out, res)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/fort_warlord_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='fort_warlord_' + sys.argv[2])
        print('parts', len(F), 'tris', tri_count(F))
