# -*- coding: utf-8 -*-
"""骸の弓兵 bone_bowman のメッシュの出発点（12/04。道具は lordmesh.py、体は bonemesh.py）。

  python -I tools/models/mob/bbow_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/bbow_gen.py bb <案> <出力.bbmodel>
モチーフ（bone_bowman_final.py）: 崩れた兜の弓兵。兜は左半分が崩れ落ちて頭骨がのぞき、右の頬当てだけが垂れる。鎧はなく、肩から藍の破れた肩布。
胸を斜めに渡る革帯と背の矢筒（矢羽の代わりに古い旗の藍と金の布切れ）。左手（骨 offhand）の弓は休めで前後に寝かせる（「射る」で腕を上げると立つ）。
光る所は目の穴の奥の青白い火だけ。前は -Z、左は +X。骨は今の geo のまま。弓の部品は骨 offhand だけに置く。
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
import bonemesh as BM  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
SKEL = json.loads((ROOT / 'tools/sources/bone_bowman_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 16, 0)
PICK_V = 'A'
STAGE = 0


# 敵の武器（受け口の骨の形）は体と別のメッシュにする（lordmesh install → install_lowpoly.py --split。LowPolyGeoRenderer の OwnWeaponLayer が描く）
SPLIT = ('offhand',)


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


def helm(k):
    v = k['v']
    out = []
    if v == 'B':  # 兜なし。肩布を頭巾にかぶる
        out.append(K.blob('hood', 'head', 'tb', P(0, 29.0, 0.6), [3.6, 3.6, 3.6], 7, 4))
        out.append(K.tube('hood_rim', 'head', 'tb', [P(-3.0, 25.6, -2.4), P(-2.4, 31.2, -3.0), P(2.4, 31.2, -3.0), P(3.0, 25.6, -2.4)], [0.7] * 4, 5))
        return out
    # 崩れた兜: 右半分だけ残った鉢（右へ傾く）・額の帯の残り（右から後ろへ）・垂れた右の頬当て・折れた鍔
    out.append(K.tube('helm_band', 'head', 'ir', [P(0.6, 30.2, -3.6), P(-2.6, 30.0, -2.6), P(-3.6, 29.8, 0.0), P(-2.6, 29.8, 2.6), P(0.4, 30.0, 3.6)], [0.75] * 5, 4, flat=0.55, up=(0, 1, 0)))
    out.append(K.tube('helm_cap', 'head', 'ir', [P(-1.2, 30.4, 0.0), P(-1.0, 31.6, 0.0), P(-0.6, 32.6, 0.2)], [3.0, 2.6, 1.0], 6, tip1=False, phase=math.pi / 6))
    out.append(K.tube('helm_crest', 'head', 'ir', [P(-0.6, 32.4, 2.4), P(-0.8, 33.4, 0.0), P(-0.8, 32.8, -2.6)], [0.4, 0.55, 0.35], 4))
    out.append(K.tube('cheek_r', 'head', 'ir', [P(-3.4, 29.6, -1.4), P(-3.7, 27.4, -1.8), P(-3.6, 25.2, -2.4)], [1.2, 1.15, 0.8], 4, flat=0.3, up=(1, 0, 0), phase=math.pi / 4))
    out.append(K.tube('brim_r', 'head', 'ir', [P(-3.6, 30.0, -2.0), P(-1.6, 30.0, -4.4), P(0.6, 29.6, -4.6)], [0.5, 0.55, 0.3], 4, flat=0.4, up=(0, 1, 0)))
    for i, (x, y, z) in enumerate(((2.2, 31.4, 1.0), (3.0, 30.6, -1.2))):  # 崩れた鉢のかけら（頭骨の左に浮かぶ）
        out.append(K.blob('shard%d' % i, 'head', 'ir', P(x, y, z), [0.7, 0.4, 0.8], 4, 2))
    return out


def gear(k):
    v = k['v']
    out = []
    # 藍の破れた肩布（右肩から胸と背へ斜めに掛かる）
    out.append(K.tube('mantle', 'body', 'tb', [P(-5.0, 22.8, 0.0), P(-2.6, 23.6, 0.3), P(0.4, 23.2, 0.4), P(2.4, 22.4, 0.2)], [2.0, 2.1, 1.8, 1.3], 7, flat=0.8, up=(1, 0, 0)))
    tail = 10.0 if v == 'C' else 15.0
    out.append(K.tube('mantle_back', 'body', 'tb', [P(-1.4, 22.8, 2.6), P(-1.6, 19.0, 3.2), P(-1.2, tail, 3.4)], [2.6, 2.8, 2.4], 6, flat=0.16, up=(1, 0, 0)))
    for i, (x, ln) in enumerate(((-3.0, 1.6), (-1.4, 2.6), (0.2, 1.4))):
        out.append(K.tube('rag%d' % i, 'body', 'tb', [P(x, tail + 0.8, 3.4), P(x, tail - ln, 3.6)], [0.9, 0.0], 4, flat=0.3, up=(1, 0, 0), tip1=True, phase=math.pi / 4))
    if v == 'C':  # 長い外套の裾（前へ垂れる片側）
        out.append(K.tube('mantle_front', 'body', 'tb', [P(-3.6, 22.0, -1.6), P(-3.4, 17.6, -2.2), P(-3.2, 13.6, -2.4)], [1.6, 1.7, 1.4], 5, flat=0.2, up=(1, 0, 0)))
    # 胸を斜めに渡る革帯（左肩から右腰）
    out.append(K.tube('strap', 'body', 'le', [P(3.6, 22.6, 0.4), P(1.6, 20.0, -2.4), P(-1.6, 15.6, -2.2), P(-3.2, 12.4, -0.6), P(-1.0, 12.0, 2.4), P(2.2, 16.0, 2.4), P(3.6, 22.4, 1.4)], [0.38] * 7, 4, flat=0.4, up=(0, 0, 1)))
    out.append(K.tube('belt', 'body', 'le', [P(0, 11.6, 0.0), P(0, 12.6, 0.0)], [3.3, 3.3], 8, flat=0.5, up=(1, 0, 0)))
    # 背の矢筒（斜め）と旗の布切れ
    a = math.radians(-20)
    ax = P(-math.sin(a), math.cos(a), 0)
    q0 = P(0.6, 18.0, 3.6)
    out.append(K.tube('quiver', 'body', 'le', [q0 - ax * 5.0, q0 + ax * 5.0], [1.2, 1.4], 6))
    out.append(K.tube('quiver_rim', 'body', 'ir', [q0 + ax * 4.6, q0 + ax * 5.5], [1.6, 1.6], 6))
    for i, (dx, dz, h, m) in enumerate(((-0.5, -0.3, 3.6, 'tb'), (0.5, 0.4, 2.8, 'gd'), (0.0, 0.0, 3.2, 'tb'))):
        b = q0 + ax * 5.2 + P(dx, 0, dz)
        t = b + ax * h
        out.append(K.tube('shaft%d' % i, 'body', 'bn', [b - ax * 1.0, t], [0.2, 0.2], 4))
        out.append(K.tube('flag%d' % i, 'body', m, [t - ax * 0.3, t + P(1.4, -0.6, 0.4), t + P(2.2, -1.8, 0.8)], [0.7, 0.6, 0.0], 4, flat=0.12, up=(0, 0, 1), tip1=True, phase=math.pi / 4))
    return out


def _turn(p):
    """弓を手の中で寝かせる: 上 (+Y) → 前 (-Z)、弦の側 (+Z) → 上 (+Y)。握りの真ん中 (y 11, z -3) → (y 10, z -0.4)。"""
    return P(p[0], 10 + (p[2] + 3), -0.4 - (p[1] - 11))


def bow(k):
    out = []
    # 骨の長弓: 握りから上下へまっすぐに近い肢が伸び、先で弦の側へ鉤に折れる（骨の継ぎ目の節が 2 つずつ）
    up = [P(6, 11, -3), P(6, 14.0, -2.9), P(6, 17.0, -2.4), P(6, 19.2, -1.6), P(6, 19.8, -0.9)]
    dn = [P(6, 11, -3), P(6, 8.0, -2.9), P(6, 5.0, -2.4), P(6, 2.8, -1.6), P(6, 2.2, -0.9)]
    out.append(K.tube('bow_u', 'offhand', 'bn', [_turn(p) for p in up], [0.55, 0.5, 0.45, 0.38, 0.28], 5))
    out.append(K.tube('bow_d', 'offhand', 'bn', [_turn(p) for p in dn], [0.55, 0.5, 0.45, 0.38, 0.28], 5))
    for i, y in enumerate((14.0, 17.0, 8.0, 5.0)):  # 骨の継ぎ目の節
        z = -2.9 if y in (14.0, 8.0) else -2.4
        out.append(K.blob('bow_knot%d' % i, 'offhand', 'bn', _turn(P(6, y, z)), [0.7, 0.7, 0.7], 4, 2))
    out.append(K.tube('bow_grip', 'offhand', 'le', [_turn(P(6, 9.6, -3.0)), _turn(P(6, 12.4, -3.0))], [0.72, 0.72], 6))
    out.append(K.tube('string', 'offhand', 'sg', [_turn(P(6, 19.7, -1.0)), _turn(P(6, 2.3, -1.0))], [0.1, 0.1], 3))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return BM.body() + helm(k) + gear(k) + bow(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 左半分が崩れた兜（ラフ）', 'B': 'B 兜なし・藍の頭巾', 'C': 'C 崩れた兜・前へ垂れる外套'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', -35, 15)]
    W, H = 280, 300
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('ABC'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 7.6, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/bone_bowman_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='bone_bowman')
        print('parts', len(F), 'tris', tri_count(F))
