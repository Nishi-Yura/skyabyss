# -*- coding: utf-8 -*-
"""灰被り ash_thrall のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/athr_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/athr_gen.py bb <案> <出力.bbmodel>
モチーフ（ash_thrall_final.py）: 余燼の土地の雑兵。灰の殻をまとった火番で、殻が割れると燃え上がる。
細く背の高い人の影に、窯の煙突のような高い灰の頭巾（crust_head）と裾の広がる灰の外套（crust_body）。両肩に灰の塊、前腕と脛に灰の帯。
燃え上がると殻の骨が消え、黒い炭の芯（割れ目が光る）と背・頭の炎（flare_*）が出る。骨は灰被りの屑と同じ（位置も同じ）なので、
芯と炎は ahusk_gen を使い、殻と火掻き棒（先が二股）だけをここで作る。前は +Z（root が Y 180°）。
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


# 敵の武器（受け口の骨の形）は体と別のメッシュにする（lordmesh install → install_lowpoly.py --split。LowPolyGeoRenderer の OwnWeaponLayer が描く）
SPLIT = ('socket_main',)


def skeleton(c=0):
    return H.skeleton()


def core(k):
    out = [p for p in H.core(k) if not p.name.startswith(('poker', 'nail')) and p.name not in ('core_hand_r', 'core_forearm_r')]  # 釘は屑だけのもの
    s = PIV['socket_main']
    f = PIV['forearm_r']
    out.append(K.tube('core_fore_r2', 'forearm_r', 'co', [f, s + P(0, 2.2, -0.2)], [1.0, 0.9], 6))  # 前腕の芯は拳の中で止める
    out.append(K.blob('core_fist_r', 'forearm_r', 'co', s + P(0, -0.1, 0), [1.7, 1.7, 1.7], 6, 3))  # 火掻き棒を深く握る拳
    out.append(K.tube('poker', 'socket_main', 'ir', [s + P(0, -5.0, 0), s + P(0, 6.0, 0.1), s + P(0, 20.5, 0.3)], [0.5, 0.45, 0.42], 5))
    top = s + P(0, 20.5, 0.3)
    out.append(K.tube('poker_yoke', 'socket_main', 'ir', [top + P(-1.6, 0, 0), top + P(1.6, 0, 0)], [0.5, 0.5], 5))
    for j in (-1, 1):  # 二股の焼けた先
        out.append(K.tube('poker_tine%d' % (j > 0), 'socket_main', 'gl', [top + P(j * 1.5, -0.3, 0), top + P(j * 1.7, 2.0, 0.2), top + P(j * 1.3, 3.6, 0.8)], [0.5, 0.42, 0.0], 5, tip1=True))
    return out


def crust(k):
    v = k['v']
    out = []
    hc = P(0, 30.8, 1.5)
    if v == 'A':  # 段の付いた煙突の頭巾
        out.append(K.tube('cr_hood', 'crust_head', 'cl', [hc + P(0, -3.0, 0), hc + P(0, -0.5, -0.2), hc + P(0, 2.4, -0.6), hc + P(0, 2.4, -0.6), hc + P(0, 5.2, -1.0), hc + P(0, 8.6, -1.4)], [3.8, 3.7, 3.4, 2.7, 2.6, 2.2], 7, phase=math.pi / 7))
        out.append(K.tube('cr_cap', 'crust_head', 'cl', [hc + P(0, 8.6, -1.4), hc + P(0, 9.6, -1.5)], [2.8, 2.5], 7, phase=math.pi / 7))  # 煙突の口の縁
        out.append(K.tube('cr_flue', 'crust_head', 'dk', [hc + P(0, 9.4, -1.5), hc + P(0, 9.75, -1.5)], [1.9, 1.9], 7, phase=math.pi / 7))
    elif v == 'B':  # 一本の尖った円錐
        out.append(K.tube('cr_hood', 'crust_head', 'cl', [hc + P(0, -3.0, 0), hc + P(0, 1.0, -0.3), hc + P(0, 6.0, -1.2), hc + P(0, 11.0, -2.6)], [3.8, 3.6, 2.2, 0.0], 7, tip1=True, phase=math.pi / 7))
    else:  # 三段の塔
        for i in range(3):
            y = -2.6 + i * 3.6
            r = 4.0 - i * 0.9
            out.append(K.tube('cr_hood%d' % i, 'crust_head', 'cl', [hc + P(0, y, -0.3 * i), hc + P(0, y + 3.0, -0.3 * i - 0.2)], [r, r * 0.82], 7, phase=math.pi / 7))
    # 顔の暗い穴（頭巾の前の開き）
    out.append(K.blob('cr_face', 'crust_head', 'dk', hc + P(0, -0.3, 2.7), [1.9, 2.3, 1.0], 6, 3))
    # 裾の広がる外套（前は胸の下で開く）
    out.append(K.tube('cr_cloak', 'crust_body', 'cl', [P(0, 27.0, 0.6), P(0, 23.0, 0.4), P(0, 17.0, 0.2), P(0, 11.0, 0.0), P(0, 8.0, 0.0)], [3.2, 4.0, 4.4, 5.4, 6.0], 8, flat=0.85, up=(1, 0, 0), phase=math.pi / 8))
    for s in (-1, 1):  # 両肩の灰の塊
        out.append(K.blob('cr_sh%d' % (s > 0), 'crust_body', 'cl', P(s * 4.4, 26.2, 0.4), [2.8, 2.2, 2.6], 6, 4))
    # 腕と脚の灰の帯
    for arm, fore in (('arm_r', 'forearm_r'), ('arm_l', 'forearm_l')):
        a, f = PIV[arm], PIV[fore]
        out.append(K.tube('cr_band_' + arm[-1], 'crust_' + arm, 'cl', [a + (f - a) * 0.35, a + (f - a) * 0.65], [1.7, 1.6], 6))
        h = f + P(0, -6.3, 0.9)
        out.append(K.tube('cr_bfore_' + arm[-1], 'crust_fore_' + arm[-1], 'cl', [f + (h - f) * 0.45, f + (h - f) * 0.8], [1.6, 1.5], 6))
    for leg in ('leg_r', 'leg_l'):
        l = PIV[leg]
        out.append(K.tube('cr_shin_' + leg[-1], 'crust_' + leg, 'cl', [P(l[0], 6.4, 0.3), P(l[0], 2.6, 0.2)], [1.8, 1.9], 6))
    return out


def flare(k):
    return H.flare(k)


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=1)
    return core(k) + crust(k) + flare(k)


def build_view(v, flared):
    k = dict(v=v, st=1)
    return core(k) + (flare(k) if flared else crust(k))


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 段の付いた煙突の頭巾・裾の広い外套', 'B': 'B 尖った円錐の頭巾', 'C': 'C 三段の塔の頭巾'}


def sil_sheet(out):
    views = [('前', 180, 5), ('横', 90, 5), ('斜め', 145, 15), ('燃えた姿', 145, 15)]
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
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/ash_thrall_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='ash_thrall')
        print('parts', len(F), 'tris', tri_count(F))
