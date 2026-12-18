# -*- coding: utf-8 -*-
"""巡礼者の羽 pilgrim_plume のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/pplm_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/pplm_gen.py bb <案> <出力.bbmodel>
モチーフ（pilgrim_plume_final.py）: 終章「約束の島」の主（先触れ）。雲上の巡礼者の片方の翼だけが降りてきて浮かぶ。羽ばたき・羽の雨・先触れの印・審きの光。
付け根（8, 30）から左上へ伸びる金の前縁の骨（腕 → 肘 (-14, 66) → 手先は左下へ）。上の縁に鉄の釘が並ぶ。
腕の下はまっすぐ垂れる次列の羽、手先の下は外へ大きく開く初列の羽、前縁の下に短い雨覆いの段。
手先の前縁から鎖で鈴と紙の札が垂れる（骨 sw_tag0〜6、根は前縁の筒の芯）。付け根に金の輪（骨 halo、Z で回る）と光の珠（輪の真ん中）。
関節: 腕・手の根は支点を中心にした節の玉。光の珠は支点を中心にし、背の金の受け皿（骨 body）に半分埋める。
材質: fe 羽（雲の白）/ gd 淡い金（骨・輪・鈴）/ ir 灰青の鉄（鎖・釘）/ pp 紙の札 / gl 光の珠。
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
SKEL = json.loads((ROOT / 'tools/sources/pilgrim_plume_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (-12, 44, 0)
PICK_V = 'B'
STAGE = 0
UX = (1, 0, 0)


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}
ROOTP = PIV['arm']
ELB = PIV['hand']
TAGS = [PIV['sw_tag%d' % i] for i in range(7)]
# 手先の前縁: 肘から札の根を順に通る（札 6 → 0 の向き）
HAND_LINE = [ELB] + sorted(TAGS, key=lambda p: -p[1]) + [P(-41.0, 36.0, 3.0)]


def body(k):
    out = []
    # 背の金の受け皿（光の珠を受ける）
    out.append(K.blob('socket', 'body', 'gd', ROOTP + P(0, 0, 2.6), [4.4, 4.4, 1.6], 12, 4))
    return out


def halo(k):
    v = k['v']
    out = []
    c = ROOTP
    out.append(K.blob('orb', 'halo', 'gl', c + P(0, 0, -0.2), [3.2, 3.2, 3.2], 10, 6))
    R = 9.0 if v == 'A' else 10.5
    n = 30
    rings = []
    for i in range(n):
        a = 2 * math.pi * i / n
        d = P(math.cos(a), math.sin(a), 0)
        rings.append([c + d * (R + 0.7 * math.cos(b)) + P(0, 0, 1.0 + 0.4 * math.sin(b)) for b in np.linspace(0, 2 * math.pi, 7)[:-1]])
    out.append(K.loft('halo_ring', 'halo', 'gd', rings + [rings[0]], cap0='flat', cap1='flat'))
    for j in range(4):
        a = 2 * math.pi * j / 4 + math.pi / 4
        d = P(math.cos(a), math.sin(a), 0)
        out.append(K.tube('ray%d' % j, 'halo', 'gd', [c + d * 2.6 + P(0, 0, 1.0), c + d * (R - 0.4) + P(0, 0, 1.0)], [0.3, 0.22], 4))
    if v == 'C':  # 外の 2 つ目の輪（細い）と菱
        for j in range(8):
            a = 2 * math.pi * (j + 0.5) / 8
            d = P(math.cos(a), math.sin(a), 0)
            m = c + d * (R + 2.6) + P(0, 0, 1.0)
            out.append(K.tube('rayd%d' % j, 'halo', 'gd', [m - d * 1.2, m, m + d * 1.2], [0.0, 0.8, 0.0], 4, flat=0.4, up=(0, 0, 1)))
    return out


def arm(k):
    v = k['v']
    out = [K.blob('arm_root', 'arm', 'gd', ROOTP + P(0, 0, -0.2), [2.4, 2.4, 2.4], 8, 4)]
    mid = ROOTP + (ELB - ROOTP) * 0.5 + P(1.6, 1.0, 0)
    out.append(K.tube('arm_bone', 'arm', 'gd', [ROOTP, mid, ELB], [1.8, 1.5, 1.4], 8))
    out.append(K.blob('elbow', 'arm', 'gd', ELB, [2.0, 2.0, 2.0], 8, 4))
    # 上の縁の釘（前縁の上へ）
    for j, t in enumerate(np.linspace(0.15, 0.9, 6)):
        p = ROOTP + (ELB - ROOTP) * t + (P(1.6, 1.0, 0) * math.sin(math.pi * t))
        d = ELB - ROOTP
        nrm = P(-d[1], d[0], 0) / np.linalg.norm(d)
        if nrm[1] < 0:
            nrm = -nrm
        out.append(K.tube('nail%d' % j, 'arm', 'ir', [p + nrm * 0.8, p + nrm * 2.8], [0.42, 0.0], 4, tip1=True))
    # 次列の羽: 腕の下からまっすぐ垂れる板
    L0 = 1.0 if v == 'A' else 1.2
    nf = 7 if v == 'A' else 9
    for j in range(nf):
        t = 0.12 + 0.82 * j / (nf - 1)
        p = ROOTP + (ELB - ROOTP) * t + (P(1.6, 1.0, 0) * math.sin(math.pi * t))
        L = (14.0 + 10.0 * t) * L0
        z = 0.4 * (1 if j % 2 else -1)
        out.append(K.tube('sec%d' % j, 'arm', 'fe', [p + P(0, 0.6, z), p + P(-0.6, -L * 0.5, z), p + P(-1.4, -L, z)], [2.3, 2.6, 0.0], 4, flat=0.14, up=UX, tip1=True))
    # 雨覆い: 前縁の下の短い段
    for j in range(nf - 1):
        t = 0.16 + 0.78 * j / (nf - 2)
        p = ROOTP + (ELB - ROOTP) * t + (P(1.6, 1.0, 0) * math.sin(math.pi * t))
        out.append(K.tube('cov%d' % j, 'arm', 'fe', [p + P(0, 0.2, -0.9), p + P(-0.4, -5.6, -1.0)], [2.6, 0.0], 4, flat=0.16, up=UX, tip1=True))
    return out


def hand(k):
    v = k['v']
    out = [K.blob('hand_root', 'hand', 'gd', ELB, [1.6, 1.6, 1.6], 8, 4)]
    out.append(K.tube('hand_bone', 'hand', 'gd', HAND_LINE, [1.5] + [1.3] * (len(HAND_LINE) - 2) + [0.2], 8))
    # 初列の羽: 手先の下から外（-X）へ大きく開く
    L0 = 1.0 if v == 'A' else 1.2
    nf = 7 if v == 'A' else 9
    for j in range(nf):
        t = j / (nf - 1)
        i = min(int(t * (len(HAND_LINE) - 2)), len(HAND_LINE) - 2)
        f = t * (len(HAND_LINE) - 2) - i
        p = HAND_LINE[i] + (HAND_LINE[i + 1] - HAND_LINE[i]) * f
        ang = math.radians(-100 - 50 * t)  # 下から左下へ開く
        d = P(math.cos(ang), math.sin(ang), 0)
        L = (20.0 + 6.0 * t) * L0
        z = 0.4 * (1 if j % 2 else -1) - 0.6
        out.append(K.tube('pri%d' % j, 'hand', 'fe', [p + P(0, 0, z) - d * 0.4, p + d * L * 0.5 + P(0, 0, z), p + d * L + P(0, 0, z)], [2.1, 2.5, 0.0], 4, flat=0.14, up=(-d[1], d[0], 0), tip1=True))
    return out


def tags(k):
    v = k['v']
    out = []
    for i, pv in enumerate(TAGS):
        bone = 'sw_tag%d' % i
        out.append(K.blob('tag%d_hook' % i, bone, 'ir', pv, [0.7, 0.7, 0.7], 6, 3))
        L = (5.0, 7.0, 4.0, 8.0, 5.0, 6.5, 4.5)[i] * (1.0 if v == 'A' else 1.15)
        z = 0.9 if i % 2 else -0.9
        end = pv + P(0, -L, z)
        out.append(K.tube('tag%d_chain' % i, bone, 'ir', [pv, pv + P(0, -L * 0.5, z * 0.6), end], [0.28, 0.26, 0.26], 4))
        if i % 2 == 0:
            bs = 1.3 if v == 'C' else 1.0
            out.append(K.loft('tag%d_bell' % i, bone, 'gd', [[end + P(r * math.cos(a), dy, r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 9)[:-1]]
                                                         for dy, r in ((0.2, 0.45 * bs), (-0.8 * bs, 1.0 * bs), (-1.9 * bs, 1.4 * bs))], cap0='tip', tip0=end + P(0, 0.5, 0), cap1='flat'))
        else:
            out.append(K.tube('tag%d_paper' % i, bone, 'pp', [end + P(0, 0.2, 0), end + P(0, -3.6, 0)], [1.3, 1.3], 4, flat=0.12, up=UX))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return body(k) + halo(k) + arm(k) + hand(k) + tags(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 片翼と後光（ラフ）', 'B': 'B 羽を長く・多く、後光を大きく', 'C': 'C B に大きな鈴と外の菱'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', -35, 15)]
    W, H = 320, 320
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('ABC'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 3.6, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/pilgrim_plume_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='pilgrim_plume')
        print('parts', len(F), 'tris', tri_count(F))
