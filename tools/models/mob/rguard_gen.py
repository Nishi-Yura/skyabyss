# -*- coding: utf-8 -*-
"""肋の番 abyss_rib_guard のメッシュの出発点（12/04。道具は lordmesh.py。段は abyss_rib_guard_s1〜s3）。

  python -I tools/models/mob/rguard_gen.py sil [<出力.png>]          # シルエット 3 案（形 1）
  python -I tools/models/mob/rguard_gen.py bb <案> <出力.bbmodel> [段]
モチーフ（abyss_rib_guard_final.py・ラフ A「肋の檻」）: 骨の層の番人。肋骨の檻を着て、盾で道を塞ぐ。
前は -Z、arm_l は -X 側（盾は arm_l）。骨は今の geo のまま（root > body > head / arm_l / arm_r / leg_l / leg_r）。
段: 1 細い骨の手足・背骨・胴を回る四段の肋（中は洞の黒）・左腕に大きな骨の板の盾・頭蓋 / 2 肋が一段増え、眼窩が大きい /
3 肋が二段欠け、盾が割れて半分が浮き、頭蓋の上が割れて浮く。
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
SKEL = json.loads((ROOT / 'tools/sources/abyss_rib_guard_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 16, 0)
PICK_V = 'C'
STAGE = 1
UX = (1, 0, 0)


# 敵の武器（受け口の骨の形）は体と別のメッシュにする（lordmesh install → install_lowpoly.py --split。LowPolyGeoRenderer の OwnWeaponLayer が描く）
SPLIT = ('socket_off',)


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def spine_pts(v):
    if v == 'B':  # 猫背: 背骨が後ろへ張り、首が前へ出る
        return [P(0, 11.0, 1.0), P(0, 15.0, 2.8), P(0, 19.6, 2.6), P(0, 22.6, 0.6), P(0, 24.4, -1.2)]
    return [P(0, 11.0, 1.2), P(0, 15.0, 1.8), P(0, 19.6, 1.6), P(0, 23.6, 0.8)]


def torso(k):
    v, st = k['v'], k['st']
    out = []
    b = PIV['body']
    sp = spine_pts(v)
    out.append(K.blob('pelvis', 'body', 'ca', b + P(0, -0.4, 0.2), [3.4, 1.5, 2.0], 8, 3))
    out.append(K.tube('spine', 'body', 'bn', sp, [0.9] * len(sp), 6))
    for i in range(1, len(sp) - 1):  # 椎骨の節
        out.append(K.blob('vert%d' % i, 'body', 'ca', sp[i] + P(0, 0, 0.5), [0.9, 0.7, 1.0], 6, 3))
    n = 5 if st == 2 else 4
    rows = list(range(n))
    if st >= 3:
        rows = [0, 3]  # 中の二段が欠ける
    # 巨きな生き物の肋を樽のように着込む: 肩から膝の上まで、横へ大きく張り、前の真ん中は開く
    wide = 6.4 if v == 'C' else 4.4
    for i in rows:
        y = 21.4 - i * 2.9
        t = (21.4 - y) / 11.6
        w = wide * (0.82 + 0.18 * math.sin((t * 0.8 + 0.2) * math.pi))
        for s in (-1, 1):  # 背骨から横へ張って前で内へ巻く（先は少し下がる）
            pts = [P(s * 0.6, y + 0.6, 1.8), P(s * w * 0.8, y + 0.3, 2.0), P(s * w, y - 0.2, -0.6), P(s * w * 0.72, y - 1.0, -3.4), P(s * 1.8, y - 1.6, -4.0)]
            out.append(K.tube('rib%d%s' % (i, 'lr'[s > 0]), 'body', 'bn', pts, [0.7, 0.8, 0.8, 0.7, 0.45], 5, tip1=False))
    out.append(K.blob('hollow', 'body', 'dk', P(0, 16.8, 0.0), [3.4, 5.0, 2.0], 8, 3))  # 檻の中の洞（胴の骨は見せない）
    out.append(K.tube('collar', 'body', 'ca', [P(-5.4, 22.6, 0.4), P(0, 23.2, -0.8), P(5.4, 22.6, 0.4)], [0.6, 0.7, 0.6], 5))  # 鎖骨
    return out


def head(k):
    v, st = k['v'], k['st']
    out = []
    h = PIV['head']
    c = h + P(0, 3.0, -0.6) + (P(0, 0.6, -1.6) if v == 'B' else P(0, 0, 0))
    out.append(K.tube('neck', 'head', 'bn', [h + P(0, -0.6, 1.2), c + P(0, -1.2, 0.8)], [0.8, 0.8], 5))
    if st >= 3:
        out.append(K.blob('skull', 'head', 'bn', c + P(0, -0.8, 0), [2.6, 1.8, 2.8], 8, 4))
        out.append(K.blob('skulltop', 'head', 'bn', c + P(-0.6, 2.8, 0.4), [2.4, 1.2, 2.6], 6, 3, rot=K.rot_m(14, 20, -18)))
    else:
        out.append(K.blob('skull', 'head', 'bn', c, [2.7, 2.9, 2.9], 8, 4))
    if v == 'C':  # 獣の頭蓋: 前へ長い鼻
        out.append(K.tube('snout', 'head', 'bn', [c + P(0, -0.6, -1.8), c + P(0, -1.2, -5.6)], [1.8, 1.0], 6, flat=0.7, up=(0, 0, 1)))
    out.append(K.tube('jaw', 'head', 'ca', [c + P(0, -1.8, 0.8), c + P(0, -2.4, -1.8), c + P(0, -2.0, -3.0)], [1.6, 1.5, 1.1], 6, flat=0.5, up=UX))
    er = 0.75 if st == 1 else 1.0
    for s in (-1, 1):
        out.append(K.blob('sock%d' % (s > 0), 'head', 'dk', c + P(s * 1.1, 0.0, -2.4), [er, er, 0.6], 6, 3))
        out.append(K.blob('eye%d' % (s > 0), 'head', 'gl', c + P(s * 1.1, 0.0, -2.85), [0.32, 0.32, 0.2], 4, 2))
    return out


def arms(k):
    v, st = k['v'], k['st']
    out = []
    for nm in ('arm_l', 'arm_r'):
        a = PIV[nm]
        s = -1 if a[0] < 0 else 1
        ln = 11.0 if v == 'B' else 9.0
        el = a + P(s * 1.6, -ln * 0.5, 0.4)
        wr = a + P(s * 1.8, -ln, -0.6)
        out.append(K.blob(nm + '_sh', nm, 'ca', a + P(s * 0.6, 0.6, 0), [1.6, 1.4, 1.6], 6, 3))
        out.append(K.tube(nm + '_u', nm, 'bn', [a + P(-s * 0.6, 0.4, 0), el], [0.75, 0.6], 5))
        out.append(K.blob(nm + '_el', nm, 'ca', el, [0.9, 0.9, 0.9], 5, 3))
        for o in (-0.35, 0.35):  # 前腕は 2 本の骨
            out.append(K.tube(nm + '_f%d' % (o > 0), nm, 'bn', [el + P(0, 0, o), wr + P(0, 0.4, o * 0.6)], [0.42, 0.36], 4))
        out.append(K.blob(nm + '_h', nm, 'ca', wr + P(0, -0.6, 0), [1.1, 1.0, 1.0], 5, 3))
        if s < 0:  # 盾: 大きな骨の板（肩甲骨の形、上が広い）。中心に骨の瘤
            sc = a + P(-3.6, -6.0, -2.8)
            if st >= 3:  # 割れて下の半分が浮く
                out.append(K.tube('shield', 'socket_off', 'ca', [sc + P(0, 0.4, 0), sc + P(0, 4.6, 0), sc + P(0.4, 6.6, 0.3)], [3.0, 3.6, 0.8], 6, flat=0.22, up=UX))
                out.append(K.tube('shieldf', nm, 'ca', [sc + P(-1.4, -1.6, -0.6), sc + P(-1.8, -5.2, -0.8)], [3.0, 1.4], 6, flat=0.22, up=UX))
            else:
                out.append(K.tube('shield', 'socket_off', 'ca', [sc + P(0, -5.2, 0), sc + P(0, 0, 0), sc + P(0, 4.6, 0), sc + P(0.4, 6.6, 0.3)], [1.6, 3.2, 3.6, 0.8], 6, flat=0.22, up=UX))
            out.append(K.blob('boss', 'socket_off', 'bn', sc + P(0, 0.6, -0.9), [1.3, 1.3, 0.8], 6, 3))
            out.append(K.tube('grip', 'socket_off', 'bn', [wr + P(0, 0.2, 0), sc + P(1.0, 0.4, 0.6)], [0.5, 0.5], 4))  # 手から盾の裏へ
    return out


def legs(k):
    v = k['v']
    out = []
    for nm in ('leg_l', 'leg_r'):
        l = PIV[nm]
        s = -1 if l[0] < 0 else 1
        kn = l + P(s * 0.4, -5.6, -0.8 if v != 'C' else 1.4)
        an = l + P(s * 0.6, -10.6, 0.4 if v != 'C' else -0.6)
        out.append(K.tube(nm + '_t', nm, 'bn', [l + P(0, 1.2, 0), kn], [0.85, 0.7], 5))
        out.append(K.blob(nm + '_kn', nm, 'ca', kn, [1.1, 1.0, 1.1], 5, 3))
        out.append(K.tube(nm + '_s', nm, 'bn', [kn, an], [0.7, 0.55], 5))
        out.append(K.tube(nm + '_ft', nm, 'ca', [an + P(0, 0.2, 1.0), an + P(0, -0.6, -2.4)], [0.9, 0.7], 5, flat=0.6, up=UX))
    return out


def build(v=None, st=None):
    if v is None:  # 12/23: the shape in use lives in abyss_forms.py; a / b / c below are the 12/04 roughs
        import abyss_forms
        return abyss_forms.build('rib_guard', PIV, st or STAGE or 1)
    v = v or PICK_V
    k = dict(v=v, st=st or STAGE or 1)
    return torso(k) + head(k) + arms(k) + legs(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 直立の肋の檻・骨の板の盾', 'B': 'B 猫背で檻が前へ張る・長い腕', 'C': 'C 獣の頭蓋・逆膝・細い檻'}


def sil_sheet(out):
    views = [('前', 0, 0), ('横', 90, 0), ('斜め', -35, 15)]
    W, H = 300, 300
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('ABC'):
        F = build(v, 1)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 6.5, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/abyss_rib_guard_mesh_sil_1204.png'))
    elif cmd == 'bb':
        st = int(sys.argv[4]) if len(sys.argv) > 4 else 1
        F = build(sys.argv[2], st)
        K.to_bb(F, skeleton(), sys.argv[3], name='abyss_rib_guard_s%d' % st)
        print('parts', len(F), 'tris', tri_count(F))
