# -*- coding: utf-8 -*-
"""熾吐き ember_spitter のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/espt_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/espt_gen.py bb <案> <出力.bbmodel>
モチーフ（ember_spitter_final.py）: 灰の荒野の昼の敵。煤色の大きな蛙。10〜18 の距離から熾を吐き、近づかれると灰を吹いて下がる。前は -Z、左は +X。
前が高く後ろが低い座った蛙の楔の胴・体より広い平たい頭と横いっぱいの口（明るい唇の線）・頭の上に突き出た目の櫓・目の後ろの灰色の耳腺・
畳んだ太い後ろ脚（腿は前へ、脛は後ろへ、足は地面を前へ）・突っ張った細い前脚と白い爪。光る所は頬と喉の袋（骨 sac）の熾の裂け目だけ。
材質: sk 煤の黒の皮 / pg 灰の明るい耳腺と腹 / bn 骨の白の爪 / mo 口の中の暗い赤 / ey 濁った黄の目 / sc 袋（熾の裂け目が光る）。
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
SKEL = json.loads((ROOT / 'tools/sources/ember_spitter_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 5.5, -2)
PICK_V = 'B'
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


def body(k):
    v = k['v']
    out = []
    out.append(K.blob('chest', 'body', 'sk', P(0, 6.6, -3.2), [5.1, 3.9, 3.6], 9, 5, fn=_fb(2.4)))
    out.append(K.blob('rump', 'body', 'sk', P(0, 4.8, 2.6), [4.7, 3.0, 3.6], 9, 4, fn=_fb(1.8)))
    gw = 1.2 if v == 'B' else 1.0
    for s in (-1, 1):  # 目の後ろの耳腺
        out.append(K.blob('gland%d' % (s > 0), 'body', 'pg', P(s * 3.0, 9.9, -2.6), [1.5 * gw, 0.9 * gw, 2.8 * gw], 7, 3))
    if v == 'B':  # 背の疣
        for i, (x, y, z) in enumerate(((-1.4, 8.9, -0.6), (1.6, 8.5, 0.2), (-2.6, 7.2, 2.6), (2.4, 7.0, 3.0), (0.2, 7.6, 1.8), (-0.6, 9.8, -2.0))):
            out.append(K.blob('wart%d' % i, 'body', 'pg', P(x, y, z), [0.7, 0.55, 0.7], 5, 3))
    return out


def head(k):
    v = k['v']
    out = []
    out.append(K.tube('nape', 'head', 'sk', [P(0, 8.0, -4.6), P(0, 8.3, -6.6)], [3.4, 3.6], 8, flat=0.6, up=(1, 0, 0)))
    out.append(K.blob('skull', 'head', 'sk', P(0, 8.6, -8.0), [4.9, 1.9, 3.3], 10, 4, fn=_fb(7.0)))
    out.append(K.blob('mouth', 'head', 'mo', P(0, 6.9, -8.4), [4.3, 0.5, 2.7], 9, 3))
    th = 1.3 if v == 'C' else 1.0
    for s in (-1, 1):  # 目の櫓
        b = P(s * 2.8, 9.4, -7.4)
        out.append(K.tube('turret%d' % (s > 0), 'head', 'sk', [b, b + P(0, 2.4 * th, -0.1)], [1.45, 1.3], 7))
        out.append(K.blob('eye%d' % (s > 0), 'head', 'ey', b + P(s * 0.15, 2.5 * th, -0.4), [1.2, 1.1, 1.15], 7, 4))
        out.append(K.tube('brow%d' % (s > 0), 'head', 'sk', [b + P(-s * 0.9, 3.4 * th, 0.2), b + P(s * 1.6, 3.2 * th + (0.8 if v == 'C' else 0.0), 0.6)], [0.55, 0.2], 4, flat=0.5, up=(1, 0, 0)))
    out.append(K.tube('jawbar', 'jaw', 'sk', [P(0, 6.6, -6.4), PIV['jaw'] + P(0, -0.4, 0), P(0, 6.2, -10.4)], [2.8, 3.6, 3.0], 9, flat=0.35, up=(1, 0, 0)))
    out.append(K.blob('chin', 'jaw', 'pg', P(0, 5.7, -8.6), [4.4, 0.8, 2.4], 9, 3))
    # 頬と喉の袋
    out.append(K.tube('sacbar', 'sac', 'sc', [P(-4.6, 6.0, -7.0), P(0, 5.4, -7.2), P(4.6, 6.0, -7.0)], [1.4, 1.4, 1.4], 7))
    for s in (-1, 1):
        out.append(K.blob('cheek%d' % (s > 0), 'sac', 'sc', P(s * 5.0, 6.1, -6.8), [1.45, 1.6, 1.8], 7, 4))
    out.append(K.blob('throat', 'sac', 'sc', P(0, 4.9, -7.4), [2.9, 1.1, 2.3], 8, 3))
    return out


def legs(k):
    out = []
    for side, s in (('l', 1), ('r', -1)):
        a = PIV['leg_f' + side]
        out.append(K.tube('farm_' + side, 'leg_f' + side, 'sk', [a + P(-s * 1.0, 0.6, 0.4), a, P(s * 5.3, 2.6, -7.4), P(s * 5.8, 0.9, -9.2)], [1.4, 1.3, 0.9, 0.8], 6))
        out.append(K.blob('hand_' + side, 'leg_f' + side, 'sk', P(s * 5.8, 0.55, -9.8), [1.6, 0.55, 1.4], 6, 3))
        for i, dx in enumerate((-1.0, 0.0, 1.0)):
            b = P(s * 5.8 + dx, 0.5, -10.6)
            out.append(K.tube('fclaw_%s%d' % (side, i), 'leg_f' + side, 'bn', [b, b + P(dx * 0.3, -0.2, -1.1)], [0.35, 0.0], 3, tip1=True))
        a = PIV['leg_b' + side]
        kn = P(s * 6.8, 4.2, -0.6)
        an = P(s * 7.4, 1.4, 5.0)
        out.append(K.tube('thigh_' + side, 'leg_b' + side, 'sk', [a + P(-s * 1.2, 0.4, 0.2), a, kn], [2.0, 2.1, 1.6], 7))
        out.append(K.tube('shin_' + side, 'leg_b' + side, 'sk', [kn, P(s * 7.3, 3.0, 2.6), an], [1.5, 1.3, 1.05], 6))
        out.append(K.tube('foot_' + side, 'leg_b' + side, 'sk', [an + P(0, -0.3, 0.3), P(s * 7.5, 0.6, 2.2), P(s * 7.6, 0.5, -0.8)], [1.0, 0.85, 0.75], 6, flat=0.55, up=(1, 0, 0)))
        for i, dx in enumerate((-1.1, 0.0, 1.1)):
            b = P(s * 7.6 + dx, 0.45, -1.0)
            out.append(K.tube('bclaw_%s%d' % (side, i), 'leg_b' + side, 'bn', [b + P(-dx * 0.3, 0, 0.6), b + P(dx * 0.3, -0.15, -1.0)], [0.35, 0.0], 3, tip1=True))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return body(k) + head(k) + legs(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 座った煤の蛙（ラフ）', 'B': 'B 背の疣と大きな耳腺', 'C': 'C 高い目の櫓と角の眉'}


def sil_sheet(out):
    views = [('前', 0, 10), ('横', 90, 5), ('斜め', -35, 20)]
    W, H = 300, 230
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('ABC'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 10.0, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/ember_spitter_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='ember_spitter')
        print('parts', len(F), 'tris', tri_count(F))
