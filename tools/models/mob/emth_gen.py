# -*- coding: utf-8 -*-
"""火の粉蛾 ember_moth のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/emth_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/emth_gen.py bb <案> <出力.bbmodel>
モチーフ（ember_moth_final.py）: 余燼の背の小さな飛ぶ敵。3〜6 体の群れで、いちばん熱いものへ寄る。死ぬと火の粉が散る。
geo の root が Y 180° 回るので、geo の座標では頭が +Z。骨は今の geo のまま（wing_l は +X）。
燃え殻のような灰色の大きな前翅と小さな後翅（薄い板。上下の両面に絵）・翅の縁は焼けて欠け、欠けた縁が燠で赤く残る（光る所はここだけ）・
翅の真ん中に黒い目玉の紋・白い灰の毛の襟・羽根飾りの触角・灰の帯のある黒い腹。
翅の外形は outline(<部品の名>) が返す（絵が同じ式から縁を求める）。
材質: wg 灰の翅 / bk 煤の黒の体 / ash 灰の白の襟と触角 / ey 黒い目。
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
SKEL = json.loads((ROOT / 'tools/sources/ember_moth_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 8.5, 0)
PICK_V = 'B'
STAGE = 0
TILT = math.tan(math.radians(12))
TH = 0.14  # 翅の厚さの半分


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


def _stations(kind, v):
    """翅の外形: (外への距離 |x|, 後ろの縁 z, 前の縁 z) の列。根もと → 先。欠けは B で深く。"""
    if kind == 'fore':
        st = [(0.8, 0.2, 4.6), (2.6, -0.6, 7.2), (5.0, -1.2, 8.6), (7.4, -1.4, 9.0), (9.6, -0.8, 8.4), (11.4, 0.4, 7.2), (12.6, 2.2, 5.6)]
        if v == 'B':
            st[3] = (7.4, -0.3, 8.0)   # 後ろの縁の焼けた欠け
            st[5] = (11.4, 0.4, 6.0)   # 前の縁の欠け
        if v == 'C':
            st = [(a * 1.12, b - 0.4, c + 0.5) for a, b, c in st]
    else:
        st = [(0.8, -0.4, 1.4), (2.4, -2.6, 1.6), (4.6, -4.6, 1.2), (6.8, -5.6, 0.4), (8.4, -5.0, -1.0), (9.2, -3.8, -2.2)]
        if v == 'B':  # 後翅の尾
            st = st[:4] + [(7.6, -7.4, -0.6), (8.2, -9.6, -2.6), (8.5, -10.4, -3.4)]
    return st


def outline(name, v=None):
    """部品の名（fore_l・hind_r など）から翅の外形の多角形（|x|, z）。最後の辺が根もと。"""
    v = v or PICK_V
    st = _stations('fore' if name.startswith('fore') else 'hind', v)
    front = [(a, c) for a, b, c in st]
    back = [(a, b) for a, b, c in st][::-1]
    return np.array(front + back)


def wing(name, bone, s, kind, v):
    rings = []
    for a, zb, zf in _stations(kind, v):
        x = s * a
        y = 8.5 + max(0.0, a - 2.0) * TILT
        zm = (zb + zf) / 2
        rings.append([P(x, y, zf), P(x, y + TH, zm), P(x, y, zb), P(x, y - TH, zm)])
    return K.loft(name, bone, 'wg', rings)


def body(k):
    v = k['v']
    out = []
    out.append(K.blob('thorax', 'body', 'bk', P(0, 8.2, 1.4), [2.1, 1.9, 2.6], 8, 4))
    out.append(K.blob('collar', 'body', 'ash', P(0, 8.7, 3.6), [2.5, 1.7, 1.3], 8, 4))
    out.append(K.tube('abd', 'body', 'bk', [P(0, 8.0, -0.4), P(0, 7.8, -3.4), P(0, 7.6, -6.6), P(0, 7.6, -9.4)], [1.8, 1.7, 1.2, 0.0], 7, tip1=True))
    for s in (-1, 1):
        for i, z in enumerate((3.6, 1.6, -0.4)):
            out.append(K.tube('leg%d%d' % (s > 0, i), 'body', 'bk', [P(s * 1.2, 7.0, z), P(s * 2.8, 6.2, z + 0.3 * (1 - i)), P(s * 3.4, 4.6, z + 0.6 * (1 - i))], [0.32, 0.26, 0.0], 4, tip1=True))
    for s, sd in ((1, 'l'), (-1, 'r')):
        out.append(wing('fore_' + sd, 'wing_' + sd, s, 'fore', v))
        out.append(wing('hind_' + sd, 'wing_' + sd, s, 'hind', v))
    return out


def head(k):
    out = []
    out.append(K.tube('neck', 'head', 'bk', [P(0, 8.2, 3.4), P(0, 8.2, 4.8)], [1.2, 1.3], 6))
    out.append(K.blob('face', 'head', 'bk', P(0, 8.2, 5.3), [1.5, 1.4, 1.2], 7, 4))
    for s in (-1, 1):
        out.append(K.blob('eye%d' % (s > 0), 'head', 'ey', P(s * 1.3, 8.3, 5.6), [0.75, 0.9, 0.8], 6, 3))
        b = P(s * 0.6, 9.3, 5.8)
        out.append(K.tube('ant%d' % (s > 0), 'head', 'ash', [b, b + P(s * 0.8, 1.4, 1.0), b + P(s * 1.7, 2.8, 2.0), b + P(s * 2.2, 3.6, 2.6)], [0.25, 0.9, 0.7, 0.0], 5, tip1=True, flat=0.3, up=(0, 0, 1)))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return body(k) + head(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 燃え殻の翅（ラフ）', 'B': 'B 深い焼けの欠けと後翅の尾', 'C': 'C 広い翅'}


def sil_sheet(out):
    views = [('上', 0, 80), ('前', 180, 5), ('斜め', 145, 30)]
    W, H = 300, 260
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('ABC'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 9.0, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/ember_moth_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='ember_moth')
        print('parts', len(F), 'tris', tri_count(F))
