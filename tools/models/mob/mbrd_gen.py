# -*- coding: utf-8 -*-
"""霞鳥 mist_bird のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/mbrd_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/mbrd_gen.py bb <案> <出力.bbmodel>    # STAGE（0 元・1 歪み・2 崩れ）は lordmesh が入れる
モチーフ（mist_bird_final.py）: 鐘の島の雲から生まれる白い鳥。上を回り、獲物の足もとへ急降下する。前は -Z、左は -X。
小さな丸い胴と頭・短い鉤の嘴・頭の後ろへ流れる雲の冠羽・胴の 3 倍ある細長い翼（前の縁に雲の房、後ろの縁は霞にほどける指羽）・
燕のように二つに割れた長い吹き流しの尾（先が光る）。遠目は「細い十字に長い二本の尾」。
段: 歪み（_s1）はいちばん後ろの指羽が欠け、割れ目が光る。崩れ（_s2）はもう 1 枚欠け、翼の先が割れて浮く欠片になる。
材質: wh 白い羽 / cw 真っ白な雲の房 / cl 霞（淡い青灰）/ gd 鈍い金（嘴・脚）/ gl 尾の先の光（淡い金）。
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
SKEL = json.loads((ROOT / 'tools/sources/mist_bird_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 9, 2)
PICK_V = 'D'
STAGE = 0
UZ = (0, 0, 1)
UX = (1, 0, 0)


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def body(k):
    out = []
    out.append(K.blob('torso', 'body', 'wh', P(0, 8.4, 0.0), [2.4, 2.1, 3.6], 10, 5))
    out.append(K.blob('chest', 'body', 'cw', P(0, 7.8, -2.8), [1.9, 1.9, 1.6], 8, 4))
    for s in (-1, 1):
        sd = '_l' if s < 0 else '_r'
        out.append(K.tube('leg' + sd, 'body', 'gd', [P(s * 1.1, 7.0, 0.6), P(s * 1.2, 5.8, 1.4), P(s * 1.2, 5.6, 2.6)], [0.4, 0.32, 0.0], 4, tip1=True))
    return out


def head(k):
    v = k['v']
    out = []
    out.append(K.tube('neck', 'head', 'wh', [P(0, 8.9, -2.4), P(0, 9.5, -4.2), P(0, 9.9, -5.2)], [1.3, 1.25, 1.2], 7))
    out.append(K.blob('skull', 'head', 'wh', P(0, 10.0, -5.8), [1.8, 1.8, 1.9], 8, 4))
    out.append(K.tube('beak', 'head', 'gd', [P(0, 9.9, -7.2), P(0, 9.7, -8.8), P(0, 9.2, -9.8), P(0, 8.5, -10.0)], [0.7, 0.5, 0.3, 0.0], 5, tip1=True))
    plumes = [(0.0, 14.4, 0.6, 0.9)]
    if v in ('B', 'C', 'D'):
        plumes += [(-0.9, 13.0, 1.4, 0.7), (0.9, 13.0, 1.4, 0.7)]
    for i, (x, y, z, r) in enumerate(plumes):
        out.append(K.tube('crest%d' % i, 'head', 'cw', [P(x * 0.3, 10.8, -6.0), P(x * 0.7, 12.4, -3.6), P(x, y, z)], [r, r * 0.9, 0.0], 5, flat=0.35, up=UX, tip1=True))
    if v in ('C', 'D'):  # 首の雲の襟
        out.append(K.blob('ruff', 'head', 'cw', P(0, 9.6, -3.6), [1.7, 1.5, 1.0], 8, 3))
    return out


def wings(k):
    v = k['v']
    st = k['st']
    out = []
    sw = 1.4 if v in ('B', 'C') else 0.0  # B・C は手首から先を後ろへ掃く
    for bone in ('wing_l', 'wing_r'):
        w = PIV[bone]
        s = -1 if w[0] < 0 else 1
        sd = '_l' if s < 0 else '_r'
        root, el = P(s * 0.4, 9.6, 0.6), P(s * 8.4, 9.7, 1.2)
        wr = P(s * 14.6, 9.7, 1.4 + sw)
        tp = P(s * (19.6 if st < 2 else 17.0), 9.7, 1.6 + sw * 2.0)
        out.append(K.tube('wing' + sd, bone, 'wh', [root, el, wr, tp], [2.4, 2.0, 1.5, 0.0], 6, flat=0.24, up=UZ, tip1=True))
        # 前の縁の雲の房
        for j, (x, y, z, r) in enumerate(((4.6, 10.0, -0.8, 2.2), (9.6, 9.95, -0.3, 1.8), (13.0, 9.9, 0.0 + sw * 0.6, 1.3))):
            out.append(K.blob('puff%d%s' % (j, sd), bone, 'cw', P(s * x, y, z), [r, 0.75, 0.85], 8, 3))
        # 後ろの縁の霞の指羽（段で欠ける）
        keep = (0, 1, 2) if st == 0 else ((0, 1) if st == 1 else (0,))
        for j, (x, ln, ang) in enumerate(((10.0, 4.6, 0.1), (12.6, 4.2, 0.35), (15.0, 3.6, 0.6))):
            if j not in keep:
                continue
            base = P(s * x, 9.65, 2.6 + sw * (x - 8.0) / 7.0)
            tip = base + P(s * math.sin(ang) * ln, -0.1, math.cos(ang) * ln)
            out.append(K.tube('fing%d%s' % (j, sd), bone, 'cl', [base, (base + tip) / 2, tip], [0.75, 0.7, 0.0], 4, flat=0.25, up=UX, tip1=True))
        if st >= 2:  # 崩れ: 翼の先が割れて浮く欠片
            for j, (x, z, r) in enumerate(((19.4, 2.6 + sw * 2, 0.9), (21.6, 3.6 + sw * 2, 0.6))):
                out.append(K.blob('shard%d%s' % (j, sd), bone, 'wh', P(s * x, 9.8 + j * 0.5, z), [r * 1.4, 0.35, r], 6, 2))
    return out

def wings_d(k):
    """D: arm + overlapping covert blades + five fanned primaries from the wrist (tips fade into mist) + round cloud rolls on the leading edge"""
    st = k['st']
    out = []
    for bone in ('wing_l', 'wing_r'):
        w = PIV[bone]
        s = -1 if w[0] < 0 else 1
        sd = '_l' if s < 0 else '_r'
        root, el, wr = P(s * 0.4, 9.6, 0.6), P(s * 7.6, 9.8, 0.4), P(s * 13.0, 9.7, 1.4)
        out.append(K.tube('wing' + sd, bone, 'wh', [root, el, wr, wr + P(s * 1.2, 0, 0.6)], [2.2, 1.7, 1.1, 0.0], 6, flat=0.3, up=UZ, tip1=True))
        for j, x in enumerate((2.6, 5.4, 8.2, 10.8)):  # 雨覆い（後ろへ重なる刃）
            b = P(s * x, 9.75, 0.8 + 0.05 * x)
            out.append(K.tube('cov%d%s' % (j, sd), bone, 'wh', [b, b + P(s * 0.5, -0.05, 2.0), b + P(s * 1.0, -0.1, 3.4 - 0.15 * j)], [1.3, 1.1, 0.0], 4, flat=0.22, up=UX, tip1=True))
        drop = {0: (), 1: (4,), 2: (3, 4)}[min(st, 2)]
        for j, (ang, ln) in enumerate(((0.25, 6.4), (0.55, 7.4), (0.85, 8.0), (1.15, 8.2), (1.42, 7.6))):  # 初列風切り（手首から扇に）
            if j in drop:
                continue
            d = np.array([s * math.sin(ang), 0.0, math.cos(ang) * 0.85])
            b = wr + P(0, -0.05, 0.4)
            out.append(K.tube('prim%d%s' % (j, sd), bone, 'cl', [b, b + d * ln * 0.5, b + d * ln], [1.25, 1.15, 0.0], 4, flat=0.2, up=UX, tip1=True))
        for j, (x, z, r) in enumerate(((3.6, -0.9, 1.6), (7.4, -0.6, 1.5), (11.2, -0.2, 1.2))):  # 前の縁の雲の巻き
            out.append(K.blob('puff%d%s' % (j, sd), bone, 'cw', P(s * x, 10.1, z), [r * 1.3, r * 0.75, r * 0.8], 8, 3))
        if st >= 2:
            for j, (dx, dz, r) in enumerate(((7.4, 5.4, 0.9), (8.6, 3.6, 0.6))):
                out.append(K.blob('shard%d%s' % (j, sd), bone, 'wh', wr + P(s * dx, 0.3 + j * 0.5, dz), [r * 1.4, 0.35, r], 6, 2))
    return out


def tail(k):
    v = k['v']
    out = []
    ln = 18.4 if v == 'C' else 16.6
    out.append(K.tube('tail_root', 'tail', 'wh', [P(0, 8.6, 2.6), P(0, 8.7, 5.2), P(0, 8.6, 6.6)], [1.5, 1.3, 0.0], 7, tip1=True))
    out.append(K.tube('fan', 'tail', 'cl', [P(0, 8.6, 4.4), P(0, 8.5, 7.6), P(0, 8.4, 10.0)], [2.2, 2.4, 0.0], 6, flat=0.2, up=UX, tip1=True))
    for s in (-1, 1):
        sd = '_l' if s < 0 else '_r'
        a = P(s * 0.6, 8.6, 4.6)
        b = P(s * 1.6, 8.4, 10.0)
        c = P(s * 2.8, 8.3, ln - 2.2)
        out.append(K.tube('streamer' + sd, 'tail', 'wh', [a, b, c], [0.45, 0.4, 0.34], 5, flat=0.5, up=UX))
        d = c + (c - b) / np.linalg.norm(c - b) * 2.6
        out.append(K.tube('streamer_tip' + sd, 'tail', 'gl', [c - (c - b) * 0.05, d], [0.4, 0.0], 5, flat=0.5, up=UX, tip1=True))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=STAGE if st is None else st)
    return body(k) + head(k) + (wings_d(k) if v == 'D' else wings(k)) + tail(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 真っすぐな細い翼（ラフ）', 'B': 'B 掃いた翼と三本の冠羽', 'C': 'C 長い吹き流しと雲の襟', 'D': 'D 扇に開く風切りと雨覆いの翼・雲の巻きの前縁・雲の襟'}


def sil_sheet(out):
    views = [('前', 0, 10), ('上', 0, 80), ('斜め', -35, 25)]
    W, H = 300, 240
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 4), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    rows = [(v, 0) for v in 'ABC'] + [(PICK_V, 2)]
    for r, (v, st) in enumerate(rows):
        F = build(v, st)
        y = r * (H + 30)
        d.text((8, y + 4), '%s%s  %d 三角形' % (NAMES[v], '（崩れの段）' if st else '', tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 5.5, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/mist_bird_mesh_sil_1204.png'))
    elif cmd == 'bb':
        STAGE = int(sys.argv[4]) if len(sys.argv) > 4 else 0
        F = build(sys.argv[2], STAGE)
        K.to_bb(F, skeleton(), sys.argv[3], name='mist_bird')
        print('parts', len(F), 'tris', tri_count(F))
