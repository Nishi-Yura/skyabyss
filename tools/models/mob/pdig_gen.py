# -*- coding: utf-8 -*-
"""骨の坑夫 pit_digger のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/pdig_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/pdig_gen.py bb <案> <出力.bbmodel>
モチーフ（pit_digger_final.py）: 鯨骨の坑の道中の敵。担いだ鶴嘴を振り下ろす（swing で arm_r が X に回る）。前は -Z、_l は +X。
背を丸めて頭を前へ突き出した骸の坑夫・縁のある革の坑夫帽と額の蝋燭立て・むき出しのあばら（革の吊り帯が斜めに 1 本）・
背に鯨骨の欠片を詰めた麻袋・腰の革の前掛けと道具袋・巻いた脚絆と大きな長靴・右手で肩に担いだ鯨骨の鶴嘴（頭は後ろの上）・左手は前へ垂れる。
鶴嘴は今は arm_r の骨に付ける（敵の武器を別の模型に分けるのは、敵を全部作り直した後）。
関節: 肩・股・首の根は支点を中心にした玉。
材質: bn 骨 / lt 革 / cl 麻と脚絆 / wd 柄の木 / wb 鯨骨の鶴嘴 / ir 鉄の帯 / wx 蝋燭 / gl 火。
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
SKEL = json.loads((ROOT / 'tools/sources/pit_digger_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 16, 0)
PICK_V = 'D'
STAGE = 0
UX = (1, 0, 0)


# 敵の武器（受け口の骨の形）は体と別のメッシュにする（lordmesh install → install_lowpoly.py --split。LowPolyGeoRenderer の OwnWeaponLayer が描く）
SPLIT = ('socket_main',)


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def ell(y, rx, rz, cz=0.0, n=12, cx=0.0):
    return [P(cx + rx * math.sin(2 * math.pi * i / n), y, cz - rz * math.cos(2 * math.pi * i / n)) for i in range(n)]


def body(k):
    out = []
    out.append(K.blob('pelvis', 'body', 'bn', P(0, 13.8, 0.6), [3.4, 1.8, 2.2], 8, 4))
    # 革の前掛け（腰から膝の上へ垂れる板）と道具袋
    out.append(K.tube('apron', 'body', 'lt', [P(0, 15.0, -1.6), P(0, 12.2, -2.3), P(0, 9.6, -2.6)], [2.2, 2.4, 2.3], 4, flat=0.16, up=UX))
    out.append(K.blob('pouch', 'body', 'lt', P(3.6, 12.6, -0.4), [1.2, 1.6, 1.2], 7, 3))
    out.append(K.loft('belt', 'body', 'lt', [ell(14.2, 3.7, 2.5, 0.5), ell(15.4, 3.6, 2.45, 0.5)]))
    return out


def torso(k):
    v = k['v']
    h = 1.6 if v in ('C', 'D') else 1.0  # 猫背の強さ
    out = []
    out.append(K.tube('spine', 'torso', 'bn', [P(0, 12.9, 1.2), P(0, 14.6, 1.6), P(0, 18.0, 2.4 + 0.3 * h), P(0, 21.4, 1.8 + 0.4 * h), P(0, 23.4, 0.2)], [0.9, 0.9, 0.85, 0.85, 0.8], 6))
    # あばらの籠: 上ほど前へ（頭を前へ突き出す）
    out.append(K.loft('ribs', 'torso', 'bn', [ell(16.4, 2.6, 1.8, 0.6), ell(18.4, 3.6, 2.5, 0.3), ell(20.8, 4.1, 2.8, -0.1 * h), ell(22.8, 3.6, 2.5, -0.5 * h), ell(23.8, 2.4, 1.8, -0.8 * h)]))
    # 革の吊り帯（左肩から右の脇腹へ斜めに）
    out.append(K.tube('strap', 'torso', 'lt', [P(3.0, 23.6, -1.4), P(1.2, 21.0, -3.0), P(-1.6, 18.0, -2.8), P(-3.4, 16.4, -1.4)], 0.5, 4, flat=0.45, up=(0, 0, 1)))
    out.append(K.tube('strap_back', 'torso', 'lt', [P(3.0, 23.6, -1.4), P(3.2, 23.4, 1.8), P(0.4, 20.0, 3.6), P(-3.4, 16.4, 1.2)], 0.45, 4, flat=0.45, up=(0, 0, 1)))
    # 背の麻袋と鯨骨の欠片
    sb = 1.0 if v == 'A' else 1.2
    sc = P(0.4, 20.6, 4.6 + 0.3 * h)
    out.append(K.blob('sack', 'torso', 'cl', sc, [3.4 * sb, 3.8 * sb, 2.3 * sb], 9, 5))
    out.append(K.blob('sack_tie', 'torso', 'lt', sc + P(0, 3.6 * sb, -0.2), [1.4, 0.7, 1.2], 6, 3))
    for j, (dx, dz, L, tilt) in enumerate(((-1.2, -0.2, 3.6, -0.3), (0.6, 0.4, 4.6, 0.15), (1.8, -0.4, 2.8, 0.45))):
        b = sc + P(dx, 3.4 * sb, dz)
        out.append(K.tube('shard%d' % j, 'torso', 'wb', [b, b + P(tilt * L, L, 0.3 * L * (1 if j % 2 else -0.4))], [0.6, 0.0], 5, tip1=True))
    if v == 'D':
        # 麻袋の脇に吊るした坑のランタン（紐・鉄の枠・中の火）
        top = sc + P(3.0 * sb, -0.6, 0.4)
        lc = top + P(0.6, -3.4, 0.2)
        out.append(K.tube('lcord', 'torso', 'lt', [top, lc + P(0, 1.3, 0)], 0.16, 3))
        out.append(K.blob('lcap', 'torso', 'ir', lc + P(0, 1.1, 0), [0.75, 0.35, 0.75], 6, 2))
        out.append(K.blob('lfire', 'torso', 'gl', lc, [0.6, 0.85, 0.6], 6, 3))
        out.append(K.blob('lbase', 'torso', 'ir', lc + P(0, -0.95, 0), [0.75, 0.3, 0.75], 6, 2))
        for j in range(4):
            a = math.pi / 4 + j * math.pi / 2
            o = P(math.cos(a) * 0.62, 0, math.sin(a) * 0.62)
            out.append(K.tube('lbar%d' % j, 'torso', 'ir', [lc + o + P(0, 1.0, 0), lc + o * 1.15, lc + o + P(0, -0.9, 0)], 0.12, 3))
    return out


def head(k):
    v = k['v']
    pv = PIV['head']
    out = []
    out.append(K.tube('neck', 'head', 'bn', [pv + P(0, -0.6, 1.0), pv + P(0, 1.2, -0.8)], [0.75, 0.7], 6))
    sk = pv + P(0, 2.8, -2.0)
    out.append(K.blob('skull', 'head', 'bn', sk, [2.2, 2.3, 2.4], 8, 5))
    if v == 'D':  # 外れかけて垂れた下あご（長く前へ）
        out.append(K.blob('jaw', 'head', 'bn', sk + P(0, -2.3, -1.3), [1.5, 0.8, 1.7], 7, 3))
    else:
        out.append(K.blob('jaw', 'head', 'bn', sk + P(0, -1.7, -0.9), [1.5, 0.8, 1.3], 7, 3))
    # 革の坑夫帽: 縁と山
    out.append(K.loft('brim', 'head', 'lt', [ell(sk[1] + 1.0, 3.5, 3.6, sk[2] - 0.2, 14), ell(sk[1] + 1.5, 3.5, 3.6, sk[2] - 0.2, 14)]))
    out.append(K.blob('crown', 'head', 'lt', sk + P(0, 1.9, 0.1), [2.5, 1.7, 2.6], 9, 4, fn=lambda p, d: P(p[0], max(p[1], sk[1] + 1.2), p[2])))
    # 額の蝋燭立てと火
    nc = 3 if v in ('C', 'D') else 1
    for j in range(nc):
        x = (j - (nc - 1) / 2) * 1.5
        b = sk + P(x, 1.9, -2.6)
        out.append(K.tube('holder%d' % j, 'head', 'ir', [b + P(0, -0.1, 0.4), b + P(0, 0.2, -0.1)], [0.55, 0.55], 5))
        out.append(K.tube('candle%d' % j, 'head', 'wx', [b + P(0, 0.2, -0.1), b + P(0, 1.8, -0.1)], [0.35, 0.32], 5))
        out.append(K.blob('flame%d' % j, 'head', 'gl', b + P(0, 2.4, -0.1), [0.35, 0.6, 0.35], 5, 3))
    return out


def arms(k):
    v = k['v']
    out = []
    # 左腕: 前へ垂れる
    pv = PIV['arm_l']
    out.append(K.blob('shoulder_l', 'arm_l', 'bn', pv, [1.4, 1.4, 1.4], 7, 3))
    el = P(5.2, 18.0, -1.6)
    hd = P(5.0, 13.8, -3.4)
    out.append(K.tube('upper_l', 'arm_l', 'bn', [pv, el], [0.75, 0.62], 6))
    out.append(K.blob('elbow_l', 'arm_l', 'bn', el, [0.75, 0.75, 0.75], 6, 3))
    out.append(K.tube('fore_l', 'arm_l', 'bn', [el, hd], [0.6, 0.55], 6))
    out.append(K.blob('hand_l', 'arm_l', 'bn', hd + P(0, -0.6, -0.2), [0.9, 1.1, 0.8], 6, 3))
    if v == 'D':
        # 左手は鯨の肩甲骨を手に縫い付けた鋤（掘るための人でない手）: 広い三角の骨の板と縁の鋲
        b0 = hd + P(0, -0.8, -0.3)
        out.append(K.tube('spade', 'arm_l', 'wb', [b0 + P(0, 0.6, 0.2), b0 + P(0.1, -1.8, -0.8), b0 + P(0.2, -4.6, -2.0)], [1.2, 2.2, 0.0], 4, flat=0.22, up=UX, tip1=True))
        out.append(K.tube('spade_bind', 'arm_l', 'lt', [b0 + P(0, 0.9, 0.3), b0 + P(0, -0.3, -0.1)], [1.05, 1.05], 6))
    else:
        for j, dz in enumerate((-0.4, 0.0, 0.4)):
            out.append(K.tube('finger%d_l' % j, 'arm_l', 'bn', [hd + P(0, -1.2, dz - 0.2), hd + P(-0.1, -2.6, dz - 0.6)], [0.22, 0.0], 4, tip1=True))
    # 右腕: 肩に担いだ鶴嘴を握る
    pv = PIV['arm_r']
    out.append(K.blob('shoulder_r', 'arm_r', 'bn', pv, [1.4, 1.4, 1.4], 7, 3))
    el = P(-5.6, 18.8, -2.6)
    hd = P(-4.8, 21.6, -4.8)
    out.append(K.tube('upper_r', 'arm_r', 'bn', [pv, el], [0.75, 0.62], 6))
    out.append(K.blob('elbow_r', 'arm_r', 'bn', el, [0.75, 0.75, 0.75], 6, 3))
    out.append(K.tube('fore_r', 'arm_r', 'bn', [el, hd], [0.6, 0.55], 6))
    out.append(K.blob('hand_r', 'arm_r', 'bn', hd, [1.0, 1.0, 1.0], 6, 3))
    # 鶴嘴: 手から肩の上を通って後ろの上へ伸びる柄と、柄の先の鯨骨の頭（三日月）
    hs = 1.0 if v == 'A' else 1.2
    h0 = hd + P(0, -1.2, -1.2)
    h1 = P(-4.6, 29.6, 5.6)
    out.append(K.tube('haft', 'socket_main', 'wd', [h0, hd, P(-4.7, 25.6, 0.6), h1], [0.5, 0.5, 0.48, 0.46], 6))
    ax = (h1 - hd) / np.linalg.norm(h1 - hd)
    perp = np.cross(ax, UX)
    perp /= np.linalg.norm(perp)
    if perp[1] < 0:
        perp = -perp
    # 頭: 柄の先から前と後ろへ反った角（前は長く鋭い、後ろは短い）
    fw = [h1 + perp * 0.2, h1 + perp * 3.0 * hs - ax * 1.4 * hs, h1 + perp * 5.6 * hs - ax * 4.2 * hs]
    bw = [h1 - perp * 0.2, h1 - perp * 2.4 * hs - ax * 0.8 * hs, h1 - perp * 3.8 * hs - ax * 2.6 * hs]
    out.append(K.tube('pick_f', 'socket_main', 'wb', fw, [1.0 * hs, 0.8 * hs, 0.0], 6, tip1=True))
    out.append(K.tube('pick_b', 'socket_main', 'wb', bw, [1.0 * hs, 0.75 * hs, 0.0], 6, tip1=True))
    out.append(K.blob('pick_core', 'socket_main', 'wb', h1, [1.2 * hs, 1.2 * hs, 1.2 * hs], 7, 4))
    out.append(K.loft('pick_band', 'socket_main', 'ir', [[h1 + ax * dy + (perp * math.cos(t) + np.cross(ax, perp) * math.sin(t)) * 1.35 * hs for t in np.linspace(0, 2 * math.pi, 9)[:-1]] for dy in (-0.5, 0.5)]))
    return out


def legs(k):
    out = []
    for bone in ('leg_l', 'leg_r'):
        pv = PIV[bone]
        s = 1 if pv[0] > 0 else -1
        sd = bone[-1]
        kn = P(s * 3.2, 7.8, -0.6)
        out.append(K.blob('hip_' + sd, bone, 'bn', pv + P(-s * 0.4, 0.2, 0.2), [1.4, 1.4, 1.4], 7, 3))
        out.append(K.tube('thigh_' + sd, bone, 'bn', [pv, kn], [0.8, 0.7], 6))
        out.append(K.blob('knee_' + sd, bone, 'bn', kn, [0.85, 0.85, 0.85], 6, 3))
        # 巻いた脚絆と大きな長靴
        out.append(K.tube('puttee_' + sd, bone, 'cl', [kn + P(0, -0.4, 0), P(s * 3.2, 3.6, -0.2)], [1.05, 1.2], 7))
        out.append(K.tube('bootleg_' + sd, bone, 'lt', [P(s * 3.2, 4.2, -0.2), P(s * 3.2, 1.4, -0.4)], [1.45, 1.6], 8))
        out.append(K.blob('boot_' + sd, bone, 'lt', P(s * 3.2, 1.1, -1.2), [1.7, 1.2, 2.8], 8, 4, fn=lambda p, d: P(p[0], max(p[1], 0.0), p[2])))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return body(k) + torso(k) + head(k) + arms(k) + legs(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'D': 'D C に鯨の肩甲骨の鋤の左手・垂れた下あご・麻袋に吊るしたランタン', 'A': 'A 骸の坑夫（ラフ）', 'B': 'B 大きな麻袋と鶴嘴', 'C': 'C B に強い猫背と蝋燭 3 本'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', -35, 15)]
    W, H = 300, 300
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('CD'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 8.0, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/pit_digger_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='pit_digger')
        print('parts', len(F), 'tris', tri_count(F))
