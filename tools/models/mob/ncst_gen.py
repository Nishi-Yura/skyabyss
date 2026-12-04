# -*- coding: utf-8 -*-
"""網打ち net_caster のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/ncst_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/ncst_gen.py bb <案> <出力.bbmodel> [<段階 0〜2>]
モチーフ（net_caster_final.py）: 灯の島の敵。前の浜の漁師の抜け殻。濡れた網を肩に掛け、頭上で振り回して前の扇へ投げる。
前は -Z、左は -X。まっすぐ立つ痩せた人の殻（流木色の肌・落ちくぼんだ目の穴）・頭の手拭いと後ろの結び目・袖なしの濡れた半纏・
膝までまくった股引と草鞋・胸の前に掛けた大きな網（肩から肩への太い巻き・下へ垂れる網・裾の錘の列・浮き玉）。
段階: 1 歪み = 錘が 2 つ欠ける（絵で割れ目）。2 崩れ = さらに錘と左の浮きが欠け、網の右下が破れる。
網（骨 net）は投げで X 90°・Y 360° 回るので、根は支点を中心にした結び目の塊（どこまで回っても胴の中に半分残る）。
材質: sk 流木の灰の肌 / cf 濡れた藍緑の布 / tw 生成りの手拭い / rp 麻の縄 / nt 網 / pb 鉛の錘 / gs 緑の硝子 / gl 光る浮き玉 / st 草鞋 / dk 髪。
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
SKEL = json.loads((ROOT / 'tools/sources/net_caster_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 15, 0)
PICK_V = 'B'
STAGE = 0
UX = (1, 0, 0)


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def ell(y, rx, rz, cz=0.0, n=12, cx=0.0):
    return [P(cx + rx * math.sin(2 * math.pi * i / n), y, cz - rz * math.cos(2 * math.pi * i / n)) for i in range(n)]


def body(k):
    v = k['v']
    hunch = -0.8 if v == 'C' else 0.0
    out = []
    out.append(K.loft('torso', 'body', 'cf', [ell(11.6, 3.3, 2.0), ell(14.4, 3.4, 2.1), ell(18.4, 3.6, 2.2, -0.1), ell(22.0, 3.9, 2.3, -0.2 + hunch * 0.5), ell(24.2, 2.8, 2.0, -0.3 + hunch)]))
    out.append(K.loft('sash', 'body', 'rp', [ell(14.2, 3.6, 2.3), ell(15.6, 3.65, 2.35)]))
    out.append(K.tube('sash_knot', 'body', 'rp', [P(1.8, 15.0, -2.2), P(2.2, 13.6, -2.6), P(2.4, 12.4, -2.5)], [0.6, 0.5, 0.4], 5, flat=0.5, up=UX))
    # 胸のはだけた肌（半纏の前の合わせの間）
    out.append(K.loft('chest', 'body', 'sk', [ell(17.0, 1.3, 0.3, -2.05), ell(23.2, 1.5, 0.3, -2.15 + hunch * 0.5)]))
    for s in (-1, 1):
        out.append(K.tube('collar%d' % (s > 0), 'body', 'tw', [P(s * 1.6, 23.8, -1.6 + hunch * 0.5), P(s * 1.5, 20.4, -2.3), P(s * 1.2, 16.6, -2.4)], [0.55, 0.5, 0.45], 5, flat=0.5, up=UX))
        # 半纏の裾の垂れ
        out.append(K.tube('hem%d' % (s > 0), 'body', 'cf', [P(s * 2.2, 13.0, 1.4), P(s * 2.4, 10.4, 1.8)], [1.3, 0.9], 5, flat=0.35, up=UX))
    return out


def head(k):
    v = k['v']
    out = []
    out.append(K.tube('neck', 'head', 'sk', [P(0, 23.0, -0.9), P(0, 25.8, -1.2)], [1.1, 1.0], 6))
    out.append(K.blob('skull', 'head', 'sk', P(0, 27.6, -1.2), [2.5, 2.9, 2.6], 8, 5))
    out.append(K.blob('jaw', 'head', 'sk', P(0, 25.6, -2.4), [1.6, 1.0, 1.4], 6, 3))
    # 手拭い（額に巻いた帯）と後ろの結び目・垂れ
    out.append(K.loft('wrap', 'head', 'tw', [ell(28.4, 2.75, 2.85, -1.2, 12), ell(29.9, 2.6, 2.7, -1.2, 12)]))
    out.append(K.blob('wrap_knot', 'head', 'tw', P(0, 29.0, 1.6), [0.9, 0.7, 0.6], 6, 3))
    ln = 3.6 if v != 'A' else 2.6
    for s in (-1, 1):
        out.append(K.tube('wrap_tail%d' % (s > 0), 'head', 'tw', [P(s * 0.4, 29.0, 1.8), P(s * 1.0, 27.4, 2.4), P(s * 1.4, 29.0 - ln, 2.6)], [0.45, 0.4, 0.0], 4, flat=0.35, up=(0, 0, 1), tip1=True))
    out.append(K.blob('hair', 'head', 'dk', P(0, 30.0, -1.0), [2.3, 0.9, 2.4], 8, 3))
    return out


def arms(k):
    out = []
    for bone in ('arm_l', 'arm_r'):
        pv = PIV[bone]
        s = -1 if pv[0] < 0 else 1
        sd = bone[-1]
        # 肩の塊は支点を中心に（腕が頭上へ 150° 上がっても胴の肩に残る）
        out.append(K.blob('shoulder_' + sd, bone, 'cf', pv + P(s * 0.6, -0.4, 0), [1.9, 1.7, 1.8], 8, 4))
        el = P(s * 4.6, 17.8, 0.1)
        out.append(K.tube('upper_' + sd, bone, 'sk', [pv + P(s * 0.8, -1.2, 0), P(s * 4.5, 20.0, 0.0), el], [0.85, 0.75, 0.7], 6))
        out.append(K.blob('elbow_' + sd, bone, 'sk', el, [0.8, 0.8, 0.8], 6, 3))
        out.append(K.tube('fore_' + sd, bone, 'sk', [el, P(s * 4.7, 15.4, -0.2)], [0.7, 0.6], 6))
        out.append(K.tube('cuff_' + sd, bone, 'tw', [P(s * 4.7, 15.9, -0.2), P(s * 4.7, 14.9, -0.2)], [0.8, 0.8], 6))
        out.append(K.blob('hand_' + sd, bone, 'sk', P(s * 4.7, 13.9, -0.3), [0.85, 1.2, 0.9], 6, 3))
    return out


def net(k):
    v, st = k['v'], k['st']
    pv = PIV['net']
    out = []
    # 根: 支点を中心にした縄の結び目（どこまで回っても胴の前に半分埋まる）
    out.append(K.blob('net_knot', 'net', 'rp', pv + P(0, 0, 0.3), [1.8, 1.6, 1.6], 8, 4))
    # 肩から肩への太い巻き（首の前を回って後ろへ）
    cw = 1.0 if v != 'C' else 1.25
    out.append(K.tube('coil', 'net', 'rp', [P(-4.6, 21.2, 1.6), P(-4.2, 22.6, -1.6), P(-2.2, 22.0, -3.2), P(0, 21.6, -3.6), P(2.2, 22.0, -3.2), P(4.2, 22.6, -1.6), P(4.6, 21.2, 1.6)],
                       [1.0 * cw, 1.1 * cw, 1.1 * cw, 1.15 * cw, 1.1 * cw, 1.1 * cw, 1.0 * cw], 7))
    out.append(K.tube('coil_back', 'net', 'rp', [P(4.6, 21.2, 1.6), P(2.4, 20.4, 2.8), P(-2.4, 20.4, 2.8), P(-4.6, 21.2, 1.6)], [0.9 * cw, 0.85 * cw, 0.85 * cw, 0.9 * cw], 6))
    # 垂れる網: 巻きの下で絞られ、下へ広がる薄い幕（前へ少し膨らむ）
    big = 1.15 if v == 'B' else 1.0
    bot = 10.6 if v != 'B' else 9.0
    ys = [20.8, 18.0, 15.0, 12.4, bot]
    rows = []
    for i, y in enumerate(ys):
        t = i / (len(ys) - 1)
        w = (2.6 + 3.4 * t) * big
        cz = -3.9 - 1.6 * t - (0.6 * math.sin(math.pi * t))
        rows.append([P(w * math.sin(a), y, cz - 0.28 * math.cos(a)) for a in np.linspace(-math.pi / 2, 3 * math.pi / 2, 13)[:-1]])
    out.append(K.loft('net_front', 'net', 'nt', rows))
    # 裾の縄と錘の列
    wb = (2.6 + 3.4) * big
    czb = -3.9 - 1.6
    out.append(K.tube('net_hem', 'net', 'rp', [P(-wb, bot, czb), P(-wb * 0.5, bot - 0.15, czb - 0.15), P(0, bot - 0.2, czb - 0.2), P(wb * 0.5, bot - 0.15, czb - 0.15), P(wb, bot, czb)], 0.32, 5))
    xs = [-1.0, -0.6, -0.2, 0.2, 0.6, 1.0]
    drop = {1: (1, 4), 2: (1, 4, 3, 5)}.get(st, ())
    for i, f in enumerate(xs):
        if i in drop:
            continue
        x = f * wb * 0.92
        out.append(K.blob('sinker%d' % i, 'net', 'pb', P(x, bot - 0.75, czb - 0.15 * (1 - abs(f))), [0.55, 0.75, 0.55], 6, 3))
    # 浮き玉: 真ん中の大きな光る玉（縄の帯を巻く）と、左の緑の硝子
    fb = 1.7 if v != 'A' else 1.4
    fc = P(0, 15.2, -6.6 - (fb - 1.4))
    out.append(K.blob('float_big', 'net', 'gl', fc, [fb, fb, fb], 8, 5))
    out.append(K.loft('float_band', 'net', 'rp', [[fc + P(0, (fb + 0.12) * math.cos(a), (fb + 0.12) * math.sin(a)) + P(-0.3, 0, 0) for a in np.linspace(0, 2 * math.pi, 11)[:-1]],
                                                  [fc + P(0, (fb + 0.12) * math.cos(a), (fb + 0.12) * math.sin(a)) + P(0.3, 0, 0) for a in np.linspace(0, 2 * math.pi, 11)[:-1]]]))
    if st < 2:
        out.append(K.blob('float_l', 'net', 'gs', P(-3.8, 16.6, -5.9), [0.9, 0.9, 0.9], 6, 4))
    if v == 'C':
        out.append(K.blob('float_r', 'net', 'gs', P(3.4, 13.2, -6.2), [0.8, 0.8, 0.8], 6, 4))
    return out


def legs(k):
    out = []
    for bone in ('leg_l', 'leg_r'):
        pv = PIV[bone]
        s = -1 if pv[0] < 0 else 1
        sd = bone[-1]
        # 股引（膝までまくった太めの布）と骨ばった脛・草鞋
        out.append(K.tube('trouser_' + sd, bone, 'cf', [P(s * 1.5, 13.2, 0.0), P(s * 1.6, 10.0, -0.1), P(s * 1.65, 7.6, -0.1)], [1.55, 1.45, 1.5], 7))
        out.append(K.loft('cuff_' + sd, bone, 'cf', [ell(6.8, 1.75, 1.75, -0.1, 8, s * 1.65), ell(7.9, 1.7, 1.7, -0.1, 8, s * 1.65)]))
        out.append(K.tube('shin_' + sd, bone, 'sk', [P(s * 1.65, 7.4, -0.1), P(s * 1.6, 3.6, 0.0), P(s * 1.55, 1.2, 0.1)], [0.85, 0.7, 0.62], 6))
        out.append(K.blob('sandal_' + sd, bone, 'st', P(s * 1.6, 0.45, -0.6), [1.2, 0.45, 1.9], 7, 3, fn=lambda p, d: P(p[0], max(p[1], 0.0), p[2])))
        out.append(K.tube('strap_' + sd, bone, 'rp', [P(s * 0.6, 0.9, -1.4), P(s * 1.6, 1.6, -0.6), P(s * 2.6, 0.9, -1.4)], 0.22, 4))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=STAGE if st is None else st)
    return body(k) + head(k) + arms(k) + net(k) + legs(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 網を胸に掛けた漁師（ラフ）', 'B': 'B 網を膝まで垂らし浮き玉を大きく', 'C': 'C 猫背・太い巻き・浮き 2 つ'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', -35, 15)]
    W, H = 300, 300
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
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/net_caster_mesh_sil_1204.png'))
    elif cmd == 'bb':
        STAGE = int(sys.argv[4]) if len(sys.argv) > 4 else 0
        F = build(sys.argv[2], STAGE)
        K.to_bb(F, skeleton(), sys.argv[3], name='net_caster')
        print('parts', len(F), 'tris', tri_count(F))
