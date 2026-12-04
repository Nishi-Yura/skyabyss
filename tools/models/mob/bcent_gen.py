# -*- coding: utf-8 -*-
"""骨殻の大百足 bone_centipede のメッシュの出発点（12/04、docs/STYLE.md。道具は lordmesh.py）。

  python -I tools/models/mob/bcent_gen.py sil [<出力.png>]        # シルエット 3 案（殻の作りが違う 3 つ）
  python -I tools/models/mob/bcent_gen.py bb <案> <出力.bbmodel>
モチーフ（55 §2.1「骨殻の大百足」・鯨骨の坑）: 巨神の骨の坑に棲む百足。背の殻は鯨の骨の板。前の 6 節が高く立ち上がる。
鶴嘴の大顎（jaw_l/r）、頭の前の 4 枚の唇の丸い口（lip_u/l/d/r）。人の顔にしない（目を付けない）。
骨の名前と支点は今の geo と同じ（前 = -Z）。節の部品は「その骨の支点 → 頭の側の隣の支点」（尾の側は「→ 尾の側の隣」）。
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
SKEL = json.loads((ROOT / 'tools/sources/bone_centipede_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (2, 22, 10)
PICK_V = 'B'  # 椎骨の稜（背の棘の列で遠くからも骨の百足と読める）


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}
FRONT = ['f0', 'f1', 'f2', 'f3', 'f4', 'f5']
REAR = ['r7', 'r8', 'r9', 'r10', 'r11', 'r12', 'r13']
TAIL_END = P(11.0, 6.4, 66.0)


def seg_span(b):
    """節の両端（支点, 先）。"""
    if b in FRONT:
        i = FRONT.index(b)
        return PIV[b], (PIV[FRONT[i - 1]] if i > 0 else PIV['f0'] + P(0, 1.5, -8.0))
    if b == 'body':
        return PIV['f5'], PIV['r7']
    i = REAR.index(b)
    return PIV[b], (PIV[REAR[i + 1]] if i + 1 < len(REAR) else TAIL_END)


def arch(c, T, R_w, R_h, th, n=7, spread=1.95):
    up = P(0, 1, 0)
    B = K._unit(np.cross(T, up))
    N = np.cross(B, T)
    outer = [c + B * math.sin(a) * R_w + N * math.cos(a) * R_h for a in np.linspace(-spread, spread, n)]
    inner = [c + B * math.sin(a) * (R_w - th) + N * (math.cos(a) * (R_h - th) - 0.2) for a in np.linspace(spread, -spread, n)]
    return outer + inner


def segment(k, b, idx, total):
    v = k['v']
    a, e = seg_span(b)
    d = e - a
    L = np.linalg.norm(d)
    T = d / L
    out = []
    taper = 1.0 - 0.45 * max(0.0, (idx - 7) / 6.0)  # 尾へ細る
    w = 6.0 * taper
    # 腹の芯（暗い肉）: 両隣へ少し伸びて埋まる
    out.append(K.tube(b + '_core', b, 'fl', [a - d * 0.22, a + d * 0.5, e + d * 0.12], [w * 0.62, w * 0.7, w * 0.62], 8, flat=0.62, up=(0, 1, 0)))
    # 背の骨の板（鯨骨の板）: 頭の側の隣へ重なる瓦
    if v == 'A':  # 平たく広い板、縁は反る
        st = [(-0.12, 0.92), (0.45, 1.0), (1.18, 0.86)]
        rings = [arch(a + d * t + P(0, w * 0.18, 0), T, w * s * 1.62, w * s * 0.78, 1.1, 9, 2.15) for t, s in st]
        out.append(K.loft(b + '_plate', b, 'bn', rings))
    elif v == 'B':  # 高い背骨の稜（椎骨の棘）
        st = [(-0.1, 0.9), (0.5, 1.0), (1.12, 0.88)]
        rings = [arch(a + d * t + P(0, w * 0.15, 0), T, w * s * 1.32, w * s * 0.8, 1.0, 9, 2.05) for t, s in st]
        out.append(K.loft(b + '_plate', b, 'bn', rings))
        top = a + d * 0.45 + P(0, w * 1.0, 0)
        out.append(K.tube(b + '_spine', b, 'bn', [top - P(0, 2.0, 0), top + P(0, 4.0 * taper, 0) + T * -1.0, top + P(0, 8.5 * taper, 0) + T * -3.4], [1.9 * taper, 1.2 * taper, 0.0], 5, tip1=True))
        out.append(K.blob(b + '_mar', b, 'gl', top + P(0, 0.2, 0) + T * 2.4, [1.8 * taper, 0.9, 2.4 * taper], 6, 3))  # 棘の根の後ろに覗く紫の髄（背に光の列）
    else:  # C 肋の籠: 板の代わりに左右へ回る肋 2 本
        for j, t in enumerate((0.25, 0.75)):
            c = a + d * t
            B = K._unit(np.cross(T, P(0, 1, 0)))
            pts = [c + B * math.sin(x) * w * 1.25 + P(0, 1, 0) * math.cos(x) * w * 0.9 for x in np.linspace(-2.2, 2.2, 7)]
            out.append(K.tube('%s_rib%d' % (b, j), b, 'bn', pts, 0.9, 5, flat=0.6, up=T))
        out.append(K.tube(b + '_spine', b, 'bn', [a - d * 0.1 + P(0, w * 0.85, 0), e + d * 0.1 + P(0, w * 0.85, 0)], 1.1, 5))
    # 腹の骨の板（立ち上がる前の節は腹が前を向くので、黒い肉の帯にしない）
    if b in FRONT or b == 'body':
        B0 = K._unit(np.cross(T, P(0, 1, 0)))
        N0 = np.cross(B0, T)
        rings = []
        for t, s in ((0.02, 0.84), (0.5, 0.95), (1.02, 0.8)):
            c = a + d * t - N0 * w * 0.12
            ring = arch(c, T, w * s * 0.86, w * s * 0.62, 0.9, 7, 1.5)
            rings.append([c + (q - c) - 2 * np.dot(q - c, N0) * N0 for q in ring])
        out.append(K.loft(b + '_belly', b, 'bn', rings))
    # 板の縁の後ろ向きの棘（左右）
    if v != 'C':
        B = K._unit(np.cross(T, P(0, 1, 0)))
        for s in (-1, 1):
            r = a + d * 0.05 + B * s * w * (1.62 if v == 'A' else 1.05) + P(0, w * 0.1, 0)
            out.append(K.tube('%s_barb%d' % (b, s > 0), b, 'bn', [r + T * 1.2, r - T * 2.2 + B * s * 1.2 + P(0, -0.4, 0)], [0.8 * taper, 0.0], 4, tip1=True))
    return out


def legs(k):
    out = []
    for b in SKEL['c0']['bones']:
        n = b['name']
        if not n.startswith('leg'):
            continue
        p = PIV[n]
        par = b['parent']
        a, e = seg_span(par)
        T = K._unit(e - a)
        side = K._unit(np.cross(T, P(0, 1, 0)))
        if np.dot(side, p - (a + e) / 2) < 0:
            side = -side
        front = par in ('f3', 'f4')
        if front:  # 立ち上がった節の脚: 前へ掻く
            knee = p + side * 6.0 + P(0, 2.0, 0) - T * -1.0
            foot = p + side * 8.0 + P(0, -7.0, 0) + T * 3.5
        else:
            knee = p + side * 7.5 + P(0, 4.5, 0)
            foot = P(*(p + side * 11.5))
            foot[1] = 0.0
        root = p - side * 4.5  # 節の芯まで深く埋める（付け根が浮かない）
        out.append(K.tube(n + '_l', n, 'bn', [root, p + side * 1.0, knee, foot + P(0, 1.0, 0), foot], [1.3, 1.25, 1.0, 0.55, 0.0], 5, tip1=True))
    return out


def head(k):
    f0 = PIV['f0']
    out = []
    c = f0 + P(0, 3.0, -5.2)
    out.append(K.blob('capsule', 'f0', 'bn', c, [7.4, 3.8, 6.4], 10, 5,
                      fn=lambda p, d: p + P(0, 0.9, 0) * max(0, d[1]) - P(0, 0, 1.2) * max(0, -d[2]) ** 2))
    out.append(K.blob('throat', 'f0', 'fl', c + P(0, -2.0, 0.6), [5.6, 3.0, 5.4], 8, 4))
    mc = f0 + P(0, 2.9, -10.6)
    out.append(K.blob('maw', 'f0', 'sk', mc, [3.8, 3.8, 1.6], 10, 4))
    # 4 枚の唇: 丸い口を囲む肉の弁
    for nm, dirv in (('lip_u', (0, 1)), ('lip_d', (0, -1)), ('lip_l', (1, 0)), ('lip_r', (-1, 0))):
        piv = PIV[nm]
        dx, dy = dirv
        base = mc + P(dx * 2.8, dy * 2.8, 0.6)
        tip = mc + P(dx * 6.4, dy * 6.4, -2.2)
        out.append(K.tube(nm + '_f', nm, 'lp', [base, (base + tip) / 2 + P(dx * 0.6, dy * 0.6, -0.6), tip], [2.6, 2.2, 0.0], 6, flat=0.35, tip1=True,
                          up=(dx, dy, 0) if dx or dy else (0, 1, 0)))
    # 鶴嘴の大顎: 前へ弧を描いて内へ尖る骨の刃、背に逆向きの鋭い突起
    for s, nm in ((1, 'jaw_l'), (-1, 'jaw_r')):
        p = PIV[nm]
        pts = [p + P(-s * 1.5, 0.6, 2.0), p + P(s * 1.6, 0.0, -3.0), p + P(s * 1.2, -0.8, -8.0), p + P(-s * 2.2, -1.6, -11.5)]
        out.append(K.tube(nm + '_blade', nm, 'bn', pts, [1.8, 1.6, 1.1, 0.0], 6, flat=0.55, tip1=True, up=(0, 1, 0)))
        out.append(K.tube(nm + '_spur', nm, 'bn', [p + P(s * 1.4, 0.2, -2.0), p + P(s * 4.6, 0.8, 0.6)], [1.0, 0.0], 5, tip1=True))
    # 頭の冠: 頭殻の後ろへ反る骨の突起 3 本（真ん中が最長）
    for j, (dx, L) in enumerate(((-3.2, 4.0), (0.0, 6.0), (3.2, 4.0))):
        r0 = c + P(dx, 3.0, 1.0)
        out.append(K.tube('crest%d' % j, 'f0', 'bn', [r0 - P(0, 1.6, 0), r0 + P(dx * 0.2, L * 0.45, L * 0.35), r0 + P(dx * 0.35, L * 0.7, L)], [1.4, 0.9, 0.0], 5, tip1=True))
    # 口のまわりの光る孔（4 つ、唇の間）
    for j, (dx, dy) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1))):
        out.append(K.blob('pit%d' % j, 'f0', 'gl', mc + P(dx * 3.6, dy * 3.6, 0.9), [0.8, 0.8, 0.5], 6, 3))
    # 大顎の内の歯（各 3 本、内へ）
    for s, nm in ((1, 'jaw_l'), (-1, 'jaw_r')):
        p = PIV[nm]
        for j, (z, L) in enumerate(((-3.5, 1.8), (-6.0, 2.2), (-8.4, 1.6))):
            q = p + P(s * 1.3 - s * 0.25 * j, -0.3 - 0.3 * j, z)
            out.append(K.tube('%s_t%d' % (nm, j), nm, 'bn', [q + P(s * 0.6, 0, 0), q - P(s * L, 0.2, 0.4)], [0.6, 0.0], 4, tip1=True))
    # 触角: 長く後ろへ反る
    for s in (-1, 1):
        b0 = c + P(s * 2.6, 2.8, -3.0)
        out.append(K.tube('ant%d' % (s > 0), 'f0', 'bn', [b0, b0 + P(s * 5.0, 9.0, 3.0), b0 + P(s * 10.0, 13.0, 10.0), b0 + P(s * 13.5, 12.0, 17.0)],
                          [0.75, 0.6, 0.45, 0.0], 5, tip1=True))
    return out


def tail(k):
    a = TAIL_END
    out = []
    for s in (-1, 1):
        out.append(K.tube('cerc%d' % (s > 0), 'r13', 'bn', [a + P(s * 1.0, 0.4, -2.0), a + P(s * 3.6, 1.6, 4.0), a + P(s * 5.6, 3.2, 10.0)], [1.2, 0.8, 0.0], 5, tip1=True))
    return out


def build(v=None):
    v = v or PICK_V
    k = dict(v=v)
    order = FRONT + ['body'] + REAR
    F = []
    for i, b in enumerate(order):
        F += segment(k, b, i, len(order))
    return F + legs(k) + head(k) + tail(k)


def tri_count(F):
    return sum(len(f) - 2 for p in F for f in p.F)


NAMES = {'A': 'A 鯨骨の瓦（平たく広い骨の板が瓦のように重なる、縁に後ろ向きの棘）',
         'B': 'B 椎骨の稜（高い背骨の棘が節ごとに立つ）',
         'C': 'C 肋の籠（節ごとに左右へ回る肋 2 本と背骨の棒）'}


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
            im = K.render(F, yaw, pit, (W, H), 3.2, VIEW_C, flat=(214, 206, 190))
            pl = K.render([], yaw, pit, (W, H), 3.2, VIEW_C, bg=(0, 0, 0, 0), extra=[(p, (90, 130, 200)) for p in K.player_box(-26, -20)])
            im.alpha_composite(pl)
            sheet.paste(im, (i * W, y + 30))
        res.append((v, tri_count(F)))
    sheet.save(out)
    print(out, res)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/bone_centipede_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='bone_centipede_' + sys.argv[2])
        print('parts', len(F), 'tris', tri_count(F))
