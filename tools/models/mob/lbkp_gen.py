# -*- coding: utf-8 -*-
"""最後の鐘守 last_bellkeeper のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/lbkp_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/lbkp_gen.py bb <案> <出力.bbmodel>
モチーフ（last_bellkeeper_final.py）: 終章 鐘の島の主。前の都の最後の鐘守の影。見せ方は「雲の喪章」（灰白の雲の体、光は白）。前は -Z。arm_l は -X、撞木（staff）は +X の手。
背の高い痩せた姿に裾の広がる長い外套（裾に小鐘 14・袖に小鐘 4 ずつ、骨 sw_*）。頭は広い平たい笠と顔を隠す喪の垂れ布。
背に負った鐘楼の枠（二本の柱と肩より広い横木）から大きな鐘が頭より高く下がる。右手に頭より高い T の字の撞木。
材質: cl 雲の白の外套 / ft 深い灰青の帯・垂れ布 / mt 灰の金物（鐘・撞木の金具）/ wd 深い灰青の木（枠・撞木の柄）/ dk 鐘の中 / gl 大鐘の舌（白く光る）。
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
SKEL = json.loads((ROOT / 'tools/sources/last_bellkeeper_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 36, 2)
PICK_V = 'B'
STAGE = 0


# 敵の武器（受け口の骨の形）は体と別のメッシュにする（lordmesh install → install_lowpoly.py --split。LowPolyGeoRenderer の OwnWeaponLayer が描く）
SPLIT = ('staff',)


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def ell(y, rx, rz, n=12, cz=0.0, cx=0.0, wav=0.0):
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        w = 1.0 + (wav if i % 2 == 0 else -wav)
        pts.append(P(cx + rx * w * math.sin(a), y, cz - rz * w * math.cos(a)))
    return pts


def ybell(name, bone, mat, top, prof, n=8, lip=None):
    """上から下へ広がる鐘（prof: (上からの深さ, 半径) の列）"""
    rings = [[top + q for q in ell(-dy, r, r, n)] for dy, r in prof]
    return K.loft(name, bone, mat, rings)


def cloak(k):
    v = k['v']
    out = []
    wav = 0.07 if v == 'B' else 0.0
    prof = [(7.2, 9.6, 7.2, wav), (9.0, 9.2, 6.9, wav * 0.6), (14.0, 8.2, 6.2, 0), (24.0, 6.6, 5.2, 0), (37.6, 5.4, 4.0, 0), (40.0, 5.0, 3.6, 0),
            (46.0, 5.6, 4.0, 0), (50.0, 7.6, 4.6, 0), (53.0, 4.4, 3.2, 0), (55.4, 2.2, 2.2, 0)]
    out.append(K.loft('cloak', 'body', 'cl', [ell(y, rx, rz, 16, 0.0, 0.0, w) for y, rx, rz, w in prof]))
    out.append(K.loft('sash', 'body', 'ft', [ell(38.4, 5.5, 4.1, 16), ell(41.0, 5.3, 3.9, 16)]))
    out.append(K.tube('sash_tail', 'body', 'ft', [P(-2.4, 39.4, -3.9), P(-2.8, 34.0, -4.6), P(-2.4, 28.0, -5.4)], [0.9, 0.8, 0.0], 5, tip1=True, flat=0.3, up=(1, 0, 0)))
    # 鐘楼の枠（背の二本の柱・肩より広い横木・背への帯）
    for s in (-1, 1):
        out.append(K.tube('post%d' % (s > 0), 'body', 'wd', [P(s * 10.7, 37.6, 12.0), P(s * 10.7, 54.0, 12.0), P(s * 10.7, 71.0, 12.0)], [1.0, 0.95, 0.95], 6))
        out.append(K.tube('strap%d' % (s > 0), 'body', 'wd', [P(s * 4.6, 45.0, 3.4), P(s * 7.6, 45.0, 7.6), P(s * 10.4, 45.0, 11.6)], [0.9, 0.85, 0.85], 5))
        out.append(K.blob('cap%d' % (s > 0), 'body', 'mt', P(s * 14.6, 70.3, 12.0), [1.0, 2.0, 2.0], 6, 3))
    out.append(K.tube('axle', 'body', 'mt', [P(-10.7, 60.0, 12.0), P(-8.0, 60.0, 9.6), P(0, 60.0, 9.4), P(8.0, 60.0, 9.6), P(10.7, 60.0, 12.0)], [0.8, 0.9, 1.0, 0.9, 0.8], 6))
    out.append(K.tube('beam', 'body', 'wd', [P(-14.2, 70.3, 12.0), P(0, 70.6, 12.0), P(14.2, 70.3, 12.0)], [1.35, 1.35, 1.35], 6))
    if v == 'C':  # 横木の上の小さな屋根
        out.append(K.loft('roof', 'body', 'wd', [[P(-15.6, 71.4, 9.6), P(-15.6, 71.4, 14.4), P(15.6, 71.4, 14.4), P(15.6, 71.4, 9.6)],
                                                 [P(-14.8, 73.6, 12.0), P(-14.8, 73.6, 12.01), P(14.8, 73.6, 12.01), P(14.8, 73.6, 12.0)]]))
    # 裾から覗く足
    return out


def legs(k):
    out = []
    for bone, s in (('leg_l', -1), ('leg_r', 1)):
        out.append(K.tube('thigh_' + bone[-1], bone, 'ft', [P(s * 2.8, 27.0, 0.0), P(s * 2.8, 18.0, -0.8), P(s * 2.9, 9.6, -1.5)], [1.6, 1.5, 1.3], 6))
        out.append(K.tube('shin_' + bone[-1], bone, 'ft', [P(s * 2.9, 9.4, -1.5), P(s * 2.9, 4.0, -1.8), P(s * 2.9, 1.8, -2.4)], [1.3, 1.2, 1.1], 6))
        out.append(K.blob('shoe_' + bone[-1], bone, 'wd', P(s * 2.9, 1.1, -4.4), [1.4, 1.1, 2.9], 7, 3))
    return out


def head(k):
    v = k['v']
    out = []
    out.append(K.blob('skull', 'head', 'dk', P(0, 58.0, -0.3), [3.1, 3.4, 3.1], 8, 4))
    tip = 66.8 if v == 'B' else 65.6
    out.append(K.loft('hat', 'head', 'ft', [ell(60.8, 7.8, 7.6, 16, -0.3), ell(61.8, 7.8, 7.6, 16, -0.3), ell(62.4, 3.9, 3.8, 16, -0.3), ell(64.0, 3.3, 3.2, 16, -0.3)],
                       cap1='tip', tip1=P(0, tip, -0.3)))
    # 顔を隠す喪の垂れ布（前の半分の弧の板）
    low = 50.6 if v == 'C' else 53.4
    rings = []
    for a in np.linspace(-110, 110, 9):
        t = math.radians(a)
        d = P(math.sin(t), 0, -math.cos(t))
        c = P(0, 0, -0.3)
        rings.append([c + d * 5.2 + P(0, low, 0), c + d * 5.2 + P(0, 61.2, 0), c + d * 5.6 + P(0, 61.2, 0), c + d * 5.6 + P(0, low, 0)])
    out.append(K.loft('veil', 'head', 'ft', rings))
    return out


def arms(k):
    out = []
    # 左（-X）: 垂れた腕と広がる袖
    out.append(K.tube('sleeve_l', 'arm_l', 'cl', [P(-7.0, 50.6, 0.0), P(-7.8, 45.0, -0.4), P(-8.2, 38.0, -0.9), P(-8.4, 30.4, -1.6)], [2.6, 2.6, 3.0, 3.8], 8))
    out.append(K.blob('cuff_l', 'arm_l', 'ft', P(-8.4, 30.2, -1.6), [3.9, 0.7, 3.9], 10, 3))
    out.append(K.blob('hand_l', 'arm_l', 'dk', P(-8.2, 28.8, -1.4), [1.2, 1.4, 1.2], 6, 3))
    # 右（+X）: 前へ出て撞木を握る
    out.append(K.tube('sleeve_r', 'arm_r', 'cl', [P(7.0, 50.6, 0.0), P(7.8, 45.0, -0.6), P(8.4, 40.0, -2.4), P(8.4, 35.4, -5.0)], [2.6, 2.6, 2.9, 3.4], 8))
    out.append(K.blob('cuff_r', 'arm_r', 'ft', P(8.4, 35.0, -5.0), [3.5, 0.7, 3.5], 10, 3))
    out.append(K.blob('hand_r', 'arm_r', 'dk', P(8.4, 33.2, -5.0), [1.7, 2.1, 1.7], 6, 3))
    return out


def staff(k):
    out = []
    out.append(K.tube('shaft', 'staff', 'wd', [P(8.4, 5.2, -5.0), P(8.4, 29.0, -5.0), P(8.4, 31.5, -5.0), P(8.4, 33.0, -5.0), P(8.4, 34.5, -5.0), P(8.4, 37.0, -5.0), P(8.4, 56.6, -5.0)], [0.7, 0.75, 0.75, 0.75, 0.75, 0.75, 0.7], 6))
    out.append(K.blob('butt', 'staff', 'mt', P(8.4, 5.6, -5.0), [1.0, 1.2, 1.0], 6, 3))
    out.append(K.tube('head_beam', 'staff', 'wd', [P(8.4, 58.3, -12.6), P(8.4, 58.3, -5.0), P(8.4, 58.3, 2.6)], [2.4, 2.5, 2.4], 8))
    for i, z in enumerate((-12.9, 2.9)):
        out.append(K.blob('ring%d' % i, 'staff', 'mt', P(8.4, 58.3, z), [2.7, 2.7, 0.6], 8, 3))
    out.append(K.blob('collar', 'staff', 'mt', P(8.4, 56.2, -5.0), [1.2, 0.9, 1.2], 6, 3))
    return out


def big_bell(k):
    out = []
    c = P(0, 0, 12.0)
    out.append(K.tube('shackle', 'bell', 'mt', [c + P(0, 63.6, 0), c + P(0, 66.4, 0)], [1.0, 0.8], 6))
    prof = [(61.0, 3.0), (58.0, 5.0), (52.0, 5.8), (46.0, 6.8), (43.0, 7.6), (41.4, 8.6), (40.9, 8.4)]
    rings = [[c + q for q in ell(y, r, r, 14)] for y, r in prof]
    out.append(K.loft('bell', 'bell', 'mt', [[c + q for q in ell(63.8, 1.4, 1.4, 14)]] + rings))
    out.append(K.blob('mouth', 'bell', 'dk', c + P(0, 41.0, 0), [7.4, 0.3, 7.4], 12, 2))
    out.append(K.tube('tongue_rod', 'bell', 'mt', [c + P(0, 41.3, 0), c + P(0, 38.6, 0)], [0.6, 0.6], 6))
    out.append(K.blob('tongue', 'bell', 'gl', c + P(0, 37.9, 0), [1.6, 1.4, 1.6], 7, 4))
    return out


def small_bells(k):
    out = []
    for b in SKEL['c0']['bones']:
        nm = b['name']
        if not nm.startswith('sw_'):
            continue
        p = P(*b['pivot'])
        sc = 0.85 if nm.startswith('sw_arm') else 1.0
        if nm.startswith('sw_hem'):  # 裾の縁に沿わせる（外へ少し）
            r = math.hypot(p[0], p[2])
            p = P(p[0] * 9.5 / r, p[1], p[2] * 9.5 / r * (7.2 / 9.6) + 0.0)
        if nm.startswith('sw_hem'):
            inn = P(p[0] * 0.9, 9.0, p[2] * 0.9)
        else:
            ax = P(-8.0 if p[0] < 0 else 8.2, p[1], -0.6 - (47.6 - p[1]) * 0.25)
            inn = p + (ax - p) * 0.6
        out.append(K.tube(nm + '_loop', nm, 'mt', [inn, p + P(0, -0.3, 0)], [0.45 * sc, 0.45 * sc], 5))
        prof = [(0.5, 0.5), (1.4, 0.9), (2.8, 1.15), (3.4, 1.35)]
        out.append(ybell(nm, nm, 'mt', p, [(dy * sc, r * sc) for dy, r in prof], 8))
        out.append(K.blob(nm + '_tongue', nm, 'dk', p + P(0, -3.7 * sc, 0), [0.4 * sc, 0.45 * sc, 0.4 * sc], 5, 3))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return cloak(k) + legs(k) + head(k) + arms(k) + staff(k) + big_bell(k) + small_bells(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 雲の喪章の鐘守（ラフ）', 'B': 'B 雲の形の裾と高い笠', 'C': 'C 鐘楼の屋根と長い垂れ布'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', -35, 15)]
    W, H = 300, 340
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('ABC'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 4.2, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/last_bellkeeper_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='last_bellkeeper')
        print('parts', len(F), 'tris', tri_count(F))
