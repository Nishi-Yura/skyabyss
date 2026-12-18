# -*- coding: utf-8 -*-
"""影の竹馬 shade_strider のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/shst_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/shst_gen.py bb <案> <出力.bbmodel>
モチーフ（shade_strider_final.py）: 六章 月の面の敵。引きでは高い所から踏みつけ、満ちでは脚を畳んで影の石の像になる。
前は -Z。小さな影の胴を、膝が胴より高く跳ね上がる四本のとても長い黒硝子の脚が持ち上げる（蜘蛛の竹馬）。
胴の前に下を向く大きな三日月の銀の仮面（骨 head）、胴の下から裂けた影の布が垂れる（骨 cloth）。脛は膝から外へ開いて細る針の脚、膝に銀の輪。
関節: 腿の管は膝の支点より先まで伸ばし、脛の根の玉をその中に埋める。腿の根の玉・仮面の根・布の根は胴の中。
材質: sh 影の黒 / gs 黒硝子 / sv 月の銀。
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
SKEL = json.loads((ROOT / 'tools/sources/shade_strider_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 26, 0)
PICK_V = 'D'
STAGE = 0
UX = np.array((1.0, 0.0, 0.0))
UY = np.array((0.0, 1.0, 0.0))
UZ = np.array((0.0, 0.0, 1.0))


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def ext(a, b, L):
    d = (b - a) / np.linalg.norm(b - a)
    return b + d * L


def body(k):
    v = k['v']
    out = [K.blob('torso', 'body', 'sh', P(0, 40.4, 0), [5.2, 3.4, 5.8], 10, 5)]
    out.append(K.blob('hump', 'body', 'sh', P(0, 43.0, 1.0), [3.2, 1.6, 3.6], 8, 3))
    if v == 'D':
        # 背の黒硝子の欠片の冠: 割れた月面の破片が背から斜めに立つ（高さふぞろい）
        for j, (x, z, h, lx, lz) in enumerate(((0.0, 2.6, 5.4, 0.0, 1.2), (-2.0, 0.6, 3.8, -1.4, 0.4), (2.2, 1.2, 4.4, 1.6, 0.6), (-1.0, 3.6, 3.0, -0.6, 1.6), (1.4, -0.8, 2.6, 0.8, -0.6))):
            b0 = P(x, 43.2, z)
            out.append(K.tube('crown%d' % j, 'body', 'gs', [b0 + P(0, -1.2, 0), b0 + P(lx * 0.5, h * 0.55, lz * 0.5), b0 + P(lx, h, lz)], [0.9, 0.6, 0.0], 4, tip1=True))
    return out


def head(k):
    v = k['v']
    pv = PIV['head']
    R = 5.0 if v == 'A' else 6.0
    W = 2.4 if v == 'A' else 2.9
    out = [K.blob('hk', 'head', 'sh', pv + P(0, 0, 0.6), [1.8, 1.6, 1.6], 7, 3)]
    c0 = P(0, 38.4, -7.4)
    nrm = P(0, -0.35, -1.0)
    nrm /= np.linalg.norm(nrm)
    e1 = UX
    e2 = np.cross(nrm, e1)
    e2 = -e2 if e2[1] < 0 else e2
    secs = []
    n = 18
    span = 120
    for i in range(n + 1):
        t = i / n
        a = math.radians(90 - span + 2 * span * t)   # 上が背、角は下へ
        rad = e1 * math.cos(a) + e2 * math.sin(a)
        w = 0.2 + W * math.sin(math.pi * t) ** 1.2
        cc = c0 + rad * (R - w / 2)
        secs.append([cc + rad * (w / 2) * math.cos(b) + nrm * 0.6 * math.sin(b) for b in np.linspace(0, 2 * math.pi, 7)[:-1]])
    out.append(K.loft('mask', 'head', 'sv', secs))
    # 仮面を胴へつなぐ首の板
    out.append(K.tube('mask_neck', 'head', 'sh', [pv + P(0, 0, 0.4), c0 + e2 * (R - W * 0.6)], [1.3, 1.1], 6))
    return out


def cloth(k):
    v = k['v']
    pv = PIV['cloth']
    out = [K.blob('ck', 'cloth', 'sh', pv + P(0, 0.4, 0), [3.4, 1.4, 3.8], 8, 3)]
    n = 7 if v == 'A' else 9
    L0 = 9.0 if v != 'C' else 12.0
    for j in range(n):
        a = 2 * math.pi * j / n + 0.2
        b = pv + P(3.0 * math.cos(a), 0.2, 3.4 * math.sin(a))
        L = L0 * (0.7 + 0.3 * ((j * 5) % 3) / 2)
        o = P(math.cos(a), 0, math.sin(a))
        out.append(K.tube('rag%d' % j, 'cloth', 'sh', [b, b + o * 0.8 + P(0, -L * 0.5, 0), b + o * 1.2 + P(0, -L, 0)], [1.4, 1.2, 0.0], 4,
                          flat=0.25, up=tuple(P(-math.sin(a), 0, math.cos(a))), tip1=True))
    return out


def leg(k, bone):
    v = k['v']
    T = 1.0 if v == 'A' else 1.2
    pv = PIV[bone]
    kn = PIV['shin_' + bone[4:]]
    sx = 1 if pv[0] > 0 else -1
    sz = 1 if pv[2] > 0 else -1
    out = [K.blob('hip_' + bone[4:], bone, 'gs', pv + P(-sx * 0.6, 0, -sz * 0.5), [1.7, 1.6, 1.7], 7, 3)]
    out.append(K.tube('thigh_' + bone[4:], bone, 'gs', [pv, kn + (pv - kn) * 0.1], [1.25 * T, 1.0 * T], 6))
    out.append(K.blob('kcap_' + bone[4:], bone, 'sv', kn, [2.3, 2.3, 2.3], 8, 4))
    sb = 'shin_' + bone[4:]
    foot = P(sx * 16.5, 0.0, sz * 13.5)
    mid = kn + (foot - kn) * 0.35 + P(sx * 1.4, 0, sz * 1.0)
    out.append(K.blob('knee_' + bone[4:], sb, 'gs', kn, [1.5, 1.5, 1.5], 7, 3))
    out.append(K.tube('shin_' + bone[4:], sb, 'gs', [kn, mid, foot + P(0, 1.2, 0), foot], [1.05 * T, 0.75 * T, 0.32, 0.0], 6, tip1=True))
    if v == 'D':
        # 脛の中ほどの銀の輪と、脛の外へ立つ黒硝子の鰭（脚がただの棒に見えないように）
        r0 = kn + (foot - kn) * 0.5
        dsh = (foot - kn) / np.linalg.norm(foot - kn)
        out.append(K.tube('sring_' + bone[4:], sb, 'sv', [r0 - dsh * 0.45, r0 + dsh * 0.45], [1.15 * T, 1.05 * T], 6))
        a0 = kn + (foot - kn) * 0.12
        a1 = kn + (foot - kn) * 0.42
        outw = P(sx, 0, sz) / math.sqrt(2)
        out.append(K.tube('fin_' + bone[4:], sb, 'gs', [a0, (a0 + a1) / 2 + outw * 3.0 + P(0, 1.0, 0), a1], [1.0, 0.9, 0.0], 4, flat=0.3, up=tuple(np.cross(dsh, outw)), tip1=True))
    if v in ('C', 'D'):  # 膝の上の銀の棘
        out.append(K.tube('kspike_' + bone[4:], sb, 'sv', [kn, kn + P(sx * 0.6, 3.2, sz * 0.6)], [0.7, 0.0], 5, tip1=True))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    out = body(k) + head(k) + cloth(k)
    for b in ('leg_fl', 'leg_fr', 'leg_bl', 'leg_br'):
        out += leg(k, b)
    return out


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'D': 'D C に背の黒硝子の欠片の冠・脛の銀の輪と外へ立つ鰭', 'A': 'A 影の竹馬（ラフ）', 'B': 'B 脚を太く、仮面を大きく、布を増やす', 'C': 'C B に膝の棘と長い布'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', -35, 15)]
    W, H = 300, 320
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('CD'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 4.6, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/shade_strider_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='shade_strider')
        print('parts', len(F), 'tris', tri_count(F))
