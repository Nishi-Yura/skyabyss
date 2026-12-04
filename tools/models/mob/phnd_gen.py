# -*- coding: utf-8 -*-
"""巡礼者の手 pilgrim_hand のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/phnd_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/phnd_gen.py bb <案> <出力.bbmodel>
モチーフ（pilgrim_hand_final.py）: 終章のラスボス「雲上の巡礼者」の第 1 形態。輪の外の東西から二つ、雲から立ち上がる大きな手。叩きつけ・削る。
前 -Z が掌。雲の塊から斜め後ろへ傾いて立つ太い前腕、厚い掌、節ごとに少し前へ曲がった長い指 4 本と横へ開いた親指（-X）。
甲に大きな針が刺さったまま糸を垂らす（右の甲から掌へ斜めに抜ける）。人差し指（f1、親指の隣）にだけ金の指輪。手首に淡い金の腕輪。爪は金の縁の明るい板（甲の側）。
関節: 掌の根は前腕の上の端へ差し込む。指と親指の根は支点を中心にした節の玉（掌の上の縁に半分埋まる）。
材質: sk 雲の白の肌 / cg 灰の雲（根元）/ gd 淡い金（腕輪・指輪・爪の縁）/ nl 爪 / ir 鉄の針 / th 糸。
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
SKEL = json.loads((ROOT / 'tools/sources/pilgrim_hand_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 40, 2)
PICK_V = 'C'
STAGE = 0
UX = (1, 0, 0)


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def sq(y, cx, cz, rx, rz, n=16, p=3.0, tz=0.0):
    """角の丸い長方形の輪（y の高さ、x・z の面）。tz は y に応じた後ろへの傾きを外で足す用"""
    out = []
    for i in range(n):
        a = 2 * math.pi * i / n
        c, s = math.cos(a), math.sin(a)
        x = rx * np.sign(c) * abs(c) ** (2 / p)
        z = rz * np.sign(s) * abs(s) ** (2 / p)
        out.append(P(cx + x, y, cz + z + tz))
    return out


def wrist(k):
    v = k['v']
    out = []
    # 前腕: 下から上へ、後ろ（+Z）から前へ少し戻る（斜め後ろへ傾いて立つ）
    rings = [sq(22.0, 0, 9.0, 5.4, 4.6, 14, 2.4), sq(28.0, 0, 7.6, 5.0, 4.2, 14, 2.4), sq(34.0, 0, 5.4, 4.6, 3.8, 14, 2.4), sq(41.0, 0, 2.8, 4.8, 3.2, 14, 2.6)]
    out.append(K.loft('forearm', 'wrist', 'sk', rings))
    # 腕輪
    out.append(K.loft('bracelet', 'wrist', 'gd', [sq(36.2, 0, 4.6, 5.0, 4.1, 14, 2.4), sq(37.8, 0, 4.0, 5.0, 4.0, 14, 2.4)]))
    # 雲の根元: 大中小の塊（前腕の下の端を包む。互いに重ねすぎない）
    big = 1.0 if v == 'A' else 1.25
    cl = [(P(0, 21.0, 8.6), [8.4, 5.6, 7.4]), (P(-8.6, 19.6, 6.0), [4.6, 4.2, 4.2]), (P(8.0, 19.8, 11.0), [4.0, 4.0, 3.8]), (P(2.0, 19.2, 1.4), [3.6, 3.4, 3.2])]
    if v != 'A':
        cl += [(P(-4.0, 18.6, 14.4), [3.4, 3.2, 3.0]), (P(5.4, 25.6, 6.4), [3.0, 2.6, 2.8]), (P(-5.0, 26.4, 9.6), [2.6, 2.2, 2.4])]
    for j, (c, r) in enumerate(cl):
        rr = [x * big for x in r]
        out.append(K.blob('cloud%d' % j, 'wrist', 'cg', c, rr, 10, 5, fn=lambda p, d, c=c, rr=rr: P(p[0], max(p[1], c[1] - rr[1] * 0.35), p[2])))
    return out


def palm(k):
    v = k['v']
    out = []
    # 掌: 厚い板。下（手首）は細く、指の付け根で広い
    rings = [sq(39.0, 0, 2.6, 4.6, 3.0, 16, 2.8), sq(42.0, 0, 1.6, 7.0, 3.2, 16, 3.2), sq(46.0, 0, 0.8, 8.8, 3.1, 16, 3.6), sq(50.0, 0, 0.4, 9.2, 2.8, 16, 3.6), sq(52.4, -0.2, 0.4, 8.4, 2.3, 16, 3.0)]
    # 指の付け根の線を斜めに（小指側 +X が低い）
    rings = [[p_ + P(0, -0.25 * p_[0] * (i / 4), 0) for p_ in r] for i, r in enumerate(rings)]
    out.append(K.loft('palm', 'palm', 'sk', rings, cap0='flat', cap1='flat'))
    # 指の付け根の稜（中指・薬指の支点の高さまで掌を盛り上げる。人差し指の根とは重ねない）
    out.append(K.tube('knuckles', 'palm', 'sk', [P(-4.2, 54.4, -0.4), P(-2.5, 55.0, -0.4), P(2.6, 54.0, -0.4), P(5.0, 53.0, -0.4)], [1.7, 2.0, 2.0, 1.7], 8))
    # 掌の膨らみ（親指の付け根と小指側）
    out.append(K.blob('thenar', 'palm', 'sk', P(-5.6, 42.6, -0.8), [3.0, 3.6, 2.0], 8, 4))
    out.append(K.blob('hypo', 'palm', 'sk', P(5.4, 43.4, -0.6), [2.6, 3.4, 1.8], 8, 4))
    # 甲の針: 右の甲（+X、+Z）から掌（-Z）へ斜めに抜ける大きな鉄の針と、目から垂れる糸
    ns = 1.0 if v == 'A' else 1.3
    a, b = P(6.0, 50.0, 3.0), P(-1.0, 43.5, -2.8)
    d = (a - b) / np.linalg.norm(a - b)
    tail = a + d * 9.0 * ns
    tip = b - d * 3.2 * ns
    out.append(K.tube('needle', 'palm', 'ir', [tip, b, a, tail], [0.0, 0.55 * ns, 0.6 * ns, 0.6 * ns], 6, tip0=True))
    out.append(K.loft('needle_eye', 'palm', 'ir', [[tail + P(0.9 * ns * math.cos(t), 0, 0.9 * ns * math.sin(t)) + d * 0.2 for t in np.linspace(0, 2 * math.pi, 9)[:-1]],
                                                   [tail + P(0.9 * ns * math.cos(t), 0, 0.9 * ns * math.sin(t)) + d * 1.6 for t in np.linspace(0, 2 * math.pi, 9)[:-1]]]))
    out.append(K.tube('thread', 'palm', 'th', [tail + d * 1.0, tail + P(1.2, -4.0, 0.8), tail + P(0.6, -9.0, 1.6), tail + P(1.6, -13.5, 0.6)], [0.3, 0.28, 0.26, 0.0], 4, tip1=True))
    if v == 'C':  # 甲の継ぎ当て
        for j, (c, r) in enumerate(((P(-3.6, 47.0, 3.0), [2.6, 2.4, 0.5]), (P(2.0, 41.6, 3.6), [2.2, 2.0, 0.5]))):
            out.append(K.blob('patch%d' % j, 'palm', 'sk', c, r, 8, 3))
    return out


def finger(name, k, length, ring=False):
    v = k['v']
    pv = PIV[name]
    out = [K.blob(name + '_knuckle', name, 'sk', pv + P(0, 0.2, 0.6), [1.9, 1.9, 1.9], 8, 4)]
    L = length * (1.0 if v == 'A' else 1.12)
    segs = [0.42, 0.33, 0.25]
    pts = [pv + P(0, 0.4, 0.6)]
    ang = 0.0
    for s in segs:
        ang += math.radians(14)  # 節ごとに前（-Z）へ曲がる
        pts.append(pts[-1] + P(0, math.cos(ang), -math.sin(ang)) * L * s)
    r0 = 1.75
    out.append(K.tube(name + '_bone', name, 'sk', pts, [r0, r0 * 0.9, r0 * 0.78, r0 * 0.55], 8))
    for j in (1, 2):
        out.append(K.blob('%s_joint%d' % (name, j), name, 'sk', pts[j], [r0 * (0.95 - 0.12 * j)] * 3, 7, 3))
    # 爪: 甲の側（+Z）の先の板
    tipd = (pts[3] - pts[2]) / np.linalg.norm(pts[3] - pts[2])
    nb = pts[3] - tipd * 1.6 + P(0, 0, r0 * 0.42)
    out.append(K.tube(name + '_nail', name, 'nl', [nb, pts[3] + tipd * 0.2 + P(0, 0, r0 * 0.25)], [r0 * 0.5, r0 * 0.4], 5, flat=0.35, up=UX))
    if ring:
        mid = pts[1] + (pts[2] - pts[1]) * 0.25
        out.append(K.loft(name + '_ring', name, 'gd', [[mid + P(r0 * 1.08 * math.cos(t), -0.5, r0 * 1.08 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 11)[:-1]],
                                                    [mid + P(r0 * 1.08 * math.cos(t), 0.5, r0 * 1.08 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 11)[:-1]]]))
    return out


def thumb(k):
    v = k['v']
    pv = PIV['thumb']
    out = [K.blob('thumb_knuckle', 'thumb', 'sk', pv + P(0.6, 0, 0.8), [2.4, 2.6, 2.2], 8, 4)]
    L = 1.0 if v == 'A' else 1.12
    pts = [pv + P(0.8, 0, 0.6), pv + P(-3.6 * L, 2.6 * L, -0.8), pv + P(-6.0 * L, 5.8 * L, -2.0), pv + P(-7.0 * L, 8.4 * L, -2.8)]
    out.append(K.tube('thumb_bone', 'thumb', 'sk', pts, [2.0, 1.75, 1.45, 1.0], 8))
    out.append(K.blob('thumb_joint', 'thumb', 'sk', pts[2], [1.5, 1.5, 1.5], 7, 3))
    tipd = (pts[3] - pts[2]) / np.linalg.norm(pts[3] - pts[2])
    nb = pts[3] - tipd * 1.4 + P(0, 0, 0.8)
    out.append(K.tube('thumb_nail', 'thumb', 'nl', [nb, pts[3] + tipd * 0.2 + P(0, 0, 0.5)], [0.85, 0.7], 5, flat=0.35, up=UX))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return (wrist(k) + palm(k) + finger('f1', k, 11.0, ring=True) + finger('f2', k, 13.0) + finger('f3', k, 12.2) + finger('f4', k, 9.6) + thumb(k))


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 雲から立つ手（ラフ）', 'B': 'B 長い指・大きな針・厚い雲', 'C': 'C B に甲の継ぎ当て'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め後ろ', 150, 15)]
    W, H = 300, 320
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('ABC'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 6.0, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/pilgrim_hand_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='pilgrim_hand')
        print('parts', len(F), 'tris', tri_count(F))
