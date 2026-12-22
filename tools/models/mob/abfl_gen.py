# -*- coding: utf-8 -*-
"""骨笛 abyss_bone_flute のメッシュの出発点（12/04、docs/STYLE.md。道具は lordmesh.py。段は abyss_bone_flute_s1〜s3）。

  python -I tools/models/mob/abfl_gen.py sil [<出力.png>]          # シルエット 3 案（頭蓋の作りが違う 3 つ、形 1）
  python -I tools/models/mob/abfl_gen.py bb <案> <出力.bbmodel> [段]
モチーフ（abyss_bone_flute_final.py・ラフ A「笛の頭蓋」）: 骨の層に浮かぶ頭蓋。顎から骨の笛が斜め前へ出て、音で骨の仲間を呼ぶ。
背へ垂れる脊椎の尾（先に熾の玉）。前は -Z。骨は今の geo のまま（root > head > jaw / tail、1 単位 = 1 画素）。
段: 1 元の形 / 2 歪み（頭蓋に光る割れ目・眼窩が大きな穴・両側に角）/ 3 崩れ（頭蓋の上半分が割れて浮く欠片、笛と顎と尾は残る）。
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
SKEL = json.loads((ROOT / 'tools/sources/abyss_bone_flute_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 6, 0)
PICK_V = 'A'
STAGE = 1


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def skull(k):
    v, st = k['v'], k['st']
    out = []
    h = PIV['head']
    if v == 'A':  # 丸い頭蓋: 大きな脳殻、張り出した眉、短い顔
        c = h + P(0, 0.6, 0.6)
        if st < 3:
            out.append(K.blob('cran', 'head', 'bn', c, [3.4, 3.0, 3.6], 10, 5))
        else:  # 崩れ: 下半分だけ残り、上の欠片 3 つが浮く
            out.append(K.blob('cran', 'head', 'bn', c + P(0, -1.0, 0), [3.2, 1.8, 3.4], 10, 4))
            for i, (o, r, rot) in enumerate((((-1.6, 3.4, 0.4), (1.8, 0.8, 2.2), (14, 30, -20)), ((1.8, 3.8, 1.0), (1.6, 0.7, 2.0), (-10, -40, 24)), ((0.2, 5.4, -0.6), (1.4, 0.6, 1.4), (30, 10, 8)))):
                out.append(K.blob('shard%d' % i, 'head', 'bn', c + P(*o), list(r), 6, 3, rot=K.rot_m(*rot)))
        out.append(K.tube('brow', 'head', 'ca', [c + P(-3.0, 0.6, -2.6), c + P(0, 1.0, -3.4), c + P(3.0, 0.6, -2.6)], [1.0, 1.1, 1.0], 6, flat=0.6, up=(0, 0, 1)))
        out.append(K.blob('face', 'head', 'bn', h + P(0, -0.8, -2.0), [2.4, 1.8, 1.8], 8, 4))
        er = 1.0 if st == 1 else 1.4
        for s in (-1, 1):
            out.append(K.blob('sock%d' % (s > 0), 'head', 'dk', c + P(s * 1.4, -0.4, -3.0), [er, er * 0.9, 0.7], 8, 3))
            out.append(K.blob('eye%d' % (s > 0), 'head', 'gl', c + P(s * 1.4, -0.4, -3.55), [0.4, 0.4, 0.3], 4, 2))
        if st >= 2:  # 両側に生える角（左右で長さが違う）
            for s in (-1, 1):
                ln = 4.2 if s > 0 else 3.0
                b0 = c + P(s * 2.8, 1.6, 0.4)
                out.append(K.tube('horn%d' % (s > 0), 'head', 'ca', [b0 - P(s * 0.8, 0, 0), b0 + P(s * ln * 0.6, ln * 0.4, 0.6), b0 + P(s * ln, ln * 0.2, 1.8)], [0.8, 0.55, 0.0], 5, tip1=True))
    elif v == 'B':  # 長い鳥の頭蓋: 嘴そのものが笛
        c = h + P(0, 0.4, 0.8)
        out.append(K.blob('cran', 'head', 'bn', c, [2.6, 2.6, 3.0], 10, 5))
        out.append(K.tube('face', 'head', 'bn', [c + P(0, -0.4, -2.0), c + P(0, -1.0, -5.0), c + P(0, -1.6, -8.0)], [1.8, 1.2, 0.6], 6))
        for s in (-1, 1):
            out.append(K.blob('sock%d' % (s > 0), 'head', 'dk', c + P(s * 1.6, 0.2, -1.4), [0.9, 0.9, 0.7], 8, 3))
    else:  # C 笛が頭蓋を貫く: 笛が左の眼窩から後頭へ抜ける
        c = h + P(0, 0.6, 0.6)
        out.append(K.blob('cran', 'head', 'bn', c, [3.0, 3.2, 3.2], 10, 5))
        out.append(K.tube('pierce', 'head', 'ca', [c + P(1.4, -0.2, -6.0), c + P(-0.6, 0.6, 4.6)], [0.7, 0.7], 6))
    return out


def jaw_flute(k):
    v = k['v']
    out = []
    j = PIV['jaw']
    out.append(K.tube('mand', 'jaw', 'bn', [j + P(0, 0.4, 1.4), j + P(0, -0.4, -0.6), j + P(0, -0.6, -2.0)], [2.0, 1.8, 1.2], 6, flat=0.55, up=(1, 0, 0)))
    for i in range(4):  # 歯
        x = -1.2 + i * 0.8
        out.append(K.tube('tooth%d' % i, 'jaw', 'ca', [j + P(x, -0.2, -1.6), j + P(x, 0.7, -1.8)], [0.25, 0.0], 4, tip1=True))
    if v != 'B':  # 顎から斜め前下へ出る骨の笛（穴 3 つが熾）
        f0, f1 = j + P(0.4, -0.4, -1.4), j + P(1.6, -3.0, -9.0)
        out.append(K.tube('flute', 'jaw', 'ca', [f0, (f0 + f1) / 2, f1], [0.7, 0.65, 0.8], 7))
        out.append(K.tube('bell', 'jaw', 'ca', [f1 - (f1 - f0) * 0.04, f1 + (f1 - f0) * 0.06], [0.9, 1.3], 7))
        for i in range(3):
            q = f0 + (f1 - f0) * (0.35 + 0.17 * i)
            out.append(K.blob('hole%d' % i, 'jaw', 'gl', q + P(0, 0.62, 0), [0.28, 0.12, 0.28], 4, 2))
    return out


def tail(k):
    out = []
    t = PIV['tail']
    pts = [t + P(0, 0.4, -0.6), t + P(0, 0.0, 2.4), t + P(0, -1.0, 5.0), t + P(0, -2.6, 7.0), t + P(0, -4.0, 8.4)]
    out.append(K.tube('spine', 'tail', 'ca', pts, [0.7, 0.6, 0.5, 0.45, 0.4], 6))
    for i in range(1, 4):  # 椎骨の節
        out.append(K.blob('vert%d' % i, 'tail', 'bn', pts[i], [0.75, 0.75, 0.55], 6, 3))
    out.append(K.blob('orb', 'tail', 'gl', pts[-1] + P(0, -0.5, 0.3), [0.7, 0.7, 0.7], 6, 3))
    return out


def build(v=None, st=None):
    if v is None:  # 12/23: the shape in use lives in abyss_forms.py; a / b / c below are the 12/04 roughs
        import abyss_forms
        return abyss_forms.build('bone_flute', PIV, st or STAGE or 1)
    v = v or PICK_V
    k = dict(v=v, st=st or STAGE or 1)
    return skull(k) + jaw_flute(k) + tail(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 丸い頭蓋（眉が張る・顎から笛）', 'B': 'B 鳥の頭蓋（嘴が笛）', 'C': 'C 笛が頭蓋を貫く'}


def sil_sheet(out):
    views = [('前', 0, 0), ('横', 90, 0), ('斜め', -35, 15)]
    W, H = 300, 260
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('ABC'):
        F = build(v, 1)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 14.0, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/abyss_bone_flute_mesh_sil_1204.png'))
    elif cmd == 'bb':
        st = int(sys.argv[4]) if len(sys.argv) > 4 else 1
        F = build(sys.argv[2], st)
        K.to_bb(F, skeleton(), sys.argv[3], name='abyss_bone_flute_s%d' % st)
        print('parts', len(F), 'tris', tri_count(F))
