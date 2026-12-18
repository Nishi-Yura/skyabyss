# -*- coding: utf-8 -*-
"""古い灰被り elder_thrall のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/elth_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/elth_gen.py bb <案> <出力.bbmodel>
モチーフ（elder_thrall_final.py）: 四章「消えた炉の坑」の名づき。背を丸めた老いた火番で、背に大きな煤の釜（煙突つき・右へ寄る）を負う。
頭は低く広い灰の笠と、顎から垂れる灰の髭。左肩だけ二重の大きな灰の肩当て。灰被りの高い頭巾とは影が逆（低く広い）。
骨は灰被り（ash_thrall_lowpoly）と同じ。芯は ahusk_gen を使う。火掻き（elder_rake）は受け口の装備なのでここでは作らない。
釜と負い紐は body の骨（燃えた姿でも見える。焚き口はいつも光る）。燃えると殻が消え、頭の炎の冠と煙突・釜の口から炎。前は +Z。
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402
import ahusk_gen as H  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
VIEW_C = (0, 18, 0)
PICK_V = 'A'
STAGE = 0
P = H.P
PIV = H.PIV
HC = P(0, 30.0, 3.0)  # 前へ出て下がった頭の中心
HY, HZ = -0.8, 1.5  # 笠と髭を頭に合わせてずらす量


def skeleton(c=0):
    return H.skeleton()


def ring(y, cx, cz, rx, rz, n=8, ph=0.0, wob=None):
    pts = []
    for i in range(n):
        a = ph + i / n * 2 * math.pi
        w = 1.0 + (wob[i % len(wob)] if wob else 0.0)
        pts.append(P(cx + math.cos(a) * rx * w, y, cz + math.sin(a) * rz * w))
    return pts


def core(k):
    out = [p for p in H.core(k) if not p.name.startswith(('poker', 'nail')) and p.name not in ('core_hand_r', 'core_forearm_r', 'core_torso', 'core_neck', 'core_head')]
    # 丸めた背: 背の中ほどが後ろへ張り、上は前へ。頭は前へ出て下がる
    out.append(K.tube('core_torso', 'body', 'co', [P(0, 13.6, 0), P(0, 18.0, -0.4), P(0, 22.4, -0.6), P(0, 25.6, 0.8), P(0, 27.2, 2.2)], [2.4, 2.2, 2.8, 2.4, 1.6], 6, flat=0.75, up=(0, 0, 1)))
    out.append(K.tube('core_neck', 'head', 'co', [P(0, 26.0, 1.0), P(0, 27.6, 2.0), P(0, 29.0, 2.8)], [1.2, 1.0, 0.9], 5))
    out.append(K.blob('core_head', 'head', 'co', HC, [2.2, 2.3, 2.2], 6, 4))
    s = PIV['socket_main']
    f = PIV['forearm_r']
    out.append(K.tube('core_fore_r2', 'forearm_r', 'co', [f, s + P(0, 2.2, -0.2)], [1.0, 0.9], 6))
    out.append(K.blob('core_fist_r', 'forearm_r', 'co', s + P(0, -0.1, 0), [1.7, 1.7, 1.7], 6, 3))  # 火掻きを握る拳
    return out


def pot(k):
    """背の煤の釜・煙突・焚き口・負い紐（body の骨、いつも見える）。"""
    v = k['v']
    out = []
    cx, cz = 0.8, -5.2
    if v == 'A':  # 丸い腹の釜、右へ曲がる煙突
        prof = ((15.4, 2.4), (16.4, 3.6), (18.6, 4.3), (21.4, 4.2), (23.6, 3.4), (24.6, 2.4))
        out.append(K.loft('pot', 'body', 'ir', [ring(y, cx, cz, r, r * 0.9, 9, 0.2) for y, r in prof]))
        out.append(K.loft('pot_lip', 'body', 'ir', [ring(y, cx, cz, r, r * 0.9, 9, 0.2) for y, r in ((24.2, 2.9), (25.2, 2.9))]))
        ch = [P(cx + 1.6, 23.0, cz - 0.6), P(cx + 2.2, 27.0, cz - 0.8), P(cx + 2.6, 30.4, cz - 1.4), P(cx + 4.0, 32.8, cz - 2.2)]
        out.append(K.tube('chimney', 'body', 'ir', ch, [1.1, 1.0, 0.95, 0.95], 6))
        out.append(K.tube('chimney_cap', 'body', 'ir', [ch[3] + P(-0.3, -0.4, 0.2), ch[3] + P(0.4, 0.6, -0.3)], [1.5, 1.5], 6))
        mouths = [(P(cx, 17.6, cz - 4.0), (1.6, 1.3, 0.6)), (P(cx - 4.0, 18.4, cz), (0.6, 1.1, 1.2)), (P(cx + 4.1, 18.4, cz), (0.6, 1.1, 1.2))]
        top = P(cx, 25.2, cz)
    elif v == 'B':  # 背の高い窯（上へ細る）、まっすぐの煙突
        prof = ((14.6, 3.0), (17.0, 3.4), (21.0, 3.0), (25.0, 2.4), (27.2, 1.8))
        out.append(K.loft('pot', 'body', 'ir', [ring(y, cx, cz + 0.2, r * 1.05, r * 0.85, 6, math.pi / 6) for y, r in prof]))
        ch = [P(cx, 26.4, cz + 0.2), P(cx, 31.0, cz + 0.2), P(cx, 35.0, cz)]
        out.append(K.tube('chimney', 'body', 'ir', ch, [1.3, 1.15, 1.1], 6))
        out.append(K.tube('chimney_cap', 'body', 'ir', [ch[2] + P(0, -0.6, 0), ch[2] + P(0, 0.6, 0)], [1.7, 1.7], 6))
        mouths = [(P(cx, 16.2, cz - 2.9), (1.5, 1.2, 0.6)), (P(cx, 20.6, cz - 2.5), (1.0, 0.8, 0.5))]
        top = P(cx, 35.6, cz)
    else:  # 低く広い薬缶、短い煙突 2 本
        prof = ((16.2, 3.0), (17.2, 4.8), (19.2, 5.2), (21.4, 4.6), (22.6, 3.0))
        out.append(K.loft('pot', 'body', 'ir', [ring(y, cx, cz - 0.6, r, r * 0.75, 10, 0.0) for y, r in prof]))
        for j, (dx, h) in enumerate(((-2.0, 4.2), (2.6, 6.0))):
            ch = [P(cx + dx, 21.6, cz - 0.6), P(cx + dx * 1.2, 22.6 + h, cz - 1.0)]
            out.append(K.tube('chimney%d' % j, 'body', 'ir', ch, [0.95, 0.85], 6))
            out.append(K.tube('chimney_cap%d' % j, 'body', 'ir', [ch[1] + P(0, -0.4, 0), ch[1] + P(0, 0.5, 0)], [1.3, 1.3], 6))
        mouths = [(P(cx, 18.8, cz - 4.4), (2.2, 1.0, 0.6)), (P(cx - 5.0, 19.0, cz - 0.6), (0.6, 1.0, 1.4)), (P(cx + 5.2, 19.0, cz - 0.6), (0.6, 1.0, 1.4))]
        top = P(cx + 2.6 * 1.2, 22.6 + 6.0, cz - 1.0)
    for j, (c, r) in enumerate(mouths):  # 焚き口の火（いつも光る）
        out.append(K.blob('mouth%d' % j, 'body', 'gl', c, list(r), 6, 3))
    # 負い紐（両肩から背の釜へ）
    for s in (-1, 1):
        out.append(K.tube('strap_%d' % (s > 0), 'body', 'lt', [P(s * 1.4, 21.6, 2.2), P(s * 2.0, 25.8, 1.6), P(s * 2.2, 26.6, -0.6), P(s * 2.2, 24.0, -2.6)], [0.55, 0.55, 0.55, 0.55], 5, flat=0.45, up=(1, 0, 0)))
    out.append(K.tube('strap_belt', 'body', 'lt', [P(-2.4, 16.8, 0.4), P(0, 16.8, 2.4), P(2.4, 16.8, 0.4)], [0.6, 0.6, 0.6], 5, flat=0.5, up=(0, 1, 0)))
    k['top'] = top
    return out


def crust(k):
    v = k['v']
    out = []
    hc = HC
    if v == 'A':  # 低く広い円盤の笠と長い髭
        rings = [ring(y + HY, 0, 1.5 + HZ, r, r, 10, 0.1) for y, r in ((31.6, 1.6), (32.4, 4.4), (32.6, 6.6), (33.3, 6.6), (34.0, 4.0), (34.6, 1.4))]
        out.append(K.loft('cr_hat', 'crust_head', 'cl', rings))
        beard = [P(0, 29.4 + HY, 3.4 + HZ), P(0, 26.6 + HY, 4.2 + HZ), P(0.2, 23.6 + HY, 4.4 + HZ), P(0.4, 21.4 + HY, 4.0 + HZ)]
        out.append(K.tube('cr_beard', 'crust_head', 'cl', beard, [1.9, 1.8, 1.3, 0.0], 6, flat=0.45, up=(1, 0, 0), tip1=True))
    elif v == 'B':  # 垂れた円錐の笠と三つに割れた髭
        rings = [ring(y + HY, 0, 1.5 + HZ, r, r, 10, 0.1) for y, r in ((31.4, 1.8), (31.0, 7.0), (31.7, 6.9), (33.6, 3.4), (35.4, 0.8))]
        out.append(K.loft('cr_hat', 'crust_head', 'cl', rings))
        for j, dx in enumerate((-1.1, 0.0, 1.1)):
            out.append(K.tube('cr_beard%d' % j, 'crust_head', 'cl', [P(dx * 0.6, 29.2 + HY, 3.4 + HZ), P(dx, 26.8 + HY, 4.0 + HZ), P(dx * 1.3, 24.6 + abs(dx) + HY, 3.8 + HZ)], [0.9, 0.7, 0.0], 5, tip1=True))
    else:  # 二段の笠（広い縁＋低い太鼓）と編んだ長い髭
        out.append(K.loft('cr_hat', 'crust_head', 'cl', [ring(y + HY, 0, 1.5 + HZ, r, r, 10, 0.1) for y, r in ((31.8, 2.0), (32.4, 5.8), (33.0, 5.8), (33.2, 3.0))]))
        out.append(K.loft('cr_hat2', 'crust_head', 'cl', [ring(y + HY, 0, 1.5 + HZ, r, r, 8, 0.1) for y, r in ((32.6, 3.0), (35.0, 3.0), (35.6, 2.4))]))
        pts = [P(0, 29.4 + HY, 3.4 + HZ)]
        for i in range(5):
            pts.append(P(0.4 * (-1) ** i, 27.2 - i * 2.0, 4.2 - i * 0.05))
        out.append(K.tube('cr_beard', 'crust_head', 'cl', pts, [1.5, 1.4, 1.1, 1.2, 0.9, 0.0], 6, tip1=True))
    out.append(K.blob('cr_face', 'crust_head', 'dk', hc + P(0, -0.4, 1.8), [1.9, 1.5, 0.9], 6, 3))
    # 胴の灰の殻（背は釜があるので前と横だけ。裾は膝の上で止める）
    out.append(K.tube('cr_cloak', 'crust_body', 'cl', [P(0, 26.4, 1.6), P(0, 22.8, 0.6), P(0, 17.0, 0.4), P(0, 12.0, 0.4), P(0, 9.6, 0.4)], [3.0, 3.6, 3.8, 4.6, 5.0], 8, flat=0.8, up=(1, 0, 0), phase=math.pi / 8))
    # 左肩だけ二重の大きな肩当て、右は小さな塊
    a = PIV['arm_l']
    out.append(K.blob('cr_pad0', 'crust_arm_l', 'cl', a + P(0.6, 1.4, 0.0), [3.4, 1.5, 3.0], 7, 4, rot=K.rot_m(0, 0, -22)))
    out.append(K.blob('cr_pad1', 'crust_arm_l', 'cl', a + P(1.8, -0.6, 0.0), [2.8, 1.3, 2.6], 7, 4, rot=K.rot_m(0, 0, -38)))
    out.append(K.blob('cr_sh0', 'crust_arm_r', 'cl', PIV['arm_r'] + P(-0.4, 0.6, 0), [2.2, 1.7, 2.2], 6, 4))
    for arm, fore in (('arm_r', 'forearm_r'), ('arm_l', 'forearm_l')):
        a, f = PIV[arm], PIV[fore]
        if arm == 'arm_r':
            out.append(K.tube('cr_band_r', 'crust_arm_r', 'cl', [a + (f - a) * 0.35, a + (f - a) * 0.65], [1.7, 1.6], 6))
        h = f + P(0, -6.3, 0.9)
        out.append(K.tube('cr_bfore_' + arm[-1], 'crust_fore_' + arm[-1], 'cl', [f + (h - f) * 0.45, f + (h - f) * 0.8], [1.6, 1.5], 6))
    for leg in ('leg_r', 'leg_l'):
        l = PIV[leg]
        out.append(K.tube('cr_shin_' + leg[-1], 'crust_' + leg, 'cl', [P(l[0], 6.4, 0.3), P(l[0], 2.6, 0.2)], [1.8, 1.9], 6))
    return out


def flare(k):
    """燃えた姿: 頭の炎の冠（屑と同じ）、煙突の口と釜の口からの炎、両肩の小さな炎。"""
    out = [p for p in H.flare(k) if p.name.startswith('fl_h')]
    top = k['top']
    for i, (dx, dz, h) in enumerate(((0, 0, 5.0), (-0.8, 0.6, 3.4), (0.9, -0.5, 3.8))):
        b = top + P(dx * 0.5, 0, dz * 0.5)
        out.append(K.tube('fl_c%d' % i, 'flare_body', 'gl', [b + P(0, -0.8, 0), b + P(dx, h * 0.5, dz), b + P(dx * 1.4, h, dz * 1.4 - 0.6)], [1.1, 0.8, 0.0], 5, tip1=True))
    for s in (-1, 1):
        b = P(s * 3.0, 25.6, 0.4)
        out.append(K.tube('fl_s%d' % (s > 0), 'flare_body', 'gl', [b + P(0, -1.0, 0), b + P(s * 0.5, 2.0, -0.4), b + P(s * 0.9, 3.8, -1.0)], [1.0, 0.7, 0.0], 5, tip1=True))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=1)
    return core(k) + pot(k) + crust(k) + flare(k)


def build_view(v, flared):
    k = dict(v=v, st=1)
    body = core(k) + pot(k)
    return body + (flare(k) if flared else crust(k))


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 広い円盤の笠・長い髭・丸い釜と曲がる煙突', 'B': 'B 垂れた円錐の笠・割れた髭・高い窯', 'C': 'C 二段の笠・編んだ髭・低い薬缶と煙突 2 本'}


def sil_sheet(out):
    views = [('前', 180, 5), ('横', 90, 5), ('斜め後ろ', 35, 15), ('燃えた姿', 145, 15)]
    W, H_ = 260, 320
    sheet = Image.new('RGBA', (W * 4, (H_ + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('ABC'):
        y = r * (H_ + 30)
        F = build_view(v, False)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(build_view(v, i == 3), yaw, pit, (W, H_), 6.6, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/elder_thrall_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='elder_thrall')
        print('parts', len(F), 'tris', tri_count(F))
