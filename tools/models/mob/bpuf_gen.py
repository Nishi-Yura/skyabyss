# -*- coding: utf-8 -*-
"""泡吹き bubble_puffer のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/bpuf_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/bpuf_gen.py bb <案> <出力.bbmodel>
モチーフ（bubble_puffer_final.py）: 潮の背の部屋に浮く棘玉の魚。頬をふくらませて泡を吐き、人が寄るとふくらんで棘で刺す。
まんまるの玉・前へすぼめた小さな泡を吹く口（上に白い前歯）・前寄りに出た濁った白目（縦の瞳）と重いまぶた・玉から四方へ短い棘（骨 spines。
ふくらむと 1.12 倍で外へ出るので根を深く沈める）・斜め後ろへ開く扇の胸びれ・後ろの丸い尾びれ。光る所は濁った白目だけ。
geo の座標では口が +Z・尾が -Z（root が Y に 180° 回る）。骨は今の geo のまま（root > body > spines / fin_l / fin_r / tail）。
材質: sk 皮（背は青緑、腹は生成り。絵で分ける）/ sp 棘 / fn ひれの膜 / ey 白目 / dk 瞳と口の奥 / wt 前歯。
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
SKEL = json.loads((ROOT / 'tools/sources/bubble_puffer_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 6.5, 0)
PICK_V = 'A'
STAGE = 0
UY = (0, 1, 0)
UX = (1, 0, 0)
C0 = np.array([0, 6.5, 0.5])
RB = np.array([6.6, 5.6, 6.4])


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


def _dirs(v):
    ds = []
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            for c in (-1, 0, 1):
                if (a, b, c) == (0, 0, 0):
                    continue
                n = abs(a) + abs(b) + abs(c)
                if v == 'B' and n == 2:
                    continue
                ds.append(np.array([a, b, c], float))
    out = []
    for d in ds:
        d = d / np.linalg.norm(d)
        if d[2] > 0.6:  # 口の前はあける
            continue
        if abs(d[0]) > 0.5 and d[1] > 0.3 and d[2] > 0.3:  # 目の上
            continue
        if d[2] < -0.9:  # 尾の付け根
            continue
        out.append(d)
    return out


def body(k):
    v = k['v']
    out = []
    out.append(K.blob('ball', 'body', 'sk', C0, list(RB), 10, 6))
    # すぼめた口と前歯
    lip = 2.0 if v != 'C' else 2.5
    out.append(K.tube('mouth', 'body', 'sk', [P(0, 5.0, 5.6), P(0, 4.8, 7.6), P(0, 4.7, 8.3)], [lip, lip * 0.85, lip * 0.8], 8, phase=math.pi / 8))
    out.append(K.tube('mouth_hole', 'body', 'dk', [P(0, 4.7, 8.25), P(0, 4.7, 8.4)], [lip * 0.5, lip * 0.5], 8, phase=math.pi / 8))
    out.append(K.tube('teeth', 'body', 'wt', [P(0, 5.5, 8.1), P(0, 5.5, 8.55)], [0.9, 0.9], 4, flat=0.4, up=UX, phase=math.pi / 4))
    # 前寄りに出た白目・縦の瞳・重いまぶた
    for s in (-1, 1):
        sd = 'l' if s > 0 else 'r'
        e = P(s * 5.7, 8.6, 4.0)
        out.append(K.blob('eye_' + sd, 'body', 'ey', e, [1.75, 1.75, 1.75], 7, 4))
        out.append(K.blob('pupil_' + sd, 'body', 'dk', e + P(s * 1.55, 0.0, 0.6), [0.22, 0.95, 0.4], 4, 3))
        out.append(K.tube('lid_' + sd, 'body', 'sk', [e + P(-s * 0.6, 0.9, -0.2), e + P(s * 1.0, 0.75, 0.0)], [2.05, 1.85], 8, flat=0.42, up=(0, 0, 1), phase=math.pi / 8))
    return out


def spines(k):
    v = k['v']
    out = []
    ln = 2.4 if v == 'A' else (3.8 if v == 'B' else 1.7)
    rr = 0.6 if v != 'B' else 0.75
    for i, d in enumerate(_dirs(v)):
        # 楕円の玉の面までの距離
        t = 1.0 / math.sqrt(((d / RB) ** 2).sum())
        root = C0 + d * (t - 1.6)
        tip = C0 + d * (t + ln)
        out.append(K.tube('sp%d' % i, 'spines', 'sp', [root, tip], [rr, 0.0], 4, tip1=True))
    return out


def fins(k):
    out = []
    for nm in ('fin_l', 'fin_r'):
        s = 1 if nm == 'fin_l' else -1
        out.append(K.tube(nm + '_m', nm, 'fn', [P(s * 4.8, 5.2, 1.0), P(s * 6.6, 5.3, -0.8), P(s * 8.0, 5.4, -3.2)], [0.9, 1.9, 2.8], 6, flat=0.12, up=UY))
    out.append(K.tube('peduncle', 'tail', 'sk', [P(0, 6.5, -3.6), P(0, 6.5, -8.4)], [2.3, 1.5], 7))
    out.append(K.tube('tailfin', 'tail', 'fn', [P(0, 6.5, -8.0), P(0, 6.5, -11.0), P(0, 6.5, -13.8)], [1.5, 3.6, 4.2], 8, flat=0.1, up=UY))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return body(k) + spines(k) + fins(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 四方と斜めの短い棘（ラフ）', 'B': 'B 少ない長い棘（雲丹のよう）', 'C': 'C 細かく短い棘・厚い唇'}


def sil_sheet(out):
    views = [('前', 180, 5), ('横', 90, 5), ('斜め', 145, 20)]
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
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/bubble_puffer_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='bubble_puffer')
        print('parts', len(F), 'tris', tri_count(F))
