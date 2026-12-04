# -*- coding: utf-8 -*-
"""側の目 tower_eye のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/twey_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/twey_gen.py bb <案> <出力.bbmodel>
モチーフ（tower_eye_final.py）: あいだの塔の橋の左右の台に据わる目。光線を撃つ。小は 1 倍、大は 1.8 倍で同じ模型。前は -Z。
骨は今の geo のまま（cage の下に eye・shutter_l・shutter_r。どれも軸は (0,22,0)。瞼は y で ±100 度回って前を覆う）。
白い石の段の台座と細る柱・金の襟と杯・傾いた欠けた金の輪と斜めの支柱・輪の中の大きな白い目玉（金の虹彩と縦の瞳孔は絵）・
左右の白い石の瞼の殻（上の腕は頭上の金の軸受けで出会い、下の腕は杯の中へ）・頭上に浮く割れた白い石の尖塔と欠片（塔の砕けた欠片の主題）。
関節: 目玉の下の金の茎は杯の中。瞼の下の腕は杯の中。
材質: ws 白い石 / gd 金 / ey 目玉 / pu 紫の割れ目の力。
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
SKEL = json.loads((ROOT / 'tools/sources/tower_eye_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 24, 0)
PICK_V = 'C'
STAGE = 0
UY = np.array((0.0, 1.0, 0.0))
EYE_C = np.array((0.0, 22.0, -0.6))


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def oct_(y, r, n=8, rot=22.5, cx=0.0, cz=0.0):
    return [P(cx + r * math.sin(math.radians(rot + 360.0 * i / n)), y, cz - r * math.cos(math.radians(rot + 360.0 * i / n))) for i in range(n)]


def sq(y, h, cx=0.0, cz=0.0, rot=45.0):
    return oct_(y, h, 4, rot, cx, cz)


def ring_pt(deg, R=10.6):
    t = math.radians(deg)
    x, z = R * math.sin(t), -R * math.cos(t)
    return P(x, 22.0 + z * math.tan(math.radians(34)), z)


def cage(k):
    v = k['v']
    out = []
    out.append(K.loft('base', 'cage', 'ws', [oct_(0.0, 8.4), oct_(2.2, 8.4), oct_(2.6, 8.0)]))
    out.append(K.loft('band', 'cage', 'gd', [oct_(2.5, 7.0), oct_(3.6, 7.0)]))
    out.append(K.loft('step', 'cage', 'ws', [oct_(3.5, 6.0), oct_(5.2, 5.9), oct_(5.6, 5.4)]))
    if v == 'C':   # 柱が途中で割れ、上の段は紫の力で浮く
        out.append(K.loft('column', 'cage', 'ws', [oct_(5.4, 3.8), oct_(8.2, 3.6), [p + P(0, 0.5 * math.sin(i * 2.1), 0) for i, p in enumerate(oct_(8.6, 3.55))]]))
        out.append(K.loft('column_up', 'cage', 'ws', [[p + P(0, 0.5 * math.sin(i * 2.1 + 1.0), 0) for i, p in enumerate(oct_(9.6, 3.5))], oct_(12.2, 3.2)]))
        for j, a in enumerate((30, 150, 260)):
            t = math.radians(a)
            c = P(4.6 * math.sin(t), 9.1 + 0.3 * j, -4.6 * math.cos(t))
            out.append(K.loft('chip%d' % j, 'cage', 'ws', [sq(c[1] - 0.6, 0.7, c[0], c[2], 20 * j), sq(c[1] + 0.6, 0.5, c[0], c[2], 20 * j)]))
    else:
        out.append(K.loft('column', 'cage', 'ws', [oct_(5.4, 3.8), oct_(12.2, 3.2)]))
    out.append(K.loft('collar', 'cage', 'gd', [oct_(12.0, 4.6), oct_(12.6, 5.6), oct_(13.4, 5.6), oct_(13.8, 4.8)]))
    out.append(K.loft('cup', 'cage', 'ws', [oct_(13.6, 4.0), oct_(15.0, 4.8), oct_(15.8, 5.2)], cap1='flat'))
    # 欠けた金の輪と斜めの支柱
    R0 = 0.8 if v == 'A' else 1.0
    gaps = (2, 3, 9)
    for i in range(12):
        if i in gaps:
            continue
        pts = [ring_pt(i * 30 + 2 + 26 * s / 3) for s in range(4)]
        out.append(K.tube('ring%d' % i, 'cage', 'gd', pts, R0, 6, flat=0.75, up=UY))
    if v != 'A':   # 欠けた口の両端に外へ向く金の棘
        for j, deg in enumerate((58, 122, 268)):
            b = ring_pt(deg)
            d = b - P(0, b[1], 0)
            d = d / np.linalg.norm(d)
            out.append(K.tube('barb%d' % j, 'cage', 'gd', [b - d * 0.4, b + d * 1.6 + P(0, 0.8, 0), b + d * 3.0 + P(0, 1.8, 0)], [0.9, 0.6, 0.0], 5, tip1=True))
    for i, deg in enumerate((45, 135, 225, 315)):
        e = ring_pt(deg)
        out.append(K.tube('strut%d' % i, 'cage', 'gd', [P(e[0] * 0.36, 13.0, e[2] * 0.36), e * P(0.97, 1.0, 0.97)], [0.75, 0.6], 5))
    # 頭上の浮く尖塔
    out.append(K.loft('seat', 'cage', 'gd', [oct_(31.2, 1.6), oct_(31.8, 2.6), oct_(32.6, 2.4)]))
    if v == 'A':
        out.append(K.loft('spire', 'cage', 'ws', [sq(33.6, 2.8), sq(43.0, 2.2)], tip1=P(0, 47.4, 0)))
    else:
        out.append(K.loft('spire0', 'cage', 'ws', [sq(33.4, 3.2), sq(37.0, 3.0), [p + P(0, 0.6 * (i % 2), 0) for i, p in enumerate(sq(37.6, 2.9))]]))
        out.append(K.loft('spire1', 'cage', 'ws', [[p + P(0, 0.6 * (i % 2), 0) for i, p in enumerate(sq(38.7, 2.8, 0.3, 0, 52))], sq(42.0, 2.5, 0.3, 0, 52), [p + P(0, 0.5 * ((i + 1) % 2), 0) for i, p in enumerate(sq(42.5, 2.45, 0.3, 0, 52))]]))
        out.append(K.loft('spire2', 'cage', 'ws', [[p + P(0, 0.5 * ((i + 1) % 2), 0) for i, p in enumerate(sq(43.7, 2.3, -0.2, 0.1, 38))], sq(46.0, 1.8, -0.2, 0.1, 38)], tip1=P(-0.3, 51.0, 0.1)))
    nsh = 4 if v == 'A' else 6
    for i in range(nsh):
        a = math.radians(i * 360.0 / nsh + 15)
        rr = 5.6 if i % 2 == 0 else 6.6
        c = P(rr * math.sin(a), 34.0 + (i % 2) * 2.4, -rr * math.cos(a))
        d = P(math.sin(a), 0, -math.cos(a))
        top = c + P(0, 4.4 if v == 'A' else 5.2, 0) + d * 1.2
        out.append(K.tube('shard%d' % i, 'cage', 'ws', [c - P(0, 1.0, 0) - d * 0.4, c + P(0, 1.2, 0), top], [0.0, 1.1, 0.0], 4, phase=i * 0.4, tip0=True, tip1=True))
    return out


def eye(k):
    v = k['v']
    S = 1.0 if v == 'A' else 1.08
    out = [K.blob('ball', 'eye', 'ey', EYE_C, [6.6 * S, 6.6 * S, 6.2 * S], 12, 8)]
    out.append(K.tube('stalk', 'eye', 'gd', [P(0, 17.2, 0), P(0, 15.0, 0), P(0, 14.2, 0)], [1.8, 1.6, 1.4], 6))
    # 眉と下瞼の金の弧（目玉の面に沿う）
    for nm, y, rad, span in (('brow', 26.9, 0.9, 64), ('lowlid', 17.2, 0.7, 52)):
        dy = (y - EYE_C[1]) / (6.6 * S)
        rh = 6.4 * S * math.sqrt(max(0.05, 1 - dy * dy)) + 0.35
        pts = [P(rh * math.sin(math.radians(a)), y + (0.5 if nm == 'brow' else -0.3) * (1 - abs(a) / span), EYE_C[2] - rh * math.cos(math.radians(a))) for a in np.linspace(-span, span, 7)]
        out.append(K.tube(nm, 'eye', 'gd', pts, [rad * 0.5, rad, rad, rad * 1.1, rad, rad, rad * 0.5], 5, flat=0.7, up=UY))
    return out


def shell(bone, a0, a1, s):
    """瞼の殻: 弧に沿って断面（レンズ形）をつなぐ。s は -1（左）/ 1（右）"""
    Ri, Ro = 8.0, 8.9
    rings = []
    A = np.linspace(a0, a1, 9)
    for j, a in enumerate(A):
        t = math.radians(a)
        u = P(math.sin(t), 0, -math.cos(t))
        e = 1.0 - 0.25 * (abs(j - 4) / 4.0) ** 2
        prof = [(Ri, 17.0), (Ro, 17.5), (Ro + 0.3, 22.0), (Ro, 26.5), (Ri, 27.2), (Ri - 0.2, 22.0)]
        rings.append([P(0, 22.0 + (y - 22.0) * e, 0) + u * r for r, y in prof])
    return K.loft('shell_' + bone[-1], bone, 'ws', rings)


def shutters(k):
    v = k['v']
    out = []
    for bone, a0, a1, s in (('shutter_l', 182, 298, -1), ('shutter_r', 62, 178, 1)):
        out.append(shell(bone, a0, a1, s))
        fe = a1 if s < 0 else a0          # 前の縁
        t = math.radians(fe)
        u = P(math.sin(t), 0, -math.cos(t))
        out.append(K.tube('lip_' + bone[-1], bone, 'gd', [P(0, 16.8, 0) + u * 8.9, P(0, 22, 0) + u * 9.2, P(0, 27.2, 0) + u * 8.9], [0.55, 0.6, 0.55], 5))
        mid = math.radians((a0 + a1) / 2)
        um = P(math.sin(mid), 0, -math.cos(mid))
        out.append(K.tube('arm_up_' + bone[-1], bone, 'gd', [P(0, 26.8, 0) + um * 8.0, P(0, 30.4, 0) + um * 5.0, P(0, 31.9, 0) + um * 0.9], [0.7, 0.6, 0.6], 5))
        out.append(K.tube('arm_lo_' + bone[-1], bone, 'gd', [P(0, 17.4, 0) + um * 8.0, P(0, 15.4, 0) + um * 4.6, P(0, 14.7, 0) + um * 1.9], [0.7, 0.7, 0.7], 5))
        out.append(K.blob('knob_' + bone[-1], bone, 'gd', P(0, 14.7, 0) + um * 1.9, [1.1, 0.65, 1.1], 6, 3))
        if v != 'A':   # 殻の外に段の稜（石の板を重ねた厚み）
            for j, aa in enumerate(np.linspace(a0 + 18, a1 - 18, 3)):
                tt = math.radians(aa)
                uu = P(math.sin(tt), 0, -math.cos(tt))
                out.append(K.tube('rib_%s%d' % (bone[-1], j), bone, 'ws', [P(0, 18.2, 0) + uu * 9.0, P(0, 22, 0) + uu * 9.3, P(0, 25.8, 0) + uu * 9.0], [0.45, 0.6, 0.45], 4))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return cage(k) + eye(k) + shutters(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 側の目（ラフ）', 'B': 'B 尖塔を 3 つに割り、輪に棘・欠片 6 つ・瞼に稜', 'C': 'C B に柱の割れ目（上の段が浮く）'}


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
            sheet.paste(K.render(F, yaw, pit, (W, H), 5.8, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/tower_eye_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='tower_eye')
        print('parts', len(F), 'tris', tri_count(F))
