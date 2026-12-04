# -*- coding: utf-8 -*-
"""野盗の弓手 bandit_archer のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/bdar_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/bdar_gen.py bb <案> <出力.bbmodel>
モチーフ（bandit_archer_final.py）: 野盗と同じ体の比率で狩人の装い。広い編み笠（顔に影）、口は出し、首に赤い首巻き（端が前に垂れる）、
左肩だけを覆う草色の肩掛けと背の短い外套、背に斜めの矢筒と羽根の矢 3 本、左手（骨 offhand）に D 字の反り弓と張った弦、
右手は空（矢を番える手）、左の前腕に革の弓懸け、脛に巻いた脚絆。前は -Z。骨は今の geo のまま。
弓は「射る」で左腕を前へ上げると縦に立つよう、手の中で寝かせる（上 → 前、弦の側 → 上）。弓の部品は骨 offhand だけに置く。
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
SKEL = json.loads((ROOT / 'tools/sources/bandit_archer_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 16, 0)
PICK_V = 'D'
STAGE = 0


# 敵の武器（受け口の骨の形）は体と別のメッシュにする（lordmesh install → install_lowpoly.py --split。LowPolyGeoRenderer の OwnWeaponLayer が描く）
SPLIT = ('offhand',)


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def body(k):
    v = k['v']
    out = []
    out.append(K.tube('torso', 'body', 'tn', [P(0, 12.4, 0.2), P(0, 16, 0.2), P(0, 20.5, 0.3), P(0, 23.4, 0.1)], [3.4, 3.5, 4.1, 3.4], 7, flat=0.6, up=(1, 0, 0), phase=math.pi / 7))
    out.append(K.tube('belt', 'body', 'le', [P(0, 12.8, 0.2), P(0, 13.8, 0.2)], [3.8, 3.8], 8, flat=0.64, up=(1, 0, 0)))
    out.append(K.blob('pouch', 'body', 'le', P(-2.6, 12.4, -2.3), [1.1, 1.2, 0.8], 5, 3))  # 腰の小袋
    out.append(K.tube('skirt', 'body', 'tn', [P(0, 13.2, 0.2), P(0, 10.4, 0.3)], [3.9, 4.1], 8, flat=0.62, up=(1, 0, 0)))
    # 首巻き（赤）と前に垂れる端
    out.append(K.tube('scarf', 'body', 'rd', [P(0, 22.6, 0.1), P(0, 24.4, 0.1)], [3.3, 2.9], 8, flat=0.8, up=(1, 0, 0)))
    out.append(K.tube('scarf_end', 'body', 'rd', [P(-1.8, 23.0, -2.4), P(-2.4, 20.6, -3.0), P(-2.2, 18.4, -2.8)], [0.9, 0.85, 0.7], 4, flat=0.4, up=(0, 0, 1), phase=math.pi / 4))
    # 背の短い外套（草色）
    cl = 2.2 if v != 'C' else 3.4
    out.append(K.tube('cloak', 'body', 'gr', [P(0, 24.0, 2.0), P(0, 19.0, 2.8), P(0, 24.0 - cl * 4, 3.4)], [4.4, 4.7, 4.9], 6, flat=0.18, up=(1, 0, 0)))
    # 矢筒（斜め）と矢 3 本
    a = math.radians(-22)
    ax = P(-math.sin(a), math.cos(a), 0)  # 筒の向き（上が右肩の方へ）
    q0 = P(0.2, 18.5, 4.6)
    out.append(K.tube('quiver', 'body', 'le', [q0 - ax * 5.2, q0 + ax * 5.4], [1.3, 1.5], 6))
    out.append(K.tube('quiver_rim', 'body', 'rp', [q0 + ax * 5.0, q0 + ax * 5.9], [1.75, 1.75], 6))
    for i, (dx, dz, h) in enumerate(((-0.5, -0.4, 4.0), (0.4, 0.4, 3.2), (0.0, -0.1, 3.6))):
        b = q0 + ax * 5.6 + P(dx, 0, dz)
        t = b + ax * h
        out.append(K.tube('shaft%d' % i, 'body', 'wd', [b - ax * 1.0, t], [0.22, 0.22], 4))
        out.append(K.tube('fletch%d' % i, 'body', 'fe', [t - ax * 2.4, t - ax * 1.6, t - ax * 0.2], [0.0, 0.8, 0.5], 4, flat=0.15, up=(0, 0, 1), phase=math.pi / 4, tip0=True))
    return out


def head(k):
    v = k['v']
    out = []
    h = PIV['head']
    out.append(K.tube('neck', 'head', 'sk', [h + P(0, -1.8, 0.2), h + P(0, 1.8, 0)], [1.6, 1.5], 6))
    out.append(K.blob('face', 'head', 'sk', h + P(0, 3.8, -0.2), [2.8, 3.3, 2.9], 7, 4))
    out.append(K.blob('hair', 'head', 'hr', h + P(0, 4.8, 1.0), [3.0, 3.0, 2.6], 7, 4))
    out.append(K.tube('nose', 'head', 'sk', [h + P(0, 4.0, -2.8), h + P(0, 3.2, -3.4)], [0.5, 0.35], 4))
    for s in (-1, 1):
        out.append(K.blob('eye%d' % (s > 0), 'head', 'dk', h + P(s * 1.1, 4.5, -2.75), [0.45, 0.3, 0.3], 5, 3))
    out.append(K.blob('mouth', 'head', 'dk', h + P(0, 2.2, -2.7), [0.8, 0.22, 0.3], 5, 3))
    # 笠
    top = h + P(0, 7.0, 0)
    if v == 'A':  # 広く浅い二段の編み笠
        out.append(K.tube('kasa0', 'head', 'st', [top + P(0, -0.2, 0), top + P(0, 0.4, 0), top + P(0, 0.8, 0)], [0.0, 7.4, 4.6], 10, tip0=True))
        out.append(K.tube('kasa1', 'head', 'st', [top + P(0, 0.6, 0), top + P(0, 2.2, 0), top + P(0, 2.8, 0)], [4.6, 3.4, 0.0], 10, tip1=True))
    elif v in ('B', 'D'):  # 尖った三度笠
        out.append(K.tube('kasa0', 'head', 'st', [top + P(0, -0.4, 0), top + P(0, 0.2, 0), top + P(0, 4.6, 0)], [6.6, 6.4, 0.0], 10, tip1=True))
        if v == 'D':  # 笠の縁から垂れる藁の簾（前は顎まで・横と後ろは短い）。顔は藁の隙間から目だけ
            for j in range(14):
                a = math.radians(-90 + j * (360 / 14) + 6)
                c = top + P(6.0 * math.cos(a), -0.3, 6.0 * math.sin(a))
                front = max(0.0, -math.sin(a))
                ln = 2.4 + 3.6 * front ** 1.5 + 0.6 * (j % 2)
                out.append(K.tube('fringe%d' % j, 'head', 'st', [c, c + P(0.1 * math.cos(a), -ln * 0.6, 0.1 * math.sin(a)), c + P(0.25 * math.cos(a), -ln, 0.25 * math.sin(a))],
                                  [0.95, 0.8, 0.0], 4, flat=0.3, up=(math.cos(a), 0, math.sin(a)), tip1=True))
    else:  # 頭巾と長い外套
        out.append(K.blob('kasa0', 'head', 'gr', h + P(0, 4.8, 0.5), [3.4, 3.6, 3.4], 7, 4))
    out.append(K.tube('cord', 'head', 'rp', [top + P(3.0, -0.2, -0.6), h + P(2.9, 1.6, -1.2), h + P(1.4, 0.6, -2.4)], [0.22, 0.22, 0.2], 4))  # 顎の紐
    return out


def _turn(p):
    """弓を手の中で寝かせる: 上 (+Y) → 前 (-Z)、弦の側 (+Z) → 上 (+Y)。握りの真ん中 (y 11, z -3) → (y 10, z -0.4)。"""
    return P(p[0], 10 + (p[2] + 3), -0.4 - (p[1] - 11))


def limbs(k):
    out = []
    for arm, fore in (('left_arm', 'left_forearm'), ('right_arm', 'right_forearm')):
        a, f = PIV[arm], PIV[fore]
        s = 1 if a[0] > 0 else -1
        out.append(K.tube(arm + '_up', arm, 'sh', [a + P(-s * 0.4, 0.4, 0), f], [1.45, 1.3], 6))
        out.append(K.tube(fore + '_lo', fore, 'sk', [f + P(0, 0.8, 0), f + P(0, -4.6, -0.2)], [1.25, 1.2], 6))
        out.append(K.blob(fore + '_hand', fore, 'sk', f + P(s * 0.2, -5.6, -0.4), [1.15, 1.25, 1.15], 6, 3))
        if s > 0:  # 左の肩掛けと弓懸け
            out.append(K.blob('cloak_sh', arm, 'gr', a + P(0.2, 0.6, 0), [2.6, 2.2, 2.6], 7, 3))
            out.append(K.tube('bracer', fore, 'le', [f + P(0, -1.0, -0.1), f + P(0, -4.2, -0.2)], [1.45, 1.45], 6))
        else:  # 右は袖をまくり、前腕に縄
            out.append(K.blob(arm + '_sh', arm, 'sh', a + P(0.3, 0.5, 0), [1.9, 1.7, 1.9], 6, 3))
            out.append(K.tube('wrap_r', fore, 'rp', [f + P(0, -1.6, -0.1), f + P(0, -3.4, -0.2)], [1.4, 1.4], 6))
    for leg in ('leg_l', 'leg_r'):
        l = PIV[leg]
        s = 1 if l[0] > 0 else -1
        kn = l + P(s * 0.1, -5.4, -0.3)
        out.append(K.tube(leg + '_up', leg, 'tr', [l + P(0, 1.4, 0), kn], [1.8, 1.55], 6))
        out.append(K.tube(leg + '_lo', leg, 'wr', [kn, P(l[0] + s * 0.1, 2.6, 0)], [1.6, 1.4], 6))  # 脚絆
        out.append(K.tube(leg + '_boot', leg, 'bt', [P(l[0] + s * 0.1, 3.0, 0.2), P(l[0] + s * 0.1, 0.6, 0)], [1.5, 1.7], 6))
        out.append(K.blob(leg + '_toe', leg, 'bt', P(l[0] + s * 0.1, 0.9, -1.5), [1.5, 0.9, 1.3], 6, 3))
    # 反り弓（立てた形で組んでから寝かせる）
    up = [P(6, 11, -3), P(6, 13.4, -3.1), P(6, 16.0, -2.6), P(6, 18.4, -1.6), P(6, 19.4, -0.8)]
    dn = [P(6, 11, -3), P(6, 8.6, -3.1), P(6, 6.0, -2.6), P(6, 3.6, -1.6), P(6, 2.6, -0.8)]
    out.append(K.tube('bow_u', 'offhand', 'wd', [_turn(p) for p in up], [0.62, 0.55, 0.48, 0.42, 0.3], 4, phase=math.pi / 4))
    out.append(K.tube('bow_d', 'offhand', 'wd', [_turn(p) for p in dn], [0.62, 0.55, 0.48, 0.42, 0.3], 4, phase=math.pi / 4))
    out.append(K.tube('bow_grip', 'offhand', 'le', [_turn(P(6, 9.4, -3.05)), _turn(P(6, 12.6, -3.05))], [0.78, 0.78], 6))
    for nm, p in (('nock_u', P(6, 19.1, -1.0)), ('nock_d', P(6, 2.9, -1.0))):
        out.append(K.blob(nm, 'offhand', 'bn', _turn(p), [0.45, 0.45, 0.45], 4, 3))
    out.append(K.tube('string', 'offhand', 'sg', [_turn(P(6, 19.1, -1.0)), _turn(P(6, 2.9, -1.0))], [0.1, 0.1], 3))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return body(k) + head(k) + limbs(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 広い二段の編み笠（ラフ）', 'B': 'B 尖った三度笠', 'C': 'C 草色の頭巾と長い外套', 'D': 'D B の笠の縁から藁の簾（顔は隙間の目だけ）'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', -35, 15)]
    W, H = 280, 300
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('BD'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 7.4, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/bandit_archer_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='bandit_archer')
        print('parts', len(F), 'tris', tri_count(F))
