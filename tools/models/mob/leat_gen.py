# -*- coding: utf-8 -*-
"""灯喰い lamp_eater のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/leat_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/leat_gen.py bb <案> <出力.bbmodel>
モチーフ（lamp_eater_final.py）: 深淵だけの敵（黒い口の球）。灯りへ寄って消し、光の術の灯りも食う。前は -Z。wing_l は -X。
煤の黒い球の前の下半分が大きな口（骨 jaw。下あごの殻が X +40 で下へ開く）・上下の骨の白い牙・口の上に小さな灰の目・
左右に高く掲げた破れた煤の翼（骨の指と膜）・背と尾に垂れる煤の房。光る所は口の奥の呑んだ灯（桃色）だけ。
材質: sh 煤の黒 / dk 口の奥 / bn 骨の白（唇・牙・指）/ wg 暗い灰紫の膜 / ey 灰の目 / gl 呑んだ灯（光る）。
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
SKEL = json.loads((ROOT / 'tools/sources/lamp_eater_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 9, 0)
PICK_V = 'C'
STAGE = 0
TH = 0.2


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def _arc(c, rx, ry, a0, a1, n, z):
    t = np.radians(np.linspace(a0, a1, n))
    return [P(c[0] + rx * np.cos(a), c[1] + ry * np.sin(a), z) for a in t]


def body(k):
    v = k['v']
    out = []
    out.append(K.blob('ball', 'body', 'sh', P(0, 7.6, 0.4), [5.8, 6.0, 5.6], 12, 6))
    out.append(K.blob('maw', 'body', 'dk', P(0, 5.4, -4.7), [3.9, 2.3, 1.5], 10, 4))
    out.append(K.blob('lamp', 'body', 'gl', P(0, 5.2, -6.0), [1.0, 0.9, 0.5], 7, 3))
    # 上の唇（口の上の縁の弧）と上の牙
    lip = _arc(P(0, 4.9, 0), 4.0, 2.7, 175, 5, 7, -5.6)
    out.append(K.tube('lip_up', 'body', 'bn', lip, [0.45] * len(lip), 5))
    for i, x in enumerate((-2.7, -1.4, 0.0, 1.4, 2.7)):
        y0 = 4.9 + 2.7 * np.sqrt(max(0.0, 1 - (x / 4.0) ** 2)) - 0.3
        ln = 1.9 if i in (1, 3) else 1.3
        out.append(K.tube('fang_u%d' % i, 'body', 'bn', [P(x, y0, -5.75), P(x * 0.95, y0 - ln, -5.9)], [0.42, 0.0], 4, tip1=True))
    for s in (-1, 1):
        out.append(K.blob('eye%d' % (s > 0), 'body', 'ey', P(s * 1.7, 10.4, -4.95), [0.55, 0.5, 0.4], 5, 3))
    # 背と尾に垂れる煤の房
    tufts = [((0, 12.6, 4.2), (0, 10.4, 7.0), (0, 7.2, 8.2)), ((-2.6, 11.4, 4.6), (-3.4, 8.8, 6.8), (-3.6, 5.8, 7.2)),
             ((2.6, 11.4, 4.6), (3.4, 8.8, 6.8), (3.6, 5.8, 7.2)), ((0, 2.4, 3.6), (0, 0.4, 5.0), (0, -1.0, 6.2))]
    big = 1.35 if v in ('B', 'C') else 1.0
    for i, pts in enumerate(tufts):
        pts = [P(*p) for p in pts]
        pts[2] = pts[1] + (pts[2] - pts[1]) * big
        out.append(K.tube('tuft%d' % i, 'body', 'sh', pts, [1.1, 0.8, 0.0], 5, tip1=True, flat=0.35, up=(1, 0, 0)))
    if v == 'C':  # 頭の上の煤の棘の冠
        for i, (x, z, h) in enumerate(((0, -1.2, 3.4), (-2.2, -0.4, 2.4), (2.2, -0.4, 2.4), (-1.2, 1.8, 2.0), (1.2, 1.8, 2.0))):
            b = P(x, 13.0 - abs(x) * 0.25, z)
            out.append(K.tube('crown%d' % i, 'body', 'sh', [b, b + P(x * 0.3, h, z * 0.2 - 0.4)], [0.8, 0.0], 5, tip1=True))
    return out


def jaw(k):
    out = []
    out.append(K.blob('chin', 'jaw', 'sh', P(0, 3.0, -3.4), [4.5, 1.9, 2.6], 10, 4))
    lip = _arc(P(0, 4.0, 0), 3.9, 1.3, 185, 355, 7, -5.4)
    out.append(K.tube('lip_lo', 'jaw', 'bn', lip, [0.4] * len(lip), 5))
    for i, x in enumerate((-2.0, -0.7, 0.7, 2.0)):
        y0 = 4.0 - 1.3 * np.sqrt(max(0.0, 1 - (x / 3.9) ** 2)) + 0.3
        out.append(K.tube('fang_l%d' % i, 'jaw', 'bn', [P(x, y0, -5.5), P(x * 0.95, y0 + 1.3, -5.65)], [0.38, 0.0], 4, tip1=True))
    return out


def _wst(v):
    """翼の膜の外形: (外への距離 |x|, 下の縁 y, 上の縁 y)。根もと → 先。下の縁は指の間で破れて上へ食い込む。"""
    st = [(4.4, 9.0, 12.4), (6.6, 9.8, 14.8), (8.4, 11.6, 16.4), (10.2, 10.6, 17.4), (12.0, 13.0, 18.0), (13.6, 12.4, 18.2), (15.2, 15.4, 17.8)]
    if v in ('B', 'C'):
        st[2] = (8.4, 13.0, 16.4)
        st[4] = (12.0, 14.8, 18.0)
        st.append((16.4, 17.4, 17.6))
    return st


def wing(k, bone, s):
    v = k['v']
    out = []
    st = _wst(v)
    rings = []
    for a, yb, yt in st:
        z = 1.0 + 0.18 * a
        x = s * a
        ym = (yb + yt) / 2
        rings.append([P(x, yt, z), P(x, ym, z + TH), P(x, yb, z), P(x, ym, z - TH)])
    out.append(K.loft('memb_' + bone[-1], bone, 'wg', rings))
    # 骨の指: 上の縁に沿う腕と、肘から下の縁の尖りへ下りる 2 本（膜の前の面に乗る）
    fz = -TH - 0.3
    top = [P(s * a, yt + 0.25, 1.0 + 0.18 * a + fz) for a, yb, yt in st[::2]] + [P(s * (st[-1][0] + 1.2), st[-1][2] + 1.0, 1.0 + 0.18 * st[-1][0] + fz)]
    out.append(K.tube('arm_' + bone[-1], bone, 'bn', [P(s * 3.6, 11.4, 1.6 + fz)] + top, [0.6] + [0.5, 0.45, 0.4, 0.3] [:len(top) - 1] + [0.0], 5, tip1=True))
    elbow = P(s * 8.4, 16.6, 1.0 + 0.18 * 8.4 + fz)
    for j, idx in enumerate((3, 5)):
        a, yb, yt = st[idx]
        out.append(K.tube('fing_%s%d' % (bone[-1], j), bone, 'bn', [elbow, P(s * a, yb, 1.0 + 0.18 * a + fz)], [0.32, 0.12], 4))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    out = body(k) + jaw(k)
    for bone in ('wing_l', 'wing_r'):
        out += wing(k, bone, 1 if PIV[bone][0] > 0 else -1)
    return out


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 黒い口の球と破れた翼（ラフ）', 'B': 'B 深く破れた翼と長い煤の房', 'C': 'C B ＋頭の上の煤の棘の冠'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', -35, 20)]
    W, H = 300, 240
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('ABC'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 8.0, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/lamp_eater_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='lamp_eater')
        print('parts', len(F), 'tris', tri_count(F))
