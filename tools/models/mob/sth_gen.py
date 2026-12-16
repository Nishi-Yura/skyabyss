# -*- coding: utf-8 -*-
"""雷翼の心臓 storm_heart_p1〜p3 のメッシュの出発点（12/06。docs/STYLE.md・docs/design/12 の 5.3。道具は lordmesh.py）。

  python -I tools/models/mob/sth_gen.py sil [<出力.png>]           # 3 段の形（前・斜め・横）
  python -I tools/models/mob/sth_gen.py bb <段 1-3> <出力.bbmodel>  # Blockbench へ
  python -I tools/models/mob/lordmesh.py storm_heart_p1 make <書き出し.bbmodel> <作業>
モチーフ（12 の 5.3）: 2 房の心臓（嵐の灰青の肉）と 3 本の大動脈（真ん中は白銀、左右は銅で翼の肩へつながる）、前に稲妻の核。
  段 1 畳んだ翼: 灰青の翼が心臓を包む（肩から後ろ→横→前へ回る腕から羽が下がる）。腕の骨は白い。
  段 2 開いた翼: 同じ翼（同じ骨・同じ羽・同じ名前）を開く。上の小さな冠の翼も開く。
  段 3 骨だけの翼: 同じ骨。羽は抜けて心臓のまわりを漂い（shed）、羽のあった所に稲妻の筋（羽の形の稲妻）。
       心臓のまわりに稲妻の輪（web）。
翼は「1 枚の翼を一度だけ作り、段ごとに関節の位置（姿勢）だけ変える」。羽は腕の節の枠に付くので、どの段でも同じ羽。
骨の名前と支点は今の geo のまま（wing_l は -X、支点 (-5, 24〜25, 1〜2)。ほかは (0, 18, 0)。回しなし）。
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
GEO = ROOT / 'src/main/resources/assets/skyabyss/geo/entity'
VIEW_C = (0, 20, 0)
STAGE = 1


def P(*a):
    return np.array(a, float)


def _geo(stage):
    d = json.loads((GEO / ('storm_heart_p%d_lowpoly.geo.json' % stage)).read_text(encoding='utf-8'))
    return d['minecraft:geometry'][0]['bones']


def skeleton(stage=None):
    return [{'name': b['name'], 'parent': b.get('parent'), 'pivot': [float(x) for x in b.get('pivot', [0, 0, 0])]} for b in _geo(stage or STAGE)]


def pivot(bone, stage=None):
    return P(*next(b['pivot'] for b in skeleton(stage) if b['name'] == bone))


def _h(i, j, s=0):
    x = math.sin(i * 12.9898 + j * 78.233 + s * 37.719) * 43758.5453
    return (x - math.floor(x)) * 2 - 1


# ---- 心臓 ------------------------------------------------------------------
LOBES = ((P(-2.3, 16.9, -0.3), P(4.4, 5.6, 4.6), 9.0), (P(2.3, 16.5, -0.3), P(4.6, 5.8, 4.7), -9.0))
CORE_C = P(0.0, 18.4, -5.0)


def lobe(name, c, R, tilt):
    """房: 下が細る卵（下の頂点は真ん中へ寄る）。前は少し平ら。"""
    def fn(p, d):
        q = p.copy()
        if d[1] < 0:
            q[0] = q[0] - (q[0] - 0.0) * 0.35 * (-d[1]) ** 1.5 + (0.0 - c[0]) * 0.25 * (-d[1]) ** 2
        if d[2] < -0.6:
            q[2] = c[2] + (q[2] - c[2]) * 0.92
        return q + d * 0.22 * _h(int(round(d[0] * 3)), int(round(d[1] * 3)), int(round(d[2] * 3)) + int(tilt))
    return K.blob(name, 'heart', 'fl', c, R, 14, 9, fn=fn, rot=K.rot_m(0, 0, tilt))


def heart_parts(stage):
    out = [lobe('lobe_l', *LOBES[0]), lobe('lobe_r', *LOBES[1])]
    # 稲妻の核（core）: 前の真ん中、2 房の間の溝に嵌めた結晶。銅の爪の座（heart）で留める
    cs = 1.3 if (stage == 3 and V3 in 'BD') else 1.0
    out.append(K.blob('core', 'core', 'gl', CORE_C, [2.5 * cs, 3.1 * cs, 1.9 * cs], 8, 5))   # 前の版ほど目立つ大きさ（12/06 「微妙」の直し）
    out.append(K.blob('core_eye', 'core_eye', 'pu', CORE_C + P(0, 0, -1.7), [0.5, 1.9, 0.4], 6, 4))
    for k, a in enumerate((90, 210, 330)):
        ar = math.radians(a)
        b = CORE_C + P(3.1 * math.cos(ar), 3.6 * math.sin(ar), 1.8)
        t = CORE_C + P(2.1 * math.cos(ar), 2.5 * math.sin(ar), -1.3)
        out.append(K.tube('claw%d' % k, 'heart', 'cu', [b, (b + t) / 2 + P(0, 0, -0.4), t], [0.75, 0.55, 0.0], 5, tip1=True))
    # 3 本の大動脈（vessel）: 真ん中は白銀の弧（前の上から後ろの上へ）、左右は銅で翼の肩（支点）へ
    sp = pivot('wing_l', stage)
    out.append(K.tube('aorta_c', 'vessel', 'ag', [P(0.4, 21.0, -1.2), P(0.5, 24.2, -0.4), P(0.6, 25.4, 1.6), P(0.5, 24.4, 3.4), P(0.3, 21.4, 3.6)],
                      [1.35, 1.25, 1.15, 1.05, 1.0], 7))
    for s, nm in ((-1, 'aorta_l'), (1, 'aorta_r')):
        q = P(-sp[0] if s > 0 else sp[0], sp[1], sp[2])
        pts = [P(1.8 * s, 21.2, -0.4), P(2.9 * s, 24.4, -0.2), q + P(-1.4 * s, 1.6, -0.6) * 0.9, q]
        out.append(K.tube(nm, 'vessel', 'cu', pts, [1.05, 0.95, 0.85, 0.8], 6))
    # 肉の上の血管（heart_vein）: 銅と白銀の細い管（横と後ろ。前の核のまわりは休ませる）
    for j, (a, mat) in enumerate(((-30, 'cu'), (25, 'ag'), (150, 'cu'), (205, 'ag'), (95, 'cu'))):
        pts = []
        for i in range(6):
            t = i / 5
            ang = math.radians(a + 14 * math.sin(t * 3 + j))
            pts.append(P(math.cos(ang) * (4.4 + 2.2 * math.sin(t * 2.6)), 21.2 - t * 9.0, math.sin(ang) * (3.6 + 1.4 * math.sin(t * 2.6)) - 0.3))
        out.append(K.tube('vein%d' % j, 'heart_vein', mat, pts, [0.42, 0.4, 0.36, 0.32, 0.26, 0.18], 5))
    # 稲妻の筋（heart_vein, 光る）: 核から房の上へ走る。段が進むほど増えて長い（4 → 6 → 8 本）
    # 稲妻の筋（heart_vein, 光る）: 核から房の上へ、折れ 1 つのすっきりした筋。段が進むほど増えて長い（3 → 4 → 5 本）
    L = {1: 1.0, 2: 1.12, 3: 1.25}.get(stage, 1.0)
    angs = (35, 145, 270, 205, 330)[:{1: 3, 2: 4, 3: 5}.get(stage, 3)]
    for j, a in enumerate(angs):
        pts = []
        for i, (rr, da) in enumerate(((2.9, 0.0), (4.4, 16.0 if j % 2 else -16.0), (6.0, 4.0 if j % 2 else -4.0))):
            ang = math.radians(a + da)
            rr = 2.9 + (rr - 2.9) * L
            pts.append(CORE_C + P(math.cos(ang) * rr, math.sin(ang) * rr * 1.05, 0.0))
        # 房の面に乗せる（前から見た位置を 2 房の楕円へ投げる）
        pp = []
        for p in pts:
            c, R, _ = LOBES[0] if p[0] < 0 else LOBES[1]
            dx, dy = (p[0] - c[0]) / R[0], (p[1] - c[1]) / R[1]
            z2 = max(0.05, 1 - dx * dx - dy * dy)
            pp.append(P(p[0], p[1], c[2] - R[2] * math.sqrt(z2) * 0.94))
        out.append(K.tube('bolt%d' % j, 'heart_vein', 'gl', pp, [0.34, 0.26, 0.0], 4, tip1=True))
    return out


# ---- 翼（1 枚を一度だけ作る。姿勢は段ごと）---------------------------------
# 羽: (名前, 節 0 上腕/1 前腕/2 手, 節の中の位置, 先へ倒す角(度), 長さ, 幅)
FEATHERS = (
    ('cv0', 0, 0.35, 0.0, 3.4, 0.9), ('cv1', 0, 0.75, 4.0, 3.9, 0.95),
    ('s0', 1, 0.06, -6.0, 6.6, 1.25), ('s1', 1, 0.26, -2.0, 7.1, 1.3), ('s2', 1, 0.46, 2.0, 7.5, 1.3),
    ('s3', 1, 0.66, 6.0, 7.8, 1.3), ('s4', 1, 0.86, 10.0, 8.0, 1.3),
    ('p0', 2, 0.05, 15.0, 8.4, 1.25), ('p1', 2, 0.28, 22.0, 8.8, 1.2), ('p2', 2, 0.5, 30.0, 9.0, 1.15),
    ('p3', 2, 0.72, 38.0, 8.8, 1.1), ('p4', 2, 0.93, 46.0, 8.0, 1.0),
    # 雨覆（短く広い羽）: 前腕と手の骨の上に重ね、風切りの根を隠す（羽が骨から生えて見える）
    ('m0', 1, 0.1, -4.0, 3.3, 1.35), ('m1', 1, 0.36, 0.0, 3.5, 1.35), ('m2', 1, 0.62, 4.0, 3.5, 1.35), ('m3', 1, 0.88, 8.0, 3.4, 1.3),
    ('h0', 2, 0.15, 18.0, 3.2, 1.2), ('h1', 2, 0.5, 28.0, 3.0, 1.15), ('h2', 2, 0.82, 38.0, 2.7, 1.05),
)
FL, FW = 1.5, 1.9   # 羽の長さと幅の倍率（重なって 1 枚の翼に見える幅）
# 段 3 に骨に残る羽（抜けずに残った 2 枚）
KEEP3 = ('s1', 'p2')
# 姿勢: 肩（支点）からの上腕・前腕・手の向きの長さつきベクトル（-X の翼）と、羽の垂れる向き（節ごと）
SEG_L = (5.2, 6.4, 6.0)   # 上腕・前腕・手の長さ（どの段も同じ骨）
POSES = {
    # 段 1 畳む: 前から見て心臓の横を C の字に囲む（肘は外の上・手首は横の下・手の先は前の下へ巻く）。
    #   羽は後ろ（+Z）へ流れて房の横を包む。前の核は空ける
    1: dict(seg=(P(-0.75, 0.6, 0.1), P(-0.25, -1.0, -0.15), P(0.15, -0.95, -0.35)),
            trail=(P(-0.3, -1, 0.0), P(0.2, -1, -0.45), P(0.55, -0.45, -0.75))),
    # 段 2 開く: 上腕は外・上、前腕は外、手は外・少し下。羽は下へ
    2: dict(seg=(P(-0.84, 0.53, 0.1), P(-0.98, 0.18, 0.06), P(-0.96, -0.27, 0.06)),
            trail=(P(0, -1, 0.12), P(0, -1, 0.12), P(0, -1, 0.12))),
    # 段 3: 開いたまま少し垂れる（骨だけ）
    3: dict(seg=(P(-0.9, 0.42, 0.15), P(-0.99, -0.07, 0.06), P(-0.9, -0.43, 0.06)),
            trail=(P(0, -1, 0.12), P(0, -1, 0.12), P(0, -1, 0.12))),
}
# 段 3 の作り直し（12/07「3 が微妙すぎる」）。H5 = 前の版。A 稲妻の翼 / B 垂れた翼の籠と裂けた心臓 / C 掲げた翼から落ちる雷
V3 = 'D'   # 12/07 選んだ案（A は稲妻が櫛に見えた、B は輪郭が小さく手の先が脚に見えた、C は雷が骨に沿って線にしか見えない）
POSE3 = {
    'H5': POSES[3],
    'A': POSES[3],
    'B': dict(seg=(P(-0.72, 0.25, -0.35), P(-0.2, -1.0, -0.45), P(0.68, -0.6, -0.45)),
              trail=(P(-0.4, -1, 0.3), P(-0.6, -0.6, 0.3), P(-0.7, -0.2, 0.3))),
    'D': None,
    'C': dict(seg=(P(-0.62, 0.78, 0.1), P(-0.3, 0.95, 0.08), P(0.1, 1.0, 0.05)),
              trail=(P(-1, -0.3, 0.12), P(-1, -0.1, 0.12), P(-1, 0.1, 0.12))),
}


def _frame(a, trail):
    a = K._unit(a)
    b = K._unit(trail - a * np.dot(trail, a))
    n = np.cross(a, b)
    return a, b, n


def joints(stage):
    S = pivot('wing_l', stage)
    pts = [S]
    for v, L in zip(POSES[stage]['seg'], SEG_L):
        pts.append(pts[-1] + K._unit(v) * L)
    return pts


def feather_line(stage, f):
    """羽の根・向き・幅の向き・厚みの向き（姿勢の中の位置）。"""
    nm, si, t, fan, L, w = f
    J = joints(stage)
    L, w = L * FL, w * FW
    a, b, n = _frame(J[si + 1] - J[si], POSES[stage]['trail'][si])
    root = J[si] + (J[si + 1] - J[si]) * t
    if nm[0] in 'mh':   # 雨覆は骨の前の面に乗せる
        root = root - n * 0.55
    fr = math.radians(fan)
    d = K._unit(b * math.cos(fr) + a * math.sin(fr))
    p = K._unit(np.cross(n, d))
    return root, d, p, n


def feather(name, bone, root, d, p, n, L, w, mat='fe'):
    """羽: 根は骨に沈め、先は尖る。断面は薄いレンズ（幅 w・厚み 0.32）、少し反る。"""
    rings = []
    for s, ws in ((-0.12, 0.8), (0.2, 1.0), (0.5, 1.0), (0.8, 0.72)):   # 根は広く骨に沈める
        c = root + d * (L * s) + n * (0.55 * math.sin(math.pi * max(s, 0)))
        W, T = w * ws, 0.32 * (1.0 - 0.4 * s)
        rings.append([c + p * W, c + p * W * 0.45 + n * T, c - p * W * 0.45 + n * T, c - p * W, c - p * W * 0.45 - n * T, c + p * W * 0.45 - n * T])
    tip = root + d * L + n * 0.2
    return K.loft(name, bone, mat, rings, tip1=tip)


def wing_left(stage):
    """-X の翼（wing_l の骨）。腕の白い骨・関節の瘤・羽（段 3 は骨と残る羽と羽の形の稲妻）。"""
    J = joints(stage)
    S = J[0]
    out = []
    # 肩の瘤と、心臓へ沈む付け根
    out.append(K.blob('w_l_shoulder', 'wing_l', 'bo', S, [1.7, 1.6, 1.6], 7, 5))
    out.append(K.tube('w_l_root', 'wing_l', 'bo', [S + P(3.0, -2.6, -0.4), S], [1.2, 1.3], 6))
    # 腕: 上腕・前腕・手（先は指の骨 2 本に分かれる）
    rad = ((1.15, 0.95), (0.95, 0.75), (0.75, 0.0))
    for i, nm in enumerate(('hum', 'fore', 'hand')):
        pts = [J[i], (J[i] + J[i + 1]) / 2, J[i + 1]]
        out.append(K.tube('w_l_' + nm, 'wing_l', 'bo', pts, [rad[i][0], (rad[i][0] + rad[i][1]) / 2 + 0.05, max(rad[i][1], 0.0)], 6, tip1=(i == 2)))
    for k, nm in enumerate(('elbow', 'wrist')):
        out.append(K.blob('w_l_' + nm, 'wing_l', 'bo', J[k + 1], [1.15 - 0.2 * k] * 3, 6, 4))
    # 指の骨（手の途中から前へ伸びる短い爪）
    a, b, n = _frame(J[3] - J[2], POSES[stage]['trail'][2])
    w0 = J[2] + (J[3] - J[2]) * 0.15
    out.append(K.tube('w_l_thumb', 'wing_l', 'bo', [w0, w0 + K._unit(a - b * 0.6) * 2.4], [0.5, 0.0], 5, tip1=True))
    for f in FEATHERS:
        nm = f[0]
        root, d, p, n = feather_line(stage, f)
        if stage < 3 or nm in KEEP3 or (V3 != 'H5' and nm[0] in 'cmh'):   # 新しい案は雨覆を骨に残す（骨だけは蜘蛛の脚に見えた）
            out.append(feather('fe_l_' + nm, 'wing_l', root, d, p, n, f[4] * FL, f[5] * FW))
        elif V3 == 'A':
            # 抜けた風切りの所に稲妻の刃（羽の線に沿う太いジグザグ。翼の形は稲妻で保つ）
            L = f[4] * FL
            sd = sum(map(ord, nm))
            pts = []
            for i, s in enumerate((0.0, 0.22, 0.42, 0.62, 0.8, 0.97)):
                off = 0.0 if i in (0, 5) else 0.8 * (1 if i % 2 else -1) * (0.6 + 0.4 * abs(_h(i, sd, 1)))
                pts.append(root + d * (L * s) + p * off)
            out.append(K.tube('zz_l_' + nm, 'wing_l', 'gl', pts, [0.75, 0.7, 0.62, 0.5, 0.34, 0.0], 4, tip1=True))
        elif False:   # 羽の形の稲妻はやめた（細い線が紐に見えた）。段 3 の主役は web の太い帯
            # 羽の抜けた所に羽の形の稲妻（細い筒のジグザグ。広い面は光らせない）
            L = f[4] * FL
            zz = [root + d * (L * s) + p * (0.4 * (1 if i % 2 else -1) if 0 < i < 4 else 0.0) for i, s in enumerate((0.0, 0.25, 0.5, 0.75, 0.95))]
            out.append(K.tube('zz_l_' + nm, 'wing_l', 'gl', zz, [0.34, 0.32, 0.28, 0.22, 0.0], 4, tip1=True))
    if False:
        # 羽の先どうしを結ぶ稲妻の縁（線が多すぎて落書きに見えたので使わない）（前腕の羽の先 → 手の羽の先）
        tips = []
        for f in FEATHERS:
            if f[0].startswith('cv'):
                continue
            root, d, p, n = feather_line(stage, f)
            tips.append(root + d * f[4] * FL * 0.95)
        out.append(K.tube('zz_l_edge', 'wing_l', 'gl', tips, [0.16] * (len(tips) - 1) + [0.0], 4, tip1=True))
    return out


# 冠の翼（crest_l）: 心臓の上の小さな翼。根 → 2 節。段 1 は後ろへ畳む、段 2 は上へ開く、段 3 は骨だけ
CREST_ROOT = P(-2.0, 22.6, 1.6)
CREST_POSE = {1: (P(-1.6, 1.6, 3.0), P(-0.4, -0.6, 3.6)), 2: (P(-1.6, 4.2, 0.6), P(-2.4, 3.8, 0.8)), 3: (P(-1.6, 4.0, 0.6), P(-2.2, 3.4, 0.8))}
CREST_TRAIL = {1: P(-1, 0.3, 0), 2: P(-1, 0.0, 0.1), 3: P(-1, 0.0, 0.1)}
CREST_FEATHERS = (('c0', 1, 0.15, 30.0, 5.0, 1.15), ('c1', 1, 0.55, 50.0, 6.2, 1.15), ('c2', 1, 0.95, 72.0, 5.6, 1.05))


def crest_left(stage):
    out = []
    J = [CREST_ROOT]
    for v in CREST_POSE[stage]:
        J.append(J[-1] + v)
    out.append(K.tube('c_l_bone', 'crest_l', 'bo', [J[0] + P(0.6, -1.4, 0), J[0], J[1], J[2]], [0.85, 0.8, 0.6, 0.0], 5, tip1=True))
    out.append(K.blob('c_l_knob', 'crest_l', 'bo', J[1], [0.75] * 3, 6, 4))
    for nm, si, t, fan, L, w in CREST_FEATHERS:
        a, b, n = _frame(J[si + 1] - J[si] if si < 2 else J[2] - J[1], CREST_TRAIL[stage])
        seg0, seg1 = (J[0], J[1]) if si == 0 else (J[1], J[2])
        root = seg0 + (seg1 - seg0) * t
        fr = math.radians(fan)
        d = K._unit(b * math.cos(fr) + a * math.sin(fr))
        p = K._unit(np.cross(n, d))
        if stage < 3:
            out.append(feather('cf_l_' + nm, 'crest_l', root, d, p, n, L, w))
        else:
            zz = [root + d * (L * s) + p * (0.4 * (1 if i % 2 else -1) if 0 < i < 3 else 0.0) for i, s in enumerate((0.0, 0.35, 0.7, 0.95))]
            pass   # 段 3 の冠は骨だけ（細い稲妻はやめた）
    return out


def _mirror(parts, bone_map):
    out = []
    for q in parts:
        nm = q.name.replace('_l_', '_r_').replace('w_l', 'w_r').replace('c_l', 'c_r')
        out.append(q.mirror_x(nm, bone_map.get(q.bone, q.bone)))
    return out


# 段 3 で抜けて漂う羽（shed）: 段 2 の同じ羽を、心臓のまわりの輪（Y の軸）へ固く動かす
SHED = (('s0', -1, 250.0, 15.0, 20.0), ('p0', -1, 300.0, 22.0, -25.0), ('p4', -1, 330.0, 17.5, 15.0),
        ('s2', 1, 110.0, 15.5, -20.0), ('p1', 1, 60.0, 22.0, 25.0), ('p3', 1, 30.0, 24.5, -15.0))   # 前（phi 150〜210）には置かない
SHED_R = 13.5


def shed_parts():
    out = []
    for nm, side, phi, y, spin in SHED:
        f = next(x for x in FEATHERS if x[0] == nm)
        root, d, p, n = feather_line(2, f)
        q = feather('fe_%s_%s' % ('l' if side < 0 else 'r', nm), 'shed', root, d, p, n, f[4] * FL, f[5] * FW)
        if side > 0:
            q = q.mirror_x(q.name, 'shed')
        g = q.V.mean(0)
        R = K.rot_m(0, phi, 0) @ K.rot_m(0, 0, spin)   # 平らな面を外へ向ける（縁を見せると黒い棒に見えた）
        T = P(SHED_R * math.sin(math.radians(phi)), y, SHED_R * math.cos(math.radians(phi)))
        q.V = (q.V - g) * 0.8 @ R.T + T   # 漂う羽は 0.8 倍（等倍は手前に来ると画面を覆う。潮殻の欠片と同じ）
        out.append(q)
    return out


def _bolt_path(name, bone, a, b, seed, amp, r0, r1, n=9):
    """稲妻の帯: a から b へ、決まった揺らぎで不揃いに折れる（折れの長さも振れも毎回違う）。太さは r0 → r1。"""
    d = b - a
    side = K._unit(np.cross(d, P(0, 0, 1)))
    ts = np.cumsum([0.0] + [0.7 + 0.6 * abs(_h(i, seed, 1)) for i in range(n)])
    ts = ts / ts[-1]
    pts = []
    for i, t in enumerate(ts):
        off = 0.0 if i in (0, n) else amp * _h(i, seed, 2) * (1.0 if i % 2 else -1.0) * (0.5 + 0.5 * abs(_h(i, seed, 3)))
        pts.append(a + d * t + side * off + P(0, 0, 0.3 * _h(i, seed, 4)))
    rad = [r0 + (r1 - r0) * t for t in ts]
    return pts, K.tube(name, bone, 'gl', pts, rad, 4)


def bands_left():
    """段 3 の主役: 翼から翼へ走る太い稲妻の帯 2 本。左右の半分を翼の骨に付ける（翼が動いても離れない）。
    上の帯は手首から心臓の後ろの上へ、下の帯は手の先から心臓の下をくぐる。真ん中（x = 0）で右と合う。"""
    J = joints(3)
    out = []
    for k, (a, b, amp) in enumerate(((J[2] + P(0, 0, 0.6), P(0.0, 28.6, 3.0), 1.6), (J[3] + P(0, 0.6, 0.4), P(0.0, 9.8, 1.2), 1.9))):
        pts, tb = _bolt_path('bd_l_%d' % k, 'wing_l', a, b, 11 + k, amp, 0.45, 0.95)
        out.append(tb)
        for j, i in enumerate((3, 6)):
            b0 = pts[i]
            dd = K._unit(P(_h(j, k, 5) * 0.6, -1.0 if k == 0 else 1.0, 0.2))
            L = 2.4 + 1.2 * abs(_h(j, k, 6))
            mid = b0 + dd * L * 0.5 + P(0.8 * _h(j, k, 7), 0, 0)
            out.append(K.tube('bd_l_%df%d' % (k, j), 'wing_l', 'gl', [b0, mid, b0 + dd * L], [0.5, 0.34, 0.0], 4, tip1=True))
    return out


def shed_small():
    """新しい案の漂う羽: 4 枚・0.55 倍・心臓の横と後ろの低い所（前の版の 0.8 倍 6 枚は板に見えて主役を食った）。"""
    out = []
    for nm, side, phi, y, spin in (('s0', -1, 245.0, 12.0, 20.0), ('p4', -1, 295.0, 16.5, -25.0), ('s2', 1, 115.0, 12.5, -20.0), ('p1', 1, 65.0, 16.0, 25.0)):
        f = next(x for x in FEATHERS if x[0] == nm)
        root, d, p, n = feather_line(2, f)
        q = feather('fe_%s_%s' % ('l' if side < 0 else 'r', nm), 'shed', root, d, p, n, f[4] * FL, f[5] * FW)
        if side > 0:
            q = q.mirror_x(q.name, 'shed')
        g = q.V.mean(0)
        R = K.rot_m(0, phi, 0) @ K.rot_m(0, 0, spin)
        T = P(11.0 * math.sin(math.radians(phi)), y, 11.0 * math.cos(math.radians(phi)))
        q.V = (q.V - g) * 0.55 @ R.T + T
        out.append(q)
    return out


def cracks_b():
    """案 B: 房の外の横に走る稲妻の割れ目（heart_vein。房の面に沿う）と、両手の先を心臓の下で結ぶ弧（左右の半分を翼に）。"""
    out = []
    for li, (c, R, tilt) in enumerate(LOBES):
        sx = -1 if li == 0 else 1
        for k, az0 in enumerate((195.0, 150.0, 235.0)):
            pts = []
            for i, lat in enumerate((55.0, 30.0, 5.0, -20.0, -45.0)):
                az = math.radians(az0 + (12.0 if i % 2 else -12.0) * (0.6 + 0.4 * abs(_h(i, k + 3 * li, 2))))
                if sx > 0:
                    az = math.pi - az
                la = math.radians(lat)
                pts.append(c + P(R[0] * math.cos(la) * math.cos(az), R[1] * math.sin(la), R[2] * math.cos(la) * math.sin(az)) * 1.03)
            out.append(K.tube('crack_%s_%d' % ('l' if sx < 0 else 'r', k), 'heart_vein', 'gl', pts, [0.3, 0.42, 0.42, 0.32, 0.0], 4, tip1=True))
    return out


def arcs_left():
    """案 B・C の雷（wing_l に付け、真ん中で右と合う）。"""
    J = joints(3)
    out = []
    if V3 == 'B':
        specs = ((J[3], P(0.0, 6.6, -2.2), 1.6, 0.9, 0.75),)
    else:
        specs = ((J[3], P(-3.4, 21.8, -0.6), 1.3, 0.75, 0.55), (J[2], P(-6.0, 15.5, -0.8), 1.2, 0.7, 0.5))
    if V3 == 'D':
        # 掲げた手の先から外へ回って房の横へ落ちる雷 2 本（翼の線に重ねない）
        specs = []
        for k, (a, m, b) in enumerate(((J[3], J[3] + P(-4.5, -7.0, -0.5), P(-6.2, 17.5, -1.0)),)):   # 1 本だけ（2 本は交差して紐に見えた）
            p1, t1 = _bolt_path('arc_l_%da' % k, 'wing_l', a, m, 31 + k, 1.1, 1.0, 0.9, n=5)
            p2, t2 = _bolt_path('arc_l_%db' % k, 'wing_l', m, b, 41 + k, 1.2, 0.9, 0.6, n=6)
            out += [t1, t2, K.blob('arc_l_%dk' % k, 'wing_l', 'gl', m, [0.8] * 3, 5, 3)]
        return out
    for k, (a, b, amp, r0, r1) in enumerate(specs):
        pts, tb = _bolt_path('arc_l_%d' % k, 'wing_l', a, b, 21 + k, amp, r0, r1, n=7)
        out.append(tb)
        b0 = pts[3]
        dd = K._unit(P(-0.6, -1.0 if V3 == 'C' else 0.4, 0.2))
        out.append(K.tube('arc_l_%df' % k, 'wing_l', 'gl', [b0, b0 + dd * 1.4 + P(0.6, 0, 0), b0 + dd * 2.8], [0.5, 0.34, 0.0], 4, tip1=True))
    return out


def _keel(surf):
    """12/17 the old keel stood 0.5-0.75 off the lobes at the bottom and read as a stick hanging under the heart. Now a
    deep thin blade (tall in Y-Z, thin in X) that is highest under the core and sinks back into the lobes at both ends."""
    # 12/17b seen from the front the blade was still a straight white bar: only its top half stands out now
    kp = [surf(P(0, -0.30, -1), -0.1), surf(P(0, -0.60, -0.82), 0.3), surf(P(0, -0.88, -0.48), 0.05), surf(P(0, -1, -0.05), -0.5), surf(P(0, -0.85, 0.45), -0.8)]
    return K.tube('keel', 'heart', 'bo', kp, [0.45, 0.9, 0.7, 0.4, 0.2], 5, flat=0.35, up=(1, 0, 0))


def _furcula(surf):
    """12/17b the wishbone: two thin bones from the shoulders of the lobes that meet in a small knob on top of the keel,
    so the front reads as a V of bone and not as one bar."""
    out = []
    for k, sx in enumerate((-1, 1)):
        pts = [surf(P(sx * 0.82, 0.18, -0.55), -0.1), surf(P(sx * 0.6, -0.05, -0.8), 0.25), surf(P(sx * 0.3, -0.2, -0.95), 0.3), surf(P(sx * 0.04, -0.3, -1), 0.15)]
        out.append(K.tube('furc%d' % k, 'heart', 'bo', pts, [0.3, 0.42, 0.42, 0.38], 5))
    out.append(K.blob('furcknob', 'heart', 'bo', surf(P(0, -0.3, -1), 0.2), [0.7, 0.6, 0.6], 6, 3))
    return out


def keel(stage):
    """the keel alone, as an add-on part that replaces the one in storm<stage>_smalls_hand1 (same name)."""
    lob = [lobe('lobe_l', *LOBES[0]), lobe('lobe_r', *LOBES[1])]
    cloud = np.concatenate([np.asarray(q.V, float) for q in lob])
    c0 = P(0.0, 16.4, -0.3)

    def surf(d, out_=0.0):
        d = K._unit(d)
        rel = cloud - c0
        along = rel @ d
        near = np.linalg.norm(rel - np.outer(along, d), axis=1) < 1.5
        return c0 + d * ((float(along[near].max()) if near.any() else 4.5) + out_)
    return [_keel(surf)] + _furcula(surf)


def smalls(stage):
    """12/15 second-size shapes on the dark heart: a bird's breastbone. A keel down the front under the core, three thin
    ribs a side that leave the keel and wrap each lobe to the back, a row of small vertebra knobs down the back.
    Stage 3: the storm has snapped half of the ribs (short stubs with a point)."""
    lob = [lobe('lobe_l', *LOBES[0]), lobe('lobe_r', *LOBES[1])]
    cloud = np.concatenate([np.asarray(q.V, float) for q in lob])
    c0 = P(0.0, 16.4, -0.3)

    def surf(d, out_=0.0):
        d = K._unit(d)
        rel = cloud - c0
        along = rel @ d
        near = np.linalg.norm(rel - np.outer(along, d), axis=1) < 1.5
        return c0 + d * ((float(along[near].max()) if near.any() else 4.5) + out_)
    out = []
    out.append(_keel(surf))
    out += _furcula(surf)
    snapped = {(-1, 1), (1, 0), (1, 2)} if stage == 3 else set()
    for sx in (-1, 1):
        for k, yk in enumerate((-0.08, -0.36, -0.66)):
            pts = []
            n = 6
            for i in range(n):
                phi = math.radians(22 + (150 - 14 * k) * i / (n - 1))
                rise = 0.16 * math.sin(math.pi * i / (n - 1)) + 0.05 * _h(k, i, 51 + sx)
                pts.append(surf(P(sx * math.sin(phi), yk + rise, -math.cos(phi)), 0.12 if 0 < i < n - 1 else -0.25))
            nm = 'rib_%s%d' % ('l' if sx < 0 else 'r', k)
            r = 0.4 - 0.04 * k
            if (sx, k) in snapped:
                out.append(K.tube(nm, 'heart', 'bo', pts[:3] + [pts[2] + (pts[2] - pts[1]) * 0.45 + P(0, 0.5, 0)], [r, r, r * 0.8, 0.0], 5, tip1=True))
            else:
                out.append(K.tube(nm, 'heart', 'bo', pts, [r * 0.8, r, r, r, r * 0.9, r * 0.6], 5))
    for j, yy in enumerate((0.55, 0.2, -0.15, -0.5)):
        c = surf(P(0.04 * (j % 2), yy, 1), -0.25)
        rr = 0.85 - 0.1 * j
        out.append(K.blob('vert%d' % j, 'heart', 'bo', c, [rr, rr * 0.8, rr], 6, 4))
    return out


def _build_base(v=None, stage=None):
    stage = stage or STAGE
    if stage == 3:
        POSES[3] = POSE3['C'] if V3 == 'D' else POSE3[V3]
    out = heart_parts(stage)
    wl = wing_left(stage)
    cl = crest_left(stage)
    out += wl + _mirror(wl, {'wing_l': 'wing_r'})
    out += cl + _mirror(cl, {'crest_l': 'crest_r'})
    if stage == 3 and V3 == 'H5':
        out += shed_parts()
        bl = bands_left()
        out += bl + _mirror(bl, {'wing_l': 'wing_r'})
    elif stage == 3:
        out += shed_small()
        if V3 in 'BD':
            out += cracks_b()
        if V3 in 'BCD':
            al = arcs_left()
            out += al + _mirror(al, {'wing_l': 'wing_r'})
    return out


def build(v=None, stage=None):
    """The start shape with the 12/15 add-on parts (the canonical .bbmodel lists hold the hand-edited copies)."""
    stage = stage or STAGE
    return _build_base(v, stage) + smalls(stage)


def tri_count(F):
    return sum(len(p.tris()) for p in F)


def sil_sheet(out):
    rows = []
    for st in (1, 2, 3):
        F = build(None, st)
        row = [K.render(F, yaw, 6, (340, 340), 8.0, VIEW_C, bg=(235, 235, 235, 255), flat=(30, 30, 34)) for yaw in (0, -35, 90)]
        rows.append(('段 %d  %d 三角' % (st, tri_count(F)), row))
    sheet = Image.new('RGBA', (1020, 380 * 3), (250, 250, 250, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 18)
    for i, (nm, row) in enumerate(rows):
        d.text((6, i * 380 + 4), nm, fill=(20, 20, 20), font=font)
        for j, im in enumerate(row):
            sheet.paste(im, (j * 340, i * 380 + 34))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/heart_pet_up/storm_sil_1206.png'))
    elif cmd == 'bb':
        STAGE = int(sys.argv[2])
        F = _build_base(None, STAGE)   # base only: the add-ons come from the hand-edited part files
        K.to_bb(F, skeleton(STAGE), sys.argv[3], name='storm_heart_p%d' % STAGE)
        print('parts', len(F), 'tris', tri_count(F))
    elif cmd == 'part':   # add-on parts of one stage: part <stage> <function> <out>
        STAGE = int(sys.argv[2])
        K.to_bb(globals()[sys.argv[3]](STAGE), skeleton(STAGE), sys.argv[4], name='storm_heart_p%d_%s' % (STAGE, sys.argv[3]))
