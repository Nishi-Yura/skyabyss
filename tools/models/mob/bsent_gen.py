# -*- coding: utf-8 -*-
"""骨の番兵 bone_sentinel のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/bsent_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/bsent_gen.py bb <案> <出力.bbmodel>
モチーフ（bone_sentinel_final.py）: 岩鯨の背を守る番兵。鯨の骨を組んで立った骸で、正面の傷を骨の盾で半分にする。
胸は大きな鯨の椎骨（丸い円盤の面）・両肩へ斜めに張り出す横突起（角のような肩）・背から頭の後ろへ高く立つ棘突起（帆）・
頭は前へ長く突き出る鯨の頭骨（白い歯の並ぶ下あご）・腰を抱く二本の肋・太い骨の脚と幅広の足。
左手（骨 socket_off）に鯨の肩甲骨の大盾（上が広い扇、表に斜めの稜と苔）、右手に歯の並ぶ鯨のあご骨の棍（骨 socket_main。右の前腕の子として skeleton_1204.json に足した）。
光る所は胸の椎骨の穴（髄の青緑の火。前と背の両方）。前は -Z、左は +X。骨は今の geo のまま。
材質: bn 骨 / wt 歯 / tn 腱 / dk 眼窩 / mr 髄の火。苔は絵（上向きの面の点）。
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
SKEL = json.loads((ROOT / 'tools/sources/bone_sentinel_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 17, 0)
PICK_V = 'A'
STAGE = 0
UX = (1, 0, 0)
UY = (0, 1, 0)
UZ = (0, 0, 1)


# 敵の武器（受け口の骨の形）は体と別のメッシュにする（lordmesh install → install_lowpoly.py --split。LowPolyGeoRenderer の OwnWeaponLayer が描く）
SPLIT = ('socket_off', 'socket_main')


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


def torso(k):
    v = k['v']
    out = []
    # 胸の大きな椎骨（円盤）と、前後へ抜ける髄の穴
    out.append(K.tube('disc', 'body', 'bn', [P(0, 19.6, -3.0), P(0, 19.6, -2.4), P(0, 19.6, 1.4), P(0, 19.6, 2.0)], [4.3, 4.7, 4.7, 4.3], 10, phase=math.pi / 10))
    out.append(K.tube('canal', 'body', 'mr', [P(0, 19.8, -3.12), P(0, 19.8, 2.12)], [1.5, 1.5], 8, phase=math.pi / 8))
    # 横突起（両肩へ斜めに張り出す角）
    for s in (-1, 1):
        sd = 'l' if s > 0 else 'r'
        if v == 'B':
            pts = [P(s * 3.2, 21.0, -0.4), P(s * 7.0, 23.6, 0.0), P(s * 8.6, 27.6, 0.6), P(s * 8.0, 31.0, 1.2)]
            rr = [1.7, 1.3, 0.9, 0.0]
        else:
            pts = [P(s * 3.2, 21.0, -0.4), P(s * 6.4, 22.8, 0.0), P(s * 8.8, 24.8, 0.3)]
            rr = [1.7, 1.2, 0.0]
        out.append(K.tube('trans_' + sd, 'body', 'bn', pts, rr, 6, tip1=True))
        out.append(K.tube('tie_' + sd, 'body', 'tn', [P(s * 4.4, 21.4, -0.4), P(s * 5.0, 21.8, -0.4)], [1.6, 1.6], 6))
        out.append(K.tube('clav_' + sd, 'body', 'bn', [P(s * 3.0, 20.6, -0.3), P(s * 5.8, 21.0, 0.0)], [1.0, 1.0], 5))
    # 背から頭の後ろへ立つ棘突起（帆）
    if v == 'C':
        for i, (dz, h) in enumerate(((1.6, 31.0), (3.2, 33.6), (4.8, 30.0))):
            out.append(K.tube('sail%d' % i, 'body', 'bn', [P(0, 21.0, dz - 0.4), P(0, (21 + h) / 2, dz + 0.8), P(0, h, dz + 1.6)], [1.1, 0.8, 0.0], 5, tip1=True))
    elif v == 'A':
        out.append(K.tube('sail', 'body', 'bn', [P(0, 21.6, 1.4), P(0, 27.4, 3.0), P(0, 33.6, 4.6)], [2.4, 1.9, 0.0], 5, flat=0.34, up=UZ, tip1=True))
    # 首・背骨・骨盤・腰を抱く肋
    out.append(K.tube('neck', 'body', 'bn', [P(0, 22.0, 0.2), P(0, 24.6, -0.8)], [1.3, 1.2], 6))
    out.append(K.tube('spine', 'body', 'bn', [P(0, 16.0, 0.8), P(0, 13.6, 1.0), P(0, 11.4, 0.6)], [1.3, 1.2, 1.2], 6))
    out.append(K.tube('pelvis', 'body', 'bn', [P(0, 10.4, 0.0), P(0, 11.4, 0.2), P(0, 12.6, 0.4)], [3.0, 3.6, 2.4], 7, flat=0.55, up=UX))
    for s in (-1, 1):
        out.append(K.tube('rib_' + ('l' if s > 0 else 'r'), 'body', 'bn', [P(s * 0.6, 16.8, 1.4), P(s * 3.4, 16.0, 0.8), P(s * 3.9, 14.0, -1.0), P(s * 1.6, 12.8, -2.6)], [0.6, 0.6, 0.55, 0.45], 5))
    return out


def head(k):
    out = []
    out.append(K.blob('cranium', 'head', 'bn', P(0, 27.0, 0.2), [3.2, 2.2, 2.8], 7, 4))
    out.append(K.tube('neckh', 'head', 'bn', [P(0, 26.2, 0.8), P(0, 23.6, 0.0)], [1.4, 1.3], 6))
    out.append(K.tube('rostrum', 'head', 'bn', [P(0, 26.8, -1.2), P(0, 26.3, -5.0), P(0, 25.4, -10.2)], [2.8, 2.2, 0.9], 6, flat=0.55, up=UX))
    out.append(K.tube('jaw', 'head', 'bn', [P(0, 24.4, 0.8), P(0, 23.9, -4.2), P(0, 23.8, -9.6)], [2.6, 2.0, 0.8], 6, flat=0.35, up=UX))
    for s in (-1, 1):
        sd = 'l' if s > 0 else 'r'
        out.append(K.blob('sock_' + sd, 'head', 'dk', P(s * 2.5, 26.7, -1.4), [0.7, 0.8, 0.9], 5, 3))
        for j in range(5):
            z = -1.6 - j * 1.6
            w = 1.8 - j * 0.28
            out.append(K.tube('tooth%d%s' % (j, sd), 'head', 'wt', [P(s * w, 24.2 - j * 0.08, z), P(s * w, 25.3 - j * 0.08, z - 0.2)], [0.35, 0.0], 4, tip1=True))
    return out


def limbs(k):
    out = []
    for s, arm, fore in ((1, 'left_arm', 'left_forearm'), (-1, 'right_arm', 'right_forearm')):
        out.append(K.blob(arm + '_head', arm, 'bn', P(s * 5.6, 21.0, 0.0), [1.4, 1.4, 1.4], 6, 3))
        out.append(K.tube(arm + '_hum', arm, 'bn', [P(s * 5.6, 21.0, 0.0), P(s * 5.7, 14.6, 0.0)], [1.05, 0.95], 6))
        out.append(K.blob(arm + '_elb', arm, 'bn', P(s * 5.7, 14.5, 0.0), [1.2, 1.1, 1.2], 5, 3))
        out.append(K.tube(fore + '_rad', fore, 'bn', [P(s * 5.7, 15.0, 0.0), P(s * 5.8, 7.8, 0.0)], [0.9, 0.85], 6))
        out.append(K.blob(fore + '_hand', fore, 'bn', P(s * 5.8, 7.0, 0.0), [1.2, 1.3, 1.3], 5, 3))
    # 鯨の肩甲骨の大盾（骨 socket_off。上が広い扇、表に斜めの稜、手からの腱の帯）
    out.append(K.tube('shield', 'socket_off', 'bn', [P(9.2, 0.6, 0.0), P(9.4, 9.6, 0.0), P(9.2, 19.8, 0.0)], [1.6, 3.4, 4.7], 7, flat=0.18, up=UZ))
    out.append(K.tube('shield_ridge', 'socket_off', 'bn', [P(10.1, 2.6, 1.4), P(10.3, 10.0, 0.0), P(10.1, 17.4, -2.6)], [0.75, 0.7, 0.5], 5))
    out.append(K.tube('shield_grip', 'socket_off', 'tn', [P(4.9, 9.0, 0.0), P(8.9, 9.0, 0.0)], [0.75, 0.7], 5))  # 構えの回転の軸（y 9, z 0）の上に通す
    out.append(K.tube('shield_strap', 'socket_off', 'tn', [P(5.2, 11.4, 0.0), P(8.9, 11.6, 0.0)], [0.75, 0.7], 5))  # 前腕に巻く帯
    out.append(K.tube('shield_tie', 'socket_off', 'tn', [P(9.3, 7.0, -1.8), P(9.3, 8.2, 1.8)], [0.85, 0.85], 5))
    # 歯の並ぶ鯨のあご骨の棍（骨 right_forearm）
    out.append(K.tube('club_grip', 'socket_main', 'tn', [P(-5.8, 8.2, 1.0), P(-5.8, 6.2, -0.6)], [0.7, 0.7], 5))
    out.append(K.tube('club', 'socket_main', 'bn', [P(-5.8, 9.4, 2.0), P(-5.8, 5.4, -1.6), P(-5.8, 3.2, -4.6), P(-5.8, 2.6, -6.8)], [0.8, 1.2, 1.5, 1.1], 6, flat=0.6, up=UY))
    for j in range(4):
        t = 0.3 + j * 0.2
        b = P(-5.8, 5.4 - (5.4 - 2.8) * t, -1.6 - (6.8 - 1.6) * t)
        out.append(K.tube('ctooth%d' % j, 'socket_main', 'wt', [b + P(0, 0.6, 0), b + P(0, 2.0, -0.5)], [0.4, 0.0], 4, tip1=True))
    # 脚と幅広の足
    for s, leg in ((1, 'leg_l'), (-1, 'leg_r')):
        out.append(K.blob(leg + '_hip', leg, 'bn', P(s * 2.2, 10.8, 0.0), [1.5, 1.4, 1.5], 5, 3))
        out.append(K.tube(leg + '_fem', leg, 'bn', [P(s * 2.2, 11.0, 0.0), P(s * 2.4, 5.8, -0.4)], [1.35, 1.15], 6))
        out.append(K.blob(leg + '_knee', leg, 'bn', P(s * 2.4, 5.6, -0.5), [1.5, 1.3, 1.5], 5, 3))
        out.append(K.tube(leg + '_tib', leg, 'bn', [P(s * 2.4, 5.6, -0.4), P(s * 2.4, 1.2, -0.6)], [1.2, 1.05], 6))
        out.append(K.tube(leg + '_foot', leg, 'bn', [P(s * 2.4, 0.8, 1.4), P(s * 2.4, 0.7, -1.4), P(s * 2.4, 0.6, -4.2)], [1.6, 1.9, 1.6], 6, flat=0.4, up=UX))
        out.append(K.tube(leg + '_tie', leg, 'tn', [P(s * 2.4, 4.4, -0.5), P(s * 2.4, 3.6, -0.5)], [1.3, 1.3], 6))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return torso(k) + head(k) + limbs(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 背の高い一枚の帆（ラフ）', 'B': 'B 帆なし・上へ反る長い肩の角', 'C': 'C 三本の棘の櫛'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', -35, 15)]
    W, H = 280, 320
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('ABC'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 7.4, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/bone_sentinel_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='bone_sentinel')
        print('parts', len(F), 'tris', tri_count(F))
