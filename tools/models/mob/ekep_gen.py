# -*- coding: utf-8 -*-
"""燠の番人 ember_keeper のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/ekep_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/ekep_gen.py bb <案> <出力.bbmodel>
モチーフ（ember_keeper_final.py）: 深淵の灰の層の「灰の僧」。熱の気配で近づき、胸の燠が先に見える。前は -Z。骨は今の geo のまま。
猫背の灰の僧: 先が後ろへ長く垂れる尖り頭巾（hood_t1・t2）と顔の見えない深い頭巾の穴・肩だけを覆う暗い肩掛け・胸の前が V に焼け開いて中の燠・
縄の帯と数珠（右手から垂れる）・裾の広い衣・広い袖・左手から鎖（chain）で提げる鉄の香炉（lamp）。
光る所は胸の燠だけ（前の V の中と背の焼け穴）。香炉の窓と頭巾の目は光らない鈍い橙。三段の姿は絵だけ（_s1・_s2）。
材質: rb 灰の白の衣 / mt 煤の肩掛けと袖口 / ch 焦げた黒（手足・焼け縁）/ ir 黒い鉄 / bd 暗い赤の数珠 / rp 縄 / eo 鈍い橙 / em 燠（光る）/ dk 頭巾の穴。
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
SKEL = json.loads((ROOT / 'tools/sources/ember_keeper_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 15, 1)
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
    out.append(K.tube('torso', 'body', 'rb', [P(0, 13.0, 0.2), P(0, 17.6, 0.5), P(0, 22.2, -0.3)], [4.2, 4.0, 3.5], 9, flat=0.7, up=(1, 0, 0)))
    out.append(K.blob('hunch', 'body', 'rb', P(0, 20.2, 1.8), [3.3, 3.0, 1.9], 8, 4))
    mw = 1.0 if v != 'C' else 1.15
    out.append(K.blob('mantle', 'body', 'mt', P(0, 22.2, 0.1), [5.6 * mw, 1.7, 3.5], 10, 4))
    if v == 'C':  # 肩掛けの裂けた端
        for i, x in enumerate((-4.2, -1.4, 1.4, 4.2)):
            out.append(K.tube('mfray%d' % i, 'body', 'mt', [P(x, 21.4, -2.4), P(x * 1.05, 19.4, -2.9)], [0.8, 0.0], 4, tip1=True, flat=0.4, up=(1, 0, 0)))
    # 胸の前の V の焼け開きと、背の焼け穴（縁は焦げた黒、中に燠）
    out.append(K.tube('burnf', 'body', 'ch', [P(0, 16.4, -2.5), P(0, 18.4, -2.7), P(0, 20.8, -2.2)], [0.6, 1.5, 2.2], 6, flat=0.35, up=(1, 0, 0)))
    out.append(K.tube('emberf', 'body', 'em', [P(0, 16.8, -2.75), P(0, 18.4, -2.95), P(0, 20.3, -2.5)], [0.35, 1.0, 1.5], 6, flat=0.35, up=(1, 0, 0)))
    out.append(K.blob('burnb', 'body', 'ch', P(0.6, 18.6, 3.2), [1.7, 1.9, 0.6], 6, 3))
    out.append(K.blob('emberb', 'body', 'em', P(0.6, 18.6, 3.45), [1.1, 1.3, 0.5], 6, 3))
    # 縄の帯（腰を一周）と左の腰の数珠の結び
    ring = [P(4.3 * math.cos(a), 13.6, 0.2 + 3.0 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 13)]
    out.append(K.tube('belt', 'body', 'rp', ring, [0.45] * 13, 5))
    out.append(K.blob('knot', 'body', 'rp', P(1.4, 13.4, -2.9), [0.7, 0.6, 0.5], 5, 3))
    out.append(K.tube('cord', 'body', 'rp', [P(1.4, 13.2, -2.9), P(1.7, 11.2, -3.2), P(1.9, 10.0, -3.1)], [0.25, 0.25, 0.25], 4))
    # 裾の広い衣（hem の骨）
    out.append(K.tube('robe', 'hem', 'rb', [P(0, 13.6, 0.2), P(0, 8.0, 0.2), P(0, 2.4, 0.2), P(0, 0.3, 0.2)], [4.3, 4.8, 5.5, 5.8], 10, flat=0.72, up=(1, 0, 0)))
    if v == 'B':  # 裾のほつれ
        for i in range(8):
            a = i * 2 * math.pi / 8 + 0.2
            x, z = 5.6 * math.cos(a), 0.2 + 4.0 * math.sin(a)
            out.append(K.tube('fray%d' % i, 'hem', 'rb', [P(x * 0.9, 1.6, z * 0.9), P(x * 1.06, -0.3, z * 1.06)], [0.9, 0.0], 4, tip1=True))
    for s, sd in ((1, 'l'), (-1, 'r')):  # 裾の下の焦げた足
        x = s * 1.8
        out.append(K.tube('shin_' + sd, 'leg_' + sd, 'ch', [P(x, 12.5, 0), P(x, 1.2, -1.2)], [1.1, 0.9], 5))
        out.append(K.blob('foot_' + sd, 'leg_' + sd, 'ch', P(x, 0.6, -3.0), [1.2, 0.6, 1.9], 6, 3))
    return out


def head(k):
    v = k['v']
    out = []
    out.append(K.blob('hood', 'head', 'rb', P(0, 25.2, -1.4), [3.4, 3.5, 3.4], 9, 5))
    out.append(K.blob('hole', 'head', 'dk', P(0, 24.7, -4.3), [2.3, 2.7, 0.9], 8, 4))
    for s in (-1, 1):
        out.append(K.blob('eye%d' % (s > 0), 'head', 'eo', P(s * 0.85, 25.1, -4.95), [0.35, 0.25, 0.2], 4, 2))
    t2 = PIV['hood_t2']
    ln = 1.0 if v == 'A' else 1.35
    out.append(K.tube('peak1', 'hood_t1', 'rb', [P(0, 26.4, -0.6), P(0, 27.9, 2.2), t2 + P(0, -0.2, 0.3)], [2.6, 2.0, 1.5], 7))
    tip = t2 + P(0, -6.0 * ln, 2.4 * ln)
    out.append(K.tube('peak2', 'hood_t2', 'rb', [t2 + P(0, 0.3, -1.0), t2 + P(0, -1.2, 2.0 * ln), tip], [1.4, 1.1, 0.0], 6, tip1=True))
    return out


def arms(k):
    out = []
    for s, sd in ((1, 'l'), (-1, 'r')):
        sh = PIV['arm_' + sd]
        el = PIV['forearm_' + sd]
        out.append(K.tube('upper_' + sd, 'arm_' + sd, 'rb', [sh + P(-s * 1.2, 0.6, 0), sh, el + P(0, 0.4, 0.2)], [1.6, 1.7, 1.8], 7))
        hd = P(s * 5.1, 13.0, -2.9)
        out.append(K.tube('sleeve_' + sd, 'forearm_' + sd, 'rb', [el + P(-s * 0.2, 0.8, 0.4), el, hd + P(0, 1.4, 0.4)], [1.8, 1.95, 2.4], 7))
        out.append(K.tube('cuff_' + sd, 'forearm_' + sd, 'mt', [hd + P(0, 1.7, 0.5), hd + P(0, 0.9, 0.0)], [2.45, 2.5], 7))
        out.append(K.blob('hand_' + sd, 'forearm_' + sd, 'ch', hd, [0.85, 0.85, 0.85], 6, 3))
    # 右手から垂れる数珠
    x = -5.4
    out.append(K.tube('thread', 'forearm_r', 'rp', [P(-5.1, 13.0, -2.9), P(x, 11.0, -3.1), P(x, 9.0, -3.0)], [0.2, 0.2, 0.2], 4))
    for i, y in enumerate((12.0, 10.9, 9.8)):
        out.append(K.blob('bead%d' % i, 'forearm_r', 'bd', P(x, y, -3.05), [0.5, 0.5, 0.5], 5, 3))
    out.append(K.tube('tassel', 'forearm_r', 'bd', [P(x, 9.2, -3.0), P(x, 7.8, -2.9)], [0.4, 0.0], 4, tip1=True))
    # 左手から鎖で提げる鉄の香炉
    c = PIV['lamp']
    out.append(K.tube('chain', 'chain', 'ir', [P(5.1, 13.4, -2.8), c + P(0, 0.95, 0)], [0.25, 0.25], 4))
    out.append(K.blob('hook', 'chain', 'ir', c + P(0, 0.05, 0), [0.8, 0.9, 0.8], 6, 3))
    out.append(K.tube('lid', 'lamp', 'ir', [c + P(0, 0.45, 0), c + P(0, -1.0, 0)], [0.5, 1.3], 6))
    out.append(K.blob('censer', 'lamp', 'ir', c + P(0, -2.1, 0), [1.6, 1.4, 1.6], 6, 4))
    out.append(K.tube('foot', 'lamp', 'ir', [c + P(0, -3.2, 0), c + P(0, -4.1, 0)], [1.0, 0.7], 6))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return body(k) + head(k) + arms(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 猫背の灰の僧（ラフ）', 'B': 'B 長く垂れる頭巾と裾のほつれ', 'C': 'C 裂けた肩掛け'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', -35, 12)]
    W, H = 300, 330
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('ABC'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 5.8, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/ember_keeper_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='ember_keeper')
        print('parts', len(F), 'tris', tri_count(F))
