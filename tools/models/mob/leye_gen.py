# -*- coding: utf-8 -*-
"""灯守の目 lamp_eye のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/leye_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/leye_gen.py bb <案> <出力.bbmodel>
モチーフ（lamp_eye_final.py）: 終章の島 2「灯の島」の主。灯台の灯の籠に宿った一つ目で、宙に浮く。前は -Z。shutter_l は -X。
下は段で細る受け皿と垂れる滴の飾り・八つ角の星形の床と 7 本の柱（前は開く）・大きく張り出した八つ角の星形の笠の屋根と換気の玉・
傾いた避雷の針と片側の風見・籠の左上と右下に浮く割れたレンズ・籠の中の暗い目玉と前の段の枠（レンズの輪）・
目の左右から後ろへ並ぶ弧の鎧戸（左右 3 枚。閉じるとき Y に 100° 回って前を塞ぐ。床と屋根の間を滑る）。
材質: cw 雲の灰白 / fr 深い灰青の枠と柱 / ey 目玉（深い灰青。虹彩の同心の白い輪は絵で光る）/ ln 割れたレンズ（淡い硝子）。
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
SKEL = json.loads((ROOT / 'tools/sources/lamp_eye_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 24, 0)
PICK_V = 'B'
STAGE = 0
EYE_C = (0.0, 22.0, 0.0)


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def ring(y, r, n=8, rot=0.0):
    return [P(r * math.sin(math.radians(rot + i * 360.0 / n)), y, -r * math.cos(math.radians(rot + i * 360.0 / n))) for i in range(n)]


def star(y, ro, ri=None, rot=0.0):
    """八つ角の星（外の角 8・内の角 8 の 16 点）"""
    ri = ri if ri is not None else ro * 0.8
    pts = []
    for i in range(16):
        a = math.radians(rot + i * 22.5)
        r = ro if i % 2 == 0 else ri
        pts.append(P(r * math.sin(a), y, -r * math.cos(a)))
    return pts


def arc_slab(name, bone, mat, c, r0, r1, a0, a1, y0, y1, n=4, axis='y'):
    """円柱の面に沿う弧の板（中心 c、半径 r0〜r1、角度 a0〜a1 度。前 -Z が 0°、+X 側が正）"""
    rings = []
    for a in np.linspace(a0, a1, n):
        t = math.radians(a)
        d = P(math.sin(t), 0, -math.cos(t))
        rings.append([c + d * r0 + P(0, y0, 0), c + d * r0 + P(0, y1, 0), c + d * r1 + P(0, y1, 0), c + d * r1 + P(0, y0, 0)])
    return K.loft(name, bone, mat, rings)


def cage(k):
    v = k['v']
    out = []
    # 受け皿（段で細る八角）と先の滴
    prof = [(13.0, 8.0), (11.6, 7.0), (10.4, 6.6), (10.0, 5.0), (8.0, 4.6), (7.6, 3.0), (5.4, 2.6), (5.0, 1.5), (2.2, 1.1)]
    out.append(K.loft('saucer', 'cage', 'cw', [ring(y, r, 8, 22.5) for y, r in prof], cap0='flat', cap1='tip', tip1=P(0, -0.6 if v != 'C' else -3.0, 0)))
    for i in range(8):  # 床の縁から垂れる滴
        a = math.radians(i * 45.0)
        p = P(7.4 * math.sin(a), 10.9, -7.4 * math.cos(a))
        out.append(K.tube('drip%d' % i, 'cage', 'fr', [p + P(0, 0.9, 0), p, p + P(0, -1.6 if v != 'C' else -2.8, 0)], [0.55, 0.6, 0.0], 5, tip1=True))
    # 八つ角の星形の床
    out.append(K.loft('floor', 'cage', 'fr', [star(12.8, 9.4, 7.6), star(14.0, 9.4, 7.6)]))
    # 7 本の柱（前は開く）
    for i in range(1, 8):
        a = math.radians(i * 45.0)
        b = P(10.2 * math.sin(a), 13.8, -10.2 * math.cos(a))
        out.append(K.tube('pillar%d' % i, 'cage', 'fr', [b, b + P(0, 8.6, 0), b + P(0, 17.6, 0)], [0.8, 0.7, 0.8], 6))
    # 星形の笠の屋根（大きく張り出す）
    roof = [star(31.2, 10.8, 8.8), star(32.6, 14.7, 11.0), star(33.6, 14.7, 11.0), star(34.6, 9.6, 8.0), star(37.0, 7.0, 6.0),
            star(39.4, 4.8, 4.2), star(41.4, 3.2, 2.8), star(43.6, 1.8, 1.6)]
    out.append(K.loft('roof', 'cage', 'cw', roof))
    if v == 'B':  # 星の角の先が上へ反る
        for i in range(8):
            a = math.radians(i * 45.0)
            d = P(math.sin(a), 0, -math.cos(a))
            out.append(K.tube('curl%d' % i, 'cage', 'cw', [d * 13.6 + P(0, 33.1, 0), d * 15.4 + P(0, 33.6, 0), d * 16.2 + P(0, 35.4, 0)], [0.9, 0.6, 0.0], 5, tip1=True))
    out.append(K.blob('vent', 'cage', 'cw', P(0, 44.8, 0), [1.9, 1.6, 1.9], 8, 4))
    # 傾いた避雷の針と片側の風見
    rod = [P(0.4, 45.6, 0.2), P(1.6, 48.0, 0.6), P(3.0, 50.4, 1.0)]
    out.append(K.tube('rod', 'cage', 'fr', rod, [0.4, 0.3, 0.0], 5, tip1=True))
    out.append(K.tube('vane_arm', 'cage', 'fr', [P(1.4, 47.6, 0.5), P(-2.6, 47.4, 0.5), P(-6.6, 47.2, 0.5)], [0.25, 0.22, 0.2], 4))
    out.append(K.tube('vane_flag', 'cage', 'cw', [P(-3.6, 47.4, 0.5), P(-6.4, 47.6, 0.5)], [1.4, 0.0], 4, tip1=True, flat=0.2, up=(0, 1, 0)))
    out.append(K.tube('vane_tip', 'cage', 'fr', [P(1.2, 47.6, 0.5), P(2.6, 47.7, 0.5)], [0.55, 0.0], 4, tip1=True))
    # 浮く割れたレンズ（左上・右下。籠に細い腕で留まる）
    lens = [(-1, 24.0, 300.0, 1.0), (1, 14.0, 110.0, 0.8)]
    if v == 'C':
        lens.append((1, 27.0, 70.0, 0.7))
    for i, (s, yc, ang, sc) in enumerate(lens):
        c = P(0, yc, 0)
        a0, a1 = ang - 18 * sc, ang + 18 * sc
        out.append(arc_slab('lens%d' % i, 'cage', 'ln', c, 13.2, 14.4, a0, a1, -4.0 * sc, 4.0 * sc, 4))
        out.append(arc_slab('lensb%d' % i, 'cage', 'ln', c, 14.4, 15.2, a0 + 6 * sc, a1 - 6 * sc, -2.6 * sc, 2.6 * sc, 3))
        t = math.radians(ang)
        d = P(math.sin(t), 0, -math.cos(t))
        out.append(K.tube('lensarm%d' % i, 'cage', 'fr', [d * 10.4 + c, d * 13.4 + c], [0.35, 0.35], 4))
    return out


def eye(k):
    out = []
    c = P(*EYE_C)
    out.append(K.blob('eyeball', 'eye', 'ey', c, [6.0, 6.0, 6.0], 12, 6))
    for i, (r, z, t) in enumerate(((5.2, -3.4, 0.6), (3.8, -4.9, 0.45))):  # 前の段の枠（レンズの輪）
        pts = [c + P(r * math.cos(a), r * math.sin(a), z) for a in np.linspace(0, 2 * math.pi, 17)]
        out.append(K.tube('frame%d' % i, 'eye', 'fr', pts, [t] * len(pts), 5))
    return out


def shutters(k):
    out = []
    c = P(0, 0, 0)
    for bone, s in (('shutter_l', -1), ('shutter_r', 1)):
        for j, a in enumerate((98.0, 132.0, 166.0)):
            out.append(arc_slab('%s%d' % (bone, j), bone, 'cw', c, 8.3, 9.1, s * (a - 16), s * (a + 16), 13.6, 31.4, 4))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return cage(k) + eye(k) + shutters(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 宙に浮く灯室（ラフ）', 'B': 'B 屋根の角が反る', 'C': 'C レンズ 3 枚と長い滴'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', -35, 20)]
    W, H = 300, 300
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('ABC'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 4.8, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/lamp_eye_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='lamp_eye')
        print('parts', len(F), 'tris', tri_count(F))
