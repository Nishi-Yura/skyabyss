# -*- coding: utf-8 -*-
"""沈み船の水夫 drowned_sailor のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/dsai_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/dsai_gen.py bb <案> <出力.bbmodel>
モチーフ（drowned_sailor_final.py）: 潮の洞・沈んだ神殿の道中の敵。5〜10 離れて銛を投げ、当たると引き寄せる。前は -Z。骨は今の geo のまま。
太い樽の胴に油布の長い外套（立てた襟・前の留め具）・つばの広い雨帽子（後ろのつばは首へ垂れる）・顔の下半分を覆う海藻の髭・
左肩から右の腰へ掛けた綱・右手に前へ構えた銛（返しのある鉄の穂、柄の尻に綱）・左手に提げた船の角灯・長靴。
銛と角灯は敵の武器を分けるまで腕の骨（arm_r・arm_l。受け口の骨がない）に入れる（箱の模型と同じ）。
光る所は角灯の中の灯（青緑の火）だけ。
材質: oc 油布の黄土（外套と帽子）/ tr 紺のズボン / sk 水死の青白い緑の肌 / sw 海藻の髭 / rp 麻の綱 / ir 錆びた鉄 / wd 流木の柄 / bs 真鍮 / gl 灯 / bt 長靴。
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
SKEL = json.loads((ROOT / 'tools/sources/drowned_sailor_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 18, -6)
PICK_V = 'B'
STAGE = 0


# 敵の武器（受け口の骨の形）は体と別のメッシュにする（lordmesh install → install_lowpoly.py --split。LowPolyGeoRenderer の OwnWeaponLayer が描く）
SPLIT = ('socket_main', 'socket_off')


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


def body(k):
    v = k['v']
    out = []
    flare = 1.0 if v != 'C' else 1.18
    out.append(K.blob('barrel', 'torso', 'oc', P(0, 20.4, 0.1), [5.4, 6.0, 3.9], 9, 5))
    out.append(K.tube('collar', 'torso', 'oc', [P(0, 24.8, 0.2), P(0, 27.4, 0.4)], [3.4, 3.7], 8))
    # 左肩から右の腰へ掛けた綱（前の面に沿う）
    sash = [P(4.4, 25.2, -2.2), P(2.0, 22.6, -3.9), P(-1.2, 19.0, -4.0), P(-3.8, 15.8, -3.4), P(-5.0, 14.4, -2.2)]
    out.append(K.tube('sash', 'torso', 'rp', sash, [0.55] * 5, 5))
    # 外套の裾（腰から下へ広がる）
    out.append(K.tube('skirt', 'body', 'oc', [P(0, 15.6, 0.1), P(0, 12.4, 0.2), P(0, 9.2, 0.3)], [5.0, 5.4 * flare, 5.8 * flare], 9, flat=0.78, up=(1, 0, 0)))
    for s in (-1, 1):
        sd = 'l' if s > 0 else 'r'
        hip = P(s * 3.0, 13.2, 0)
        kn = P(s * 3.2, 7.4, -0.2)
        an = P(s * 3.3, 3.6, 0)
        bone = 'leg_' + sd
        out.append(K.tube('thigh_' + sd, bone, 'tr', [hip, kn], [1.9, 1.7], 7))
        out.append(K.tube('boot_' + sd, bone, 'bt', [kn + P(0, 0.4, 0), an, P(s * 3.3, 0.8, -0.2)], [1.95, 1.85, 1.9], 7))
        out.append(K.blob('toe_' + sd, bone, 'bt', P(s * 3.3, 0.9, -1.9), [1.7, 0.9, 1.5], 6, 3))
    return out


def head(k):
    v = k['v']
    out = []
    c = P(0, 29.4, -1.0)
    out.append(K.blob('face', 'head', 'sk', c, [3.0, 3.3, 3.0], 8, 4))
    for s in (-1, 1):
        out.append(K.blob('eye%d' % (s > 0), 'head', 'dk', c + P(s * 1.15, 0.6, -2.7), [0.45, 0.4, 0.3], 4, 2))
    # 顔の下半分を覆う海藻の髭（前へ垂れる房）
    long_ = 1.0 if v == 'A' else 1.45
    for i, x in enumerate((-2.0, -1.0, 0.0, 1.0, 2.0)):
        b = c + P(x, -0.6, -2.6 + abs(x) * 0.35)
        ln = (3.6 + 1.2 * math.cos(x * 1.3)) * long_
        out.append(K.tube('beard%d' % i, 'head', 'sw', [b + P(0, 0.4, 0.4), b + P(x * 0.1, -ln * 0.5, -0.3), b + P(x * 0.2, -ln, 0.1)], [0.75, 0.6, 0.0], 4, tip1=True))
    # つばの広い雨帽子（後ろのつばは首へ垂れる）
    wide = 1.0 if v == 'A' else 1.2
    out.append(K.blob('brim', 'head', 'oc', c + P(0, 2.7, 0.2), [5.4 * wide, 0.55, 5.2 * wide], 12, 3))
    out.append(K.blob('crown', 'head', 'oc', c + P(0, 4.2, 0.4), [3.3, 2.1, 3.3], 8, 4))
    out.append(K.tube('backbrim', 'head', 'oc', [c + P(0, 2.4, 1.6), c + P(0, 0.6, 3.4), c + P(0, -1.6, 3.8)], [3.2, 3.0, 2.4], 6, flat=0.18, up=(0, 0, 1)))
    return out


def arms(k):
    out = []
    # 右腕: 前へ構えた銛
    sh = P(-5.6, 23.6, 0)
    el = P(-6.6, 18.4, 0.6)
    hd = P(-6.8, 16.6, -4.2)
    out.append(K.tube('upper_r', 'arm_r', 'oc', [sh + P(1.4, 0.4, 0), sh, el], [1.9, 1.8, 1.6], 7))
    out.append(K.tube('fore_r', 'arm_r', 'oc', [el, hd + P(0, 0, 1.2)], [1.6, 1.4], 7))
    out.append(K.blob('hand_r', 'arm_r', 'sk', hd, [1.2, 1.2, 1.3], 6, 3))
    x, y = -6.9, 16.6
    out.append(K.tube('shaft', 'socket_main', 'wd', [P(x, y, 5.6), P(x, y, -8.0), P(x, y, -25.0)], [0.55, 0.55, 0.5], 6))
    out.append(K.tube('rope_end', 'socket_main', 'rp', [P(x, y, 5.6), P(x, y - 1.6, 6.6), P(x, y - 3.4, 6.2)], [0.45, 0.4, 0.35], 4))
    out.append(K.tube('socket', 'socket_main', 'ir', [P(x, y, -24.4), P(x, y, -27.0)], [0.75, 0.85], 6))
    out.append(K.tube('point', 'socket_main', 'ir', [P(x, y, -27.0), P(x, y, -30.2), P(x, y, -33.4)], [1.05, 0.8, 0.0], 6, flat=0.4, up=(0, 1, 0), tip1=True))
    for s in (-1, 1):
        out.append(K.tube('barb%d' % (s > 0), 'socket_main', 'ir', [P(x + s * 0.5, y, -28.4), P(x + s * 1.9, y, -26.8)], [0.35, 0.0], 4, tip1=True))
    # 左腕: 提げた角灯
    sh = P(5.6, 23.6, 0)
    hd = P(7.0, 13.4, -0.6)
    out.append(K.tube('upper_l', 'arm_l', 'oc', [sh + P(-1.4, 0.4, 0), sh, P(6.6, 18.4, 0.3), hd + P(0, 1.0, 0)], [1.9, 1.8, 1.6, 1.4], 7))
    out.append(K.blob('hand_l', 'arm_l', 'sk', hd, [1.2, 1.2, 1.2], 6, 3))
    out.append(K.tube('bail', 'socket_off', 'bs', [hd + P(0, 0.4, 0), hd + P(0, -2.4, 0)], [0.25, 0.25], 4))
    lc = P(7.0, 7.4, -0.6)
    out.append(K.tube('lamp_cap', 'socket_off', 'bs', [lc + P(0, 2.4, 0), lc + P(0, 3.6, 0)], [1.8, 0.5], 6))
    out.append(K.tube('lamp_glass', 'socket_off', 'gl', [lc + P(0, -2.0, 0), lc + P(0, 2.4, 0)], [1.35, 1.35], 6))
    out.append(K.tube('lamp_base', 'socket_off', 'bs', [lc + P(0, -2.9, 0), lc + P(0, -1.9, 0)], [1.8, 1.8], 6))
    for j in range(4):  # 籠の真鍮の桟
        a = math.pi / 4 + j * math.pi / 2
        o = P(math.cos(a) * 1.45, 0, math.sin(a) * 1.45)
        out.append(K.tube('bar%d' % j, 'socket_off', 'bs', [lc + o + P(0, -2.0, 0), lc + o + P(0, 2.4, 0)], [0.25, 0.25], 4))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return body(k) + head(k) + arms(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 樽の胴と外套（ラフ）', 'B': 'B 広いつばの帽子と長い海藻の髭', 'C': 'C 裾の広がる外套'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', -35, 12)]
    W, H = 300, 330
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('ABC'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 4.6, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/drowned_sailor_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='drowned_sailor')
        print('parts', len(F), 'tris', tri_count(F))
