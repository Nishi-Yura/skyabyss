# -*- coding: utf-8 -*-
"""岩殻虫 rock_shell_beetle のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/rsbt_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/rsbt_gen.py bb <案> <出力.bbmodel>
モチーフ（rock_shell_beetle_final.py）: 岩鯨の盾持ちの予習。前の灰青の殻の盾は傷が半分、背と腹は通る。立ち上がって体当たり。
前は -Z、左は -X。前に灰青の大きな岩の盾（骨 shield。頭を覆い、上の縁が厚く、両の頬で回り込む）・
後ろは低く丸い焦げ茶の岩の甲（層の段・大小の岩の瘤・上に苔の房）・盾の下から覗く小さな頭と白い大顎（骨 head）・左右 3 対の太い脚（白い爪）。
関節: 盾の蝶番の玉と頭の根の玉は胴の前の胸（thorax）に埋める。脚の根の玉は角の丸い箱の胴（hull）の脇に埋める。
材質: sh 灰青の盾 / cp 焦げ茶の岩の甲 / lg 黒茶の脚と腹 / ms 青緑の苔 / bn 骨の白。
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
SKEL = json.loads((ROOT / 'tools/sources/rock_shell_beetle_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 5, 0)
PICK_V = 'D'
STAGE = 0
UX = np.array((1.0, 0.0, 0.0))
UZ = np.array((0.0, 0.0, 1.0))


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def boxy(c, r, e=4.0, ymin=None):
    c = np.asarray(c, float)
    r = np.asarray(r, float)

    def fn(p, d):
        dd = np.asarray(d, float)
        k = (np.abs(dd) ** e).sum() ** (1.0 / e)
        q = c + r * dd / max(k, 1e-6)
        if ymin is not None:
            q[1] = max(q[1], ymin)
        return q
    return fn


def body(k):
    v = k['v']
    out = []
    hc, hr = P(0, 4.4, 0.4), [6.0, 2.0, 6.2]
    out.append(K.blob('hull', 'body', 'lg', hc, hr, 12, 5, fn=boxy(hc, hr, 3.0)))
    out.append(K.blob('thorax', 'body', 'lg', P(0, 4.0, -7.0), [3.2, 1.9, 3.0], 8, 4))
    # 岩の甲: 低い層 + 丸い甲 + 上の段
    dc = P(0, 6.0, 0.8)
    out.append(K.blob('shell', 'body', 'cp', dc, [6.3, 4.2, 6.4], 12, 6, fn=lambda p, d: P(p[0], max(p[1], 5.6), p[2])))
    out.append(K.blob('shell_top', 'body', 'cp', P(0, 9.6, 1.2), [3.8, 1.5, 3.8], 9, 3))
    out.append(K.tube('shell_tail', 'body', 'cp', [P(-4.8, 5.4, 6.4), P(0, 5.0, 7.2), P(4.8, 5.4, 6.4)], [1.4, 1.6, 1.4], 6))
    # 岩の瘤
    knobs = [(P(4.4, 8.6, 2.4), 1.6), (P(-4.6, 7.6, 3.6), 1.3), (P(-1.2, 10.8, 4.0), 0.9)]
    if v != 'A':
        knobs += [(P(3.0, 9.4, -2.6), 1.2), (P(-3.6, 9.0, -1.0), 1.4), (P(1.6, 7.2, 5.6), 1.1)]
    for j, (c, r) in enumerate(knobs):
        out.append(K.blob('knob%d' % j, 'body', 'cp', c, [r, r * 0.85, r], 6, 3))
    # 苔の房（平たい塊）
    for j, (c, r) in enumerate(((P(-1.6, 10.9, 0.4), [1.8, 0.5, 1.6]), (P(1.8, 10.6, 2.4), [1.3, 0.45, 1.2]), (P(-4.4, 8.6, 3.4), [0.9, 0.4, 1.0]))):
        out.append(K.blob('moss%d' % j, 'body', 'ms', c, r, 6, 3))
    if v in 'CD':  # 横に垂れる苔
        out.append(K.tube('moss_hang', 'body', 'ms', [P(6.0, 7.6, 1.0), P(6.6, 5.6, 1.2), P(6.8, 3.8, 1.0)], [0.6, 0.5, 0.0], 4, flat=0.4, up=UZ, tip1=True))
    return out


def head(k):
    v = k['v']
    hp = PIV['head']
    M = 0.85
    out = [K.blob('hk', 'head', 'lg', hp, [1.4, 1.3, 1.4], 7, 3)]
    out.append(K.blob('headb', 'head', 'lg', P(0, 3.0, -9.6), [2.4, 1.6, 1.9], 8, 4))
    for s in (1, -1):
        b = P(s * 1.5, 2.6, -10.8)
        out.append(K.tube('mand_' + ('r' if s > 0 else 'l'), 'head', 'bn', [b + P(0, 0, 0.6), b + P(s * 0.6, 0, -1.4 * M), b + P(-s * 0.4, -0.1, -2.8 * M), b + P(-s * 1.4, 0, -3.2 * M)], [0.55, 0.5, 0.35, 0.0], 5, flat=0.6, up=(0, 1, 0), tip1=True))
    return out


def shield(k):
    v = k['v']
    sp = PIV['shield']
    out = [K.blob('sk', 'shield', 'sh', sp, [1.6, 1.6, 1.6], 7, 3)]
    tilt = math.tan(math.radians(14.0))
    rings = []
    xs = [-7.2, -6.4, -5.0, -3.0, 0.0, 3.0, 5.0, 6.4, 7.2]
    for x in xs:
        a = abs(x)
        z0 = -8.0 + 0.055 * a * a        # 頬で後ろへ回り込む
        y0, y1 = 3.8 + 0.06 * a, 10.0 - 0.14 * a * a / 3.0
        t = 1.1 if a < 6.5 else 0.7
        zt = z0 + (y1 - 5.0) * tilt
        zb = z0 + (y0 - 5.0) * tilt
        rings.append([P(x, y1, zt), P(x, y1 - 0.4, zt + t), P(x, y0, zb + t), P(x, y0, zb)])
    out.append(K.loft('shield_face', 'shield', 'sh', rings))
    # 蝶番の腕: 盾の裏から胸の玉へ
    out.append(K.tube('shield_arm', 'shield', 'sh', [sp + P(0, 0.4, 0), sp + P(0, 1.6, -1.6)], [1.1, 1.0], 6))
    # 上の縁を厚く
    lip = []
    for x in (-6.0, -3.4, 0.0, 3.4, 6.0):
        a = abs(x)
        y1 = 10.0 - 0.14 * a * a / 3.0
        lip.append(P(x, y1 - 0.2, -8.0 + 0.055 * a * a + (y1 - 5.0) * tilt + 0.6))
    out.append(K.tube('shield_lip', 'shield', 'sh', lip, [0.9, 1.1, 1.2, 1.1, 0.9] if v != 'A' else 0.8, 6))
    if v != 'A':  # 盾の面の岩の段（横の畝 2 本）
        for j, y in enumerate((4.2, 7.0)):
            pts = []
            for x in (-5.6, -2.8, 0.0, 2.8, 5.6):
                a = abs(x)
                pts.append(P(x, y, -8.0 + 0.055 * a * a + (y - 5.0) * tilt - 0.1))
            out.append(K.tube('ridge%d' % j, 'shield', 'sh', pts, 0.45, 5))
    if v == 'D':  # 盾の真ん中の丸い岩の瘤（鯨の尾の彫り）と、縁に並ぶ骨の鋲
        zc = -8.0 + (6.6 - 5.0) * tilt - 0.35
        out.append(K.blob('boss', 'shield', 'sh', P(0, 6.6, zc), [2.3, 2.1, 0.9], 8, 3, rot=K.rot_m(rx=-14)))
        for j, x in enumerate((-6.6, -4.4, 4.4, 6.6)):
            a = abs(x)
            y = 5.2 if a > 5 else 3.9
            zz = -8.0 + 0.055 * a * a + (y - 5.0) * tilt - 0.2
            out.append(K.blob('stud%d' % j, 'shield', 'bn', P(x, y, zz), [0.55, 0.55, 0.45], 5, 2))
    if v in 'CD':  # 盾の上の岩の角 3 本
        for j, x in enumerate((-3.6, 0.0, 3.6)):
            a = abs(x)
            y1 = 10.0 - 0.14 * a * a / 3.0
            b = P(x, y1, -8.0 + 0.055 * a * a + (y1 - 5.0) * tilt + 0.5)
            out.append(K.tube('horn%d' % j, 'shield', 'sh', [b, b + P(x * 0.1, 2.0 - 0.5 * (j != 1), 0.8)], [0.9, 0.0], 5, tip1=True))
    return out


def leg(k, bone):
    v = k['v']
    pv = PIV[bone]
    s = -1 if bone.endswith('l') else 1
    T = {'A': 1.0, 'D': 1.3}.get(v, 1.15)
    out = [K.blob('lk_' + bone[4:], bone, 'lg', pv + P(-s * 0.6, 0, 0), [1.5, 1.3, 1.4], 7, 3)]
    knee = pv + P(s * 3.6, 1.4, 0)
    foot = pv + P(s * 4.6, -4.2, 0.2 if 'b' in bone[4:] else -0.2)
    out.append(K.tube('femur_' + bone[4:], bone, 'lg', [pv, knee, knee + P(s * 0.4, 0.2, 0)], [0.85 * T, 0.8 * T, 0.7 * T], 6))
    out.append(K.tube('tibia_' + bone[4:], bone, 'lg', [knee + P(-s * 0.1, 0.3, 0), foot], [0.75 * T, 0.55 * T], 6))
    if v == 'D':  # 脛の後ろの骨の蹴爪
        mid = knee + (foot - knee) * 0.45
        out.append(K.tube('spur_' + bone[4:], bone, 'bn', [mid + P(-s * 0.2, 0, 0.2), mid + P(s * 0.6, 0.6, 1.3)], [0.32, 0.0], 4, tip1=True))
    out.append(K.tube('claw_' + bone[4:], bone, 'bn', [foot + P(0, 0.6, 0), foot + P(s * 0.3, -0.4, -0.3), foot + P(s * 0.7, -0.8, -0.9)], [0.5, 0.35, 0.0], 5, tip1=True))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    out = body(k) + head(k) + shield(k)
    for b in ('leg_fl', 'leg_fr', 'leg_ml', 'leg_mr', 'leg_bl', 'leg_br'):
        out += leg(k, b)
    return out


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 岩殻虫（ラフ）', 'B': 'B 盾に厚い縁と岩の畝、瘤を増やす、脚を太く', 'C': 'C B に盾の上の岩の角 3 本と垂れる苔', 'D': 'D C に盾の真ん中の丸い岩の瘤（鯨の尾の彫り）・縁の骨の鋲・太い脚と蹴爪'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', -35, 20)]
    W, H = 300, 260
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('CD'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 10.0, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/rock_shell_beetle_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='rock_shell_beetle')
        print('parts', len(F), 'tris', tri_count(F))
