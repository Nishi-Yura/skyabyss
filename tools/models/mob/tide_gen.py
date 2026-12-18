# -*- coding: utf-8 -*-
"""潮殻の心臓 tide_heart_p1〜p3 のメッシュの出発点（12/06 夜に作り直し。docs/STYLE.md・docs/design/08 の 5.4。道具は lordmesh.py）。

  python -I tools/models/mob/tide_gen.py sil [<出力.png>]           # 段 1 のシルエット 3 案（前・横）
  python -I tools/models/mob/tide_gen.py bb <段 1-3> <出力.bbmodel>  # Blockbench へ
  python -I tools/models/mob/lordmesh.py tide_heart_p1 make <書き出し.bbmodel> <作業>
モチーフ（今の心臓のまま。docs/review/heart_horror/installed_tide_heart.png）:
  真珠色の肉の心臓（前 = -Z に大きな目 1 つと小さな目、上に珊瑚の冠）を、節に分かれた巻き貝の殻の輪が囲む。
  段 1: 殻の輪がほぼ一周、外の端に開いた口（aperture_lip）、フジツボ、殻から伸びる珊瑚の枝。
  段 2: 殻の外の節が割れて離れて浮き（shard）、割れ口の部屋が青緑に光る。殻の抜けた所に青緑の大きな三日月（chamber）。
  段 3: 殻は上の 3 節だけ。三日月（chamber、白銀）と小さな月（moon_crescent）、心臓の周りを水の滴の輪（water_drop）と真珠の輪（orbit）が回る。
骨の名前と支点は今の geo のまま（全部の骨の支点は (0, 16, 0)、回しなし）。water_drop・orbit は Y の周りを回るので、軸を中心にした輪にする。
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
VIEW_C = (0, 14, 0)
STAGE = 1
VAR = 'B'   # sil で選んだ案（A は節が同じ大きさで数珠に見える、C は奥行の段が前から見えない）


def P(*a):
    return np.array(a, float)


HC = P(0.0, 14.5, -0.6)      # 心臓の中心（tide_paint.HC と同じ値）
HR = P(6.6, 6.8, 6.2)        # 心臓の半径
SC = P(0.6, 14.2, 0.6)       # 殻の螺旋の中心


def _geo(stage):
    d = json.loads((GEO / ('tide_heart_p%d_lowpoly.geo.json' % stage)).read_text(encoding='utf-8'))
    return d['minecraft:geometry'][0]['bones']


def skeleton(stage=None):
    """骨組み（今の geo のまま。回しは無い）。"""
    return [{'name': b['name'], 'parent': b.get('parent'), 'pivot': [float(x) for x in b.get('pivot', [0, 0, 0])]} for b in _geo(stage or STAGE)]


def _h(i, j, s=0):
    """決まった値の揺らぎ（-1〜1）。"""
    x = math.sin(i * 12.9898 + j * 78.233 + s * 37.719) * 43758.5453
    return (x - math.floor(x)) * 2 - 1


def on_ell(c, R, d, out=0.0):
    """楕円体（中心 c・半径 R）の面の上で、向き d の点（out だけ外へ）。"""
    d = K._unit(d)
    t = 1.0 / math.sqrt(sum((d[i] / R[i]) ** 2 for i in range(3)))
    return c + d * (t + out)


# ---- 殻の螺旋 --------------------------------------------------------------
# 案ごとの殻: (節の数, 始めと終わりの角度(度), 始めと終わりの半径, 断面の始めと終わりの半厚み(径・奥行), 奥行の段)
SHELLS = {
    'A': dict(n=11, th0=28.0, th1=350.0, r0=9.6, r1=15.2, a=(1.5, 3.1), b=(2.6, 4.4), dz=(0.0, 0.0)),
    'B': dict(n=9, th0=36.0, th1=344.0, r0=9.9, r1=16.0, a=(1.5, 3.9), b=(2.6, 5.2), dz=(0.0, 0.0)),
    'C': dict(n=12, th0=24.0, th1=352.0, r0=9.4, r1=15.0, a=(1.4, 2.9), b=(2.4, 4.0), dz=(-2.6, 2.4)),
}


def _sh(v=None):
    return SHELLS[v or VAR]


def sp_r(th, v=None):
    s = _sh(v)
    t = (th - s['th0']) / (s['th1'] - s['th0'])
    return s['r0'] * (s['r1'] / s['r0']) ** t


def sp_t(th, v=None):
    s = _sh(v)
    return (th - s['th0']) / (s['th1'] - s['th0'])


def sp_pt(th, v=None):
    """螺旋の芯の点（th は度、XY の面。奥行は案 C だけ段になる）。"""
    s = _sh(v)
    t = sp_t(th, v)
    r = sp_r(th, v)
    a = math.radians(th)
    z = s['dz'][0] + (s['dz'][1] - s['dz'][0]) * t
    return SC + P(r * math.cos(a), r * math.sin(a), z)


def sp_frame(th):
    a = math.radians(th)
    u = P(math.cos(a), math.sin(a), 0.0)   # 外向き（径）
    w = P(0.0, 0.0, 1.0)                   # 奥行（+Z = 後ろ）
    return u, w


def _section(a, b, c, bulge):
    """面取りした四角の断面（径 x・奥行 y）。外の面（+x）は少しふくらむ。"""
    return [(a, -b + c), (a + bulge, 0.0), (a, b - c), (a - c, b), (-a + c, b), (-a, b - c), (-a, -b + c), (-a + c, -b), (a - c, -b)]


def plate(name, bone, mat, tha, thb, v=None, steps=4, shrink=0.8, push=0.0, tilt=0.0, seed=0, scale=1.0):
    """殻の 1 節: tha〜thb 度の螺旋に沿う、面取りした四角の断面の塊。端は縮めて面取り。
    push は外への平行移動（段 2 の割れて浮く節）、tilt は節の真ん中を軸に Z の周りの回し（度）。"""
    s = _sh(v)
    rings = []
    ths = [tha] + [tha + (thb - tha) * (i + 0.5) / steps for i in range(steps)] + [thb]
    mid = (tha + thb) * 0.5
    cm = sp_pt(mid, v)
    um, _ = sp_frame(mid)
    Rz = K.rot_m(0, 0, tilt)
    for i, th in enumerate(ths):
        t = sp_t(th, v)
        a = (s['a'][0] + (s['a'][1] - s['a'][0]) * t) * scale
        b = (s['b'][0] + (s['b'][1] - s['b'][0]) * t) * scale
        k = shrink if i in (0, len(ths) - 1) else 1.0
        c0 = sp_pt(th, v)
        u, w = sp_frame(th)
        ring = []
        for j, (x, y) in enumerate(_section(a * k, b * k, 0.75 * k, 0.45 * k)):
            rough = 0.18 * _h(i, j, seed) if 0 < i < len(ths) - 1 else 0.0
            p = c0 + u * (x + rough) + w * y
            p = cm + (p - cm) @ Rz.T + um * push
            ring.append(p)
        rings.append(ring)
    return K.loft(name, bone, mat, rings)


def plate_spans(v=None):
    """節の角度の区切り（隙間つき）。"""
    s = _sh(v)
    n = s['n']
    out = []
    for i in range(n):
        a0 = s['th0'] + (s['th1'] - s['th0']) * i / n
        a1 = s['th0'] + (s['th1'] - s['th0']) * (i + 1) / n
        gap = math.degrees(1.1 / sp_r((a0 + a1) * 0.5, v)) * 0.5
        out.append((a0 + gap, a1 - gap))
    return out


def lip(v=None):
    """外の端の口（貝の縁）: 螺旋の先で外へ開く厚い縁。中は珊瑚の赤（mouth）。"""
    s = _sh(v)
    th = s['th1']
    c0 = sp_pt(th, v)
    u, w = sp_frame(th)
    tan = K._unit(sp_pt(th + 1.0, v) - sp_pt(th - 1.0, v))
    a, b = s['a'][1], s['b'][1]
    # 口は前（-Z）へ半ば向けて開く（前から珊瑚の赤の中が見えるように）
    nrm = K._unit(tan * 0.85 + P(0, 0, -0.53))
    e1 = K._unit(u - nrm * np.dot(u, nrm))
    e2 = np.cross(e1, nrm)   # 付け根の輪 (u, w) と同じ回り（逆だと首の筒が裏返る）
    ce = c0 + tan * 3.6 + u * 0.4 + P(0, 0, -1.0)
    # 短く開く首（最後の節の先から口へ、向きを少しずつ変えながら広がる）
    rings = []
    for t, sc_a, sc_b in ((0.0, 0.84, 0.84), (0.33, 0.94, 0.92), (0.66, 1.06, 1.02), (1.0, 1.24, 1.14)):
        c = c0 * (1 - t) + ce * t
        f1 = K._unit(u * (1 - t) + e1 * t)
        f2 = K._unit(w * (1 - t) + e2 * t)
        rings.append([c + f1 * x + f2 * y for x, y in _section(a * sc_a, b * sc_b, 0.9, 0.5)])
    out = [K.loft('lip', 'aperture_lip', 'sh', rings)]
    # 口の縁: 開いた口のまわりを一周する厚い唇（楕円。外の側ほど厚く反る）
    loop, rad = [], []
    for k in range(13):
        ang = 2 * math.pi * k / 12
        ca, sa = math.cos(ang), math.sin(ang)
        loop.append(ce + nrm * (0.3 + 0.35 * max(0.0, ca)) + e1 * (a * 1.45 * ca) + e2 * (b * 1.22 * sa))
        rad.append(0.8 + 0.35 * max(0.0, ca))
    out.append(K.tube('liprim', 'aperture_lip', 'sh', loop, rad, 6, flat=0.85))
    # 口の中（珊瑚の赤の肉。縁の内に沈める）
    out.append(K.blob('mouth', 'aperture_lip', 'co', ce - nrm * 0.2, [a * 1.2, 0.8, b * 1.05], 8, 4, rot=_basis(nrm, e1, e2)))
    return out


def _basis(fwd, u, w):
    """blob の向き: blob の Y 軸を fwd に（行列の列 = 新しい x, y, z）。"""
    y = K._unit(fwd)
    x = K._unit(u - y * np.dot(u, y))
    z = np.cross(x, y)
    return np.stack([x, y, z], 1)


def barnacle(name, bone, c, d, R=1.0, seed=0, n=7):
    """フジツボ: 低い火山の形（外へ広がる裾・口の縁・中の窪み）。d は外向き。"""
    d = K._unit(d)
    u = K._unit(np.cross(d, P(0, 1, 0))) if abs(d[1]) < 0.9 else P(1, 0, 0)
    w = np.cross(d, u)
    rings = []
    for h, r in ((-0.6, 1.0), (0.35, 0.95), (0.95, 0.62), (1.15, 0.48), (0.55, 0.24)):
        rings.append([c + d * h * R + (u * math.cos(2 * math.pi * k / n) + w * math.sin(2 * math.pi * k / n)) * r * R * (1 + 0.08 * _h(k, seed)) for k in range(n)])
    return K.loft(name, bone, 'bo', rings)


def coral(name, bone, base, d, L=5.0, seed=0, branches=2):
    """珊瑚の枝: 根元から外へ伸び、先が 2〜3 本に分かれる。"""
    d = K._unit(d)
    side = K._unit(np.cross(d, P(0, 0, 1))) if abs(d[2]) < 0.9 else P(1, 0, 0)
    pts = [base, base + d * L * 0.35 + side * 0.4 * _h(1, seed), base + d * L * 0.7 + side * 0.6 * _h(2, seed), base + d * L]
    out = [K.tube(name, bone, 'co', pts, [0.75, 0.62, 0.48, 0.0], 5, tip1=True)]
    for k in range(branches):
        sd = 1 if k % 2 == 0 else -1
        b0 = pts[1 + k % 2]
        dd = K._unit(d * 0.6 + side * sd * 0.8 + P(0, 0, 0.15 * _h(k, seed)))
        bl = L * (0.42 - 0.08 * k)
        out.append(K.tube('%s_b%d' % (name, k), bone, 'co', [b0, b0 + dd * bl * 0.55, b0 + dd * bl], [0.42, 0.32, 0.0], 5, tip1=True))
    return out


# ---- 心臓 ------------------------------------------------------------------
def heart_body():
    """真珠色の肉の心臓: 少し上が重い卵。前（-Z）は目のために少し平ら。"""
    def fn(p, d):
        q = p.copy()
        if d[2] < -0.55:  # 前を少し平らに
            q[2] = HC[2] + (p[2] - HC[2]) * (0.9 + 0.1 * (1 + d[2]) / 0.45)
        lump = 0.32 * _h(int(round(d[0] * 3)), int(round(d[1] * 3)), int(round(d[2] * 3)))
        return q + d * lump
    return K.blob('flesh', 'heart', 'fl', HC, HR, 16, 9, fn=fn)


def eye(name, bone, c, fwd, R, lid_bone=None, lid_mat='fl', lid_r=0.3):
    """目: 暗い紫の球（虹彩は painter が前に青緑で描く）と肉の瞼の輪。"""
    fwd = K._unit(fwd)
    out = [K.blob(name, bone, 'ey', c, [R, R, R], 10, 6)]
    u = K._unit(np.cross(fwd, P(0, 1, 0))) if abs(fwd[1]) < 0.9 else P(1, 0, 0)
    w = np.cross(u, fwd)
    pts = []
    for k in range(13):
        ang = 2 * math.pi * k / 12
        pts.append(c + fwd * (R * 0.38) + (u * math.cos(ang) + w * math.sin(ang)) * R * 0.98)
    rad = [R * (lid_r + 0.1 if math.sin(2 * math.pi * k / 12) > 0.2 else lid_r) for k in range(13)]
    out.append(K.tube(name + '_lid', lid_bone or bone, lid_mat, pts, rad, 5))
    return out


SMALL_EYES = ((-0.62, 0.42, -0.66, 1.25), (0.64, 0.30, -0.70, 1.05), (0.52, -0.48, -0.70, 1.15), (-0.44, -0.56, -0.70, 0.95))
EYE_C = P(0.0, 15.6, -7.1)   # 前の大きな目の中心
EYE_R = 2.1


def heart_parts(stage):
    out = [heart_body()]
    # 前の大きな目（core_eye）と瞼の輪（core_ring = 珊瑚の赤の厚い輪）
    out += eye('core_eye', 'core_eye', EYE_C, EYE_C - HC, EYE_R, lid_bone='core_ring', lid_mat='co', lid_r=0.42)
    # 小さな目（心臓の前の面に 4 つ）
    for j, (dx, dy, dz, R) in enumerate(SMALL_EYES):
        d = K._unit(P(dx, dy, dz))
        out += eye('eye%d' % j, 'heart', on_ell(HC, HR, d, -0.35 * R), d, R)
    # 珊瑚の冠（vessel の骨）: 上の真ん中から立つ幹と枝
    top = on_ell(HC, HR, P(0.05, 1, 0.15), -0.6)
    out += coral('crest', 'vessel', top, P(0.05, 1, 0.12), L=6.2, seed=3, branches=3)
    out += coral('crest2', 'vessel', top + P(-1.4, -0.4, 0.6), P(-0.55, 1, 0.3), L=3.6, seed=5, branches=1)
    out += coral('crest3', 'vessel', top + P(1.5, -0.5, 0.4), P(0.6, 1, 0.2), L=3.2, seed=6, branches=1)
    # 心臓の上と後ろの小さな珊瑚の棘（前には置かない）
    for k, (dx, dy, dz, L) in enumerate(((-0.7, 0.6, 0.35, 2.2), (0.75, 0.55, 0.3, 2.0), (-0.3, 0.45, 0.85, 1.8), (0.45, 0.2, 0.85, 1.6), (-0.85, -0.1, 0.5, 1.6))):
        d = K._unit(P(dx, dy, dz))
        b = on_ell(HC, HR, d, -0.3)
        out.append(K.tube('spine%d' % k, 'heart', 'co', [b, b + d * L * 0.6, b + d * L], [0.55, 0.35, 0.0], 5, tip1=True))
    # 紫の脈（光らない、冠から肉の上を下へ）
    for j, a in enumerate((-15, 40, 95, 150, 205)):  # 横と後ろ（前の目の面は休ませる）
        pts = []
        for i in range(6):
            t = i / 5
            d = P(math.cos(math.radians(a + 12 * math.sin(t * 3 + j))) * math.sin(0.25 + t * 1.9), math.cos(0.25 + t * 1.9), math.sin(math.radians(a + 12 * math.sin(t * 3 + j))) * math.sin(0.25 + t * 1.9))
            pts.append(on_ell(HC, HR, d, 0.05))
        out.append(K.tube('vein%d' % j, 'heart_vein', 'vn', pts, [0.55, 0.5, 0.45, 0.4, 0.32, 0.22], 5))
    # 青緑の筋（目から肉の上へ走る、目の周りに集める）: 段 3 は長く
    # 段が進むほど筋が増えて長くなる（5 → 7 → 9 本。割れて中の光が漏れ出す）
    L = {1: 1.0, 2: 1.25, 3: 1.6}.get(stage, 1.0)
    angs = (20, 95, 160, 215, 300, 55, 250, 130, 340)[:{1: 5, 2: 7, 3: 9}.get(stage, 5)]
    for j, a in enumerate(angs):
        pts = []
        for i in range(5):
            t = i / 4
            ang = math.radians(a + 14 * math.sin(i * 1.7 + j))
            rr = 0.32 + t * 0.55 * L
            d = K._unit(P(math.cos(ang) * rr, math.sin(ang) * rr + 0.18, -1.0))
            pts.append(on_ell(HC, HR, d, 0.06))
        out.append(K.tube('glow%d' % j, 'heart_vein', 'gl', pts, [0.34, 0.3, 0.26, 0.2, 0.12], 4))
    return out


# ---- 段ごとの組み立て -----------------------------------------------------
def crescent(name, bone, mat, c, ro, mid_deg, depth, n=16, z=(-1.5, 0.3), span=0.92):
    """三日月: 外の円（中心 c・半径 ro）から、同じ半径の円を内へ depth ずらして抜いた形。
    いちばん太い所は mid_deg 度の向き（太さ = depth）、両端は尖る。断面はレンズ（真ん中ほど厚い）。"""
    am = math.radians(mid_deg)
    off = -P(math.cos(am), math.sin(am), 0) * depth   # 抜く円の中心のずれ（太い所の反対へ）
    rings, tips = [], []
    for i in range(n + 1):
        t = -1 + 2 * i / n
        a = am + t * math.pi * 0.5 * span
        u = P(math.cos(a), math.sin(a), 0)
        uo = float(np.dot(u, off))
        s = uo + math.sqrt(max(0.0, uo * uo - float(np.dot(off, off)) + ro * ro))
        wdt = max(0.0, ro - s)
        if i in (0, n):
            tips.append(c + u * (ro - wdt * 0.5))
            continue
        mid = c + u * (ro - wdt * 0.5)
        hw = wdt * 0.5
        zf, zb = z
        th = (zb - zf) * (0.3 + 0.7 * math.cos(t * math.pi * 0.5))
        zc = (zf + zb) * 0.5
        rings.append([mid + u * hw * x + P(0, 0, zc + th * 0.5 * y) for x, y in ((1, 0), (0.55, 1), (-0.55, 1), (-1, 0), (-0.55, -1), (0.55, -1))])
    return K.loft(name, bone, mat, rings, tip0=tips[0], tip1=tips[1])


# 段 1 のフジツボ: (名前の番号, 乗る節, 節の中の位置, 横のずれ)。段 2・3 で節ごと欠片に連れていく
BARNS = ((0, 8, 0.3, 0.2), (1, 8, 0.7, -0.4), (2, 7, 0.45, 0.5), (3, 7, 0.8, -0.2), (4, 6, 0.5, 0.0), (5, 5, 0.25, 0.3))
# 欠片の輪（shard の骨は idle で Y に 1080 度回る。欠片は Y の軸の輪に置き、目の高さを避ける）
#   段 2: 節 5〜7、段 3: 節 3〜4（段 2 の欠片は砕けて真珠の輪になる）
RING = {2: ((5, 215.0, 5.0), (6, 335.0, 25.5), (7, 95.0, 6.5)),
        3: ((3, 275.0, 6.0), (4, 155.0, 25.0))}
RING_R = 19.5
SHARD_SCALE = 0.8   # 欠片は段 1 の節の 0.8 倍（12/06 ユーザーが選んだ。等倍は手前に来ると画面を覆う）


def _barnacle_on(k, i, f, off, spans, v, bone):
    a0, a1 = spans[i]
    th = a0 + (a1 - a0) * f
    u, w = sp_frame(th)
    t = sp_t(th, v)
    s = _sh(v)
    a = s['a'][0] + (s['a'][1] - s['a'][0]) * t
    b = s['b'][0] + (s['b'][1] - s['b'][0]) * t
    c = sp_pt(th, v) + u * (off * a) + w * (-b + 0.2)
    return barnacle('barn%d' % k, bone, c, P(0, 0, -1) + u * 0.35, 0.9 + 0.25 * ((k + 1) % 3) * 0.5, seed=k)


def _cut_glow(name, bone, th, v, side):
    """割れ口の光る部屋: 節の端（角度 th）の断面に沈めた青緑の板。side は -1（節の始め）か +1（終わり）。"""
    u, w = sp_frame(th)
    tan = K._unit(sp_pt(th + 1, v) - sp_pt(th - 1, v))
    t = sp_t(th, v)
    s = _sh(v)
    a = s['a'][0] + (s['a'][1] - s['a'][0]) * t
    b = s['b'][0] + (s['b'][1] - s['b'][0]) * t
    return K.blob(name, bone, 'gl', sp_pt(th, v) + tan * 0.1 * side, [a * 0.62, 0.35, b * 0.62], 6, 3, rot=_basis(tan, u, w))


def _broken_plate(i, spans, v, stage):
    """段 1 の節 i をそのまま（同じ種・同じ大きさ・同じ名前）割って外し、乗っていたフジツボと
    両端の割れ口の光を連れて、0.8 倍にして欠片の輪の位置へ動かす。"""
    a0, a1 = spans[i]
    grp = [plate('plate%d' % i, 'shard', 'sh', a0, a1, v, seed=i)]
    grp.append(_cut_glow('cham%d_0' % i, 'shard', a0, v, -1))
    grp.append(_cut_glow('cham%d_1' % i, 'shard', a1, v, +1))
    for k, pi, f, off in BARNS:
        if pi == i:
            grp.append(_barnacle_on(k, pi, f, off, spans, v, 'shard'))
    _, phi, y = next(r for r in RING[stage] if r[0] == i)
    g = np.mean(grp[0].V, 0)
    R = K.rot_m(0, phi, 0) @ K.rot_m(0, 0, (-14.0, 11.0, -20.0, 9.0)[i % 4])
    T = P(RING_R * math.sin(math.radians(phi)), y, RING_R * math.cos(math.radians(phi)))
    for q in grp:
        q.V = (q.V - g) * SHARD_SCALE @ R.T + T
    return grp


def _plate_smalls(i, bone, spans, v):
    """12/15 second-size shapes of one shell segment: growth ribs over the front and the outer face, a blunt murex horn
    on the outer edge, and two small barnacles beside the old one. Sunk into the segment (no gaps)."""
    out = []
    a0, a1 = spans[i]
    s = _sh(v)

    def ab(th):
        t = sp_t(th, v)
        return s['a'][0] + (s['a'][1] - s['a'][0]) * t, s['b'][0] + (s['b'][1] - s['b'][0]) * t
    nr = 2 if i < 6 else 3
    for j in range(nr):
        f = (j + 0.7) / (nr + 0.4) + 0.05 * _h(i, j, 21)
        lean = 2.2 * _h(i, j, 22)                      # ribs fan a little, never parallel
        pts = []
        for (ux, wy, dth) in ((-0.72, -1.0, -lean), (0.0, -1.03, -lean * 0.4), (0.74, -1.0, 0.0), (1.1, -0.3, lean * 0.5), (1.05, 0.6, lean)):
            th = a0 + (a1 - a0) * f + dth
            a, b = ab(th)
            u, w = sp_frame(th)
            pts.append(sp_pt(th, v) + u * (ux * a) + w * (wy * b))
        r = 0.34 + 0.05 * i
        out.append(K.tube('rib%d_%d' % (i, j), bone, 'sh', pts, [r * 0.7, r, r, r * 1.1, r * 0.7], 4))
    if i >= 2:                                        # horns grow with the shell: none on the two smallest segments
        th = a0 + (a1 - a0) * (0.34 + 0.2 * (i % 2))
        a, b = ab(th)
        u, w = sp_frame(th)
        tn = K._unit(sp_pt(th + 1, v) - sp_pt(th - 1, v))
        L = 1.5 + 0.42 * i
        c = sp_pt(th, v) + u * (a - 0.5) + w * (-0.25 * b)
        out.append(K.tube('horn%d' % i, bone, 'sh', [c, c + u * L * 0.55 - tn * 0.2 * L, c + u * L - tn * 0.62 * L + w * (-0.3)], [0.5 + 0.11 * i, 0.36 + 0.07 * i, 0.0], 5, tip1=True))
    for k, pi, f, off in BARNS:
        if pi != i:
            continue
        for m, (df, do, R) in enumerate(((0.13, 0.3, 0.55), (-0.09, -0.38, 0.42))[:2 - k % 2]):
            th = a0 + (a1 - a0) * min(0.92, max(0.08, f + df))
            a, b = ab(th)
            u, w = sp_frame(th)
            c = sp_pt(th, v) + u * ((off + do) * a * 0.8) + w * (-b + 0.15)
            out.append(barnacle('barn%d_%d' % (k, m), bone if bone == 'shard' else 'barnacle', c, P(0, 0, -1) + u * 0.3, R, seed=k * 3 + m, n=5))
    return out


def smalls(stage, v=None):
    """12/15 the add-on parts of one stage: the shell smalls (they break off with their segment) and the heart smalls:
    two atria and an apex so the pearl flesh is a heart and not a ball, muscle cords on the sides and the back, a few
    barnacles low on the back. The front around the eyes stays calm."""
    v = v or VAR
    spans = plate_spans(v)
    keep = {1: len(spans), 2: 5, 3: 3}[stage]
    out = []
    for i in range(keep):
        out += _plate_smalls(i, 'spiral', spans, v)
    for i, phi, y in RING.get(stage, ()):
        grp = _plate_smalls(i, 'shard', spans, v)
        a0, a1 = spans[i]
        g = np.mean(plate('plate%d' % i, 'shard', 'sh', a0, a1, v, seed=i).V, 0)
        R = K.rot_m(0, phi, 0) @ K.rot_m(0, 0, (-14.0, 11.0, -20.0, 9.0)[i % 4])
        T = P(RING_R * math.sin(math.radians(phi)), y, RING_R * math.cos(math.radians(phi)))
        for q in grp:
            q.V = (q.V - g) * SHARD_SCALE @ R.T + T
        out += grp
    # heart: atria (top back, left one larger), apex (down and a little to one side)
    out.append(K.blob('atrium0', 'heart', 'fl', HC + P(-3.0, 5.0, 2.2), [3.6, 3.0, 3.3], 9, 5))
    out.append(K.blob('atrium1', 'heart', 'fl', HC + P(3.3, 4.6, 1.6), [3.0, 2.6, 2.9], 9, 5))
    out.append(K.tube('apex', 'heart', 'fl', [HC + P(0.4, -3.6, 0.2), HC + P(1.1, -6.6, 0.3), HC + P(2.0, -8.8, 0.5)], [4.6, 2.9, 0.0], 9, tip1=True))
    for j, a in enumerate((68, 122, 250, 304)):       # cords: from the atria down to the apex over the sides and the back
        pts = []
        for i in range(6):
            t = i / 5
            pol = 0.55 + t * 2.1
            az = math.radians(a + 26 * t * (1 if j % 2 else -1) + 8 * math.sin(i * 1.9 + j))
            d = P(math.cos(az) * math.sin(pol), math.cos(pol), math.sin(az) * math.sin(pol))
            pts.append(on_ell(HC, HR, d, -0.15))
        out.append(K.tube('cord%d' % j, 'heart', 'fl', pts, [0.5, 0.78, 0.9, 0.85, 0.7, 0.45], 4, flat=0.7))
    for j, (dx, dy, dz, R) in enumerate(((-0.45, -0.5, 0.75, 0.62), (0.7, -0.3, 0.62, 0.5))):
        d = K._unit(P(dx, dy, dz))
        out.append(barnacle('hbarn%d' % j, 'heart', on_ell(HC, HR, d, -0.1), d, R, seed=40 + j, n=5))
    return out


def front(stage, v=None):
    """12/17 add-on after smalls_hand2. (1) The front of the heart below the eyes was one calm pink face: a coronary
    vessel now runs across it from the upper left down to the apex, with two branches down the lower front.
    (2) The murex horns lay along the shell and could not be seen: the same horn%d names (they replace the old ones),
    twice as long, standing out from the shell and only a little swept back."""
    v = v or VAR
    spans = plate_spans(v)
    keep = {1: len(spans), 2: 5, 3: 3}[stage]
    s = _sh(v)
    out = []
    for i in range(2, keep):
        a0, a1 = spans[i]
        th = a0 + (a1 - a0) * (0.34 + 0.2 * (i % 2))
        t = sp_t(th, v)
        a, b = s['a'][0] + (s['a'][1] - s['a'][0]) * t, s['b'][0] + (s['b'][1] - s['b'][0]) * t
        u, w = sp_frame(th)
        tn = K._unit(sp_pt(th + 1, v) - sp_pt(th - 1, v))
        L = 2.6 + 0.7 * i
        c = sp_pt(th, v) + u * (a - 0.6) + w * (-0.25 * b)
        out.append(K.tube('horn%d' % i, 'spiral', 'sh', [c, c + u * L * 0.5 - tn * 0.12 * L, c + u * L * 0.9 - tn * 0.3 * L + w * (-0.15 * L)],
                          [0.62 + 0.12 * i, 0.42 + 0.08 * i, 0.0], 5, tip1=True))
    route = [(-0.72, -0.02, -0.7), (-0.42, -0.3, -0.85), (-0.05, -0.55, -0.85), (0.3, -0.78, -0.6), (0.42, -0.92, -0.3)]
    pts = [on_ell(HC, HR, P(*d), 0.12) for d in route]
    out.append(K.tube('cor0', 'heart', 'vn', pts, [0.35, 0.55, 0.6, 0.5, 0.3], 5))
    for j, (k, d1, d2) in enumerate(((1, (-0.55, -0.62, -0.62), (-0.48, -0.85, -0.35)), (2, (0.05, -0.8, -0.62), (-0.1, -0.95, -0.3)))):
        bp = [pts[k], on_ell(HC, HR, P(*d1), 0.1), on_ell(HC, HR, P(*d2), 0.05)]
        out.append(K.tube('corb%d' % j, 'heart', 'vn', bp, [0.4, 0.3, 0.15], 5))
    return out


def horns2(stage, v=None):
    """12/18 add-on after front_hand1. The horns still read small even close up: they were shell-pale on the pale
    shell. Same horn%d names (replace front's), coral red, about 1.6x longer and thicker at the root, standing straight
    out; segments 3 and up get a second, shorter horn (hornb%d) further along the plate, so each plate carries a row."""
    v = v or VAR
    spans = plate_spans(v)
    keep = {1: len(spans), 2: 5, 3: 3}[stage]
    s = _sh(v)
    out = []

    def horn(name, i, frac, L, r0):
        a0, a1 = spans[i]
        th = a0 + (a1 - a0) * frac
        t = sp_t(th, v)
        a, b = s['a'][0] + (s['a'][1] - s['a'][0]) * t, s['b'][0] + (s['b'][1] - s['b'][0]) * t
        u, w = sp_frame(th)
        tn = K._unit(sp_pt(th + 1, v) - sp_pt(th - 1, v))
        c = sp_pt(th, v) + u * (a - 0.9) + w * (-0.25 * b)
        out.append(K.tube(name, 'spiral', 'co', [c, c + u * L * 0.5 - tn * 0.1 * L, c + u * L * 0.92 - tn * 0.26 * L + w * (-0.12 * L)],
                          [r0, r0 * 0.62, 0.0], 5, tip1=True))
    for i in range(2, keep):
        horn('horn%d' % i, i, 0.34 + 0.2 * (i % 2), 4.2 + 1.15 * i, 0.85 + 0.15 * i)
        if i >= 3:
            horn('hornb%d' % i, i, 0.78 - 0.2 * (i % 2), 2.6 + 0.6 * i, 0.6 + 0.1 * i)
    return out


def _build_base(v=None, stage=None):
    """段 1 が順に壊れていく: 段 2 は外の節 5〜7 が割れて回り（フジツボごと）、節 8・口・枝は落ちて無い。
    段 3 は内の節 0〜2 だけ残り、節 3〜4 が新たに割れて回る。段 2 の欠片は砕けて真珠の輪になる。
    三日月は段 2 で殻の抜けた側（+X）に出て、段 3 で同じ側のまま大きく白銀になる。
    残る節は段 1 と同じ名前・同じ種（絵も同じになる）。"""
    stage = stage or STAGE
    v = v or VAR
    out = heart_parts(stage)
    spans = plate_spans(v)
    keep = {1: len(spans), 2: 5, 3: 3}[stage]
    for i in range(keep):
        a0, a1 = spans[i]
        out.append(plate('plate%d' % i, 'spiral', 'sh', a0, a1, v, seed=i))
    if stage == 1:
        out += lip(v)
        for k, i, f, off in BARNS:
            out.append(_barnacle_on(k, i, f, off, spans, v, 'barnacle'))
        # 珊瑚の枝: 殻の外の縁から外へ（下の 2 本・横の 1 本）
        for k, (i, f, L, br) in enumerate(((2, 0.5, 5.6, 2), (4, 0.6, 4.4, 1), (7, 0.4, 5.0, 2))):
            a0, a1 = spans[i]
            th = a0 + (a1 - a0) * f
            u, w = sp_frame(th)
            t = sp_t(th, v)
            s = _sh(v)
            a = s['a'][0] + (s['a'][1] - s['a'][0]) * t
            out += coral('frond%d' % k, 'frond', sp_pt(th, v) + u * (a - 0.3), u + P(0, 0, -0.25), L=L, seed=10 + k, branches=br)
        return out
    # 残った殻の割れ口（最後に残る節の先）の光る部屋
    out.append(_cut_glow('cham_end', 'spiral', spans[keep - 1][1], v, +1))
    for i, _, _ in RING[stage]:
        out += _broken_plate(i, spans, v, stage)
    if stage == 2:
        # 青緑の三日月（chamber）: 殻の抜けた右下から横へ
        out.append(crescent('crescent', 'chamber', 'gl', SC, 14.6, -20.0, 3.8, n=18, z=(-1.7, 0.5)))
        return out
    # 段 3: 三日月は段 2 と同じ側のまま大きく（白銀）
    out.append(crescent('crescent', 'chamber', 'gl', SC, 15.4, -20.0, 4.6, n=18, z=(-1.9, 0.6)))
    # 小さな月（moon_crescent）: 冠の後ろの上
    out.append(crescent('moon', 'moon_crescent', 'gl', P(-0.5, 26.0, 3.6), 3.4, 215.0, 1.4, n=10, z=(-0.5, 0.5)))
    # 水の滴の輪（water_drop）: 割れた心臓からこぼれる水。Y の周りに 7 粒、目より下の高さ 8、半径 13.5
    for k in range(7):
        a = 2 * math.pi * (k + 0.5) / 7
        c = P(13.5 * math.cos(a), 8.0 + 0.9 * math.sin(2 * a), 13.5 * math.sin(a))
        out.append(K.blob('drop%d' % k, 'water_drop', 'gl', c, [0.9, 1.5, 0.9], 6, 4, fn=lambda p, d, c=c: p + P(0, 0.9, 0) * max(0.0, d[1]) ** 3))
    # 真珠の輪（orbit）: 段 2 の欠片（節 5〜7）が砕けた殻の粒。殻と同じ色で、割れ目が光る。
    # 目のすぐ上の高さ 19.8、半径 18.5 に 6 粒（orbit は idle で +10 上がり、技で 2 倍になるので高く置かない）
    for k in range(6):
        a = 2 * math.pi * k / 6 + 0.3
        y = 19.8 + (0.6 if k % 2 else -0.6)
        c = P(18.5 * math.cos(a), y, 18.5 * math.sin(a))
        out.append(K.blob('pearl%d' % k, 'orbit', 'sh', c, [1.15, 1.25, 1.0], 6, 4,
                          fn=lambda p, d, k=k: p + d * (0.25 * math.sin(3.0 * math.atan2(d[2], d[0]) + k))))
    return out


def build(v=None, stage=None):
    """The start shape with the 12/15 add-on parts (the canonical .bbmodel lists hold the hand-edited copies)."""
    stage = stage or STAGE
    return _build_base(v, stage) + smalls(stage, v)


def tri_count(F):
    return sum(len(p.tris()) for p in F)


def sil_sheet(out):
    tiles = []
    for v in 'ABC':
        F = build(v, 1)
        row = [K.render(F, yaw, 6, (300, 360), 5.5, VIEW_C, bg=(235, 235, 235, 255), flat=(30, 30, 34)) for yaw in (0, 90)]
        tiles.append(('%s  %d 三角' % (v, tri_count(F)), row))
    sheet = Image.new('RGBA', (610 * 3, 400), (250, 250, 250, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 18)
    for i, (nm, row) in enumerate(tiles):
        d.text((i * 610 + 6, 4), nm, fill=(20, 20, 20), font=font)
        for j, im in enumerate(row):
            sheet.paste(im, (i * 610 + j * 300, 34))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/heart_pet_up/tide_sil_1206.png'))
    elif cmd == 'bb':
        STAGE = int(sys.argv[2])
        F = _build_base(None, STAGE)   # base only: the add-ons come from the hand-edited part files
        K.to_bb(F, skeleton(STAGE), sys.argv[3], name='tide_heart_p%d' % STAGE)
        print('parts', len(F), 'tris', tri_count(F))
    elif cmd == 'part':   # add-on parts of one stage: part <stage> <function> <out>
        STAGE = int(sys.argv[2])
        K.to_bb(globals()[sys.argv[3]](STAGE), skeleton(STAGE), sys.argv[4], name='tide_heart_p%d_%s' % (STAGE, sys.argv[3]))
