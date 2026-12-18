# -*- coding: utf-8 -*-
"""灰ひきずり ash_dragger のメッシュの出発点（12/04 夜、docs/STYLE.md。道具は lordmesh.py）。

  python -I tools/models/mob/adrag_gen.py sil [<出力.png>]        # シルエット 3 案（背の作りが違う 3 つ）
  python -I tools/models/mob/adrag_gen.py bb <案> <出力.bbmodel>
モチーフ（AshDragger.java）: 章四の追いかけっこの相手（敵意なし）。灰を引きずって歩き、人が近いと丸まって窯へ転がる。
小さな団子虫: 弓なりの節の殻、6 本の短い脚、尾に引きずる灰の袋。骨の名前と支点は今の geo と同じ（前 = -Z、leg_l は -X 側）。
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
SKEL = json.loads((ROOT / 'tools/sources/ash_dragger_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 4, 0)
PICK_V = 'A'


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def arch(name, bone, z, w, h, t, mat='sh', n=9):
    """節の殻 1 枚: z の位置で左右へ半円に反る板（前後の厚み t）。"""
    pts = [P(math.cos(a) * w, 3.0 + math.sin(a) * h, z) for a in np.linspace(-0.15, math.pi + 0.15, n)]
    return K.tube(name, bone, mat, pts, t, 4, flat=0.55, up=(0, 0, 1))


# ---- 胴 ------------------------------------------------------------------
def torso(k):
    v = k['v']
    out = []
    out.append(K.blob('core', 'body', 'sk', P(0, 4.0, 0.0), [3.8, 2.8, 5.6], 8, 4))
    if v == 'A':  # 団子虫: 7 枚の節の殻が重なる（真ん中が一番大きい）
        for i in range(7):
            z = -4.2 + i * 1.4
            sc = 1.0 - abs(i - 3) * 0.08
            out.append(arch('seg%d' % i, 'body', z, 4.4 * sc, 3.6 * sc, 1.0))
    elif v == 'B':  # 帯の甲: 丸い甲に 4 本の帯
        out.append(K.blob('dome', 'body', 'sh', P(0, 4.6, 0.0), [4.6, 3.6, 6.0], 10, 5))
        for i in range(4):
            out.append(arch('band%d' % i, 'body', -3.0 + i * 2.0, 4.6, 3.6, 0.5, mat='ri'))
    else:  # C 燠の棘: 丸い背に燠の色の短い棘が並ぶ
        out.append(K.blob('dome', 'body', 'sh', P(0, 4.6, 0.0), [4.4, 3.4, 5.8], 10, 5))
        for i in range(8):
            a = i * 0.8
            q = P(math.sin(a) * 2.6, 7.2, -4.0 + i * 1.1)
            out.append(K.tube('sp%d' % i, 'body', 'ri', [q, q + P(math.sin(a) * 0.8, 1.8, 0.4)], [0.7, 0.0], 4, tip1=True))
    return out


# ---- 頭・尾 --------------------------------------------------------------
def head(k):
    out = []
    h = PIV['head']
    out.append(K.blob('hplate', 'head', 'sh', h + P(0, 0.4, -0.6), [3.2, 2.2, 2.0], 8, 3))
    out.append(K.blob('face', 'head', 'sk', h + P(0, -0.4, -1.4), [2.4, 1.6, 1.4], 8, 3))
    for s in (-1, 1):
        out.append(K.blob('eye%d' % (s > 0), 'head', 'gl', h + P(s * 1.2, 0.0, -2.6), [0.45, 0.45, 0.35], 4, 2))
        out.append(K.tube('ant%d' % (s > 0), 'head', 'sk', [h + P(s * 1.4, 0.4, -2.2), h + P(s * 3.4, 1.4, -4.6), h + P(s * 4.6, 0.6, -6.2)], [0.3, 0.25, 0.0], 4, tip1=True))
    t = PIV['tail']
    out.append(K.tube('tstalk', 'tail', 'sk', [t + P(0, 0.0, -1.0), t + P(0, -0.6, 1.4)], [1.0, 0.8], 5))
    # 引きずる灰の袋（尾から垂れて地をこする、口が絞ってある）
    out.append(K.tube('cord', 'tail', 'rp', [t + P(0, -0.6, 1.2), t + P(0.4, -1.8, 2.8)], [0.4, 0.4], 4))
    out.append(K.blob('sack', 'tail', 'sa', t + P(0.6, -2.4, 4.4), [1.8, 1.4, 2.2], 8, 4))
    return out


def limbs(k):
    out = []
    for nm in ('leg_l1', 'leg_l2', 'leg_l3', 'leg_r1', 'leg_r2', 'leg_r3'):
        l = PIV[nm]
        s = 1 if l[0] > 0 else -1
        ft = l + P(s * 1.6, -2.0, 0.0)
        out.append(K.tube(nm + '_l', nm, 'sk', [l + P(-s * 0.8, 0.4, 0), l, l + P(s * 1.2, 0.2, 0), ft], [0.55, 0.5, 0.45, 0.0], 4, tip1=True))
    return out


def build(v=None):
    v = v or PICK_V
    k = dict(v=v)
    return torso(k) + head(k) + limbs(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 団子虫（7 枚の節の殻・灰の袋を引く）',
         'B': 'B 帯の甲（丸い甲に 4 本の帯）',
         'C': 'C 燠の棘（丸い背に短い棘の列）'}


def sil_sheet(out):
    views = [('前', 0, 0), ('横', 90, 0), ('後ろ斜め', 150, 25)]
    W, H = 380, 320
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    res = []
    for r, v in enumerate('ABC'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            im = K.render(F, yaw, pit, (W, H), 14.0, VIEW_C, flat=(200, 190, 180))
            sheet.paste(im, (i * W, y + 30))
        res.append((v, tri_count(F)))
    sheet.save(out)
    print(out, res)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/ash_dragger_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='ash_dragger_' + sys.argv[2])
        print('parts', len(F), 'tris', tri_count(F))
