# -*- coding: utf-8 -*-
"""岩鯨の心臓 stone_whale_heart_p1〜p3 のメッシュの出発点（12/06、敵の今の水準へ上げる。docs/STYLE.md。道具は lordmesh.py）。

  python -I tools/models/mob/swh_gen.py sil [<出力.png>]          # 段 1 のシルエット 3 案
  python -I tools/models/mob/swh_gen.py bb <段 1-3> <出力.bbmodel> # Blockbench へ（骨の休めの回しを外した世界の座標）
  python -I tools/models/mob/lordmesh.py stone_whale_heart_p1 make <書き出し.bbmodel> <作業>
モチーフ（今の心臓のまま）: 岩鯨の石の板 8 枚の殻に籠もった赤い心臓。板の継ぎ目を琥珀の光が走り、前の裂け目から目が 1 つ覗く。
上に苔の襟と骨の冠、下に石の台と赤い根。段 2 は後ろの板 2 枚が落ち、継ぎ目が割れ目に変わり、冠に骨の棘。
段 3 は殻が鉢だけになり、むき出しの心臓に目が増え、上に骨の弓（鯨の顎の骨）と鎖。
骨の名前・支点・休めの回しは今の geo のまま（板・継ぎ目・鉢は Y の休めの回しで 8 方へ配る）。
Blockbench では回しを外した骨組み（世界の座標）で直し、lordmesh の make が to_rest で回しの前の座標へ戻す。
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
STAGE = 1          # lordmesh が <名前>_p1〜_p3 から入れる
VAR = 'A'          # 段 1 のシルエットの案（sil で比べて選んだもの）


def P(*a):
    return np.array(a, float)


def _geo(stage):
    d = json.loads((GEO / ('stone_whale_heart_p%d_lowpoly.geo.json' % stage)).read_text(encoding='utf-8'))
    return d['minecraft:geometry'][0]['bones']


def rest_skeleton(stage=None):
    """今の geo の骨組み（休めの回しつき）。メッシュ JSON に書く。"""
    out = []
    for b in _geo(stage or STAGE):
        e = {'name': b['name'], 'parent': b.get('parent'), 'pivot': [float(x) for x in b.get('pivot', [0, 0, 0])]}
        if b.get('rotation') and any(abs(float(x)) > 1e-6 for x in b['rotation']):
            e['rotation'] = [float(x) for x in b['rotation']]
        out.append(e)
    return out


def skeleton(stage=None):
    """Blockbench で使う骨組み: 休めの回しを外す（部品は世界の座標のまま見える）。"""
    return [{k: v for k, v in b.items() if k != 'rotation'} for b in rest_skeleton(stage)]


def rot_y(a):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def to_rest(parts, stage=None):
    """世界の座標 → 回しの前の座標（世界 = R (p - 支点) + 支点、lp_whale_heart/common.bone_xf と同じ）。"""
    sk = {b['name']: b for b in rest_skeleton(stage)}
    out = []
    for p in parts:
        b = sk.get(p.bone)
        if b and b.get('rotation'):
            R = rot_y(b['rotation'][1])
            pv = P(*b['pivot'])
            q = p.copy()
            q.V = (p.V - pv) @ R + pv  # R^T (w - pv) + pv
            out.append(q)
        else:
            out.append(p)
    return out


def bone_rot(stage, name):
    for b in rest_skeleton(stage):
        if b['name'] == name:
            return b.get('rotation', [0, 0, 0])[1]
    return 0.0


def wdir(a):
    """休めの回し a 度で前 (-Z) が向く世界の向き。"""
    return rot_y(a) @ P(0, 0, -1)


def _h(i, j, s=0):
    """決まった値の揺らぎ（-1〜1）。"""
    x = math.sin(i * 12.9898 + j * 78.233 + s * 37.719) * 43758.5453
    return (x - math.floor(x)) * 2 - 1


# ---- 殻の形 ----------------------------------------------------------------
Y0, Y1, YC = 2.6, 21.8, 12.4


def r_shell(y, v=None):
    v = v or VAR
    t = (y - Y0) / (Y1 - Y0)
    t = min(max(t, 0.0), 1.0)
    if v == 'B':   # 下が太い壺（重さを下へ）
        return 6.4 + 5.6 * math.sin(math.pi * min(1.0, t * 1.25) * 0.5 + 0.0) * (1.0 - 0.55 * t ** 2.2)
    if v == 'C':   # 上が開いた蕾（板の先が外へ反る）
        return 6.8 + 4.6 * math.sin(math.pi * t) + 2.4 * max(0.0, t - 0.75) * 4
    return 6.6 + 5.2 * math.sin(math.pi * t) ** 0.8   # A 卵


def slab(name, bone, mat, a0, a1, y0, y1, rfun, th=1.6, nu=5, nv=9, chamfer=0.7, rough=0.35, seed=0, cut=None, open_fn=None):
    """曲がった石の板（閉じた塊）。a0〜a1 は世界の角度（度、休めの回しと同じ向き）、y0〜y1 の高さ。
    外の面は縁を面取りし、内の点を揺らして彫った岩の面にする。cut(a, y) が真の所は外へ削らず内へ寄せる。"""
    outer, inner = [], []
    for i in range(nv):
        y = y0 + (y1 - y0) * i / (nv - 1)
        ro, ri = [], []
        for j in range(nu):
            aa0, aa1 = (a0, a1) if open_fn is None else open_fn(y, a0, a1)
            a = aa0 + (aa1 - aa0) * j / (nu - 1)
            d = wdir(a)
            r = rfun(y)
            edge = i in (0, nv - 1) or j in (0, nu - 1)
            dr = -chamfer if edge else rough * _h(i, j, seed)
            ro.append(d * (r + dr) + P(0, y, 0))
            ri.append(d * (r - th) + P(0, y, 0))
        outer.append(ro)
        inner.append(ri)
    V = [p for r in outer for p in r] + [p for r in inner for p in r]
    n = nu * nv
    F = []
    for i in range(nv - 1):
        for j in range(nu - 1):
            a, b, c, d = i * nu + j, i * nu + j + 1, (i + 1) * nu + j + 1, (i + 1) * nu + j
            F.append([a, b, c, d])
            F.append([n + d, n + c, n + b, n + a])
    for i in range(nv - 1):  # 左右の縁
        for j in (0, nu - 1):
            a, d = i * nu + j, (i + 1) * nu + j
            F.append([a, d, n + d, n + a] if j == 0 else [d, a, n + a, n + d])
    for j in range(nu - 1):  # 上下の縁
        for i in (0, nv - 1):
            a, b = i * nu + j, i * nu + j + 1
            F.append([b, a, n + a, n + b] if i == 0 else [a, b, n + b, n + a])
    return K.Part(name, bone, mat, V, F).orient()


def seam(name, bone, a, y0, y1, rfun, seed=0, r=0.55, inset=1.25, skip=None):
    """継ぎ目の光: 板の隙間の奥を、少し折れながら縦に走る筋。"""
    pts, rad = [], []
    n = 9
    knot = 2 + int((_h(0, 6, seed) + 1) * 2.49)   # 光が溜まって太る所（筋ごとに違う高さ、2〜6）
    for i in range(n):
        y = y0 + (y1 - y0) * i / (n - 1)
        if skip and skip[0] < y < skip[1]:
            continue
        aa = a + (2.2 * _h(i, 3, seed) if 0 < i < n - 1 else 0.0)
        pts.append(wdir(aa) * (rfun(y) - inset) + P(0, y, 0))
        # 太さ（12/15）: 両端は細く消え、途中は筋ごとに不揃い、溜まりの所だけ太い（どこも同じ太さの管にしない）
        w = 0.34 if i in (0, n - 1) else (1.5 if i == knot else 0.78 + 0.3 * _h(i, 5, seed))
        rad.append(r * 0.8 * w)
    return K.tube(name, bone, 'gl', pts, rad, 5)


def eye(name, bone, c, fwd, R):
    """目: 赤い肉の瞼の輪に収まった球。painter が前の向きに琥珀の虹彩と縦の瞳を描く。"""
    fwd = K._unit(fwd)
    out = [K.blob(name, bone, 'ey', c, [R, R, R], 10, 6)]
    # 瞼（厚い肉の輪、上が重い）
    u = K._unit(np.cross(fwd, P(0, 1, 0))) if abs(fwd[1]) < 0.9 else P(1, 0, 0)
    w = np.cross(u, fwd)
    pts = []
    for k in range(13):
        ang = 2 * math.pi * k / 12
        pts.append(c + fwd * (R * 0.42) + (u * math.cos(ang) + w * math.sin(ang) * 0.86) * R * 0.98)
    rad = [R * (0.34 if math.sin(2 * math.pi * k / 12) > 0.2 else 0.24) for k in range(13)]
    out.append(K.tube(name + '_lid', bone, 'fl', pts, rad, 5))
    return out


# 段 3 の心臓の脈: (休めの回しの角度, 上下の向き) の折れ線と、点ごとの太さ。0 度 = 前。目は ±37 度前後と真ん中にある
VEINS3 = (
    (((-16, 1.15), (-24, 0.8), (-56, 0.3), (-64, -0.2), (-57, -0.75)), [0.4, 0.62, 0.7, 0.55, 0.3]),   # 左の幹: 上から左の目の外を回って下へ
    (((-56, 0.3), (-71, 0.5), (-80, 0.15)), [0.5, 0.42, 0.24]),                                         # その枝: 左の後ろへ
    (((21, 1.15), (31, 0.82), (59, 0.52), (65, 0.0), (55, -0.32)), [0.4, 0.6, 0.68, 0.52, 0.3]),        # 右の幹: 上から右の目の外へ
    (((65, 0.0), (75, -0.42), (70, -0.95)), [0.48, 0.4, 0.22]),                                         # その枝: 右の下へ
    (((-2, -0.66), (7, -0.9), (16, -1.2), (11, -1.5)), [0.3, 0.5, 0.46, 0.26]),                         # 大きい目の下: 心尖へ下りる短い脈
    (((2, 1.3), (-5, 0.95), (-1, 0.66)), [0.5, 0.42, 0.24]),                                            # 大きい目の上: 大動脈の根から目へ
    (((158, 1.0), (170, 0.6), (196, 0.2), (204, -0.4), (192, -0.9)), [0.4, 0.6, 0.68, 0.5, 0.3]),          # back trunk (the back of the heart was bare)
    (((196, 0.2), (214, 0.45), (226, 0.1)), [0.48, 0.4, 0.22]),                                         # its branch
    (((122, 0.95), (112, 0.45), (126, -0.15), (114, -0.8)), [0.36, 0.54, 0.5, 0.26]),                    # 12/15b flank vein (heart's left-back)
    (((240, 0.9), (251, 0.35), (237, -0.25), (247, -0.85)), [0.36, 0.54, 0.5, 0.26]),                     # 12/15b flank vein (right-back)
)


def on_ell(c, R, d, out=0.25):
    """楕円体（中心 c・半径 R）の面の上で、向き d の点（少し外へ）。"""
    d = K._unit(d)
    t = 1.0 / math.sqrt(sum((d[i] / R[i]) ** 2 for i in range(3)))
    return c + d * (t + out)


def root(name, bone, a, seed=0):
    """赤い根: 台から地を這って外へ。先は骨の爪。"""
    d = wdir(a)
    s = wdir(a + 90)
    pts = [d * 5.6 + P(0, 2.2, 0), d * 8.0 + s * 0.8 * _h(1, 2, seed) + P(0, 1.2, 0), d * 10.4 + s * 1.2 * _h(2, 2, seed) + P(0, 0.6, 0), d * 12.4 + P(0, 0.45, 0)]
    out = [K.tube(name, bone, 'fl', pts, [1.5, 1.15, 0.8, 0.5], 6, flat=0.7)]
    out.append(K.tube(name + '_claw', bone, 'bo', [d * 12.0 + P(0, 0.5, 0), d * 13.6 + P(0, 0.35, 0)], [0.55, 0.0], 5, tip1=True))
    return out


# ---- 段ごとの組み立て -----------------------------------------------------
OPEN = 13.0  # 前の裂け目の開き（度、上下の中ほどで最大）
GAP = 4.0  # 継ぎ目の両側の板の隙間（度）


def crown(stage):
    out = []
    # 苔の載った石の襟（16 角を面取り）
    rings = []
    for y, r in ((20.6, 6.6), (21.2, 8.1), (22.8, 8.2), (23.6, 7.0), (23.8, 5.6)):
        rings.append([P(math.cos(2 * math.pi * k / 16) * r, y, math.sin(2 * math.pi * k / 16) * r) for k in range(16)])
    out.append(K.loft('collar', 'crown', 'st', rings))
    # 苔の縁（上の唇に垂れる房）
    for k in range(7):
        a = k * 360 / 7 + 11
        d = wdir(a)
        out.append(K.blob('moss%d' % k, 'crown', 'mo', d * 7.6 + P(0, 23.0, 0), [2.0, 0.9, 2.0], 6, 3, rot=rot_y(a)))
    # 骨の冠: 鯨の椎骨の円盤と 4 本の突起
    out.append(K.blob('vert', 'crown', 'bo', P(0, 24.9, 0), [4.8, 1.7, 4.8], 10, 4))
    for k in range(5):  # 椎骨の横の翼: 低く外へ寝る 5 枚（耳に見せない）
        a = 36 + 72 * k
        d = wdir(a)
        out.append(K.tube('vproc%d' % k, 'crown', 'bo', [d * 3.6 + P(0, 25.2, 0), d * 6.2 + P(0, 25.6, 0), d * 8.0 + P(0, 25.0, 0)], [1.0, 0.7, 0.0], 5, flat=0.5, tip1=True))
    out.append(K.tube('vknob', 'crown', 'bo', [P(0, 26.0, 0.6), P(0, 27.6, 1.2), P(0, 28.4, 2.2)], [1.6, 1.1, 0.0], 6, tip1=True))  # 後ろへ傾く棘突起
    if stage == 2:
        for k in range(7):  # 骨の棘（冠から割れて伸びる、長さ違い）
            a = k * 360 / 7 + 30
            d = wdir(a)
            L = 3.6 + 2.2 * (k % 3)
            out.append(K.tube('spk%d' % k, 'spikes', 'bo', [d * 5.4 + P(0, 22.6, 0), d * 6.6 + P(0, 23.6, 0), d * (7.2 + L * 0.25) + P(0, 24.0 + L * 0.7, 0), d * (7.6 + L * 0.35) + P(0, 24.6 + L, 0)], [1.2, 1.05, 0.6, 0.0], 5, tip1=True))
    return out


def base_and_roots():
    out = []
    rings = []
    for y, r in ((0.0, 8.2), (0.9, 8.6), (2.0, 7.6), (3.2, 6.2), (3.6, 4.0)):
        rings.append([P(math.cos(2 * math.pi * k / 12) * r, y, math.sin(2 * math.pi * k / 12) * r) for k in range(12)])
    out.append(K.loft('pedestal', 'base', 'st', rings))
    for k in range(6):
        out += root('root%d' % k, 'tendrils', k * 60 + 30, seed=k)
    return out


def smalls(stage, rf=None):
    """12/15c second-size shapes: whale-bone staples that pin the plates across the seams, and small rock knobs on the plates.
    Stage 1 whole staples / stage 2 snapped stubs / stage 3 short stubs on the bowl. Each belongs to one plate bone."""
    rf = rf or (lambda y: r_shell(y, VAR))  # noqa: E731
    out = []

    def at(a, y, dr):
        return wdir(a) * (rf(y) + dr) + P(0, y, 0)
    names = ['plate_%d' % k for k in range(8)] if stage in (1, 2) else ['bowl_%d' % k for k in range(8)]
    gone = (4, 5) if stage == 2 else ()
    for k, bn in enumerate(names):
        if k in gone:
            continue
        a = bone_rot(stage, bn)
        edge = a + 22.5                                     # the seam on this plate's far edge
        front = abs(((edge + 180) % 360) - 180) < 1.0       # the front slit keeps the eye clear
        if stage == 2:                                      # stage 2 puts its stub on the seam on side sd
            front = abs(((a + (22.5 if k % 2 else -22.5) + 180) % 360) - 180) < 1.0
        if stage == 1 and not front:
            for j, y in enumerate((Y0 + 5.2 + 1.6 * _h(k, 3, 5), Y0 + 13.4 + 1.8 * _h(k, 4, 5))):
                if _h(k, j, 7) < 0.22:
                    continue
                tl = (_h(k, j, 8) - 0.5) * 1.6               # staples sit a little crooked
                pts = [at(edge - 10.5, y - tl, -0.7), at(edge - 8.5, y - tl * 0.6, 0.85), at(edge, y, 1.15), at(edge + 8.5, y + tl * 0.6, 0.85), at(edge + 10.5, y + tl, -0.7)]
                out.append(K.tube('staple%d_%d' % (k, j), bn, 'bo', pts, [0.5, 0.56, 0.5, 0.56, 0.5], 5))
        elif stage == 2 and not front:
            y = Y0 + 6.0 + 8.0 * _h(k, 5, 5)
            sd = 1 if k % 2 else -1
            ed = a + sd * 22.5
            pts = [at(ed - sd * 10.5, y, -0.7), at(ed - sd * 8.5, y + 0.3, 0.9), at(ed - sd * 3.5, y + 0.9, 1.7 + _h(k, 6, 5))]
            out.append(K.tube('staple%d_0' % k, bn, 'bo', pts, [0.5, 0.56, 0.3], 5))
        elif stage == 3 and k % 2 == 0:
            y = 7.2 + 1.2 * _h(k, 7, 5)
            pts = [at(edge - 10.5, y, -0.7), at(edge - 8.5, y + 0.3, 0.8), at(edge - 5.0, y + 1.0, 1.4)]
            out.append(K.tube('staple%d_0' % k, bn, 'bo', pts, [0.5, 0.54, 0.3], 5))
        # rock knobs: one big and one small per plate (one per bowl piece), never on the same course
        top = Y1 if stage in (1, 2) else 9.4
        for j in range(2 if stage in (1, 2) else 1):
            da = (-11.0, 9.0)[j] + 5.0 * (_h(k, j, 11) - 0.5)
            y = Y0 + (0.3, 0.68)[(j + k) % 2] * (top - Y0) + 1.5 * (_h(k, j, 12) - 0.5)
            if k in (1, 2) and stage in (1, 2) and abs(y - YC) < 7.5:
                y = Y1 - 3.4 - j                              # keep clear of the eye slit on the two front plates
            s = (1.9, 1.3)[j] * (0.85 + 0.4 * _h(k, j, 13))
            out.append(K.blob('knob%d_%d' % (k, j), bn, 'st', at(a + da, y, -0.55 * s), [s, s * 0.8, s], 6, 4))
    return out



def jaws(stage):
    """12/15d the outline of stages 1-2 was a ball: the two whale jaw bones that carry the chains in stage 3 already
    clasp the shell here.
    12/17 the loop from the collar down to the base read as the handles of an urn (outline sheet: A hugging the shell =
    a ball again, C a jaw round the waist = no change, B tusks = picked): each jaw now rises from a hinge knob at the
    base, bows out past the shell and ends in a free tip above the collar, so the outline is two crescents, not a loop.
    Stage 2: the +X jaw is snapped at the shoulder (jagged stump) and its tip hangs loose beside it."""
    out = []
    pts_all = [P(10.2, 4.6, 0.6), P(13.6, 9.5, 0.4), P(14.8, 15.0, 0.0), P(13.6, 20.6, -0.6), P(11.0, 25.2, -1.2), P(7.6, 28.4, -1.6)]
    rad = [1.0, 1.15, 1.1, 0.95, 0.65, 0.0]
    for k, sd in ((0, 1), (1, -1)):
        pts = [p * P(sd, 1, 1) for p in pts_all]
        if stage == 2 and sd > 0:
            # snapped just above the widest point: the stump ends in a broken face, the lost tip floats beside it
            stump = pts[:3] + [P(14.2, 18.4, -0.3)]
            out.append(K.tube('jawc%d' % k, 'crown', 'bo', stump, [1.0, 1.15, 1.1, 1.0], 7, flat=1.5, up=(0, 0, 1)))
            out.append(K.tube('jawc%d_chip' % k, 'crown', 'bo', [P(14.0, 18.6, -0.3), P(13.6, 19.5, -0.5)], [0.75, 0.0], 5, flat=1.3, up=(0, 0, 1), tip1=True))
            tip = [P(16.6, 21.6, -1.4), P(15.4, 25.6, -2.0), P(13.0, 28.6, -2.4)]
            out.append(K.tube('jawt%d' % k, 'crown', 'bo', tip, [0.85, 0.55, 0.0], 6, flat=1.4, up=(0, 0, 1), tip1=True))
        else:
            out.append(K.tube('jawc%d' % k, 'crown', 'bo', pts, rad, 7, flat=1.5, up=(0, 0, 1), tip1=True))
        # the hinge knob where the jaw is seated in the base ring
        out.append(K.blob('jawk%d' % k, 'crown', 'bo', P(sd * 10.0, 4.4, 0.6), [2.0, 1.6, 1.9], 7, 4))
    return out


def _build_base(v=None, stage=None):
    stage = stage or STAGE
    v = v or VAR
    rf = lambda y: r_shell(y, v)  # noqa: E731
    out = []
    if stage in (1, 2):
        gone = (4, 5) if stage == 2 else ()
        for k in range(8):
            bn = 'plate_%d' % k
            a = bone_rot(stage, bn)
            if k in gone:
                continue
            a0, a1 = a - 22.5 + GAP, a + 22.5 - GAP
            of = None
            if k in (1, 2):  # 前の裂け目（seam_2 = 前 = 0 度）を目の分だけレンズ形に開く
                sd = 1 if k == 1 else -1

                def of(y, b0, b1, sd=sd):
                    t = (y - (Y0 + 3.5)) / 13.0
                    w = OPEN * math.sin(math.pi * t) if 0 < t < 1 else 0.0
                    return (b0, b1 - w) if sd > 0 else (b0 + w, b1)
            out.append(slab('plate%d' % k, bn, 'st', a0, a1, Y0, Y1, rf, seed=k, open_fn=of, nv=11))
        # 前の裂け目: 板 1・2 の前側の縁に重ねる厚い唇（裂けた岩の縁）
        for k, sd in ((1, 1), (2, -1)):
            bn = 'plate_%d' % k
            a = bone_rot(stage, bn) + sd * (22.5 - GAP)
            pts = [wdir(a - sd * OPEN * math.sin(math.pi * t)) * (rf(Y0 + 3.5 + t * 13) - 0.5) + P(0, Y0 + 3.5 + t * 13, 0) for t in np.linspace(0, 1, 9)]
            out.append(K.tube('lip%d' % k, bn, 'st', pts, [0.5, 0.8, 1.0, 1.1, 1.15, 1.1, 1.0, 0.8, 0.5], 6))
        # 継ぎ目の光（段 1）/ 割れ目（段 2: 継ぎ目の骨は空、crack_* が光る）
        for k in range(8):
            a = (k - 2) * 45.0
            if stage == 1:
                skip = (Y0 + 4.5, Y0 + 15.5) if k == 2 else None
                out.append(seam('seam%d' % k, 'seam_%d' % k, a, Y0 + 0.6, Y1 - 0.6, rf, seed=k, skip=skip))
        if stage == 2:
            for k in (0, 1, 2, 3, 7):
                a = (k - 2) * 45.0
                skip = (Y0 + 4.5, Y0 + 15.5) if k == 2 else None
                out.append(seam('crack%d' % k, 'crack_%d' % k, a, Y0 + 0.6, Y1 - 0.6, rf, seed=k + 10, r=0.75, skip=skip))
        # 中の心臓（暗い肉）と前の目
        FR = [rf(YC) - 2.0, (Y1 - Y0) * 0.5 - 1.2, rf(YC) - 2.0]
        rings = []  # 殻の内の形に沿う肉（殻の外へはみ出さない）
        for y in np.linspace(Y0 + 0.8, Y1 - 0.8, 9):
            r = max(1.0, rf(y) - 1.15)  # 板の内の面（r - 1.6）と継ぎ目が沈む太さ
            rings.append([P(math.cos(2 * math.pi * k / 14) * r, y, math.sin(2 * math.pi * k / 14) * r) for k in range(14)])
        out.append(K.loft('flesh', 'heart', 'fl', rings))
        ec = wdir(0) * (rf(YC) - 0.9) + P(0, YC + 0.4, 0)  # Blockbench で前へ 0.7 出した位置
        out += eye('eye0', 'heart', ec, wdir(0) + P(0, 0.08, 0), 3.1)
        if stage == 2:  # 後ろの開いた所から見える脈（体の線に沿った暗い血管、光らない）
            for j in range(3):  # 幹の脈 3 本（下から上へ緩く曲がる）と、それぞれから斜めに分かれる枝
                a = 135 + (j - 1) * 20
                ys = [Y0 + 2.5 + i * 3.6 for i in range(5)]
                pts = [wdir(a + 3.0 * math.sin(i * 1.3 + j)) * (rf(y) - 1.0) + P(0, y, 0) for i, y in enumerate(ys)]
                out.append(K.tube('vein%d' % j, 'heart_veins', 'vn', pts, [0.75, 0.7, 0.62, 0.5, 0.35], 5))
                sd = 1 if j % 2 else -1
                bys = [ys[2], ys[2] + 2.2, ys[2] + 3.8]
                bpts = [wdir(a + sd * (0 + 4.5 * t)) * (rf(y) - 1.0) + P(0, y, 0) for t, y in zip((0, 1, 2), bys)]
                out.append(K.tube('veinb%d' % j, 'heart_veins', 'vn', bpts, [0.5, 0.4, 0.25], 5))
        out += crown(stage)
    else:  # 段 3: 鉢・むき出しの心臓・骨の弓と鎖
        yb = 10.2
        for k in range(8):
            bn = 'bowl_%d' % k
            a = bone_rot(3, bn)
            out.append(slab('bowl%d' % k, bn, 'st', a - 22.5 + GAP, a + 22.5 - GAP, Y0, yb + 0.6 * _h(k, 1, 9), rf, seed=k + 20))
            out.append(seam('bseam%d' % k, 'bowl_seam_%d' % k, (k - 2) * 45.0, Y0 + 0.6, yb - 0.8, rf, seed=k + 30))
        # 心臓: 下へ尖る心室・上の左右の心房・後ろへ反る大動脈（卵に見せない）
        VC, VR = P(0, 13.2, -0.5), np.array([7.8, 8.2, 7.0])

        def ventricle(p, d):
            t = (p[1] - VC[1]) / VR[1]  # -1 下 〜 1 上
            k = 1.0 - 0.42 * max(0.0, -t) ** 1.4  # 下ほど細く（心尖）
            q = VC + (p - VC) * np.array([k, 1.0, k])
            q = q + np.array([-1.6, 0, 0]) * max(0.0, -t) ** 2  # 心尖は少し左へ
            return q + d * (0.45 * _h(int(p[0] * 2), int(p[1] * 2), int(p[2] * 2)))
        out.append(K.blob('flesh', 'heart', 'fl', VC, VR, 14, 8, fn=ventricle))
        for k, (x, y, z, r) in enumerate(((-3.8, 19.4, 0.8, 4.4), (3.6, 19.8, 0.4, 4.0))):
            out.append(K.blob('atrium%d' % k, 'heart', 'fl', P(x, y, z), [r, r * 0.86, r * 0.95], 10, 6))
        out.append(K.tube('aorta', 'heart', 'fl', [P(0.6, 19.0, 0.6), P(0.8, 24.0, 0.6), P(-0.6, 26.8, 2.0), P(-3.4, 27.0, 3.4), P(-5.2, 25.0, 3.8)], [2.6, 2.4, 2.1, 1.8, 1.4], 8))
        out.append(K.tube('pulm', 'heart', 'fl', [P(2.4, 18.6, -1.4), P(3.4, 23.0, -1.8), P(5.6, 24.4, -1.0)], [1.8, 1.6, 1.2], 7))
        # 目: 前の大きな 1 つ（core）と、心室と心房に小さな 4 つ
        for j, (dx, dy, R) in enumerate(((-5.0, 3.2, 1.5), (4.8, 2.4, 1.7), (4.6, -3.2, 1.3), (-4.0, -4.2, 1.2))):
            dd = K._unit(P(dx, dy, -6.0))
            cc = on_ell(VC, VR, dd, -0.3)
            out += eye('eye%d' % (j + 1), 'heart', cc, dd, R)
        big = P(-1.5, 13.5, -4.0)
        out += eye('eye0', 'core', big + P(0, 0, -3.4), P(0, 0.05, -1), 2.6)
        # 心臓の脈（光らない暗い管）
        # 12/15: 等間隔の縦の 6 本は縞に見えたので、目をよけて斜めに走る幹 2 本・その枝 2 本・短い 2 本にした
        flv = np.concatenate([np.asarray(q.V, float) for q in out if q.mat == 'fl' and q.bone == 'heart'])
        hc = P(0, 15.0, -0.5)

        def on_flesh(a, yy):
            # the back of the heart is the atria and the aorta root, not the ellipsoid: sit on the outermost flesh vertex near this direction
            d = K._unit(wdir(a) + P(0, yy, 0))
            rel = flv - hc
            along = rel @ d
            near = np.linalg.norm(rel - np.outer(along, d), axis=1) < 1.7
            return hc + d * ((float(along[near].max()) if near.any() else 8.0) + 0.7)   # +0.7: stand proud of the flesh like the front veins

        for j, (way, rad) in enumerate(VEINS3):
            if j >= 6:
                pts = [on_flesh(a, yy) for a, yy in way]
            else:
                pts = [on_ell(hc, [8.0, 9.6, 7.4], wdir(a) + P(0, yy, 0), 0.0) for a, yy in way]
            out.append(K.tube('vein%d' % j, 'heart_veins', 'vn', pts, rad, 5))
        # 骨の弓（鯨の顎の骨）: 鎖と一緒に chains の骨（旧のまま）。左右の 2 本を頂で組む
        for k, sd in ((0, 1), (1, -1)):
            pts = [P(sd * 0.0, 28.6, 0), P(sd * 5.0, 28.2, 0), P(sd * 9.6, 26.4, 0), P(sd * 12.6, 22.8, 0), P(sd * 13.4, 18.6, 0)]
            out.append(K.tube('jaw%d' % k, 'chains', 'bo', pts, [1.5, 1.6, 1.5, 1.3, 1.0], 7, flat=0.6, up=(0, 0, 1)))
        # 殻の欠片: 落ちた板の破片が鉢の左右を回る（shard_0 = -90 度・shard_1 = 90 度、継ぎ目の光の名残を縁に）
        for k in (0, 1):
            a = bone_rot(3, 'shard_%d' % k)
            out.append(slab('shardp%d' % k, 'shard_%d' % k, 'st', a - 13, a + 11, 7.0, 15.2, lambda y: 13.4 + 0.25 * (y - 7.0), th=1.4, nu=4, nv=5, seed=40 + k))
            pts = [wdir(a - 13.5) * (13.0 + 0.25 * (y - 7.0)) + P(0, y, 0) for y in np.linspace(7.6, 14.6, 5)]
            out.append(K.tube('shardg%d' % k, 'shard_%d' % k, 'gl', pts, 0.4, 5))
        # 鎖（弓の先から鉢の縁へ）
        for sd in (-1, 1):
            for i in range(5):
                c = P(sd * 13.2, 17.4 - i * 1.7, 0)
                ring = [c + (P(0, math.sin(2 * math.pi * t / 8) * 0.9, 0) + (P(0.55, 0, 0) if i % 2 else P(0, 0, 0.55)) * math.cos(2 * math.pi * t / 8)) for t in range(9)]
                out.append(K.tube('chain%d%d' % (sd > 0, i), 'chains', 'ir', ring, 0.28, 4))
    out += base_and_roots()
    return out


def build(v=None, stage=None):
    """The start shape with the 12/15 add-on parts (the canonical .bbmodel lists hold the hand-edited copies)."""
    stage = stage or STAGE
    return _build_base(v, stage) + smalls(stage) + (jaws(stage) if stage in (1, 2) else [])


def tri_count(F):
    return sum(len(p.tris()) for p in F)


def sil_sheet(out):
    tiles = []
    for v in 'ABC':
        F = build(v, 1)
        row = [K.render(F, yaw, 6, (300, 360), 6.0, VIEW_C, bg=(235, 235, 235, 255), flat=(30, 30, 34)) for yaw in (0, 90)]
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
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/heart_pet_up/swh_sil_1206.png'))
    elif cmd == 'bb':
        st = int(sys.argv[2])
        STAGE = st
        F = _build_base(None, st)   # base only: the add-ons come from the hand-edited part files
        K.to_bb(F, skeleton(st), sys.argv[3], name='stone_whale_heart_p%d' % st)
        print('parts', len(F), 'tris', tri_count(F))
    elif cmd == 'part':   # one group of parts as an add-on .bbmodel: part <stage> <function> <out>
        st = int(sys.argv[2])
        STAGE = st
        K.to_bb(globals()[sys.argv[3]](st), skeleton(st), sys.argv[4], name='stone_whale_heart_p%d_%s' % (st, sys.argv[3]))
