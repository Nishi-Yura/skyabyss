# -*- coding: utf-8 -*-
"""骨負い bone_hauler のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/bhaul_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/bhaul_gen.py bb <案> <出力.bbmodel>
モチーフ（bone_hauler_final.py）: 岩鯨の追いかけっこの獣（敵意なし）。骨の籠を背負った四足の苔の獣。人を見ると逃げる。
低くずんぐりした胴に長い苔の毛が垂れる・肩の瘤・低く下げた頭に茶の鼻づらと、毛に半分隠れた小さな目・垂れた耳・短い太い脚と黒い蹄・ふさの尾。
背に編んだ籠を革の帯で負い、籠から骨（長い骨・頭骨・肋）がはみ出る。光る所はない。
前は -Z、左は -X。骨は今の geo のまま（root > body > head > ear_l/ear_r / basket / tail / leg_fl/fr/bl/br）。
材質: ms 苔の毛 / mz 鼻づら / hf 蹄 / ey 目 / wk 籠 / le 革 / bn 骨。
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
SKEL = json.loads((ROOT / 'tools/sources/bone_hauler_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 10, 0)
PICK_V = 'A'
STAGE = 0
UX = (1, 0, 0)
UZ = (0, 0, 1)


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def body(k):
    out = []
    out.append(K.blob('torso', 'body', 'ms', P(0, 7.6, 0.2), [4.2, 4.6, 6.8], 8, 5))
    out.append(K.blob('hump', 'body', 'ms', P(0, 11.0, -4.2), [3.2, 2.0, 2.8], 7, 4))
    out.append(K.tube('neck', 'body', 'ms', [P(0, 9.6, -4.0), P(0, 9.2, -8.4)], [2.9, 2.4], 7))
    # 垂れる苔の毛（脇に房が並ぶ。長さはばらばら）
    lens = (3.6, 4.4, 3.8, 4.6, 4.0, 4.4, 3.6, 4.2, 3.4)
    for s in (-1, 1):
        sd = 'l' if s < 0 else 'r'
        for i, z in enumerate((-6.2, -4.7, -3.1, -1.6, 0.0, 1.6, 3.1, 4.7, 6.2)):
            ln = lens[i if s < 0 else 8 - i]
            w = 4.1 * math.sqrt(max(0.15, 1 - (z / 7.2) ** 2))
            top = P(s * (w - 0.5), 7.4, z)
            out.append(K.tube('fr%d%s' % (i, sd), 'body', 'ms', [top, top + P(s * 0.6, -2.4, 0), top + P(s * 0.8, -2.4 - ln, 0.2)], [1.25, 1.2, 0.7], 4, flat=0.35, up=UX, phase=math.pi / 4))
    # 胸の毛（前へ垂れる）
    out.append(K.tube('bib', 'body', 'ms', [P(0, 7.6, -6.0), P(0, 5.0, -6.8), P(0, 2.8, -6.6)], [2.0, 1.8, 0.0], 5, flat=0.4, up=UX, tip1=True))
    # 革の帯（胴を巻いて籠を留める）
    for i, z in enumerate((-2.2, 2.2)):
        out.append(K.tube('strap%d' % i, 'body', 'le', [P(0, 8.2, z - 0.4), P(0, 8.2, z + 0.4)], [4.15, 4.15], 10, phase=math.pi / 10))
    return out


def head(k):
    v = k['v']
    out = []
    c = P(0, 9.2, -10.2)
    out.append(K.blob('skull', 'head', 'ms', c, [2.5, 2.4, 2.4], 7, 4))
    out.append(K.tube('neckh', 'head', 'ms', [c + P(0, 0.2, 0.6), P(0, 9.4, -7.2)], [2.3, 2.4], 7))
    out.append(K.tube('muzzle', 'head', 'mz', [c + P(0, -0.6, -1.4), c + P(0, -1.2, -3.2), c + P(0, -1.4, -3.7)], [1.7, 1.45, 1.0], 6, flat=0.15, up=UX))
    out.append(K.blob('nose', 'head', 'hf', c + P(0, -0.9, -3.7), [0.9, 0.55, 0.35], 5, 2))
    for s in (-1, 1):
        out.append(K.blob('eye%d' % (s > 0), 'head', 'ey', c + P(s * 1.5, 0.4, -1.95), [0.4, 0.4, 0.3], 4, 2))
    # 目を半分隠す前髪
    out.append(K.tube('forelock', 'head', 'ms', [c + P(0, 2.2, 0.4), c + P(0, 1.6, -2.0), c + P(0, 0.4, -2.6)], [2.3, 2.0, 0.0], 6, flat=0.35, up=UX, tip1=True))
    if v == 'B':  # 短い骨の角（拾った骨を頭に挿す）
        for s in (-1, 1):
            out.append(K.tube('horn%d' % (s > 0), 'head', 'bn', [c + P(s * 1.2, 1.6, 0.2), c + P(s * 2.6, 3.4, 1.4)], [0.4, 0.0], 4, tip1=True))
    for nm in ('ear_l', 'ear_r'):
        e = PIV[nm]
        s = -1 if e[0] < 0 else 1
        out.append(K.tube(nm + '_m', nm, 'ms', [e + P(-s * 0.6, 0, 0), e + P(s * 1.4, -0.6, -0.2), e + P(s * 2.6, -1.8, -0.2)], [0.8, 0.75, 0.0], 5, flat=0.35, up=(0, 1, 0), tip1=True))
    return out


def basket(k):
    v = k['v']
    out = []
    if v == 'C':  # 左右に振り分けの籠（2 つ）と鞍の板
        out.append(K.tube('saddle', 'basket', 'le', [P(0, 11.6, -2.6), P(0, 11.6, 2.6)], [3.0, 3.0], 6, flat=0.25, up=UX))
        for s in (-1, 1):
            sd = 'l' if s < 0 else 'r'
            out.append(K.tube('pannier_' + sd, 'basket', 'wk', [P(s * 4.6, 6.8, 0), P(s * 4.8, 12.6, 0)], [2.0, 2.6], 7, phase=math.pi / 7))
            out.append(K.tube('prim_' + sd, 'basket', 'wk', [P(s * 4.8, 12.4, 0), P(s * 4.8, 13.0, 0)], [2.8, 2.8], 7, phase=math.pi / 7))
            out.append(K.tube('pbone_' + sd, 'basket', 'bn', [P(s * 4.4, 10.0, -1.0), P(s * 6.0, 16.6, 1.0)], [0.45, 0.45], 5))
            out.append(K.blob('pknob_' + sd, 'basket', 'bn', P(s * 6.1, 16.9, 1.0), [0.75, 0.65, 0.65], 4, 2))
        out.append(K.blob('bskull', 'basket', 'bn', P(4.6, 13.6, -0.6), [1.2, 1.1, 1.3], 6, 3))
        return out
    tall = 19.8 if v == 'A' else 21.0
    tilt = P(0.0, 0, 0) if v == 'A' else P(0.8, 0, 0)
    out.append(K.tube('basket', 'basket', 'wk', [P(0, 11.2, 0.4), P(0, 16.0, 0.4) + tilt * 0.5, P(0, tall - 0.6, 0.4) + tilt], [3.0, 3.5, 3.9], 8, phase=math.pi / 8))
    out.append(K.tube('rim', 'basket', 'wk', [P(0, tall - 0.8, 0.4) + tilt, P(0, tall, 0.4) + tilt], [4.2, 4.2], 8, phase=math.pi / 8))
    top = P(0, tall, 0.4) + tilt
    # はみ出る骨: 長い骨 2 本（両端の節）・頭骨・肋の弧
    for i, (a, b) in enumerate(((P(-1.2, -3.0, 0.6), P(-2.8, 4.0, 1.6)), (P(1.4, -3.4, -0.8), P(2.4, 3.0, -2.4)))):
        out.append(K.tube('lbone%d' % i, 'basket', 'bn', [top + a, top + b], [0.45, 0.45], 5))
        out.append(K.blob('knob%d' % i, 'basket', 'bn', top + b, [0.8, 0.7, 0.7], 4, 2))
    out.append(K.blob('bskull', 'basket', 'bn', top + P(0.6, 0.4, 1.0), [1.3, 1.2, 1.4], 6, 3))
    out.append(K.blob('bsock0', 'basket', 'ey', top + P(0.1, 0.5, -0.3), [0.4, 0.4, 0.2], 4, 2))
    out.append(K.blob('bsock1', 'basket', 'ey', top + P(1.1, 0.5, -0.3), [0.4, 0.4, 0.2], 4, 2))
    for i, dz in enumerate((-0.4, 0.6)):
        out.append(K.tube('rib%d' % i, 'basket', 'bn', [top + P(-1.6, -1.0, dz), top + P(-2.4, 1.6, dz + 0.2), top + P(-3.6, 2.0, dz + 0.4)], [0.3, 0.3, 0.2], 4))
    if v == 'B':  # 溢れた骨: 籠の縁から横へ渡る長い骨
        out.append(K.tube('lbone2', 'basket', 'bn', [top + P(-4.6, -1.6, 0.0), top + P(3.6, 0.6, 0.0)], [0.45, 0.45], 5))
        out.append(K.blob('knob2', 'basket', 'bn', top + P(-4.8, -1.7, 0.0), [0.8, 0.7, 0.7], 4, 2))
        out.append(K.blob('knob3', 'basket', 'bn', top + P(3.8, 0.7, 0.0), [0.8, 0.7, 0.7], 4, 2))
    return out


def legs_tail(k):
    out = []
    for nm in ('leg_fl', 'leg_fr', 'leg_bl', 'leg_br'):
        l = PIV[nm]
        out.append(K.tube(nm + '_m', nm, 'ms', [l + P(0, 1.6, 0), l + P(0, -3.0, -0.1), l + P(0, -5.4, -0.1)], [2.1, 1.85, 1.65], 7))
        out.append(K.tube(nm + '_fur', nm, 'ms', [l + P(0, 0.4, 0), l + P(0, -2.6, -0.1), l + P(0, -4.9, -0.1)], [2.5, 2.7, 2.4], 8, phase=math.pi / 8))  # 脚を覆う長い毛
        out.append(K.tube(nm + '_hoof', nm, 'hf', [l + P(0, -5.6, -0.1), l + P(0, -6.6, -0.2), l + P(0, -7.0, -0.25)], [1.7, 1.85, 1.8], 7))
    t = PIV['tail']
    out.append(K.tube('tail_m', 'tail', 'ms', [t + P(0, -0.6, -3.2), t + P(0, -0.2, 0.6), t + P(0, -1.6, 1.6), t + P(0, -3.8, 1.6)], [1.1, 1.4, 1.9, 0.8], 6))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return body(k) + head(k) + basket(k) + legs_tail(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 背の高い籠からはみ出る骨（ラフ）', 'B': 'B 傾いて溢れる籠・頭に挿した骨の角', 'C': 'C 左右に振り分けの籠 2 つ'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', -35, 15)]
    W, H = 280, 280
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
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/bone_hauler_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='bone_hauler')
        print('parts', len(F), 'tris', tri_count(F))
