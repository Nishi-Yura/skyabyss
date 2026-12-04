# -*- coding: utf-8 -*-
"""雷石投げ bolt_slinger のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/bslg_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/bslg_gen.py bb <案> <出力.bbmodel>
モチーフ（bolt_slinger_final.py）: 嵐の高地の昼の敵。巻いた角の山羊の頭の二足で、雷狼の群れの後ろから投石紐で光る雷石を投げる。
前へ長く出た山羊の鼻面と顎鬚、左右へ大きく巻く角、肩を丸めた前かがみの胴に毛の襟巻きと背の外套、腰に石の袋（左に大、右に小）、
山羊の逆に折れる脚（腿 → 前の膝 → 後ろの踵 → 蹄）、右手から垂れる投石紐（骨 stone）。光る所は紐の雷石とそのまわりの火花だけ。
前は -Z、左は +X。骨は今の geo のまま。紐と石は骨 stone だけに置く（あとで武器を分けるため）。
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
SKEL = json.loads((ROOT / 'tools/sources/bolt_slinger_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 15, 0)
PICK_V = 'D'
STAGE = 0


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


def body(k):
    v = k['v']
    out = []
    # 前かがみの胴（上が前へ）
    out.append(K.tube('chest', 'body', 'fu', [P(0, 11.6, 0.2), P(0, 15.0, 0.0), P(0, 18.6, -0.6), P(0, 21.4, -1.2)], [3.4, 3.6, 4.0, 3.2], 7, flat=0.66, up=(1, 0, 0), phase=math.pi / 7))
    # 毛の襟巻き（首のまわりに厚く）
    ruff = 1.0 if v != 'B' else 1.35
    out.append(K.tube('ruff', 'body', 'gr', [P(0, 19.2, -0.6), P(0, 21.0, -0.9), P(0, 22.6, -1.0)], [4.2 * ruff, 4.6 * ruff, 3.0], 9, flat=0.78, up=(1, 0, 0)))
    # 背の外套（裾が破れて三角に垂れる）
    cl = {'C': 4.0, 'D': 6.4}.get(v, 7.6)
    out.append(K.tube('cloak', 'body', 'gr', [P(0, 21.0, 2.4), P(0, 15.6, 3.6), P(0, cl + 1.6, 4.4)], [4.2, 4.4, 4.4], 6, flat=0.16, up=(1, 0, 0)))
    if v == 'D':  # 稲妻に裂けた裾: 5 本の短冊が途中で横へ折れる（稲妻の形）
        for i, x in enumerate((-3.4, -1.7, 0.0, 1.7, 3.4)):
            kx = 0.9 if i % 2 else -0.9
            ln = 1.0 + (0.6 if i == 2 else 0.0) + (0.3 if i % 2 else 0.0)
            out.append(K.tube('hem%d' % i, 'body', 'gr', [P(x, cl + 2.2, 4.4), P(x + kx, cl - 0.4 * ln, 4.6), P(x - kx * 0.2, cl - 0.9 * ln, 4.7), P(x + kx * 0.7, cl - 2.4 * ln, 4.8)],
                              [0.95, 0.8, 0.55, 0.0], 4, flat=0.3, up=(1, 0, 0), tip1=True, phase=math.pi / 4))
        # 胸を斜めに渡る石帯（左肩から右腰）と、輪に挟んだ替えの石 3 つ（光らない）
        band = [P(3.4, 20.6, -1.6), P(1.0, 17.4, -2.9), P(-1.8, 14.4, -3.0), P(-3.8, 12.6, -1.6)]
        out.append(K.tube('bandolier', 'body', 'gr', band, [0.5, 0.5, 0.5, 0.5], 5, flat=0.5, up=(0, 0, 1)))
        for i, t in enumerate((0.3, 0.5, 0.7)):
            j = t * 3
            a, b = band[int(j)], band[int(j) + 1]
            q = a + (b - a) * (j - int(j)) + P(0, 0, -0.5)
            out.append(K.blob('band_stone%d' % i, 'body', 'rk', q, [0.75, 0.7, 0.6], 5, 3))
    else:
        for i, x in enumerate((-3.0, -1.0, 1.0, 3.0)):
            out.append(K.tube('hem%d' % i, 'body', 'gr', [P(x, cl + 2.2, 4.4), P(x * 1.05, cl - 0.6 - (i % 2) * 0.8, 4.7)], [1.0, 0.0], 4, flat=0.3, up=(1, 0, 0), tip1=True, phase=math.pi / 4))
    out.append(K.tube('belt', 'body', 'le', [P(0, 11.6, 0.1), P(0, 13.0, 0.0)], [3.7, 3.7], 8, flat=0.7, up=(1, 0, 0)))
    out.append(K.blob('buckle', 'body', 'hn', P(0, 12.3, -2.8), [0.8, 0.8, 0.4], 4, 2))
    out.append(K.tube('skirt', 'body', 'cl', [P(0, 12.0, -0.2), P(0, 9.0, -0.4)], [3.6, 3.9], 7, flat=0.7, up=(1, 0, 0)))
    # 腰の石の袋（左に大、右に小）と、袋の口の石
    out.append(K.blob('bag_l', 'body', 'le', P(4.4, 10.6, -0.8), [1.3, 1.9, 1.7], 6, 3))
    for i, d in enumerate((P(-0.4, 0, -0.4), P(0.4, 0.2, 0.3))):
        out.append(K.blob('bag_stone%d' % i, 'body', 'hd', P(4.4, 12.6, -0.8) + d, [0.55, 0.5, 0.55], 4, 2))
    out.append(K.blob('bag_r', 'body', 'le', P(-4.3, 11.0, 1.0), [1.0, 1.3, 1.2], 5, 3))
    return out


def head(k):
    v = k['v']
    out = []
    out.append(K.tube('neck', 'head', 'fu', [P(0, 21.2, 0.4), P(0, 24.2, -1.0)], [1.9, 1.8], 6))
    out.append(K.blob('skull', 'head', 'hd', P(0, 25.4, -1.0), [2.6, 2.9, 2.8], 7, 4))
    # 前へ長く出た鼻面（先が下がる）
    out.append(K.tube('snout', 'head', 'hd', [P(0, 25.6, -2.6), P(0, 24.8, -5.4), P(0, 23.6, -7.4)], [2.0, 1.7, 1.25], 6, flat=0.75, up=(0, 1, 0)))
    out.append(K.blob('nose', 'head', 'dk', P(0, 23.7, -7.9), [0.6, 0.4, 0.3], 4, 2))
    out.append(K.tube('beard', 'head', 'cl', [P(0, 23.4, -5.8), P(0, 21.6, -5.6), P(0, 19.4, -5.0)], [0.9, 0.7, 0.0], 5, flat=0.4, up=(1, 0, 0), tip1=True))
    for s in (-1, 1):
        out.append(K.blob('eye%d' % (s > 0), 'head', 'ey', P(s * 2.3, 25.8, -2.7), [0.3, 0.45, 0.55], 4, 2))
        if v == 'D':  # 垂れた長い耳
            out.append(K.tube('ear%d' % (s > 0), 'head', 'hd', [P(s * 2.0, 26.0, -0.6), P(s * 3.8, 25.0, -0.3), P(s * 5.0, 23.4, 0.1)], [0.75, 0.6, 0.0], 4, flat=0.35, up=(0, 1, 0), tip1=True))
        else:
            out.append(K.tube('ear%d' % (s > 0), 'head', 'hd', [P(s * 2.0, 26.0, -0.6), P(s * 3.6, 25.4, -0.4), P(s * 4.8, 24.6, -0.2)], [0.7, 0.55, 0.0], 4, flat=0.35, up=(0, 1, 0), tip1=True))
        # 大きく巻く角（後ろへ回って前へ戻る）
        if v == 'C':  # 後ろへ長く流れる角
            pts = [P(1.4, 27.2, -0.6), P(2.0, 29.2, 1.2), P(2.6, 29.4, 4.4), P(3.0, 27.6, 7.2)]
        else:
            pts = [P(1.4, 27.2, -0.6), P(2.6, 29.4, 1.4), P(4.4, 29.0, 3.4), P(5.4, 26.8, 3.0), P(5.0, 24.8, 1.0), P(4.2, 24.2, -0.6)]
        pts = [P(p[0] * s, p[1], p[2]) for p in pts]
        hr = (1.4, 0.4) if v == 'D' else (1.05, 0.35)  # D は根の太い角
        out.append(K.tube('horn%d' % (s > 0), 'head', 'hn', pts, list(np.linspace(hr[0], hr[1], len(pts))), 6, twist=0.0))
    return out


def arms(k):
    out = []
    for s, bone in ((1, 'arm_l'), (-1, 'arm_r')):
        x = 5.0 * s
        out.append(K.blob(bone + '_sh', bone, 'gr', P(x * 0.92, 20.6, 0.0), [1.9, 1.7, 1.9], 6, 3))
        out.append(K.tube(bone + '_up', bone, 'gr', [P(x, 20.6, 0.0), P(x * 1.02, 15.0, 0.6)], [1.4, 1.25], 6))
        out.append(K.tube(bone + '_lo', bone, 'fu', [P(x * 1.02, 15.4, 0.5), P(x * 1.04, 10.4, -0.8)], [1.1, 1.0], 6))
        out.append(K.tube(bone + '_wrap', bone, 'le', [P(x * 1.03, 12.6, -0.2), P(x * 1.04, 11.0, -0.6)], [1.15, 1.1], 6))
        out.append(K.blob(bone + '_hand', bone, 'hd', P(x * 1.04, 9.8, -0.9), [0.95, 1.0, 0.95], 5, 3))
    # 投石紐（骨 stone）: 手から垂れる 2 本の紐と受け皿、光る雷石、まわりの火花
    cx, cz = -5.5, -0.9
    out.append(K.tube('cord_a', 'stone', 'le', [P(cx - 0.4, 10.6, cz), P(cx - 0.7, 7.4, cz)], [0.2, 0.2], 3))
    out.append(K.tube('cord_b', 'stone', 'le', [P(cx + 0.4, 10.6, cz), P(cx + 0.7, 7.4, cz)], [0.2, 0.2], 3))
    out.append(K.tube('cradle', 'stone', 'le', [P(cx, 7.6, cz - 1.6), P(cx, 6.4, cz), P(cx, 7.6, cz + 1.6)], [1.0, 1.4, 1.0], 5, flat=0.4, up=(0, 1, 0)))
    out.append(K.blob('bolt_stone', 'stone', 'st', P(cx, 6.7, cz), [1.45, 1.45, 1.45], 6, 3))
    for i, (a, l) in enumerate(((0.4, 2.4), (2.3, 2.0), (4.1, 2.6), (5.4, 1.8))):
        d = P(math.cos(a), math.sin(a) * 0.8, math.sin(a))
        out.append(K.tube('spark%d' % i, 'stone', 'sp', [P(cx, 6.7, cz) + d * 1.0, P(cx, 6.7, cz) + d * (1.0 + l)], [0.3, 0.0], 3, tip1=True))
    return out


def legs(k):
    out = []
    for s, bone in ((1, 'leg_l'), (-1, 'leg_r')):
        x = 2.3 * s
        out.append(K.tube(bone + '_th', bone, 'fu', [P(x, 12.0, 0.0), P(x, 6.8, -2.0)], [1.8, 1.5], 6))
        out.append(K.tube(bone + '_sh', bone, 'fu', [P(x, 7.2, -2.0), P(x, 2.6, 1.2)], [1.2, 1.0], 6))
        out.append(K.tube(bone + '_pa', bone, 'fu', [P(x, 2.8, 1.2), P(x, 0.9, -0.6)], [0.85, 0.75], 6))
        out.append(K.tube(bone + '_hoof', bone, 'hn', [P(x, 1.2, -0.4), P(x, 0.0, -1.0)], [0.95, 1.1], 6))
        out.append(K.blob(bone + '_tuft', bone, 'cl', P(x, 2.6, 1.4), [0.9, 0.8, 0.8], 5, 3))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return body(k) + head(k) + arms(k) + legs(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 横へ巻く角・長い外套（ラフ）', 'B': 'B 大きな毛の襟巻き', 'C': 'C 後ろへ流れる角・短い外套', 'D': 'D 稲妻に裂けた裾・胸の石帯・太い角・垂れ耳'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', -35, 15)]
    W, H = 280, 300
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('AD'):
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
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/bolt_slinger_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='bolt_slinger')
        print('parts', len(F), 'tris', tri_count(F))
