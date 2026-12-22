# -*- coding: utf-8 -*-
"""骨拾い abyss_bone_picker のメッシュの出発点（12/04。道具は lordmesh.py。段は abyss_bone_picker_s1〜s3）。

  python -I tools/models/mob/abpk_gen.py sil [<出力.png>]          # シルエット 3 案（形 1）
  python -I tools/models/mob/abpk_gen.py bb <案> <出力.bbmodel> [段]
モチーフ（abyss_bone_picker_final.py・ラフ A「骨の山」）: 骨の層の小さな這うもの。拾った骨の束を背負い、群れで床をさらう。
前は -Z、leg_l は -X 側。1 単位 = 1 画素（とても小さい）。骨は今の geo のまま（root > body > head / leg_l1 leg_l2 leg_r1 leg_r2）。
段: 1 平たい骨の甲・背に縄で束ねた骨 3 本・小さな頭蓋と牙・短い 4 本脚 / 2 甲に光る割れ目・束の骨が 1 本増える・眼窩が大きい /
3 甲の上が割れて浮き、束の骨が折れて浮き、脚が 1 本欠ける。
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
SKEL = json.loads((ROOT / 'tools/sources/abyss_bone_picker_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 2.4, 0)
PICK_V = 'A'
STAGE = 1


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def body(k):
    v, st = k['v'], k['st']
    out = []
    b = PIV['body']
    # 甲: 平たい骨の皿（後ろが広い涙の形）
    if v == 'A':
        out.append(K.blob('shell', 'body', 'bn', b + P(0, 0.3, 0.4), [2.4, 0.9, 2.8], 10, 4))
    elif v == 'B':  # 丸い背の甲（団子）
        out.append(K.blob('shell', 'body', 'bn', b + P(0, 0.6, 0.4), [2.2, 1.6, 2.4], 10, 5))
    else:  # C 細長い甲（蟻）
        out.append(K.blob('shell', 'body', 'bn', b + P(0, 0.2, 0.0), [1.4, 0.8, 3.2], 8, 4))
    out.append(K.blob('belly', 'body', 'ca', b + P(0, -0.4, 0.4), [1.8, 0.5, 2.2], 8, 3))
    if st >= 3:  # 甲の上の欠片が割れて浮く
        out.append(K.blob('shard0', 'body', 'bn', b + P(-0.8, 2.2, 0.8), [1.0, 0.3, 1.2], 6, 3, rot=K.rot_m(18, 30, -14)))
        out.append(K.blob('shard1', 'body', 'bn', b + P(1.0, 2.6, -0.2), [0.8, 0.3, 0.9], 6, 3, rot=K.rot_m(-14, -20, 22)))
    # 背の骨の束: 縄で束ねた骨（形 2 は 4 本、形 3 は折れて 1 本が浮く）
    n = 4 if st == 2 else 3
    cb = b + P(0, 1.3, 0.8)
    for i in range(n):
        a = -0.5 + i * (1.0 / max(1, n - 1))
        x = a * 1.4
        q0, q1 = cb + P(x, 0.0, -2.0), cb + P(x * 1.3, 0.5 + abs(a) * 0.3, 2.6)
        if st >= 3 and i == n - 1:  # 折れた骨: 半分が浮く
            m = (q0 + q1) / 2
            out.append(K.tube('bone%d' % i, 'body', 'ca', [q0, m], [0.35, 0.35], 5))
            out.append(K.tube('bonef', 'body', 'ca', [m + P(0.3, 1.0, 0.4), q1 + P(0.6, 1.6, 0.2)], [0.35, 0.35], 5))
        else:
            out.append(K.tube('bone%d' % i, 'body', 'ca', [q0, q1], [0.35, 0.35], 5))
        out.append(K.blob('knob%d' % i, 'body', 'ca', q1, [0.5, 0.45, 0.45], 5, 3))
    out.append(K.tube('rope', 'body', 'dk', [cb + P(-1.2, -0.3, 0.2), cb + P(0, 0.5, 0.2), cb + P(1.2, -0.3, 0.2)], [0.25, 0.25, 0.25], 4))
    return out


def head(k):
    v, st = k['v'], k['st']
    out = []
    h = PIV['head']
    out.append(K.blob('skull', 'head', 'bn', h + P(0, 0.1, -0.5), [1.1, 0.9, 1.1], 8, 4))
    out.append(K.tube('neck', 'head', 'dk', [h + P(0, 0.4, 2.6), h + P(0, 0.1, -0.4)], [0.8, 0.7], 6))  # 甲の下へ差し込む首
    er = 0.35 if st == 1 else 0.5
    for s in (-1, 1):
        out.append(K.blob('sock%d' % (s > 0), 'head', 'dk', h + P(s * 0.5, 0.2, -1.4), [er, er, 0.25], 6, 3))
        out.append(K.blob('eye%d' % (s > 0), 'head', 'gl', h + P(s * 0.5, 0.2, -1.62), [0.15, 0.15, 0.1], 4, 2))
        out.append(K.tube('fang%d' % (s > 0), 'head', 'ca', [h + P(s * 0.5, -0.5, -1.2), h + P(s * 0.35, -1.3, -1.6)], [0.18, 0.0], 4, tip1=True))
    if v == 'C':
        for s in (-1, 1):
            out.append(K.tube('ant%d' % (s > 0), 'head', 'ca', [h + P(s * 0.4, 0.6, -1.0), h + P(s * 1.4, 1.6, -2.6)], [0.12, 0.0], 3, tip1=True))
    return out


def legs(k):
    st = k['st']
    out = []
    for nm in ('leg_l1', 'leg_l2', 'leg_r1', 'leg_r2'):
        if st >= 3 and nm == 'leg_r2':
            continue  # 形 3: 脚が 1 本欠ける
        l = PIV[nm]
        s = 1 if l[0] > 0 else -1
        fz = -0.6 if nm.endswith('1') else 0.6
        out.append(K.tube(nm + '_b', nm, 'ca', [l + P(-s * 1.2, 0.9, 0), l + P(-s * 0.2, 0.6, 0), l + P(s * 0.8, 0.4, fz * 0.5), l + P(s * 1.5, -1.6, fz)], [0.4, 0.34, 0.26, 0.0], 4, tip1=True))
    return out


def build(v=None, st=None):
    if v is None:  # 12/23: the shape in use lives in abyss_forms.py; a / b / c below are the 12/04 roughs
        import abyss_forms
        return abyss_forms.build('bone_picker', PIV, st or STAGE or 1)
    v = v or PICK_V
    k = dict(v=v, st=st or STAGE or 1)
    return body(k) + head(k) + legs(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 平たい甲に骨の束', 'B': 'B 丸い甲（団子）に骨の束', 'C': 'C 細長い甲（蟻）・触角'}


def sil_sheet(out):
    views = [('前', 0, 0), ('横', 90, 0), ('斜め', -35, 20)]
    W, H = 300, 220
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('ABC'):
        F = build(v, 1)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 30.0, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/abyss_bone_picker_mesh_sil_1204.png'))
    elif cmd == 'bb':
        st = int(sys.argv[4]) if len(sys.argv) > 4 else 1
        F = build(sys.argv[2], st)
        K.to_bb(F, skeleton(), sys.argv[3], name='abyss_bone_picker_s%d' % st)
        print('parts', len(F), 'tris', tri_count(F))
