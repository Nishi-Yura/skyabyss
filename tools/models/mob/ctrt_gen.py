# -*- coding: utf-8 -*-
"""峰の甲羅 crag_tortoise のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/ctrt_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/ctrt_gen.py bb <案> <出力.bbmodel>
モチーフ（crag_tortoise_final.py）: 嵐の高地の亀。人が近いと甲羅に籠り（頭を 3 引く）、1 秒の予告で前へ体当たり。前は -Z、leg_fl は +X。
甲羅が山: 低い裾の上に丸い甲、その上に大きな峰 1 つ（少し後ろ寄り・傾いた 3 段）と小さな峰 2 つ（前右・後左で非対称）。峰の頂に雪（絵）。
甲羅の前に庇が張り出し、籠ると頭がその下へ潜る。頭は鈍い楔に鉤の嘴、眉に小さな岩。脚は太く短い柱を外へ開き、白い爪 3 本。短い尖った尾。
光る所は大きな峰の割れ目だけ（雷に打たれた跡のジグザグ。淡い黄白。四方の面に）。骨は今の geo のまま。
材質: sl 青みの粘板岩の甲羅（峰の頂の雪は絵）/ sk 暗い焦げ茶の肌 / wt 嘴と爪。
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
SKEL = json.loads((ROOT / 'tools/sources/crag_tortoise_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 9, 0)
PICK_V = 'B'
STAGE = 0
DROP = 3.0  # 甲羅を下げる量


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def _flat_bottom(y0):
    def fn(p, d):
        q = p.copy()
        q[1] = max(q[1], y0)
        return q
    return fn


def shell(k):
    v = k['v']
    out = []
    out.append(K.blob('skirt', 'body', 'sl', P(0, 7.6, 0.4), [7.4, 2.0, 8.6], 12, 4, fn=_flat_bottom(6.2)))
    out.append(K.blob('dome', 'body', 'sl', P(0, 9.4, 0.6), [6.2, 3.4, 7.2], 10, 5, fn=_flat_bottom(7.0)))
    out.append(K.blob('eave', 'body', 'sl', P(0, 8.9, -6.8), [5.0, 1.0, 2.4], 8, 3))
    out.append(K.blob('belly', 'body', 'sk', P(0, 6.4, 0.4), [5.6, 1.2, 6.6], 8, 3))
    # 大きな峰（少し後ろ寄り、傾いた 3 段）
    tall = 1.0 if v == 'A' else 1.05
    lean = P(0.5, 0, 0.35) * (1.0 if v != 'B' else 1.6)
    base = P(0.4, 10.6, 1.8)
    tiers = ((0.0, 3.4, 5.0, 3.9), (3.0, 6.0, 3.7, 2.6), (5.6, 9.0, 2.5, 0.0))
    for i, (y0, y1, r0, r1) in enumerate(tiers):
        a = base + lean * y0 + P(0, y0 * tall, 0)
        b = base + lean * y1 + P(0, y1 * tall, 0)
        out.append(K.tube('peak%d' % i, 'body', 'sl', [a, b], [r0, r1], 6 if i < 2 else 5, phase=0.3 * i, tip1=(i == 2)))
    if v == 'C':  # 峰の脇の細い尖り
        for i, (d, y, ln) in enumerate(((P(1, 0, 0.3), 4.0, 3.4), (P(-0.8, 0, -0.5), 5.0, 2.8), (P(0.2, 0, 1), 3.0, 3.0))):
            d = d / np.linalg.norm(d)
            a = base + lean * y + P(0, y * tall, 0) + d * 2.0
            out.append(K.tube('spire%d' % i, 'body', 'sl', [a, a + d * 1.0 + P(0, ln, 0)], [1.0, 0.0], 5, tip1=True))
    # 小さな峰 2 つ（前右・後左）
    for nm, c, h, r in (('peak_fr', P(-3.4, 10.0, -3.0), 4.2, 2.3), ('peak_bl', P(3.6, 9.8, 4.4), 3.6, 2.0)):
        out.append(K.tube(nm, 'body', 'sl', [c, c + P(0.1 * np.sign(c[0]), h * (0.55 if v != 'C' else 0.5), 0), c + P(0.3 * np.sign(c[0]), h, 0.2)], [r, r * 0.6, 0.0], 5, tip1=True))
    return out


def head(k):
    out = []
    h = PIV['head']
    c = h + P(0, -1.8, -2.6)
    out.append(K.tube('neck', 'head', 'sk', [h + P(0, -1.2, 2.6), h + P(0, -1.0, 0), c + P(0, 0, 0.8)], [1.6, 1.5, 1.5], 6))
    out.append(K.blob('skull', 'head', 'sk', c, [1.9, 1.7, 2.3], 7, 4))
    out.append(K.tube('beak', 'head', 'wt', [c + P(0, -0.2, -1.6), c + P(0, -0.6, -2.8), c + P(0, -1.6, -3.3)], [0.95, 0.6, 0.0], 5, tip1=True))
    for s in (-1, 1):
        out.append(K.blob('brow%d' % (s > 0), 'head', 'sl', c + P(s * 1.1, 1.4, -0.8), [0.75, 0.55, 0.7], 5, 3))
        out.append(K.blob('eye%d' % (s > 0), 'head', 'wt', c + P(s * 1.55, 0.6, -1.0), [0.3, 0.3, 0.3], 4, 2))
    return out


def legs(k):
    out = []
    for bone in ('leg_fl', 'leg_fr', 'leg_bl', 'leg_br'):
        a = PIV[bone]
        s = 1 if bone.endswith('l') else -1
        fz = -1 if bone[4] == 'f' else 1
        top = a + P(-s * 1.0, 1.0, 0)
        knee = a + P(s * 2.0, -2.4, 0.2 * fz)
        foot = a + P(s * 2.4, -5.4, 0.3 * fz)
        out.append(K.tube(bone + '_col', bone, 'sk', [top, knee, foot], [2.0, 1.9, 1.7], 6))
        out.append(K.blob(bone + '_pad', bone, 'sk', foot + P(0, -0.1, 0), [2.0, 0.6, 2.1], 7, 3))
        for j, dx in enumerate((-0.9, 0.0, 0.9)):
            b = foot + P(dx, -0.2, -1.6)
            out.append(K.tube('%s_claw%d' % (bone, j), bone, 'wt', [b, b + P(dx * 0.2, -0.3, -0.9)], [0.35, 0.0], 4, tip1=True))
    t = PIV['tail']
    out.append(K.tube('tailp', 'tail', 'sk', [t + P(0, 0.4, -1.6), t + P(0, -0.2, 1.4), t + P(0, -0.9, 3.4)], [1.1, 0.8, 0.0], 5, tip1=True))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    sh = shell(k)
    for p in sh:  # 甲羅を低く（脚の柱は裾の下に隠れる）
        p.V[:, 1] -= DROP
    return sh + head(k) + legs(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 低い 3 段の峰（ラフ）', 'B': 'B 高く後ろへ傾いた峰', 'C': 'C 峰の脇に細い尖り'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', -35, 20)]
    W, H = 280, 240
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('ABC'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 8.0, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/crag_tortoise_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='crag_tortoise')
        print('parts', len(F), 'tris', tri_count(F))
