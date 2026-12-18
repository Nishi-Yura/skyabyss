# -*- coding: utf-8 -*-
"""前の私の影 past_shadow のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/psha_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/psha_gen.py bb <案> <出力.bbmodel>
モチーフ（past_shadow_final.py）: 深みの敵。人の歩いた道を 3 秒遅れでなぞり、殴られると鏡のように殴り返す。
前は +Z（mirror で arm_r が X +110 に上がる）。右手は -X。人と同じ比率の痩せた影で、腕だけ長く手先が膝まで垂れる。
頭から肩へ濡れて垂れた髪の房・首に千切れた赤い襟巻き（背 = -Z へ流れる）・足もとは溶けて広がる水たまり（両足の溶けた裾）。
脚は root の子（胴が回っても脚は残る）。腿の付け根は胴の腰の中へ差し込む。
材質: sh 墨の青黒の体 / hr 髪（体より暗い）/ sc 色の抜けた赤い襟巻き / pd 水たまり / dp 光る滴。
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
SKEL = json.loads((ROOT / 'tools/sources/past_shadow_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 14, 0)
PICK_V = 'D'
STAGE = 0
UX = (1, 0, 0)


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def ell(y, rx, rz, cz=0.0, n=12, cx=0.0):
    return [P(cx + rx * math.sin(2 * math.pi * i / n), y, cz + rz * math.cos(2 * math.pi * i / n)) for i in range(n)]


def body(k):
    v = k['v']
    hz = -0.7 if v != 'A' else 0.0  # 猫背: 胸から上を前（+Z）へ
    out = []
    out.append(K.loft('torso', 'body', 'sh', [ell(10.8, 2.6, 1.5), ell(13.0, 2.9, 1.7), ell(16.2, 2.6, 1.6, 0.1 - hz * 0.3), ell(19.6, 3.2, 1.8, 0.2 - hz * 0.7), ell(21.8, 3.6, 1.8, 0.2 - hz),
                                               ell(23.0, 2.2, 1.4, 0.2 - hz)]))
    # 襟巻き: 首を回る輪と、背へ流れる千切れた 2 本
    out.append(K.loft('scarf', 'body', 'sc', [ell(21.9, 2.5, 2.0, 0.2 - hz, 10), ell(23.4, 2.0, 1.75, 0.2 - hz, 10)]))
    ln = 1.0 if v == 'A' else 1.45
    for j, (x, l) in enumerate(((0.8, 6.0), (-0.6, 4.2))):
        z0 = 0.2 - hz - 1.6
        out.append(K.tube('scarf_tail%d' % j, 'body', 'sc', [P(x, 22.4, z0 + 0.3), P(x + 0.3, 21.0, z0 - 1.2), P(x + 0.6, 22.4 - l * ln * 0.6, z0 - 2.0 - l * ln * 0.2), P(x + 0.4, 22.4 - l * ln, z0 - 2.4 - l * ln * 0.3)],
                           [0.95, 0.9, 0.75, 0.0], 4, flat=0.3, up=UX, tip1=True))
    if v in ('C', 'D'):
        for j, a in enumerate((20, 80, 140, 200, 260, 320)):
            t = math.radians(a)
            d = P(math.sin(t), 0, math.cos(t))
            top = P(0, 11.4, 0) + P(d[0] * 2.5, 0, d[2] * 1.4)
            L = (3.6, 5.0, 2.8, 4.4, 3.2, 5.4)[j]
            out.append(K.tube('ooze%d' % j, 'body', 'sh', [top + P(0, 0.8, 0), top + P(0, -L * 0.5, 0) + d * 0.2, top + P(0, -L, 0) + d * 0.3], [0.7, 0.55, 0.0], 4, flat=0.5, up=tuple(np.cross(d, P(0, 1, 0))), tip1=True))
    return out


def head(k):
    v = k['v']
    hz = -0.7 if v != 'A' else 0.0
    out = []
    droop = v != 'A'
    c = P(0, 25.9, 1.1 - hz) if droop else P(0, 26.4, 0.3 - hz)
    out.append(K.tube('neck', 'head', 'sh', [P(0, 22.4, 0.2 - hz), c + P(0, -1.6, -0.6)], [1.0, 0.95], 6))
    out.append(K.blob('skull', 'head', 'sh', c, [2.3, 2.7, 2.4], 8, 5))
    # 濡れて垂れた髪: 頭の帽と、顔の脇と背へ垂れる房（顔の前は開ける）
    out.append(K.blob('hair_cap', 'head', 'hr', c + P(0, 0.6, -0.25), [2.55, 2.4, 2.6], 8, 4, fn=lambda p, d: P(p[0], max(p[1], c[1] - 0.2 + (0.0 if d[2] < 0.3 else 1.4)), p[2])))
    lh = 1.0 if v == 'A' else 1.5
    hs = [(-150, 4.6), (-110, 5.4), (-60, 4.0), (60, 4.0), (110, 5.4), (150, 4.6), (180, 6.0)]
    if droop:  # 顔の前に垂れる濡れた髪の簾（顔は隙間から少しだけ見える）
        hs += [(-25, 5.2), (10, 6.4), (35, 4.6)]
    for j, (a, l) in enumerate(hs):
        t = math.radians(a)
        d = P(math.sin(t), 0, math.cos(t))
        top = c + d * 2.2 + P(0, 0.6, 0)
        L = l * lh
        out.append(K.tube('strand%d' % j, 'head', 'hr', [top, top + d * 0.5 + P(0, -L * 0.5, 0), top + d * 0.7 + P(0, -L, 0)], [0.7, 0.6, 0.0], 4, flat=0.4, up=tuple(np.cross(d, P(0, 1, 0))), tip1=True))
    return out


def arms(k):
    v = k['v']
    out = []
    long_ = 1.0 if v == 'A' else 1.15
    for bone in ('arm_l', 'arm_r'):
        pv = PIV[bone]
        s = 1 if pv[0] > 0 else -1
        sd = bone[-1]
        out.append(K.blob('shoulder_' + sd, bone, 'sh', pv + P(s * 0.3, -0.3, 0.1), [1.3, 1.3, 1.3], 7, 3))
        fw = 0.0 if v == 'A' else 0.9  # 猫背の腕は少し前へ垂れる
        el = P(s * 4.0, 21.0 - 6.0 * long_, 0.2 + fw * 0.5)
        wr = P(s * 4.3, 21.0 - 11.4 * long_, 0.5 + fw * 1.2)
        out.append(K.tube('upper_' + sd, bone, 'sh', [pv + P(s * 0.3, 0, 0.1), P(s * 3.8, 18.6, 0.15), el], [0.8, 0.7, 0.6], 6))
        out.append(K.tube('fore_' + sd, bone, 'sh', [el, wr], [0.6, 0.45], 6))
        out.append(K.blob('hand_' + sd, bone, 'sh', wr + P(0, -0.7, 0.1), [0.65, 1.0, 0.75], 6, 3))
        tip_y = wr[1] - 1.2
        for j, dz in enumerate((-0.4, 0.0, 0.4)):
            L = (1.6 if v == 'A' else 2.4) * (1.0 if j == 1 else 0.8)
            out.append(K.tube('finger%d_%s' % (j, sd), bone, 'sh', [P(wr[0], tip_y + 0.4, wr[2] + dz), P(wr[0] + s * 0.1, tip_y - L, wr[2] + dz * 1.4 + 0.2)], [0.24, 0.0], 4, tip1=True))
        # 指先から落ちる滴（光る）
        out.append(K.blob('drip_' + sd, bone, 'dp', P(wr[0] + s * 0.1, tip_y - (2.2 if v == 'A' else 3.1) - 0.5, wr[2] + 0.2), [0.3, 0.45, 0.3], 5, 3))
    return out


def legs(k):
    v = k['v']
    out = []
    for bone in ('leg_l', 'leg_r'):
        pv = PIV[bone]
        s = 1 if pv[0] > 0 else -1
        sd = bone[-1]
        # 腿の付け根は腰の中（支点より上まで）
        out.append(K.tube('thigh_' + sd, bone, 'sh', [P(s * 1.3, 13.6, 0.0), P(s * 1.5, 7.2, 0.15)], [1.25, 0.95], 6))
        out.append(K.tube('shin_' + sd, bone, 'sh', [P(s * 1.5, 7.4, 0.15), P(s * 1.6, 2.0, 0.0)], [0.9, 0.75], 6))
        # 溶けて広がる足もと: 平たい不揃いの水たまり
        rr = 3.3 if v != 'A' else 2.1
        rng = np.random.RandomState(3 if s > 0 else 7)
        kk = rng.uniform(0.75, 1.25, 12)
        c = P(s * 1.8, 0.2, 0.4)

        def fn(p, d, c=c, kk=kk):
            a = math.atan2(d[2], d[0])
            q = c + (p - c) * kk[int((a + math.pi) / (2 * math.pi) * 12) % 12]
            return P(q[0], max(p[1], 0.0), q[2])
        out.append(K.blob('puddle_' + sd, bone, 'pd', c, [rr, 0.35, rr * 0.9], 10, 3, fn=fn))
        out.append(K.tube('melt_' + sd, bone, 'sh', [P(s * 1.6, 2.4, 0.0), P(s * 1.7, 0.4, 0.2)], [0.8, 1.4], 6))
    return out


def smear(k):
    """D: 3 秒遅れの残像。頭・肩・肘・腰から背（-Z）へ引きずる薄い縦の帯（先ほど細く、段ちがいの長さ）。"""
    if k['v'] != 'D':
        return []
    out = []
    hz = -0.7
    c = P(0, 25.9, 1.1 - hz)
    spots = [('head', c + P(0.6, 0.6, -1.6), 7.5, 0.0), ('head', c + P(-0.9, -0.8, -1.4), 5.5, 0.3)]
    for bone in ('arm_l', 'arm_r'):
        pv = PIV[bone]
        s = 1 if pv[0] > 0 else -1
        spots.append((bone, pv + P(s * 0.6, -0.2, -0.8), 6.5 if s > 0 else 8.5, 0.2))
        spots.append((bone, P(s * 4.0, 21.0 - 6.9, -0.2), 5.0 if s > 0 else 6.0, 0.4))
    spots.append(('body', P(1.6, 13.6, -1.2), 6.0, 0.5))
    spots.append(('body', P(-1.9, 17.4, -1.4), 7.0, 0.1))
    for j, (bone, a, L, dy) in enumerate(spots):
        # 先を尖らせず、高さを保ったまま薄くちぎれる帯（棘に見えないように）
        out.append(K.tube('smear%d' % j, bone, 'sm', [a + P(0, 0, 0.8), a + P(0, -dy * 0.3, -L * 0.5), a + P(0, -dy, -L)], [1.25, 1.05, 0.75], 4, flat=0.14, up=(0, 1, 0)))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return body(k) + head(k) + arms(k) + legs(k) + smear(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'D': 'D C に 3 秒遅れの残像の帯（頭・肩・肘・腰から背へ）', 'A': 'A 痩せた影（ラフ）', 'B': 'B 猫背・うなだれた頭・顔に髪の簾・長い腕', 'C': 'C B に腰から垂れる溶けた筋'}


def sil_sheet(out):
    views = [('前', 180, 5), ('横', 90, 5), ('斜め', 215, 15)]
    W, H = 300, 300
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('CD'):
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
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/past_shadow_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='past_shadow')
        print('parts', len(F), 'tris', tri_count(F))
