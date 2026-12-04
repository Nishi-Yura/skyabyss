# -*- coding: utf-8 -*-
"""雷拾い lightning_gleaner のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/lgln_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/lgln_gen.py bb <案> <出力.bbmodel>
モチーフ（lightning_gleaner_final.py）: 三章の雷の高台の小物（敵意なし）。銅の脚の長い鳥で、雷の落ちた跡をついばみ、光る空石を背の荷で巣へ運ぶ。前は -Z、左は -X。
細く長い黒い脚（銅線を巻いた帯 3 つ）と後ろへ折れる膝・白い楕円の胴・尾にかぶさる黒い飾り羽の房・細く長い黒い首と小さな白い頭・
長い嘴・頭の上に銅線の三叉の冠（小さな避雷針）・背に焦げた布で括った銅線の巻きと荷（骨 pack ごと消える）。
材質: wh 白い胴と頭 / ink 墨の首・脚・飾り羽 / cu 銅 / cl 焦げ茶の布 / bk 骨の黄の嘴 / gl 空石（光る）。
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
SKEL = json.loads((ROOT / 'tools/sources/lightning_gleaner_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 14, 0)
PICK_V = 'B'
STAGE = 0


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def body(k):
    v = k['v']
    out = []
    out.append(K.blob('torso', 'body', 'wh', P(0, 15.2, 0.4), [3.0, 2.9, 4.6], 10, 5))
    for s in (-1, 1):  # 畳んだ翼（胴の脇の縦の板）
        bone = 'wing_l' if s < 0 else 'wing_r'
        out.append(K.tube('wing%d' % (s > 0), bone, 'wh', [P(s * 2.5, 16.4, -1.6), P(s * 2.9, 15.6, 1.4), P(s * 2.5, 14.4, 4.4), P(s * 1.9, 13.6, 5.6)],
                          [1.3, 1.6, 1.0, 0.0], 6, tip1=True, flat=0.4, up=(0, 1, 0)))
    # 尾にかぶさる墨の飾り羽の房
    ln = 1.4 if v == 'C' else 1.0
    for i, (x, dx, dy) in enumerate(((-0.8, -1.0, -3.4), (0.0, 0.0, -2.8), (0.8, 1.0, -3.4))):
        a = P(x, 14.8, 3.6)
        out.append(K.tube('plume%d' % i, 'tail', 'ink', [a, a + P(dx * 0.5, dy * 0.4, 3.0 * ln), a + P(dx, dy * ln, 5.8 * ln)], [0.9, 0.85, 0.0], 5, tip1=True, flat=0.3, up=(0, 1, 0)))
    return out


def neck_head(k):
    v = k['v']
    out = []
    out.append(K.tube('neck', 'neck', 'ink', [P(0, 15.8, -2.2), P(0, 17.6, -3.0), P(0, 19.8, -3.7), P(0, 22.2, -4.2)], [1.25, 0.9, 0.8, 0.75], 6))
    out.append(K.blob('head', 'head', 'wh', P(0, 23.0, -4.7), [1.3, 1.4, 1.6], 8, 4))
    bl = 1.25 if v == 'B' else 1.0
    out.append(K.tube('beak', 'head', 'bk', [P(0, 22.9, -5.9), P(0, 22.6, -5.9 - 2.4 * bl), P(0, 22.1, -5.9 - 4.8 * bl)], [0.55, 0.35, 0.0], 5, tip1=True))
    # 銅線の三叉の冠（小さな避雷針）
    top = 28.4 if v == 'B' else 27.4
    out.append(K.tube('crown_c', 'head', 'cu', [P(0, 24.1, -4.7), P(0, 26.0, -4.9), P(0, top, -5.2)], [0.3, 0.26, 0.0], 4, tip1=True))
    for s in (-1, 1):
        out.append(K.tube('crown%d' % (s > 0), 'head', 'cu', [P(s * 0.3, 24.2, -4.6), P(s * 1.2, 25.2, -4.6), P(s * 1.8, 26.6, -4.7)], [0.24, 0.22, 0.0], 4, tip1=True))
    if v == 'B':
        out.append(K.blob('crown_ball', 'head', 'cu', P(0, 26.0, -4.9), [0.45, 0.45, 0.45], 5, 3))
    return out


def legs(k):
    out = []
    for bone, s in (('leg_l', -1), ('leg_r', 1)):
        kn = P(s * 1.4, 6.8, 1.4)
        an = P(s * 1.4, 0.6, -0.4)
        out.append(K.tube('thigh_' + bone[-1], bone, 'ink', [P(s * 1.2, 13.4, 0.2), P(s * 1.3, 10.6, 0.6), kn], [1.2, 0.75, 0.5], 6))
        out.append(K.blob('knee_' + bone[-1], bone, 'ink', kn, [0.62, 0.62, 0.62], 6, 3))
        out.append(K.tube('shin_' + bone[-1], bone, 'ink', [kn, kn + (an - kn) * 0.5, an], [0.42, 0.4, 0.38], 5))
        for j, y in enumerate((5.3, 3.85, 2.4)):  # 銅線を巻いた帯
            t = (kn[1] - y) / (kn[1] - an[1])
            c = kn + (an - kn) * t
            out.append(K.blob('coil_%s%d' % (bone[-1], j), bone, 'cu', c, [0.72, 0.34, 0.72], 6, 2))
        for j, (dx, dz) in enumerate(((-1.1, -2.6), (0.0, -3.0), (1.1, -2.6), (0.0, 1.4))):
            out.append(K.tube('toe_%s%d' % (bone[-1], j), bone, 'ink', [an, an + P(dx, -0.35, dz)], [0.32, 0.0], 4, tip1=True))
    return out


def pack(k):
    out = []
    out.append(K.blob('wrap', 'pack', 'cl', P(0, 17.6, 1.0), [2.6, 1.1, 2.4], 9, 3))
    out.append(K.blob('coil', 'pack', 'cu', P(0, 18.9, 1.1), [1.9, 1.1, 1.9], 9, 3))
    out.append(K.tube('strap', 'pack', 'cl', [P(-2.9, 16.6, 0.8), P(-2.5, 14.8, -3.4), P(0, 14.4, -4.5), P(2.5, 14.8, -3.4), P(2.9, 16.6, 0.8)], [0.34] * 5, 4))
    out.append(K.blob('stone0', 'pack', 'gl', P(-0.6, 20.1, 1.7), [0.6, 0.55, 0.6], 6, 3))
    out.append(K.blob('stone1', 'pack', 'gl', P(0.8, 19.9, 2.2), [0.5, 0.5, 0.5], 6, 3))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return body(k) + neck_head(k) + legs(k) + pack(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 避雷の鶴（ラフ）', 'B': 'B 高い冠と長い嘴', 'C': 'C 長い飾り羽'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', -35, 15)]
    W, H = 300, 260
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('ABC'):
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
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/lightning_gleaner_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='lightning_gleaner')
        print('parts', len(F), 'tris', tri_count(F))
