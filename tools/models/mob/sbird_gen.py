# -*- coding: utf-8 -*-
"""焦げた鳥の影 abyss_scorched_bird のメッシュの出発点（12/04。道具は lordmesh.py。段は abyss_scorched_bird_s1〜s3）。

  python -I tools/models/mob/sbird_gen.py sil [<出力.png>]          # シルエット 3 案（形 1）
  python -I tools/models/mob/sbird_gen.py bb <案> <出力.bbmodel> [段]
モチーフ（abyss_scorched_bird_final.py・ラフ A「広げた翼」）: 余燼の層の鳥。上を回り、獲物の足もとへ影を落として急降下する。
前は -Z、wing_l は -X 側。骨は今の geo のまま（root > body > head / wing_l / wing_r / tail / leg_l / leg_r）。
段: 1 炭のように焦げた鳥・広げた翼（風切り羽が階段に並び、羽先が熾）・扇の尾・鉤の嘴 / 2 尾の羽が 1 枚欠け、眼が大きい /
3 左翼の外の羽が千切れて浮き、嘴が欠ける。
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
SKEL = json.loads((ROOT / 'tools/sources/abyss_scorched_bird_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 5, 1)
PICK_V = 'C'
STAGE = 1
UZ = (0, 0, 1)  # 横へ伸びる翼を上下に薄く
UX = (1, 0, 0)  # 前後へ伸びる尾羽を上下に薄く


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def body(k):
    v, st = k['v'], k['st']
    out = []
    b = PIV['body']
    out.append(K.blob('torso', 'body', 'ch', b + P(0, 0.8, 0.2), [2.3, 2.0, 3.4], 8, 4))
    out.append(K.blob('breast', 'body', 'em', b + P(0, 0.4, -2.0), [1.7, 1.7, 1.4], 8, 3))
    nl = 3.0 if v == 'B' else 1.6
    h = PIV['head']
    out.append(K.tube('neck', 'body', 'ch', [b + P(0, 1.0, -1.6), h + P(0, 0.4, 0.6 - nl * 0.2)], [1.4, 1.1], 6))
    return out


def head(k):
    v, st = k['v'], k['st']
    out = []
    h = PIV['head']
    c = h + P(0, 0.8, -1.0) + (P(0, 0.6, -1.4) if v == 'B' else P(0, 0, 0))
    out.append(K.blob('skull', 'head', 'ch', c, [1.4, 1.4, 1.7], 8, 4))
    out.append(K.tube('neckh', 'head', 'ch', [h + P(0, 0, 1.2), c + P(0, -0.2, 0.6)], [1.1, 1.1], 6))
    big = 1.4 if v == 'B' else 1.0
    if st >= 3:  # 嘴の先が欠ける
        out.append(K.tube('beak', 'head', 'em', [c + P(0, 0.1, -1.3), c + P(0, -0.2, -2.6)], [0.6 * big, 0.45 * big], 4))
    else:
        out.append(K.tube('beak', 'head', 'em', [c + P(0, 0.1, -1.3), c + P(0, -0.1, -2.8 * big), c + P(0, -1.0 * big, -3.3 * big)], [0.6 * big, 0.4 * big, 0.0], 4, tip1=True))
    er = 0.4 if st == 1 else 0.55
    for s in (-1, 1):
        out.append(K.blob('eye%d' % (s > 0), 'head', 'gl', c + P(s * 1.05, 0.3, -0.8), [0.25, er, er], 4, 2))
    if v == 'C':  # 焦げた冠羽
        for i, dx in enumerate((-0.5, 0.0, 0.5)):
            out.append(K.tube('crest%d' % i, 'head', 'ch', [c + P(dx, 1.0, 0.4), c + P(dx * 2, 2.6, 2.0)], [0.4, 0.0], 4, tip1=True))
    return out


def wings(k):
    v, st = k['v'], k['st']
    out = []
    for bone in ('wing_l', 'wing_r'):
        w = PIV[bone]
        s = -1 if w[0] < 0 else 1
        sd = '_l' if s < 0 else '_r'
        span = 7.0 if v != 'B' else 8.0
        wr = w + P(s * span, 0.6, 0.6 if v != 'B' else 2.0)
        out.append(K.tube('arm' + sd, bone, 'ch', [w + P(-s * 0.8, -0.2, 0), w + P(s * span * 0.5, 0.6, 0.0), wr], [1.3, 1.0, 0.7], 6, flat=0.45, up=UZ))
        n = 6 if v != 'C' else 5
        for i in range(n):  # 風切り羽: 付け根から外へ、外ほど長く後ろへ寝る（階段）
            t = i / (n - 1)
            base = w + P(s * (1.2 + t * (span - 0.6)), 0.4 + t * 0.2, 0.2 + t * 0.6)
            ln = 4.0 + t * (5.0 if v != 'B' else 6.4)
            ang = 0.25 + t * 0.9
            tip = base + P(s * np.sin(ang) * ln, -0.2 - t * 0.4, np.cos(ang) * ln * (0.8 if v != 'C' else 1.0))
            nm = 'fth%d%s' % (i, sd)
            if st >= 3 and s < 0 and i >= n - 2:  # 左の外の 2 枚が千切れて浮く
                off = P(-1.0 - i * 0.2, 1.8 + i * 0.3, -0.4)
                out.append(K.tube(nm, bone, 'ch', [base + off, (base + tip) / 2 + off, tip + off + P(0, 0.8, 0)], [0.9, 0.85, 0.0], 5, flat=0.25, up=UZ, tip1=True))
                continue
            wid = 0.95 if v != 'C' else 0.7
            out.append(K.tube(nm, bone, 'ch', [base, (base + tip) / 2, tip], [wid, wid * 0.95, 0.0], 5, flat=0.25, up=UZ, tip1=True))
    return out


def tail(k):
    v, st = k['v'], k['st']
    out = []
    t = PIV['tail']
    n = 5
    for i in range(n):
        if st >= 2 and i == 3:
            continue  # 尾の羽が 1 枚欠ける
        a = (i - (n - 1) / 2) * 0.32
        ln = 6.4 - abs(i - 2) * 0.9
        base = t + P(0, 0.2, 0.6)
        tip = base + P(np.sin(a) * ln, -0.3, np.cos(a) * ln)
        out.append(K.tube('tf%d' % i, 'tail', 'ch', [base, (base + tip) / 2, tip], [0.75, 0.8, 0.0], 5, flat=0.25, up=UX, tip1=True))
    return out


def legs(k):
    out = []
    for nm in ('leg_l', 'leg_r'):
        l = PIV[nm]
        s = -1 if l[0] < 0 else 1
        an = l + P(s * 0.3, -2.6, -0.2)
        out.append(K.tube(nm + '_s', nm, 'em', [l + P(0, 1.0, 0), an], [0.45, 0.35], 4))
        for j, dx in enumerate((-0.5, 0.0, 0.5)):
            out.append(K.tube(nm + '_c%d' % j, nm, 'em', [an, an + P(dx, -0.6, -1.2)], [0.25, 0.0], 4, tip1=True))
    return out


def build(v=None, st=None):
    if v is None:  # 12/23: the shape in use lives in abyss_forms.py; a / b / c below are the 12/04 roughs
        import abyss_forms
        return abyss_forms.build('scorched_bird', PIV, st or STAGE or 1)
    v = v or PICK_V
    k = dict(v=v, st=st or STAGE or 1)
    return body(k) + head(k) + wings(k) + tail(k) + legs(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 広げた翼・階段の風切り羽・扇の尾', 'B': 'B 長い首と大きな鉤の嘴・後ろへ掃く長い翼', 'C': 'C 細い羽の隙間が開いた襤褸の翼・冠羽'}


def sil_sheet(out):
    views = [('上', 0, 70), ('前', 0, 0), ('斜め', -35, 20)]
    W, H = 300, 240
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('ABC'):
        F = build(v, 1)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 7.5, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/abyss_scorched_bird_mesh_sil_1204.png'))
    elif cmd == 'bb':
        st = int(sys.argv[4]) if len(sys.argv) > 4 else 1
        F = build(sys.argv[2], st)
        K.to_bb(F, skeleton(), sys.argv[3], name='abyss_scorched_bird_s%d' % st)
        print('parts', len(F), 'tris', tri_count(F))
