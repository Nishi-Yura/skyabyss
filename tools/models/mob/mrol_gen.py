# -*- coding: utf-8 -*-
"""苔石の丸獣 moss_roller のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/mrol_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/mrol_gen.py bb <案> <出力.bbmodel>
モチーフ（moss_roller_final.py）: 鯨見の珍しい小さな獣。人が近づくと丸まって転がって逃げる（roll で shell_f・shell_b が ±48° 回る）。
前は -Z、_l は +X。石の帯を 4 枚重ねた高い丸屋根の甲（前の 2 枚は shell_f、後ろの 2 枚は shell_b）・甲の天辺に黄緑の苔の座布団と白い小花・
先の尖った小さな頭（石の額当て・丸い耳・桃色の鼻）・節の尾・短い脚に白い爪。光る所はない。
体の芯は甲の回る支点を中心にした丸い塊（甲がどこまで回っても、甲の底は芯の中に残る）。
材質: st 温かい灰の石 / ms 黄緑の苔 / fl 白い小花 / sk 砂色（顔・脚）/ bl 腹 / ns 桃色の鼻 / bn 骨の白の爪 / dk 目。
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
SKEL = json.loads((ROOT / 'tools/sources/moss_roller_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 6, -1)
PICK_V = 'E'
STAGE = 0
UX = (1, 0, 0)


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def rot_x(p, deg, piv):
    a = math.radians(deg)
    q = p - piv
    return piv + P(q[0], q[1] * math.cos(a) - q[2] * math.sin(a), q[1] * math.sin(a) + q[2] * math.cos(a))


def band(name, bone, w, y0, top, z0, z1, tilt=0.0, piv=None, n=12, ridge=False):
    """甲の帯 1 枚: 下が平らな半楕円の断面を z0〜z1 へ押し出した塊（縁を少しすぼめる）"""
    def sec(z, s):
        pts = [P(w * s * math.cos(math.pi * i / (n - 1)), y0 + (top - y0) * s * math.sin(math.pi * i / (n - 1)), z) for i in range(n)]
        return pts
    rings = [sec(z0, 0.9), sec(z0 + 0.35, 1.0), sec(z1 - 0.35, 1.0), sec(z1, 0.9)]
    zc = (z0 + z1) / 2  # 上ほど前後にすぼめて丸屋根に見せる
    rings = [[P(p[0], p[1], zc + (p[2] - zc) * (1.0 - 0.3 * (p[1] - y0) / (top - y0))) for p in r] for r in rings]
    if tilt:
        rings = [[rot_x(p, tilt, piv) for p in r] for r in rings]
    out = [K.loft(name, bone, 'st', rings)]
    if ridge:  # 帯の背の石の棘
        zc = (z0 + z1) / 2
        for j, a in enumerate((50, 90, 130)):
            t = math.radians(a)
            b = P(w * 0.95 * math.cos(t), y0 + (top - y0) * 0.95 * math.sin(t), zc)
            tip = b + P(math.cos(t), math.sin(t), 0) * 1.4
            if tilt:
                b, tip = rot_x(b, tilt, piv), rot_x(tip, tilt, piv)
            out.append(K.tube('%s_spike%d' % (name, j), bone, 'st', [b, tip], [0.5, 0.0], 4, tip1=True))
    return out


def arc_pts(bone, w, y0, top, zc, tilt=0.0, piv=None, n=9, lift=0.0):
    """帯の背を左右に渡る弧（x が -w..w）。帯と同じ傾け"""
    pts = []
    for i in range(n):
        t = math.pi * i / (n - 1)
        p = P(w * math.cos(t), y0 + (top - y0) * math.sin(t) + lift * math.sin(t), zc)
        pts.append(rot_x(p, tilt, piv) if tilt else p)
    return pts


def shells_new(k):
    """D 苔の玉 / E 苔むした岩 / F 石と苔の縞（転がると縞が回る）"""
    v = k['v']
    out = []
    if v in ('D', 'F'):
        out += band('band1', 'shell_f', 4.6, 3.0, 10.4, -5.6, -2.95, -16, P(0, 3.4, -2.8))
        out += band('band2', 'shell_f', 5.2, 3.0, 12.0, -2.9, 0.3)
        out += band('band3', 'shell_b', 5.2, 3.0, 12.0, -0.3, 2.9)
        out += band('band4', 'shell_b', 4.6, 3.0, 10.4, 2.95, 5.6, 16, P(0, 3.4, 2.8))
    if v == 'D':
        # 背を前後に走る苔の縫い目（玉の継ぎ目）と脇の苔の房、縫い目の上に小花
        out.append(K.tube('seam_f', 'shell_f', 'ms', [P(0, 12.3, 0.2), P(0, 12.2, -1.4), P(0, 11.3, -3.3), P(0, 9.9, -5.1), P(0, 8.2, -6.2)], [1.1, 1.15, 1.05, 0.95, 0.6], 6, tip1=True))
        out.append(K.tube('seam_b', 'shell_b', 'ms', [P(0, 12.3, -0.2), P(0, 12.2, 1.4), P(0, 11.3, 3.3), P(0, 9.9, 5.1), P(0, 8.2, 6.2)], [1.1, 1.15, 1.05, 0.95, 0.6], 6, tip1=True))
        for j, (bone, c) in enumerate((('shell_f', P(0.5, 13.2, -1.2)), ('shell_b', P(-0.5, 13.1, 1.8)), ('shell_f', P(-0.4, 12.0, -3.8)))):
            out.append(K.blob('flower%d' % j, bone, 'fl', c, [0.6, 0.28, 0.6], 5, 2))
        for bone, zs in (('shell_f', (-2.0,)), ('shell_b', (2.0,))):
            for s in (-1, 1):
                for z in zs:
                    out.append(K.tube('fringe%s%d' % (bone[-1], s > 0), bone, 'ms', [P(s * 4.9, 9.0, z), P(s * 5.6, 6.0, z), P(s * 5.5, 4.2, z + 0.3)], [0.9, 0.5, 0.0], 4, flat=0.4, up=(0, 0, 1), tip1=True))
    if v == 'F':
        # 各帯の背に苔の筋（石と苔の縞）。転がると縞が回る
        for nm, bone, w, top, zc, tl, pv in (('mf1', 'shell_f', 4.6, 10.4, -4.3, -16, P(0, 3.4, -2.8)), ('mf2', 'shell_f', 5.2, 12.0, -1.3, 0, None),
                                         ('mb3', 'shell_b', 5.2, 12.0, 1.3, 0, None), ('mb4', 'shell_b', 4.6, 10.4, 4.3, 16, P(0, 3.4, 2.8))):
            pts = arc_pts(bone, w + 0.05, 3.4, top + 0.15, zc, tl, pv)
            out.append(K.tube(nm, bone, 'ms', pts, [0.55] + [0.75] * (len(pts) - 2) + [0.55], 5))
        out.append(K.blob('flower0', 'shell_f', 'fl', P(1.2, 12.7, -1.3), [0.6, 0.28, 0.6], 5, 2))
        out.append(K.blob('flower1', 'shell_b', 'fl', P(-1.6, 12.6, 1.3), [0.6, 0.28, 0.6], 5, 2))
    if v == 'E':
        # 甲は苔むした岩の塊 3 つずつ（角ばった低い分割）。上に苔の厚い布団、脇へ長く垂れる苔
        for nm, bone, c, r, rot in (('rock_f1', 'shell_f', P(0, 9.8, -1.6), [4.6, 3.0, 3.0], (0, 10, 4)), ('rock_f2', 'shell_f', P(0.4, 7.4, -4.6), [3.8, 3.0, 2.2], (-18, 0, -6)),
                                    ('rock_f3', 'shell_f', P(-3.4, 7.2, -1.8), [1.8, 3.0, 2.8], (0, 0, 12)),
                                    ('rock_b1', 'shell_b', P(0, 9.6, 1.8), [4.4, 3.0, 3.2], (0, -8, -5)), ('rock_b2', 'shell_b', P(-0.3, 7.2, 4.6), [3.7, 2.9, 2.2], (16, 0, 5)),
                                    ('rock_b3', 'shell_b', P(3.5, 7.4, 1.6), [1.8, 3.0, 2.8], (0, 0, -12))):
            out.append(K.blob(nm, bone, 'st', c, r, 7, 4, rot=K.rot_m(*rot)))
        out.append(K.blob('moss_f', 'shell_f', 'ms', P(-0.3, 12.3, -1.4), [3.4, 1.0, 2.2], 8, 3))
        out.append(K.blob('moss_b', 'shell_b', 'ms', P(0.3, 12.1, 1.6), [3.2, 0.9, 2.2], 8, 3))
        for bone, z in (('shell_f', -1.6), ('shell_b', 1.6)):
            for s in (-1, 1):
                out.append(K.tube('fringe%s%d' % (bone[-1], s > 0), bone, 'ms', [P(s * 3.6, 11.6, z), P(s * 4.6, 9.0, z), P(s * 4.9, 5.4, z + 0.2)], [1.0, 0.6, 0.0], 4, flat=0.4, up=(0, 0, 1), tip1=True))
        out.append(K.tube('fern', 'shell_f', 'ms', [P(0.4, 12.6, -1.0), P(0.8, 14.6, -0.6), P(1.9, 15.6, -0.2)], [0.35, 0.25, 0.0], 4, tip1=True))
        out.append(K.blob('flower0', 'shell_b', 'fl', P(1.0, 13.0, 1.8), [0.6, 0.28, 0.6], 5, 2))
    return out


def shells(k):
    v = k['v']
    if v in 'DEF':
        return shells_new(k)
    rd = v == 'C'
    out = []
    out += band('band1', 'shell_f', 4.2, 3.0, 9.4, -5.4, -2.95, -14, P(0, 3.4, -2.8), ridge=rd)
    out += band('band2', 'shell_f', 4.8, 3.0, 11.0, -2.9, 0.3, ridge=rd)
    out += band('band3', 'shell_b', 4.8, 3.0, 11.0, -0.3, 2.9, ridge=rd)
    out += band('band4', 'shell_b', 4.2, 3.0, 9.4, 2.95, 5.4, 14, P(0, 3.4, 2.8), ridge=rd)
    big = 1.25 if v == 'B' else 1.0
    out.append(K.blob('moss_f', 'shell_f', 'ms', P(-0.2, 10.9, -1.4), [2.6 * big, 0.8 * big, 1.5], 8, 3))
    out.append(K.blob('moss_b', 'shell_b', 'ms', P(0.2, 10.8, 1.4), [2.4 * big, 0.7 * big, 1.4], 8, 3))
    fl = [('shell_f', P(-0.6, 11.6 + (big - 1) * 0.8, -1.4)), ('shell_b', P(1.2, 11.4 + (big - 1) * 0.7, 1.6)), ('shell_f', P(-2.0, 11.2 + (big - 1) * 0.6, -2.0))]
    if v == 'B':
        fl += [('shell_b', P(-1.4, 11.3 + 0.5, 1.0))]
    for j, (bone, c) in enumerate(fl):
        out.append(K.blob('flower%d' % j, bone, 'fl', c, [0.55, 0.25, 0.55], 5, 2))
    # 脇へ垂れる苔の房
    for bone, zs in (('shell_f', (-2.2, -0.8)), ('shell_b', (0.8, 2.2))):
        for s in (-1, 1):
            for z in zs:
                out.append(K.tube('fringe%s%d%d' % (bone[-1], s > 0, int(abs(z) * 10)), bone, 'ms', [P(s * 4.3, 8.4, z), P(s * 4.9, 6.2, z)], [0.7, 0.0], 4, flat=0.4, up=(0, 0, 1), tip1=True))
    return out


def body(k):
    out = []
    out.append(K.blob('core', 'body', 'bl', PIV['body'], [3.7, 3.7, 4.6], 10, 6))
    return out


def head(k):
    out = []
    out.append(K.blob('head_main', 'head', 'sk', P(0, 5.4, -6.4), [2.2, 1.8, 2.0], 8, 4))
    out.append(K.tube('snout', 'head', 'sk', [P(0, 5.0, -7.6), P(0, 4.6, -9.4), P(0, 4.4, -10.2)], [1.3, 0.9, 0.5], 6))
    out.append(K.blob('nose', 'head', 'ns', P(0, 4.5, -10.3), [0.5, 0.42, 0.4], 5, 3))
    out.append(K.blob('brow', 'head', 'st', P(0, 6.9, -6.4), [2.3, 0.7, 1.9], 8, 3))
    for s in (-1, 1):
        out.append(K.tube('ear%d' % (s > 0), 'head', 'sk', [P(s * 1.4, 6.8, -5.4), P(s * 2.6, 8.2, -5.2)], [0.75, 0.0], 5, flat=0.35, up=(0, 0, 1), tip1=True))
    return out


def tail(k):
    t = PIV['tail']
    return [K.tube('tail', 'tail', 'st', [t + P(0, 0.2, -1.0), t + P(0, -0.2, 1.4), t + P(0, -1.0, 3.2), t + P(0, -1.4, 4.2)], [1.0, 0.85, 0.6, 0.0], 6, tip1=True)]


def legs(k):
    out = []
    for bone in ('leg_fl', 'leg_fr', 'leg_bl', 'leg_br'):
        pv = PIV[bone]
        s = 1 if pv[0] > 0 else -1
        zf = -1 if pv[2] < 0 else 1
        kn = PIV[bone + '_lo']
        out.append(K.tube(bone + '_thigh', bone, 'sk', [P(s * 1.6, 3.8, zf * 2.4), kn], [0.95, 0.8], 6))
        out.append(K.blob(bone + '_knee', bone, 'sk', kn, [0.85, 0.85, 0.85], 6, 3))
        ft = P(s * 2.7, 0.7, kn[2] + zf * 0.1)
        out.append(K.tube(bone + '_shin', bone + '_lo', 'sk', [kn, ft], [0.7, 0.75], 6))
        out.append(K.blob(bone + '_foot', bone + '_lo', 'sk', ft + P(0, -0.05, -0.3), [1.0, 0.7, 1.3], 6, 3, fn=lambda p, d: P(p[0], max(p[1], 0.0), p[2])))
        for j, dx in enumerate((-0.45, 0.45)):
            out.append(K.tube(bone + '_claw%d' % j, bone + '_lo', 'bn', [ft + P(dx, -0.2, -1.0), ft + P(dx, -0.4, -1.9)], [0.3, 0.0], 4, tip1=True))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return body(k) + shells(k) + head(k) + tail(k) + legs(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 石の帯の丸屋根（ラフ）', 'B': 'B 厚い苔の座布団と花', 'C': 'C 帯の背に石の棘',
         'D': 'D 苔の玉（背を走る苔の縫い目）', 'E': 'E 苔むした岩の塊', 'F': 'F 石と苔の縞（転がると縞が回る）'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', -35, 18)]
    W, H = 300, 220
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 4), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('BDEF'):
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
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/moss_roller_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='moss_roller')
        print('parts', len(F), 'tris', tri_count(F))
