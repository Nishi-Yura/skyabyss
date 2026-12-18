# -*- coding: utf-8 -*-
"""迷い灯 stray_wisp のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/stws_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/stws_gen.py bb <案> <出力.bbmodel>
モチーフ（stray_wisp_final.py）: 草原の夜に浮く青い灯。前は -Z。骨は今の geo のまま（core / cage / tail / mote_a / mote_b）。
道に落ちた古い角灯の枠（cage。錆びた鉄と苔。屋根は 7° 傾き、角の柱が 1 本折れて上の折れ端は外へ垂れ、底板は半分欠ける。
屋根の上にひねった吊り環）の中に青白い炎（core。下は丸く、上は舌が何枚も割れて尖る。黒い二つの目の穴は絵）。
欠けた底から炎の尾（tail）が細く揺れて垂れ、まわりを小さな火の粉（mote_a・mote_b）が回る。
関節: 尾の根は炎の底の中。枠は炎の舌が屋根の下に届いて重なる。火の粉は離れて浮く。
材質: ir 錆びた鉄 / ms 苔 / fl 炎（光る）。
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
SKEL = json.loads((ROOT / 'tools/sources/stray_wisp_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 17, 0)
PICK_V = 'C'
STAGE = 0
UX = np.array((1.0, 0.0, 0.0))
UY = np.array((0.0, 1.0, 0.0))
UZ = np.array((0.0, 0.0, 1.0))
TILT = K.rot_m(rz=7)
ROOF_C = np.array((0.0, 23.0, 0.0))


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def sq(y, h, cx=0.0, cz=0.0, x0=None):
    pts = [P(cx - h, y, cz - h), P(cx + h, y, cz - h), P(cx + h, y, cz + h), P(cx - h, y, cz + h)]
    if x0 is not None:
        pts = [P(min(p[0], x0), p[1], p[2]) for p in pts]
    return pts


def tilt(pts):
    return [ROOF_C + TILT @ (p - ROOF_C) for p in pts]


def cage(k):
    v = k['v']
    out = []
    out.append(K.loft('roof', 'cage', 'ir', [tilt(sq(22.4, 3.5)), tilt(sq(23.2, 3.5)), tilt(sq(23.6, 2.2)), tilt(sq(24.2, 1.2))]))
    top = ROOF_C + TILT @ (P(0, 24.0, 0) - ROOF_C)
    R = 1.3 if v == 'A' else 1.6
    ring = [top + TILT @ P(R * math.sin(t) * math.cos(math.radians(30)), R + R * math.cos(t) * -1 + 0.2, R * math.sin(t) * math.sin(math.radians(30)))
            for t in np.linspace(0, 2 * math.pi, 9)]
    ring[-1] = ring[0] + P(0.001, 0, 0)
    out.append(K.tube('ring', 'cage', 'ir', ring, 0.32, 4))
    # 屋根から炎の中へ下りる芯の吊り棒（枠と炎をつなぐ）
    out.append(K.tube('wick', 'cage', 'ir', [tilt([P(0, 22.8, 0)])[0], P(0, 19.2, 0)], [0.45, 0.4], 5))
    # 底板（半分欠ける）と欠けた端の小片
    out.append(K.loft('floor', 'cage', 'ir', [sq(14.4, 3.3, x0=0.8), sq(15.2, 3.3, x0=0.8)]))
    out.append(K.blob('floor_chip', 'cage', 'ir', P(1.4, 14.8, 1.9), [0.7, 0.4, 0.9], 5, 2, rot=K.rot_m(ry=20, rz=-10)))
    # 柱 3 本と、折れた柱（根の短い残りと、上から外へ垂れる折れ端）
    for j, (x, z) in enumerate(((-2.8, -2.8), (-2.8, 2.8), (2.8, -2.8))):
        b = P(x, 15.0, z)
        t = tilt([P(x, 22.6, z)])[0]
        out.append(K.tube('post%d' % j, 'cage', 'ir', [b, t], 0.45, 4, phase=math.pi / 4))
    out.append(K.tube('stump', 'cage', 'ir', [P(2.8, 15.0, 2.8), P(2.8, 16.4, 2.8), P(2.9, 16.6, 2.7)], [0.45, 0.45, 0.25], 4, phase=math.pi / 4))
    hang = tilt([P(2.8, 22.6, 2.8)])[0]
    out.append(K.tube('broken', 'cage', 'ir', [hang + P(0, 0.2, 0), hang + P(0.6, -1.6, 0.4), hang + P(1.4, -3.0, 0.8)], [0.45, 0.42, 0.2], 4, phase=math.pi / 4))
    # 前と左の帯
    out.append(K.tube('band_f', 'cage', 'ir', [P(-2.8, 20.9, -2.9), P(2.8, 21.2, -2.9)], 0.3, 4))
    out.append(K.tube('band_l', 'cage', 'ir', [P(-2.9, 20.9, -2.8), P(-2.9, 20.9, 2.8)], 0.3, 4))
    if v == 'C':   # 屋根の苔
        for j, (x, z, r) in enumerate(((-1.8, 1.4, 1.1), (1.2, -2.0, 0.9), (2.2, 1.6, 0.7))):
            c = tilt([P(x, 23.4, z)])[0]
            out.append(K.blob('moss%d' % j, 'cage', 'ms', c, [r * 1.3, r * 0.6, r * 1.3], 6, 3))
    return out


def core(k):
    v = k['v']
    S = 1.0 if v == 'A' else 1.15
    out = [K.blob('flame', 'core', 'fl', P(0, 17.6, 0), [2.4 * S, 2.6 * S, 2.4 * S], 9, 5)]
    out.append(K.tube('flame_up', 'core', 'fl', [P(0, 18.0, 0), P(0, 20.6, 0), P(0.3, 23.2 * 1.0, 0)], [2.2 * S, 1.6 * S, 0.0], 8, tip1=True))
    for j, a in enumerate(range(0, 360, 72)):
        t = math.radians(a + 20)
        d = P(math.sin(t), 0, math.cos(t))
        b = P(0, 18.6, 0) + d * 1.2 * S
        out.append(K.tube('tongue%d' % j, 'core', 'fl', [b, b + d * 0.9 * S + P(0, 1.8, 0), b + d * (0.6 + 0.3 * (j % 2)) * S + P(0, 3.4 + 0.8 * (j % 2), 0) * S],
                          [0.9 * S, 0.6 * S, 0.0], 5, flat=0.45, up=np.cross(d, UY), tip1=True))
    return out


def tail(k):
    pv = PIV['tail']
    return [K.tube('tail', 'tail', 'fl', [pv + P(0, 2.0, 0), pv + P(0, -0.8, 0), pv + P(0.6, -3.4, 0.4), pv + P(-0.2, -5.4, 0.6), pv + P(0.3, -6.8, 0.4)],
                   [1.6, 1.3, 0.9, 0.5, 0.0], 6, tip1=True)]


def motes(k):
    out = []
    for bone, pts in (('mote_a', ((5.0, 20.0, 0.0, 0.8), (-5.0, 21.4, 2.0, 0.55))), ('mote_b', ((0.1, 17.2, 5.0, 0.8), (1.0, 14.6, -5.0, 0.55)))):
        for j, (x, y, z, r) in enumerate(pts):
            out.append(K.blob('%s%d' % (bone, j), bone, 'fl', P(x, y, z), [r, r * 1.3, r], 5, 2, rot=K.rot_m(ry=45)))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return core(k) + cage(k) + tail(k) + motes(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 迷い灯（ラフ）', 'B': 'B 炎の舌と吊り環を大きく', 'C': 'C B に屋根の苔'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', -35, 15)]
    W, H = 300, 320
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('ABC'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 12.0, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/stray_wisp_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='stray_wisp')
        print('parts', len(F), 'tris', tri_count(F))
