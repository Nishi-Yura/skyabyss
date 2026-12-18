# -*- coding: utf-8 -*-
"""骨鳥 bone_gull のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/bgull_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/bgull_gen.py bb <案> <出力.bbmodel>
モチーフ（bone_gull_final.py）: 岩鯨の弱い飛ぶ敵。鳴いて急降下する。鴎の骨: あばらの籠の胴と背骨の稜、頭骨と長い嘴（先が鉤、下の嘴は顎の骨 jaw）、
翼は骨の腕にぼろぼろに残った白い羽。鴎らしさは翼の先の黒い羽と嘴の赤い点で出す。尾は短い扇の羽。光るのは眼窩の奥の小さな青白い点だけ。
前は -Z、wing_l は -X 側。骨は今の geo のまま（root > body > head > jaw / wing_l / wing_r / tail）。描画は 1.6 倍。
材質: bn 骨 / fw 白い羽（先の黒は絵） / bk 嘴 / dk 眼窩 / gl 目の点。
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
SKEL = json.loads((ROOT / 'tools/sources/bone_gull_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 3, 0)
PICK_V = 'D'
STAGE = 0
UZ = (0, 0, 1)
UX = (1, 0, 0)


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def body(k):
    v = k['v']
    out = []
    # 背骨（首の付け根から尾へ）と、背の稜（C は高い骨の棘）
    out.append(K.tube('spine', 'body', 'bn', [P(0, 3.9, -2.6), P(0, 4.1, 0.2), P(0, 3.6, 2.8), P(0, 2.8, 3.6)], [0.4, 0.42, 0.38, 0.3], 5))
    n = 5 if v == 'C' else 3
    for i in range(n):
        z = -1.8 + i * (4.0 / (n - 1))
        h = 1.4 if v == 'C' else 0.7
        out.append(K.tube('ridge%d' % i, 'body', 'bn', [P(0, 3.9, z), P(0, 3.9 + h, z + 0.5)], [0.3, 0.0], 4, tip1=True, flat=0.5, up=UX))
    # 胸の竜骨（前下へ張り出す）
    out.append(K.tube('keel', 'body', 'bn', [P(0, 1.4, -2.2), P(0, 0.6, -0.6), P(0, 1.2, 1.6)], [0.25, 0.35, 0.2], 4, flat=0.4, up=UX))
    # あばら: 背骨から竜骨へ回る 4 対の弧
    for i, z in enumerate((-1.9, -0.8, 0.3, 1.4)):
        w = 1.35 - abs(z + 0.3) * 0.12
        for s in (-1, 1):
            pts = [P(0, 3.8, z), P(s * w, 3.4, z + 0.1), P(s * w * 1.05, 2.0, z + 0.2), P(s * w * 0.6, 1.0, z + 0.1), P(0, 0.8 + abs(z) * 0.2, z)]
            out.append(K.tube('rib%d%s' % (i, 'l' if s < 0 else 'r'), 'body', 'bn', pts, [0.2] * 5, 4, phase=math.pi / 4))
    # 肩の骨: 烏口骨（竜骨から肩へ）と肩甲骨（肩から背へ）。翼の付け根を受ける
    for s in (-1, 1):
        sd = 'l' if s < 0 else 'r'
        sh = P(s * 1.6, 3.0, -0.5)
        out.append(K.tube('cora_' + sd, 'body', 'bn', [P(0, 1.2, -1.9), sh + P(s * 0.25, 0.05, 0)], [0.28, 0.48], 5))
        out.append(K.tube('scap_' + sd, 'body', 'bn', [sh + P(s * 0.1, 0.2, 0), P(s * 0.7, 3.8, 1.8)], [0.42, 0.18], 4))
    # 骨盤（尾の付け根）
    out.append(K.blob('pelvis', 'body', 'bn', P(0, 2.9, 2.6), [1.1, 0.6, 0.9], 5, 3))
    # 首の骨（頭の骨へ埋まる）
    out.append(K.tube('neck', 'body', 'bn', [P(0, 3.7, -2.2), P(0, 3.9, -3.4)], [0.5, 0.45], 5))
    if v == 'D':  # 岩鯨の背で育った印: 骨に付いた藤壺（竜骨・骨盤）
        for i, (q, r) in enumerate(((P(0.3, 0.75, -0.6), 0.42), (P(0.5, 3.35, 2.9), 0.36))):
            out.append(K.tube('barn%d' % i, 'body', 'ba', [q, q + P(0, -0.5 if i < 1 else 0.5, 0)], [r, r * 0.6], 5))
    return out


def head(k):
    v = k['v']
    out = []
    c = P(0, 3.8, -3.6)
    out.append(K.blob('skull', 'head', 'bn', c, [1.2, 1.0, 1.4], 7, 4))
    if v == 'D':  # 眼窩の上の眉の骨（鋭い目つき）と、頭骨の藤壺
        for s in (-1, 1):
            out.append(K.tube('brow_' + ('l' if s < 0 else 'r'), 'head', 'bn', [c + P(s * 0.4, 0.75, 0.2), c + P(s * 1.05, 0.62, -0.5), c + P(s * 1.0, 0.45, -0.95)], [0.3, 0.26, 0.12], 4))
        out.append(K.tube('barn3', 'head', 'ba', [c + P(-0.3, 0.85, 0.6), c + P(-0.35, 1.35, 0.7)], [0.36, 0.22], 5))
    for s in (-1, 1):
        sd = 'l' if s < 0 else 'r'
        out.append(K.blob('socket_' + sd, 'head', 'dk', c + P(s * 0.85, 0.2, -0.4), [0.36, 0.4, 0.42], 5, 3))
        out.append(K.blob('eye_' + sd, 'head', 'gl', c + P(s * 1.05, 0.2, -0.45), [0.16, 0.2, 0.2], 4, 2))
    out.append(K.tube('neckh', 'head', 'bn', [c + P(0, 0.0, 0.4), P(0, 3.95, -1.6)], [0.5, 0.42], 5))  # 首の骨（胴の背骨へ埋まる）
    bl = 1.25 if v == 'C' else 1.0
    t0 = c + P(0, 0.0, -1.0)
    tip = c + P(0, -0.2, -4.4 * bl)
    out.append(K.tube('beak', 'head', 'bk', [t0, c + P(0, 0.05, -2.6 * bl), tip, tip + P(0, -0.75, -0.25)], [0.6, 0.42, 0.28, 0.0], 5, flat=0.75, up=UX, tip1=True))
    # 下の嘴（顎の骨 jaw）
    j = PIV['jaw']
    out.append(K.tube('jaw_bone', 'jaw', 'bk', [c + P(0, -0.6, -0.6), j + P(0, -0.3, 0.2), j + P(0, -0.35, -1.9 * bl)], [0.45, 0.32, 0.12], 5, flat=0.6, up=UX))
    return out


def wings(k):
    v = k['v']
    out = []
    for bone in ('wing_l', 'wing_r'):
        w = PIV[bone]
        s = -1 if w[0] < 0 else 1
        sd = '_l' if s < 0 else '_r'
        sw = 1.6 if v in ('B', 'D') else 0.0  # B は肘から先を後ろへ掃く（鴎の M 字）
        sh = w + P(s * 0.2, 0.2, 0.0)
        el = w + P(s * 3.6, 0.6, -0.6)
        wr = w + P(s * 7.2, 0.4, 0.2 + sw)
        tp = w + P(s * 10.0, 0.1, 0.8 + sw * 1.8)
        out.append(K.tube('hum' + sd, bone, 'bn', [P(s * 0.1, 3.95, -0.5), sh, el], [0.36, 0.42, 0.32], 5))  # 背骨の中から肩・肘へ
        out.append(K.blob('elbow' + sd, bone, 'bn', el, [0.42, 0.38, 0.42], 4, 2))
        out.append(K.tube('fore' + sd, bone, 'bn', [el, wr], [0.3, 0.26], 5))
        out.append(K.blob('wrist' + sd, bone, 'bn', wr, [0.36, 0.32, 0.36], 4, 2))
        out.append(K.tube('hand' + sd, bone, 'bn', [wr, tp], [0.24, 0.0], 4, tip1=True))
        # 残った羽: 骨の腕の後ろへ垂れる板。間がところどころ欠ける
        if v == 'C':
            keep = (0, 2, 5, 6, 7)
        else:
            keep = {'B': (0, 1, 2, 3, 4, 5, 6, 7, 8), 'D': (0, 1, 2, 3, 5, 6, 7, 8)}.get(v, (0, 1, 3, 4, 6, 7, 8))
        n = 9
        for i in range(n):
            if i not in keep:
                continue
            t = i / (n - 1)
            if t < 0.4:
                base = sh + (el - sh) * (t / 0.4)
            elif t < 0.8:
                base = el + (wr - el) * ((t - 0.4) / 0.4)
            else:
                base = wr + (tp - wr) * ((t - 0.8) / 0.2) * 0.8
            ln = 2.2 + t * 2.6
            ang = t * 0.9
            tip = base + P(s * math.sin(ang) * ln * 0.6, -0.15, math.cos(ang) * ln)
            wid = {'C': 0.6, 'D': 1.0}.get(v, 0.85)
            if v == 'D':
                ln = ln * 1.15
            # 羽の先を少し千切る（i ごとに長さを変える）
            if i % 3 == 1:
                tip = base + (tip - base) * 0.72
            out.append(K.tube('fth%d%s' % (i, sd), bone, 'fw', [base, (base + tip) / 2, tip], [wid, wid * 0.95, 0.0], 4, flat=0.22, up=UZ, tip1=True))
        if v == 'D':  # 雨覆い: 腕の骨にかぶさる短い羽の列（風切りの根を隠し、翼の形を作る）。1 枚おきに千切れる
            for i in range(6):
                t = 0.08 + i * 0.14
                base = (sh + (el - sh) * (t / 0.4)) if t < 0.4 else (el + (wr - el) * ((t - 0.4) / 0.4))
                base = base + P(0, 0.22, 0.1)
                ln = 1.5 + t * 0.8 - (0.5 if i % 2 else 0.0)
                tip = base + P(s * math.sin(t * 0.8) * ln * 0.5, -0.05, math.cos(t * 0.8) * ln)
                out.append(K.tube('cov%d%s' % (i, sd), bone, 'fw', [base, (base + tip) / 2, tip], [0.8, 0.75, 0.0], 4, flat=0.22, up=UZ, tip1=True))
    return out


def tail(k):
    v = k['v']
    out = []
    t = PIV['tail']
    n = 3 if v == 'C' else 5
    for i in range(n):
        a = (i - (n - 1) / 2) * 0.35
        ln = 3.2 - abs(i - (n - 1) / 2) * 0.4
        base = t + P(0, 0.4, -0.2)
        tip = base + P(math.sin(a) * ln, -0.2, math.cos(a) * ln)
        out.append(K.tube('tf%d' % i, 'tail', 'fw', [base, (base + tip) / 2, tip], [0.45, 0.5, 0.0], 4, flat=0.22, up=UX, tip1=True))
    out.append(K.tube('pygo', 'tail', 'bn', [t + P(0, 0.6, -0.8), t + P(0, 0.4, 0.8)], [0.35, 0.25], 4))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return body(k) + head(k) + wings(k) + tail(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 真っすぐ広げた骨の翼・欠けた羽', 'B': 'B 肘から後ろへ掃く M 字の翼', 'C': 'C 羽の少ない骨の翼・背に棘・長い嘴', 'D': 'D M 字の翼に雨覆いの列・眉の骨・骨に藤壺'}


def sil_sheet(out):
    views = [('上', 0, 70), ('前', 0, 0), ('斜め', -35, 20)]
    W, H = 300, 240
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('BD'):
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
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/bone_gull_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='bone_gull')
        print('parts', len(F), 'tris', tri_count(F))
