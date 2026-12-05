# -*- coding: utf-8 -*-
"""雷の王 king_storm のメッシュの出発点（12/04、docs/STYLE.md。見本は kam_gen.py・kshm_gen.py）。

  python -I tools/models/mob/kstm_gen.py sil [<出力.png>]          # シルエット 3 案（構造が違う 3 つ）
  python -I tools/models/mob/kstm_gen.py bb <案> <出力.bbmodel>     # 出発点を Blockbench（free）へ。開くのは kstm.py open
モチーフ（12/03 の箱の版から残すもの）: 濃紺の鉄の体、銅の避雷針の林の冠（碍子の段）、胸の菱形の芯の窓（銅の枠）、白い稲妻の筋、
大きな肩と銅の拳、頭のまわりに浮く鉄の板（中央に光る筋）、腰から垂れる 5 本の尾（sw_tail0〜4）。
骨の名前と支点は今の geo（tools/sources/king_storm_mesh/skeleton_1204.json の c0）と同じ。座標は geo と同じ（前 = -Z）。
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
from kam_gen import loop_tube, ring, shell  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
SKEL = json.loads((ROOT / 'tools/sources/king_storm_mesh/skeleton_1204.json').read_text(encoding='utf-8'))


def skeleton(c=0):
    return SKEL['c%d' % c]['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def bolt(name, bone, mat, a, b, n, amp, r0, r1, seed=0):
    """稲妻の折れ線（a → b を n 段、横に amp 振る）。"""
    pts = []
    ax = K._unit(np.cross(b - a, P(0, 0, 1)) + P(0, 0, 1e-6))
    az = K._unit(np.cross(b - a, ax))
    for j in range(n + 1):
        t = j / n
        q = a + (b - a) * t
        if 0 < j < n:
            sgn = 1 if (j + seed) % 2 else -1
            q = q + ax * sgn * amp * (0.6 + 0.4 * ((j * 7 + seed * 3) % 5) / 4) + az * 0.4 * amp * math.sin(j * 2.1 + seed)
        pts.append(q)
    return K.tube(name, bone, mat, pts, list(np.linspace(r0, r1, n + 1)), 4, phase=math.pi / 4, tip1=r1 < 1e-6)


# ---------------------------------------------------------------------- 部品
# 12/05 雲の湧き: 塊ごとに (方位 度 0=後ろ 180=前, 仰角, 大きさの割合)
PUFFS = {0: ((90, 20, 0.42), (-90, 25, 0.40), (180, 35, 0.38)),
         1: ((-80, 40, 0.50), (-150, 55, 0.42), (-30, 60, 0.40), (-110, 5, 0.36)),
         2: ((80, 40, 0.48), (150, 55, 0.40), (30, 62, 0.42), (115, 8, 0.36)),
         3: ((0, 65, 0.48), (-60, 55, 0.40), (60, 50, 0.38)),
         4: ((-120, -10, 0.45), (160, 10, 0.40)),
         5: ((20, 60, 0.50), (90, 30, 0.42))}


def torso(k):
    v = k['v']
    out = []
    if v == 'B':
        # 雷雲の胴: 大小の塊を重ねた雲（下は細く、肩で最も膨らむ）
        for i, (c, r) in enumerate(((P(0, 30, 1.0), [6.0, 6.4, 5.4]), (P(-5.6, 36.0, 0.8), [5.4, 4.8, 5.0]), (P(5.8, 35.4, 1.4), [5.8, 5.2, 5.2]),
                                    (P(0, 37.0, 4.4), [6.2, 4.4, 5.2]), (P(-2.4, 25.0, 1.2), [4.2, 4.0, 4.0]), (P(3.4, 39.6, 6.0), [4.0, 3.4, 3.8]))):
            out.append(K.blob('cloud%d' % i, 'chest', 'cd', c, r, 10, 5, rot=K.rot_m(10 * i, 33 * i, 0)))
            # 12/05: 上と外の面に湧き立つ小さな塊（積乱雲の頭）。輪郭を丸い岩にしない
            for j, (az, el, f) in enumerate(PUFFS[i]):
                d_ = P(math.cos(math.radians(el)) * math.sin(math.radians(az)), math.sin(math.radians(el)), math.cos(math.radians(el)) * math.cos(math.radians(az)))
                pc = c + d_ * P(*r) * 0.78
                out.append(K.blob('puff%d_%d' % (i, j), 'chest', 'cd', pc, [x * f for x in r], 8, 4, rot=K.rot_m(17 * j, 41 * j + 11 * i, 0)))
        fz = -4.6
    elif v == 'C':
        prof = [(22.0, 5.0, 4.0, 2.0), (27.0, 6.6, 5.4, 1.0), (32.0, 8.6, 6.4, -0.6), (37.0, 10.4, 7.2, -2.6), (41.0, 8.6, 6.0, -4.0)]
        out.append(K.loft('barrel', 'chest', 'ir', [ring(0, y, cz, rx, rz, 12, math.pi / 12) for y, rx, rz, cz in prof]))
        fz = -8.4
    else:
        prof = [(21.6, 5.4, 4.2, 1.0), (25.0, 7.2, 5.4, 1.0), (30.0, 8.2, 6.0, 1.0), (35.0, 8.6, 6.2, 1.0), (39.0, 7.8, 5.6, 1.0), (42.0, 4.4, 3.6, 0.8)]
        out.append(K.loft('barrel', 'chest', 'ir', [ring(0, y, cz, rx, rz, 12, math.pi / 12) for y, rx, rz, cz in prof]))
        for i, y in enumerate((25.0, 30.0, 35.0)):
            r = [p for p in prof if p[0] == y][0]
            out.append(loop_tube('hoop%d' % i, 'chest', 'cu', 0, y, 1.0, r[1] + 0.15, r[2] + 0.15, 0.4, 16, 4))
        fz = -5.2
    # 胸の芯の窓: 銅の四角い枠 + 菱形の芯（光る）
    wy = 32.0 if v != 'C' else 31.0
    out.append(K.tube('win', 'chest', 'cu', [P(0, wy, fz + 1.4), P(0, wy, fz - 0.4)], 3.6, 4, phase=math.pi / 4))
    out.append(K.blob('core', 'chest', 'gl', P(0, wy, fz - 0.6), [1.7, 2.3, 0.6], 4, 3, rot=K.rot_m(0, 0, 0)))
    return out


def head(k):
    v = k['v']
    h = PIV['head']
    c = h + P(0, 2.9, -1.5 - (3.0 if v == 'C' else 0))  # v2: 雲に埋もれないよう前と上へ
    out = [K.blob('helm', 'head', 'ir2', c, [3.8, 3.9, 3.8], 8, 4,
                  fn=lambda p, d: p + P(0, 0.8, 0) * max(0, d[1]) + P(0, 0, -0.6) * max(0, -d[2]))]
    out.append(K.tube('neck', 'head', 'ir2', [h + P(0, -3.0, 2.0), c + P(0, -1.6, 0.6)], [2.4, 2.2], 6))  # 首: 雲の中へ沈める
    out.append(K.tube('visor', 'head', 'sk', [c + P(-2.9, 0.4, -3.5), c + P(2.9, 0.4, -3.5)], 0.9, 4, flat=0.6, up=(0, 0, 1)))
    out.append(K.blob('eyeL', 'head', 'gl', c + P(-1.4, 0.5, -4.2), [1.2, 0.5, 0.3], 4, 3))
    out.append(K.blob('eyeR', 'head', 'gl', c + P(1.5, 0.3, -4.2), [0.8, 0.4, 0.3], 4, 3))
    return out


def crown(k):
    """避雷針の林: 銅の竿 + 白い碍子の段。高さ不揃い、中央が最も高い。浮く鉄の板 3 枚（光る筋）。"""
    v = k['v']
    cc = PIV['crown'] + P(0, 0.6 if v != 'C' else -0.6, -3.0 if v == 'C' else 0.0)
    out = [K.blob('cr_base', 'crown', 'cu', cc, [3.2, 1.2, 3.2], 8, 3)]
    rods = [(0, 0, 13.0), (-2.4, 0.6, 9.0), (2.2, -0.4, 10.4), (-1.0, 2.4, 7.0), (1.6, 2.2, 8.2), (-3.2, -1.2, 5.6), (3.0, 1.4, 6.0)]
    if v == 'C':  # 背に沿って後ろへ並ぶ
        rods = [(0, -1.0, 9.0), (0, 2.0, 11.0), (0, 5.0, 8.0), (-1.6, 7.6, 6.0), (1.6, 9.6, 5.0)]
    for i, (x, z, ln) in enumerate(rods):
        b = cc + P(x, 0.4, z)
        tilt = P(x * 0.06, 1.0, z * 0.05 + (0.35 if v == 'C' else 0))
        tilt = K._unit(tilt)
        out.append(K.tube('rod%d' % i, 'crown', 'cu', [b - tilt * 0.8, b + tilt * ln], [0.45, 0.3], 4))
        for j in range(2 if ln > 7 else 1):
            q = b + tilt * (ln * (0.45 + 0.25 * j))
            out.append(K.tube('ins%d%d' % (i, j), 'crown', 'wh', [q, q + tilt * 0.6], [1.1 - 0.2 * j, 0.9 - 0.2 * j], 6))
        out.append(K.blob('tip%d' % i, 'crown', 'wh', b + tilt * (ln + 0.3), [0.5, 0.7, 0.5], 4, 3))
    # 浮く鉄の板（頭のまわりの 3 枚、少し傾く）
    plates = [(P(-9.5, 52.0, 1.0), 25), (P(10.0, 55.0, 2.0), -20), (P(-3.0, 62.0, 4.0), 8)] if v != 'C' else \
             [(P(-8.0, 48.0, 6.0), 30), (P(8.5, 50.0, 7.0), -28), (P(0.0, 56.0, 10.0), 0)]
    for i, (c, rz) in enumerate(plates):
        out.append(K.blob('plate%d' % i, 'crown', 'ir2', c, [2.0, 4.6 - 0.6 * i, 0.7], 4, 3, rot=K.rot_m(0, 15 * i, rz)))
        out.append(K.blob('pline%d' % i, 'crown', 'gl', c + P(0, 0, -0.45), [0.3, 3.4 - 0.5 * i, 0.4], 4, 3, rot=K.rot_m(0, 15 * i, rz)))
    return out


def arm(s, k):
    v = k['v']
    a, f = ('arm_l', 'fore_l') if s < 0 else ('arm_r', 'fore_r')
    sh, el = PIV[a], PIV[f]
    out = []
    big = {'A': 1.0, 'B': 1.25, 'C': 1.1}[v]
    # 肩: A は段の鉄板 3 枚、B は雲の塊、C は前へ突き出た肩甲
    if v == 'A':
        for i in range(3):
            y = 41.0 - 1.8 * i
            pts = [P(s * (5.6 + 0.6 * i), y + 0.6, 1.0), P(s * (8.8 + 0.6 * i), y + 0.2, 1.0), P(s * (11.4 + 0.4 * i), y - 2.0, 1.0)]
            out.append(K.tube('%s_pd%d' % (a, i), a, 'ir' if i != 1 else 'cu', pts, [4.8 - 0.6 * i, 4.6 - 0.6 * i, 3.8 - 0.5 * i], 8,
                              flat=0.26, up=(0, 0, 1)))
    elif v == 'B':
        c0 = sh + P(s * 1.4, 1.6, 0.6)
        out.append(K.blob(a + '_pd0', a, 'cd', c0, [4.6, 4.0, 4.6], 8, 4))
        for j, (dx, dy, dz, r) in enumerate(((2.4, 2.6, 0.4, 2.2), (0.4, 3.4, -1.6, 2.0), (3.6, 0.2, -0.6, 1.9), (-0.6, 2.8, 2.2, 1.8))):
            out.append(K.blob('%s_pf%d' % (a, j), a, 'cd', c0 + P(s * dx, dy, dz), [r, r * 0.9, r], 8, 4, rot=K.rot_m(0, 30 * j, 0)))
    else:
        out.append(K.blob(a + '_pd0', a, 'ir', sh + P(s * 1.0, 1.4, -2.0), [4.2, 3.4, 5.0], 8, 4, rot=K.rot_m(-20, 0, 0)))
    out.append(K.tube(a + '_up', a, 'ir2', [sh + P(-s * 1.4, 0.2, 0), el], [2.2, 2.0], 6, phase=math.pi / 6))
    if v == 'C':
        wr = el + P(s * 1.6, -22.0, -6.0)  # 地に着く前脚
    else:
        wr = el + P(s * 1.2, -7.6, -1.0)
    out.append(K.tube(f + '_fa', f, 'ir', [el, wr + P(0, 1.6, 0)], [2.0, 2.6 * big], 6, phase=math.pi / 6))
    out.append(loop_tube(f + '_cuff', f, 'cu', wr[0], wr[1] + 2.0, wr[2], 2.9 * big, 2.9 * big, 0.5, 12, 4))
    fc = wr + P(0, -2.4 * big, -0.4)
    out.append(K.blob(f + '_fist', f, 'cu', fc, [3.4 * big, 3.4 * big, 3.2 * big], 8, 4, rot=K.rot_m(0, 22.5, 0)))
    for j in range(4):
        x = (-1.5 + j) * 1.3 * big
        out.append(K.blob('%s_kn%d' % (f, j), f, 'ir2', fc + P(x, -0.8, -2.9 * big), [0.8, 1.0, 0.8], 5, 3))
    return out


def lower(k):
    v = k['v']
    out = [K.blob('waist', 'body', 'ir2', P(0, 21.0, 1.0), [4.8, 2.8, 4.0], 10, 4)]
    out.append(loop_tube('belt', 'body', 'cu', 0, 21.6, 1.0, 5.1, 4.3, 0.5, 16, 4))
    if v == 'A':
        rows_f = [(22.0, 5.0, 4.0, 1.0), (13.0, 6.6, 5.0, 0.8), (4.0, 7.6, 5.8, 0.6)]
        rows_b = [(22.0, 5.0, 4.0, 1.2), (13.0, 6.8, 5.4, 1.6), (3.6, 7.8, 6.2, 2.0)]
        hf = [0.0, 1.2, 0.3, 1.8, 0.2, 1.0, 0.0, 1.6, 0.5]
        hb = [1.0, 0.0, 1.6, 0.3, 1.2, 0.0, 1.8, 0.4, 0.8, 0.0, 1.2]
        out.append(shell('robe_f0', 'robe_f', 'ir', 100, 260, rows_f, 9, 0.8, hem=lambda j: hf[j]))
        out.append(shell('robe_b0', 'robe_b', 'ir', -96, 96, rows_b, 11, 0.8, hem=lambda j: hb[j]))
        for s, lg in ((-1, 'leg_l'), (1, 'leg_r')):
            out.append(K.tube(lg + '_sh', lg, 'ir2', [P(s * 3.2, 21.0, 0.6), P(s * 3.4, 4.0, 0.2)], [1.8, 2.0], 6))
    elif v == 'C':
        for s, lg in ((-1, 'leg_l'), (1, 'leg_r')):
            out.append(K.tube(lg + '_th', lg, 'ir', [P(s * 3.4, 21.0, 1.0), P(s * 5.0, 12.0, 3.0), P(s * 5.2, 2.0, 1.0)], [2.6, 2.2, 2.4], 6))
            out.append(K.blob(lg + '_ft', lg, 'cu', P(s * 5.2, 1.4, -0.4), [2.6, 1.4, 3.4], 8, 3))
        out.append(shell('robe_b0', 'robe_b', 'ir', -80, 80, [(22.0, 5.0, 4.2, 1.4), (15.0, 6.2, 5.2, 2.0)], 9, 0.7))
    return out


def tails(k):
    """尾 5 本（sw_tail0〜4）: 腰から垂れる稲妻。A は地まで届く鎖の裾、B は脚の代わりの稲妻の柱、C は後ろへ引きずる電線。"""
    v = k['v']
    out = []
    for i in range(5):
        p0 = PIV['sw_tail%d' % i]
        a = math.radians(-60 + 30 * i)
        if v == 'B':
            end = P(math.sin(a) * 9.0, 0.0, 1.0 + math.cos(a) * 5.0)
            out.append(bolt('tl%d' % i, 'sw_tail%d' % i, 'wh', p0 + P(0, 1.0, 0), end, 6, 1.7, 2.2, 0.7, seed=i))
        elif v == 'C':
            end = p0 + P(math.sin(a) * 6.0, -20.6, 12.0 + 4.0 * (i % 2))
            out.append(bolt('tl%d' % i, 'sw_tail%d' % i, 'wh', p0 + P(0, 0.6, 1.6), end, 5, 1.0, 0.8, 0.0, seed=i))
        else:
            end = P(math.sin(a) * 8.6, 2.0 + (i % 2) * 2.0, 1.0 - math.cos(a) * 5.0)
            out.append(bolt('tl%d' % i, 'sw_tail%d' % i, 'wh', p0 + P(0, 0.4, 0), end, 6, 1.2, 0.7, 0.0, seed=i))
    return out


def build(v='A'):
    k = dict(v=v)
    F = torso(k) + head(k) + crown(k) + arm(-1, k) + arm(1, k) + lower(k) + tails(k)
    if v == 'C':
        # 前へ屈む: 胸から上を胸の支点のまわりに 28 度倒す
        R = K.rot_m(28, 0, 0)
        piv = PIV['chest']
        for p in F:
            if p.bone in ('chest', 'head', 'crown', 'arm_l', 'arm_r') and not p.name.startswith(('fore', )):
                p.V = (p.V - piv) @ R.T + piv
    return F


def tri_count(F):
    return sum(len(f) - 2 for p in F for f in p.F)


NAMES = {'A': 'A 避雷の塔（樽の鉄の胴・段の肩・地まで届く稲妻の裾）',
         'B': 'B 雷雲の巨人（雲の塊の胴・脚の代わりの稲妻の柱・巨大な拳）',
         'C': 'C 鉄塔の獣（前屈み・地に着く前脚・背に並ぶ避雷針・引きずる電線）'}


def sil_sheet(out):
    views = [('前', 0, 0), ('横', 90, 0), ('後ろ', 180, 0)]
    W, H = 300, 380
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    res = []
    for r, v in enumerate('ABC'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            im = K.render(F, yaw, pit, (W, H), 5.0, (0, 32, 0), flat=(214, 206, 190))
            pl = K.render([], 0, 0, (W, H), 5.0, (0, 32, 0), bg=(0, 0, 0, 0), extra=[(p, (90, 130, 200)) for p in K.player_box(-24)])
            im.alpha_composite(pl)
            sheet.paste(im, (i * W, y + 30))
        res.append((v, tri_count(F)))
    sheet.save(out)
    print(out, res)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/king_storm_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(0), sys.argv[3], name='king_storm_' + sys.argv[2])
        print('parts', len(F), 'tris', tri_count(F))
