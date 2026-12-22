# -*- coding: utf-8 -*-
"""潮の手 abyss_tide_hands のメッシュの出発点（12/04。道具は lordmesh.py。段は abyss_tide_hands_s1〜s3）。

  python -I tools/models/mob/thand_gen.py sil [<出力.png>]          # シルエット 3 案（形 1）
  python -I tools/models/mob/thand_gen.py bb <案> <出力.bbmodel> [段]
モチーフ（abyss_tide_hands_final.py・ラフ A「五指の手」）: 潮の層の罠。足もとの水たまりから四本の手が伸びて足を掴む。
骨は今の geo のまま（root > pool > a1 / a2 / a3 / a4）。腕の立つ場所は箱の模型と同じ（ARMS）。
段: 1 平たい水たまりから四本の腕・五本の指 / 2 腕と指が伸び、水たまりの縁に泡 /
3 腕の一本（a2）が途中で切れて手が浮き、別の一本（a4）は指が一本欠ける。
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
SKEL = json.loads((ROOT / 'tools/sources/abyss_tide_hands_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 8, 0)
PICK_V = 'C'
STAGE = 1
ARMS = [('a1', -6.0, 1.0, 15), ('a2', 5.5, 3.0, 12), ('a3', -1.5, -6.5, 10), ('a4', 6.0, -5.0, 14)]


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: np.array(b['pivot'], float) for b in SKEL['c0']['bones']}


def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def pool(k):
    st = k['st']
    out = [K.tube('pool', 'pool', 'wt', [P(0, -3.0, 0), P(0, 0.5, 0), P(0, 0.9, 0)], [9.0, 12.2, 11.0], 10, phase=0.3),  # 下は地面に埋まる（腕の根を深く沈める）
           K.tube('pool_in', 'pool', 'dk', [P(0, 0.7, 0), P(0, 1.05, 0)], [9.2, 8.8], 10, phase=0.3)]
    if st >= 2:  # 縁の泡
        for i, (x, z, r) in enumerate(((-10.0, 5.6, 0.9), (8.8, -6.2, 1.1), (3.0, 10.2, 0.7), (-7.4, -8.0, 0.8))):
            out.append(K.blob('bub%d' % i, 'pool', 'wt', P(x, 1.0 + r * 0.5, z), [r, r, r], 6, 3))
    return out


def hand(k, bone, cx, cz, h, out):
    v, st = k['v'], k['st']
    pv = PIV[bone]
    base = P(pv[0], 0.4, pv[2])  # 根元は骨の軸に置く（掴む動きで根元が水から浮かない）
    inn = unit(P(-cx, 0, -cz))  # 中心（足もと）へ向かう横の向き（箱の模型の腕の位置から）
    side = np.cross(P(0, 1, 0), inn)
    hh = h + (3 if st >= 2 else 0)
    if v == 'A':  # まっすぐ立つ腕
        el, wr = base + P(0, hh * 0.5, 0), base + P(0, hh, 0) + inn * 0.6
    else:  # 肘で中心へ折れる（C）/ 少し傾く（B）
        bend = 1.0 if v == 'C' else 0.45
        el = base + P(0, hh * 0.55, 0) - inn * (1.2 + 4.0 * bend)  # 外へ開いてから
        wr = el + P(0, hh * 0.38, 0) + inn * hh * 0.34 * bend  # 中心へ巻き込む
    cut = st >= 3 and bone == 'a2'
    if cut:  # 途中で切れた腕: 低い切り株、手は上に浮く
        out.append(K.tube(bone + '_arm', bone, 'sk', [base + P(0, -3.0, 0), base + P(0, 4.0, 0)], [1.3, 1.2], 7))
        off = P(0, 3.0, 0)
        wr = wr + off
        el = None
    else:
        out.append(K.tube(bone + '_arm', bone, 'sk', [base + P(0, -3.0, 0), base + P(0, 0.6, 0), el], [1.5, 1.4, 1.15], 7))
        out.append(K.blob(bone + '_elb', bone, 'sk', el, [1.3, 1.3, 1.3], 6, 3))
        out.append(K.tube(bone + '_fore', bone, 'sk', [el, wr], [1.15, 1.0], 7))
    fwd = unit(wr - el) if el is not None else unit(P(0, 1, 0) + inn * 0.5)
    palm_c = wr + fwd * 1.4
    out.append(K.blob(bone + '_palm', bone, 'sk', palm_c, [1.7, 1.5, 1.7], 6, 3))
    nf = 4 - (1 if (st >= 3 and bone == 'a4') else 0)
    ln = 3.6 + (1.2 if st >= 2 else 0)
    for i in range(nf):
        o = (i - 1.5) * 0.95
        r0 = palm_c + side * o + fwd * 1.2
        d1 = unit(fwd * 1.0 + side * o * 0.25)
        p1 = r0 + d1 * ln * 0.5
        curl = inn * 0.8 - P(0, 0.9, 0) if v != 'A' else inn * 0.3 - P(0, 0.3, 0)  # 指先は足もとへ曲がる
        p2 = p1 + unit(d1 + curl) * ln * 0.5
        lf = ln * (0.85 if i in (0, 3) else 1.0)
        p2 = p1 + (p2 - p1) * lf / ln
        out.append(K.tube('%s_f%d' % (bone, i), bone, 'sk', [r0 - fwd * 0.6, p1, p2], [0.42, 0.38, 0.0], 5, tip1=True))
        if v == 'B' and i < nf - 1:  # 水かき
            q = palm_c + side * (o + 0.48) + fwd * 1.0
            out.append(K.tube('%s_w%d' % (bone, i), bone, 'wb', [q, q + fwd * ln * 0.45], [0.45, 0.4], 4, flat=0.2, up=tuple(fwd)))
    th0 = palm_c - side * 1.4
    out.append(K.tube(bone + '_th', bone, 'sk', [th0 + side * 0.4, th0 - side * 1.2 + fwd * 1.0, th0 - side * 1.0 + fwd * 2.4 + curl * 0.8], [0.5, 0.42, 0.0], 5, tip1=True))
    if v == 'B':  # 腕に絡む藻
        for j in range(2):
            a0 = base + P(0, hh * (0.3 + j * 0.3), 0) + side * 1.1
            out.append(K.tube('%s_kelp%d' % (bone, j), bone, 'wb', [a0, a0 + side * 1.6 - P(0, 1.8, 0), a0 + side * 1.0 - P(0, 4.0, 0)], [0.5, 0.45, 0.0], 4, flat=0.3, up=tuple(inn), tip1=True))


def build(v=None, st=None):
    if v is None:  # 12/23: the shape in use lives in abyss_forms.py; a / b / c below are the 12/04 roughs
        import abyss_forms
        return abyss_forms.build('tide_hands', PIV, st or STAGE or 1)
    v = v or PICK_V
    k = dict(v=v, st=st or STAGE or 1)
    out = pool(k)
    for bone, cx, cz, h in ARMS:
        hand(k, bone, cx, cz, h, out)
    return out


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A まっすぐ立つ腕・開いた手', 'B': 'B 藻の絡む腕・水かきの指', 'C': 'C 肘で足もとへ折れる腕・鉤の指'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', -35, 30)]
    W, H = 300, 260
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('ABC'):
        F = build(v, 1)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 7.5, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/abyss_tide_hands_mesh_sil_1204.png'))
    elif cmd == 'bb':
        st = int(sys.argv[4]) if len(sys.argv) > 4 else 1
        F = build(sys.argv[2], st)
        K.to_bb(F, skeleton(), sys.argv[3], name='abyss_tide_hands_s%d' % st)
        print('parts', len(F), 'tris', tri_count(F))
