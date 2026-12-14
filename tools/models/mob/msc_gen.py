# -*- coding: utf-8 -*-
"""乗り物「嵐の雛」mount_storm_chick のメッシュの出発点（12/07。敵の水準へ。道具は lordmesh.py）。

  python -I tools/models/mob/msc_gen.py bb <出力.bbmodel>
形は 12/03 の箱のモデルの大きさと骨のまま。鞍の上面は y 27.0（MountLook.seat 1.637）。
丸くふくらんだ雛の胴、大きな頭と短い嘴、稲妻形に折れる 3 枚の冠羽、たたんだ翼、扇の尾、太い 2 本の脚。前は -Z。
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
GEO = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/mount_storm_chick_lowpoly.geo.json'
VIEW_C = (0, 22, -6)
STAGE = 1
SEAT_TOP = 27.0


def P(*a):
    return np.array(a, float)


def skeleton(stage=None):
    bones = json.loads(GEO.read_text(encoding='utf-8'))['minecraft:geometry'][0]['bones']
    return [{'name': b['name'], 'parent': b.get('parent'), 'pivot': [float(x) for x in b.get('pivot', [0, 0, 0])]} for b in bones]


def _fluff(p, d, amp=0.5, k=5):
    """羽毛のふくらみ: 向きに応じて決まった段差（ノイズでなく、経度の周期）。"""
    a = np.arctan2(d[0], d[2])
    return p + d * amp * (0.5 + 0.5 * np.cos(a * k)) * max(0.0, 1.0 - abs(d[1]))


def body_parts():
    out = []
    def fn(p, d):
        q = _fluff(p, d, 0.6, 7)
        if d[2] < -0.3 and d[1] > -0.3:
            q[2] -= 1.0 * (-d[2])                       # 胸が前へ張る
        return q
    out.append(K.blob('torso', 'body', 'fe', P(0, 19.8, -4.4), [9.2, 7.4, 9.6], 14, 9, fn=fn))
    # 鞍（濃い革）。上面 = SEAT_TOP
    out.append(K.blob('saddle', 'body', 'le', P(0, SEAT_TOP - 1.0, -3.8), [5.6, 1.0, 4.4], 10, 4))
    out.append(K.tube('pommel', 'body', 'le', [P(0, SEAT_TOP - 0.7, -7.6), P(0, SEAT_TOP + 0.9, -8.0)], [1.3, 0.9], 6))
    out.append(K.tube('cantle', 'body', 'le', [P(-4.2, SEAT_TOP - 0.5, -0.4), P(0, SEAT_TOP + 0.8, 0.1), P(4.2, SEAT_TOP - 0.5, -0.4)], [0.8, 1.0, 0.8], 5))
    out.append(K.blob('saddlecloth', 'body', 'cl', P(0, 25.6, -3.8), [7.0, 1.4, 5.6], 12, 4))
    out.append(K.tube('girth', 'body', 'le', [P(-7.0, 25.0, -3.6), P(-9.4, 19.0, -3.6), P(-6.4, 13.6, -3.6), P(0, 12.6, -3.6), P(6.4, 13.6, -3.6), P(9.4, 19.0, -3.6), P(7.0, 25.0, -3.6)],
                      [0.5] * 7, 5, flat=0.5))
    return out


def head_parts():
    out = []
    def fn(p, d):
        return _fluff(p, d, 0.4, 6)
    out.append(K.blob('head', 'head', 'fe', P(0, 28.4, -13.0), [5.8, 5.2, 5.6], 12, 8, fn=fn))
    # 嘴: 短く太い三角、黄色
    out.append(K.tube('beak_up', 'head', 'bk', [P(0, 28.6, -17.6), P(0, 28.0, -20.4), P(0, 26.8, -22.6)], [2.0, 1.4, 0.0], 6, flat=0.7, tip1=True))
    out.append(K.tube('beak_lo', 'head', 'bk', [P(0, 26.4, -17.4), P(0, 25.8, -20.0)], [1.5, 0.0], 6, flat=0.7, tip1=True))
    for s in (-1, 1):
        sd = 'l' if s < 0 else 'r'
        out.append(K.blob('eye_' + sd, 'head', 'ey', P(4.8 * s, 29.4, -15.8), [0.8, 1.3, 1.4], 6, 4))
        # 目の上の白い眉羽（後ろへ流れる）
        out.append(K.tube('brow_' + sd, 'head', 'wh', [P(4.4 * s, 31.4, -16.2), P(5.2 * s, 31.8, -13.2), P(5.4 * s, 32.4, -10.0)], [0.9, 0.7, 0.0], 5, flat=0.5, tip1=True))
    return out


def crest_parts():
    """冠羽: 3 枚、それぞれ途中で前後に折れる稲妻の形。先が光る。"""
    out = []
    for i, (x, z0, h, lean) in enumerate(((0.0, -12.6, 9.0, 1.0), (-1.6, -11.0, 6.6, 1.6), (1.6, -11.0, 6.6, 1.6))):
        b = P(x, 32.4, z0)
        pts = [b, b + P(x * 0.2, h * 0.45, -1.2), b + P(x * 0.4, h * 0.55, 1.0 * lean), b + P(x * 0.6, h, -0.6)]
        out.append(K.tube('crest_%d' % i, 'crest', 'cr', pts, [1.3, 1.0, 0.9, 0.0], 5, flat=0.45, tip1=True))
    return out


def wing_parts():
    out = []
    for s, bone in ((1, 'wing_l'), (-1, 'wing_r')):
        sd = bone[-1]
        # たたんだ翼: 肩の丸み + 後ろへ流れる 3 枚の風切り（先が下がる）
        out.append(K.blob('wing_' + sd, bone, 'fe', P(10.2 * s, 22.2, -4.6), [2.2, 4.4, 6.0], 8, 6))
        for j, (y, z1, ln) in enumerate(((19.2, 4.6, 1.0), (21.6, 5.8, 1.0), (24.0, 6.4, 0.9))):
            pts = [P(11.4 * s, y + 0.6, -8.6), P(12.0 * s, y, -2.0), P(11.6 * s, y - 0.8, z1)]
            out.append(K.tube('remex_%s%d' % (sd, j), bone, 'wf', pts, [1.4, 1.5, 0.0], 5, flat=0.35, tip1=True))
    return out


def tail_parts():
    out = []
    for j, a in enumerate((-0.42, 0.0, 0.42)):
        b = P(0, 23.0, 4.6)
        tip = b + P(np.sin(a) * 6.0, 5.6, np.cos(a) * 6.4)
        out.append(K.tube('tail_%d' % j, 'tail', 'wf', [b, (b + tip) / 2 + P(0, -0.2, 0), tip], [1.6, 1.9, 0.0], 5, flat=0.35, tip1=True))
    return out


def leg_parts():
    out = []
    for nm, x, kx in (('l', 5.0, 5.2), ('r', -5.0, -5.2)):
        up, lo = 'leg_' + nm, 'leg_' + nm + '_lo'
        # 上: ふくらんだ腿の羽毛
        out.append(K.blob('thigh_' + nm, up, 'fe', P(x, 12.8, -4.2), [2.8, 3.0, 3.0], 8, 5))
        out.append(K.tube('upper_' + nm, up, 'fe', [P(x, 13.4, -4.2), P(kx, 9.4, -4.6)], [2.3, 2.0], 7))
        # 下: 黄色い鱗の脛と 3 本の前指 + 後ろ指、黒い爪
        out.append(K.tube('shank_' + nm, lo, 'bk', [P(kx, 9.6, -4.6), P(kx, 5.0, -4.7), P(kx, 1.6, -4.8)], [1.4, 1.2, 1.3], 6))
        for j, dx in enumerate((-1.6, 0.0, 1.6)):
            b0 = P(kx, 1.0, -5.2)
            tip = b0 + P(dx * 1.1, -0.2, -3.0)
            out.append(K.tube('toe_%s%d' % (nm, j), lo, 'bk', [b0, tip], [0.8, 0.6], 5))
            out.append(K.tube('talon_%s%d' % (nm, j), lo, 'ta', [tip + P(0, 0, 0.3), tip + P(dx * 0.2, -0.6, -1.2)], [0.55, 0.0], 4, tip1=True))
        out.append(K.tube('hallux_' + nm, lo, 'bk', [P(kx, 1.0, -4.6), P(kx, 0.6, -2.4)], [0.7, 0.0], 5, tip1=True))
    return out


HAND = ROOT / 'tools/sources/mount_storm_chick_mesh/hand_1215.json'   # Blockbench で動かした頂点の位置（正本 msc_hand1 と同じ）


def build(v=None, stage=None):
    F = body_parts() + head_parts() + crest_parts() + wing_parts() + tail_parts() + leg_parts()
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
        K.to_bb(F, skeleton(), sys.argv[2], name='mount_storm_chick')
        print('parts', len(F), 'tris', tri_count(F))
