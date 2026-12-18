# -*- coding: utf-8 -*-
"""苔這い moss_crawler のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/mcrw_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/mcrw_gen.py bb <案> <出力.bbmodel>
モチーフ（moss_crawler_final.py）: 岩鯨の地上の敵。骨の輪と苔に覆われた五つ節の長い芋虫。低く這い寄り、前の節を起こして飛びかかる。
前は +Z（頭が +Z）、左は +X。節は seg1 = 尾の側 → seg5 → 頭（骨は鎖）。
各節は樽（前後がすぼまる）。後ろの節の前端へ差し込む栓でつなぎ、継ぎ目は前の節の前の縁の象牙の骨の輪で隠す。
背に苔の房・黒茶の頭に大きな下あごと白い歯・額の 4 つの目・2 本の触角の先に光る玉（提灯）・3 対の短い脚・尾の先に骨の棘。
材質: mg 苔の青緑 / ml 明るい苔（房）/ ub 暗い土の茶（腹・脚）/ bn 象牙の骨 / hd 黒茶の頭 / ey 琥珀の目 / lu 触角の玉（淡い黄緑、光る）。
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
SKEL = json.loads((ROOT / 'tools/sources/moss_crawler_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 4, 0)
PICK_V = 'B'
STAGE = 0

# (骨, 中心 z, 半幅, 下, 上, 半長)
SEGS = [('seg1', -10.5, 2.6, 1.2, 5.6, 1.7), ('seg2', -7.0, 3.2, 0.8, 6.6, 1.9), ('seg3', -3.4, 3.5, 0.6, 7.2, 1.9),
        ('seg4', 0.2, 3.5, 0.6, 7.2, 1.9), ('seg5', 3.8, 3.2, 0.8, 6.8, 1.9)]


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def ring_xy(z, cx, cy, rx, ry, n=12):
    return [P(cx + rx * math.cos(2 * math.pi * i / n), cy + ry * math.sin(2 * math.pi * i / n), z) for i in range(n)]


def segments(k):
    v = k['v']
    out = []
    for i, (bone, z, w, y0, y1, hl) in enumerate(SEGS):
        yc, ry = (y0 + y1) / 2, (y1 - y0) / 2
        zb, zf = z - hl + 0.05, z + hl
        rings = [ring_xy(zb, 0, yc, w * 0.72, ry * 0.72), ring_xy(zb + 0.6, 0, yc, w * 0.93, ry * 0.93), ring_xy(z, 0, yc, w, ry),
                 ring_xy(zf - 0.6, 0, yc, w * 0.95, ry * 0.95), ring_xy(zf, 0, yc, w * 0.8, ry * 0.8)]
        out.append(K.loft(bone + '_body', bone, 'mg', rings))
        # 前の縁の骨の輪（樽の面の内外にまたがる）
        rz = zf - 0.45
        pts = [P(w * 0.97 * math.cos(2 * math.pi * j / 16), yc + ry * 0.97 * math.sin(2 * math.pi * j / 16), rz) for j in range(17)]
        out.append(K.tube(bone + '_ring', bone, 'bn', pts, 0.42, 5, up=(0, 0, 1)))
        if v == 'C':  # 輪の上の骨の棘
            out.append(K.tube(bone + '_spike', bone, 'bn', [P(0, y1 - 0.2, rz), P(0, y1 + 1.6, rz - 0.6)], [0.5, 0.0], 4, tip1=True))
        if i > 0:  # 後ろの節の前端へ差し込む栓
            out.append(K.tube(bone + '_plug', bone, 'ub', [P(0, yc, zb + 0.3), P(0, yc - 0.1, zb - 1.3)], [1.1, 1.0], 6))
        # 背の苔の房（真ん中は避けて左右へずらす）
        big = 1.35 if v == 'B' else 1.0
        for j, (dx, dz) in enumerate(((-0.9 + (i % 2) * 0.6, -0.4), (1.1 - (i % 2) * 0.4, 0.6))):
            out.append(K.blob('%s_tuft%d' % (bone, j), bone, 'ml', P(dx, y1 - 0.2, z + dz), [1.1 * big, 0.6 * big, 0.9 * big], 6, 3))
        if v == 'B' and i in (1, 3):  # 苔の中の小さな茸
            out.append(K.tube(bone + '_shroom', bone, 'bn', [P(-1.6, y1 - 0.6, z - 0.8), P(-1.8, y1 + 1.0, z - 0.9)], [0.25, 0.22], 4))
            out.append(K.blob(bone + '_cap', bone, 'lu', P(-1.8, y1 + 1.2, z - 0.9), [0.7, 0.35, 0.7], 6, 2))
    # 尾
    out.append(K.tube('tail', 'tail', 'mg', [P(0, 3.6, -11.2), P(0, 3.4, -12.8), P(0, 3.1, -14.4)], [1.5, 1.4, 1.0], 8))
    out.append(K.tube('tail_spike', 'tail', 'bn', [P(0, 3.1, -14.2), P(0, 3.0, -16.8)], [0.7, 0.0], 5, tip1=True))
    return out


def head(k):
    out = []
    out.append(K.tube('neck_plug', 'head', 'ub', [P(0, 4.6, 6.2), P(0, 4.4, 4.8)], [1.1, 1.0], 6))
    out.append(K.blob('skull', 'head', 'hd', P(0, 4.9, 8.4), [3.0, 2.5, 2.4], 9, 5))
    out.append(K.blob('cap', 'head', 'ml', P(0, 7.0, 8.0), [2.4, 0.7, 1.9], 8, 3))
    pts = [P(3.05 * math.cos(2 * math.pi * j / 16), 4.9 + 2.55 * math.sin(2 * math.pi * j / 16), 6.5) for j in range(17)]
    out.append(K.tube('head_ring', 'head', 'bn', pts, 0.42, 5, up=(0, 0, 1)))
    # 額の 4 つの目
    for j, (x, y) in enumerate(((-1.5, 5.7), (-0.5, 6.1), (0.5, 6.1), (1.5, 5.7))):
        out.append(K.blob('eye%d' % j, 'eyes', 'ey', P(x, y, 10.3), [0.38, 0.38, 0.38], 5, 3))
    # 下あごと歯
    out.append(K.blob('jaw', 'jaw', 'hd', P(0, 1.9, 9.6), [2.6, 1.0, 2.3], 8, 3))
    for j, x in enumerate((-1.6, -0.6, 0.4, 1.4)):
        out.append(K.tube('tooth%d' % j, 'teeth', 'bn', [P(x + 0.1, 2.3, 11.3), P(x + 0.1, 3.4 if j in (0, 3) else 2.9, 11.3)], [0.32, 0.0], 4, tip1=True))
    for s, bone, lb in ((1, 'ant_l', 'lure_l'), (-1, 'ant_r', 'lure_r')):
        tip, pv = PIV[lb], PIV[bone]
        # 付け根の瘤（頭の骨。触角は支点で大きく回るので、支点を瘤で包む）
        out.append(K.blob('ant_knob' + bone[-2:], 'head', 'hd', pv + P(0, 0.2, 0), [0.8, 0.8, 0.8], 6, 3))
        cup = tip + P(0, -0.3, 0)
        out.append(K.tube('stalk' + bone[-2:], bone, 'hd', [pv, P(s * 1.9, 10.0, 9.6), cup + P(0, -0.45, 0)], [0.35, 0.3, 0.26], 4))
        out.append(K.blob('cup' + bone[-2:], bone, 'hd', cup, [0.55, 0.45, 0.55], 6, 3))  # 玉の受け皿
        out.append(K.blob('lure' + bone[-2:], lb, 'lu', tip + P(0, 0.2, 0.0), [0.7, 0.7, 0.7], 6, 3))
    return out


LEGS = [('1', 'l1_u', 'l1_l', 'r1_u', 'r1_l', -6.2), ('2', 'l2_u', 'l2_l', 'r2_u', 'r2_l', -2.8), ('3', 'l3_u', 'l3_l', 'r3_u', 'r3_l', 2.8)]


def legs(k):
    out = []
    for n, lu, ll, ru, rl, z in LEGS:
        for s, bu, bl in ((1, lu, ll), (-1, ru, rl)):
            sd = '_l' if s > 0 else '_r'
            kn = P(s * 4.6, 2.0, z)
            out.append(K.tube('leg%s_u%s' % (n, sd), bu, 'ub', [P(s * 2.0, 3.2, z), kn], [0.65, 0.6], 5))
            out.append(K.blob('leg%s_knee%s' % (n, sd), bu, 'ub', kn, [0.75, 0.75, 0.75], 5, 3))
            out.append(K.tube('leg%s_l%s' % (n, sd), bl, 'ub', [kn, P(s * 5.0, 0.6, z)], [0.5, 0.45], 5))
            out.append(K.tube('leg%s_claw%s' % (n, sd), bl, 'bn', [P(s * 5.0, 0.8, z - 0.2), P(s * 5.1, 0.2, z + 1.0)], [0.4, 0.0], 4, tip1=True))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return segments(k) + head(k) + legs(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 骨の輪の芋虫（ラフ）', 'B': 'B 大きな苔の房と光る茸', 'C': 'C 輪の上の骨の棘'}


def sil_sheet(out):
    views = [('前', 180, 5), ('横', 90, 5), ('斜め', 145, 20)]
    W, H = 300, 220
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('ABC'):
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
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/moss_crawler_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='moss_crawler')
        print('parts', len(F), 'tris', tri_count(F))
