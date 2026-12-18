# -*- coding: utf-8 -*-
"""棘うさぎ spine_hare のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/sphr_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/sphr_gen.py bb <案> <出力.bbmodel>
モチーフ（spine_hare_final.py）: 岩鯨の夜の草原。背の骨の棘を立てて 1 本飛ばす射手の予習。前は -Z、左は -X。骨は今の geo のまま。
丸く背を曲げた胴（腰が大きく胸は小さい）・大きな腿と長い後ろ足・細い前脚・長い耳（左は先が裂ける）・丸い白い尾。
背の 5 本の骨の棘（骨 spine0〜4）は geo では立った形で組み、アニメが寝かせる。棘は象牙の軸に焦げ茶の先、根もとに前向きの返し。
関節: 棘の根の玉は背の中、頭の根の玉は胸の前の中、脚の根は胴の中、尾の根は腰の中。
材質: fu 岩の灰茶の毛 / lt 薄いクリーム / bn 象牙の棘（先は絵で焦げ茶）/ pk 桃（耳の内・鼻）/ rk 背の岩の板。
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
SKEL = json.loads((ROOT / 'tools/sources/spine_hare_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 7, 0)
PICK_V = 'D'
STAGE = 0
UX = np.array((1.0, 0.0, 0.0))
UY = np.array((0.0, 1.0, 0.0))
UZ = np.array((0.0, 0.0, 1.0))
SPINE_L = (6.0, 7.0, 8.0, 7.0, 6.0)


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def sec(z, yc, rx, ry, n=10):
    return [P(rx * math.sin(2 * math.pi * i / n), yc + ry * math.cos(2 * math.pi * i / n), z) for i in range(n)]


def body(k):
    v = k['v']
    out = [K.loft('torso', 'body', 'fu', [sec(-6.2, 6.8, 1.4, 1.4), sec(-5.4, 6.7, 2.1, 2.0), sec(-2.6, 6.8, 2.6, 2.4),
                                          sec(1.2, 7.0, 3.1, 3.0), sec(4.4, 6.9, 3.3, 3.0), sec(6.3, 6.6, 2.3, 2.1), sec(7.1, 6.5, 1.0, 1.0)])]
    out.append(K.blob('belly', 'body', 'lt', P(0, 4.6, -0.6), [2.0, 1.0, 4.2], 8, 3))
    if v == 'C':  # 背の脇の岩の板（左右）
        for s in (1, -1):
            out.append(K.blob('rock_' + ('r' if s > 0 else 'l'), 'body', 'rk', P(s * 2.4, 8.4, 1.0), [1.3, 0.6, 2.8], 6, 3, rot=K.rot_m(rz=-s * 35)))
    return out


def spines(k):
    v = k['v']
    S = 1.0 if v == 'A' else 1.15
    out = []
    for i in range(5):
        bn = 'spine%d' % i
        pv = PIV[bn]
        L = SPINE_L[i] * S
        out.append(K.blob('sock%d' % i, bn, 'fu', pv + P(0, -0.5, 0), [0.95, 0.75, 0.95], 6, 3))
        out.append(K.tube('spine%d' % i, bn, 'bn', [pv + P(0, -0.3, 0), pv + P(0, L * 0.55, 0), pv + P(0, L, 0)], [0.55, 0.42, 0.0], 6, tip1=True))
        if v == 'D':  # 矢の棘: 根もとに 3 枚の羽根（矢羽）、先は平たい菱の鏃
            for j, dv in enumerate((P(1, 0, 0.3), P(-1, 0, 0.3), P(0, 0, 1))):
                dv = dv / np.linalg.norm(dv)
                b0 = pv + P(0, L * 0.12, 0)
                out.append(K.tube('vane%d_%d' % (i, j), bn, 'fe', [b0 + dv * 0.2, b0 + dv * 1.9 + P(0, L * 0.1, 0), b0 + dv * 0.4 + P(0, L * 0.46, 0)], [0.75, 0.75, 0.0], 4,
                                  flat=0.15, up=np.cross(dv, (0, 1, 0)), tip1=True))
            out.append(K.blob('head%d' % i, bn, 'ah', pv + P(0, L * 0.92, 0), [1.1, 1.6, 0.3], 4, 3, rot=K.rot_m(0, 45 * (i % 2), 0)))
            continue
        b = pv + P(0, L * 0.22, 0)   # 根もとの前向きの返し
        out.append(K.tube('barb%d' % i, bn, 'bn', [b + P(0, 0.3, 0.2), b + P(0, 1.1 * S, -0.9 * S), b + P(0, 1.3 * S, -1.7 * S)], [0.32, 0.22, 0.0], 4, flat=0.45, up=UX, tip1=True))
    return out


def head(k):
    v = k['v']
    pv = PIV['head']
    out = [K.blob('neck', 'head', 'fu', pv + P(0, -0.2, 0.2), [1.5, 1.4, 1.4], 7, 3)]
    out.append(K.blob('skull', 'head', 'fu', P(0, 9.2, -8.0), [2.1, 2.0, 2.4], 9, 4))
    out.append(K.blob('snout', 'head', 'lt', P(0, 8.5, -10.1), [1.25, 1.05, 0.9], 7, 3))
    out.append(K.blob('nose', 'head', 'pk', P(0, 8.9, -10.95), [0.4, 0.3, 0.25], 5, 2))
    for s in (1, -1):
        out.append(K.blob('cheek_' + ('r' if s > 0 else 'l'), 'head', 'fu', P(s * 1.8, 8.6, -8.7), [0.7, 0.9, 1.2], 6, 3))
    return out


def ear(k, bone):
    v = k['v']
    pv = PIV[bone]
    s = 1 if pv[0] > 0 else -1
    L = 1.0 if v == 'A' else 1.15
    out = [K.blob('ek_' + bone[-1], bone, 'fu', pv + P(0, -0.3, 0), [0.75, 0.6, 0.65], 6, 3)]
    mid = pv + P(s * 0.5, 3.3 * L, 0.6)
    tip = pv + P(s * 1.1, 6.6 * L, 1.2)
    if bone == 'ear_l':   # 左は先が裂ける
        out.append(K.tube('ear_l', bone, 'fu', [pv, mid, pv + P(s * 0.8, 5.0 * L, 0.9)], [0.6, 0.75, 0.6], 6, flat=0.4, up=UZ))
        c = pv + P(s * 0.8, 4.8 * L, 0.9)
        out.append(K.tube('ear_l_a', bone, 'fu', [c, c + P(s * 0.9, 1.4 * L, 0.3), c + P(s * 1.5, 2.3 * L, 0.5)], [0.35, 0.28, 0.0], 5, flat=0.5, up=UZ, tip1=True))
        out.append(K.tube('ear_l_b', bone, 'fu', [c, c + P(-s * 0.1, 1.6 * L, 0.4), c + P(-s * 0.1, 2.6 * L, 0.6)], [0.35, 0.28, 0.0], 5, flat=0.5, up=UZ, tip1=True))
    else:
        out.append(K.tube('ear_r', bone, 'fu', [pv, mid, tip], [0.6, 0.75, 0.0], 6, flat=0.4, up=UZ, tip1=True))
    return out


def fore(k, bone):
    pv = PIV[bone]
    s = 1 if pv[0] > 0 else -1
    paw = P(pv[0] * 1.15, 0.6, -5.4)
    return [K.blob('fk_' + bone[-1], bone, 'fu', pv + P(0, 0.2, 0), [0.85, 0.85, 0.85], 6, 3),
            K.tube('fore_' + bone[-1], bone, 'fu', [pv, P(pv[0] * 1.12, 2.8, -4.7), paw + P(0, 0.3, 0)], [0.6, 0.48, 0.45], 6),
            K.blob('paw_' + bone[-1], bone, 'lt', paw, [0.6, 0.45, 0.95], 6, 3)]


def hind(k, bone):
    pv = PIV[bone]
    s = 1 if pv[0] > 0 else -1
    x = pv[0] + s * 0.4
    out = [K.blob('thigh_' + bone[-1], bone, 'fu', P(x, 4.4, 3.0), [1.35, 2.6, 2.7], 9, 4)]
    out.append(K.tube('foot_' + bone[-1], bone, 'fu', [P(x, 3.2, 3.6), P(x, 0.8, 4.8), P(x, 0.6, 1.4), P(x, 0.55, -0.6)], [1.0, 0.85, 0.7, 0.5], 6, flat=0.6, up=UX))
    return out


def tail(k):
    pv = PIV['tail']
    return [K.blob('tail', 'tail', 'lt', pv + P(0, 0.6, 0.6), [1.4, 1.35, 1.2], 7, 3)]


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    out = body(k) + spines(k) + head(k) + ear(k, 'ear_l') + ear(k, 'ear_r') + tail(k)
    out += fore(k, 'fore_l') + fore(k, 'fore_r') + hind(k, 'hind_l') + hind(k, 'hind_r')
    return out


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 棘うさぎ（ラフ）', 'B': 'B 棘・返し・耳を長く', 'C': 'C B に背の脇の岩の板', 'D': 'D 背の棘が矢（根に矢羽 3 枚・先に菱の鏃）= 背の矢筒'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', -35, 15)]
    W, H = 300, 300
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('BD'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形（棘は立てた形。アニメが寝かせる）' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 13.0, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/spine_hare_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='spine_hare')
        print('parts', len(F), 'tris', tri_count(F))
