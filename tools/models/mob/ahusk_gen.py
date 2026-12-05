# -*- coding: utf-8 -*-
"""灰被りの屑 ash_husk のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/ahusk_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/ahusk_gen.py bb <案> <出力.bbmodel>
モチーフ（ash_husk_final.py・ラフ C「練りかけの土偶」）: 焦げた細い人形の芯に、灰を練った土の殻を厚く盛った灰被りの未完成。
骨は今の geo のまま（root > body > head / arm_* > forearm_* / leg_*、殻は crust_*、燃えた姿の炎は flare_*）。前は +Z（root が Y 180°）。
殻のある姿: crust_* の土の殻が見える。燃え上がった姿: crust_* が隠れ、芯（body・腕・脚の骨）と flare_* の炎だけになる。
だから芯は殻なしでも人の形に見える太さにし、殻は芯に深く沈める。胸の釘と右手の火掻き棒は芯の骨に付ける（両方の姿で見える）。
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
SKEL = json.loads((ROOT / 'tools/sources/ash_husk_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 17, 0)
PICK_V = 'A'
STAGE = 0
FLARED = False  # sil / 絵で燃えた姿を見るとき（殻を外して炎を出す）


# 敵の武器（受け口の骨の形）は体と別のメッシュにする（lordmesh install → install_lowpoly.py --split。LowPolyGeoRenderer の OwnWeaponLayer が描く）
SPLIT = ('socket_main',)


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def core(k):
    """焦げた芯（いつも見える）。"""
    out = []
    out.append(K.tube('core_torso', 'body', 'co', [P(0, 13.6, 0), P(0, 17.5, 0.2), P(0, 22.5, 0.4), P(0, 26.8, 0.9)], [2.4, 2.0, 2.6, 2.2], 6, flat=0.75, up=(0, 0, 1)))
    out.append(K.tube('core_neck', 'body', 'co', [P(0, 26.0, 0.9), P(0, 28.8, 1.2)], [1.0, 0.9], 5))
    out.append(K.blob('core_head', 'head', 'co', P(0, 30.6, 1.5), [2.2, 2.4, 2.2], 6, 4))
    for s, arm, fore in ((-1, 'arm_r', 'forearm_r'), (1, 'arm_l', 'forearm_l')):
        a, f = PIV[arm], PIV[fore]
        out.append(K.tube('core_sh_' + arm[-1], 'body', 'co', [P(0, 25.2, 0.6), a + P(s * 0.4, 0, 0)], [1.3, 1.2], 5))
        out.append(K.tube('core_' + arm, arm, 'co', [a + P(-s * 0.6, 0.2, 0), f], [1.25, 1.0], 6))
        out.append(K.blob('core_elb_' + arm[-1], fore, 'co', f, [1.1, 1.1, 1.1], 5, 3))
        h = f + P(0, -6.3, 0.9)
        out.append(K.tube('core_' + fore, fore, 'co', [f, h], [1.0, 0.85], 6))
        out.append(K.blob('core_hand_' + arm[-1], fore, 'co', h + P(0, -0.6, 0.1), [1.2, 1.1, 1.3], 5, 3))
    for s, leg in ((-1, 'leg_r'), (1, 'leg_l')):
        l = PIV[leg]
        kn = l + P(s * 0.1, -7.2, 0.5)
        an = P(l[0] + s * 0.2, 1.4, 0.0)
        out.append(K.tube('core_' + leg, leg, 'co', [l + P(0, 1.6, 0), kn, an], [1.5, 1.2, 1.1], 6))
        out.append(K.blob('core_foot_' + leg[-1], leg, 'co', an + P(0, -0.5, 0.9), [1.5, 0.9, 2.2], 5, 3))
    # 胸の釘: 前から背へ抜ける（芯の骨なので燃えた姿でも見える）
    out.append(K.tube('nail', 'body', 'ir', [P(0.6, 22.4, 6.6), P(0.4, 22.0, 0.0), P(0.2, 21.6, -6.6)], [0.75, 0.65, 0.0], 6, tip1=True))
    out.append(K.blob('nail_head', 'body', 'ir', P(0.6, 22.4, 6.9), [1.5, 1.5, 0.55], 6, 3))
    # 火掻き棒（右手。握りの下から頭の上へ立つ）
    h = PIV['socket_main']
    out.append(K.tube('poker', 'socket_main', 'ir', [h + P(0, -4.0, 0), h + P(0, 6.0, 0.1), h + P(0, 18.5, 0.3)], [0.5, 0.45, 0.4], 5))
    top = h + P(0, 18.5, 0.3)
    out.append(K.tube('poker_hook', 'socket_main', 'gl', [top, top + P(0, 1.6, 0.4), top + P(0, 2.6, 1.8), top + P(0, 2.2, 3.0)], [0.55, 0.55, 0.45, 0.0], 5, tip1=True))
    return out


def crust2(v):
    """12/05 の作り直し（v2 は細い人型で特徴が薄い）。殻の形だけを変える（芯は灰被りと共有なので触らない）。"""
    out = []
    a_r, f_r, a_l, f_l = PIV['arm_r'], PIV['forearm_r'], PIV['arm_l'], PIV['forearm_l']
    if v == 'D':  # 窯を背負った屑: 背の土塊が頭より高く左へ傾いて盛り上がり、頭はその下で前へ突き出す。右腕は地に届く土の大拳
        out.append(K.tube('cr_torso', 'crust_body', 'cl', [P(0, 13.4, 0.2), P(0, 16.0, 0.0), P(0, 20.5, -0.4), P(0, 25.0, -0.6)], [3.4, 4.6, 4.8, 3.6], 7, flat=0.85, up=(0, 0, 1), phase=0.5))
        out.append(K.tube('cr_kiln', 'crust_body', 'cl', [P(0.4, 17.6, -2.6), P(1.2, 23.0, -4.2), P(2.4, 29.4, -4.6), P(3.4, 34.4, -3.8), P(3.6, 35.6, -3.4)], [3.6, 5.6, 5.0, 3.4, 2.2], 8, phase=0.3))  # 背の窯（上が左へ傾く）
        out.append(K.tube('cr_mouth', 'crust_body', 'dk', [P(2.8, 33.6, -3.8), P(3.4, 36.0, -3.4)], [1.6, 1.4], 6))  # 窯の口（頂の黒い穴。燃えると火が出る所）
        out.append(K.blob('cr_lump', 'crust_body', 'cl', P(-2.6, 22.6, -3.4), [2.6, 3.0, 2.4], 6, 3))
        out.append(K.blob('cr_head', 'crust_head', 'cl', P(0, 30.4, 2.6), [3.0, 2.6, 3.4], 7, 4))  # 前へ突き出す小さい頭
        out.append(K.blob('cr_sh_r', 'crust_arm_r', 'cl', a_r + P(-0.8, 0.2, -0.2), [3.4, 3.0, 3.2], 6, 4))
        out.append(K.tube('cr_up_r', 'crust_arm_r', 'cl', [a_r + P(-0.4, -1.0, 0), f_r + P(0, 1.2, 0)], [2.4, 2.0], 6))
        out.append(K.tube('cr_fore_r', 'crust_fore_r', 'cl', [f_r + P(0, 1.0, 0), f_r + P(-0.2, -2.0, 0.4), f_r + P(-0.4, -6.4, 0.8), f_r + P(-0.4, -9.4, 1.0)], [2.2, 3.0, 4.0, 2.6], 7, phase=0.4))  # 土の大拳
        out.append(K.tube('cr_band_l', 'crust_arm_l', 'cl', [a_l + P(0.2, 0.4, 0), a_l + P(0.3, -1.8, 0)], [1.8, 1.5], 6))
        out.append(K.tube('cr_band_fl', 'crust_fore_l', 'cl', [f_l + P(0, -3.4, 0.5), f_l + P(0, -4.8, 0.7)], [1.4, 1.3], 6))
        eye = [(P(-1.1, 30.6, 5.6), [0.7, 0.8, 0.5]), (P(1.4, 31.2, 5.4), [0.5, 0.55, 0.45])]  # 大きさの違う目の穴
    elif v == 'E':  # 埴輪の面: 頭の殻が肩より広い平たい面の板（穴 3 つ）、胴は細い筒
        out.append(K.tube('cr_torso', 'crust_body', 'cl', [P(0, 13.4, 0.2), P(0, 18.0, 0.2), P(0, 25.0, 0.6)], [3.2, 3.6, 3.0], 7))
        out.append(K.tube('cr_head', 'crust_head', 'cl', [P(0, 26.6, 2.6), P(0, 30.4, 3.0), P(0, 35.4, 2.8), P(0, 36.4, 2.6)], [3.6, 6.4, 5.2, 2.0], 8, flat=0.35, up=(1, 0, 0)))
        out.append(K.tube('cr_sh_r', 'crust_arm_r', 'cl', [a_r + P(-0.4, -1.0, 0), f_r + P(0, 1.2, 0)], [2.0, 1.7], 6))
        out.append(K.tube('cr_fore_r', 'crust_fore_r', 'cl', [f_r + P(0, 1.0, 0), f_r + P(0, -5.0, 0.7)], [1.8, 1.7], 6))
        out.append(K.tube('cr_band_fl', 'crust_fore_l', 'cl', [f_l + P(0, -3.4, 0.5), f_l + P(0, -4.8, 0.7)], [1.4, 1.3], 6))
        eye = [(P(-1.8, 31.6, 4.4), [0.8, 0.9, 0.5]), (P(1.8, 31.6, 4.4), [0.8, 0.9, 0.5]), (P(0, 28.6, 4.4), [1.1, 0.6, 0.5])]
    else:  # F 垂れる泥: 胴の殻が下へ流れて裾が広がり、肩から泥の筋が垂れる
        out.append(K.tube('cr_torso', 'crust_body', 'cl', [P(0, 9.6, 0.4), P(0, 13.4, 0.2), P(0, 19.0, 0.2), P(0, 25.0, 0.6), P(0, 26.6, 0.8)], [5.6, 4.6, 4.0, 3.8, 2.4], 8))
        for i, (x, z) in enumerate([(-3.4, 1.4), (3.0, -1.8), (-1.0, -3.0)]):
            out.append(K.tube('cr_drip%d' % i, 'crust_body', 'cl', [P(x, 25.4, z), P(x * 1.1, 21.0, z * 1.1), P(x * 1.2, 16.4, z * 1.2)], [1.2, 0.9, 0.0], 5, tip1=True))
        out.append(K.blob('cr_head', 'crust_head', 'cl', P(0.6, 30.2, 1.6), [3.0, 3.6, 3.0], 7, 4))
        out.append(K.tube('cr_fore_r', 'crust_fore_r', 'cl', [f_r + P(0, 1.0, 0), f_r + P(0, -5.0, 0.7)], [2.0, 1.8], 6))
        eye = [(P(-1.2, 31.0, 4.4), [0.75, 0.85, 0.5]), (P(1.4, 30.4, 4.4), [0.75, 0.85, 0.5])]
    for i, (c, r) in enumerate(eye):
        out.append(K.blob('cr_eye%d' % i, 'crust_head', 'dk', c, r, 6, 3))
    for s, leg in ((-1, 'leg_r'), (1, 'leg_l')):
        l = PIV[leg]
        th = 3.0 if v == 'D' else 2.5
        out.append(K.tube('cr_thigh_' + leg[-1], 'crust_' + leg, 'cl', [l + P(0, 0.6, 0), l + P(s * 0.3, -3.6, 0.3), l + P(s * 0.1, -7.6, 0.5)], [th, th + 0.2, 2.0], 6))
        out.append(K.tube('cr_boot_' + leg[-1], 'crust_' + leg, 'cl', [P(l[0] + s * 0.2, 4.6, 0.2), P(l[0] + s * 0.3, 1.6, 0.4), P(l[0] + s * 0.3, 0.0, 0.6)], [1.7, 2.3, 2.4], 6))
    return out


def crust(k):
    """灰を練った土の殻（crust_* の骨。燃えた姿では隠れる）。"""
    v = k['v']
    if v in 'DEF':
        return crust2(v)
    out = []
    if v == 'A':  # 練りかけの土偶: 猫背の瘤・右肩だけ大きな塊・左腕は芯がむき出し
        out.append(K.tube('cr_torso', 'crust_body', 'cl', [P(0, 13.4, 0.2), P(0, 15.6, 0.3), P(0, 19.5, 0.4), P(0, 24.4, 0.4), P(0, 26.6, 0.8)], [3.6, 5.2, 5.0, 4.2, 2.6], 7, flat=0.82, up=(0, 0, 1), phase=0.5))  # 下ぶくれの土偶の胴
        out.append(K.blob('cr_hump', 'crust_body', 'cl', P(1.2, 24.2, -3.0), [4.4, 4.0, 3.6], 6, 4))  # 猫背の瘤（左へ寄る）
        out.append(K.blob('cr_hump2', 'crust_body', 'cl', P(-1.4, 20.4, -3.0), [2.6, 2.4, 2.2], 5, 3))
        out.append(K.blob('cr_head', 'crust_head', 'cl', P(0, 30.8, 1.8), [3.4, 3.0, 3.2], 7, 5))
        sh_r, fr_r = 4.2, 2.1
        sh_l = None
    elif v == 'B':  # 割れた甕: 太い樽の胴と蓋の頭
        out.append(K.tube('cr_torso', 'crust_body', 'cl', [P(0, 13.6, 0), P(0, 16.0, 0), P(0, 21.0, 0), P(0, 25.6, 0.4), P(0, 26.8, 0.6)], [3.4, 5.4, 6.0, 4.6, 2.8], 9))
        out.append(K.tube('cr_rim', 'crust_body', 'cl', [P(0, 25.8, 0.5), P(0, 27.0, 0.6)], [3.6, 3.2], 9))
        out.append(K.tube('cr_head', 'crust_head', 'cl', [P(0, 28.4, 1.3), P(0, 30.2, 1.4), P(0, 33.0, 1.6), P(0, 33.8, 1.6)], [2.8, 3.4, 3.0, 1.2], 8))
        sh_r, fr_r = 2.6, 1.7
        sh_l = 2.4
    else:  # C 灰の板の積み重ね: 前へ傾いた板が重なった胴
        for i in range(5):
            y = 14.8 + i * 2.6
            out.append(K.tube('cr_slab%d' % i, 'crust_body', 'cl', [P(0.2 * (i % 2), y, 0.3 * i - 0.6), P(0.2 * (i % 2), y + 2.1, 0.3 * i - 0.2)], [4.8 - abs(i - 2) * 0.5, 4.4 - abs(i - 2) * 0.5], 6, flat=0.62, up=(0, 0, 1), phase=0.5))
        out.append(K.blob('cr_head', 'crust_head', 'cl', P(0, 31.0, 1.6), [3.0, 3.6, 3.0], 6, 4))
        sh_r, fr_r = 3.0, 1.8
        sh_l = 2.0
    # 親指で押した目の穴 2 つ（頭の殻の前面に沈める）
    hz = 4.5 if v != 'B' else 4.4
    for s in (-1, 1):
        out.append(K.blob('cr_eye%d' % (s > 0), 'crust_head', 'dk', P(s * 1.25, 31.2, hz), [0.75, 0.85, 0.5], 6, 3))
    # 右の肩の土の塊・前腕の殻
    a, f = PIV['arm_r'], PIV['forearm_r']
    out.append(K.blob('cr_sh_r', 'crust_arm_r', 'cl', a + P(-0.6, 0.0, -0.2), [sh_r, sh_r * 0.9, sh_r * 0.95], 6, 4))
    out.append(K.tube('cr_up_r', 'crust_arm_r', 'cl', [a + P(-0.4, -1.0, 0), f + P(0, 1.2, 0)], [2.2, 1.7], 6))
    out.append(K.tube('cr_fore_r', 'crust_fore_r', 'cl', [f + P(0, 1.0, 0.0), f + P(0, -1.2, 0.2), f + P(0, -5.0, 0.7)], [fr_r * 0.8, fr_r, fr_r * 0.85], 6))
    a, f = PIV['arm_l'], PIV['forearm_l']
    if sh_l:
        out.append(K.blob('cr_sh_l', 'crust_arm_l', 'cl', a + P(0.4, 0.2, 0), [sh_l, sh_l * 0.85, sh_l * 0.9], 6, 4))
    else:  # 左腕は肩に土が少しこびりつくだけ
        out.append(K.tube('cr_band_l', 'crust_arm_l', 'cl', [a + P(0.2, 0.4, 0), a + P(0.3, -1.6, 0)], [1.8, 1.6], 6))
    out.append(K.tube('cr_band_fl', 'crust_fore_l', 'cl', [f + P(0, -3.4, 0.5), f + P(0, -4.8, 0.7)], [1.4, 1.3], 6))  # 手首の土の輪
    for s, leg in ((-1, 'leg_r'), (1, 'leg_l')):
        l = PIV[leg]
        out.append(K.tube('cr_thigh_' + leg[-1], 'crust_' + leg, 'cl', [l + P(0, 0.6, 0), l + P(s * 0.3, -3.6, 0.3), l + P(s * 0.1, -7.6, 0.5)], [2.5, 2.7, 2.0], 6))
        out.append(K.tube('cr_boot_' + leg[-1], 'crust_' + leg, 'cl', [P(l[0] + s * 0.2, 4.6, 0.2), P(l[0] + s * 0.3, 1.6, 0.4), P(l[0] + s * 0.3, 0.0, 0.6)], [1.7, 2.3, 2.4], 6))
    return out


def flare(k):
    """燃えた姿の炎（flare_* の骨）: 背と肩から立つ炎の舌、頭の炎の冠。"""
    out = []
    for i, (x, y, z, h, lean) in enumerate(((0, 25.0, -2.6, 7.0, -1.2), (-3.2, 24.6, -1.4, 5.2, -1.6), (3.2, 24.6, -1.4, 5.6, 1.4),
                                            (-1.6, 20.0, -2.8, 4.2, -1.0), (1.8, 19.4, -2.6, 4.0, 1.0))):
        b = P(x, y, z)
        out.append(K.tube('fl_b%d' % i, 'flare_body', 'gl', [b + P(0, -1.0, 0.6), b + P(lean * 0.4, h * 0.5, -0.8), b + P(lean, h, -1.6)], [1.4, 1.0, 0.0], 5, tip1=True))
    for i in range(5):
        th = i / 5 * 2 * math.pi + 0.3
        b = P(math.cos(th) * 1.4, 31.6, 1.5 + math.sin(th) * 1.4)
        out.append(K.tube('fl_h%d' % i, 'flare_head', 'gl', [b + P(0, -0.8, 0), b + P(math.cos(th) * 0.6, 2.2, math.sin(th) * 0.6), b + P(math.cos(th) * 0.4, 3.6 + (i % 2) * 1.2, math.sin(th) * 0.4)], [0.9, 0.6, 0.0], 5, tip1=True))
    return out


def build(v=None, st=None, flared=None):
    v = v or PICK_V
    k = dict(v=v, st=1)
    fl = FLARED if flared is None else flared
    return core(k) + (flare(k) if fl else crust(k)) if fl is not None and fl else core(k) + crust(k) + flare(k)


def build_view(v, flared):
    k = dict(v=v, st=1)
    return core(k) + (flare(k) if flared else crust(k))


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 練りかけの土偶（猫背の瘤・右肩の塊）', 'B': 'B 割れた甕（樽の胴・蓋の頭）', 'C': 'C 灰の板の積み重ね',
         'D': 'D 窯を背負った屑（頭より高い背の窯・地に届く土の大拳）', 'E': 'E 埴輪の面（肩より広い面の板）', 'F': 'F 垂れる泥（裾の広がる胴）'}


def sil_sheet(out, letters='ABC'):
    views = [('前', 180, 5), ('横', 90, 5), ('斜め', 145, 15), ('燃えた姿', 145, 15)]
    W, H = 260, 300
    sheet = Image.new('RGBA', (W * 4, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate(letters):
        y = r * (H + 30)
        F = build_view(v, False)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            FF = build_view(v, i == 3)
            sheet.paste(K.render(FF, yaw, pit, (W, H), 7.0, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/ash_husk_mesh_sil_1204.png'), sys.argv[3] if len(sys.argv) > 3 else 'ABC')
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='ash_husk')
        print('parts', len(F), 'tris', tri_count(F))
