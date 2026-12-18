# -*- coding: utf-8 -*-
"""穂かじり鼠 grain_rat のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/grat_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/grat_gen.py bb <案> <出力.bbmodel>
モチーフ（grain_rat_final.py）: 草原の群れの小物。麦の穂をかじる大きな野鼠。前は -Z、左は +X。骨は今の geo のまま。
丸い大きな尻・低い前・ふくらんだ頬・尖った鼻先・丸い大きな耳・段で垂れる長い尾。口に麦の穂をくわえる（この敵の印。穂先は +X へ垂れる）。光る所はない。
材質: fr 黄土がかった茶の毛 / cr クリームの腹と頬 / pk 桃の耳の内・鼻・足・尾 / ey 黒い目 / st 麦わら / gd 金の穂。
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
SKEL = json.loads((ROOT / 'tools/sources/grain_rat_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 4, 0)
PICK_V = 'D'  # 前: 'B'
STAGE = 0


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def body(k):
    v = k['v']
    out = []
    out.append(K.blob('rump', 'body', 'fr', P(0, 4.9, 2.4), [3.4, 3.0, 3.3], 9, 5))
    out.append(K.blob('front', 'body', 'fr', P(0, 4.6, -2.2), [2.7, 2.5, 2.9], 8, 4))
    if v == 'B':  # 首の後ろの逆毛の房
        for i, x in enumerate((-0.9, 0.0, 0.9)):
            out.append(K.tube('scruff%d' % i, 'body', 'fr', [P(x, 6.6, -3.0), P(x * 1.2, 7.9, -2.0)], [0.6, 0.0], 4, tip1=True))
    if v == 'D':  # 背が束ねた麦わら: 盗んだ穂を背の毛に絡めた束（後ろへ流れる藁の房 9 本と、胴を巻く縄の帯）
        for i, (x, y, z, l) in enumerate(((0, 7.6, 0.4, 5.2), (1.4, 7.2, 0.8, 4.6), (-1.4, 7.2, 0.8, 4.8), (2.4, 6.4, 1.6, 4.0), (-2.4, 6.4, 1.6, 4.2),
                                          (0.7, 7.8, -1.2, 4.6), (-0.7, 7.8, -1.0, 4.4), (1.8, 7.0, -0.6, 3.8), (-1.8, 7.0, -0.4, 3.6))):
            b = P(x, y - 0.8, z)
            out.append(K.tube('straw%d' % i, 'body', 'st', [b, b + P(x * 0.25, 1.4 + 0.25 * l, l * 0.4), b + P(x * 0.7, 1.6 + 0.45 * l, l * 1.05)], [0.75, 0.55, 0.0], 4, tip1=True, phase=0.4 * i))
        out.append(K.tube('twine', 'body', 'rp', [P(0, 4.9, -0.2), P(0, 4.9, 0.6)], [3.35, 3.35], 10, phase=math.pi / 10))
    if v == 'E':  # 頬袋がはち切れる（穂を詰め込んだ）
        pass
    ln = 1.25 if v == 'C' else 1.0
    t = PIV['tail']
    pts = [P(0, 4.4, 4.6), t, P(0, 3.6, 9.0), P(0, 2.7, 12.4), P(0, 2.7, 14.6 * ln), P(0, 3.6, 15.8 * ln), P(0, 4.6, 15.4 * ln)]
    if v == 'F':  # 尾の先が麦の穂
        pts = [P(0, 4.4, 4.6), t, P(0, 3.6, 9.0), P(0, 3.4, 12.0), P(0, 4.4, 14.0)]
        out.append(K.tube('tail', 'tail', 'pk', pts, [0.75, 0.7, 0.55, 0.45, 0.3], 5))
        for i in range(5):
            c = P(0, 4.6 + i * 0.7, 14.2 + i * 0.35)
            out.append(K.blob('tgrain%d' % i, 'tail', 'gd', c, [0.6, 0.5, 0.42], 5, 3))
        return out
    out.append(K.tube('tail', 'tail', 'pk', pts, [0.75, 0.7, 0.55, 0.45, 0.38, 0.3, 0.0], 5, tip1=True))
    return out


def head(k):
    v = k['v']
    out = []
    out.append(K.blob('skull', 'head', 'fr', P(0, 5.8, -6.6), [2.3, 2.0, 2.2], 8, 4))
    cw = 1.25 if v == 'B' else 1.7 if v == 'E' else 1.0
    for s in (-1, 1):
        out.append(K.blob('cheek%d' % (s > 0), 'head', 'cr', P(s * 1.9, 5.0, -7.0), [1.2 * cw, 1.1 * cw, 1.3], 6, 3))
        out.append(K.blob('eye%d' % (s > 0), 'head', 'ey', P(s * 1.45, 6.5, -7.9), [0.5, 0.55, 0.5], 5, 3))
    out.append(K.tube('snout', 'head', 'fr', [P(0, 5.6, -7.8), P(0, 5.1, -10.0)], [1.4, 0.8], 6))
    out.append(K.blob('nose', 'head', 'pk', P(0, 5.2, -10.3), [0.6, 0.5, 0.45], 5, 3))
    for s, sd in ((1, 'l'), (-1, 'r')):
        e = PIV['ear_' + sd]
        torn = v == 'B' and s < 0
        out.append(K.tube('earstalk_' + sd, 'ear_' + sd, 'fr', [e + P(-s * 0.5, -1.0, 0.1), e + P(s * 0.3, 0.2, 0)], [0.8, 0.7], 5))
        out.append(K.blob('ear_' + sd, 'ear_' + sd, 'fr', e + P(s * 0.8, 0.9, 0), [1.6, 1.35 if torn else 1.6, 0.32], 10, 3))
    # 口にくわえた麦の穂（くきは口を通り、穂先は +X へ垂れる）
    big = 1.3 if v == 'C' else 1.0
    out.append(K.tube('stalk', 'head', 'st', [P(-4.6, 3.7, -9.5), P(0, 3.9, -9.6), P(4.4, 3.9, -9.6), P(6.6, 4.6, -9.5)], [0.22, 0.25, 0.22, 0.2], 4))
    for i in range(4):
        x = 6.8 + i * 0.75 * big
        c = P(x, 4.9 + i * 0.25, -9.5)
        out.append(K.blob('grain%d' % i, 'head', 'gd', c, [0.55 * big, 0.38 * big, 0.38 * big], 5, 3))
        out.append(K.tube('awn%d' % i, 'head', 'st', [c + P(0, 0.2, 0), c + P(0.6, 1.4, 0.2)], [0.08, 0.0], 3, tip1=True))
    return out


def legs(k):
    out = []
    for side, s in (('l', 1), ('r', -1)):
        a = PIV['fore_' + side]
        out.append(K.tube('farm_' + side, 'fore_' + side, 'fr', [a + P(-s * 0.4, 0.7, 0.2), a, P(s * 1.9, 0.7, -4.0)], [0.9, 0.85, 0.6], 5))
        out.append(K.blob('fpaw_' + side, 'fore_' + side, 'pk', P(s * 1.9, 0.4, -4.4), [0.9, 0.4, 1.0], 5, 3))
        a = PIV['hind_' + side]
        out.append(K.tube('hroot_' + side, 'hind_' + side, 'fr', [a + P(-s * 1.2, 0.4, 0), a], [1.2, 1.2], 5))
        out.append(K.blob('haunch_' + side, 'hind_' + side, 'fr', P(s * 3.0, 3.4, 2.8), [1.1, 2.1, 2.1], 7, 4))
        out.append(K.blob('hfoot_' + side, 'hind_' + side, 'pk', P(s * 2.9, 0.4, 1.4), [0.85, 0.4, 2.1], 6, 3))
        out.append(K.tube('heel_' + side, 'hind_' + side, 'fr', [P(s * 3.0, 2.0, 2.8), P(s * 2.9, 0.6, 2.6)], [0.75, 0.6], 5))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return body(k) + head(k) + legs(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'D': 'D 背が束ねた麦わら（縄の帯）', 'E': 'E 頬袋がはち切れる', 'F': 'F 尾の先が麦の穂'}


def sil_sheet(out):
    views = [('前', 0, 10), ('横', 90, 5), ('斜め', -35, 20)]
    W, H = 300, 220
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
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/grain_rat_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='grain_rat')
        print('parts', len(F), 'tris', tri_count(F))
