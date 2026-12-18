# -*- coding: utf-8 -*-
"""雷尾の鼬 bolt_weasel のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/bwsl_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/bwsl_gen.py bb <案> <出力.bbmodel>
モチーフ（bolt_weasel_final.py）: 雷・嵐の土地の稀な小獣。稲妻のように左右へ折れて走り、尾から火花を散らして逃げる。
背が弓なりに盛り上がった細長い胴、低く前へ出た楔の頭と丸い耳、とても短い 2 節の脚、立ち上がる 2 節の尾の先に折れ線の稲妻。
稲妻は箱の版の十字の板の代わりに、左右と前後へ折れる太さのある折れ線にする（どの向きからも稲妻に見える）。光る所は稲妻だけ。
前は -Z。骨は今の geo のまま。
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
SKEL = json.loads((ROOT / 'tools/sources/bolt_weasel_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 7, 3)
PICK_V = 'E'
STAGE = 0


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


def body(k):
    out = []
    # 弓なりの細長い胴（胸 → 盛り上がった背 → 腰）
    out.append(K.tube('torso', 'body', 'fu', [P(0, 4.2, -7.0), P(0, 5.2, -3.8), P(0, 6.4, 0.6), P(0, 5.8, 4.2), P(0, 4.4, 6.6)], [1.9, 2.1, 2.5, 2.3, 1.6], 7, flat=0.86, up=(1, 0, 0)))
    out.append(K.tube('belly', 'body', 'bl', [P(0, 3.6, -6.2), P(0, 4.1, 0.0), P(0, 3.9, 5.0)], [1.4, 1.6, 1.4], 6, flat=0.8, up=(1, 0, 0)))
    out.append(K.tube('neck', 'body', 'fu', [P(0, 4.4, -6.2), P(0, 5.4, -8.4)], [1.6, 1.5], 6))
    v = k['v']
    if v == 'E':  # 静電で逆立った背の毛の稜（前へ倒れた鋸の歯。稲妻の折れ目のように 2 段の大小）
        for i, (z, h) in enumerate(((-4.6, 1.8), (-2.6, 2.8), (-0.4, 3.6), (1.8, 2.8), (3.8, 2.0))):
            y = 5.0 + 1.4 * math.cos((z - 0.6) / 4.0)
            out.append(K.tube('crest%d' % i, 'body', 'fu', [P(0, y + 0.6, z + 0.5), P(0, y + h * 0.6, z - 0.2), P(0, y + h, z - 1.0)],
                              [0.8, 0.55, 0.0], 4, flat=0.4, up=(0, 0, 1), tip1=True))
    if v == 'F':  # 首まわりの逆立つ毛の襟（放電の輪）
        for i in range(8):
            a = math.pi * (0.1 + 0.8 * i / 7)
            d = P(math.cos(a), math.sin(a), 0.25)
            b = P(0, 5.0, -6.0)
            out.append(K.tube('ruff%d' % i, 'body', 'fu', [b + d * 1.2, b + d * 2.8 + P(0, 0, 0.6)], [0.55, 0.0], 4, tip1=True))
    return out


def head(k):
    out = []
    out.append(K.blob('skull', 'head', 'fu', P(0, 6.2, -8.0), [2.0, 1.7, 2.0], 7, 4))
    out.append(K.tube('snout', 'head', 'fu', [P(0, 5.9, -9.2), P(0, 5.5, -11.4)], [1.25, 0.75], 6, flat=0.8, up=(0, 1, 0)))
    out.append(K.tube('jaw', 'head', 'bl', [P(0, 4.9, -8.6), P(0, 4.85, -10.8)], [0.9, 0.5], 5, flat=0.5, up=(0, 1, 0)))
    out.append(K.blob('nose', 'head', 'dk', P(0, 5.7, -11.55), [0.4, 0.3, 0.25], 4, 2))
    for s in (-1, 1):
        out.append(K.blob('eye%d' % (s > 0), 'head', 'dk', P(s * 1.25, 6.6, -9.5), [0.35, 0.3, 0.3], 4, 2))
        out.append(K.blob('cheek%d' % (s > 0), 'head', 'bl', P(s * 1.3, 5.3, -8.8), [0.8, 0.7, 1.0], 5, 3))
        out.append(K.tube('ear%d' % (s > 0), 'head', 'fu', [P(s * 1.3, 7.4, -7.4), P(s * 1.7, 8.6, -7.2)], [0.75, 0.55], 6, flat=0.45, up=(0, 0, 1)))
    return out


def legs(k):
    out = []
    for s in (1, -1):
        a, b = ('leg_fl', 'leg_fl_lo') if s > 0 else ('leg_fr', 'leg_fr_lo')
        out.append(K.tube(a + '_up', a, 'fu', [P(s * 1.5, 4.8, -4.2), P(s * 1.6, 1.9, -5.0)], [0.85, 0.7], 5))
        out.append(K.tube(b + '_lo', b, 'fu', [P(s * 1.6, 2.2, -5.0), P(s * 1.7, 0.5, -5.7)], [0.6, 0.55], 5))
        out.append(K.tube(b + '_paw', b, 'dk', [P(s * 1.7, 0.35, -5.0), P(s * 1.7, 0.35, -6.6)], [0.7, 0.6], 5, flat=0.55, up=(1, 0, 0)))
        out.append(K.tube(b + '_claw', b, 'bn', [P(s * 1.7, 0.25, -6.5), P(s * 1.7, 0.15, -7.2)], [0.45, 0.0], 4, flat=0.4, up=(1, 0, 0), tip1=True))
        a, b = ('leg_bl', 'leg_bl_lo') if s > 0 else ('leg_br', 'leg_br_lo')
        out.append(K.blob(a + '_haunch', a, 'fu', P(s * 1.6, 4.2, 4.2), [1.0, 1.6, 1.4], 5, 3))
        out.append(K.tube(a + '_up', a, 'fu', [P(s * 1.7, 3.6, 4.0), P(s * 1.7, 1.9, 4.8)], [0.75, 0.65], 5))
        out.append(K.tube(b + '_lo', b, 'fu', [P(s * 1.7, 2.2, 4.8), P(s * 1.7, 0.5, 4.2)], [0.6, 0.55], 5))
        out.append(K.tube(b + '_paw', b, 'dk', [P(s * 1.7, 0.35, 4.8), P(s * 1.7, 0.35, 2.8)], [0.7, 0.6], 5, flat=0.55, up=(1, 0, 0)))
        out.append(K.tube(b + '_claw', b, 'bn', [P(s * 1.7, 0.25, 2.9), P(s * 1.7, 0.15, 2.2)], [0.45, 0.0], 4, flat=0.4, up=(1, 0, 0), tip1=True))
    return out


def tail(k):
    v = k['v']
    out = []
    g = 1.35 if v == 'C' else 1.0
    if v in ('D', 'E'):  # 尾そのものが稲妻: 太い毛の尾が鋭く 3 度折れ、先は尖る
        out.append(K.tube('tail_a', 'tail', 'fu', [P(0, 4.6, 5.4), P(0, 7.6, 8.4), P(0, 7.2, 10.4), P(0, 10.0, 10.6)], [1.3, 1.5, 1.5, 1.4], 6))
        out.append(K.tube('tail_b', 'tail2', 'fu', [P(0, 9.4, 10.4), P(0, 12.4, 12.8), P(0, 12.0, 14.6), P(0, 15.4, 15.6), P(0, 17.6, 17.2)],
                          [1.4, 1.35, 1.15, 0.8, 0.0], 6, tip1=True))
        return out
    out.append(K.tube('tail_b', 'tail2', 'fu', [P(0, 9.2, 9.8), P(0, 10.6, 11.6), P(0, 11.6, 13.0)], [1.2 * g, 1.1 * g, 0.9 * g], 6))
    # 稲妻: 左右と前後へ折れる折れ線（太さのある 4 角の管、先は尖る）
    z = [P(0, 11.2, 12.8), P(1.4, 13.2, 13.4), P(-1.0, 14.6, 14.6), P(1.2, 16.6, 15.2), P(-0.6, 18.0, 16.6), P(0.4, 19.6, 17.2)]
    out.append(K.tube('bolt', 'tail2', 'cl', z, [0.75, 0.7, 0.62, 0.52, 0.38, 0.0], 4, tip1=True, phase=math.pi / 4))
    if v == 'B':  # 枝分かれ 2 本
        out.append(K.tube('bolt_br0', 'tail2', 'cl', [z[2], z[2] + P(-1.6, 1.0, 0.8), z[2] + P(-1.4, 2.4, 1.2)], [0.4, 0.3, 0.0], 4, tip1=True, phase=math.pi / 4))
        out.append(K.tube('bolt_br1', 'tail2', 'cl', [z[3], z[3] + P(1.6, 0.6, 1.0), z[3] + P(2.0, 1.8, 1.6)], [0.36, 0.26, 0.0], 4, tip1=True, phase=math.pi / 4))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return body(k) + head(k) + legs(k) + tail(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'D': 'D 尾そのものが折れた稲妻', 'E': 'E D + 背の毛が逆立つ鋸の稜', 'F': 'F 首の毛が放電の襟'}


def sil_sheet(out):
    views = [('前', 0, 10), ('横', 90, 5), ('斜め', -35, 15)]
    W, H = 260, 240
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('DEF'):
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
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/bolt_weasel_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='bolt_weasel')
        print('parts', len(F), 'tris', tri_count(F))
