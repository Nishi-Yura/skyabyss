# -*- coding: utf-8 -*-
"""野犬 feral_dog のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/fdog_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/fdog_gen.py bb <案> <出力.bbmodel>
モチーフ（feral_dog_final.py）: 草原の森の群れ。痩せた野良の犬（doc 44）。前は -Z、左は +X。骨は今の geo のまま（脚は 1 本の骨）。
深い胸と細くくびれた胴（あばらが浮く）・逆立った首の毛・長い鼻づら・立つ左の耳と裂けて垂れた右の耳・長く細い脚（後ろ脚は飛節で後ろへ折れる）・
低く垂れた尾（先が横へ曲がる）・首に千切れた縄の首輪（もとは飼われていた）。熾の山犬（ejak）とは違い、光る所はなく、背は水平で首が低い。
材質: fr 埃っぽい灰茶の毛 / sd 濃い鞍 / bl 薄い黄土の腹 / rp 縄 / bn 歯と爪 / dk 鼻・目・口。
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
SKEL = json.loads((ROOT / 'tools/sources/feral_dog_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 8, -1)
PICK_V = 'D'
STAGE = 0


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def body(k):
    v = k['v']
    out = []
    hump = 0.8 if v == 'B' else 0.0
    out.append(K.blob('chest', 'body', 'fr', P(0, 10.0, -3.4), [2.5, 3.3, 3.0], 8, 5))  # 深い胸
    wz = 0.75 if v == 'D' else 1.0
    out.append(K.tube('waist', 'body', 'fr', [P(0, 11.0 + hump, -1.6), P(0, 11.2 + hump * 0.5, 1.4), P(0, 10.9, 4.2)], [2.3 * wz, 1.6 * wz, 2.0 * wz], 7, flat=0.8, up=(0, 1, 0)))
    out.append(K.blob('hips', 'body', 'fr', P(0, 10.6, 5.0), [2.2, 2.1, 2.1], 8, 4))
    out.append(K.blob('saddle', 'body', 'sd', P(0, 12.0 + hump * 0.6, 0.8), [1.7, 0.7, 3.6], 7, 3))  # 背の濃い鞍
    if v == 'D':  # 飢え: 背骨の突起の列・左右 4 本ずつ浮くあばら・突き出た腰骨。胴は細くくびれる
        for i in range(8):
            z = -4.4 + i * 1.25
            y = 12.5 + 0.35 * math.cos((z - 0.6) / 3.2) + (0.3 if i == 0 else 0)
            out.append(K.blob('vert%d' % i, 'body', 'bn', P(0, y, z), [0.42, 0.5, 0.5], 5, 3))
        for i, (z, w) in enumerate(((-3.0, 2.55), (-1.8, 2.35), (-0.6, 2.1), (0.6, 1.8))):
            for sd, sg in (('r', -1), ('l', 1)):
                out.append(K.tube('rib%s%d' % (sd, i), 'body', 'bn', [P(sg * w * 0.7, 11.9, z), P(sg * w * 1.02, 10.4, z - 0.2), P(sg * w * 0.9, 8.7, z - 0.5), P(sg * w * 0.5, 7.9, z - 0.7)],
                                  [0.3, 0.32, 0.28, 0.0], 4, tip1=True))
        for sg in (-1, 1):
            out.append(K.tube('hipbone%d' % (sg > 0), 'body', 'bn', [P(sg * 1.2, 11.6, 3.8), P(sg * 2.0, 12.3, 4.4)], [0.45, 0.0], 4, tip1=True))
    for i, (z, w) in enumerate(((-2.0, 2.35), (-0.8, 2.0)) if v != 'D' else ()):  # 胴の皮から少しだけ浮くあばら
        out.append(K.tube('rib%d' % i, 'body', 'fr', [P(-w * 0.85, 11.2, z), P(-w, 9.6, z - 0.2), P(-w * 0.6, 8.0, z - 0.4)], [0.3, 0.3, 0.0], 4, tip1=True))
        out.append(K.tube('ribl%d' % i, 'body', 'fr', [P(w * 0.85, 11.2, z), P(w, 9.6, z - 0.2), P(w * 0.6, 8.0, z - 0.4)], [0.3, 0.3, 0.0], 4, tip1=True))
    # 首の逆毛（首の後ろから肩まで）
    n = 6 if v == 'C' else 4
    for i in range(n):
        z = -6.6 + i * 1.3
        y = 12.6 + hump - i * 0.25
        h = (2.4 if v == 'C' else 1.7) - i * 0.18
        for s in ((-1, 1) if v == 'C' else (0,)):
            out.append(K.tube('hackle%d%s' % (i, '' if s == 0 else ('l' if s > 0 else 'r')), 'body', 'sd', [P(s * 0.8, y - 0.8, z), P(s * (0.8 + h * 0.4), y + h, z + 1.2)], [0.8, 0.0], 4, tip1=True, flat=0.45, up=(0, 0, 1)))
    # 千切れた縄の首輪（首の付け根を巻き、片方の端が垂れる）
    ring = [P(math.sin(a) * 2.2, 11.6 + math.cos(a) * 0.4, -5.6 - math.cos(a) * 1.9) for a in np.linspace(0.3, 2 * math.pi - 0.3, 9)]
    out.append(K.tube('collar', 'body', 'rp', ring, [0.4] * len(ring), 5))
    if v == 'D':  # 千切れた縄が胸から脚の間を通って地を引きずる（ほつれた先）
        out.append(K.tube('rope_end', 'body', 'rp', [ring[-1], ring[-1] + P(-0.4, -2.2, 0.4), P(-0.9, 6.2, -3.2), P(-0.6, 3.2, -1.0), P(-0.4, 0.5, 1.6), P(-0.2, 0.35, 4.0)],
                              [0.38, 0.36, 0.34, 0.32, 0.3, 0.3], 5))
        for i, (dx, dz) in enumerate(((0.5, 0.9), (-0.5, 1.0), (0.0, 1.2))):
            out.append(K.tube('fray%d' % i, 'body', 'rp', [P(-0.2, 0.4, 3.8), P(-0.2 + dx, 0.3, 4.0 + dz)], [0.2, 0.0], 3, tip1=True))
    else:
        out.append(K.tube('rope_end', 'body', 'rp', [ring[-1], ring[-1] + P(-0.3, -1.4, -0.4), ring[-1] + P(-0.2, -2.8, -0.2)], [0.38, 0.34, 0.0], 5, tip1=True))
    return out


def head(k):
    v = k['v']
    out = []
    pv = PIV['head']
    dy = -1.0 if v == 'B' else 0.0  # B は首を低く構える
    out.append(K.tube('neck', 'head', 'fr', [P(0, 10.8, -3.8), pv + P(0, 0.4, 0), P(0, 13.2 + dy, -8.4)], [1.9, 1.7, 1.5], 7))
    sk = P(0, 13.8 + dy, -9.4)
    out.append(K.blob('skull', 'head', 'fr', sk, [1.8, 1.6, 1.8], 8, 4))
    out.append(K.tube('muzzle', 'head', 'fr', [sk + P(0, -0.1, -0.6), sk + P(0, -0.4, -3.0), sk + P(0, -0.6, -5.2)], [1.15, 0.9, 0.62], 6, flat=0.85, up=(0, 1, 0)))
    out.append(K.blob('nose', 'head', 'dk', sk + P(0, -0.5, -5.4), [0.48, 0.42, 0.36], 4, 2))
    for s in (-1, 1):
        out.append(K.blob('eye%d' % (s > 0), 'head', 'dk', sk + P(s * 1.05, 0.5, -1.4), [0.34, 0.3, 0.34], 4, 2))
        out.append(K.tube('fang%d' % (s > 0), 'head', 'bn', [sk + P(s * 0.5, -0.9, -4.6), sk + P(s * 0.46, -1.8, -4.7)], [0.22, 0.0], 3, tip1=True))
    # 耳: 左（+X）は立って前へ傾く、右は裂けて先が垂れる
    b = PIV['ear_l']
    out.append(K.tube('ear_l', 'ear_l', 'fr', [b + P(0, -1.2 + dy, 0.4), b + P(0.3, 1.2 + dy, -0.2), b + P(0.5, 3.4 + dy, -0.8)], [0.95, 0.75, 0.0], 4, tip1=True, flat=0.4, up=(1, 0, 0)))
    b = PIV['ear_r']
    out.append(K.tube('ear_r', 'ear_r', 'fr', [b + P(0, -1.2 + dy, 0.4), b + P(-0.4, 1.0 + dy, 0.0), b + P(-1.4, 1.6 + dy, 0.2), b + P(-2.2, 0.6 + dy, 0.0)], [0.95, 0.8, 0.6, 0.0], 4, tip1=True, flat=0.4, up=(0, 1, 0)))
    j = PIV['jaw']
    out.append(K.tube('jawbar', 'jaw', 'fr', [j + P(0, 0.6 + dy, 1.0), j + P(0, 0.4 + dy, -1.2), j + P(0, 0.4 + dy, -3.2)], [0.8, 0.62, 0.4], 6, flat=0.6, up=(1, 0, 0)))
    return out


def legs(k):
    v = k['v']
    out = []
    th = 0.85 if v == 'C' else 1.0
    for side, s in (('l', 1), ('r', -1)):
        a = PIV['fore_' + side]
        x = a[0]
        out.append(K.tube('farm_' + side, 'fore_' + side, 'fr', [a + P(-s * 0.5, 1.4, 0.4), a, P(x, 5.4, -4.6), P(x, 1.6, -5.0), P(x, 0.6, -5.6)], [1.35, 1.15 * th, 0.62 * th, 0.55 * th, 0.6], 6))
        out.append(K.blob('fpaw_' + side, 'fore_' + side, 'fr', P(x, 0.55, -6.0), [0.8, 0.55, 1.1], 5, 3))
        out.append(K.tube('fclaw_' + side, 'fore_' + side, 'bn', [P(x, 0.4, -6.6), P(x, 0.2, -7.3)], [0.32, 0.0], 3, tip1=True))
        a = PIV['hind_' + side]
        x = a[0]
        hk = P(x, 4.0, 7.6)
        out.append(K.tube('thigh_' + side, 'hind_' + side, 'fr', [a + P(-s * 0.5, 1.0, -0.8), a, P(x, 7.0, 6.6), hk], [1.6, 1.5, 1.0 * th, 0.62 * th], 6))
        out.append(K.tube('bshin_' + side, 'hind_' + side, 'fr', [hk, P(x, 2.0, 7.0), P(x, 0.6, 6.4)], [0.62 * th, 0.55 * th, 0.6], 5))
        out.append(K.blob('bpaw_' + side, 'hind_' + side, 'fr', P(x, 0.55, 6.0), [0.8, 0.55, 1.0], 5, 3))
        out.append(K.tube('bclaw_' + side, 'hind_' + side, 'bn', [P(x, 0.4, 5.4), P(x, 0.2, 4.8)], [0.3, 0.0], 3, tip1=True))
    return out


def tail(k):
    v = k['v']
    t0 = PIV['tail']
    if v == 'C':  # 短く千切れた尾
        return [K.tube('tail', 'tail', 'fr', [t0 + P(0, -0.4, -1.6), t0, t0 + P(0, -1.6, 2.0)], [0.9, 0.85, 0.7], 5)]
    return [K.tube('tail', 'tail', 'fr', [t0 + P(0, -0.4, -1.6), t0, t0 + P(0, -2.4, 2.2), t0 + P(0.4, -5.2, 2.8), t0 + P(1.6, -6.8, 2.6)], [0.9, 0.85, 0.8, 0.65, 0.0], 5, tip1=True)]


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return body(k) + head(k) + legs(k) + tail(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'D': 'D 飢え（背骨の突起・あばら 4 対・腰骨・地を引く縄）', 'B': 'B 首を低く構える（前）', 'C': 'C 逆毛の襟（前）'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', -35, 15)]
    W, H = 300, 260
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('DBC'):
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
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/feral_dog_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='feral_dog')
        print('parts', len(F), 'tris', tri_count(F))
