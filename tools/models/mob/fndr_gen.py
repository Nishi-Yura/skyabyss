# -*- coding: utf-8 -*-
"""始祖 founder のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/fndr_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/fndr_gen.py bb <案> <出力.bbmodel>
モチーフ（founder_final.py）: 終章の隠れた主（doc 53「やっつめ」、FounderBoss、技のアニメ 18）。前は -Z。骨は今の geo のまま。
雲の喪章の霧の巡礼。細く背の高い体、後ろ上へ反って長く尖る頭巾（大きな形の崩し）、黒いレースの面に白く描いた目（光らない）。
裾は大小の雲の塊に崩れて溶ける（衣は脛の上で止め、脛から下は脚の骨の雲の塊）。黒いレースの肩掛け（骨 shawl）と背の透けるレースの垂れ、
右肩から左腰への黒い襷（非対称）。右手に鉤の竿（骨 pole）と鐘（骨 sw_clapper、舌と口の内が光る）、左腰に小鐘 5 つ（骨 sw_hipbell0〜4、紐は衣の中から）。
白い羽根は PaperCutLayer が降らせるので作らない。竿と鐘は今は骨の部品（敵の武器を分けるときに受け口へ）。
材質: cl 灰白の雲 / lc 黒いレース / br 真鍮 / pl 黒い竿 / dk 面 / gl 鐘の光。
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
SKEL = json.loads((ROOT / 'tools/sources/founder_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 24, 0)
PICK_V = 'A'
STAGE = 0


# 敵の武器（受け口の骨の形）は体と別のメッシュにする（lordmesh install → install_lowpoly.py --split。LowPolyGeoRenderer の OwnWeaponLayer が描く）
SPLIT = ('pole', 'sw_clapper',)


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def ell(y, rx, rz, cx=0.0, cz=0.0, n=10, ph=0.0, wob=None):
    out = []
    for i in range(n):
        a = ph + 2 * math.pi * i / n
        w = 1.0 + (wob[i % len(wob)] if wob else 0.0)
        out.append(P(cx + rx * w * math.sin(a), y, cz - rz * w * math.cos(a)))
    return out


def body(k):
    v = k['v']
    out = []
    if v == 'B':  # 鐘の形に広がる衣
        prof = ((29.6, 3.2, 2.2), (27.0, 3.4, 2.3), (23.4, 2.8, 2.0), (19.0, 3.6, 2.6), (15.0, 5.0, 3.6), (12.4, 6.0, 4.4))
    else:
        prof = ((29.6, 3.2, 2.2), (27.0, 3.4, 2.3), (23.4, 2.8, 2.0), (19.0, 3.2, 2.3), (15.0, 3.8, 2.8), (12.4, 4.4, 3.2))
    out.append(K.loft('robe', 'body', 'cl', [ell(y, rx, rz, n=10, ph=0.1, wob=[0.0, 0.05, -0.03, 0.04, 0.0, -0.05, 0.03, 0.0, 0.04, -0.02] if y < 16 else None) for y, rx, rz in prof]))
    if v == 'C':  # 雲の段の輪
        for j, (y, rx, rz) in enumerate(((22.0, 3.5, 2.6), (17.4, 4.0, 3.0))):
            out.append(K.loft('tier%d' % j, 'body', 'cl', [ell(y + 0.8, rx * 0.86, rz * 0.86), ell(y, rx, rz), ell(y - 0.9, rx * 0.9, rz * 0.9)]))
    # 裾の雲の塊（衣の縁に半分埋める）
    _, hx, hz = prof[-1]
    for j in range(9):
        a = 2 * math.pi * j / 9 + 0.2
        r = 1.6 + 0.6 * ((j * 5) % 3) / 2
        c = P(hx * math.sin(a) * 0.92, 12.6 - 0.4 * (j % 2), -hz * math.cos(a) * 0.92)
        out.append(K.blob('hem%d' % j, 'body', 'cl', c, [r, r * 0.8, r], 6, 4))
    # 右肩から左腰への黒い襷（前の面に沿う）
    pts = [P(3.0, 29.4, -1.2), P(2.2, 27.0, -2.5), P(0.0, 23.4, -2.2), P(-2.4, 19.6, -2.6), P(-3.6, 17.2, -2.6)]
    out.append(K.tube('sash', 'body', 'lc', pts, [0.9] * 5, 4, flat=0.3, up=(0, 0, 1)))
    out.append(K.tube('sash_b', 'body', 'lc', [P(3.0, 29.4, -1.2), P(3.0, 29.8, 1.6), P(0.0, 24.0, 2.4), P(-3.4, 18.4, 2.0), P(-3.6, 17.2, -2.6)], [0.8] * 5, 4, flat=0.3, up=(0, 0, 1)))
    return out


def shawl(k):
    out = []
    out.append(K.loft('shawl', 'shawl', 'lc', [ell(30.6, 2.6, 2.0), ell(29.4, 4.4, 3.0), ell(27.4, 5.0, 3.4, wob=[0.0, 0.08, -0.06, 0.1, 0.0, -0.08, 0.06, 0.0, 0.1, -0.04])]))
    # 背の透けるレースの垂れ（2 枚、下で割れる）
    for s in (-1, 1):
        out.append(K.tube('veil%d' % (s > 0), 'shawl', 'lc', [P(s * 1.6, 29.6, 2.4), P(s * 2.0, 24.0, 3.6), P(s * 2.4, 18.0, 4.2), P(s * 2.8, 13.0, 4.6)], [1.8, 2.0, 2.1, 1.6], 4, flat=0.12, phase=math.pi / 4, up=(1, 0, 0)))
    return out


def head(k):
    v = k['v']
    out = []
    pv = PIV['head']
    out.append(K.tube('neck', 'head', 'lc', [pv + P(0, -1.4, 0.2), pv + P(0, 1.4, 0)], [1.3, 1.2], 6))
    hc = P(0, 33.2, 0.2)
    if v == 'A':  # 後ろ上へ反って長く尖る
        pts = [hc + P(0, -2.6, 0), hc, hc + P(0, 3.0, 1.6), hc + P(0, 6.4, 4.4), hc + P(0, 9.6, 8.4), hc + P(0, 11.4, 12.4)]
        rad = [3.2, 3.5, 3.0, 2.2, 1.2, 0.0]
    elif v == 'B':  # 頭の上で前へ巻く鉤
        pts = [hc + P(0, -2.6, 0), hc, hc + P(0, 3.4, 1.0), hc + P(0, 7.6, 1.2), hc + P(0, 10.0, -1.6), hc + P(0, 9.4, -4.2)]
        rad = [3.2, 3.5, 3.0, 2.0, 1.1, 0.0]
    else:  # 二つの角に割れる
        pts = [hc + P(0, -2.6, 0), hc, hc + P(0, 2.8, 0.8)]
        rad = [3.2, 3.5, 2.8]
        for s in (-1, 1):
            b = hc + P(s * 1.0, 2.4, 0.8)
            out.append(K.tube('horn%d' % (s > 0), 'head', 'cl', [b, b + P(s * 1.6, 3.4, 1.8), b + P(s * 2.6, 7.6, 4.0), b + P(s * 2.8, 10.0, 6.2)], [1.9, 1.4, 0.8, 0.0], 6, tip1=True))
    out.append(K.tube('hood', 'head', 'cl', pts, rad, 8, tip1=(v != 'C'), phase=math.pi / 8))
    out.append(K.blob('mask', 'head', 'dk', P(0, 32.4, -2.6), [2.0, 2.6, 1.0], 7, 4))  # 黒いレースの面
    out.append(K.tube('brim', 'head', 'cl', [P(-2.8, 34.4, -1.8), P(0, 35.4, -3.2), P(2.8, 34.4, -1.8)], [0.9, 1.0, 0.9], 5))  # 頭巾の前の縁
    return out


def arms(k):
    out = []
    # 右（+X）: 竿を握る。袖は雲の広い袖
    a, h = PIV['arm_r'], PIV['pole']
    out.append(K.tube('sleeve_r', 'arm_r', 'cl', [a + P(-1.2, 0.6, 0), a + P(0.6, -3.6, -0.4), h + P(0, 3.4, 0.2)], [1.8, 1.9, 2.4], 7))
    out.append(K.blob('cuff_r', 'arm_r', 'cl', h + P(0, 1.0, 0.0), [2.4, 2.4, 2.4], 7, 4))  # 竿を呑む大きな雲の袖口（竿が真ん中を通る）
    for j, ang in enumerate((-50, 10, 70)):  # 袖口の下で竿に掛かる黒い指
        t = math.radians(ang)
        d = P(math.sin(t), 0, -math.cos(t))
        out.append(K.tube('fing_r%d' % j, 'arm_r', 'lc', [h + d * 0.9 + P(0, -0.6, 0), h + d * 0.75 + P(0, -1.8 - 0.3 * j, 0)], [0.32, 0.26], 4))
    a = PIV['arm_l']
    hl = P(-5.8, 18.4, -0.4)
    out.append(K.tube('sleeve_l', 'arm_l', 'cl', [a + P(1.2, 0.6, 0), a + P(-0.6, -3.6, 0), hl + P(0, 3.0, 0)], [1.8, 1.9, 2.3], 7))
    out.append(K.blob('cuff_l', 'arm_l', 'cl', hl + P(0, 2.2, 0), [2.3, 1.1, 2.3], 7, 3))
    out.append(K.blob('hand_l', 'arm_l', 'lc', hl, [1.1, 1.5, 1.1], 6, 3))
    for j, dx in enumerate((-0.5, 0.0, 0.5)):  # 長い黒い指
        out.append(K.tube('finger%d' % j, 'arm_l', 'lc', [hl + P(dx, -0.6, 0), hl + P(dx * 1.4, -2.4, -0.4), hl + P(dx * 1.6, -3.4, 0.2)], [0.3, 0.25, 0.0], 4, tip1=True))
    return out


def pole(k):
    out = []
    h = PIV['pole']
    c = PIV['sw_clapper']
    out.append(K.tube('pole', 'pole', 'pl', [h + P(0, -10.0, 0), h + P(0, 10.0, 0), P(6.4, 42.0, -1.8), P(6.8, 45.2, -1.8), P(7.8, 46.4, -1.8), P(8.4, 45.6, -1.8), c + P(0, 0.6, 0)], [0.5, 0.48, 0.46, 0.44, 0.42, 0.4, 0.38], 5))
    out.append(K.tube('pole_foot', 'pole', 'br', [h + P(0, -10.6, 0), h + P(0, -9.0, 0)], [0.7, 0.6], 5))
    out.append(K.tube('pole_band', 'pole', 'br', [h + P(0, 2.0, 0), h + P(0, 3.2, 0)], [0.65, 0.65], 5))
    # 鐘（口は下、舌と口の内が光る）
    prof = ((1.4, 0.5), (0.6, 1.1), (-1.2, 1.5), (-2.8, 1.9), (-3.4, 2.2))
    out.append(K.loft('bell', 'sw_clapper', 'br', [ell(c[1] + dy, r, r, c[0], c[2], 10) for dy, r in prof]))
    out.append(K.loft('bell_mouth', 'sw_clapper', 'gl', [ell(c[1] - 3.2, 1.9, 1.9, c[0], c[2], 10), ell(c[1] - 3.0, 1.6, 1.6, c[0], c[2], 10)]))
    out.append(K.tube('tongue', 'sw_clapper', 'gl', [c + P(0, -1.0, 0), c + P(0, -3.6, 0)], [0.3, 0.25], 4))
    out.append(K.blob('tongue_ball', 'sw_clapper', 'gl', c + P(0, -3.9, 0), [0.6, 0.6, 0.6], 5, 3))
    return out


def hipbells(k):
    out = []
    hb = PIV['hipbell']
    ring = [P(hb[0] + 2.6 * math.sin(a), hb[1] + 0.3 * math.cos(a * 2), hb[2] - 2.6 * math.cos(a) + 0.4) for a in np.linspace(-1.4, 1.4, 7)]
    out.append(K.tube('hip_cord', 'hipbell', 'lc', [hb + P(1.4, 0.2, 0.4)] + ring + [hb + P(1.4, -0.2, 0.8)], [0.32] * (len(ring) + 2), 4))
    for j in range(5):
        b = PIV['sw_hipbell%d' % j]
        bone = 'sw_hipbell%d' % j
        inn = hb + (b - hb) * 0.2 + P(0, 0.4, 0)
        out.append(K.tube('hb_cord%d' % j, bone, 'lc', [inn, b + P(0, 0.4, 0), b + P(0, -0.8, 0)], [0.22, 0.2, 0.2], 4))
        prof = ((-0.6, 0.35), (-1.0, 0.7), (-1.9, 0.9), (-2.4, 1.05))
        out.append(K.loft('hb_bell%d' % j, bone, 'br', [ell(b[1] + dy, r, r, b[0], b[2], 8) for dy, r in prof]))
    return out


def legs(k):
    out = []
    for bone in ('leg_l', 'leg_r'):
        pv = PIV[bone]
        x = pv[0]
        out.append(K.tube('thigh_' + bone[-1], bone, 'cl', [pv + P(0, 0.6, 0), P(x, 10.4, -0.2), P(x * 1.05, 3.0, 0.2), P(x * 1.1, 0.6, -1.4)], [1.3, 1.0, 0.7, 0.0], 6, tip1=True))
        for j, (y, r, dx, dz) in enumerate(((10.2, 1.9, 0.3, 0.2), (7.4, 1.5, -0.3, -0.2), (4.8, 1.1, 0.2, 0.3), (2.6, 0.8, -0.1, 0.0))):  # 溶ける雲の塊
            out.append(K.blob('cloud%d_%s' % (j, bone[-1]), bone, 'cl', P(x + dx, y, dz), [r, r * 0.8, r], 6, 3))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return body(k) + shawl(k) + head(k) + arms(k) + pole(k) + hipbells(k) + legs(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 後ろ上へ反って尖る頭巾・まっすぐの衣', 'B': 'B 前へ巻く鉤の頭巾・鐘の形の衣', 'C': 'C 二つの角の頭巾・雲の段の衣'}


def sil_sheet(out):
    views = [('前', 180, 5), ('横', 90, 5), ('斜め', 145, 12), ('斜め後ろ', 35, 12)]
    W, H_ = 260, 340
    sheet = Image.new('RGBA', (W * 4, (H_ + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('ABC'):
        y = r * (H_ + 30)
        F = build(v)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H_), 5.6, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/founder_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='founder')
        print('parts', len(F), 'tris', tri_count(F))
