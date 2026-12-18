# -*- coding: utf-8 -*-
"""灰の打ち手 ash_striker のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/astrk_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/astrk_gen.py bb <案> <出力.bbmodel> [形 0|1|2]
モチーフ（ash_striker_final.py）: 終章の炉の島の雑兵。前の灰炉の鍛冶の抜け殻で、大槌を担いで振り下ろす。
背を丸めて肩を張った低い鍛冶。革の頭巾に鉄の覗き板（横一本の暗い溝）、膝までの厚い革の前掛け、右肩だけ厚い鉄の肩当て・
左の前腕は鎖巻き、右手に柄の長い大槌（頭は金床の形の鉄塊。打ち面は前と後ろ）。前は -Z（root の回転なし）。骨は今の geo のまま。
形（geo の名前）: 0 = ash_striker（元）/ 1 = ash_striker_s1（歪み: 暗く、光る割れ目）/ 2 = ash_striker_s2（崩れ: 覗き板・肩当ての上・
大槌の後ろの角が浮き、鎖が一巻き外れて浮く）。lordmesh の段の数字（_s1 → 1）がそのまま形の番号になる。
大槌は今の箱と同じ所（柄は右手を通って縦、頭は顔の右で前へ）。slam のアニメがこの置き方で作ってあるため。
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
SKEL = json.loads((ROOT / 'tools/sources/ash_striker_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 16, 0)
PICK_V = 'D'
STAGE = 0
SQ = math.pi / 4


# 敵の武器（受け口の骨の形）は体と別のメッシュにする（lordmesh install → install_lowpoly.py --split。LowPolyGeoRenderer の OwnWeaponLayer が描く）
SPLIT = ('hammer',)


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def body(k):
    v, st = k['v'], k['st']
    out = []
    out.append(K.tube('torso', 'body', 'cf', [P(0, 10.5, 0), P(0, 16, 0.3), P(0, 22, 0.8), P(0, 25.6, -0.6)], [4.4, 5.4, 6.4, 4.0], 7, flat=0.66, up=(1, 0, 0), phase=math.pi / 7))
    out.append(K.blob('hump', 'body', 'cf', P(0.8, 21.4, 3.4), [5.6, 4.4, 3.4], 6, 4))
    out.append(K.tube('belt', 'body', 'br', [P(0, 12.6, 0), P(0, 14.0, 0)], [5.0, 5.1], 7, flat=0.7, up=(1, 0, 0), phase=math.pi / 7))
    out.append(K.tube('apron', 'body', 'le', [P(0, 20.5, -3.6), P(0, 13, -4.3), P(0, 4.6, -4.6)], [4.4, 4.8, 4.4], 6, flat=0.16, up=(1, 0, 0)))
    if v == 'D':  # 炉の抜け殻: 背の瘤に炉の焚き口（格子から熾が光る）と、肩の後ろから頭の上へ突き出る煙突（崩れでは折れて傾く）
        out.append(K.blob('hatch', 'body', 'ir', P(0.8, 20.6, 6.4), [2.6, 2.4, 0.9], 6, 3))
        lean = P(1.4, 0, 1.2) if st >= 2 else P(0, 0, 0)
        out.append(K.tube('chimney', 'body', 'ir', [P(2.6, 22.0, 4.6), P(2.8, 28.0, 5.4), P(3.0, 33.4, 6.0) + lean], [1.3, 1.15, 1.1], 6))
        out.append(K.tube('chim_cap', 'body', 'ir', [P(3.0, 32.8, 6.0) + lean, P(3.0, 34.2, 6.0) + lean], [1.7, 1.5], 6))
    # 頭: 革の頭巾と鉄の覗き板
    h = PIV['head']
    if v == 'A':  # 丸い頭巾、後ろへ垂れる
        out.append(K.blob('hood', 'head', 'le', h + P(0, 1.6, 0.6), [3.6, 3.4, 3.8], 7, 4))
        out.append(K.tube('hood_tail', 'head', 'le', [h + P(0, 1.0, 2.6), h + P(0, -1.2, 4.6), h + P(0, -3.4, 5.2)], [2.6, 2.0, 0.6], 6))
    elif v in ('B', 'D'):  # 尖った頭巾
        out.append(K.tube('hood', 'head', 'le', [h + P(0, -1.2, 0.6), h + P(0, 2.0, 0.6), h + P(0, 5.0, 2.2), h + P(0, 7.6, 4.4)], [3.4, 3.8, 2.4, 0.0], 7, tip1=True))
    else:  # 鍔の広い溶接の面
        out.append(K.blob('hood', 'head', 'le', h + P(0, 1.4, 0.8), [3.4, 3.2, 3.4], 7, 4))
        out.append(K.tube('brim', 'head', 'le', [h + P(0, 4.0, 0.4), h + P(0, 4.6, 0.4)], [5.6, 5.2], 8))
    off = P(0, 0.8, -2.2) if st >= 2 else P(0, 0, 0)  # 崩れ: 覗き板が浮く
    vz = h[2] - 3.2
    out.append(K.tube('visor', 'head', 'ir', [P(0, h[1] - 1.4, vz) + off, P(0, h[1] + 3.6, vz - 0.4) + off], [3.3, 3.1], 4, phase=SQ, flat=0.28, up=(1, 0, 0)))
    out.append(K.tube('slit', 'head', 'dk', [P(-2.4, h[1] + 1.4, vz - 0.9) + off, P(2.4, h[1] + 1.4, vz - 0.9) + off], [0.5, 0.5], 4, phase=SQ))
    return out


def arms(k):
    st = k['st']
    out = []
    a = PIV['arm_r']  # +X 側: 厚い肩当てと大槌を握る手
    up = P(0, 1.2, 0) if st >= 2 else P(0, 0, 0)
    out.append(K.blob('pauld', 'arm_r', 'ir', a + P(1.6, 1.0, 0), [4.2, 3.0, 4.4], 6, 4))
    out.append(K.tube('pauld_top', 'arm_r', 'ir', [a + P(1.8, 3.4, 0) + up, a + P(1.8, 4.8, 0) + up], [3.6, 2.6], 6, flat=0.85, up=(0, 0, 1)))
    out.append(K.tube('arm_r_up', 'arm_r', 'cf', [a + P(0.4, 0, 0), a + P(1.8, -6.6, -0.8)], [1.9, 1.7], 6))
    out.append(K.tube('arm_r_lo', 'arm_r', 'cf', [a + P(1.8, -6.6, -0.8), P(6.4, 11.4, -3.0)], [1.7, 1.6], 6))
    out.append(K.blob('hand_r', 'arm_r', 'le', P(6.4, 10.8, -3.2), [1.9, 1.9, 1.9], 6, 3))
    a = PIV['arm_l']  # -X 側: 鎖巻きの前腕
    out.append(K.blob('sh_l', 'arm_l', 'cf', a + P(-0.8, 0.2, 0), [2.4, 2.2, 2.4], 6, 3))
    out.append(K.tube('arm_l_up', 'arm_l', 'cf', [a + P(-0.4, 0, 0), a + P(-1.8, -6.6, -0.4)], [1.8, 1.6], 6))
    el = a + P(-1.8, -6.6, -0.4)
    wr = a + P(-2.0, -12.6, -1.8)
    out.append(K.tube('arm_l_lo', 'arm_l', 'cf', [el, wr], [1.7, 1.6], 6))
    out.append(K.blob('hand_l', 'arm_l', 'le', wr + P(0, -1.0, -0.2), [1.8, 1.8, 1.8], 6, 3))
    for i in range(3):  # 鎖の巻き（3 巻き。崩れで 1 巻きが外れて浮く）
        t = 0.2 + i * 0.3
        c = el + (wr - el) * t
        if st >= 2 and i == 1:
            c = c + P(-2.0, 0.6, -1.2)
        out.append(K.tube('chain%d' % i, 'arm_l', 'ir', [c + P(0, -0.45, 0), c + P(0, 0.45, 0)], [2.2, 2.2], 6, phase=0.3 * i))
    return out


def hammer(k):
    st = k['st']
    out = []
    tilt = math.radians(4.79)

    def R(y, z):  # 箱の大槌と同じ X まわりの 4.79° の傾き（柄の付け根まわり）
        y0, z0 = 8.5, -3.0
        dy, dz = y - y0, z - z0
        return y0 + dy * math.cos(tilt) - dz * math.sin(tilt), z0 + dy * math.sin(tilt) + dz * math.cos(tilt)

    def Q(x, y, z):
        yy, zz = R(y, z)
        return P(x, yy, zz)

    x = 6.4
    out.append(K.tube('handle', 'hammer', 'wd', [Q(x, 6.6, -3.0), Q(x, 26.0, -3.0)], [0.75, 0.7], 6))
    out.append(K.blob('pommel', 'hammer', 'ir', Q(x, 6.6, -3.0), [1.2, 1.0, 1.2], 6, 3))
    out.append(K.tube('head_lo', 'hammer', 'ir', [Q(x, 28.4, -11.0), Q(x, 28.4, -1.8)], [3.1, 3.1], 4, phase=SQ))  # 金床の腰
    out.append(K.tube('head_top', 'hammer', 'ir', [Q(x, 31.8, -11.6), Q(x, 31.8, -0.9)], [3.9, 3.9], 4, phase=SQ, flat=0.42, up=(1, 0, 0)))  # 上の張り出し板
    out.append(K.tube('hoop', 'hammer', 'br', [Q(x, 29.2, -7.2), Q(x, 29.2, -5.6)], [3.5, 3.5], 4, phase=SQ))
    off = P(0, 1.4, 1.2) if st >= 2 else P(0, 0, 0)
    out.append(K.tube('horn', 'hammer', 'ir', [Q(x, 30.2, -1.4) + off, Q(x, 30.6, 1.6) + off, Q(x, 30.2, 4.4) + off], [1.8, 1.1, 0.0], 6, tip1=True))
    return out


def legs(k):
    out = []
    for leg in ('leg_l', 'leg_r'):
        c = PIV[leg]
        s = -1 if c[0] < 0 else 1
        out.append(K.tube(leg + '_thigh', leg, 'cf', [c + P(0, 1.2, 0), c + P(s * 0.2, -6.0, -0.6)], [2.2, 1.9], 6))
        out.append(K.tube(leg + '_boot', leg, 'le', [c + P(s * 0.2, -6.0, -0.6), P(c[0] + s * 0.2, 2.0, -0.8), P(c[0] + s * 0.2, 0.3, -1.0)], [1.8, 2.2, 2.3], 6))
        out.append(K.blob(leg + '_toe', leg, 'le', P(c[0] + s * 0.2, 1.0, -3.2), [2.0, 1.0, 2.0], 6, 3))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=STAGE if st is None else st)
    return body(k) + arms(k) + hammer(k) + legs(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 丸い頭巾・後ろへ垂れる', 'B': 'B 尖った頭巾', 'C': 'C 鍔の広い溶接の面', 'D': 'D B に背の炉の焚き口と頭の上へ突き出る煙突'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', -35, 15), ('形 2', -35, 15)]
    W, H = 260, 300
    sheet = Image.new('RGBA', (W * 4, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('BD'):
        y = r * (H + 30)
        F = build(v, 0)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            FF = build(v, 2) if i == 3 else F
            sheet.paste(K.render(FF, yaw, pit, (W, H), 7.5, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/ash_striker_mesh_sil_1204.png'))
    elif cmd == 'bb':
        st = int(sys.argv[4]) if len(sys.argv) > 4 else 0
        F = build(sys.argv[2], st)
        K.to_bb(F, skeleton(), sys.argv[3], name='ash_striker' + ('_s%d' % st if st else ''))
        print('parts', len(F), 'tris', tri_count(F))
