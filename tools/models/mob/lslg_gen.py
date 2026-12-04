# -*- coding: utf-8 -*-
"""熔岩の蛞蝓 lava_slug のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/lslg_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/lslg_gen.py bb <案> <出力.bbmodel>
モチーフ（lava_slug_final.py）: 灰の荒野の地下「熔けた坑道」の道中の敵。噛みつき・這った跡に火の輪。前は -Z。
前が高く盛り上がった外套（鞍）と低く長い胴・地面へ垂れて細る尾。体より広い足の縁が地面に貼り付く。
背は焦げた玄武岩の殻の板 6 枚を少しずつ回して重ね、板の継ぎ目から熔けた火がのぞく（下の熔けた肉が光る）。頭は持ち上げ、長い目の柄 2 本と短い触角 2 本。
材質: sk 炭色の皮 / ba 青みの玄武岩の板 / ft 灰の黄土の足の縁 / bn 骨の生成りの目と唇 / mg 板の下の熔けた肉（上の面だけ光る）。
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
SKEL = json.loads((ROOT / 'tools/sources/lava_slug_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 6, 0)
PICK_V = 'C'
STAGE = 0


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def _fb(y0):
    def fn(p, d):
        q = p.copy()
        q[1] = max(q[1], y0)
        return q
    return fn


def plate(name, bone, mat, c, w, l, th, pitch, yaw, roll=0.0, lift=0.0):
    """厚い板（中心 c、幅 w・長さ l・厚さ th）。pitch で前後へ、yaw で左右へ回す。lift で前の縁を持ち上げる。"""
    pts = []
    for y in (-th / 2, th / 2):
        for x, z in ((-w / 2, -l / 2), (w / 2, -l / 2), (w / 2, l / 2), (-w / 2, l / 2)):
            pts.append(P(x, y + (lift if z < 0 and y > 0 else 0.0), z))
    pts = np.array(pts)
    cp, sp = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
    cy, sy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    cr, sr = math.cos(math.radians(roll)), math.sin(math.radians(roll))
    Rx = np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]])
    Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    Rz = np.array([[cr, -sr, 0], [sr, cr, 0], [0, 0, 1]])
    pts = pts @ (Ry @ Rx @ Rz).T + c
    lo, hi = list(pts[:4]), list(pts[4:])
    return K.loft(name, bone, mat, [lo, hi])


def body(k):
    v = k['v']
    out = []
    out.append(K.blob('foot', 'body', 'ft', P(0, 0.7, -2.6), [6.0, 0.75, 8.6], 12, 3, fn=_fb(0.0)))
    out.append(K.blob('trunk', 'body', 'sk', P(0, 3.2, -1.8), [4.4, 2.9, 7.4], 10, 5, fn=_fb(0.8)))
    out.append(K.blob('mantle', 'body', 'mg', P(0, 7.0, -4.2), [3.9, 4.4, 5.1], 10, 5))
    # 背の殻の板 6 枚（前から後ろへ、少しずつ回して重ねる。継ぎ目に熔けた肉）
    big = 1.15 if v == 'B' else 1.0
    lay = [(P(0, 11.2, -7.0), 5.6, -38, 6, 0), (P(0.3, 11.9, -4.4), 6.2, -8, -5, 0), (P(-0.2, 11.0, -1.6), 6.4, 22, 4, 0),
           (P(0.2, 8.6, 0.8), 6.0, 42, -6, 0), (P(-2.9, 8.2, -3.6), 4.2, -10, 8, 58), (P(2.9, 8.2, -3.6), 4.2, -10, -8, -58)]
    for i, (c, w, pitch, yaw, roll) in enumerate(lay):
        out.append(plate('plate%d' % i, 'body', 'ba', c, w * big, 3.2 * big if i < 4 else 4.6 * big, 0.9, pitch, yaw, roll, 0.6 if v == 'B' else 0.0))
    return out


def head(k):
    out = []
    out.append(K.tube('neck', 'head', 'sk', [P(0, 4.6, -8.2), P(0, 6.4, -11.4), P(0, 8.0, -13.4)], [3.4, 3.0, 2.7], 9))
    out.append(K.blob('skull', 'head', 'sk', P(0, 8.4, -14.6), [3.0, 2.5, 2.9], 9, 4))
    out.append(K.blob('hfoot', 'head', 'ft', P(0, 0.7, -12.6), [5.2, 0.75, 4.4], 10, 3, fn=_fb(0.0)))
    out.append(K.tube('chin', 'head', 'sk', [P(0, 4.6, -10.0), P(0, 2.4, -12.6), P(0, 1.2, -14.4)], [2.4, 2.4, 2.0], 8))
    out.append(K.blob('lip', 'head', 'bn', P(0, 7.0, -17.0), [2.2, 0.55, 0.9], 8, 3))
    for s in (-1, 1):
        a = P(s * 1.1, 10.2, -15.0)
        out.append(K.tube('stalk%d' % (s > 0), 'head', 'sk', [a, a + P(s * 0.6, 3.4, -0.4), a + P(s * 1.4, 6.6, -0.2)], [0.75, 0.55, 0.45], 6))
        out.append(K.blob('eye%d' % (s > 0), 'head', 'bn', a + P(s * 1.45, 7.1, -0.2), [0.75, 0.75, 0.75], 6, 3))
        t = P(s * 1.6, 7.4, -16.6)
        out.append(K.tube('feeler%d' % (s > 0), 'head', 'sk', [t, t + P(s * 0.9, -0.4, -1.4), t + P(s * 1.6, -1.2, -2.2)], [0.55, 0.4, 0.0], 5, tip1=True))
    return out


def tail(k):
    v = k['v']
    out = []
    out.append(K.tube('tail', 'tail', 'sk', [P(0, 3.2, 3.8), P(0, 2.6, 7.6), P(0, 1.6, 11.6), P(0, 1.0, 15.8)], [3.4, 2.8, 2.0, 0.0], 9, tip1=True, flat=0.6, up=(1, 0, 0)))
    out.append(K.blob('tfoot', 'tail', 'ft', P(0, 0.55, 9.0), [4.4, 0.55, 6.6], 10, 3, fn=_fb(0.0)))
    if v == 'C':
        for i, z in enumerate((5.6, 8.6, 11.4)):
            y = 3.2 - (z - 3.8) * 0.18 + 1.4
            out.append(K.tube('spike%d' % i, 'tail', 'ba', [P(0, y - 0.8, z), P(0, y + 1.6 - i * 0.3, z + 1.2)], [0.8 - i * 0.12, 0.0], 5, tip1=True))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return body(k) + head(k) + tail(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 鞍の外套と玄武岩の板（ラフ）', 'B': 'B 大きく反った板', 'C': 'C 尾の玄武岩の棘'}


def sil_sheet(out):
    views = [('前', 0, 8), ('横', 90, 5), ('斜め', -35, 20)]
    W, H = 300, 220
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('ABC'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 7.5, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/lava_slug_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='lava_slug')
        print('parts', len(F), 'tris', tri_count(F))
