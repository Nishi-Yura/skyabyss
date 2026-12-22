# -*- coding: utf-8 -*-
"""避雷の像 abyss_lightning_idol のメッシュの出発点（12/04。道具は lordmesh.py。段は abyss_lightning_idol_s1〜s3）。

  python -I tools/models/mob/lidol_gen.py sil [<出力.png>]          # シルエット 3 案（形 1）
  python -I tools/models/mob/lidol_gen.py bb <案> <出力.bbmodel> [段]
モチーフ（abyss_lightning_idol_final.py・ラフ A「角柱の像」）: 雷の層の像。両腕を上げて雷を集め、予告の光の後に落とす。
前は -Z、arm_l は -X 側。骨は今の geo のまま（root > body > head / arm_l / arm_r / leg_l / leg_r。台は root）。
段: 1 角に切った凝灰の像・台・胸の雷の筋・頭上の避雷の棒・銅の肩当てと帯 / 2 棒が三つ叉・眼が大きな穴・胸の割れ目が増える /
3 頭の上半分が割れて浮き、棒の先が離れて浮き、右の前腕が欠けて浮く。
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
SKEL = json.loads((ROOT / 'tools/sources/abyss_lightning_idol_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 18, 0)
PICK_V = 'C'
STAGE = 1
Q = math.pi / 4  # 4 面の柱の角を前に向けない（面を前に向ける）


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}
UX = (1, 0, 0)  # 縦の柱を前後に薄くする向き


def base(k):
    v = k['v']
    out = []
    if v == 'B':  # 柱のトーテム: 脚の代わりに一本の柱（左右の脚の骨に半分ずつ）
        for nm, s in (('leg_l', -1), ('leg_r', 1)):
            l = PIV[nm]
            out.append(K.tube(nm + '_p', nm, 'tf', [P(s * 1.6, 2.0, 0), P(s * 1.8, 7.0, 0), l + P(-s * 0.2, 0.8, 0)], [2.4, 2.6, 2.8], 4, phase=Q))
        return out
    for nm, s in (('leg_l', -1), ('leg_r', 1)):
        l = PIV[nm]
        out.append(K.tube(nm + '_t', nm, 'tf', [l + P(0, 3.0, 0), l + P(s * 0.4, -5.0, -0.2)], [2.2, 1.9], 4, phase=Q))
        out.append(K.tube(nm + '_base', nm, 'tf', [P(s * 2.8, 0, -0.4), P(s * 2.8, 1.4, -0.4), P(s * 2.8, 2.6, -0.4)], [3.2, 3.0, 2.4], 4, phase=Q))  # 足ごとの石の台座（歩くと一緒に動く）
        out.append(K.tube(nm + '_s', nm, 'tf', [l + P(s * 0.4, -5.4, -0.2), l + P(s * 0.6, -9.6, 0.2)], [1.9, 2.3], 4, phase=Q))
        out.append(K.tube(nm + '_k', nm, 'cu', [l + P(s * 0.4, -4.4, -0.2), l + P(s * 0.4, -6.0, -0.2)], [2.5, 2.5], 4, phase=Q))  # 膝の銅の輪
    return out


def torso(k):
    v, st = k['v'], k['st']
    out = []
    b = PIV['body']
    if v == 'B':
        out.append(K.tube('trunk', 'body', 'tf', [b + P(0, -0.6, 0), b + P(0, 6.0, 0), b + P(0, 11.8, 0)], [4.0, 4.4, 4.6], 6, flat=0.7, up=UX))
    else:  # 下が細く肩が張る角柱（逆三角）
        out.append(K.tube('trunk', 'body', 'tf', [b + P(0, -0.6, 0), b + P(0, 5.0, 0), b + P(0, 11.6, 0)], [3.8, 4.6, 6.0], 4, flat=0.8, up=UX, phase=Q))
    out.append(K.tube('belt', 'body', 'cu', [b + P(0, -0.2, 0), b + P(0, 1.6, 0)], [4.4, 4.4], 4, flat=0.84, up=UX, phase=Q))
    for nm_, z_ in (('flapf', -1), ('flapb', 1)):  # 帯から前後に垂れる石の布（像らしい裾）
        out.append(K.tube(nm_, 'body', 'tf', [b + P(0, 0.4, z_ * 2.2), b + P(0, -4.0, z_ * 2.8), b + P(0, -7.4, z_ * 2.9)], [2.6, 2.4, 2.2], 4, flat=0.3, up=(0, 0, 1), phase=Q))
    out.append(K.tube('chest', 'body', 'tf', [b + P(0, 4.0, -1.8), b + P(0, 10.0, -2.2)], [2.6, 3.0], 4, flat=0.4, up=UX, phase=Q))  # 胸の板（雷の筋を刻む）
    out.append(K.tube('disc', 'body', 'cu', [b + P(0, 7.0, -3.4), b + P(0, 7.0, -4.2)], [2.4, 2.4], 8, phase=math.pi / 8))  # 胸の銅の円板（雷を受ける皿）
    return out


def head(k):
    v, st = k['v'], k['st']
    out = []
    h = PIV['head']
    if v == 'B':  # 円い面（仮面）
        out.append(K.tube('neck', 'head', 'tf', [h + P(0, -1.0, 0), h + P(0, 1.4, 0)], [2.0, 2.0], 4, phase=Q))
        out.append(K.blob('mask', 'head', 'tf', h + P(0, 4.0, -0.6), [4.2, 4.2, 1.6], 10, 3))
    elif st >= 3:  # 頭の上半分が割れて浮く
        out.append(K.tube('skull', 'head', 'tf', [h + P(0, -0.4, 0), h + P(0, 3.4, 0)], [3.0, 3.3], 4, phase=Q))
        out.append(K.tube('skulltop', 'head', 'tf', [h + P(-0.6, 5.6, 0.2), h + P(-1.0, 8.4, 0.6)], [3.2, 2.6], 4, phase=Q + 0.25))
    else:
        r = (2.6, 2.9) if v == 'C' else (3.0, 3.5)
        out.append(K.tube('skull', 'head', 'tf', [h + P(0, -0.4, 0), h + P(0, 4.4, 0), h + P(0, 7.4, 0)], [r[0], r[1], 0.8], 4, phase=Q))  # 四角錐の兜
    if v != 'B':
        out.append(K.tube('band', 'head', 'cu', [h + P(0, 3.4, 0), h + P(0, 4.6, 0)], [3.7, 3.7], 4, phase=Q) if st < 3 else
                   K.tube('band', 'head', 'cu', [h + P(0, 2.4, 0), h + P(0, 3.4, 0)], [3.5, 3.5], 4, phase=Q))
    er = 0.55 if st == 1 else 0.85
    ez = -2.5 if v != 'B' else -2.2
    ey = 2.0 if v != 'B' else 4.2
    for s in (-1, 1):
        out.append(K.blob('eye%d' % (s > 0), 'head', 'dk', h + P(s * 1.2, ey, ez), [er, er * 0.8, 0.5], 6, 2))
        out.append(K.blob('eyel%d' % (s > 0), 'head', 'gl', h + P(s * 1.2, ey, ez - 0.35), [0.35, 0.3, 0.2], 4, 2))
    top = h + P(0, 6.0, 0) if not (st >= 3 and v != 'B') else h + P(-1.0, 8.2, 0.6)
    if v == 'B':
        top = h + P(0, 7.6, -0.4)
    rod_tip = top + P(0, 6.0, 0)
    if st < 3:
        out.append(K.tube('rod', 'head', 'cu', [top - P(0, 0.8, 0), rod_tip], [0.6, 0.45], 4))
        out.append(K.blob('rodtip', 'head', 'gl', rod_tip + P(0, 0.8, 0), [1.0, 1.4, 1.0], 4, 2))
    else:  # 棒の先が折れて離れて浮く
        out.append(K.tube('rod', 'head', 'cu', [top - P(0, 0.8, 0), top + P(0.6, 3.0, 0)], [0.6, 0.5], 4))
        out.append(K.tube('rodf', 'head', 'cu', [top + P(1.4, 4.6, 0), top + P(2.4, 7.4, 0)], [0.5, 0.4], 4))
        out.append(K.blob('rodtip', 'head', 'gl', top + P(2.6, 8.6, 0), [1.0, 1.4, 1.0], 4, 2))
    if st >= 2 or v == 'B':  # 三つ叉
        for s in (-1, 1):
            p0 = top + P(0, 2.0, 0)
            p1 = p0 + P(s * 2.6, 3.4, 0)
            out.append(K.tube('prong%d' % (s > 0), 'head', 'cu', [p0, p0 + P(s * 1.8, 1.0, 0), p1], [0.4, 0.4, 0.35], 4))
            out.append(K.blob('prongtip%d' % (s > 0), 'head', 'gl', p1 + P(0, 0.6, 0), [0.6, 0.9, 0.6], 4, 2))
    return out


def arms(k):
    v, st = k['v'], k['st']
    out = []
    for nm in ('arm_l', 'arm_r'):
        a = PIV[nm]
        s = -1 if a[0] < 0 else 1
        lo = 9.0 if v == 'C' else 13.0
        sh = a + P(s * 1.4, 0.2, 0)
        el = a + P(s * 2.2, -(21 - lo) * 0.5, 0.2)
        wr = a + P(s * 2.0, -(21 - lo), -0.2)
        out.append(K.tube(nm + '_u', nm, 'tf', [a + P(-s * 0.6, 0.2, 0), sh, el], [1.8, 1.9, 1.6], 4, phase=Q))
        if st >= 3 and s > 0:  # 右の前腕が欠けて浮く
            off = P(s * 1.6, -1.6, -1.2)
            out.append(K.tube(nm + '_f', nm, 'tf', [el + off + P(0, -0.6, 0), wr + off], [1.5, 1.6], 4, phase=Q + 0.3))
            out.append(K.blob(nm + '_h', nm, 'tf', wr + off + P(0, -1.2, 0), [1.8, 1.6, 1.6], 4, 2))
        else:
            out.append(K.tube(nm + '_f', nm, 'tf', [el, wr], [1.6, 1.5], 4, phase=Q))
            out.append(K.tube(nm + '_br', nm, 'cu', [el + (wr - el) * 0.35, el + (wr - el) * 0.85], [2.0, 2.1], 4, phase=Q))  # 銅の籠手
            out.append(K.blob(nm + '_h', nm, 'tf', wr + P(0, -1.2, 0), [1.8, 1.6, 1.6], 4, 2))
        pr = [4.6, 2.8, 3.8] if v == 'C' else [2.8, 1.6, 3.0]
        py = 3.0 if v == 'C' else 1.6
        out.append(K.blob(nm + '_pd', nm, 'cu', a + P(s * 1.8, py, 0), pr, 4, 2))  # 銅の肩当て（角の立つ 4 面）
    return out


def build(v=None, st=None):
    if v is None:  # 12/23: the shape in use lives in abyss_forms.py; a / b / c below are the 12/04 roughs
        import abyss_forms
        return abyss_forms.build('lightning_idol', PIV, st or STAGE or 1)
    v = v or PICK_V
    k = dict(v=v, st=st or STAGE or 1)
    return base(k) + torso(k) + head(k) + arms(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 逆三角の角柱の像', 'B': 'B 柱のトーテムに円い面・三つ叉', 'C': 'C 大きな肩当て・小さな頭・長い腕'}


def sil_sheet(out):
    views = [('前', 0, 0), ('横', 90, 0), ('斜め', -35, 15)]
    W, H = 300, 300
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('ABC'):
        F = build(v, 1)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 6.0, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/abyss_lightning_idol_mesh_sil_1204.png'))
    elif cmd == 'bb':
        st = int(sys.argv[4]) if len(sys.argv) > 4 else 1
        F = build(sys.argv[2], st)
        K.to_bb(F, skeleton(), sys.argv[3], name='abyss_lightning_idol_s%d' % st)
        print('parts', len(F), 'tris', tri_count(F))
