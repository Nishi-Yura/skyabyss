# -*- coding: utf-8 -*-
"""晶の大蜥蜴 crystal_lizard のメッシュの出発点（12/04、docs/STYLE.md。道具は lordmesh.py）。

  python -I tools/models/mob/clizm_gen.py sil [<出力.png>]        # シルエット 3 案（背の晶の作りが違う 3 つ）
  python -I tools/models/mob/clizm_gen.py bb <案> <出力.bbmodel>
モチーフ: 嵐の窪の主。雷に打たれて晶が背から生えた大蜥蜴。塩の王の晶洞の頭と似せないよう、晶は背（crystals の骨）と尾に。
頭は人の顔にしない: 長い鼻面、眼は左だけ。右の眼窩からは晶が突き抜けている。
骨の名前と支点は今の geo と同じ（前 = -Z）。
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
SKEL = json.loads((ROOT / 'tools/sources/crystal_lizard_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 18, 6)
PICK_V = 'A'


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def shard(name, bone, base, dirv, ln, r, n=6, phase=0.0, mat='cy'):
    """六角の晶: 根は体の中へ 2.5 埋め、先は尖る。"""
    d = K._unit(dirv)
    return K.tube(name, bone, mat, [base - d * 2.5, base + d * ln * 0.72, base + d * ln], [r, r * 0.92, 0.0], n, phase=phase, tip1=True)


# ---- 胴・首・頭 --------------------------------------------------------
def body(k):
    out = []
    out.append(K.blob('torso', 'body', 'sc', P(0, 16.5, 0.5), [9.4, 6.6, 16.5], 12, 6))
    out.append(K.blob('belly', 'body', 'bl', P(0, 12.6, 0.5), [7.6, 3.6, 13.5], 10, 4))
    out.append(K.blob('should', 'body', 'sc', P(0, 17.0, -10.5), [8.6, 6.2, 6.4], 10, 5))
    out.append(K.blob('hips', 'body', 'sc', P(0, 16.4, 12.0), [8.0, 6.0, 6.4], 10, 5))
    return out


def neck_head(k):
    out = []
    n, h, j = PIV['neck'], PIV['head'], PIV['jaw']
    out.append(K.tube('neckt', 'neck', 'sc', [P(0, 17.5, -10.0), n, n + P(0, 0.8, -4.5), h + P(0, 0, 1.5)], [6.0, 5.2, 4.6, 4.2], 8, flat=0.8))
    # 頭: 平たい長い鼻面
    out.append(K.tube('skull', 'head', 'sc', [h + P(0, 0.6, 2.0), h + P(0, 1.2, -2.0), h + P(0, 0.4, -6.0), h + P(0, -0.6, -10.0), h + P(0, -1.2, -12.4)],
                      [4.6, 4.8, 3.9, 2.6, 1.0], 8, flat=0.62))
    # 眉の稜（左右で長さ違い）と後頭の棘
    out.append(K.tube('browl', 'head', 'sc', [h + P(3.4, 2.6, -1.0), h + P(3.6, 3.6, 2.6), h + P(3.8, 4.0, 5.2)], [1.4, 1.0, 0.0], 5, tip1=True))
    out.append(K.tube('browr', 'head', 'sc', [h + P(-3.4, 2.6, -1.0), h + P(-3.4, 3.2, 1.6)], [1.4, 0.0], 5, tip1=True))
    # 左の眼（横向き・光る縦の瞳）、右の眼窩は晶が突き抜ける
    e = h + P(3.9, 1.6, -3.6)
    out.append(K.blob('eye', 'head', 'ey', e, [1.2, 1.5, 1.8], 8, 4))
    out.append(K.tube('pupil', 'head', 'gl', [e + P(1.0, -1.0, 0), e + P(1.0, 1.0, 0)], [0.35, 0.35], 4))
    out.append(shard('eyeshard', 'head', h + P(-3.0, 1.6, -3.6), P(-1.0, 0.9, 0.5), 6.5, 1.3, phase=0.4))
    out.append(shard('eyeshard2', 'head', h + P(-3.2, 1.0, -2.4), P(-1.0, 0.3, 0.9), 3.6, 0.8, phase=0.1))
    # 鼻の穴（細い溝 1 本ずつ）
    out.append(K.blob('nostril', 'head', 'sk', h + P(1.2, 0.6, -11.4), [0.5, 0.4, 0.9], 5, 3))
    # 頭の晶の冠（後頭から鼻へ小さくなる 4 本）
    for i, (z, ln, r) in enumerate(((1.4, 4.4, 1.1), (-1.4, 3.4, 0.9), (-4.0, 2.4, 0.7), (-6.4, 1.6, 0.55))):
        out.append(shard('hcr%d' % i, 'head', h + P(0.3 * (-1) ** i, 4.6 - 0.35 * i, z), P(0.15 * (-1) ** i, 1.0, 0.45), ln, r, phase=i * 0.3))
    # 鼻面の鱗板（3 枚、正中に）
    for i, z in enumerate((-7.0, -8.8, -10.4)):
        out.append(K.tube('nscale%d' % i, 'head', 'sc', [h + P(0, 1.6 - 0.45 * i, z + 0.9), h + P(0, 2.2 - 0.45 * i, z - 0.2), h + P(0, 1.4 - 0.45 * i, z - 0.9)], [1.2 - 0.15 * i, 1.0 - 0.15 * i, 0.0], 5, flat=0.5, tip1=True))
    # 上の歯（左右 2 本ずつ、下へ）
    for s in (-1, 1):
        for i, z in enumerate((-5.0, -8.2)):
            b0 = h + P(s * (2.8 - i * 0.6), -1.6 - 0.3 * i, z)
            out.append(K.tube('utooth%d%d' % (s > 0, i), 'head', 'cl', [b0 + P(0, 1.0, 0), b0 - P(0, 1.6, 0)], [0.55, 0.0], 4, tip1=True))
    # 下顎と歯
    out.append(K.tube('jawt', 'jaw', 'sc', [j + P(0, 0.4, 1.4), j + P(0, -0.6, -3.0), j + P(0, -0.6, -6.6), j + P(0, 0.2, -8.6)], [3.6, 3.2, 2.2, 0.8], 8, flat=0.5))
    for s in (-1, 1):
        for i, z in enumerate((-2.0, -4.2, -6.2)):
            b0 = j + P(s * (2.4 - i * 0.5), 0.6, z)
            out.append(K.tube('tooth%d%d' % (s > 0, i), 'jaw', 'cl', [b0 - P(0, 0.8, 0), b0 + P(0, 1.6 - i * 0.3, 0)], [0.55, 0.0], 4, tip1=True))
    return out


# ---- 尾 ----------------------------------------------------------------
def tail(k):
    out = []
    t1, t2, t3 = PIV['tail'], PIV['tail2'], PIV['tail3']
    end = t3 + P(3.0, -2.6, 13.0)
    out.append(K.tube('tail1', 'tail', 'sc', [P(0, 16.5, 12.0), t1, (t1 + t2) / 2, t2 + P(0, 0, 1.5)], [6.0, 5.4, 4.4, 3.6], 8, flat=0.8))
    out.append(K.tube('tail2', 'tail2', 'sc', [t2 - P(0, -0.3, 1.5), (t2 + t3) / 2, t3 + P(0, 0, 1.4)], [3.7, 3.0, 2.4], 8, flat=0.8))
    out.append(K.tube('tail3', 'tail3', 'sc', [t3 - P(0, -0.2, 1.4), t3 + P(1.2, -1.2, 6.0), end], [2.5, 1.7, 0.0], 7, flat=0.8, tip1=True))
    if k['v'] == 'B':  # 尾の先に晶の槌
        c = t3 + P(1.6, -1.4, 8.0)
        for j, (dv, ln, r) in enumerate((((0, 1, 0.2), 6.0, 1.6), ((1, 0.6, 0.4), 5.0, 1.3), ((-1, 0.5, 0.3), 4.6, 1.2), ((0.3, -0.2, 1), 5.4, 1.4))):
            out.append(shard('club%d' % j, 'tail3', c, P(*dv), ln, r, phase=j * 0.4))
    return out


# ---- 脚 ----------------------------------------------------------------
def legs(k):
    out = []
    for nm in ('fore_l', 'fore_r', 'hind_l', 'hind_r'):
        s = 1 if nm.endswith('_l') else -1
        up, lo = PIV[nm], PIV[nm + '_lo']
        fwd = -1 if nm.startswith('fore') else 1
        root = P(s * 3.5, 16.5, up[2])
        elbow = lo + P(s * 1.0, 1.4, 0)
        out.append(K.tube(nm + '_u', nm, 'sc', [root, up, (up + elbow) / 2 + P(s * 0.8, 1.8, 0), elbow], [4.6, 4.8, 4.2, 3.0], 7, flat=0.85))  # 上腕は筋で膨らむ
        foot = P(lo[0] + s * 3.5, 1.2, lo[2] + fwd * 2.5)
        out.append(K.tube(nm + '_l', nm + '_lo', 'sc', [elbow - P(s * 1.5, -0.6, 0), lo, foot + P(0, 1.2, 0), foot], [3.0, 3.2, 2.5, 2.1], 7, flat=0.9))
        for j, (t, ln) in enumerate(((0.35, 3.6), (0.7, 2.4))):  # 前腕の外の晶（背の帆と同じ晶）
            q = lo + (foot - lo) * t
            out.append(shard('%s_sh%d' % (nm, j), nm + '_lo', q + P(s * 2.0, 0, 0), P(s * 1.0, 0.7, fwd * 0.5), ln, 0.8, phase=j * 0.6))
        # 指 3 本と爪
        for j, a in enumerate((-0.6, 0.0, 0.6)):
            dv = K._unit(P(s * math.sin(a + s * fwd * 0.4) * 0.6, 0, fwd * math.cos(a) * -1.0 if False else -math.cos(a)))
            dv = K._unit(P(s * 0.5 + math.sin(a), 0, fwd * -0.2 - math.cos(a) * 0.9))
            t0 = foot + P(0, -0.2, 0)
            t1 = t0 + dv * 3.4 + P(0, -0.4, 0)
            out.append(K.tube('%s_toe%d' % (nm, j), nm + '_lo', 'sc', [t0 - dv * 0.6, t1], [0.9, 0.7], 5, flat=0.8))
            out.append(K.tube('%s_claw%d' % (nm, j), nm + '_lo', 'cl', [t1 - dv * 0.3, t1 + dv * 1.6 + P(0, -0.8, 0)], [0.6, 0.0], 4, tip1=True))
    return out


# ---- 背の晶 ------------------------------------------------------------
def crystals(k):
    v = k['v']
    out = []
    if v == 'A':  # 晶の帆: 背骨に沿って扇に立つ刃
        spec = [(-11.0, 7.0, 0.25, 1.3), (-7.5, 12.0, -0.15, 1.6), (-3.5, 18.5, 0.2, 2.0), (0.5, 22.0, -0.1, 2.3),
                (4.5, 17.0, 0.18, 2.0), (8.5, 11.5, -0.22, 1.6), (12.0, 6.5, 0.3, 1.2)]
        for j, (z, ln, tilt, r) in enumerate(spec):
            base = P(0, 21.5 - abs(z) * 0.05, z)
            lean = (z - 0.5) * 0.035
            out.append(shard('sail%d' % j, 'crystals', base, P(tilt, 1.0, lean), ln, r, phase=j * 0.37))
        for j, (x, z, ln) in enumerate(((3.6, -5.5, 5.0), (-3.4, 2.5, 6.0), (3.2, 7.0, 4.2), (-3.0, -9.0, 3.6))):
            out.append(shard('side%d' % j, 'crystals', P(x, 20.6, z), P(x * 0.3, 1.0, 0.1), ln, 0.9, phase=j * 0.5))
    elif v == 'B':  # 晶の甲: 群れが背の左右へ外向きに
        for j, (x, z) in enumerate(((3.5, -8), (-3.8, -4), (4.2, 1), (-3.6, 5), (3.0, 10))):
            for m, (dx, ln, r) in enumerate(((0.6, 8.0, 1.8), (1.4, 5.0, 1.2), (0.0, 4.0, 1.0))):
                s = 1 if x > 0 else -1
                out.append(shard('cl%d_%d' % (j, m), 'crystals', P(x, 20.5, z + m * 1.2 - 1.2), P(s * dx, 1.0, (m - 1) * 0.4), ln, r, phase=j + m))
    else:  # 晶の襟: 首のまわりに放射の刃（襟巻きの蜥蜴）
        n = PIV['neck']
        for j in range(9):
            a = -1.9 + j * 3.8 / 8
            dv = P(math.sin(a), math.cos(a), 0.25)
            out.append(shard('frill%d' % j, 'neck', n + P(math.sin(a) * 3.5, 1.5 + math.cos(a) * 3.5, 1.0), dv, 9.0 - abs(j - 4) * 0.9, 1.4, phase=j * 0.3))
        for j, z in enumerate((-3.0, 3.0, 9.0)):
            out.append(shard('row%d' % j, 'crystals', P(0, 21.5, z), P(0, 1, 0.3), 5.0 - j, 1.1))
    return out


def build(v=None):
    v = v or PICK_V
    k = dict(v=v)
    return body(k) + neck_head(k) + tail(k) + legs(k) + crystals(k)


def tri_count(F):
    return sum(len(f) - 2 for p in F for f in p.F)


NAMES = {'A': 'A 晶の帆（背骨に沿って扇に立つ 7 枚の晶の刃）',
         'B': 'B 晶の甲（背の左右に外向きの晶の群れ、尾の先に晶の槌）',
         'C': 'C 晶の襟（首のまわりに放射の晶の刃）'}


def sil_sheet(out):
    views = [('前', 0, 0), ('横', 90, 0), ('斜め上', -40, 30)]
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
            im = K.render(F, yaw, pit, (W, H), 3.6, VIEW_C, flat=(200, 196, 190))
            pl = K.render([], yaw, pit, (W, H), 3.6, VIEW_C, bg=(0, 0, 0, 0), extra=[(p, (90, 130, 200)) for p in K.player_box(-30, -8)])
            im.alpha_composite(pl)
            sheet.paste(im, (i * W, y + 30))
        res.append((v, tri_count(F)))
    sheet.save(out)
    print(out, res)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/crystal_lizard_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='crystal_lizard_' + sys.argv[2])
        print('parts', len(F), 'tris', tri_count(F))
