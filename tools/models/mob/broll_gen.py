# -*- coding: utf-8 -*-
"""骨甲の団子虫 bone_roller のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/broll_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/broll_gen.py bb <案> <出力.bbmodel>
モチーフ（bone_roller_final.py）: 鯨骨の坑の道中の群れ。少し離れて丸まり、まっすぐ転がって突っ込む。丸まると甲が硬い。
背は骨の板の帯 7 本の丸い甲（横から見て半円）。帯ごとに背の左右に椎骨の突起の対。頭は暗く平たく、前の帯は額の兜（広い骨の板）。
白い大あご・骨の先の触角 2 本。尾の帯は広がり、後ろへ短い尾肢 2 本。脚は左右 5 本ずつ扇に開く。
光る所は甲の帯の継ぎ目の奥（髄の淡い琥珀。帯の下の髄の層が継ぎ目から覗く）。
前は -Z、左は +X。骨は今の geo のまま（root > body > shell_f > head / shell_b / legs_l / legs_r）。
材質: bn 骨の甲 / dk 焦げた暗い灰（腹・脚・頭） / mr 髄（光る） / wt 白い大あご。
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
SKEL = json.loads((ROOT / 'tools/sources/bone_roller_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 5, 0)
PICK_V = 'A'
STAGE = 0
UX = (1, 0, 0)

YC, ZC = 1.6, 1.1
RX, RY, RZ = 5.0, 9.0, 8.4


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


def _bone_of(z):
    return 'shell_f' if z < -2.6 else ('shell_b' if z > 3.0 else 'body')


def shell(k):
    v = k['v']
    out = []
    zs = np.linspace(-6.0, 8.2, 7)
    for i, z in enumerate(zs):
        s = math.sqrt(max(0.05, 1 - ((z - ZC) / RZ) ** 2))
        rx, ry = RX * s + (0.4 if i == 6 else 0.0), RY * s
        if i == 0 and v == 'C':
            rx += 0.8
        dydz = -(RY ** 2) * (z - ZC) / (RZ ** 2 * max(0.5, ry))
        up = np.array([0.0, dydz, 1.0])
        up /= np.linalg.norm(up)
        pts = []
        for a in np.radians(np.linspace(-86, 86, 9)):
            pts.append(P(rx * math.sin(a), YC + ry * math.cos(a), z))
        w = 1.28 if i not in (0, 6) else 1.45
        bone = _bone_of(z)
        out.append(K.tube('band%d' % i, bone, 'bn', pts, [w] * len(pts), 4, flat=0.26, up=tuple(up), phase=math.pi / 4))
        top = P(0, YC + ry, z)
        nrm = np.array([0.0, 1.0, -dydz])
        nrm /= np.linalg.norm(nrm)
        if v == 'B':  # 真ん中 1 列の高い棘
            if 0 < i < 6:
                out.append(K.tube('spk%d' % i, bone, 'bn', [top - nrm * 0.3, top + nrm * 2.6 + up * 0.8], [0.7, 0.0], 4, tip1=True, flat=0.5, up=UX))
        elif 0 < i < 6:  # 左右の椎骨の突起の対
            for sx in (-1, 1):
                b = P(sx * 1.5, YC + ry * math.cos(math.asin(min(0.95, 1.5 / rx))), z)
                out.append(K.tube('vt%d%s' % (i, 'l' if sx > 0 else 'r'), bone, 'bn', [b - nrm * 0.3, b + nrm * 1.3 + P(sx * 0.4, 0, 0) + up * 0.3], [0.55, 0.0], 4, tip1=True))
    # 髄の層: 帯と帯の間の下に琥珀の弧（継ぎ目から光って覗く）
    for i in range(6):
        z = (zs[i] + zs[i + 1]) / 2
        sq = math.sqrt(max(0.05, 1 - ((z - ZC) / RZ) ** 2))
        rx, ry = RX * sq - 0.45, RY * sq - 0.45
        pts = [P(rx * math.sin(a), YC + ry * math.cos(a), z) for a in np.radians(np.linspace(-80, 80, 7))]
        out.append(K.tube('mr%d' % i, _bone_of(z), 'mr', pts, [0.6] * 7, 4, flat=0.5, up=(0, 0, 1), phase=math.pi / 4))
    # 骨ごとの芯（暗い肉。帯と髄が埋まる）
    for nm, bone, z in (('core_f', 'shell_f', -4.8), ('core', 'body', 1.1), ('core_b', 'shell_b', 6.4)):
        sq = math.sqrt(max(0.05, 1 - ((z - ZC) / RZ) ** 2))
        ry = RY * sq
        out.append(K.blob(nm, bone, 'bn', P(0, YC + ry * 0.5, z), [RX * sq * 0.82, ry * 0.5, 2.6 if bone != 'body' else 3.2], 7, 4))
    # 腹（焦げた暗い灰の板）
    out.append(K.tube('belly', 'body', 'dk', [P(0, 1.5, -5.6), P(0, 1.3, 1.1), P(0, 1.5, 8.4)], [3.6, 4.3, 3.4], 6, flat=0.32, up=UX))
    # 額の板（前の端の下をふさぐ。頭の兜の上に重なる）
    out.append(K.tube('brow', 'shell_f', 'bn', [P(-3.4, 1.8, -6.9), P(-1.8, 4.0, -7.2), P(0, 4.6, -7.3), P(1.8, 4.0, -7.2), P(3.4, 1.8, -6.9)], [1.2, 1.3, 1.35, 1.3, 1.2], 4, flat=0.3, up=(0, 0.6, -0.8), phase=math.pi / 4))
    # 尾の扇の板（後ろの端をふさぐ）
    out.append(K.tube('fan', 'shell_b', 'bn', [P(-3.6, 1.6, 9.2), P(-1.8, 3.4, 9.6), P(0, 3.9, 9.7), P(1.8, 3.4, 9.6), P(3.6, 1.6, 9.2)], [1.2, 1.3, 1.35, 1.3, 1.2], 4, flat=0.28, up=(0, 0.7, 0.7), phase=math.pi / 4))
    # 尾肢
    for sx in (-1, 1):
        out.append(K.tube('uro%d' % (sx > 0), 'shell_b', 'bn', [P(sx * 1.6, 2.2, 8.4), P(sx * 2.2, 1.8, 10.4), P(sx * 2.8, 1.4, 11.6)], [0.6, 0.45, 0.0], 4, tip1=True))
    return out


def head(k):
    v = k['v']
    out = []
    c = P(0, 2.8, -8.4)
    out.append(K.blob('headb', 'head', 'dk', c, [3.3, 1.7, 2.4], 7, 4))
    out.append(K.tube('neckh', 'head', 'dk', [c + P(0, 0.2, 0.8), P(0, 3.0, -5.2)], [2.4, 2.6], 6, flat=0.6, up=UX))
    hw = 3.9 if v != 'C' else 4.6
    out.append(K.tube('helm', 'head', 'bn', [P(-hw, 2.6, -8.0), P(-hw * 0.6, 4.2, -8.6), P(0, 4.7, -8.9), P(hw * 0.6, 4.2, -8.6), P(hw, 2.6, -8.0)], [1.3, 1.5, 1.6, 1.5, 1.3], 4, flat=0.3, up=(0, 0.4, -1.0), phase=math.pi / 4))
    for s in (-1, 1):
        sd = 'l' if s > 0 else 'r'
        ml = 1.0 if v != 'C' else 1.4
        out.append(K.tube('mand_' + sd, 'head', 'wt', [c + P(s * 1.5, -0.6, -1.6), c + P(s * 1.7, -0.9, -1.6 - 1.6 * ml), c + P(s * 0.6, -1.0, -1.8 - 2.6 * ml)], [0.55, 0.42, 0.0], 4, tip1=True))
        a0 = c + P(s * 2.2, 0.8, -1.6)
        out.append(K.tube('ant_' + sd, 'head', 'dk', [a0, a0 + P(s * 1.6, 1.0, -1.6), a0 + P(s * 3.2, 1.6, -3.4)], [0.28, 0.24, 0.2], 4))
        out.append(K.blob('antip_' + sd, 'head', 'bn', a0 + P(s * 3.3, 1.65, -3.5), [0.42, 0.42, 0.55], 4, 2))
        out.append(K.blob('eye_' + sd, 'head', 'wt', c + P(s * 2.4, 0.5, -1.4), [0.35, 0.3, 0.3], 4, 2))
    return out


def legs(k):
    out = []
    for bone in ('legs_l', 'legs_r'):
        s = 1 if bone == 'legs_l' else -1
        for j, z in enumerate((-5.0, -2.6, -0.2, 2.2, 4.6)):
            fan = (z - 0.0) * 0.18
            a = P(s * 3.0, 2.4, z)
            kn = P(s * 5.0, 2.6, z + fan)
            f = P(s * 5.8, 0.2, z + fan * 1.6)
            out.append(K.tube('leg%d' % j + bone[-2:], bone, 'dk', [a, kn, f], [0.42, 0.36, 0.2], 4))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return shell(k) + head(k) + legs(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 7 本の帯に椎骨の突起の対（ラフ）', 'B': 'B 真ん中 1 列の高い棘', 'C': 'C 広い額の兜と長い大あご'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', -35, 20)]
    W, H = 280, 240
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('ABC'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 9.0, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/bone_roller_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='bone_roller')
        print('parts', len(F), 'tris', tri_count(F))
