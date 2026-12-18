# -*- coding: utf-8 -*-
"""戻り火 backfire のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/bkfr_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/bkfr_gen.py bb <案> <出力.bbmodel> [形 0|1|2]
モチーフ（backfire_final.py）: 炉の島の敵。炉から漏れた火の霊が小さな火の籠に入って宙を漂い、離れた人の足もとへ火の玉を落とす。
吊り下げの鉄の火籠（上に吊り輪の付いた笠、8 本の格子、真鍮の帯、下に皿と尖り）。中に顔のある炎の塊（骨 core。投げと死ぬときに
大きくなるので格子から離す。皿から立つ炎の根で体につなぐ）。籠の下から後ろへ垂れる火の尾（骨 tail）。前は -Z。骨は今の geo のまま。
形（geo の名前）: 0 = backfire / 1 = backfire_s1（歪み: 格子が外へ曲がり、ひびが光る）/ 2 = backfire_s2（崩れ: 格子 2 本が外れて浮き、笠が傾いて浮く）。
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
SKEL = json.loads((ROOT / 'tools/sources/backfire_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 10, 0)
PICK_V = 'D'
STAGE = 0


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


def build(v=None, st=None):
    v = v or PICK_V
    st = STAGE if st is None else st
    out = []
    y0, y1 = 4.4, 17.2  # 格子の下と上
    R = {'A': 4.0, 'B': 4.4, 'C': 3.2, 'D': 3.4}[v]
    # 笠（崩れで傾いて浮く）
    lift = P(0.6, 1.6, 0.3) if st >= 2 else P(0, 0, 0)
    capr = R + 0.8
    out.append(K.tube('cap', 'body', 'ir', [P(0, y1 - 0.4, 0) + lift, P(0, y1 + 0.6, 0) + lift, P(0, y1 + 2.4, 0) + lift, P(0, y1 + 3.0, 0) + lift], [capr, capr * 0.9, capr * 0.35, 0.5], 8, phase=math.pi / 8))
    out.append(K.tube('loop', 'body', 'br', [P(-0.9, y1 + 2.6, 0) + lift, P(-0.9, y1 + 4.0, 0) + lift, P(0, y1 + 4.6, 0) + lift, P(0.9, y1 + 4.0, 0) + lift, P(0.9, y1 + 2.6, 0) + lift], [0.35] * 5, 4))
    if v in ('C', 'D'):  # 笠の上の尖りの冠
        for i in range(6):
            a = i / 6 * 2 * math.pi
            b = P(math.cos(a) * capr * 0.7, y1 + 1.0, math.sin(a) * capr * 0.7) + lift
            out.append(K.tube('crown%d' % i, 'body', 'ir', [b, b + P(math.cos(a) * 0.8, 2.2, math.sin(a) * 0.8)], [0.45, 0.0], 4, tip1=True))
    # 8 本の格子
    for i in range(8):
        a = (i + 0.5) / 8 * 2 * math.pi
        c, s = math.cos(a), math.sin(a)
        bend = 1.2 if (st >= 1 and i in (1, 5)) else 0.0
        bulge = 1.0 if v == 'B' else 0.35
        pts = [P(c * R, y0, s * R), P(c * (R + bulge + bend), (y0 + y1) / 2, s * (R + bulge + bend)), P(c * R, y1, s * R)]
        if st >= 2 and i in (2, 6):  # 外れて浮く
            off = P(c * 2.4, 1.2 if i == 2 else -0.8, s * 2.4)
            pts = [p + off for p in pts]
            out.append(K.tube('bar%d' % i, 'body', 'ir', pts, [0.4, 0.4, 0.4], 4, phase=math.pi / 4))
        else:
            out.append(K.tube('bar%d' % i, 'body', 'ir', pts, [0.42, 0.42, 0.42], 4, phase=math.pi / 4))
    rb = R + (1.0 if v == 'B' else 0.35)
    out.append(K.tube('band', 'body', 'br', [P(0, (y0 + y1) / 2 - 0.5, 0), P(0, (y0 + y1) / 2 + 0.5, 0)], [rb + 0.35, rb + 0.35], 8, phase=math.pi / 8))
    out.append(K.tube('ring_top', 'body', 'ir', [P(0, y1 - 0.5, 0), P(0, y1 + 0.2, 0)], [R + 0.5, R + 0.5], 8, phase=math.pi / 8))
    # 皿と下の尖り
    out.append(K.tube('dish', 'body', 'ir', [P(0, y0 - 1.6, 0), P(0, y0 - 0.6, 0), P(0, y0 + 0.4, 0)], [1.6, R + 0.2, R + 0.6], 8, phase=math.pi / 8))
    out.append(K.tube('spike', 'body', 'ir', [P(0, y0 - 1.4, 0), P(0, y0 - 4.0, 0)], [1.2, 0.0], 6, tip1=True))
    out.append(K.tube('coals', 'body', 'dk', [P(0, y0 + 0.3, 0), P(0, y0 + 0.6, 0)], [R - 0.2, R - 0.4], 8, phase=math.pi / 8))
    # 芯: 皿から立つ炎の根と、顔のある炎の塊
    if v == 'D':  # D 籠から逃げようとする火: 大きな炎の塊、格子の隙間から外へ舐め出る舌 3 本、怒った顔
        out.append(K.tube('flame_root', 'core', 'gl', [P(0, y0 - 0.4, 0), P(0, 7.4, 0)], [2.0, 1.8], 6))
        out.append(K.blob('flame', 'core', 'gl', P(0, 10.4, 0), [2.7, 3.3, 2.7], 8, 5))
        out.append(K.tube('flame_tip', 'core', 'gl', [P(0, 13.0, 0), P(0.5, 14.6, 0.2), P(-0.3, 16.2, 0.3)], [1.7, 1.0, 0.0], 6, tip1=True))
        for i, (ang, up, ln) in enumerate(((0.0, 1.6, 1.0), (2 * math.pi * 3 / 8, 2.4, 1.15), (2 * math.pi * 5 / 8, 0.8, 0.9))):  # 格子の隙間（棒は半目ずれ）から
            c, s = math.cos(ang), math.sin(ang)
            b = P(c * 1.8, 10.0 + up * 0.3, s * 1.8)
            pts = [b, P(c * (R + 0.4), 10.4 + up * 0.6, s * (R + 0.4)), P(c * (R + 1.6 * ln), 11.4 + up, s * (R + 1.6 * ln)), P(c * (R + 1.9 * ln), 13.2 + up, s * (R + 1.9 * ln))]
            out.append(K.tube('tongue%d' % i, 'core', 'gl', pts, [1.1, 0.9, 0.55, 0.0], 5, tip1=True))
        for sd in (-1, 1):  # 吊り上がった目（外の端が高い）
            out.append(K.blob('eye%d' % (sd > 0), 'core', 'dk', P(sd * 1.0, 11.2, -2.55), [0.6, 0.45, 0.3], 5, 3, rot=K.rot_m(0, 0, sd * 24)))
        out.append(K.blob('mouth', 'core', 'dk', P(0, 9.4, -2.6), [1.1, 0.5, 0.3], 5, 3))
        # 火の尾: 3 本の舌に分かれて後ろへたなびく（真ん中が長い）
        for i, (sx, sy, ln) in enumerate(((0.0, 0.0, 1.0), (-1.4, 0.8, 0.7), (1.4, 0.5, 0.75))):
            pts = [P(sx * 0.3, y0 - 1.2, 0.6), P(sx * 0.7, 3.2 + sy, 2.8 * ln + 0.4), P(sx, 2.0 + sy, 5.4 * ln), P(sx * 1.2, 1.2 + sy * 1.2, 8.0 * ln), P(sx * 1.3, 0.8 + sy * 1.6, 9.6 * ln)]
            r0 = 1.5 if i == 0 else 1.0
            out.append(K.tube('tail%s' % ('' if i == 0 else str(i)), 'tail', 'fl', pts, [r0, r0 * 0.85, r0 * 0.66, r0 * 0.4, 0.0], 6, flat=0.3, up=(0, 1, 0), tip1=True))
    else:
        out.append(K.tube('flame_root', 'core', 'gl', [P(0, y0 - 0.4, 0), P(0, 7.6, 0)], [1.8, 1.4], 6))
        out.append(K.blob('flame', 'core', 'gl', P(0, 10.4, 0), [2.2, 2.8, 2.2], 7, 5))
        out.append(K.tube('flame_tip', 'core', 'gl', [P(0, 12.6, 0), P(0.3, 14.4, 0.2), P(-0.2, 15.6, 0.3)], [1.4, 0.8, 0.0], 6, tip1=True))
        for s in (-1, 1):
            out.append(K.blob('eye%d' % (s > 0), 'core', 'dk', P(s * 0.8, 11.0, -2.0), [0.45, 0.6, 0.3], 5, 3))
        out.append(K.blob('mouth', 'core', 'dk', P(0, 9.6, -2.05), [0.8, 0.4, 0.3], 5, 3))
        # 火の尾（籠の下から後ろへ垂れる。左右に薄い）
        out.append(K.tube('tail', 'tail', 'fl', [P(0, y0 - 1.2, 0.6), P(0, 3.0, 2.8), P(0, 1.8, 5.2), P(0, 0.8, 7.6), P(0, 0.4, 9.0)], [1.5, 1.3, 1.0, 0.6, 0.0], 6, flat=0.3, up=(0, 1, 0), tip1=True))
    return out


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 縦長の提灯の籠', 'B': 'B 膨らんだ鳥籠', 'C': 'C 細い籠・笠の上に尖りの冠', 'D': 'D 籠から逃げる火（大きな炎・格子から舐め出る舌 3 本・3 本の尾）'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', -35, 20), ('形 2', -35, 20)]
    W, H = 240, 280
    sheet = Image.new('RGBA', (W * 4, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('CD'):
        F = build(v, 0)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(build(v, 2) if i == 3 else F, yaw, pit, (W, H), 9.0, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/backfire_mesh_sil_1204.png'))
    elif cmd == 'bb':
        st = int(sys.argv[4]) if len(sys.argv) > 4 else 0
        F = build(sys.argv[2], st)
        K.to_bb(F, skeleton(), sys.argv[3], name='backfire' + ('_s%d' % st if st else ''))
        print('parts', len(F), 'tris', tri_count(F))
