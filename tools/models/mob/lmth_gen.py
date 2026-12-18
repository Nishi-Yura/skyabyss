# -*- coding: utf-8 -*-
"""灯蛾 lamp_moth のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/lmth_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/lmth_gen.py bb <案> <出力.bbmodel>
モチーフ（lamp_moth_final.py）: 終章の島 2「灯の島」の敵。灯台の光から生まれる白金の蛾で、ふわりと寄って触れる 1 秒前に強く光る。前は -Z。wing_l は -X。
白い毛の太い胸・後ろへ細る節の腹の先に金の枠の小さな灯籠（尾の灯）・頭の左右に黒い大きな複眼と金の羽毛の触角・
左右に大きく開いた尖った前翅と丸い後翅（前の縁に金の翅脈）。光る所は腹の先の灯籠だけ。
材質: fu 白〜灰青の毛 / wg 翅 / au 白金 / ey 暗い灰青の複眼 / gl 灯籠の灯（光る）。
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
SKEL = json.loads((ROOT / 'tools/sources/lamp_moth_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 9, 1)
PICK_V = 'D'
STAGE = 0
TH = 0.18
TILT = 0.14


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def _st(kind, v):
    """翅の外形: (外への距離 |x|, 前の縁 z, 後ろの縁 z)。根もと → 先。"""
    if kind == 'fore' and v == 'D':
        return [(0.9, -1.8, 0.6), (3.0, -3.0, 2.0), (5.6, -4.0, 2.6), (8.4, -4.8, 2.0), (10.8, -5.2, 0.2), (12.6, -5.0, -2.4), (13.2, -4.6, -3.8)]
    if kind == 'hind' and v == 'D':  # 後翅の先が細い尾になって後ろへ垂れる
        return [(0.9, 0.8, 2.8), (2.6, 1.0, 5.4), (4.4, 1.4, 7.2), (5.8, 2.2, 8.4), (6.0, 6.0, 9.8), (5.6, 8.8, 10.8), (5.8, 11.2, 12.2), (6.3, 13.2, 13.6)]
    if kind == 'fore':
        return [(0.9, -1.6, 0.4), (3.0, -2.6, 1.4), (5.5, -3.4, 1.6), (8.0, -4.0, 0.8), (10.2, -4.4, -1.2), (11.8, -4.4, -3.4)]
    st = [(0.9, 0.6, 2.8), (2.6, 0.9, 5.0), (4.6, 1.3, 6.6), (6.4, 2.0, 7.4), (7.8, 3.2, 6.8), (8.4, 4.2, 5.4)]
    if v == 'C':  # 後翅の長い尾
        st = st[:4] + [(6.6, 3.6, 9.4), (6.4, 5.0, 12.4), (6.6, 6.0, 13.6)]
    return st


def _y(a):
    return 9.2 + max(0.0, a - 2.0) * TILT


def wing(k, bone, s):
    v = k['v']
    out = []
    for kind in ('fore', 'hind'):
        st = _st(kind, v)
        rings = []
        for a, zf, zb in st:
            x = s * a
            y = _y(a) + (0.0 if kind == 'fore' else -0.25)
            zm = (zf + zb) / 2
            rings.append([P(x, y, zf), P(x, y + TH, zm), P(x, y, zb), P(x, y - TH, zm)])
        out.append(K.loft('%s_%s' % (kind, bone[-1]), bone, 'wg', rings))
        # 前の縁の金の翅脈（膜の上の面に乗る）
        yo = 0.0 if kind == 'fore' else -0.25
        vein = [P(s * a, _y(a) + yo + TH + 0.12, zf + 0.25) for a, zf, zb in st[:-1]] + [P(s * st[-1][0], _y(st[-1][0]) + yo + TH + 0.1, (st[-1][1] + st[-1][2]) / 2)]
        out.append(K.tube('vein%s_%s' % (kind[0], bone[-1]), bone, 'au', vein, [0.3] * (len(vein) - 1) + [0.0], 4, tip1=True))
    return out


def body(k):
    v = k['v']
    out = []
    out.append(K.blob('thorax', 'body', 'fu', P(0, 9.0, -0.6), [2.6, 2.4, 2.8], 10, 5))
    seg = [(P(0, 8.8, 1.8), 2.0), (P(0, 8.4, 3.4), 1.8), (P(0, 7.9, 4.9), 1.45), (P(0, 7.4, 6.2), 1.0)]
    if v == 'D':
        seg = seg + [(P(0, 7.3, 6.8), 0.9)]
    out.append(K.tube('abdomen', 'body', 'fu', [p for p, r in seg], [r for p, r in seg], 8))
    # 尾の灯籠（金の上下の蓋と灯）
    if v == 'D':  # 尾の先が灯台の灯室: 下の輪・4 本の柱・光る芯・とがった屋根と玉
        out.append(K.tube('lamp_base', 'body', 'au', [P(0, 7.3, 6.5), P(0, 7.2, 7.2)], [1.25, 1.35], 8))
        out.append(K.blob('lamp', 'body', 'gl', P(0, 7.1, 8.3), [0.95, 0.95, 1.15], 6, 3))
        for i in range(4):
            a = i * math.pi / 2 + math.pi / 4
            o = P(math.cos(a) * 1.05, math.sin(a) * 1.05, 0)
            out.append(K.tube('post%d' % i, 'body', 'au', [P(0, 7.2, 7.0) + o, P(0, 7.0, 9.6) + o], [0.22, 0.22], 4))
        out.append(K.tube('lamp_roof', 'body', 'au', [P(0, 7.0, 9.4), P(0, 7.0, 10.0), P(0, 6.9, 11.4)], [1.45, 1.2, 0.0], 8, tip1=True))
        out.append(K.blob('lamp_fin', 'body', 'au', P(0, 6.9, 11.5), [0.35, 0.35, 0.35], 5, 3))
    else:
        out.append(K.blob('lamp_cap', 'body', 'au', P(0, 7.3, 6.75), [0.9, 0.9, 0.45], 6, 3))
        out.append(K.blob('lamp', 'body', 'gl', P(0, 7.2, 7.55), [0.75, 0.8, 0.5], 6, 3))
        out.append(K.blob('lamp_foot', 'body', 'au', P(0, 7.1, 8.25), [0.55, 0.55, 0.35], 6, 3))
    if v in ('B', 'D'):  # 胸の前の毛の襟
        for i, (x, y) in enumerate(((-1.6, 10.6), (0.0, 11.2), (1.6, 10.6), (-2.2, 8.8), (2.2, 8.8))):
            b = P(x, y, -2.0)
            out.append(K.tube('ruff%d' % i, 'body', 'fu', [b, b + P(x * 0.35, (y - 9.0) * 0.4, -1.6)], [0.9, 0.0], 5, tip1=True))
    return out


def head(k):
    v = k['v']
    out = []
    out.append(K.blob('head', 'head', 'fu', P(0, 9.4, -3.4), [1.6, 1.5, 1.3], 8, 4))
    for s in (-1, 1):
        out.append(K.blob('eye%d' % (s > 0), 'head', 'ey', P(s * 1.45, 9.6, -3.8), [1.1, 1.25, 1.1], 7, 4))
        base = P(s * 0.6, 10.6, -4.0)
        pts = [base, base + P(s * 0.6, 1.8, -0.4), base + P(s * 1.3, 3.6, -0.2), base + P(s * 1.7, 5.0, 0.4)]
        out.append(K.tube('ant%d' % (s > 0), 'head', 'au', pts, [0.25, 0.85, 0.75, 0.0], 5, tip1=True, flat=0.22, up=(1, 0, 0)))
        if v in ('B', 'D'):
            for j, t in enumerate((0.2, 0.4, 0.6, 0.8) if v == 'D' else (0.35, 0.6)):
                q = pts[1] + (pts[2] - pts[1]) * t
                out.append(K.tube('barb%d%d' % (s > 0, j), 'head', 'au', [q, q + P(s * 1.0, 0.5, 0.2)], [0.18, 0.0], 3, tip1=True))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    out = body(k) + head(k)
    for bone in ('wing_l', 'wing_r'):
        out += wing(k, bone, 1 if PIV[bone][0] > 0 else -1)
    return out


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 尖った前翅と丸い後翅（ラフ）', 'B': 'B 胸の毛の襟と枝の触角', 'C': 'C 後翅の長い尾', 'D': 'D 尾の先が灯台の灯室・広い前翅・垂れる後翅の尾'}


def sil_sheet(out):
    views = [('上', 0, 70), ('前', 0, 8), ('斜め', -35, 25)]
    W, H = 300, 240
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('BD'):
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
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/lamp_moth_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='lamp_moth')
        print('parts', len(F), 'tris', tri_count(F))
