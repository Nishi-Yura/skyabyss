# -*- coding: utf-8 -*-
"""砂潜り sand_burrower のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/sbur_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/sbur_gen.py bb <案> <出力.bbmodel>
モチーフ（sand_burrower_final.py）: 潮の地上の敵。砂の下を泳ぎ、真上に来た人へ飛び出して噛む。
前は -Z、左は -X。体より広い平たい楔の頭（骨 head。下あご付き）・上へ開く上あご = 鋤の鼻（骨 jaw。支点 z -7.5 の後ろで蝶番）・
頭の上に突き出た潜望の目・低く長い胴（背が少し高い）・2 節の尾の先に縦の三日月のひれ・前の左右に掻き出しの櫂のひれ（白い爪）・
背から尾の先まで小さな棘の板の列。
関節: 頭・尾・ひれの根の玉は胴の中。上あごの蝶番の玉は頭の中。
材質: sd 砂色 / bl 生成りの腹 / fn 潮の青緑の膜と棘 / bn 骨の白 / mo 口の中の暗い赤 / gl 目。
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
SKEL = json.loads((ROOT / 'tools/sources/sand_burrower_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 4, 2)
PICK_V = 'D'
STAGE = 0
UX = np.array((1.0, 0.0, 0.0))
UY = np.array((0.0, 1.0, 0.0))
UZ = np.array((0.0, 0.0, 1.0))


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def zs(z, cy, rx, ry, n=8, ymin=None, top=1.0):
    out = []
    for i in range(n):
        t = 2 * math.pi * i / n
        y = cy + ry * math.cos(t) * (top if math.cos(t) > 0 else 1.0)
        if ymin is not None:
            y = max(y, ymin)
        out.append(P(rx * math.sin(t), y, z))
    return out


def body(k):
    v = k['v']
    rings = [zs(-6.2, 3.2, 3.4, 2.4, ymin=0.4), zs(-3.0, 3.6, 3.9, 2.9, ymin=0.2, top=1.2), zs(1.0, 3.7, 3.8, 3.0, ymin=0.2, top=1.25),
             zs(4.6, 3.4, 3.2, 2.6, ymin=0.4), zs(7.4, 3.1, 2.4, 2.0, ymin=0.8)]
    out = [K.loft('body_main', 'body', 'sd', rings)]
    out.append(K.blob('belly', 'body', 'bl', P(0, 1.0, 0.0), [3.0, 0.8, 5.4], 8, 3))
    H = 1.0 if v == 'A' else 1.4
    for j, z in enumerate((-3.4, -1.0, 1.4, 3.8)):
        y = 3.7 + 3.0 * 1.25 - 0.3 - 0.12 * abs(z)
        out.append(K.tube('spine%d' % j, 'body', 'fn', [P(0, y - 0.6, z - 0.6), P(0, y + 1.6 * H, z + 0.6)], [0.9, 0.0], 4, flat=0.3, up=UZ, tip1=True))
    return out


def head(k):
    v = k['v']
    W = 1.0 if v == 'A' else 1.12
    hp = PIV['head']
    out = [K.blob('hk', 'head', 'sd', hp + P(0, 0, 0.4), [1.9, 1.6, 1.9], 7, 3)]
    rings = [zs(-4.0, 3.2, 3.8 * W, 2.2), zs(-6.2, 3.2, 4.9 * W, 2.3, top=0.9), zs(-7.8, 2.6, 4.4 * W, 1.6)]
    out.append(K.loft('skull', 'head', 'sd', rings))
    # 下あご（白い唇の線は絵）と下の牙
    lj = [zs(-6.8, 1.6, 3.6 * W, 1.0), zs(-9.6, 1.6, 3.4 * W, 0.9), zs(-11.2, 1.7, 2.4 * W, 0.7)]
    out.append(K.loft('lower_jaw', 'head', 'bl', lj))
    out.append(K.blob('mouth', 'head', 'mo', P(0, 2.3, -8.8), [2.6 * W, 0.5, 2.2], 8, 3))
    for j, x in enumerate((-2.4, -1.2, 0.0, 1.2, 2.4)):
        zz = -10.6 + 0.12 * x * x
        out.append(K.tube('fang_lo%d' % j, 'head', 'bn', [P(x * W, 2.0, zz), P(x * W, 3.2, zz - 0.1)], [0.32, 0.0], 4, tip1=True))
    # 潜望の目（茎 + 球）
    EH = 1.5 if v in 'CD' else 1.0
    for s in (1, -1):
        b = P(s * 2.6 * W, 4.6, -5.6)
        top = b + P(s * 0.4, 2.2 * EH, -0.2)
        out.append(K.tube('stalk_' + ('r' if s > 0 else 'l'), 'head', 'sd', [b, top], [0.7, 0.55], 5))
        out.append(K.blob('eye_' + ('r' if s > 0 else 'l'), 'head', 'gl', top + P(0, 0.5, -0.1), [0.85, 0.8, 0.85], 6, 3))
    return out


def jaw(k):
    v = k['v']
    W = 1.0 if v == 'A' else 1.12
    jp = PIV['jaw']
    out = [K.blob('jk', 'jaw', 'sd', jp + P(0, 0.6, 0.3), [1.6, 1.0, 1.3], 7, 3)]
    rings = [zs(-7.2, 3.8, 3.6 * W, 1.3), zs(-10.0, 3.6, 3.4 * W, 1.2), zs(-12.0, 3.4, 2.4 * W, 0.8), zs(-13.4, 3.4, 0.9 * W, 0.4)]
    out.append(K.loft('snout', 'jaw', 'sd', rings))
    for j, x in enumerate((-2.2, -0.8, 0.8, 2.2)):
        zz = -11.0 + 0.12 * x * x
        out.append(K.tube('fang_up%d' % j, 'jaw', 'bn', [P(x * W, 3.0, zz), P(x * W, 1.9, zz - 0.1)], [0.32, 0.0], 4, tip1=True))
    if v == 'D':  # 鋤の鼻: 前の縁に砂を掻く骨の歯 5 本と、鼻の背の竜骨（潮の膜）
        for j, x in enumerate((-1.8, -0.9, 0.0, 0.9, 1.8)):
            zz = -12.6 + 0.3 * x * x
            out.append(K.tube('plow%d' % j, 'jaw', 'bn', [P(x * W, 3.5, zz + 0.6), P(x * W * 1.1, 3.2, zz - 1.0)], [0.42, 0.0], 4, tip1=True))
        out.append(K.tube('keel', 'jaw', 'fn', [P(0, 4.6, -7.6), P(0, 5.2, -9.4), P(0, 4.3, -12.0), P(0, 3.6, -13.0)], [0.4, 0.45, 0.3, 0.0], 4, flat=0.3, up=UX, tip1=True))
    return out


def tail(k):
    v = k['v']
    tp = PIV['tail']
    F = 1.0 if v == 'A' else 1.3
    out = [K.blob('tk', 'tail', 'sd', tp + P(0, 0.3, -0.4), [2.0, 1.8, 1.8], 7, 3)]
    tip = P(0, 2.4, 15.0)
    out.append(K.tube('tail_a', 'tail', 'sd', [tp, P(0, 2.9, 10.4), tip], [2.3, 1.7, 0.9], 8, flat=0.8, up=UX))
    # 縦の三日月のひれ
    for j, sgn in enumerate((1, -1)):
        out.append(K.tube('fluke%d' % j, 'tail', 'fn', [tip + P(0, 0, -0.4), tip + P(0, sgn * 2.2 * F, 1.6 * F), tip + P(0, sgn * 3.6 * F, 4.4 * F)], [1.1, 0.7, 0.0], 4, flat=0.3, up=UZ, tip1=True))
    for j, z in enumerate((7.6, 10.0, 12.4)):
        y = 2.9 + (1.7 if z < 10 else 1.3) - 0.2
        out.append(K.tube('tspine%d' % j, 'tail', 'fn', [P(0, y - 0.6, z - 0.4), P(0, y + 1.1 * F, z + 0.6)], [0.6, 0.0], 4, flat=0.3, up=UZ, tip1=True))
    return out


def fin(k, bone):
    v = k['v']
    pv = PIV[bone]
    s = 1 if pv[0] > 0 else -1
    L = 1.0 if v == 'A' else 1.15
    out = [K.blob('fk_' + bone[-1], bone, 'sd', pv + P(-s * 0.7, 0, 0), [1.5, 1.1, 1.5], 7, 3)]
    tip = pv + P(s * 4.8 * L, -1.0, -0.8)
    out.append(K.tube('paddle_' + bone[-1], bone, 'sd', [pv, pv + P(s * 2.4 * L, -0.4, -0.3), tip], [1.4, 1.5, 1.0], 6, flat=0.4, up=UZ))
    # 後ろの膜
    out.append(K.tube('web_' + bone[-1], bone, 'fn', [pv + P(s * 1.0, -0.3, 0.6), pv + P(s * 3.0 * L, -0.7, 2.2), tip + P(s * 0.8, 0, 2.6)], [1.0, 1.2, 0.0], 4, flat=0.25, up=UZ, tip1=True))
    # 白い爪 3 本（前へ）
    for j, dx in enumerate((-1.0, 0.0, 1.0)):
        b = tip + P(s * dx * 0.6, 0, -0.6)
        out.append(K.tube('claw%d_' % j + bone[-1], bone, 'bn', [b + P(0, 0, 0.4), b + P(s * 0.2, -0.2, -1.2), b + P(s * 0.1, -0.6, -1.9)], [0.35, 0.25, 0.0], 4, tip1=True))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return body(k) + head(k) + jaw(k) + tail(k) + fin(k, 'fin_l') + fin(k, 'fin_r')


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 砂潜り（ラフ）', 'B': 'B 頭を広く、棘の板とひれを大きく', 'C': 'C B に潜望の目を高く', 'D': 'D C に鋤の鼻の前の縁の骨の歯と鼻の背の竜骨'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', -35, 20)]
    W, H = 300, 240
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('CD'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 7.5, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/sand_burrower_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='sand_burrower')
        print('parts', len(F), 'tris', tri_count(F))
