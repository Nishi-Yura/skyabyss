# -*- coding: utf-8 -*-
"""乗り物「馬車」mount_carriage のメッシュの出発点（12/07。敵の水準へ。道具は lordmesh.py）。

  python -I tools/models/mob/mca_gen.py bb <出力.bbmodel>
形は 12/03 の箱のモデルの大きさと骨のまま。御者台の上面は y 32.0（MountLook.seat 1.938）。客の腰掛けは y 21。
木の荷台（板は絵）、幌（弓なりの布の屋根と横の垂れ布）、輪の車輪 4 つ、2 頭の鹿毛の馬（朱の首輪の馬具）、御者台の角灯（光る）。
前は -Z。骨: root / cart / wheel_* / a_*・b_*（馬 2 頭、a は +x、b は -x）。
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
GEO = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/mount_carriage_lowpoly.geo.json'
VIEW_C = (0, 22, 0)
STAGE = 1
SEAT_TOP = 32.0


def P(*a):
    return np.array(a, float)


def skeleton(stage=None):
    bones = json.loads(GEO.read_text(encoding='utf-8'))['minecraft:geometry'][0]['bones']
    return [{'name': b['name'], 'parent': b.get('parent'), 'pivot': [float(x) for x in b.get('pivot', [0, 0, 0])]} for b in bones]


def beam(name, bone, mat, p0, p1, w, h, up=(0, 1, 0)):
    """角材: p0→p1 の向きに、高さ h（up 側）・幅 w の四角い断面。"""
    r = h / 2 / math.sqrt(0.5)
    return K.tube(name, bone, mat, [P(*p0), P(*p1)], [r, r], 4, flat=w / h, phase=math.pi / 4, up=up)


def torus(name, bone, mat, c, R, r, axis='x', nu=14, nv=4):
    """輪（車輪の外輪・首輪）。閉じた輪なので蓋はいらない。"""
    c = np.asarray(c, float)
    V, F = [], []
    for i in range(nu):
        a = 2 * math.pi * i / nu
        for j in range(nv):
            b = 2 * math.pi * j / nv + math.pi / nv
            rr = R + r * math.cos(b)
            h = r * math.sin(b)
            if axis == 'x':
                V.append(c + P(h, rr * math.cos(a), rr * math.sin(a)))
            else:   # z
                V.append(c + P(rr * math.cos(a), rr * math.sin(a), h))
    for i in range(nu):
        for j in range(nv):
            i2, j2 = (i + 1) % nu, (j + 1) % nv
            F.append([i * nv + j, i2 * nv + j, i2 * nv + j2, i * nv + j2])
    return K.Part(name, bone, mat, V, F).orient()


def cart_parts():
    out = []
    W = 'wd'
    out.append(beam('floor', 'cart', W, (0, 15.5, 2.4), (0, 15.5, 40.2), 24.0, 3.0))
    for s in (-1, 1):
        sd = 'l' if s > 0 else 'r'
        out.append(beam('side_' + sd, 'cart', W, (12.0 * s, 21.6, 5.6), (12.0 * s, 21.6, 40.0), 2.0, 9.0))
        out.append(beam('rail_' + sd, 'cart', 'dk', (12.0 * s, 26.4, 5.4), (12.0 * s, 26.4, 40.6), 2.8, 1.6))
    out.append(beam('back', 'cart', W, (-13.0, 22.5, 39.2), (13.0, 22.5, 39.2), 2.4, 11.0))
    out.append(beam('front', 'cart', W, (-13.0, 23.5, 5.0), (13.0, 23.5, 5.0), 2.0, 13.0))
    # 鉄の帯（荷台の角を留める）
    for z in (5.0, 39.2):
        for s in (-1, 1):
            out.append(beam('strap_%d%s' % (int(z), 'l' if s > 0 else 'r'), 'cart', 'ir', (12.4 * s, 16.4, z), (12.4 * s, 28.2, z), 3.0, 2.8, up=(0, 0, 1)))
    # 轅（ながえ）と車軸
    out.append(K.tube('tongue', 'cart', 'dk', [P(0, 16.0, 4.0), P(0, 16.4, -10.0), P(0, 21.0, -24.0), P(0, 29.0, -32.0)], [1.3, 1.2, 1.1, 1.0], 6))
    out.append(K.tube('axle_f', 'cart', 'ir', [P(-17.6, 8.0, 6.0), P(17.6, 8.0, 6.0)], [1.0, 1.0], 6))
    out.append(K.tube('axle_b', 'cart', 'ir', [P(-17.6, 10.0, 33.0), P(17.6, 10.0, 33.0)], [1.0, 1.0], 6))
    for z, y in ((6.0, 8.0), (33.0, 10.0)):
        out.append(beam('hang_%d' % int(z), 'cart', 'dk', (0, y, z), (0, 14.4, z), 3.0, 2.0, up=(0, 0, 1)))
    # 御者台（腰掛け・背もたれ・脚）。上面 = SEAT_TOP
    out.append(beam('bench', 'cart', 'wd', (-8.0, SEAT_TOP - 1.0, 10.0), (8.0, SEAT_TOP - 1.0, 10.0), 8.0, 2.0))
    out.append(beam('backrest', 'cart', W, (-8.0, 35.0, 13.6), (8.0, 35.0, 13.6), 2.0, 6.0))
    for s in (-1, 1):
        out.append(beam('benchleg_' + ('l' if s > 0 else 'r'), 'cart', 'dk', (8.0 * s, 25.4, 7.0), (8.0 * s, 30.4, 7.0), 2.0, 2.0, up=(0, 0, 1)))
        out.append(beam('benchleg2_' + ('l' if s > 0 else 'r'), 'cart', 'dk', (8.0 * s, 28.0, 13.0), (8.0 * s, 32.4, 13.0), 2.0, 2.0, up=(0, 0, 1)))
    # 幌: 3 本の弓（柱 + 上の梁）、弓なりの屋根の布、横の垂れ布
    for z in (18.7, 26.7, 34.7):
        for s in (-1, 1):
            out.append(K.tube('post_%d%s' % (int(z), 'l' if s > 0 else 'r'), 'cart', 'dk', [P(11.5 * s, 25.6, z), P(11.5 * s, 37.8, z)], [0.8, 0.8], 5))
    ring = [P(12.6 * math.cos(a), 37.2 + 4.0 * math.sin(a), 0) for a in np.linspace(0, math.pi, 9)]
    rings = [[p + P(0, 0, z) for p in ring] for z in (17.0, 26.7, 36.4)]
    # 真ん中は少したるむ
    rings[1] = [p - P(0, 0.5 * math.sin(math.pi * i / 8), 0) for i, p in enumerate(rings[1])]
    out.append(K.loft('canopy', 'cart', 'cv', rings))
    for s in (-1, 1):
        out.append(beam('curtain_' + ('l' if s > 0 else 'r'), 'cart', 'cv', (11.9 * s, 33.2, 17.4), (11.9 * s, 33.2, 36.0), 1.2, 9.6))
    # 客の腰掛け 3 つ
    for z in (19.9, 27.9, 35.5):
        out.append(beam('seat_%d' % int(z), 'cart', 'wd', (-9.0, 20.0, z), (9.0, 20.0, z), 3.0, 2.0))
        for s in (-1, 1):
            out.append(beam('seatleg_%d%s' % (int(z), 'l' if s > 0 else 'r'), 'cart', 'dk', (7.0 * s, 16.6, z), (7.0 * s, 19.4, z), 2.0, 2.0, up=(0, 0, 1)))
    # 角灯（柱の先、光る）
    out.append(K.tube('lamppost', 'cart', 'ir', [P(12.2, 28.0, 7.6), P(12.2, 35.2, 7.6)], [0.6, 0.6], 5))
    out.append(K.tube('lamp', 'cart', 'gl', [P(12.2, 35.0, 7.6), P(12.2, 36.6, 7.6), P(12.2, 38.2, 7.6)], [1.1, 1.4, 1.0], 6))
    out.append(K.tube('lampcap', 'cart', 'ir', [P(12.2, 38.0, 7.6), P(12.2, 39.6, 7.6)], [1.6, 0.0], 6, tip1=True))
    return out


def wheel_parts():
    out = []
    for bone, c, R in (('wheel_fl', P(16.6, 8.0, 6.0), 6.8), ('wheel_fr', P(-16.6, 8.0, 6.0), 6.8), ('wheel_bl', P(16.6, 10.0, 33.0), 8.8), ('wheel_br', P(-16.6, 10.0, 33.0), 8.8)):
        sd = bone[6:]
        out.append(torus('rim_' + sd, bone, 'wd', c, R - 0.9, 1.3, 'x', 16, 4))
        out.append(torus('tire_' + sd, bone, 'ir', c, R - 0.1, 0.55, 'x', 16, 4))
        out.append(K.blob('hub_' + sd, bone, 'ir', c, [1.6, 1.8, 1.8], 8, 4))
        for k in range(4):
            a = math.pi * k / 4 + math.pi / 8
            dv = P(0, math.cos(a), math.sin(a)) * (R - 1.2)
            out.append(K.tube('spoke_%s%d' % (sd, k), bone, 'dk', [c - dv, c + dv], [0.55, 0.55], 4))
    return out


def horse_parts(pf, x):
    """1 頭の馬（骨は pf_*）。前は -Z、胴の中心 x。"""
    out = []
    b = lambda n: pf + n
    # 胴・胸・尻
    out.append(K.blob(pf + 'torso', b('body'), 'hr', P(x, 25.0, -21.0), [5.4, 5.8, 11.2], 12, 8))
    out.append(K.blob(pf + 'chest', b('body'), 'hr', P(x, 25.0, -31.0), [4.8, 5.0, 3.6], 10, 6))
    out.append(K.blob(pf + 'rump', b('body'), 'hr', P(x, 26.4, -11.0), [5.2, 5.0, 4.0], 10, 6))
    # 馬具: 朱の首輪、背の鞍帯、腹帯、真鍮の金具
    out.append(torus(pf + 'collar', b('body'), 'hn', P(x, 29.2, -32.6), 3.6, 1.1, 'z', 12, 4))
    out.append(beam(pf + 'pad', b('body'), 'hn', (x, 30.4, -24.6), (x, 30.4, -17.4), 5.0, 1.6))
    out.append(K.tube(pf + 'girth', b('body'), 'hn', [P(x - 5.8, 29.0, -21.0), P(x - 5.6, 21.0, -21.0), P(x, 18.8, -21.0), P(x + 5.6, 21.0, -21.0), P(x + 5.8, 29.0, -21.0)], [0.55] * 5, 5, flat=0.5))
    for s in (-1, 1):
        out.append(K.blob(pf + 'stud_%s' % ('l' if s > 0 else 'r'), b('body'), 'me', P(x + 3.9 * s, 30.8, -32.4), [0.7, 0.7, 0.7], 5, 3))
    # 首と鬣
    out.append(K.tube(pf + 'neck', b('neck'), 'hr', [P(x, 27.6, -31.0), P(x, 31.6, -36.0), P(x, 34.6, -40.2), P(x, 35.6, -42.4)], [3.8, 3.2, 2.7, 2.4], 8))
    out.append(K.tube(pf + 'mane', b('neck'), 'mn', [P(x, 32.4, -30.4), P(x, 35.6, -34.6), P(x, 38.0, -39.2), P(x, 38.6, -41.6)], [1.2, 1.4, 1.2, 0.0], 5, flat=0.5, tip1=True))
    # 頭: 長い面、鼻面は下へ、額の白い流星
    out.append(K.blob(pf + 'skull', b('head'), 'hr', P(x, 35.0, -43.4), [2.9, 3.2, 3.4], 9, 6))
    out.append(K.tube(pf + 'face', b('head'), 'hr', [P(x, 34.6, -44.6), P(x, 33.2, -47.0), P(x, 32.2, -49.4)], [2.5, 2.3, 2.1], 8))
    out.append(K.blob(pf + 'nose', b('head'), 'hr', P(x, 31.8, -49.8), [2.2, 1.9, 1.6], 8, 5))
    for s in (-1, 1):
        sd = 'l' if s > 0 else 'r'
        out.append(K.blob(pf + 'eye_' + sd, b('head'), 'ey', P(x + 2.9 * s, 35.4, -44.2), [0.4, 0.7, 0.8], 5, 3))
        out.append(beam(pf + 'blinker_' + sd, b('head'), 'hn', (x + 3.3 * s, 35.6, -43.0), (x + 3.3 * s, 35.6, -45.6), 0.5, 2.0))
    out.append(K.tube(pf + 'bridle', b('head'), 'hn', [P(x - 2.5, 33.6, -45.8), P(x, 35.0, -45.6), P(x + 2.5, 33.6, -45.8)], [0.4] * 3, 4))
    for s, en in ((1, 'ear_l'), (-1, 'ear_r')):
        e0 = P(x + 1.6 * s, 37.4, -41.6)
        bone = b(en)   # ear_l は 2 頭とも +x 側
        out.append(K.tube(pf + en, bone, 'hr', [e0, e0 + P(0.3 * s, 1.8, -0.3), e0 + P(0.4 * s, 3.4, -0.4)], [0.9, 0.7, 0.0], 4, flat=0.6, tip1=True))
    # 尾（濃い色の房）
    out.append(K.tube(pf + 'tail', b('tail'), 'mn', [P(x, 29.6, -8.0), P(x, 28.2, -5.6), P(x, 23.4, -4.6), P(x, 18.6, -5.0)], [1.3, 1.6, 1.4, 0.0], 6, tip1=True))
    # 脚: 腿・脛・白い靴下・蹄
    for nm, lx, z, zk in (('fl', 4.2, -31.0, -31.4), ('fr', -4.2, -31.0, -31.4), ('bl', 4.2, -12.4, -9.4), ('br', -4.2, -12.4, -9.4)):
        X = x + lx
        up, lo = b('leg_' + nm), b('leg_' + nm + '_lo')
        back = nm[0] == 'b'
        top = P(X, 24.0, z)
        knee = P(X + 0.2 * np.sign(lx), 11.8 if not back else 11.6, zk)
        mid = (top + knee) / 2 + P(0, 0, 1.4 if back else -0.3)
        out.append(K.tube(pf + 'thigh_' + nm, up, 'hr', [top, mid, knee + P(0, 1.0, 0)], [3.0 if back else 2.6, 2.3, 1.7], 8))
        out.append(K.tube(pf + 'shin_' + nm, lo, 'hr', [knee + P(0, 1.4, 0), knee + P(0, -4.4, 0.1), P(knee[0], 4.6, zk)], [1.6, 1.3, 1.4], 6))
        out.append(K.tube(pf + 'sock_' + nm, lo, 'so', [P(knee[0], 5.2, zk), P(knee[0], 3.4, zk - 0.1), P(knee[0], 2.0, zk - 0.2)], [1.6, 1.8, 1.7], 6))
        out.append(K.tube(pf + 'hoof_' + nm, lo, 'hf', [P(knee[0], 2.2, zk - 0.2), P(knee[0], 0.0, zk - 0.5)], [1.7, 2.0], 6))
    return out


def yoke_parts():
    return [beam('yoke', 'cart', 'dk',   # 轅の先に留める（root の骨にメッシュを置かない）
            (-13.0, 30.0, -33.0), (13.0, 30.0, -33.0), 2.0, 2.0)]


HAND = ROOT / 'tools/sources/mount_carriage_mesh/hand_1215.json'   # Blockbench で動かした頂点の位置（正本 mca_hand2 と同じ）


def build(v=None, stage=None):
    F = cart_parts() + wheel_parts() + horse_parts('a_', 8.8) + horse_parts('b_', -8.8) + yoke_parts()
    # 12/15: Blockbench の手直しを表から入れ、設計と正本の差を 0 にする（設計から作り直しても手直しが残る）。
    # 形を変えて頂点の数が変わった部品は表と合わないので止まる（その部品の行を表から消して、手直しをやり直す）
    if HAND.exists():
        tab = json.loads(HAND.read_text(encoding='utf-8'))
        for p in F:
            t = tab.get(p.name)
            if t:
                assert t['n'] == len(p.V) and abs(t['s'] - float(np.abs(p.V).sum())) < 0.02, 'hand_1215.json: %s の頂点の数が違う' % p.name
                for i, x, y, z in t['v']:
                    p.V[int(i)] = (x, y, z)
    return F


def tri_count(F):
    return sum(len(p.tris()) for p in F)


if __name__ == '__main__':
    if sys.argv[1] == 'bb':
        F = build()
        K.to_bb(F, skeleton(), sys.argv[2], name='mount_carriage')
        print('parts', len(F), 'tris', tri_count(F))
