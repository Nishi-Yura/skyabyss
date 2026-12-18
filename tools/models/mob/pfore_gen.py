# -*- coding: utf-8 -*-
"""坑頭 pit_foreman のメッシュの出発点（12/04 夜、docs/STYLE.md。道具は lordmesh.py）。

  python -I tools/models/mob/pfore_gen.py sil [<出力.png>]        # シルエット 3 案（頭と背の作りが違う 3 つ）
  python -I tools/models/mob/pfore_gen.py bb <案> <出力.bbmodel>
モチーフ（PitForeman.java）: 鯨骨の坑の中ボス。骨の槌（鯨の背骨の椎骨）を振り下ろし、背の骨塊を投げる。
人の形にしない: 前へ大きく屈んだ土竜（もぐら）の掘り手。頭は肩の瘤の前へ低く突き出し、目はない。左手は掘る大きな爪の手。
砦の将（鯨の頭骨の兜の獣）と違えるため、頭骨は使わず椎骨と星形の鼻の触手で作る。骨の名前と支点は今の geo と同じ（前 = -Z、右 = -X）。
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
SKEL = json.loads((ROOT / 'tools/sources/pit_foreman_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 22, 0)
PICK_V = 'B'


# 敵の武器（受け口の骨の形）は体と別のメッシュにする（lordmesh install → install_lowpoly.py --split。LowPolyGeoRenderer の OwnWeaponLayer が描く）
SPLIT = ('socket_main',)


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def ring(c, rx, rz, n=12, wob=0.0, seed=0):
    rng = np.random.RandomState(seed)
    out = []
    for i in range(n):
        a = 2 * math.pi * i / n
        w = 1.0 + wob * (rng.rand() - 0.5) * 2
        out.append(c + P(math.sin(a) * rx * w, 0, -math.cos(a) * rz * w))
    return out


def vertebra(name, bone, c, axis, R, mat='bn', spokes=True):
    """鯨の椎骨: 太い円盤（椎体）と、上へ伸びる棘突起・左右の横突起。axis は椎体の向き。"""
    a = K._unit(axis)
    out = [K.tube(name, bone, mat, [c - a * R * 0.42, c - a * R * 0.3, c + a * R * 0.3, c + a * R * 0.42], [R * 0.82, R, R, R * 0.82], 10)]
    if spokes:
        up = K._unit(np.cross(a, np.cross(P(0, 1, 0), a))) if abs(a[1]) < 0.9 else P(0, 0, 1)
        side = K._unit(np.cross(a, up))
        out.append(K.tube(name + '_sp', bone, mat, [c + up * R * 0.6, c + up * R * 1.9, c + up * R * 2.4 - a * R * 0.5], [R * 0.32, R * 0.22, 0.0], 5, flat=0.5, up=tuple(a), tip1=True))
        for s in (-1, 1):
            out.append(K.tube(name + '_tp%d' % (s > 0), bone, mat, [c + side * s * R * 0.6, c + side * s * R * 1.7 + up * R * 0.2], [R * 0.28, 0.0], 5, flat=0.5, up=tuple(a), tip1=True))
    return out


# ---- 胴 ------------------------------------------------------------------
def torso(k):
    v = k['v']
    out = []
    b = PIV['body']
    # 腰（body）: 低く太い骨盤の塊
    out.append(K.blob('hips', 'body', 'hd', b + P(0, 0.6, 1.4), [9.0, 6.6, 7.6], 10, 5))
    out.append(K.blob('skirt', 'body', 'hd', b + P(0, -5.6, 0.6), [12.4, 9.6, 10.6], 10, 5))  # fur skirt hides the thighs (no human legs)
    # 胴: 腰から前上へ屈む土竜の背。肩の瘤が一番高い
    # 胴は前へ 50° 倒れた樽（土竜の背）。肩の瘤が一番高く、前の端から頭が突き出る
    out.append(K.tube('trunk', 'torso', 'hd', [P(0, 19.0, 4.0), P(0, 25.0, 2.4), P(0, 31.0, -1.6), P(0, 35.4, -6.4), P(0, 36.4, -11.0), P(0, 35.0, -14.0)],
                      [8.4, 10.6, 11.8, 11.0, 8.8, 6.0], 12, flat=0.9, up=(1, 0, 0)))
    out.append(K.blob('hump', 'torso', 'hd', P(0, 38.4, 0.4), [10.6, 5.6, 9.0], 10, 5))
    out.append(K.blob('belly', 'torso', 'le', P(0, 26.0, -6.4), [7.6, 6.6, 3.6], 8, 4, rot=K.rot_m(-40, 0, 0)))  # 腹の古い革の当て
    pts = [P(math.sin(a) * 9.6, 22.4 + 0.6 * math.sin(a * 2), -math.cos(a) * 8.4 + 1.0) for a in np.linspace(0, 2 * math.pi, 13)]
    out.append(K.tube('rope', 'torso', 'rp', pts, 0.8, 5))
    # 背の荷: 案ごとに違う
    if v == 'A':  # 背骨の棚: 鯨の椎骨 3 つを縦に背負い、骨塊を綱で吊る
        for i, (y, z, R) in enumerate(((44.0, 6.0, 3.6), (40.0, 8.6, 3.2), (35.6, 10.4, 2.8))):
            out += vertebra('pack%d' % i, 'torso', P(0, y, z), P(0, 0.4, 1.0), R)
    elif v == 'B':  # 骨塊の籠: 背に骨の籠、中に投げる骨塊、上に坑の灯り
        cg = P(0, 39.0, 9.0)
        for i in range(6):
            a = -1.2 + i * 0.48
            out.append(K.tube('cage%d' % i, 'torso', 'bn', [cg + P(math.sin(a) * 6.8, -5.0, -2.0), cg + P(math.sin(a) * 8.0, 2.0, math.cos(a) * 3.0), cg + P(math.sin(a) * 5.0, 8.0, 1.6)], [0.8, 0.8, 0.5], 5))
        for i, (o, r) in enumerate((((-2.6, 1.0, 1.4), 3.2), ((2.8, 2.6, 0.4), 2.8), ((0.2, 5.6, 1.8), 2.6), ((-1.4, -2.6, 0.0), 2.4))):
            out.append(K.blob('lump%d' % i, 'torso', 'bn', cg + P(*o), [r, r * 0.9, r], 6, 3, rot=K.rot_m(i * 30, i * 50, 0)))
        out.append(K.tube('lpole', 'torso', 'ir', [cg + P(5.6, 2.0, 0.0), cg + P(7.4, 13.0, -2.0), cg + P(5.0, 16.0, -5.0)], [0.6, 0.5, 0.4], 5))
        out.append(K.blob('lamp', 'torso', 'gl', cg + P(5.0, 13.4, -5.2), [2.2, 2.8, 2.2], 6, 3))
        out.append(K.tube('lampcage', 'torso', 'ir', [cg + P(5.0, 16.0, -5.2), cg + P(5.0, 17.0, -5.2)], [2.6, 1.4], 6))
    else:  # C 肋の枠: 背から前へ鯨の肋が 4 本反り、先に骨塊を刺す
        for i, z in enumerate((-2.0, 2.0, 6.0, 10.0)):
            for s in (-1, 1):
                q = P(s * 3.0, 38.0 - i * 1.4, z)
                out.append(K.tube('rib%d%d' % (i, s > 0), 'torso', 'bn', [q, q + P(s * 6.0, 7.0, 1.0), q + P(s * 10.0, 4.0, -2.0)], [1.1, 0.9, 0.0], 5, tip1=True))
    return out


# ---- 頭 ------------------------------------------------------------------
def head(k):
    v = k['v']
    out = []
    h = PIV['head']
    c = h + P(0, -4.0, -15.0)  # 肩の瘤の前へ低く突き出す
    out.append(K.tube('neckh', 'head', 'hd', [h + P(0, -1.6, 0.6), h + P(0, -2.6, -6.0), c + P(0, 0.2, 2.4)], [6.4, 6.0, 5.0], 9))
    if v == 'A':  # 椎骨の兜: 前を向く椎体の円盤が顔の代わり。中央の髄の孔が暗く、奥に二つの熾
        out += vertebra('helm', 'head', c + P(0, 0.6, -1.6), P(0, -0.15, -1.0), 4.4)
        out.append(K.blob('hole', 'head', 'sk', c + P(0, 0.4, -3.6), [1.6, 1.8, 0.8], 6, 3))
    elif v == 'B':  # 星の鼻: 目のない円錐の鼻先に肉色の触手の輪（22 本）、上に椎骨の兜を被る
        out.append(K.tube('snout', 'head', 'hd', [c + P(0, 0.6, 1.0), c + P(0, -0.2, -3.0), c + P(0, -1.0, -6.4)], [4.8, 4.0, 3.2], 9))
        tip = c + P(0, -1.0, -6.8)
        for i in range(11):
            a = 2 * math.pi * i / 11
            o = P(math.sin(a), math.cos(a), 0)
            ln = 4.0 if i % 2 == 0 else 3.0
            out.append(K.tube('star%d' % i, 'head', 'fl', [tip + o * 2.0, tip + o * (2.0 + ln * 0.6) + P(0, 0, -1.3), tip + o * (2.2 + ln) + P(0, 0, -0.6)], [0.8, 0.65, 0.0], 4, tip1=True))
        out.append(K.blob('starc', 'head', 'gl', tip + P(0, 0, -0.3), [1.7, 1.7, 0.7], 6, 3))
        out += vertebra('helm', 'head', c + P(0, 4.6, 0.6), P(0, 0.2, -1.0), 4.8)
        for s in (-1, 1):  # 兜の下から出る掘り手の剛毛
            out.append(K.tube('whisk%d' % (s > 0), 'head', 'le', [c + P(s * 3.6, -1.0, -1.0), c + P(s * 6.4, -2.6, -2.0)], [0.4, 0.0], 4, tip1=True))
    else:  # C 坑の灯の頭: 頭の代わりに鉄の籠の灯（中で骨が燃える）、籠の上に骨の角
        out.append(K.blob('cage', 'head', 'ir', c, [4.0, 4.6, 4.0], 6, 3))
        out.append(K.blob('fire', 'head', 'gl', c, [2.6, 3.0, 2.6], 6, 3))
        for s in (-1, 1):
            out.append(K.tube('horn%d' % (s > 0), 'head', 'bn', [c + P(s * 2.6, 3.2, 0.6), c + P(s * 6.0, 6.0, 2.4), c + P(s * 6.6, 9.4, 4.0)], [1.2, 0.9, 0.0], 5, tip1=True))
    return out


# ---- 腕と脚 --------------------------------------------------------------
def limbs(k):
    out = []
    for nm, s in (('arm_l', 1), ('arm_r', -1)):
        a = PIV[nm]
        out.append(K.blob(nm + '_sh', nm, 'hd', a + P(-s * 1.4, 0.4, 0.4), [6.4, 6.0, 6.0], 10, 5))  # 肩の筋（支点のまわり、回しても胴に埋まる）
        el = a + P(s * 6.4, -7.6, -3.0)  # 土竜の前脚: 肘が横へ張り出す（人の腕のように垂らさない）
        wr = el + P(s * 1.4, -9.0, -3.6)
        out.append(K.tube(nm + '_u', nm, 'hd', [a + P(-s * 0.6, 2.0, 0.4), a, el], [5.4, 5.0, 4.0], 9, flat=0.9))
        out.append(K.tube(nm + '_f', nm, 'hd', [el + P(0, 1.2, 0.4), el, wr], [4.0, 3.8, 3.4], 9, flat=0.85))
        out.append(K.tube(nm + '_bd', nm, 'rp', [el + P(0, -2.4, -0.4) + P(0, 0, 0), el + P(0, -3.6, -0.8)], [4.2, 4.2], 8))
        if s > 0:  # 左手: 掘る大きな爪の手（土竜の手のひら、外を向く 5 本の鉤爪）
            out.append(K.blob(nm + '_palm', nm, 'fl', wr + P(s * 1.6, -2.6, -0.8), [7.4, 3.0, 6.0], 8, 4, rot=K.rot_m(0, 0, s * 58)))  # 外を向く鋤の手のひら
            for i in range(5):
                q = wr + P(s * 3.0 + (i - 2) * 1.0, -4.6 - (i - 2) * s * 1.6, -2.8 + abs(i - 2) * 0.6)
                out.append(K.tube('%s_claw%d' % (nm, i), nm, 'cl', [q + P(-s * 0.6, 1.2, 0.8), q + P(s * 2.6, -3.0, -2.4), q + P(s * 3.4, -6.4, -1.0)], [1.4, 1.1, 0.0], 5, tip1=True))
        else:  # 右手: 骨の槌を握る。柄は鯨の肋、頭は大きな椎骨 2 つ
            out.append(K.blob(nm + '_fist', nm, 'fl', wr + P(0, -1.6, 0), [5.0, 4.0, 4.6], 8, 4))
            for i in range(4):  # 槌の柄に巻きつく鉤爪
                q = wr + P((i - 1.5) * 1.4, -1.0, -3.6)
                out.append(K.tube('%s_claw%d' % (nm, i), nm, 'cl', [q + P(0, 1.0, 1.0), q + P(0, -1.0, -1.4), q + P(0, -3.4, -0.4)], [1.1, 0.9, 0.0], 5, tip1=True))
            g = wr + P(0, -1.6, 0)
            shaft = [g + P(0, 4.0, 3.6), g, g + P(0, -11.0, -10.0), g + P(0, -16.0, -14.6)]
            out.append(K.tube('haft', 'socket_main', 'bn', shaft, [1.2, 1.2, 1.1, 1.0], 6))
            hd = shaft[-1]
            ax = K._unit(P(1.0, 0, 0))
            out += vertebra('hamA', 'socket_main', hd + ax * 3.8, ax, 6.4, spokes=True)
            out += vertebra('hamB', 'socket_main', hd - ax * 3.8, -ax, 5.8, spokes=False)
            out.append(K.tube('hamrope', 'socket_main', 'rp', [hd + P(0, 0, 1.6), hd + P(0, 0, -1.6)], [3.6, 3.6], 8))
    for nm, s in (('leg_l', 1), ('leg_r', -1)):
        l = PIV[nm]
        kn = l + P(s * 1.6, -9.6, -3.4)
        ft = P(l[0] + s * 2.6, 2.0, l[2] - 1.4)
        out.append(K.blob(nm + '_th', nm, 'hd', l + P(s * 0.6, -1.4, 0.4), [5.6, 6.4, 6.0], 10, 5))
        out.append(K.tube(nm + '_u', nm, 'hd', [l + P(0, 1.6, 0.4), l, kn], [5.4, 5.2, 4.2], 9))
        out.append(K.tube(nm + '_l', nm, 'hd', [kn + P(0, 1.0, 0.6), kn, ft + P(0, 1.4, 1.4)], [4.2, 4.0, 3.4], 9))
        out.append(K.blob(nm + '_ft', nm, 'fl', ft + P(0, -0.4, -1.4), [4.0, 2.0, 5.0], 8, 4))
        for i in range(3):
            q = ft + P((i - 1) * 1.8, -0.6, -5.4)
            out.append(K.tube('%s_toe%d' % (nm, i), nm, 'cl', [q + P(0, 0.6, 1.6), q + P((i - 1) * 0.4, -1.2, -1.6)], [0.8, 0.0], 5, tip1=True))
    return out


def build(v=None):
    v = v or PICK_V
    k = dict(v=v)
    return torso(k) + head(k) + limbs(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 椎骨の兜の顔（髄の孔）と背の椎骨の棚',
         'B': 'B 星の鼻の土竜（触手の輪）と背の骨塊の籠と坑の灯',
         'C': 'C 頭の代わりに坑の灯の籠と背の肋の枠'}


def sil_sheet(out):
    views = [('前', 0, 0), ('横', 90, 0), ('後ろ斜め', 150, 20)]
    W, H = 380, 320
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    res = []
    for r, v in enumerate('ABC'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            im = K.render(F, yaw, pit, (W, H), 5.0, VIEW_C, flat=(200, 190, 180))
            pl = K.render([], yaw, pit, (W, H), 5.0, VIEW_C, bg=(0, 0, 0, 0), extra=[(p, (90, 130, 200)) for p in K.player_box(-20, -8)])
            im.alpha_composite(pl)
            sheet.paste(im, (i * W, y + 30))
        res.append((v, tri_count(F)))
    sheet.save(out)
    print(out, res)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/pit_foreman_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='pit_foreman_' + sys.argv[2])
        print('parts', len(F), 'tris', tri_count(F))
