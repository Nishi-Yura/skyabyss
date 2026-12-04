# -*- coding: utf-8 -*-
"""砂這い dust_crawler のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/dcrl_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/dcrl_gen.py bb <案> <出力.bbmodel> [<段>]
モチーフ（dust_crawler_final.py）: 新月の谷の甲殻の掘り手。砂に潜って甲羅だけ出して進み、足もとから跳び出して噛む。前は -Z、左は -X。
兜蟹のような平たく広い玄武岩の甲羅（前は体より広い半月の頭の盾・後ろは節の腹）・頭の盾の左右から前へ突き出た平たい鋤の大鋏（leg_l1/r1）・
甲の下の短い 2 対の脚・後ろへ長く伸びる剣の尾（tail）・頭の下の牙のあご（jaw）。遠目の影は「低い平たい半月 + 前の 2 本の鋏 + 後ろの剣」。
光る所は甲羅の背の板の継ぎ目だけ（絵で描く）。
形の段（STAGE。geo の _s1・_s2）: 段 2 は右の甲の縁の板が浮いてずれ、尾の剣の先が上へ折れる。
材質: sh 玄武岩の甲羅 / sd 月の砂の吹きだまり / bn 骨の白の刃と牙 / dk 複眼と口 / mo 口の中。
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
SKEL = json.loads((ROOT / 'tools/sources/dust_crawler_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 2.5, -1)
PICK_V = 'B'
STAGE = 0


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


def _fb(y0):
    def fn(p, d):
        q = p.copy()
        q[1] = max(q[1], y0)
        return q
    return fn


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def shell(k):
    v, st = k['v'], k['st']
    out = []
    out.append(K.blob('cara', 'body', 'sh', P(0, 3.2, 0.4), [6.4, 1.9, 4.6], 10, 4, fn=_fb(2.0)))
    out.append(K.tube('keel', 'body', 'sh', [P(0, 4.4, -3.6), P(0, 5.3, 0.4), P(0, 4.6, 4.4)], [0.9, 1.1, 0.8], 5))
    out.append(K.blob('belly', 'body', 'dk', P(0, 2.0, 0.4), [4.8, 0.8, 3.8], 8, 3))
    for s in (-1, 1):  # 甲の左右の縁の板（外へ下る）
        lift = P(1.2, 0.8, 0) if (st == 2 and s > 0) else P(0, 0, 0)
        a = P(s * 5.4, 3.6, 0.4) + lift * 0.3
        b = P(s * 8.6, 2.1, 0.4) + lift
        out.append(K.tube('flange%d' % (s > 0), 'body', 'sh', [a, b], [4.2, 3.8], 6, flat=0.22, up=(0, 0, 1)))
    if v == 'B':  # 背の継ぎ目の板の段（左右 2 列）
        for s in (-1, 1):
            for j, z in enumerate((-2.6, 0.4, 3.2)):
                out.append(K.blob('plate%d%d' % (s > 0, j), 'body', 'sh', P(s * 2.6, 4.7, z), [1.5, 0.5, 1.3], 6, 2))
    # 頭の盾（体より広い半月）
    out.append(K.tube('neck', 'head', 'sh', [P(0, 3.4, -2.4), P(0, 3.4, -5.6)], [3.2, 3.4], 7, flat=0.5, up=(1, 0, 0)))
    out.append(K.blob('shield', 'head', 'sh', P(0, 3.2, -7.6), [7.8, 1.5, 3.6], 12, 4, fn=_fb(2.4)))
    out.append(K.blob('brow', 'head', 'sh', P(0, 4.5, -7.0), [3.6, 0.8, 2.2], 8, 3))
    for s in (-1, 1):
        out.append(K.blob('eye%d' % (s > 0), 'head', 'dk', P(s * 2.6, 4.6, -7.8), [0.75, 0.45, 0.6], 5, 2))
        if v == 'B':  # 半月の縁の角（前の左右へ）
            out.append(K.tube('horn%d' % (s > 0), 'head', 'sh', [P(s * 6.0, 3.0, -8.6), P(s * 8.8, 2.8, -10.6)], [0.9, 0.0], 5, tip1=True))
    # あごの牙
    out.append(K.tube('jawplate', 'jaw', 'sh', [P(0, 2.5, -5.8), P(0, 2.3, -8.4), P(0, 2.0, -10.6)], [2.0, 2.4, 2.2], 7, flat=0.4, up=(1, 0, 0)))
    out.append(K.blob('maw', 'jaw', 'mo', P(0, 2.2, -10.4), [2.6, 0.7, 1.0], 7, 3))
    for i, x in enumerate((-1.8, -0.6, 0.6, 1.8)):
        out.append(K.tube('fang%d' % i, 'jaw', 'bn', [P(x, 2.4, -10.8), P(x * 0.85, 0.7, -11.6)], [0.4 if abs(x) > 1 else 0.3, 0.0], 4, tip1=True))
    return out


def tail(k):
    v, st = k['v'], k['st']
    out = []
    out.append(K.blob('abd0', 'tail', 'sh', P(0, 2.9, 5.6), [4.4, 1.5, 2.2], 9, 4, fn=_fb(2.0)))
    out.append(K.blob('abd1', 'tail', 'sh', P(0, 2.6, 8.6), [3.2, 1.2, 1.8], 8, 4, fn=_fb(1.9)))
    ln = 1.0 if v != 'C' else 1.25
    tip_up = 1.6 if st == 2 else 0.0
    out.append(K.tube('sword', 'tail', 'sh', [P(0, 2.6, 8.4), P(0, 2.4, 10.6 + 3.0 * ln), P(0, 2.2 + tip_up * 0.4, 10.6 + 6.0 * ln), P(0, 2.4 + tip_up, 10.6 + 8.0 * ln)], [1.0, 0.75, 0.45, 0.0], 5, tip1=True, flat=0.7, up=(1, 0, 0)))
    for s in (-1, 1):  # 腹の脇のとげ
        out.append(K.tube('spine%d' % (s > 0), 'tail', 'sh', [P(s * 3.6, 2.8, 5.8), P(s * 5.8, 2.4, 7.4)], [0.6, 0.0], 4, tip1=True))
        if v == 'C':
            out.append(K.tube('spineb%d' % (s > 0), 'tail', 'sh', [P(s * 2.6, 2.6, 8.8), P(s * 4.4, 2.3, 10.4)], [0.45, 0.0], 4, tip1=True))
    return out


def legs(k):
    out = []
    for bone, s in (('leg_l1', -1), ('leg_r1', 1)):  # 鋤の大鋏（頭の盾の左右から前へ）
        a = PIV[bone]
        el = P(s * 7.6, 2.6, -6.2)
        out.append(K.tube(bone + '_arm', bone, 'sh', [a + P(s * 0.8, 0, 0.6), P(s * 5.0, 2.7, -3.8), el], [1.0, 1.05, 1.1], 6))
        out.append(K.blob(bone + '_palm', bone, 'sh', P(s * 8.6, 2.4, -10.0), [2.2, 1.4, 2.8], 7, 4, fn=_fb(1.6)))
        out.append(K.tube(bone + '_wrist', bone, 'sh', [el, P(s * 8.6, 2.4, -9.4)], [1.1, 1.4], 6))
        # 平たい鋤の刃（骨の白）2 枚
        out.append(K.tube(bone + '_spade', bone, 'bn', [P(s * 9.0, 1.6, -11.8), P(s * 8.8, 1.3, -15.6), P(s * 8.4, 1.1, -17.4)], [1.7, 1.4, 0.0], 6, tip1=True, flat=0.3, up=(1, 0, 0)))
        out.append(K.tube(bone + '_hook', bone, 'bn', [P(s * 7.4, 2.8, -11.6), P(s * 6.6, 2.7, -14.6), P(s * 5.6, 2.4, -16.2)], [0.8, 0.6, 0.0], 5, tip1=True, flat=0.5, up=(1, 0, 0)))
    for bone in ('leg_l2', 'leg_l3', 'leg_r2', 'leg_r3'):
        a = PIV[bone]
        s = -1 if '_l' in bone else 1
        dz = -0.6 if bone.endswith('2') else 1.6
        kn = P(s * 8.0, 3.0, a[2] + dz)
        ft = P(s * 10.2, 0.0, a[2] + dz * 1.8)
        out.append(K.tube(bone + '_a', bone, 'sh', [a + P(-s * 0.4, 0, 0), kn], [0.7, 0.55], 5))
        out.append(K.tube(bone + '_b', bone, 'sh', [kn, ft], [0.55, 0.0], 5, tip1=True))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=STAGE if st is None else st)
    return shell(k) + tail(k) + legs(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 平たい甲羅と鋤（ラフ）', 'B': 'B 背の板の段と盾の角', 'C': 'C 長い剣の尾と腹のとげ'}


def sil_sheet(out):
    views = [('前', 0, 10), ('横', 90, 5), ('斜め', -35, 30)]
    W, H = 300, 220
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 4), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    rows = [('A', 0), ('B', 0), ('C', 0), ('B', 2)]
    for r, (v, st) in enumerate(rows):
        F = build(v, st)
        y = r * (H + 30)
        d.text((8, y + 4), '%s%s  %d 三角形' % (NAMES[v], '（段 2）' if st else '', tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 9.0, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/dust_crawler_mesh_sil_1204.png'))
    elif cmd == 'bb':
        st = int(sys.argv[4]) if len(sys.argv) > 4 else 0
        F = build(sys.argv[2], st)
        K.to_bb(F, skeleton(), sys.argv[3], name='dust_crawler' + ('_s%d' % st if st else ''))
        print('parts', len(F), 'tris', tri_count(F))
