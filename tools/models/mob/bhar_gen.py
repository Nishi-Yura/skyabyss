# -*- coding: utf-8 -*-
"""鈴尾の野兎 bell_hare のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/bhar_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/bhar_gen.py bb <案> <出力.bbmodel>
モチーフ（bell_hare_final.py）: 都のまわりの草原の逃げる稀な獣。見つかると跳ねて逃げ、尾の鈴が鳴る。
背を丸めた小さな胴（腰が高い）、大きく張った後ろの腿と地に伏せた長い後ろ足、細い前脚、体ほどもある長い耳（先が黒い）、
上へ巻き上がる長い尾と、その先に吊るした金の鈴。光る所は鈴の舌だけ。前は -Z。骨は今の geo のまま。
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
SKEL = json.loads((ROOT / 'tools/sources/bell_hare_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 8, 2)
PICK_V = 'F'
STAGE = 0


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


def body(k):
    out = []
    # 背を丸めた胴: 胸 → 背 → 高い腰
    out.append(K.tube('torso', 'body', 'fu', [P(0, 5.0, -4.2), P(0, 6.6, -1.8), P(0, 8.0, 1.4), P(0, 7.4, 4.4), P(0, 5.4, 5.8)], [2.0, 2.7, 3.2, 3.2, 1.8], 7))
    out.append(K.tube('belly', 'body', 'cr', [P(0, 4.2, -3.6), P(0, 4.0, 1.0), P(0, 4.4, 4.0)], [1.6, 2.0, 1.8], 6, flat=0.5, up=(1, 0, 0)))
    out.append(K.tube('neck', 'body', 'fu', [P(0, 6.0, -3.6), P(0, 8.0, -4.8)], [1.9, 1.7], 6))
    if k['v'] == 'D':  # 腰の毛が鐘の裾のように地へ広がる
        out.append(K.tube('skirt', 'body', 'fu', [P(0, 8.2, 2.4), P(0, 5.6, 3.2), P(0, 2.6, 3.8), P(0, 1.2, 4.0)], [2.6, 3.6, 4.4, 4.8], 10, phase=math.pi / 10))
    return out


def head(k):
    v = k['v']
    out = []
    out.append(K.blob('skull', 'head', 'fu', P(0, 9.6, -5.8), [2.4, 2.2, 2.7], 7, 4))
    out.append(K.tube('muzzle', 'head', 'cr', [P(0, 9.0, -7.4), P(0, 8.6, -9.0)], [1.4, 1.0], 6))
    out.append(K.blob('nose', 'head', 'pk', P(0, 9.2, -9.1), [0.45, 0.35, 0.3], 4, 2))
    for s in (-1, 1):
        out.append(K.blob('eye%d' % (s > 0), 'head', 'dk', P(s * 1.7, 10.0, -6.8), [0.4, 0.55, 0.5], 5, 3))
        out.append(K.blob('cheek%d' % (s > 0), 'head', 'cr', P(s * 1.5, 8.8, -6.6), [0.9, 0.9, 1.1], 5, 3))
    # 長い耳（体ほど。平たく、先が黒い）
    for s, bone in ((1, 'ear_l'), (-1, 'ear_r')):
        b = P(s * 1.0, 10.6, -4.4)
        if v in ('A', 'D', 'E', 'F'):
            pts = [b, b + P(s * 0.8, 3.0, 0.6), b + P(s * 1.8, 6.2, 1.4), b + P(s * 2.4, 8.6, 2.0)]
        elif v == 'B':  # 片耳が折れて垂れる
            pts = [b, b + P(s * 0.8, 3.0, 0.6), b + P(s * 1.6, 5.6, 1.2), b + P(s * 2.8, 5.0, 3.2)] if s < 0 else [b, b + P(s * 0.8, 3.0, 0.6), b + P(s * 1.8, 6.2, 1.4), b + P(s * 2.4, 8.6, 2.0)]
        else:  # 背へ寝かせる
            pts = [b, b + P(s * 0.6, 1.6, 2.4), b + P(s * 1.2, 2.2, 5.4), b + P(s * 1.6, 2.0, 8.0)]
        if v == 'E':  # 耳の先が下を向く鈴の杯（黒）
            pts = [b, b + P(s * 0.8, 3.2, 0.6), b + P(s * 1.8, 6.4, 1.2), b + P(s * 2.6, 7.6, 1.4)]
            out.append(K.tube(bone, bone, 'fu', pts, [0.7, 1.15, 1.0, 0.8], 5, flat=0.45, up=(0, 0, 1)))
            t = pts[-1]
            out.append(K.tube(bone + '_cup', bone, 'dk', [t + P(0, 0.4, 0), t + P(s * 0.6, -0.6, 0), t + P(s * 1.0, -1.8, 0)], [0.6, 1.0, 1.3], 7))
            continue
        out.append(K.tube(bone, bone, 'fu', pts, [0.7, 1.15, 1.0, 0.0], 5, flat=0.38, up=(0, 0, 1), tip1=True))
    return out


def limbs(k):
    out = []
    for s in (1, -1):
        f, fl = ('leg_fl', 'leg_fl_lo') if s > 0 else ('leg_fr', 'leg_fr_lo')
        out.append(K.tube(f + '_up', f, 'fu', [P(s * 1.6, 6.0, -2.8), P(s * 1.7, 3.2, -3.0)], [1.0, 0.75], 5))
        out.append(K.tube(fl + '_lo', fl, 'fu', [P(s * 1.7, 3.4, -3.0), P(s * 1.7, 0.8, -3.2)], [0.7, 0.6], 5))
        out.append(K.blob(fl + '_paw', fl, 'cr', P(s * 1.7, 0.5, -3.7), [0.75, 0.5, 0.95], 5, 3))
        b, bl = ('leg_bl', 'leg_bl_lo') if s > 0 else ('leg_br', 'leg_br_lo')
        out.append(K.blob(b + '_thigh', b, 'fu', P(s * 2.6, 5.6, 3.6), [1.6, 2.5, 2.6], 6, 4))
        out.append(K.tube(bl + '_hock', bl, 'fu', [P(s * 2.4, 3.6, 4.8), P(s * 2.4, 1.2, 5.8)], [1.0, 0.8], 5))
        out.append(K.tube(bl + '_foot', bl, 'fu', [P(s * 2.4, 0.6, 6.2), P(s * 2.4, 0.6, 3.0), P(s * 2.4, 0.5, 0.4)], [1.0, 0.95, 0.65], 5, flat=0.6, up=(1, 0, 0)))
        out.append(K.tube(bl + '_sole', bl, 'cr', [P(s * 2.4, 0.15, 5.4), P(s * 2.4, 0.15, 0.6)], [0.6, 0.45], 5, flat=0.35, up=(1, 0, 0)))
    return out


def tail(k):
    v = k['v']
    out = []
    if v == 'F':  # 尾が背の上を前へ回り、鈴が顔の前に提灯のように下がる
        out.append(K.tube('tail1', 'tail', 'fu', [P(0, 6.4, 4.6), P(0, 8.6, 6.4), P(0, 10.6, 7.6)], [1.5, 1.3, 1.1], 6))
        out.append(K.tube('tail2', 'tail2', 'fu', [P(0, 10.2, 7.4), P(0, 13.2, 6.0), P(0, 15.0, 2.4), P(0, 15.2, -2.2), P(0, 14.6, -7.0), P(0, 13.0, -10.6), P(0, 11.0, -12.0)],
                          [1.1, 1.0, 0.9, 0.8, 0.7, 0.6, 0.5], 6))
        bx, by, bz = 0, 10.6, -12.2  # 鈴は鼻先の前・目より下（前から顔が見える）
    else:
        out.append(K.tube('tail1', 'tail', 'fu', [P(0, 6.4, 4.6), P(0, 7.8, 6.8), P(0, 9.2, 8.6)], [1.4, 1.2, 1.05], 6))
        out.append(K.tube('tail2', 'tail2', 'fu', [P(0, 8.8, 8.4), P(0, 11.0, 9.4), P(0, 12.8, 10.6), P(0, 13.4, 12.2), P(0, 12.8, 13.0)], [1.05, 0.95, 0.85, 0.75, 0.6], 6))
        bx, by, bz = 0, 12.8, 12.6
    out.append(K.blob('tail_tip', 'tail2', 'cr', P(bx, by + 0.1, bz), [0.85, 0.85, 0.85], 5, 3))
    out.append(K.tube('bell_loop', 'tail2', 'gd', [P(bx, by - 0.3, bz), P(bx, by - 1.3, bz)], [0.3, 0.3], 4))
    sc = 1.3 if v == 'F' else 1.0  # 提灯の鈴は大きく（視線の集まる所）
    out.append(K.tube('bell', 'tail2', 'gd', [P(bx, by - 1.1, bz), P(bx, by - 1.1 - 0.6 * sc, bz), P(bx, by - 1.1 - 1.8 * sc, bz), P(bx, by - 1.1 - 2.6 * sc, bz),
                                              P(bx, by - 1.1 - 2.9 * sc, bz)], [0.6, 1.3 * sc, 1.7 * sc, 2.0 * sc, 2.25 * sc], 8, phase=math.pi / 8))
    out.append(K.tube('bell_mouth', 'tail2', 'dk', [P(bx, by - 1.1 - 2.8 * sc, bz), P(bx, by - 1.1 - 2.95 * sc, bz)], [1.95 * sc, 1.95 * sc], 8, phase=math.pi / 8))
    out.append(K.blob('bell_tongue', 'tail2', 'gl', P(bx, by - 1.1 - 3.3 * sc, bz), [0.6, 0.6, 0.6], 5, 3))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return body(k) + head(k) + limbs(k) + tail(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'D': 'D 腰の毛が鐘の裾', 'E': 'E 耳の先が鈴の杯', 'F': 'F 尾の鈴が顔の前の提灯'}


def sil_sheet(out):
    views = [('前', 0, 10), ('横', 90, 5), ('斜め', -35, 15)]
    W, H = 260, 260
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('DEF'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 11.0, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/bell_hare_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='bell_hare')
        print('parts', len(F), 'tris', tri_count(F))
