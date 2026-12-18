# -*- coding: utf-8 -*-
"""焼けた羽守 scorched_warden のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/swrd_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/swrd_gen.py bb <案> <出力.bbmodel>
モチーフ（scorched_warden_final.py）: 雷翼の土地の焼けた見張り塔の頂の主（名づき）。羽守の変種で、塔の柱の雷に焼かれ続けた番人。
雷の輪（外套を開いて身を沈める）・外套の跳躍・鉤槍の薙ぎ（鉤槍は別の模型。右の拳 = 骨 socket_main）。
座標: geo は root が 180° 回り、前が +Z。ここでは前 -Z（設計の向き）で組み、最後に z を返す（flip_z）。x はそのまま（右腕 = -X）。
形: 羽守より大きな焦げた鷲兜（冠羽は左 = +X だけ大きく残り、右は焼け落ちた根もと・頂の避雷針は熱で横へ曲がる）・
右肩だけ重い焦げた肩当てと逆立つ焼けた羽の房（左肩は小さな鉄の当て）・外套は 2 枚（骨 cloak_l は -X 側で長く、cloak_r は +X 側で膝の上で焼け切れる）。
裾は焦げて裂けた羽（骨 sw_feath_cloak_*。12/04 に支点を体の後ろへ直した）。
関節: 外套の留め金の玉は支点に置いて背の板に埋める。裾の羽の根は外套の板の下に深く差す。
材質: cu 焦げた銅 / ch 炭の黒の衣 / fe 灰の羽 / ir 黒い鉄 / bn 爪の白。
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
SKEL = json.loads((ROOT / 'tools/sources/scorched_warden_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 20, 0)
PICK_V = 'C'
STAGE = 0
UX = np.array((1.0, 0.0, 0.0))
UY = np.array((0.0, 1.0, 0.0))
UZ = np.array((0.0, 0.0, 1.0))


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(b['pivot'][0], b['pivot'][1], -b['pivot'][2]) for b in SKEL['c0']['bones']}   # 設計の向き（前 -Z）


def ell(y, rx, rz, cz=0.0, n=12, cx=0.0):
    return [P(cx + rx * math.sin(2 * math.pi * i / n), y, cz - rz * math.cos(2 * math.pi * i / n)) for i in range(n)]


def body(k):
    out = []
    out.append(K.loft('breast', 'body', 'cu', [ell(14.6, 4.0, 2.7, 0.0), ell(17.4, 4.4, 3.1, -0.3), ell(21.0, 5.0, 3.4, -0.4),
                                               ell(24.0, 5.2, 3.3, -0.2), ell(25.4, 4.2, 2.9, 0.0), ell(26.2, 2.4, 2.2, 0.0)]))
    out.append(K.loft('hips', 'body', 'ch', [ell(15.0, 4.1, 2.8), ell(12.6, 4.5, 3.0), ell(10.2, 4.7, 3.1)]))
    out.append(K.loft('belt', 'body', 'ir', [ell(14.2, 4.5, 3.2), ell(15.6, 4.4, 3.1)]))
    # 前の草摺（右だけ銅の板が残る）と後ろの垂れ
    out.append(K.tube('tasset_r', 'body', 'cu', [P(-2.6, 14.0, -3.2), P(-2.9, 10.6, -3.9), P(-3.0, 8.2, -4.2)], [2.0, 2.1, 1.9], 4, flat=0.22, phase=math.pi / 4, up=UX))
    out.append(K.tube('tasset_b', 'body', 'ch', [P(0, 14.0, 3.1), P(0, 10.8, 3.7), P(0, 8.0, 4.2)], [3.6, 3.8, 3.6], 4, flat=0.15, phase=math.pi / 4, up=UX))
    return out


def head(k):
    v = k['v']
    pv = PIV['head']
    S = 1.0 if v == 'A' else 1.15
    out = [K.tube('neck', 'head', 'ch', [pv + P(0, -1.4, 0.2), pv + P(0, 2.6, 0)], [1.8, 1.7], 7)]
    hc = P(0, 30.6, -0.2)
    out.append(K.blob('helm', 'head', 'cu', hc, [4.4 * S, 4.6, 4.6], 11, 6))
    out.append(K.tube('brow', 'head', 'cu', [P(-4.6, 33.4, -3.4), P(0, 34.4, -5.2), P(4.6, 33.4, -3.4)], [0.9, 1.1, 0.9], 5))
    # 鷲の嘴: 前へ出て先が下へ鉤に曲がる
    out.append(K.tube('beak', 'head', 'cu', [P(0, 33.0, -3.6), P(0, 32.8, -7.6), P(0, 31.4, -10.2), P(0, 28.6, -10.6)], [1.9, 1.6, 1.0, 0.0], 6, flat=0.75, up=UX, tip1=True))
    for s in (1, -1):
        out.append(K.tube('cheek_' + ('l' if s > 0 else 'r'), 'head', 'cu', [P(s * 3.8, 32.0, -2.6), P(s * 4.2, 28.4, -3.6), P(s * 3.4, 26.0, -4.2)], [1.2, 1.1, 0.6], 4, flat=0.4, phase=math.pi / 4, up=(0, 0, 1)))
    # 左 (+X) の大きな冠羽の扇、右 (-X) は焼け落ちた根もと
    n = 3 if v == 'A' else 4
    for j in range(n):
        b = P(2.2 + 0.9 * j, 33.0 + 0.4 * j, 1.0)
        L = (8.0 - 1.2 * j) * S
        out.append(K.tube('crest%d' % j, 'head', 'fe', [b, b + P(0.8 + 0.4 * j, L * 0.55, L * 0.35), b + P(1.4 + 0.8 * j, L * 0.9, L * 0.95)], [1.0, 1.4, 0.0], 4, flat=0.16, up=UX, tip1=True))
    for j in range(3):
        b = P(-2.2 - 0.9 * j, 33.0 + 0.3 * j, 0.6 + 0.6 * j)
        out.append(K.tube('stub%d' % j, 'head', 'ch', [b, b + P(-0.6, 2.0 - 0.4 * j, 1.6)], [0.8, 0.5], 4))
    # 避雷針: 頂から立ち、熱で右へ曲がる
    R = 1.0 if v != 'C' else 1.3
    top = hc + P(0, 4.5, 0)
    out.append(K.tube('rod', 'head', 'ir', [top + P(0, -0.8, 0), top + P(0, 4.2, 0.3), top + P(-1.4 * R, 5.8, 0.4), top + P(-3.8 * R, 6.4, 0.5)], [0.6, 0.55, 0.5, 0.42], 5))
    out.append(K.blob('rod_drip', 'head', 'ir', top + P(-3.9 * R, 5.9, 0.5), [0.6, 0.9, 0.6], 5, 3))
    return out


def arms(k):
    v = k['v']
    out = []
    # 右腕（-X）: 重い焦げた肩当て 3 段と逆立つ焼けた羽の房
    pv = PIV['arm_r']
    el = PIV['forearm_r']
    out.append(K.blob('shoulder_r', 'arm_r', 'ch', pv, [1.9, 1.9, 1.9], 7, 3))
    out.append(K.tube('upper_r', 'arm_r', 'ch', [pv + P(-0.6, -1.0, 0), el], [1.7, 1.5], 7))
    tilt = lambda p, d, x0=pv[0], y0=pv[1]: P(p[0], p[1] - 0.5 * max(0.0, -(p[0] - x0)), p[2])
    nt = 2 if v == 'A' else 3
    for j in range(nt):
        out.append(K.blob('pauldron%d' % j, 'arm_r', 'cu', pv + P(-1.2 - 0.9 * j, 1.2 - 1.5 * j, 0), [3.8 - 0.4 * j, 1.3, 3.4 - 0.3 * j], 9, 4, fn=tilt))
    nf = 4 if v == 'A' else 6
    for j in range(nf):
        a = math.radians(-50 + 100 * j / max(1, nf - 1))
        b = pv + P(-2.0, 2.0, 1.6 * math.sin(a))
        L = 6.0 if v == 'A' else 7.5
        out.append(K.tube('plume%d' % j, 'arm_r', 'fe', [b, b + P(-L * 0.35, L * 0.6, L * 0.25 * math.sin(a)), b + P(-L * 0.55, L, L * 0.45 * math.sin(a))], [0.9, 1.1, 0.0], 4, flat=0.18, up=UX, tip1=True))
    fa = PIV['forearm_r']
    sk = PIV['socket_main']
    out.append(K.blob('elbow_r', 'forearm_r', 'ir', fa, [1.7, 1.6, 1.7], 7, 3))
    out.append(K.tube('vamb_r', 'forearm_r', 'ir', [fa, sk + (fa - sk) * 0.3], [1.5, 1.35], 7))
    out.append(K.blob('fist_r', 'forearm_r', 'ir', sk, [1.7, 1.6, 1.7], 7, 3))
    # 左腕（+X）: 小さな鉄の当てと鉤爪の手
    pv = PIV['arm_l']
    fa = PIV['forearm_l']
    out.append(K.blob('shoulder_l', 'arm_l', 'ch', pv, [1.9, 1.9, 1.9], 7, 3))
    out.append(K.tube('upper_l', 'arm_l', 'ch', [pv + P(0.6, -1.0, 0), fa], [1.6, 1.45], 7))
    out.append(K.blob('pauldron_l', 'arm_l', 'ir', pv + P(1.2, 1.0, 0), [2.6, 1.0, 2.6], 8, 3, fn=lambda p, d, x0=pv[0]: P(p[0], p[1] - 0.4 * max(0.0, p[0] - x0), p[2])))
    out.append(K.blob('elbow_l', 'forearm_l', 'ir', fa, [1.6, 1.5, 1.6], 7, 3))
    hand = fa + P(0.3, -6.4, -1.6)
    out.append(K.tube('vamb_l', 'forearm_l', 'ir', [fa, hand], [1.4, 1.3], 7))
    out.append(K.blob('hand_l', 'forearm_l', 'ir', hand, [1.5, 1.4, 1.5], 7, 3))
    for j, dx in enumerate((-0.8, 0.0, 0.8)):
        b = hand + P(dx, -0.8, -0.4)
        out.append(K.tube('claw%d' % j, 'forearm_l', 'bn', [b + P(0, 0.6, 0), b + P(dx * 0.3, -1.0, -0.6), b + P(dx * 0.4, -1.8, 0.2)], [0.4, 0.3, 0.0], 4, tip1=True))
    return out


def cloak(k, bone):
    v = k['v']
    pv = PIV[bone]
    s = -1 if bone.endswith('l') else 1          # cloak_l は -X 側
    long_ = bone.endswith('l')
    out = [K.blob('clasp_' + bone[-1], bone, 'cu', pv + P(s * 0.6, 0, 0.2), [1.6, 1.4, 1.2], 7, 3)]
    xc = s * 3.2
    bot = 9.0 if long_ else 15.2
    pts = [P(xc * 0.6, 25.0, 3.2), P(xc, 21.0, 4.0), P(xc * 1.08, (21.0 + bot) / 2, 4.6), P(xc * 1.1, bot, 5.0)]
    W = 3.4 if v == 'A' else 3.8
    out.append(K.tube('panel_' + bone[-1], bone, 'ch', pts, [W * 0.8, W, W * 1.05, W * 1.05], 4, flat=0.14, phase=math.pi / 4, up=UX))
    out.append(K.blob('mantle_' + bone[-1], bone, 'fe', P(xc * 0.75, 24.6, 3.4), [3.4, 1.4, 1.6], 8, 3))
    # 裾: 焦げて裂けた羽（根は板の下に深く差す）
    fb = 'sw_feath_cloak_' + bone[-1]
    nf = 5 if long_ else 4
    for j in range(nf):
        f = (j - (nf - 1) / 2) / ((nf - 1) / 2)
        x = xc * 1.1 + f * W * 0.85
        L = (4.6 if long_ else 3.4) * (0.8 + 0.3 * ((j * 3) % 2))
        b = P(x, bot + 2.2, 5.0)
        out.append(K.tube('hem%d_%s' % (j, bone[-1]), fb, 'fe', [b, b + P(f * 0.3, -2.2 - L * 0.5, 0.2), b + P(f * 0.6, -2.2 - L, 0.4)], [0.95, 0.9, 0.0], 4, flat=0.2, up=UZ, tip1=True))
    return out


def legs(k):
    out = []
    for bone in ('leg_l', 'leg_r'):
        pv = PIV[bone]
        s = 1 if pv[0] > 0 else -1
        sd = bone[-1]
        kn = P(s * 2.3, 7.8, -0.9)
        an = P(s * 2.3, 2.0, 0.0)
        out.append(K.blob('hip_' + sd, bone, 'ch', pv + P(0, -0.2, 0), [2.0, 2.0, 2.0], 7, 3))
        out.append(K.tube('thigh_' + sd, bone, 'ch', [pv, kn], [1.9, 1.6], 7))
        out.append(K.blob('knee_' + sd, bone, 'cu', kn + P(0, 0, -0.5), [1.6, 1.5, 1.4], 7, 3))
        out.append(K.tube('greave_' + sd, bone, 'ir', [kn + P(0, -0.4, 0.2), P(s * 2.3, 4.8, -0.1), an], [1.7, 1.6, 1.4], 7))
        out.append(K.tube('boot_' + sd, bone, 'ir', [an + P(0, -0.8, 1.6), an + P(0, -1.2, -1.0), an + P(0, -1.4, -3.6)], [1.5, 1.4, 0.2], 6, flat=0.6, up=UX))
    return out


def flip_z(parts):
    for p in parts:
        p.V = p.V * np.array([1.0, 1.0, -1.0])
        p.F = [f[::-1] for f in p.F]
    return parts


def build(v=None, st=None, design=False):
    v = v or PICK_V
    k = dict(v=v, st=0)
    F = body(k) + head(k) + arms(k) + cloak(k, 'cloak_l') + cloak(k, 'cloak_r') + legs(k)
    return F if design else flip_z(F)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 焼けた羽守（ラフ）', 'B': 'B 兜と冠羽を大きく、肩当て 3 段・羽の房 6 枚、外套を広く', 'C': 'C B に避雷針を大きく曲げる'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('後ろ斜め', 150, 10)]
    W, H = 300, 400
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('ABC'):
        F = build(v, design=True)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 7.0, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/scorched_warden_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='scorched_warden')
        print('parts', len(F), 'tris', tri_count(F))
