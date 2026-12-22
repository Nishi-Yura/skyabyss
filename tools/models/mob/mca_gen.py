# -*- coding: utf-8 -*-
"""乗り物「幌の荷車」mount_carriage のメッシュの出発点（12/23 作り直し。道具は petkit.py・pets.py）。
2 頭立ての幌馬車。太い脚に飾り毛のある荷馬（鹿毛と青鹿毛）、朱の首輪と鈴。荷台は板張りで、幌は骨に張った布がたるみ、裾が波形。
後ろに革の旅行鞄、左に水樽、右に巻いた敷物。御者台の両脇に灯り。
御者台の上面は y 32.0（MountLook.seat 1.938）、客の腰掛けの上面は y 21。前は -Z。骨: root / cart / wheel_* / a_*（+x の馬）・b_*。"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402
import petkit as T  # noqa: E402
from mef_gen import lock  # noqa: E402

NAME, VIEW_C, STAGE, SEAT_TOP, P = 'mount_carriage', (0, 22, 0), 1, 32.0, T.P
HB = T.Body([(-35.2, 2.6, 29.4, 22.4), (-33.6, 4.6, 31.0, 19.8), (-30.0, 5.7, 31.4, 18.2), (-25.0, 5.7, 30.4, 18.2), (-19.0, 5.8, 29.8, 18.0), (-14.0, 5.9, 31.0, 19.0),
             (-10.4, 5.5, 31.4, 20.4), (-7.8, 3.9, 30.2, 22.6), (-6.6, 1.8, 28.4, 25.0)])


def skeleton(stage=None):
    return T.skeleton(NAME)


def beam(name, bone, mat, p0, p1, w, h, up=(0, 1, 0)):
    """角材: p0→p1 の向きに、高さ h（up 側）・幅 w の四角い断面。"""
    r = h / 2 / math.sqrt(0.5)
    return K.tube(name, bone, mat, [P(*p0), P(*p1)], [r, r], 4, flat=w / h, phase=math.pi / 4, up=up)


def arc(t, lift=0.0):
    """幌の断面。t 0..1 = 右の裾 → 頂 → 左の裾"""
    a = math.pi * (1 - t)
    c, s = math.cos(a), math.sin(a)
    x = (13.2 + lift) * np.sign(c) * abs(c) ** .72
    return x, 29.4 + (15.2 + lift) * abs(s) ** .72


def cart_parts():
    out = [beam('floor', 'cart', 'wd', (0, 15.4, 2.4), (0, 15.4, 40.2), 24.6, 2.6)]
    for s in (-1, 1):
        sd = 'l' if s > 0 else 'r'
        out.append(beam('sill_' + sd, 'cart', 'dk', (11.4 * s, 13.8, 1.6), (11.4 * s, 13.8, 41.0), 2.2, 2.0))
        for i, (y, x) in enumerate(((18.2, 12.4), (21.0, 12.8), (23.8, 13.2))):          # 横板 3 枚（上ほど外へ開く）
            e = .5 * ((i * 2 + (s > 0)) % 3 - 1)
            out.append(beam('side_%s%d' % (sd, i), 'cart', 'wd', (x * s, y, 4.2 - e), (x * s, y, 40.4 + e), 1.3, 2.7))
        for k, z in enumerate((7.0, 17.4, 28.0, 38.6)):                                   # 外の柱
            out.append(beam('stake_%s%d' % (sd, k), 'cart', 'dk', (13.2 * s, 14.6, z), (14.2 * s, 26.8, z), 1.4, 1.7, up=(0, 0, 1)))
        out.append(beam('rail_' + sd, 'cart', 'dk', (13.8 * s, 26.2, 3.6), (13.8 * s, 26.2, 41.2), 2.2, 1.5))
    for i, y in enumerate((18.2, 21.0, 23.8)):
        out.append(beam('back_%d' % i, 'cart', 'wd', (-12.8, y, 40.2), (12.8, y, 40.2), 1.3, 2.7))
        out.append(beam('front_%d' % i, 'cart', 'wd', (-12.8, y, 4.6), (12.8, y, 4.6), 1.3, 2.7))
    for s in (-1, 1):
        for z, nm in ((40.9, 'b'), (3.9, 'f')):
            out.append(beam('hinge_%s%d' % (nm, s > 0), 'cart', 'ir', (7.0 * s, 15.4, z), (7.0 * s, 25.6, z), 1.5, .8, up=(0, 0, 1)))
    out.append(beam('rail_b', 'cart', 'dk', (-13.8, 26.2, 40.6), (13.8, 26.2, 40.6), 2.2, 1.5))
    # 御者台の足もとの反った板
    out.append(T.limb('dash', 'cart', 'wd', [(P(0, 15.6, 2.8), 11.6, .8), (P(0, 19.6, -.2), 11.8, .8), (P(0, 24.4, -1.4), 11.4, .7)], 8))
    # 轅・頸木・引き綱・車軸
    out.append(T.limb('tongue', 'cart', 'dk', [(P(0, 14.2, 6.0), 1.2, 1.2), (P(0, 15.0, -8.0), 1.15, 1.15), (P(0, 18.6, -22.0), 1.0, 1.0), (P(0, 23.4, -37.4), .85, .85)], 7, tip1=.9))
    out.append(T.limb('yoke', 'cart', 'dk', [(P(-14.0, 23.0, -36.8), .6, .6), (P(-8.8, 23.8, -37.0), .85, .85), (P(0, 23.2, -36.8), 1.0, 1.0), (P(8.8, 23.8, -37.0), .85, .85), (P(14.0, 23.0, -36.8), .6, .6)], 7, side=(0, 0, 1)))
    out.append(T.limb('tree', 'cart', 'dk', [(P(-14.6, 14.6, -1.6), .6, .6), (P(0, 14.9, -1.8), 1.0, 1.0), (P(14.6, 14.6, -1.6), .6, .6)], 7, side=(0, 0, 1)))
    for i, x in enumerate((-14.2, -3.2, 3.2, 14.2)):
        out.append(T.limb('trace_%d' % i, 'cart', 'hn', [(P(x, 14.8, -1.8), .3, .5), (P(x, 19.2, -9.0), .3, .5), (P(x + .3 * np.sign(x), 24.6, -31.0), .3, .5)], 5))
    for z, y, n in ((6.0, 8.0, 'f'), (33.0, 10.0, 'b')):
        out.append(T.limb('axle_' + n, 'cart', 'ir', [(P(-17.8, y, z), .9, .9), (P(17.8, y, z), .9, .9)], 7, side=(0, 1, 0)))
        out.append(T.limb('spring_' + n, 'cart', 'dk', [(P(-9.0, 13.6, z), .7, 1.4), (P(0, y + .6, z), 1.1, 1.7), (P(9.0, 13.6, z), .7, 1.4)], 6, side=(0, 1, 0)))
    # 御者台
    out.append(T.limb('bench', 'cart', 'le', [(P(-8.6, SEAT_TOP - 1.2, 9.6), .9, 3.4), (P(-6.4, SEAT_TOP - .9, 9.6), 1.2, 4.0), (P(0, SEAT_TOP - 1.0, 9.6), 1.0, 4.0), (P(6.4, SEAT_TOP - .9, 9.6), 1.2, 4.0), (P(8.6, SEAT_TOP - 1.2, 9.6), .9, 3.4)], 10, side=(0, 1, 0)))
    out.append(beam('benchbox', 'cart', 'wd', (-8.2, 28.4, 10.0), (8.2, 28.4, 10.0), 7.0, 4.0))
    out.append(T.limb('backrest', 'cart', 'wd', [(P(-8.6, 35.0, 13.8), 2.0, .6), (P(0, 36.2, 14.2), 3.0, .7), (P(8.6, 35.0, 13.8), 2.0, .6)], 8, side=(0, 1, 0)))
    for s in (-1, 1):
        out.append(beam('benchleg_%d' % (s > 0), 'cart', 'dk', (7.6 * s, 16.0, 11.0), (7.6 * s, 35.0, 13.4), 1.4, 1.4, up=(0, 0, 1)))
    # 幌: 骨 4 本と、たるむ布、波形の裾
    na, nz = 14, 9
    Z = np.linspace(16.4, 40.0, nz)
    outp, inn = [], []
    for i, z in enumerate(Z):
        sag = -.75 * (i % 2)
        for j in range(na + 1):
            t = j / na
            x, y = arc(t, sag * math.sin(math.pi * t) if 0 < t < 1 else 0)
            if j in (0, na):
                y += (-1.5 if i % 2 else .5)
            x2, y2 = arc(t, sag - .8)
            outp.append(P(x, y, z))
            inn.append(P(x2, y if j in (0, na) else y2, z))
    out.append(T._slab('canopy', 'cart', 'cv', outp, inn, nz, na + 1))
    for k, z in enumerate((17.4, 22.4, 28.2, 34.1, 39.0)):
        pts = [P(*arc(t, -1.1), z) for t in np.linspace(.0, 1, 9)]
        pts[0], pts[-1] = P(-13.0, 25.8, z), P(13.0, 25.8, z)
        out.append(K.tube('hoop_%d' % k, 'cart', 'dk', pts, [.55] * 9, 4))
    # 客の腰掛け
    for i, z in enumerate((19.9, 27.9, 35.5)):
        out.append(T.limb('seat_%d' % i, 'cart', 'le', [(P(-10.6, 20.0, z), .9, 1.9), (P(0, 20.1, z), 1.0, 2.2), (P(10.6, 20.0, z), .9, 1.9)], 8, side=(0, 1, 0)))
        out.append(beam('seatbox_%d' % i, 'cart', 'dk', (-10.0, 17.8, z), (10.0, 17.8, z), 2.6, 2.8))
    # 後ろの旅行鞄と革帯
    out.append(T.limb('trunk', 'cart', 'le', [(P(-8.0, 20.0, 43.4), 3.6, 2.6), (P(8.0, 20.0, 43.4), 3.6, 2.6)], 8, side=(0, 1, 0), phase=math.pi / 8))
    for i, x in enumerate((-5.0, 5.0)):
        out.append(T.limb('tstrap_%d' % i, 'cart', 'me', [(P(x - .6, 20.0, 43.4), 3.85, 2.85), (P(x + .6, 20.0, 43.4), 3.85, 2.85)], 8, side=(0, 1, 0), phase=math.pi / 8))
    out.append(beam('shelf', 'cart', 'dk', (-9.6, 15.9, 43.2), (9.6, 15.9, 43.2), 5.4, 1.2))
    out.append(K.blob('lock', 'cart', 'me', P(0, 20.2, 46.0), [.9, 1.1, .5], 6, 4))
    # 左の水樽と右の巻いた敷物
    c = P(17.0, 19.6, 18.6)
    out.append(T.limb('barrel', 'cart', 'wd', [(c + P(0, 4.6, 0), 2.5, 2.5), (c + P(0, 2.0, 0), 3.2, 3.2), (c + P(0, -2.0, 0), 3.2, 3.2), (c + P(0, -4.6, 0), 2.5, 2.5)], 12))
    for i, (y, r) in enumerate(((3.2, 3.05), (-3.2, 3.05))):
        out.append(T.limb('bhoop_%d' % i, 'cart', 'ir', [(c + P(0, y + .5, 0), r, r), (c + P(0, y - .5, 0), r, r)], 12))
    out.append(beam('bshelf', 'cart', 'dk', (13.0, 14.4, 18.6), (20.0, 14.4, 18.6), 6.0, 1.2))
    out.append(T.limb('tap', 'cart', 'me', [(c + P(2.4, -2.6, 0), .5, .5), (c + P(4.4, -2.9, 0), .45, .45)], 6, side=(0, 0, 1)))
    out.append(T.limb('rug', 'cart', 'hn', [(P(-16.0, 23.4, 12.6), 2.0, 2.0), (P(-16.0, 23.4, 25.2), 2.0, 2.0)], 10))
    for i, z in enumerate((15.0, 22.8)):
        out.append(T.torus('rugtie_%d' % i, 'cart', 'le', P(-16.0, 23.4, z), 2.05, .35, e1=(1, 0, 0), e2=(0, 1, 0), nu=10, nv=4))
    # 御者台の両脇の灯り
    for s in (-1, 1):
        sd = 'l' if s > 0 else 'r'
        out.append(T.limb('hook_' + sd, 'cart', 'ir', [(P(13.6 * s, 26.0, 5.6), .5, .5), (P(13.9 * s, 33.6, 5.2), .45, .45), (P(14.4 * s, 37.4, 3.8), .42, .42), (P(14.6 * s, 38.0, 1.6), .4, .4)], 6, tip1=.4))
        out += T.lantern('lamp_' + sd, 'cart', P(14.6 * s, 33.6, 1.7), 1.2, frame='ir')
    return out


def wheel_parts():
    out = []
    for bone, c, R, ns in (('wheel_fl', P(16.6, 8.0, 6.0), 7.1, 4), ('wheel_fr', P(-16.6, 8.0, 6.0), 7.1, 4), ('wheel_bl', P(16.6, 10.0, 33.0), 9.1, 5), ('wheel_br', P(-16.6, 10.0, 33.0), 9.1, 5)):
        sd = bone[6:]
        s = np.sign(c[0])
        out.append(T.torus('rim_' + sd, bone, 'wd', c, R - 1.3, 1.0, e1=(0, 0, 1), e2=(0, 1, 0), nu=15, nv=4))
        out.append(T.torus('tire_' + sd, bone, 'ir', c, R - .45, .45, e1=(0, 0, 1), e2=(0, 1, 0), nu=15, nv=4))
        out.append(T.limb('hub_' + sd, bone, 'dk', [(c - P(1.5 * s, 0, 0), 1.9, 1.9), (c + P(1.2 * s, 0, 0), 1.7, 1.7)], 9, side=(0, 1, 0)))
        out.append(T.limb('cap_' + sd, bone, 'me', [(c + P(1.0 * s, 0, 0), 1.15, 1.15), (c + P(2.1 * s, 0, 0), .8, .8)], 8, side=(0, 1, 0), tip1=.4))
        for k in range(ns):
            a = math.pi * k / ns + .2
            dv = P(0, math.cos(a), math.sin(a)) * (R - 1.4)
            out.append(T.limb('spoke_%s%d' % (sd, k), bone, 'wd', [(c - dv, .42, .62), (c, .5, .8), (c + dv, .42, .62)], 4, phase=math.pi / 4))
    return out


def horse_parts(pf, x0):
    """1 頭の荷馬。x = 0 で作って横へ動かす。"""
    b = lambda n: pf + n
    out = [HB.part(pf + 'torso', b('body'), 'hr', 14)]
    # 馬具: 朱の首輪（布の当て物と木の腕）・背当て・尻帯・腹帯・鈴
    out.append(T.torus(pf + 'collar', b('body'), 'hn', P(0, 26.6, -33.4), 5.0, 1.35, e1=(1, 0, 0), e2=(0, .97, .26), nu=14, nv=6, squash=1.12))
    out.append(T.torus(pf + 'hames', b('body'), 'me', P(0, 26.9, -34.5), 4.9, .42, e1=(1, 0, 0), e2=(0, .97, .26), nu=14, nv=4, squash=1.14))
    for s in (-1, 1):
        out.append(T.limb(pf + 'peak_%d' % (s > 0), b('body'), 'me', [(P(1.4 * s, 32.0, -33.4), .5, .5), (P(1.9 * s, 34.2, -33.0), .45, .45)], 6, tip1=.6))
    out.append(HB.drape(pf + 'pad', b('body'), 'hn', -25.4, -21.4, 38, 142, .15, .9, 1, 8))
    out.append(HB.strap(pf + 'girth', b('body'), 'le', -23.4, 36, -216, .6, .1, .5, 12))
    out.append(HB.strap(pf + 'crup', b('body'), 'le', -13.4, 150, 30, .55, .15, .5, 8))
    out.append(HB.drape(pf + 'back', b('body'), 'le', -21.6, -7.6, 86, 94, .1, .5, 5, 1))
    out += T.bell(pf + 'bell', b('body'), P(0, 20.6, -36.6), .95)
    # 首・たてがみ
    out.append(T.limb(pf + 'neck', b('neck'), 'hr', [(P(0, 26.4, -29.6), 4.2, 5.2), (P(0, 29.8, -34.0), 3.7, 4.6), (P(0, 33.4, -37.8), 3.1, 3.8), (P(0, 36.0, -40.6), 2.6, 3.0)], 11))
    for i, (y, z) in enumerate(((39.0, -39.0), (37.0, -36.2), (34.6, -33.8), (32.2, -31.6))):
        s = 1 if x0 > 0 else -1
        out.append(lock(pf + 'mane_%d' % i, b('neck'), 'mn', P(0, y, z), P((3.6 + .3 * i) * s, y - 5.6, z + 1.8), 2.0, .95, side=(0, .5, .8), bow=(1.5 * s, 1.0, 0)))
    # 頭
    out.append(T.limb(pf + 'skull', b('head'), 'hr', [(P(0, 37.0, -39.2), 2.4, 2.4), (P(0, 37.2, -41.6), 3.0, 3.1), (P(0, 35.8, -44.2), 2.8, 2.9), (P(0, 33.6, -47.0), 2.2, 2.3), (P(0, 31.6, -49.4), 2.0, 2.0), (P(0, 30.4, -50.6), 1.7, 1.6)], 11, tip1=.6))
    out.append(T.limb(pf + 'jaw', b('head'), 'hr', [(P(0, 34.0, -41.4), 2.0, 1.9), (P(0, 32.0, -45.0), 1.6, 1.5), (P(0, 30.0, -48.8), 1.3, 1.1)], 8, tip1=.5))
    out.append(lock(pf + 'fore', b('head'), 'mn', P(0, 40.0, -40.6), P(.4 if x0 > 0 else -.4, 36.4, -46.2), 1.5, .8, bow=(0, .7, -.5)))
    out.append(T.torus(pf + 'nband', b('head'), 'le', P(0, 33.0, -47.2), 2.3, .34, e1=(1, 0, 0), e2=(0, .70, -.72), nu=9, nv=4, squash=1.05))
    out.append(T.torus(pf + 'bband', b('head'), 'le', P(0, 36.9, -42.4), 3.1, .34, e1=(1, 0, 0), e2=(0, .86, -.5), nu=10, nv=4, squash=1.03))
    for s in (-1, 1):
        sd = 'l' if s > 0 else 'r'
        out.append(K.blob(pf + 'eye_' + sd, b('head'), 'ey', P(2.55 * s, 37.0, -43.9), [.5, .8, .95], 7, 5))
        out.append(T.limb(pf + 'blink_' + sd, b('head'), 'le', [(P(3.0 * s, 37.9, -41.8), .25, .9), (P(3.7 * s, 36.4, -43.0), .3, 1.4), (P(3.0 * s, 34.8, -43.6), .25, .8)], 6))
        out.append(K.blob(pf + 'disc_' + sd, b('head'), 'me', P(3.1 * s, 38.0, -41.6), [.45, .75, .75], 6, 4))
        out.append(T.limb(pf + 'ear_' + sd, b('ear_' + sd), 'hr', [(P(1.5 * s, 39.0, -40.4), 1.0, .7), (P(1.9 * s, 40.8, -40.4), .95, .6), (P(2.1 * s, 42.4, -40.8), .5, .4)], 6, tip1=.8))
        out.append(K.blob(pf + 'nost_' + sd, b('head'), 'ey', P(1.45 * s, 31.0, -50.4), [.4, .5, .45], 6, 4))
    # 尾（結んだ房）
    out.append(T.limb(pf + 'tail', b('tail'), 'mn', [(P(0, 30.0, -8.4), 1.3, 1.2), (P(0, 28.4, -5.4), 1.5, 1.4), (P(0, 23.6, -4.2), 2.1, 1.9), (P(0, 18.0, -4.6), 1.7, 1.5)], 8, tip1=3.4))
    out.append(T.torus(pf + 'tailtie', b('tail'), 'hn', P(0, 26.6, -4.9), 1.65, .45, e1=(1, 0, 0), e2=(0, .3, 1), nu=8, nv=4))
    # 脚: 太い腿と、蹄を覆う白い飾り毛
    for s, sd in ((1, 'l'), (-1, 'r')):
        X = lambda x, y, z: P(x * s, y, z)
        fu, fl, bu, bl = b('leg_f' + sd), b('leg_f%s_lo' % sd), b('leg_b' + sd), b('leg_b%s_lo' % sd)
        out.append(T.limb(pf + 'fup_' + sd, fu, 'hr', [(X(3.2, 25.4, -30.0), 2.7, 4.0), (X(4.3, 20.8, -30.8), 2.7, 3.4), (X(4.3, 16.0, -31.2), 2.0, 2.2), (X(4.3, 11.0, -31.4), 1.75, 1.8)], 9))
        out.append(T.limb(pf + 'flo_' + sd, fl, 'hr', [(X(4.3, 13.2, -31.4), 1.6, 1.7), (X(4.4, 11.2, -31.5), 1.9, 2.0), (X(4.4, 8.4, -31.3), 1.35, 1.5), (X(4.4, 5.6, -31.3), 1.45, 1.6)], 9))
        out.append(T.limb(pf + 'bup_' + sd, bu, 'hr', [(X(2.8, 27.4, -12.6), 2.8, 4.6), (X(4.2, 22.4, -12.6), 3.1, 5.0), (X(4.3, 17.0, -12.0), 2.5, 3.4), (X(4.3, 12.8, -9.8), 1.8, 2.1), (X(4.3, 10.6, -8.8), 1.5, 1.6)], 9))
        out.append(T.limb(pf + 'blo_' + sd, bl, 'hr', [(X(4.3, 13.0, -9.2), 1.5, 1.9), (X(4.4, 11.2, -8.8), 1.7, 2.0), (X(4.4, 8.4, -9.4), 1.3, 1.6), (X(4.4, 5.6, -10.0), 1.45, 1.6)], 9))
        for n, bn, z in (('f', fl, -31.4), ('b', bl, -10.1)):
            out.append(T.limb(pf + 'sock_' + n + sd, bn, 'so', [(X(4.4, 7.4, z + .2), 1.5, 1.6), (X(4.4, 4.8, z + .1), 2.0, 2.2), (X(4.4, 2.2, z - .2), 2.8, 3.0), (X(4.4, 1.2, z - .3), 2.6, 2.8)], 9))
            out.append(T.limb(pf + 'hoof_' + n + sd, bn, 'ir', [(X(4.4, 2.4, z - .5), 1.8, 2.0), (X(4.4, 0, z - 1.1), 2.35, 2.7)], 9))
    for p in out:
        p.V[:, 0] += x0
    return out


def build(v=None, stage=None):
    return T.hands(cart_parts() + wheel_parts() + horse_parts('a_', 8.8) + horse_parts('b_', -8.8), T.hand_file(NAME))


if __name__ == '__main__':
    T.main(globals(), NAME)
