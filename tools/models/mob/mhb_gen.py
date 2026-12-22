# -*- coding: utf-8 -*-
"""乗り物「角の荷獣」mount_horn_beast のメッシュの出発点（12/23 作り直し。道具は petkit.py・lordmesh.py・pets.py）。

  python -I tools/models/mob/mhb_gen.py bb <出力.bbmodel>
肩の瘤が高い長毛の荷牛。脇に長い毛の房が垂れ、鞍の後ろに編み籠を振り分けて巻いた毛布を渡す（荷を運ぶ獣と遠目に分かる輪郭）。
骨は前と同じ。鞍の座の上面は y 32.4（MountLook.seat 1.975）。前は -Z。
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402
import petkit as T  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
NAME = 'mount_horn_beast'
GEO = ROOT / ('src/main/resources/assets/skyabyss/geo/entity/%s_lowpoly.geo.json' % NAME)
HAND = ROOT / ('tools/sources/%s_mesh/hand_1223.json' % NAME)   # Blockbench で動かした頂点（hand_table.py make）
VIEW_C = (0, 24, -6)
STAGE = 1
SEAT_TOP = 32.4
P = T.P

BODY = T.Body([(-17.2, 2.4, 30.4, 23.6), (-15.4, 5.6, 33.0, 19.2), (-11.8, 7.8, 34.6, 15.8), (-6.8, 8.6, 32.6, 14.6), (-1.2, 8.7, 30.9, 14.2),
               (4.0, 8.5, 30.7, 14.8), (8.6, 8.0, 30.9, 16.4), (12.0, 6.6, 29.9, 19.0), (14.4, 3.2, 27.8, 22.8)])


def skeleton(stage=None):
    bones = json.loads(GEO.read_text(encoding='utf-8'))['minecraft:geometry'][0]['bones']
    return [{'name': b['name'], 'parent': b.get('parent'), 'pivot': [float(x) for x in b.get('pivot', [0, 0, 0])]} for b in bones]


def lock(name, bone, top, tip, w, mat='fu'):
    """垂れる毛の房: 上が広く、先へ細る平たい束。"""
    top, tip = P(*top), P(*tip)
    m = (top + tip) / 2 + P(.35 * np.sign(top[0]), 0, 0)
    side = np.cross(tip - top, P(1, 0, 0))
    return T.limb(name, bone, mat, [(top, w * .85, .7), (m, w, .8), (tip * .8 + m * .2, w * .55, .5)], 6, side=side, tip1=1.6)


def body_parts():
    out = [BODY.part('torso', 'body', 'fu', 14)]
    # 肩の瘤から首へ流れる濃いたてがみ（2 段）
    out.append(BODY.drape('mane_a', 'body', 'ma', -16.6, -5.6, 38, 142, .1, 1.0, 4, 6, lambda u, v: ((1.4 if int(round(v * 6)) % 2 else 0) * (u > .9), 0, 0)))
    for s in (-1, 1):
        sd = 'l' if s > 0 else 'r'
        a = lambda d: d if s > 0 else 180 - d
        # 脇の下へ垂れる長い毛の房（長さをそろえない）
        for i, (z, ln, w) in enumerate(((-13.6, 5.4, 1.9), (-8.0, 7.0, 2.2), (-4.2, 5.6, 2.0), (-.4, 6.6, 2.1), (3.4, 5.0, 1.9), (13.0, 4.4, 1.7))):
            b = BODY.pt(z, a(-24), .1)
            out.append(lock('lock_%s%d' % (sd, i), 'body', b, b + P(-1.6 * s, -ln, .9), w))
        # 振り分けた編み籠（鞍の後ろ。上が広い）と革の蓋・留め帯
        c = P(10.2 * s, 23.6, 10.6)
        out.append(T.limb('basket_' + sd, 'body', 'wk', [(c + P(-.5 * s, -4.6, 0), 2.0, 2.9), (c + P(0, -1.6, 0), 2.7, 3.7), (c + P(0, 2.6, 0), 2.9, 4.0), (c + P(0, 3.6, 0), 2.6, 3.7)], 10, phase=.3))
        out.append(T.limb('lid_' + sd, 'body', 'le', [(c + P(0, 3.0, 0), 3.2, 4.4), (c + P(0, 4.0, 0), 3.1, 4.2), (c + P(0, 4.9, 0), 1.8, 2.8)], 10, phase=.3))
        out.append(T.limb('peg_' + sd, 'body', 'me', [(c + P(2.6 * s, 1.0, 0), .5, .8), (c + P(3.2 * s, 1.0, 0), .5, .8)], 5, side=(0, 0, 1)))
        out.append(BODY.drape('sling_' + sd, 'body', 'le', 9.8, 11.4, a(20), a(92), .15, .5, 1, 5))
        out += T.stirrup(sd, 'body', BODY.pt(1.2, a(30), .9), P(10.0 * s, 19.6, .6), s)
    # 毛布を巻いた荷（尻の上に横へ渡す）と 2 本の革帯
    r0 = P(0, 33.2, 11.2)
    out.append(T.limb('roll', 'body', 'cl', [(r0 + P(x, -.06 * x * x * .28, 0), r, r) for x, r in ((-7.4, 1.9), (-6.6, 2.3), (0, 2.4), (6.6, 2.3), (7.4, 1.9))], 9, side=(0, 0, 1)))
    for x in (-4.0, 4.0):
        out.append(T.torus('rollstrap_%d' % (x > 0), 'body', 'le', r0 + P(x, -.3, 0), 2.35, .4, e1=(0, 0, 1), nu=9, nv=4))
    # 鞍の下の布: 角の丸い敷き布が脇へ垂れ、裾に房
    out.append(BODY.drape('blanket', 'body', 'cl', -3.6, 8.2, -2, 182, .15, .6, 3, 10, lambda u, v: (0, (6 if v < .5 else -6) * abs(u - .5) * (abs(v - .5) > .45), 0)))
    for s in (-1, 1):
        for i, z in enumerate((-2.2, 2.4, 7.0)):
            b = BODY.pt(z, -4 if s > 0 else 184, .7)
            out += T.tassel('%s%d' % ('l' if s > 0 else 'r', i), 'body', b, 2.4, .7, 'cl')
    out.append(T.saddle('saddle', 'body', 'le', SEAT_TOP, 2.4))
    for s in (-1, 1):   # 鞍の脇のあおり革
        a0, a1 = (18, 66) if s > 0 else (114, 162)
        out.append(BODY.drape('flap_' + ('l' if s > 0 else 'r'), 'body', 'le', -.4, 4.6, a0, a1, .75, .5, 2, 4, lambda u, v, s=s: ((u - .5) * -1.4 * (v if s < 0 else 1 - v), 0, 0)))
    out.append(BODY.strap('girth', 'body', 'le', 1.4, 24, -204, .8, .05, .5, 14))
    # 胸掛け: 鞍から胸の前へ回す帯と、真ん中の鐘
    out.append(BODY.drape('breast', 'body', 'le', -15.2, -13.8, 200, 340, .3, .5, 1, 8))
    return out


def head_parts():
    out = [T.limb('neck', 'neck', 'fu', [(P(0, 27.4, -10.6), 4.6, 6.0), (P(0, 29.6, -15.0), 4.8, 6.2), (P(0, 32.4, -19.0), 4.2, 5.2), (P(0, 34.0, -22.0), 3.6, 4.2)], 10)]
    out.append(T.limb('nape', 'neck', 'ma', [(P(0, 34.4, -13.4), 2.6, 1.6), (P(0, 36.4, -17.2), 3.0, 1.9), (P(0, 38.2, -20.6), 2.8, 1.7)], 8, tip1=.6))
    for i, (x, z, ln) in enumerate(((0, -18.6, 6.6), (1.9, -16.6, 5.2), (-1.9, -16.6, 5.2))):   # 喉から垂れる毛
        out.append(T.limb('beard_%d' % i, 'neck', 'ma', [(P(x, 28.6, z), 1.6, 1.1), (P(x, 26.4, z - .3), 1.7, 1.0), (P(x * .8, 28.6 - ln, z - .2), .7, .6)], 6, tip1=1.2))
    # 頭: 額が広く、鼻面へ細って鼻先でまた張る
    out.append(T.limb('skull', 'head', 'fu', [(P(0, 36.0, -19.6), 3.2, 3.4), (P(0, 35.8, -22.4), 5.0, 4.4), (P(0, 34.6, -25.2), 4.7, 4.2), (P(0, 33.0, -28.0), 3.4, 3.4), (P(0, 32.2, -29.6), 3.1, 3.0)], 10))
    out.append(T.limb('muzzle', 'head', 'mu', [(P(0, 32.9, -28.4), 3.2, 3.1), (P(0, 31.8, -30.6), 3.6, 3.1), (P(0, 31.0, -32.4), 3.2, 2.6), (P(0, 30.7, -33.3), 2.0, 1.6)], 10))
    out.append(T.limb('chin', 'head', 'mu', [(P(0, 31.0, -27.0), 2.0, 1.3), (P(0, 29.7, -30.4), 2.3, 1.2)], 8, tip1=.8))
    for i, (x, tip) in enumerate(((0, (0, 32.6, -28.6)), (2.0, (2.7, 33.2, -27.8)), (-2.0, (-2.7, 33.2, -27.8)))):   # 目に掛かる前髪
        tip = P(*tip)
        out.append(T.limb('forelock_%d' % i, 'head', 'ma', [(P(x * .6, 39.6, -21.0), 1.7, 1.2), (P(x, 38.8, -24.2), 1.8, 1.0), (tip * .75 + P(x, 38.8, -24.2) * .25 + P(0, .5, -.4), 1.0, .6)], 6, tip1=1.2))
    for s in (-1, 1):
        sd = 'l' if s > 0 else 'r'
        out.append(K.blob('eye_' + sd, 'head', 'ey', P(4.2 * s, 35.0, -26.0), [.7, .95, 1.0], 7, 5))
        out.append(T.limb('lid_eye_' + sd, 'head', 'fu', [(P(3.9 * s, 36.5, -24.4), .9, .5), (P(4.2 * s, 36.2, -26.2), 1.1, .6), (P(3.5 * s, 35.9, -27.6), .6, .4)], 6, side=(1, 0, 0)))
        # 角: 額の脇の太い根から外へ低く張り出し、先が上と前へ返る
        pts = [P(1.4 * s, 38.8, -22.6), P(5.0 * s, 38.4, -22.4), P(9.6 * s, 38.2, -22.2), P(13.0 * s, 40.4, -23.4), P(13.8 * s, 44.4, -25.8), P(12.4 * s, 47.8, -28.6)]
        out.append(K.tube('horn_' + sd, 'head', 'ho', pts, [2.5, 2.4, 2.0, 1.6, 1.05, 0.0], 8, tip1=True))
        b0 = P(4.0 * s, 36.4, -21.0)   # 角の下で横へ垂れる耳
        out.append(T.limb('ear_' + sd, 'ear_' + sd, 'fu', [(b0, .8, 1.0), (b0 + P(2.6 * s, -.8, .1), .55, 1.7), (b0 + P(4.8 * s, -2.2, .2), .4, 1.1)], 6, side=(0, 1, 0), tip1=1.2))
    out += T.bell('neck', 'neck', P(0, 24.6, -21.4), 1.25)
    out.append(T.torus('collar', 'neck', 'le', P(0, 30.8, -20.6), 5.2, .6, e1=(1, 0, 0), e2=(0, .82, .571), nu=13, nv=5, squash=1.08))
    return out


def tail_parts():
    return [T.limb('tail', 'tail', 'fu', [(P(0, 28.4, 12.2), 1.3, 1.5), (P(0, 28.2, 14.6), 1.2, 1.2), (P(0, 24.4, 16.4), .9, .9), (P(0, 19.6, 16.8), .8, .8)], 7),
            T.limb('tuft', 'tail', 'ma', [(P(0, 20.4, 16.8), .9, .9), (P(0, 17.4, 16.9), 1.7, 1.6), (P(0, 14.2, 16.7), 1.2, 1.1)], 7, tip1=2.0)]


def leg_parts():
    out = []
    for s, sd in ((1, 'l'), (-1, 'r')):
        f, b = 'leg_f' + sd, 'leg_b' + sd
        X = lambda x, y, z: P(x * s, y, z)
        out.append(T.limb('thigh_f' + sd, f, 'fu', [(X(3.0, 27.4, -10.6), 2.0, 2.4), (X(5.0, 23.4, -10.8), 3.7, 4.7), (X(5.2, 18.6, -10.9), 3.3, 3.9), (X(4.7, 14.4, -11.2), 2.6, 2.8), (X(4.4, 11.2, -11.4), 2.1, 2.1)], 10))
        out.append(T.limb('shin_f' + sd, f + '_lo', 'fu', [(X(4.4, 13.4, -11.3), 1.9, 2.0), (X(4.4, 11.6, -11.7), 2.5, 2.7), (X(4.4, 8.4, -11.3), 1.8, 1.9), (X(4.4, 5.0, -11.4), 1.9, 2.0), (X(4.4, 3.4, -11.7), 2.7, 2.9), (X(4.4, 2.6, -11.8), 2.5, 2.7)], 9))
        out.append(T.limb('thigh_b' + sd, b, 'fu', [(X(3.0, 27.6, 8.4), 2.0, 2.8), (X(5.0, 23.8, 8.0), 3.8, 5.3), (X(5.1, 18.8, 7.6), 3.4, 4.6), (X(4.6, 14.4, 9.4), 2.4, 2.9), (X(4.4, 11.8, 10.7), 1.8, 2.0)], 10))
        out.append(T.limb('shin_b' + sd, b + '_lo', 'fu', [(X(4.4, 13.8, 9.9), 1.8, 2.1), (X(4.4, 11.8, 11.5), 2.0, 2.7), (X(4.4, 8.4, 11.0), 1.6, 1.7), (X(4.4, 5.0, 10.4), 1.8, 1.9), (X(4.4, 3.4, 10.1), 2.6, 2.8), (X(4.4, 2.6, 10.0), 2.4, 2.6)], 9))
        for leg, z in ((f, -12.0), (b, 9.8)):   # 二つに割れた蹄
            for k in (-1, 1):
                out.append(T.limb('hoof_%s%d' % (leg[-2:], k > 0), leg + '_lo', 'hf', [(X(4.4 + 1.0 * k, 3.2, z), 1.2, 2.3), (X(4.4 + 1.25 * k, 1.4, z - .4), 1.35, 2.9), (X(4.4 + 1.35 * k, 0.0, z - .7), 1.4, 3.2)], 7))
    return out


def build(v=None, stage=None):
    return T.hands(body_parts() + head_parts() + tail_parts() + leg_parts(), HAND)


def tri_count(F):
    return sum(len(p.tris()) for p in F)


if __name__ == '__main__':
    if sys.argv[1] == 'bb':
        F = build()
        K.to_bb(F, skeleton(), sys.argv[2], name=NAME)
        print('parts', len(F), 'tris', tri_count(F))
