# -*- coding: utf-8 -*-
"""老番兵 elder_sentinel のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/elsn_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/elsn_gen.py bb <案> <出力.bbmodel>
モチーフ（elder_sentinel_final.py）: 岩鯨の背の詰所の長（小さな中ボス）。盾の突進・足踏み・骨笛で射手を呼ぶ。前は -Z、左は +X。骨は今の geo のまま。
幅広く低く前へかがむ巨体。背に岩鯨の甲の板を瓦のように 3 枚背負い（継ぎ目から琥珀が光る）、頭はその下に沈む短く四角い鯨の頭骨
（重い眉の板・下へ曲がる 2 本の牙）。左肩は大きな石の肩当て 2 段、右肩は小さな骨の板。甲に古い折れた槍が斜めに刺さる。
左手の盾は狭間のある石の壁のかけら（骨の枠）。右手に骨笛と紐。
関節: 首は胸の中から頭骨の後ろへ。腕は付け根の筒を胸から。盾の握りは拳の中。脚の付け根は骨盤の中。
材質: bn 黄ばんだ骨 / st 青灰の石 / ms 苔 / sn 腱 / wd 槍の木 / ir 鉄 / dk 眼窩。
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
SKEL = json.loads((ROOT / 'tools/sources/elder_sentinel_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 20, 0)
PICK_V = 'C'
STAGE = 0
UX = np.array((1.0, 0.0, 0.0))
UY = np.array((0.0, 1.0, 0.0))
UZ = np.array((0.0, 0.0, 1.0))


# 敵の武器（受け口の骨の形）は体と別のメッシュにする（lordmesh install → install_lowpoly.py --split。LowPolyGeoRenderer の OwnWeaponLayer が描く）
SPLIT = ('shield', 'socket_main')


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


def tf(pts, rot=None, pivot=None):
    if rot is None:
        return pts
    R = K.rot_m(*rot)
    pv = np.asarray(pivot, float)
    return [pv + R @ (np.asarray(p) - pv) for p in pts]


def er(y, cx, cz, rx, rz, n=8, rot=22.5):
    return [P(cx + rx * math.sin(math.radians(rot + 360.0 * i / n)), y, cz - rz * math.cos(math.radians(rot + 360.0 * i / n))) for i in range(n)]


def oct_ring(y, x0, x1, z0, z1, ch):
    return [P(x0 + ch, y, z0), P(x1 - ch, y, z0), P(x1, y, z0 + ch), P(x1, y, z1 - ch),
            P(x1 - ch, y, z1), P(x0 + ch, y, z1), P(x0, y, z1 - ch), P(x0, y, z0 + ch)]


def cbox(name, bone, mat, lo, hi, ch=1.0, rot=None, pivot=None):
    x0, y0, z0 = lo
    x1, y1, z1 = hi
    c = min(ch, (x1 - x0) / 3, (y1 - y0) / 3, (z1 - z0) / 3)
    rings = [oct_ring(y0, x0 + c, x1 - c, z0 + c, z1 - c, c), oct_ring(y0 + c, x0, x1, z0, z1, c * 1.4),
             oct_ring(y1 - c, x0, x1, z0, z1, c * 1.4), oct_ring(y1, x0 + c, x1 - c, z0 + c, z1 - c, c)]
    return K.loft(name, bone, mat, [tf(r, rot, pivot) for r in rings])


def shell(name, lo, hi, rx, pv, rz=0.0, dome=1.0):
    """甲の板: 上が丸く盛り上がった厚い瓦（前の縁は薄く）"""
    x0, y0, z0 = lo
    x1, y1, z1 = hi
    cx = (x0 + x1) / 2
    rings = []
    for f in (0.0, 0.5, 1.0):
        z = z0 + (z1 - z0) * f
        h = (y1 - y0) * (0.55 + 0.45 * math.sin(math.pi * (0.25 + 0.75 * f)))
        w = (x1 - x0) / 2
        rings.append([P(cx - w, y0, z), P(cx - w * 0.9, y0 + h * 0.75 * dome, z), P(cx - w * 0.45, y0 + h * dome, z), P(cx + w * 0.45, y0 + h * dome, z),
                      P(cx + w * 0.9, y0 + h * 0.75 * dome, z), P(cx + w, y0, z)])
    return K.loft(name, 'body', 'st', [tf(r, (rx, 0, rz), pv) for r in rings])


def body(k):
    v = k['v']
    out = [K.loft('pelvis', 'body', 'bn', [er(12.2, 0, 0.1, 5.6, 3.3), er(16.4, 0, 0.1, 5.8, 3.4)])]
    out.append(K.loft('belt', 'body', 'sn', [er(15.6, 0, 0.1, 6.0, 3.6), er(16.8, 0, 0.1, 6.0, 3.6)]))
    out.append(K.loft('belly', 'body', 'bn', [er(16.2, 0, 0.2, 5.2, 3.4), er(21.4, 0, 0.2, 5.4, 3.6)]))
    out.append(K.loft('chest', 'body', 'bn', [tf(er(y, 0, 0.2, rx, rz), (20, 0, 0), (0, 20.2, 0)) for y, rx, rz in ((20.2, 6.2, 4.0), (24.4, 7.4, 4.6), (28.6, 6.8, 4.2))]))
    S = 1.0 if v == 'A' else 1.12
    out.append(shell('shell_low', (-7.0 * S, 22.4, 1.6), (7.0 * S, 29.8, 8.4), -10, (0, 22.4, 5.0)))
    out.append(shell('shell_mid', (-8.6 * S, 29.0, -2.0), (8.6 * S, 35.4, 7.0 * S), -18, (0, 29.0, 2.5)))
    out.append(shell('shell_top', (-5.6 * S, 34.0, -3.4), (5.6 * S, 39.6, 4.2), -14, (0, 34.0, 0.4)))
    out.append(shell('shell_cap', (-3.4, 38.6, -2.0), (3.4, 41.0 + 1.2 * (S - 1) * 10, 3.0), -20, (0, 38.6, 0.5)))
    out.append(shell('shell_side_l', (5.4, 25.6, -2.6), (9.6, 33.2, 6.4), -6, (6.0, 33.0, 2.0), -18))
    out.append(shell('shell_side_r', (-9.6, 25.6, -2.6), (-5.4, 33.2, 6.4), -6, (-6.0, 33.0, 2.0), 18))
    # 甲に刺さったままの折れた槍
    out.append(K.tube('spear', 'body', 'wd', [P(-2.6, 31.0, 4.0), P(-5.6, 36.5, 7.2), P(-8.6, 42.0, 10.4)], [0.5, 0.5, 0.45], 5))
    out.append(K.tube('spear_head', 'body', 'ir', [P(-2.0, 30.2, 3.4), P(-2.7, 31.4, 4.1), P(-3.4, 32.6, 4.8)], [0.2, 0.8, 0.5], 4))
    out.append(K.tube('spear_rag', 'body', 'sn', [P(-6.3, 39.6, 8.3), P(-6.0, 37.0, 8.6), P(-6.5, 35.6, 8.4)], [0.8, 0.7, 0.0], 4, flat=0.4, up=UX, tip1=True))
    if v != 'A':   # 甲の上の苔の房
        for j, (x, y, z, r) in enumerate(((-3.0, 39.4, 1.0, 1.3), (2.6, 38.2, 3.4, 1.1), (5.6, 35.8, 5.8, 1.0), (-6.2, 34.6, 6.0, 1.0))):
            out.append(K.blob('moss%d' % j, 'body', 'ms', P(x, y, z), [r * 1.4, r * 0.6, r * 1.3], 6, 3))
    for s, nm in ((1, 'l'), (-1, 'r')):   # 腿の付け根（骨盤の中から）
        out.append(K.tube('hip_' + nm, 'body', 'bn', [P(s * 1.4, 14.6, 0), P(s * 3.0, 12.4, -0.2)], [2.0, 2.0], 6))
    return out


def head(k):
    v = k['v']
    out = [K.tube('neck', 'head', 'bn', [P(0, 26.0, -1.0), P(0, 28.4, -4.6), P(0, 29.0, -6.4)], [2.2, 2.0, 1.9], 6)]
    out.append(K.loft('skull', 'head', 'bn', [[P(x, y, z) for x, y in ((-3.8, 27.4), (3.8, 27.4), (4.0, 30.0), (3.4, 32.4), (-3.4, 32.4), (-4.0, 30.0))] for z in (-3.4, -7.0, -10.4)]))
    out.append(cbox('brow', 'head', 'bn', (-4.6, 31.6, -11.4), (4.6, 33.8, -4.4), 0.7))
    out.append(K.blob('cavity', 'head', 'dk', P(0, 29.6, -10.2), [3.0, 1.0, 0.6], 6, 3))
    out.append(cbox('jaw', 'head', 'bn', (-3.4, 25.6, -11.0), (3.4, 27.6, -4.8), 0.6, (-4, 0, 0), (0, 27.4, -4.8)))
    T = 1.0 if v == 'A' else 1.25
    for s, nm in ((1, 'l'), (-1, 'r')):
        out.append(K.tube('tusk_' + nm, 'head', 'bn', [P(s * 2.7, 26.8, -10.0), P(s * 3.6, 23.2 * T + 26.8 * (1 - T), -11.2), P(s * 3.2, 21.6 * T + 26.8 * (1 - T), -13.8 * T)],
                          [0.75, 0.6, 0.0], 5, tip1=True))
    return out


def arms(k):
    v = k['v']
    out = []
    for s, nm, arm, fa in ((1, 'l', 'left_arm', 'left_forearm'), (-1, 'r', 'right_arm', 'right_forearm')):
        cx = s * 7.4
        out.append(K.tube('humerus_' + nm, arm, 'bn', [P(s * 4.6, 26.4, 0), P(cx, 24.0, 0), P(cx, 19.6, 0)], [1.9, 1.9, 1.8], 6))
        out.append(K.tube('ulna_' + nm, fa, 'bn', [P(cx, 20.6, 0), P(cx, 16.0, 0), P(cx, 13.4, 0)], [1.8, 1.7, 1.6], 6, phase=0.3))
        out.append(K.tube('bracer_' + nm, fa, 'st', [P(cx, 17.6, 0), P(cx, 14.6, 0)], [2.2, 2.1], 6, phase=0.3))
        out.append(K.loft('fist_' + nm, fa, 'bn', [er(y, cx, 0, 2.0, 2.2, 6) for y in (13.8, 12.0, 10.4)]))
    S = 1.0 if v == 'A' else 1.15
    out.append(cbox('pauldron_l', 'left_arm', 'st', (5.4, 25.0, -4.8 * S), (13.4 * S, 32.0, 4.8 * S), 1.4, (0, 0, 8), (6.0, 26.0, 0)))
    out.append(cbox('pauldron_l2', 'left_arm', 'st', (7.4, 21.6, -4.0 * S), (13.6 * S, 25.6, 4.0 * S), 1.2, (0, 0, -10), (7.0, 25.0, 0)))
    out.append(cbox('pauldron_r', 'right_arm', 'bn', (-10.6, 25.0, -3.4), (-5.4, 29.0, 3.4), 0.9, (0, 0, -12), (-6.0, 28.0, 0)))
    # 骨笛と紐（右手）
    out.append(K.tube('flute', 'socket_main', 'bn', [P(-7.4, 12.0, -1.2), P(-7.4, 9.0, -3.0), P(-7.4, 6.0, -5.0)], [0.8, 0.8, 0.95], 6))
    out.append(K.tube('flute_cord', 'socket_main', 'sn', [P(-9.6, 11.6, 0), P(-7.4, 11.6, -2.6), P(-5.2, 11.6, 0), P(-7.4, 11.6, 2.4), P(-9.6, 11.6, 0.01)], 0.4, 4))
    return out


def shield(k):
    v = k['v']
    x0, x1 = 10.6, 12.8
    out = [cbox('sh_wall', 'shield', 'st', (x0, 1.0, -6.6), (x1, 27.0, 6.6), 0.5)]
    for i, (z0, z1) in enumerate(((-6.6, -3.4), (-1.6, 1.6), (3.4, 6.6))):
        out.append(cbox('sh_merlon%d' % i, 'shield', 'st', (x0, 26.6, z0), (x1, 30.4, z1), 0.4))
    out.append(cbox('sh_frame_f', 'shield', 'bn', (x0 - 0.4, 0.6, -8.0), (x1 + 0.4, 28.4, -6.4), 0.4))
    out.append(cbox('sh_frame_b', 'shield', 'bn', (x0 - 0.4, 0.6, 6.4), (x1 + 0.4, 28.4, 8.0), 0.4))
    out.append(cbox('sh_frame_low', 'shield', 'bn', (x0 - 0.3, 0.6, -6.6), (x1 + 0.3, 2.2, 6.6), 0.3))
    out.append(K.tube('sh_grip', 'shield', 'sn', [P(7.4, 12.0, 0), P(x0 + 0.4, 12.0, 0)], 0.9, 6))
    if v == 'C':   # 壁に刺さった骨の矢じりと苔
        for j, (y, z) in enumerate(((18.0, -3.0), (9.0, 2.6))):
            out.append(K.tube('sh_bolt%d' % j, 'shield', 'bn', [P(x1 - 0.6, y, z), P(x1 + 2.6, y + 0.8, z - 0.6)], [0.35, 0.3], 4))
        out.append(K.blob('sh_moss', 'shield', 'ms', P(11.7, 26.4, 0.0), [1.4, 0.6, 5.6], 6, 3))
    return out


def legs(k):
    out = []
    for s, nm in ((1, 'l'), (-1, 'r')):
        bone = 'leg_' + nm
        cx = s * 3.2
        out.append(K.tube('femur_' + nm, bone, 'bn', [P(cx, 14.0, 0), P(cx, 10.0, 0), P(cx, 7.4, -0.2)], [2.2, 2.0, 1.9], 6))
        out.append(cbox('tasset_' + nm, bone, 'st', (cx - 2.6, 8.8, -3.4), (cx + 2.6, 13.2, -2.2), 0.4))
        out.append(cbox('knee_' + nm, bone, 'st', (cx - 2.6, 5.4, -3.4), (cx + 2.6, 8.4, 2.0), 0.8))
        out.append(K.tube('shin_' + nm, bone, 'bn', [P(cx, 6.0, -0.4), P(cx, 1.4, -0.4)], [1.8, 1.7], 6))
        out.append(K.loft('foot_' + nm, bone, 'bn', [[P(cx + x, y, z) for x, y in ((-2.9, 0.0), (2.9, 0.0), (2.6, 1.9), (-2.6, 1.9))] for z in (2.4, -2.0, -5.0)]))
        for i, dx in enumerate((-1.8, 0.0, 1.8)):
            out.append(K.tube('toe_%s%d' % (nm, i), bone, 'bn', [P(cx + dx, 0.6, -4.6), P(cx + dx, 0.4, -6.6)], [0.6, 0.0], 4, tip1=True))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return body(k) + head(k) + arms(k) + shield(k) + legs(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 老番兵（ラフ）', 'B': 'B 甲・肩当て・牙を大きく、甲に苔', 'C': 'C B に盾の矢じりと苔'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', -35, 12)]
    W, H = 300, 300
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('ABC'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 5.6, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/elder_sentinel_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='elder_sentinel')
        print('parts', len(F), 'tris', tri_count(F))
