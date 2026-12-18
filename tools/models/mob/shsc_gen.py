# -*- coding: utf-8 -*-
"""影の綴じ手 shadow_stitcher のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/shsc_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/shsc_gen.py bb <案> <出力.bbmodel>
モチーフ（shadow_stitcher_final.py）: 新月の谷の暗がりに住む細い人影（裂けた帯の影）。暗がりから長い腕を伸ばして獲物を引き寄せる。
前は -Z、左は -X。細い胸から下が 5 本の影の帯に裂けて床まで垂れ（脚はない）、帯の端を銀の綴じ糸が横に縫い留める。
頭は空ろな八角の輪で、中に星の目が一つ浮く（光る）。腕は膝まで届くほど長く、指は細く長い 3 本の爪。胸を斜めに巻く帯に銀の縫い目。
関節: 腕の根の玉は肩の中。頭の根の玉は首の中。
材質: bd 藍の墨の帯 / sk 墨の体 / th 銀の綴じ糸 / gl 星の目。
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
SKEL = json.loads((ROOT / 'tools/sources/shadow_stitcher_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 19, 0)
PICK_V = 'D'
STAGE = 0
UX = np.array((1.0, 0.0, 0.0))
UY = np.array((0.0, 1.0, 0.0))
UZ = np.array((0.0, 0.0, 1.0))


# 敵の武器（受け口の骨の形）は体と別のメッシュにする（lordmesh install → install_lowpoly.py --split。LowPolyGeoRenderer の OwnWeaponLayer が描く）
SPLIT = ('socket_main',)


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def ell(y, rx, rz, cz=0.0, n=10):
    return [P(rx * math.sin(2 * math.pi * i / n), y, cz - rz * math.cos(2 * math.pi * i / n)) for i in range(n)]


BANDS = [(-2.5, -4.8, -0.55, 2.6), (-1.25, -2.0, 0.55, 5.2), (0.0, 0.6, -0.55, 1.6), (1.25, 2.8, 0.55, 4.4), (2.5, 5.0, -0.55, 3.2)]
# D: 7 本（後ろに 2 本足す）。帯の先は燕の尾に裂ける
BANDS_D = BANDS + [(-1.9, -3.6, 1.1, 1.0), (1.9, 3.8, 1.1, 2.0)]


def body(k):
    v = k['v']
    W = 1.0 if v == 'A' else 1.2
    out = [K.loft('chest', 'body', 'sk', [ell(19.8, 3.0, 1.4), ell(23.0, 3.2, 1.5), ell(27.0, 3.8, 1.6), ell(29.6, 4.6, 1.5), ell(30.8, 2.4, 1.1)])]
    out.append(K.tube('neck', 'body', 'sk', [P(0, 30.0, 0), P(0, 33.8, 0)], [0.8, 0.7], 6))
    for i, (x0, x1, z, yb) in enumerate(BANDS_D if v == 'D' else BANDS):
        a = P(x0, 21.4, z)
        c = P(x1, yb - (1.6 if v != 'A' else 0.0), z)
        m = a + (c - a) * 0.5 + P(0.3 * (1 if i % 2 else -1), 0, 0)
        if v == 'D':  # 帯がはためく: 中ほどで前後へうねる
            m = m + P(0, 0, 0.9 * (1 if i % 2 else -1))
        out.append(K.tube('band%d' % i, 'body', 'bd', [a, m, c + P(0, 1.2, 0), c], [1.0 * W, 1.05 * W, 0.9 * W, 0.0], 4, flat=0.22, phase=math.pi / 4, up=UX, tip1=True))
        if v == 'D':  # 燕の尾のもう一つの先
            sx = 1 if x1 >= 0 else -1
            out.append(K.tube('bandt%d' % i, 'body', 'bd', [c + P(0, 3.0, 0), c + P(sx * 0.9, 1.2, 0), c + P(sx * 1.5, 0.4, 0)], [0.8 * W, 0.6 * W, 0.0], 4, flat=0.22, phase=math.pi / 4, up=UX, tip1=True))
    # 帯の端を留める綴じ糸（横の糸 2 本、前と後ろ）
    for nm, y in (('thread_hi', 13.0), ('thread_lo', 6.6)):
        for sd, z in (('f', -1.0), ('b', 1.0)):
            w = 3.6 + (13.0 - y) * 0.12
            out.append(K.tube('%s_%s' % (nm, sd), 'body', 'th', [P(-w, y, z), P(w, y, z)], 0.2, 4))
    # 胸を斜めに巻く帯（前は右肩から、後ろは左肩から）
    out.append(K.tube('sash_f', 'body', 'bd', [P(3.8, 29.4, -1.6), P(-3.6, 21.6, -1.5)], 0.9, 4, flat=0.3, phase=math.pi / 4, up=UZ))
    out.append(K.tube('sash_b', 'body', 'bd', [P(-3.8, 29.4, 1.6), P(3.6, 21.6, 1.5)], 0.9, 4, flat=0.3, phase=math.pi / 4, up=UZ))
    if v == 'D':
        # 胸の真ん中の縫い目: 縦に並ぶ X の綴じ目 4 つ（裂けた体を縫い合わせた跡）
        for j, y in enumerate((22.4, 24.4, 26.4, 28.4)):
            zf = -1.75 if y < 27 else -1.85
            for sd, (dx0, dx1) in enumerate(((-0.75, 0.75), (0.75, -0.75))):
                out.append(K.tube('xst%d_%d' % (j, sd), 'body', 'th', [P(dx0, y - 0.75, zf + 0.35), P(0, y, zf - 0.05), P(dx1, y + 0.75, zf + 0.35)], 0.17, 3))
    return out


def head(k):
    v = k['v']
    pv = PIV['head']
    out = [K.blob('hk', 'head', 'sk', pv + P(0, -0.2, 0), [0.75, 0.75, 0.75], 6, 3)]
    out.append(K.tube('ring_tie', 'head', 'th', [pv + P(0, -0.4, 0), P(0, 33.2, 0)], 0.35, 4))
    R = 3.5 if v == 'A' else 3.9
    c = P(0, 33.0 + R - 0.3, 0)
    oct_ = [c + P(R * math.sin(math.radians(a)), -R * math.cos(math.radians(a)), 0) for a in range(0, 360, 45)]
    out.append(K.tube('ring', 'head', 'sk', oct_ + [oct_[0] + P(0.001, 0, 0)], 0.55, 4, phase=math.pi / 4, up=UZ))
    # 星の目: 縦横の細い菱形 2 枚
    S = 1.0 if v == 'A' else 1.25
    out.append(K.tube('eye_v', 'head', 'gl', [c + P(0, -1.8 * S, 0), c, c + P(0, 1.8 * S, 0)], [0.0, 0.45, 0.0], 4, flat=0.4, up=UX, tip0=True, tip1=True))
    out.append(K.tube('eye_h', 'head', 'gl', [c + P(-1.8 * S, 0, 0), c, c + P(1.8 * S, 0, 0)], [0.0, 0.45, 0.0], 4, flat=0.4, up=UY, tip0=True, tip1=True))
    return out


def arm(k, bone):
    v = k['v']
    pv = PIV[bone]
    s = 1 if pv[0] > 0 else -1
    L = 1.0 if v == 'A' else 1.3
    out = [K.blob('sh_' + bone[-1], bone, 'sk', pv + P(-s * 0.7, -0.8, 0), [1.9, 2.0, 1.5], 7, 3)]
    el = pv + P(s * 1.6, -9.6, 0.6)
    hd = pv + P(s * 1.3, -19.8, -0.4)
    out.append(K.tube('up_' + bone[-1], bone, 'sk', [pv, el], [0.8, 0.6], 6))
    out.append(K.tube('lo_' + bone[-1], bone, 'sk', [el, hd], [0.6, 0.5], 6))
    out.append(K.tube('cuff_' + bone[-1], bone, 'th', [el + (hd - el) * 0.78, el + (hd - el) * 0.86], [0.7, 0.7], 6))
    out.append(K.blob('hand_' + bone[-1], bone, 'sk', hd, [0.8, 1.0, 0.7], 6, 3))
    for j, dz in enumerate((-0.6, 0.0, 0.6)):
        b = hd + P(0, -0.4, dz)
        out.append(K.tube('claw%d_%s' % (j, bone[-1]), bone, 'sk', [b, b + P(s * 0.3, -2.4 * L, dz * 0.6 - 0.3), b + P(s * 0.1, -4.6 * L, dz * 0.8 - 1.0)], [0.3, 0.22, 0.0], 4, tip1=True))
    if v == 'D' and s < 0:  # 反対の肩は針山: 綴じ針が 3 本刺さったまま（頭は銀の玉）
        for j, (dx, dy, dz) in enumerate(((-0.6, 1.0, -0.8), (-1.2, 0.5, 0.4), (-0.2, 1.3, 0.9))):
            b0 = pv + P(-s * 0.7, 0.4, 0) + P(0, 0, dz * 0.3)
            tipp = b0 + P(dx * -s * 2.2, dy * 3.0, dz * 1.4)
            out.append(K.tube('pin%d' % j, bone, 'th', [b0 - (tipp - b0) * 0.25, tipp], [0.16, 0.14], 3))
            out.append(K.blob('pinhead%d' % j, bone, 'th', tipp, [0.42, 0.42, 0.42], 5, 3))
    if v in ('C', 'D') and s > 0:  # 右手に長い銀の綴じ針と垂れる糸
        out.append(K.tube('needle', 'socket_main', 'th', [hd + P(0, 1.2, 1.0), hd + P(0, -0.2, -0.4), hd + P(0, -1.8, -7.6)], [0.3, 0.28, 0.0], 4, tip1=True))
        out.append(K.tube('thread', 'socket_main', 'th', [hd + P(0, 1.2, 1.0), hd + P(0.2, -3.0, 2.0), hd + P(0.1, -6.6, 1.4)], 0.12, 3))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return body(k) + head(k) + arm(k, 'arm_l') + arm(k, 'arm_r')


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'D': 'D C に帯 7 本の燕の尾とうねり・胸の X の綴じ目・肩の針山', 'A': 'A 影の綴じ手（ラフ）', 'B': 'B 帯を広く長く、輪と星の目を大きく、長い爪', 'C': 'C B に右手の銀の綴じ針'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', -35, 15)]
    W, H = 300, 360
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('CD'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 7.6, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/shadow_stitcher_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='shadow_stitcher')
        print('parts', len(F), 'tris', tri_count(F))
