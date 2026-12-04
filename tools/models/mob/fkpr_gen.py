# -*- coding: utf-8 -*-
"""望の灯守 full_keeper のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/fkpr_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/fkpr_gen.py bb <案> <出力.bbmodel>
モチーフ（full_keeper_final.py）: 六章 月の土地「満月の野」の区画の主（doc 46、FullKeeper）。前は -Z。骨は今の geo のまま。
脚を見せず三段の長衣（骨 robe）で滑る大きな灯台守。頭は黒い硝子の角灯の籠（銀の枠・上を向く三日月の鎧戸の目）。
銀の板を三枚重ねた肩当て、肘から広がる鐘の袖に銀の縁と細い銀の指三本。胸は銀の肋の籠を左右に開き、真ん中に満月の珠（骨 orb、唯一の光）。
珠のまわりを銀の輪 2 本（骨 sw_orbring0・1、珠と同じ中心で回る浮き物）。右に三日月の鉤の灯の杖（骨 staff、今は骨の部品）。
始祖（fndr、長く反る頭巾）と影が重ならないよう、頭は角灯そのものを大きな形にする（頭巾は低い影の襟だけ）。
背の銀の三日月と星屑は PaperCutLayer（MOON）が描くので作らない。
材質: rb 青灰の長衣 / sh 影の紺 / sv 銀 / gs 黒い硝子 / gl 満月の珠。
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
SKEL = json.loads((ROOT / 'tools/sources/full_keeper_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 34, 0)
PICK_V = 'B'
STAGE = 0


# 敵の武器（受け口の骨の形）は体と別のメッシュにする（lordmesh install → install_lowpoly.py --split。LowPolyGeoRenderer の OwnWeaponLayer が描く）
SPLIT = ('staff',)


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def ell(y, rx, rz, cx=0.0, cz=0.0, n=12, ph=0.0):
    return [P(cx + rx * math.sin(ph + 2 * math.pi * i / n), y, cz - rz * math.cos(ph + 2 * math.pi * i / n)) for i in range(n)]


def arc(y, R, t, a0, a1, cz=0.0, n=9):
    """後ろ側の C の字の断面（外 R・内 R - t、角度 0 = 後ろ +Z）。閉じた多角形。"""
    out = []
    for i in range(n):
        a = a0 + (a1 - a0) * i / (n - 1)
        out.append(P(R * math.sin(a), y, cz + R * math.cos(a)))
    for i in range(n):
        a = a1 + (a0 - a1) * i / (n - 1)
        out.append(P((R - t) * math.sin(a), y, cz + (R - t) * math.cos(a)))
    return out


def robe(k):
    v = k['v']
    out = [K.loft('waist', 'body', 'rb', [ell(26.0, 5.6, 4.6, cz=1.0), ell(31.0, 5.8, 4.6, cz=1.0), ell(36.0, 6.0, 4.6, cz=1.0)])]
    tiers = ((35.0, 23.0, 6.2, 9.0), (25.0, 12.5, 8.2, 11.0), (14.5, 0.6, 10.0, 13.0))
    for j, (y0, y1, r0, r1) in enumerate(tiers):
        f = 1.0 if v != 'C' else 1.08
        rings = [ell(y0, r0 * 0.86, r0 * 0.7, cz=1.0), ell(y0 - 0.8, r0, r0 * 0.8, cz=1.0), ell(y1 + 0.9, r1 * f, r1 * 0.82 * f, cz=1.0), ell(y1, r1 * 0.97 * f, r1 * 0.8 * f, cz=1.0)]
        out.append(K.loft('tier%d' % j, 'robe', 'rb', rings))
    return out


def chest(k):
    out = []
    out.append(K.loft('torso', 'chest', 'sh', [ell(33.6, 5.8, 4.0, cz=1.6), ell(38.0, 6.8, 4.4, cz=2.0), ell(45.0, 8.4, 4.6, cz=2.2), ell(51.0, 12.4, 4.6, cz=1.6), ell(54.4, 8.4, 3.6, cz=1.0)]))
    out.append(K.blob('orb_cup', 'chest', 'gs', P(0, 43.0, 0.4), [3.6, 3.6, 2.0], 10, 5))  # 珠の受け（黒い硝子）
    # 左右に開いた銀の肋（3 本ずつ、胸の脇から前外へ反る）
    for s in (-1, 1):
        for j, y in enumerate((47.6, 43.4, 39.2)):
            out.append(K.tube('rib%s%d' % ('l' if s < 0 else 'r', j), 'chest', 'sv', [P(s * 4.2, y, 0.6), P(s * 5.2, y + 0.4, -2.6), P(s * 6.8, y - 0.2, -4.4), P(s * 8.4, y - 1.2, -4.6)], [0.75, 0.7, 0.6, 0.0], 5, tip1=True))
    out.append(K.tube('sternum', 'chest', 'sv', [P(0, 49.4, -2.2), P(0, 53.4, -1.6)], [0.8, 0.7], 6))
    return out


def orb(k):
    c = PIV['orb']
    out = [K.blob('orb', 'orb', 'gl', c, [3.2, 3.2, 3.2], 12, 7)]
    for j, bone in enumerate(('sw_orbring0', 'sw_orbring1')):
        R = 4.4 + 0.8 * j
        rot = K.rot_m(70, 0, 25) if j == 0 else K.rot_m(70, 0, -35)
        pts = [c + rot @ P(R * math.cos(2 * math.pi * i / 16), R * math.sin(2 * math.pi * i / 16), 0) for i in range(17)]
        out.append(K.tube('ring%d' % j, bone, 'sv', pts, [0.28] * 17, 5))
    return out


def head(k):
    v = k['v']
    out = []
    pv = PIV['head']
    out.append(K.tube('neck', 'head', 'sh', [P(0, 52.6, 0.2), pv + P(0, 1.2, 0)], [2.0, 1.8], 7))
    y0, y1 = 56.4, 64.0
    R = 3.8 if v != 'B' else 4.6
    out.append(K.loft('lantern', 'head', 'gs', [ell(y, R, R, cz=-1.0, n=6, ph=math.pi / 6) for y in (y0, y1)]))
    out.append(K.loft('l_base', 'head', 'sv', [ell(y, R + 0.6, R + 0.6, cz=-1.0, n=6, ph=math.pi / 6) for y in (y0 - 0.8, y0 + 0.4)]))
    out.append(K.loft('l_top', 'head', 'sv', [ell(y, R + 0.6, R + 0.6, cz=-1.0, n=6, ph=math.pi / 6) for y in (y1 - 0.4, y1 + 0.8)]))
    for i in range(6):  # 縦の銀の枠
        a = math.pi / 6 + 2 * math.pi * i / 6
        b = P((R + 0.15) * math.sin(a), 0, -1.0 - (R + 0.15) * math.cos(a))
        out.append(K.tube('l_bar%d' % i, 'head', 'sv', [b + P(0, y0 + 0.2, 0), b + P(0, y1 - 0.2, 0)], [0.32, 0.32], 4))
    for s in (-1, 1):  # 上を向く三日月の鎧戸の目（前の面）
        c = P(s * 1.45, 60.4, -1.0 - R * math.cos(math.pi / 6) - 0.15)
        pts = [c + P(s * 0 + 1.1 * math.cos(t), -1.1 * math.sin(t) + 0.3, 0) for t in np.linspace(0.25, math.pi - 0.25, 6)]
        out.append(K.tube('eye%d' % (s > 0), 'head', 'sv', pts, [0.28, 0.34, 0.38, 0.38, 0.34, 0.28], 4, flat=0.5, up=(0, 1, 0)))
    if v == 'B':  # 灯台の円錐の屋根と頂の玉
        out.append(K.tube('roof', 'head', 'sv', [P(0, y1 + 0.6, -1.0), P(0, y1 + 3.6, -1.0), P(0, y1 + 6.4, -1.0)], [R + 1.0, 2.0, 0.0], 6, tip1=True, phase=math.pi / 6))
        out.append(K.blob('finial', 'head', 'sv', P(0, y1 + 6.6, -1.0), [0.7, 0.7, 0.7], 6, 3))
    else:  # 影の頭巾（後ろと横を包む C の字の殻。A は低い襟、C は深い鐘）
        if v == 'A':
            secs = [(55.0, 5.6), (60.0, 5.4), (64.4, 5.0), (67.4, 3.6), (69.0, 1.6)]
            a0, a1 = -2.2, 2.2
        else:
            secs = [(54.0, 7.0), (59.0, 6.4), (64.0, 5.6), (66.6, 4.0), (68.0, 1.8)]
            a0, a1 = -2.5, 2.5
        out.append(K.loft('hood', 'head', 'sh', [arc(y, r, 1.0, a0, a1, cz=-0.4) for y, r in secs]))
    return out


def arms(k):
    out = []
    for s, arm, fore in ((-1, 'arm_l', 'fore_l'), (1, 'arm_r', 'fore_r')):
        a, e = PIV[arm], PIV[fore]
        sd = arm[-1]
        out.append(K.tube('upper_' + sd, arm, 'sh', [P(s * 8.6, 51.4, 0.4), a, e + P(0, 1.0, 0)], [2.5, 2.4, 1.9], 7))
        tilt = lambda p, d, x0=a[0], s=s: P(p[0], p[1] - 0.4 * max(0.0, s * (p[0] - x0)), p[2])
        for j in range(3):  # 銀の板を三枚重ねた肩当て
            out.append(K.blob('pad%s%d' % (sd, j), arm, 'sv', a + P(s * (0.4 + 1.2 * j), 2.0 - 2.0 * j, 0.2), [4.2 - 0.5 * j, 1.1, 3.8 - 0.4 * j], 10, 3, fn=tilt))
        # 肘から広がる鐘の袖（前腕の骨）
        w = e + P(s * 1.0, -9.0, -3.6) if arm == 'arm_l' else PIV['staff'] + P(0, 0.6, 0.2)
        ax = w - e
        ax = ax / np.linalg.norm(ax)
        def ring_at(c, r):
            u = np.cross(ax, P(0, 0, 1))
            u = u / np.linalg.norm(u)
            vv = np.cross(ax, u)
            return [c + (u * math.cos(2 * math.pi * i / 10) + vv * math.sin(2 * math.pi * i / 10)) * r for i in range(10)]
        out.append(K.loft('sleeve_' + sd, fore, 'sh', [ring_at(e - ax * 0.8, 2.0), ring_at(e + (w - e) * 0.5, 2.8), ring_at(w, 4.4)]))
        out.append(K.loft('rim_' + sd, fore, 'sv', [ring_at(w - ax * 0.2, 4.6), ring_at(w + ax * 0.6, 4.5)]))
        for j, dx in enumerate((-1.0, 0.0, 1.0)):  # 細い銀の指三本
            u = np.cross(ax, P(0, 0, 1))
            u = u / np.linalg.norm(u)
            b = w + u * dx * 0.9 - ax * 0.4
            out.append(K.tube('fing%s%d' % (sd, j), fore, 'sv', [b, b + ax * 2.6 + u * dx * 0.3, b + ax * 4.6 + u * dx * 0.4 + P(0, 0, -0.6)], [0.32, 0.26, 0.0], 4, tip1=True))
    return out


def staff(k):
    out = []
    h = PIV['staff']
    ys = list(np.arange(-27.0, 38.1, 3.25))  # 節を細かく（長い 2 区間だけだと付け根に表面の点が乗らない）
    out.append(K.tube('staff', 'staff', 'sv', [h + P(0, y, 0) for y in ys], [0.55] * len(ys), 6))
    out.append(K.blob('staff_foot', 'staff', 'sv', h + P(0, -27.2, 0), [0.9, 0.9, 0.9], 6, 3))
    top = h + P(0, 38.0, 0)
    # 三日月の鉤（上で外へ開く）
    pts = [top + P(5.4 * math.sin(t) * 0.8, 5.4 * (1 - math.cos(t)) * 0.9 + 0.0, 0) for t in np.linspace(-0.4, 2.6, 9)]
    rad = [0.0 if i == 0 else (0.9 if 2 <= i <= 6 else 0.55) for i in range(9)]
    rad[-1] = 0.0
    out.append(K.tube('crescent', 'staff', 'sv', pts, rad, 5, flat=0.5, up=(0, 1, 0), tip0=True, tip1=True))
    # 鉤から下がる小さな角灯（黒い硝子・光らない）
    hook = pts[5]
    out.append(K.tube('chain', 'staff', 'sv', [hook, hook + P(0, -2.6, 0)], [0.22, 0.22], 4))
    lc = hook + P(0, -4.2, 0)
    out.append(K.loft('lamp', 'staff', 'gs', [ell(lc[1] + dy, 1.3, 1.3, cx=lc[0], cz=lc[2], n=6) for dy in (-1.4, 1.4)]))
    out.append(K.loft('lamp_cap', 'staff', 'sv', [ell(lc[1] + dy, 1.7, 1.7, cx=lc[0], cz=lc[2], n=6) for dy in (1.2, 1.9)]))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return robe(k) + chest(k) + orb(k) + head(k) + arms(k) + staff(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 角灯の頭と低い影の襟', 'B': 'B 灯台の屋根の頭（頭巾なし）', 'C': 'C 深い鐘の頭巾・広い裾'}


def sil_sheet(out):
    views = [('前', 180, 5), ('横', 90, 5), ('斜め', 145, 12), ('斜め後ろ', 35, 12)]
    W, H_ = 260, 360
    sheet = Image.new('RGBA', (W * 4, (H_ + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('ABC'):
        y = r * (H_ + 30)
        F = build(v)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H_), 4.0, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/full_keeper_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='full_keeper')
        print('parts', len(F), 'tris', tri_count(F))
