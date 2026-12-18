# -*- coding: utf-8 -*-
"""珊瑚憑き coral_thrall のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/cthr_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/cthr_gen.py bb <案> <出力.bbmodel>
モチーフ（coral_thrall_final.py）: 岩鯨の背の神殿の道中の敵。珊瑚に呑まれた溺れ人で、満ち潮のあいだは白い石の像になる。銛の突き。
細く前へかがんだ溺れ人・前へ突き出た細い頭骨と細い下あご・頭から左へ大きく枝分かれする鹿角のような珊瑚の冠（右は扇の珊瑚の板）・
左肩に盛り上がる珊瑚の瘤・だらりと長い左腕と鉤の指・右手は銛を握る拳。像のときだけ骨 statue_coral の珊瑚と藤壺が見える。
座標は回す前の geo の空間（root が Y 180° なので、ここでは前が +Z。arm_r は -X）。forearm_r は休みの姿で X 70°、socket_main は -150° 回るので、
前腕は肘から真下へ垂らし、銛は socket_main の中で縦（y -0.5〜37.5、x -3.75・z 2.5）に書く（箱の模型と同じ置き方）。
銛は敵の武器を分けるまで socket_main の骨に入れる。光る所は眼窩の奥の 1 画素ずつだけ。
材質: sk 水死の灰青の肌 / cl 暗い青緑の腰布と巻き布 / co 紅と橙の珊瑚 / fn 紫の扇 / dk 眼窩と口 / wt 歯 / sp 銛の柄（白い骨）/ bc 藤壺。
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
SKEL = json.loads((ROOT / 'tools/sources/coral_thrall_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 20, 1)
PICK_V = 'B'
STAGE = 0


# 敵の武器（受け口の骨の形）は体と別のメッシュにする（lordmesh install → install_lowpoly.py --split。LowPolyGeoRenderer の OwnWeaponLayer が描く）
SPLIT = ('socket_main',)


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


def body(k):
    v = k['v']
    hunch = 1.0 if v == 'A' else 2.4
    out = []
    out.append(K.blob('pelvis', 'body', 'sk', P(0, 14.4, 0.2), [2.6, 1.8, 1.9], 7, 4))
    out.append(K.tube('waist', 'body', 'sk', [P(0, 14.8, 0.1), P(0, 17.6, 0.4 * hunch), P(0, 19.6, 0.9 * hunch)], [1.6, 1.4, 1.8], 6, flat=0.75, up=(1, 0, 0)))
    out.append(K.blob('chest', 'body', 'sk', P(0, 21.6, 1.0 * hunch), [3.0, 3.0, 2.1], 8, 4))
    out.append(K.tube('neck', 'body', 'sk', [P(0, 23.4, 1.3 * hunch), P(0, 26.6, 1.2)], [1.0, 0.95], 5))
    # 腰布（前と後ろの裂けた垂れ）
    for side, z in (('f', 1.45), ('b', -1.35)):
        out.append(K.tube('cloth_' + side, 'body', 'cl', [P(0, 15.2, z), P(0, 12.4, z * 1.02), P(0.3, 9.6, z * 0.95)], [2.3, 1.9, 1.2], 4, flat=0.22, up=(0, 0, 1), phase=math.pi / 4))
    out.append(K.tube('belt', 'body', 'cl', [P(0, 14.6, 0.2), P(0, 15.6, 0.2)], [2.75, 2.75], 8, flat=0.75, up=(1, 0, 0)))
    # 左肩の珊瑚の瘤（いつも見える）
    sc = P(4.0, 25.2, 0.2)
    out.append(K.blob('shoulder_coral', 'body', 'co', sc, [1.9, 1.5, 1.8], 6, 4))
    for i, (d, ln) in enumerate(((P(0.4, 1, -0.3), 2.6), (P(0.9, 0.7, 0.4), 2.0), (P(-0.2, 1, 0.5), 1.8))):
        d = d / np.linalg.norm(d)
        out.append(K.tube('sc_branch%d' % i, 'body', 'co', [sc + d * 0.8, sc + d * (0.8 + ln)], [0.5, 0.0], 4, tip1=True))
    if v == 'C':  # 背から生える珊瑚の棘の列
        for i, y in enumerate((17.0, 19.2, 21.4, 23.4)):
            b = P(0, y, -1.2 + 0.2 * i)
            out.append(K.tube('dorsal%d' % i, 'body', 'co', [b, b + P(0.3 * (i % 2 * 2 - 1), 1.4, -2.6)], [0.6, 0.0], 4, tip1=True))
    return out


def head(k):
    v = k['v']
    hunch = 1.0 if v == 'A' else 2.4
    out = []
    c = P(0, 28.2, 2.0 + 1.4 * hunch)
    out.append(K.blob('skull', 'head', 'sk', c, [2.5, 2.6, 3.0], 8, 4))
    out.append(K.tube('neckh', 'head', 'sk', [P(0, 26.0, 0.8), P(0, 26.8, 1.6), c + P(0, -0.6, -1.8)], [0.95, 0.95, 1.1], 6))
    out.append(K.tube('snout', 'head', 'sk', [c + P(0, -0.6, 1.8), c + P(0, -1.0, 3.6)], [1.5, 1.0], 6, flat=0.8, up=(1, 0, 0)))
    out.append(K.tube('jaw', 'head', 'sk', [c + P(0, -2.0, -0.6), c + P(0, -2.6, 1.8), c + P(0, -2.4, 3.6)], [1.4, 1.0, 0.6], 5, flat=0.6, up=(1, 0, 0)))
    out.append(K.tube('mouth', 'head', 'dk', [c + P(-1.0, -1.7, 2.0), c + P(0, -1.9, 3.4), c + P(1.0, -1.7, 2.0)], [0.35, 0.4, 0.35], 4))
    for j, x in enumerate((-0.7, 0.0, 0.7)):
        out.append(K.tube('tooth%d' % j, 'head', 'wt', [c + P(x, -1.5, 3.0 - abs(x) * 0.6), c + P(x, -2.2, 3.1 - abs(x) * 0.6)], [0.18, 0.0], 3, tip1=True))
    for s in (-1, 1):
        out.append(K.blob('sock%d' % (s > 0), 'head', 'dk', c + P(s * 1.1, 0.3, 2.6), [0.65, 0.55, 0.45], 5, 3))
    # 珊瑚の冠: 左（-X）へ枝分かれする鹿角、右（+X）は扇の板
    big = 1.0 if v != 'B' else 1.3
    r0 = c + P(-1.2, 2.0, -0.4)
    main = [r0, r0 + P(-1.6, 2.6, 0.2) * big, r0 + P(-3.0, 5.4, 0.0) * big, r0 + P(-3.6, 8.6, -0.4) * big]
    out.append(K.tube('antler', 'head', 'co', main, [0.75, 0.6, 0.45, 0.0], 5, tip1=True))
    for i, (a, d, ln) in enumerate(((1, P(-1.0, 0.6, 0.5), 2.6), (2, P(0.6, 1.0, 0.3), 2.4), (2, P(-1.0, 0.3, -0.6), 2.2), (1, P(0.5, 1.0, -0.6), 1.8))):
        d = d / np.linalg.norm(d)
        b = main[a]
        out.append(K.tube('antler_b%d' % i, 'head', 'co', [b, b + d * ln * big], [0.4, 0.0], 4, tip1=True))
    fc = c + P(1.5, 3.2, -0.4)
    out.append(K.tube('fan', 'head', 'fn', [c + P(1.0, 1.4, -0.3), fc + P(0.6, 1.6 * big, 0), fc + P(1.2, 4.0 * big, -0.2)], [1.4, 2.8 * big, 1.8 * big], 6, flat=0.14, up=(1, 0, 0.25)))
    return out


def arms(k):
    out = []
    # 右腕と銛を握る拳（前腕は肘から真下へ。休みの回転で前へ出る）
    out.append(K.tube('upper_r', 'arm_r', 'sk', [P(-3.0, 24.2, 0.2), P(-4.2, 22.0, 0.3), P(-4.1, 16.2, 0.5)], [1.2, 0.95, 0.8], 6))
    out.append(K.tube('wrap_r', 'arm_r', 'cl', [P(-4.15, 19.4, 0.4), P(-4.15, 17.4, 0.45)], [1.05, 1.0], 6))
    out.append(K.tube('fore_r', 'forearm_r', 'sk', [P(-3.75, 16.6, 0.5), P(-3.8, 14.0, 1.0), P(-3.8, 12.8, 1.6)], [0.8, 0.7, 0.65], 6))
    out.append(K.blob('fist_r', 'forearm_r', 'sk', P(-3.85, 11.4, 2.4), [1.9, 2.2, 1.9], 6, 3))
    # 左腕: だらりと長く、鉤の指
    out.append(K.tube('upper_l', 'arm_l', 'sk', [P(3.0, 24.2, 0.2), P(4.4, 22.0, 0.1), P(4.4, 16.2, 0.0)], [1.2, 0.95, 0.8], 6))
    out.append(K.tube('fore_l', 'forearm_l', 'sk', [P(3.75, 16.6, 0.0), P(4.3, 10.4, 0.2), P(4.6, 5.0, 0.3)], [0.8, 0.7, 0.6], 6))
    out.append(K.blob('hand_l', 'forearm_l', 'sk', P(4.6, 4.2, 0.4), [0.9, 1.1, 0.8], 5, 3))
    for j, dz in enumerate((-0.5, 0.2, 0.9)):
        b = P(4.6, 3.4, 0.2 + dz)
        out.append(K.tube('hook%d' % j, 'forearm_l', 'sk', [b, b + P(0.1, -1.6, 0.4), b + P(0.0, -2.4, 1.3)], [0.3, 0.24, 0.0], 4, tip1=True))
    return out


def legs(k):
    out = []
    for bone, s in (('leg_r', -1), ('leg_l', 1)):
        sd = 'r' if s < 0 else 'l'
        hip = P(s * 1.9, 13.8, 0.2)
        kn = P(s * 2.1, 7.4, 1.0)
        an = P(s * 2.0, 1.4, 0.0)
        out.append(K.tube('thigh_' + sd, bone, 'sk', [hip, kn], [1.05, 0.8], 6))
        out.append(K.tube('shin_' + sd, bone, 'sk', [kn, an], [0.8, 0.6], 6))
        out.append(K.tube('legwrap_' + sd, bone, 'cl', [kn + P(0, -1.4, -0.15), kn + P(0, -4.2, -0.6)], [0.85, 0.75], 6))
        out.append(K.tube('foot_' + sd, bone, 'sk', [an + P(0, 0.2, -0.9), an + P(0, -0.6, 1.2), an + P(0, -0.9, 2.6)], [0.7, 0.75, 0.5], 5, flat=0.55, up=(1, 0, 0)))
    return out


def spear(k):
    """銛（socket_main の中で縦。握りは y 11.5）"""
    out = []
    x, z = -3.75, 2.5
    out.append(K.tube('shaft', 'socket_main', 'sp', [P(x, 0.4, z), P(x, 29.4, z)], [0.62, 0.55], 6))
    out.append(K.tube('grip', 'socket_main', 'cl', [P(x, 10.3, z), P(x, 12.5, z)], [0.72, 0.72], 6))
    out.append(K.blob('butt', 'socket_main', 'co', P(x, 0.4, z), [1.0, 1.0, 1.0], 5, 3))
    for i, y in enumerate((5.9, 16.0, 23.0)):
        out.append(K.tube('band%d' % i, 'socket_main', 'cl', [P(x, y - 0.5, z), P(x, y + 0.5, z)], [0.9, 0.9], 6))
    out.append(K.blob('collar', 'socket_main', 'co', P(x, 29.2, z), [1.4, 1.3, 1.2], 6, 3))
    out.append(K.tube('tine_c', 'socket_main', 'co', [P(x, 29.8, z), P(x, 34.6, z), P(x, 38.0, z)], [0.65, 0.5, 0.0], 5, tip1=True))
    for s in (-1, 1):
        b = P(x, 29.8, z)
        out.append(K.tube('tine_%d' % (s > 0), 'socket_main', 'co', [b, b + P(s * 1.6, 3.4, 0), b + P(s * 2.0, 6.0, 0)], [0.5, 0.4, 0.0], 4, tip1=True))
        out.append(K.tube('barb_%d' % (s > 0), 'socket_main', 'co', [b + P(s * 1.6, 3.4, 0), b + P(s * 2.4, 2.6, 0)], [0.3, 0.0], 3, tip1=True))
    # 柄の珊瑚の小枝（2 本）
    for i, (y, s) in enumerate(((8.9, 1), (18.9, -1))):
        b = P(x, y, z)
        out.append(K.tube('twig%d' % i, 'socket_main', 'co', [b, b + P(s * 1.9, 1.3, 0)], [0.4, 0.0], 4, tip1=True))
    return out


def statue(k):
    """像のときだけの珊瑚と藤壺（骨 statue_coral）"""
    out = []
    c = P(-0.2, 20.4, -2.4)
    out.append(K.blob('st_back', 'statue_coral', 'co', c, [2.8, 2.4, 1.3], 7, 4))
    for i, (d, ln) in enumerate(((P(-0.4, 1, -0.5), 5.0), (P(0.6, 1, -0.6), 3.6), (P(0, 0.6, -1), 2.6))):
        d = d / np.linalg.norm(d)
        out.append(K.tube('st_br%d' % i, 'statue_coral', 'co', [c + d * 0.8, c + d * (0.8 + ln * 0.5) + P(0.3 * i, 0, 0), c + d * (0.8 + ln)], [0.55, 0.4, 0.0], 4, tip1=True))
    out.append(K.blob('st_arm', 'statue_coral', 'co', P(-5.0, 25.0, -0.1), [1.7, 1.2, 1.7], 6, 3))
    for i, p in enumerate((P(1.5, 18.0, 2.4), P(-1.2, 22.4, 2.8), P(2.2, 22.0, 1.9), P(-3.2, 13.2, -0.4), P(0.8, 12.4, 1.6))):
        out.append(K.tube('bc%d' % i, 'statue_coral', 'bc', [p, p + P(0, 0, 0.55)], [0.6, 0.35], 5))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return body(k) + head(k) + arms(k) + legs(k) + spear(k) + statue(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A まっすぐ立つ溺れ人（ラフ）', 'B': 'B 深くかがみ、大きな鹿角の珊瑚', 'C': 'C かがみ・背から珊瑚の棘の列'}


def _posed(F):
    """確かめ用: 休みの回転（root Y 180・forearm_r X 70・socket_main -150）を掛け、像の珊瑚は外す"""
    sk = {b['name']: b for b in skeleton()}
    out = []
    for p in F:
        if p.bone == 'statue_coral':
            continue
        q = p.copy()
        chain = []
        b = p.bone
        while b:
            chain.append(b)
            b = sk[b].get('parent')
        V = q.V.copy()
        for b in chain:  # 子から親へ
            r = sk[b].get('rotation')
            if r:
                piv = np.array(sk[b]['pivot'], float)
                V = (V - piv) @ K.rot_m(-r[0], -r[1], r[2]).T + piv
        q.V = V
        out.append(q)
    return out


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', -35, 12)]
    W, H = 260, 340
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('ABC'):
        F = _posed(build(v))
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 6.4, (0, 22, 0), flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/coral_thrall_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='coral_thrall')
        print('parts', len(F), 'tris', tri_count(F))
