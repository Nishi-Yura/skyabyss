# -*- coding: utf-8 -*-
"""鏡背負い mirror_bearer のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/mbrr_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/mbrr_gen.py bb <案> <出力.bbmodel>
モチーフ（mirror_bearer_final.py）: 満月の野の敵。背に丸い鏡を負う月の亀。満ちでは鏡で光を集めて線で放ち、引きでは殻にこもる。前は -Z、左は -X。
低く平たい玄武岩の甲羅（六角の甲板を銀の線で描く・縁は張り出して頭と脚を隠せる）・甲羅の上の銀の台から前上へ 34° 傾いた丸い鏡・
鏡の前に細い腕 2 本で支えた星の結晶・頭に立つ銀の三日月の冠と白い嘴・外へ張り出す太い脚と広い足と銀の爪・短い尾。
材質: sh 玄武岩の青黒の甲羅 / sk 月の砂の灰の皮 / sv 銀（台・鏡の縁・冠・爪）/ mr 鏡の面（淡い青）/ bn 白い嘴 / gl 星の結晶（淡い金、光る）。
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
SKEL = json.loads((ROOT / 'tools/sources/mirror_bearer_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 11, 0)
PICK_V = 'D'
STAGE = 0
TILT = math.radians(34.0)
UPV = np.array([0.0, math.cos(TILT), math.sin(TILT)])     # 鏡の面の上向き（上が後ろへ倒れる）
NRM = np.array([0.0, math.sin(TILT), -math.cos(TILT)])    # 鏡の面の向き（前上）
XV = np.array([1.0, 0.0, 0.0])


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}
MC = PIV['mirror'] + UPV * 6.0  # 鏡の中心


def _fb(y0):
    def fn(p, d):
        q = p.copy()
        q[1] = max(q[1], y0)
        return q
    return fn


def ell(y, rx, rz, n=12, wav=0.0):
    out = []
    for i in range(n):
        a = 2 * math.pi * (i + 0.5) / n
        w = 1.0 + (wav if i % 2 == 0 else -wav)
        out.append(P(rx * w * math.sin(a), y, -rz * w * math.cos(a)))
    return out


def disc(name, bone, mat, c, r, z0, z1, n=16):
    """鏡の面に沿う円盤（中心 c、半径 r、面の向き NRM の方へ z0〜z1）"""
    rings = []
    for z in (z0, z1):
        rings.append([c + NRM * z + (XV * math.cos(2 * math.pi * i / n) + UPV * math.sin(2 * math.pi * i / n)) * r for i in range(n)])
    return K.loft(name, bone, mat, rings)


def body(k):
    v = k['v']
    out = []
    out.append(K.blob('plastron', 'body', 'sk', P(0, 4.0, 0.0), [7.8, 1.1, 9.2], 12, 3))
    wav = 0.06 if v == 'B' else 0.0
    out.append(K.loft('carapace', 'body', 'sh', [ell(4.4, 9.8, 10.9, 12, wav), ell(5.6, 9.7, 10.8, 12, wav), ell(7.6, 8.6, 9.6, 12), ell(10.2, 6.4, 7.4, 12), ell(12.0, 3.8, 4.4, 12)]))
    out.append(K.blob('stand', 'body', 'sv', P(0, 12.6, 3.0), [3.0, 0.9, 3.0], 10, 3))
    if v == 'D':
        # 縁の甲板 12 枚を外へ張り出す（縁が鋸のように見える）。前の 2 枚は頭の上に庇を作る
        for i in range(12):
            a = 2 * math.pi * (i + 0.5) / 12
            c = P(9.9 * math.sin(a), 5.0, -11.0 * math.cos(a))
            c = c + P(math.sin(a), 0, -math.cos(a)) * 0.6
            out.append(K.blob('marg%d' % i, 'body', 'sh', c, [1.9, 0.75, 1.9], 6, 2))
        # 甲羅の後ろの月長石の結晶の群れ（光らない淡い青）
        for j, (x, z, h, t) in enumerate(((-4.2, 4.6, 4.2, -18), (-2.8, 6.2, 3.0, -32), (4.4, 4.2, 3.6, 20), (5.4, 2.2, 2.4, 34), (0.6, 7.0, 2.8, 6))):
            b = P(x, 11.6 - 0.32 * math.hypot(x, z), z)
            tip = b + P(math.sin(math.radians(t)) * h, h, h * 0.35)
            out.append(K.tube('mstone%d' % j, 'body', 'ms', [b - P(0, 0.8, 0), b + (tip - b) * 0.55, tip], [1.1, 0.9, 0.0], 5, tip1=True))
    return out


def mirror(k):
    v = k['v']
    out = []
    piv = PIV['mirror']
    out.append(K.tube('stem', 'mirror', 'sv', [piv + P(0, -1.6, 0), piv, MC - UPV * 4.8 - NRM * 0.2], [1.1, 0.9, 0.8], 6))
    out.append(disc('rim', 'mirror', 'sv', MC, 6.1, -0.8, 0.5))
    out.append(disc('face', 'mirror', 'mr', MC, 5.1, 0.3, 0.7))
    if v == 'C':  # 縁の光の矢
        for i in range(8):
            a = 2 * math.pi * (i + 0.5) / 8
            d = XV * math.cos(a) + UPV * math.sin(a)
            out.append(K.tube('ray%d' % i, 'mirror', 'sv', [MC + d * 5.8 - NRM * 0.15, MC + d * 8.0 - NRM * 0.15], [0.6, 0.0], 4, tip1=True, flat=0.4, up=tuple(NRM)))
    if v == 'D':
        # 鏡の縁の左上に抱きつく銀の三日月（月の満ち欠けの形）。縁の外側に太く、両端は細る
        ang = np.linspace(100, 250, 9)
        arc = [MC + (XV * math.cos(math.radians(a)) + UPV * math.sin(math.radians(a))) * (6.5 + 1.4 * math.sin(math.radians((a - 100) * 180 / 150))) - NRM * 0.2 for a in ang]
        rad = [0.0, 0.6, 0.95, 1.2, 1.3, 1.2, 0.95, 0.6, 0.0]
        out.append(K.tube('cres', 'mirror', 'sv', arc, rad, 5, tip1=True, flat=0.45, up=tuple(NRM)))
        # 鏡の裏の支え板（裏から見ても形がある）
        out.append(disc('back', 'mirror', 'sh', MC - NRM * 1.0, 4.2, -0.6, 0.0, 10))
    # 鏡の前の星の結晶と支える腕
    st = MC + NRM * 4.0 + UPV * 1.2
    out.append(K.blob('star', 'mirror', 'gl', st, [1.0, 1.0, 1.0], 7, 4))
    for d in (P(0, 1, 0), P(0, -1, 0), P(1, 0, 0), P(-1, 0, 0), NRM, -NRM):
        out.append(K.tube('spk%d%d%d' % tuple((d * 1.5 + 1.5).astype(int)), 'mirror', 'gl', [st + d * 0.7, st + d * 2.0], [0.45, 0.0], 4, tip1=True))
    for s in (-1, 1):
        rim = MC + (XV * s * math.cos(math.radians(35)) - UPV * math.sin(math.radians(35))) * 5.6 + NRM * 0.5
        out.append(K.tube('arm%d' % (s > 0), 'mirror', 'sv', [rim, rim + (st - rim) * 0.5 + NRM * 0.6, st + (rim - st) * 0.12], [0.3, 0.26, 0.24], 4))
    return out


def head(k):
    out = []
    out.append(K.tube('neck', 'head', 'sk', [P(0, 7.4, -7.4), P(0, 7.6, -10.4), P(0, 8.0, -12.4)], [2.4, 2.2, 2.1], 8))
    out.append(K.blob('skull', 'head', 'sk', P(0, 8.4, -14.0), [2.8, 2.5, 2.7], 9, 4))
    out.append(K.tube('beak', 'head', 'bn', [P(0, 7.8, -15.8), P(0, 7.0, -17.0), P(0, 5.8, -17.4)], [1.3, 0.9, 0.0], 6, tip1=True))
    arc = [P(3.0 * math.cos(math.radians(a)), 13.8 + 3.0 * math.sin(math.radians(a)), -13.6) for a in np.linspace(165, 375, 11)]
    rad = [0.0, 0.35, 0.55, 0.7, 0.8, 0.85, 0.8, 0.7, 0.55, 0.35, 0.0]
    out.append(K.tube('crown', 'head', 'sv', arc, rad, 5, tip1=True, flat=0.45, up=(0, 1, 0)))
    out.append(K.tube('crown_foot', 'head', 'sv', [P(0, 10.0, -13.8), P(0, 11.2, -13.6)], [0.7, 0.7], 5))
    if k['v'] == 'D':
        # 目の上の重い眉の甲（老いた亀の顔）と、あごの下の垂れたひだ
        for s in (-1, 1):
            out.append(K.blob('brow%d' % (s > 0), 'head', 'sh', P(s * 1.5, 9.9, -15.0), [1.3, 0.55, 1.1], 6, 2))
        out.append(K.blob('wattle', 'head', 'sk', P(0, 6.6, -14.2), [1.4, 1.2, 1.3], 6, 3))
    return out


def legs(k):
    out = []
    for bone in ('leg_fl', 'leg_fr', 'leg_bl', 'leg_br'):
        a = PIV[bone]
        s = 1 if a[0] > 0 else -1
        zf = -2.4 if a[2] < 0 else 0.6
        ft = P(s * 11.2, 1.0, a[2] + zf)
        out.append(K.tube(bone, bone, 'sk', [a + P(-s * 0.8, 0.4, 0), a + P(s * 3.6, -0.8, zf * 0.5), ft + P(0, 1.6, 0)], [2.1, 1.9, 1.6], 7))
        out.append(K.blob(bone + '_foot', bone, 'sk', ft + P(0, -0.1, -0.4), [2.3, 0.85, 2.7], 8, 3, fn=_fb(0.0)))
        fwd = -1 if a[2] < 0 else -1
        for j, dx in enumerate((-1.3, 0.0, 1.3)):
            c = ft + P(dx, -0.3, -2.6)
            out.append(K.tube(bone + '_claw%d' % j, bone, 'sv', [c + P(0, 0.2, 0.6), c + P(0, -0.1, -1.2 * fwd * -1)], [0.4, 0.0], 4, tip1=True))
    out.append(K.tube('tail', 'tail', 'sk', [P(0, 6.4, 8.4), P(0, 5.8, 11.6), P(0, 5.2, 14.4)], [1.5, 1.0, 0.0], 6, tip1=True))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return body(k) + mirror(k) + head(k) + legs(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 鏡を負う月の亀（ラフ）', 'B': 'B 波打つ甲羅の縁', 'C': 'C 鏡の縁の光の矢', 'D': 'D 鋸の縁の甲板・月長石・鏡の三日月・眉の甲'}


def sil_sheet(out):
    views = [('前', 0, 8), ('横', 90, 5), ('斜め', -35, 20)]
    W, H = 300, 230
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('CD'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 6.5, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/mirror_bearer_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='mirror_bearer')
        print('parts', len(F), 'tris', tri_count(F))
