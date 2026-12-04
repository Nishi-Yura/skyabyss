# -*- coding: utf-8 -*-
"""淵の杭 circuit_stake のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/cstk_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/cstk_gen.py bb <案> <出力.bbmodel>
モチーフ（circuit_stake_final.py）: 巡り路の「壊す」課題で、土地の敵が打ち込んだ杭。動かない。淵の汚れなので土地の色を持たない。
打つと割れ目が広がる（姿の段 2・3 は絵 _s1・_s2。形は同じで割れ目の長さだけ変える）。脈で頭の結晶の房（骨 crown）が持ち上がって回る。
黒い石の杭が 3 段で細りながら前（-Z）へ少し傾いて刺さる。段の継ぎ目に錆びた鎖が巻く。頭に淵の結晶の房（真ん中の太い柱 + 板の結晶 4 本、高さを揃えない）。
根もとに骨の破片の棘と小石の輪、盛り土。光る所は淵の紫（割れ目と結晶の芯。同じ一つの色）。骨は今の geo のまま（root > body > crown）。
材質: st 紫がかった黒い石 / cr 淵の結晶 / ch 錆の鎖 / bn 骨の破片 / pb 小石 / dt 盛り土の灰。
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
SKEL = json.loads((ROOT / 'tools/sources/circuit_stake_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 22, 0)
PICK_V = 'B'
STAGE = 0
LEAN = -0.05  # y 1 あたりの z（前へ傾く）

# 段: (下の y, 上の y, 下の半径, 上の半径, ねじれ)
TIERS = [(-2.0, 14.0, 3.6, 3.0), (13.0, 26.0, 2.7, 2.1), (25.0, 37.0, 1.9, 1.2)]


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


def ax(y):
    """杭の芯の位置（前へ傾く）"""
    return P(0, y, y * LEAN)


def stake(k):
    v = k['v']
    out = []
    for i, (y0, y1, r0, r1) in enumerate(TIERS):
        ph = 0.0 if v != 'B' else i * math.pi / 6
        out.append(K.tube('tier%d' % i, 'body', 'st', [ax(y0), ax((y0 + y1) / 2), ax(y1)], [r0, (r0 + r1) / 2 + 0.1, r1], 6, phase=ph))
        # 段の肩（上の縁が少し張り出す）
        if i < 2:
            out.append(K.tube('lip%d' % i, 'body', 'st', [ax(y1 - 1.4), ax(y1 + 0.2)], [r1 + 0.45, r1 + 0.25], 6, phase=ph))
    if v == 'C':  # 上の段が二つに割れて結晶を挟む
        for s in (-1, 1):
            out.append(K.tube('prong%d' % (s > 0), 'body', 'st', [ax(34.0) + P(s * 0.6, 0, 0), ax(38.5) + P(s * 1.9, 0, 0), ax(41.5) + P(s * 1.5, 0, 0)], [0.9, 0.7, 0.0], 5, tip1=True))
    # 段の継ぎ目に巻く錆びた鎖（輪をかわりばんこの向きで並べる。傾きを変える）
    for j, (yc, r, tilt) in enumerate(((13.6, 3.35, 0.18), (25.6, 2.45, -0.22), (33.0, 1.85, 0.12))):
        n = 10 if j == 0 else 8
        for m in range(n):
            a = 2 * math.pi * m / n
            c = ax(yc + tilt * r * math.sin(a)) + P(r * math.cos(a), 0, r * math.sin(a))
            tang = P(-math.sin(a), tilt * math.cos(a), math.cos(a))
            sz = [1.0, 0.6, 0.6]
            yaw = math.degrees(math.atan2(tang[0], tang[2])) - 90
            rot = K.rot_m(0 if m % 2 == 0 else 90, 0, 0)
            R = K.rot_m(0, -yaw, 0) @ rot
            out.append(K.blob('chain%d_%d' % (j, m), 'body', 'ch', c, sz, 6, 3, rot=R))
    # 盛り土・小石の輪・骨の破片の棘
    out.append(K.blob('mound', 'body', 'dt', P(0, -0.3, 0), [6.4, 1.9, 6.0], 10, 4))
    for m in range(9):
        a = 2 * math.pi * m / 9 + 0.3
        rr = 5.6 + 0.4 * math.sin(m * 2.1)
        out.append(K.blob('peb%d' % m, 'body', 'pb', P(rr * math.cos(a), 0.4, rr * math.sin(a)), [0.9, 0.6, 0.8], 5, 3))
    shards = ((0.4, 4.4, 4.4), (2.0, 3.0, 3.6), (3.7, 5.0, 4.0), (5.0, 3.4, 3.2)) if v != 'C' else ((0.4, 3.2, 4.6), (1.7, 2.4, 3.8), (3.0, 3.6, 4.2), (4.4, 2.6, 3.4), (5.5, 3.0, 4.0))
    for m, (a, ln, rr) in enumerate(shards):
        b = P(math.cos(a) * 2.6, 0.6, math.sin(a) * 2.6)
        t = b + P(math.cos(a) * rr * 0.6, ln, math.sin(a) * rr * 0.6)
        out.append(K.tube('shard%d' % m, 'body', 'bn', [b - P(math.cos(a), 0.8, math.sin(a)) * 0.8, t], [0.8, 0.0], 4, tip1=True))
    return out


def crown(k):
    v = k['v']
    out = []
    base = ax(34.0)
    big = 1.0 if v != 'B' else 1.2
    out.append(K.tube('pillar', 'crown', 'cr', [base, ax(41.0) + P(0, 0, -0.2), ax(47.0 * big - 2.0)], [1.9, 1.7, 0.0], 6, tip1=True))
    plates = ((0.6, 0.62, 10.5), (2.2, 0.85, 7.0), (3.6, 0.7, 9.0), (5.0, 0.95, 6.0))
    for m, (a, lean, ln) in enumerate(plates):
        d = P(math.cos(a) * lean, 1.0, math.sin(a) * lean)
        d = d / np.linalg.norm(d)
        b = base + P(math.cos(a) * 0.7, 1.4, math.sin(a) * 0.7)
        t = b + d * ln * big
        out.append(K.tube('xtal%d' % m, 'crown', 'cr', [b, (b + t) / 2 + d * 0.3, t], [1.3, 1.4, 0.0], 4, flat=0.4, up=(math.cos(a + 1.2), 0, math.sin(a + 1.2)), tip1=True))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=STAGE if st is None else st)
    return stake(k) + crown(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A まっすぐな 3 段の杭（ラフ）', 'B': 'B 段ごとにねじれた杭と大きな結晶の房', 'C': 'C 二つに割れた頭が結晶を挟む・長い骨の棘'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', -35, 15)]
    W, H = 240, 330
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('ABC'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 5.6, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/circuit_stake_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='circuit_stake')
        print('parts', len(F), 'tris', tri_count(F))
