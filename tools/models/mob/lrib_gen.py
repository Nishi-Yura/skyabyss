# -*- coding: utf-8 -*-
"""肋の主 lord_rib のメッシュの出発点（12/04、docs/STYLE.md。道具は lordmesh.py）。

  python -I tools/models/mob/lrib_gen.py sil [<出力.png>]        # シルエット 3 案（構造が違う 3 つ）
  python -I tools/models/mob/lrib_gen.py bb <案> <出力.bbmodel>
モチーフ（箱の版と 15_high_poly「肋の檻の灯守」から残すもの）: 骨の白の骸、横の弧の肋で組んだ檻、檻の中の紅の肉と光る芯、
肋の脇に吊る灯 10 個（sw_lamp0〜9）、頭の枝角、右手の杖。骨の名前と支点は今の geo と同じ（前 = -Z）。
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
from kam_gen import shell  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
SKEL = json.loads((ROOT / 'tools/sources/lord_rib_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 30, 0)


# 敵の武器（受け口の骨の形）は体と別のメッシュにする（lordmesh install → install_lowpoly.py --split。LowPolyGeoRenderer の OwnWeaponLayer が描く）
SPLIT = ('socket_main',)


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def ribs(k):
    """肋: 背骨から左右へ横の弧（前は空ける）。A は檻、B は大きな樽の檻、C は外へ長く伸びて先が上へ反る枝。"""
    v = k['v']
    out = [K.tube('spine', 'chest', 'bn', [P(0, 27.5, 3.2), P(0, 38.0, 4.2), P(0, 49.0, 2.4)], [1.3, 1.4, 1.2], 6)]
    out.append(K.tube('sternum', 'chest', 'bn', [P(0, 46.0, -4.4), P(0, 36.5, -4.6)], [0.8, 0.6], 4, flat=0.6, up=(0, 0, 1)))
    sc = {'A': 1.45, 'B': 1.35, 'C': 1.0}[v]  # A: 檻を体でいちばん大きな塊にする
    nr = 7 if v == 'A' else 5
    for i in range(nr):
        y = 48.0 - 2.6 * i
        rx = (6.6 - 0.45 * abs(i - 1.8)) * sc
        rz = 4.8 * sc
        cz = 0.0
        for s in (-1, 1):
            pts = []
            for a in np.linspace(8, 158, 7):
                r = math.radians(a)
                x = s * rx * math.sin(r)
                z = cz + rz * math.cos(r)
                yy = y - 0.9 * math.sin(r)  # 肋は脇で少し下がる
                if v == 'C' and a > 70:
                    ext = (a - 70) / 88.0
                    x *= 1.0 + 1.3 * ext
                    yy += 4.0 * ext ** 2
                    z = cz + rz * math.cos(math.radians(70)) * (1 - ext)
                pts.append(P(x, yy, z))
            pts[0] = P(s * 0.6, y, 3.6)
            out.append(K.tube('rib%d%d' % (s > 0, i), 'chest', 'bn', pts, [1.3, 1.25, 1.15, 1.05, 0.95, 0.85, 0.7], 4, phase=math.pi / 4, flat=0.5, up=(0, 1, 0)))  # 帯の肋（上下に厚く前後に薄い）
    # 首の椎骨と肩の受け（支点を親の中に置く: 頭は 80 度、右腕は 180 度まで回る）
    out.append(K.blob('atlas', 'chest', 'bn', PIV['head'] + P(0, -0.4, 0.8), [1.9, 1.7, 2.1], 6, 4))
    for s_ in (-1, 1):
        out.append(K.blob('socket%d' % (s_ > 0), 'chest', 'bn', PIV['arm_r' if s_ > 0 else 'arm_l'] + P(-s_ * 0.4, 0, 0), [2.2, 2.0, 2.2], 6, 4))
    # 檻の中の肉と芯
    out.append(K.blob('flesh', 'chest', 'fl', P(0, 41.0, 1.0), [3.6 * sc, 5.4, 3.0 * sc], 8, 5,
                      fn=lambda p, d: p + P(0, 0.6, 0) * math.sin(d[0] * 3.0) ** 2))
    out.append(K.blob('heart', 'lamps', 'gl', P(0, 44.6, -0.6), [1.6, 2.0, 1.4], 6, 4))  # 芯は支点（y 46）の近くに（回っても肉の中）
    return out


def head(k):
    h = PIV['head']
    c = h + P(0, 4.0, -1.4)
    out = [K.blob('skull', 'head', 'bn', c, [4.2, 4.6, 4.6], 8, 5,
                  fn=lambda p, d: p + P(0, 0, -0.8) * max(0, -d[2]) * max(0, -d[1] + 0.3) + P(0, 0.6, 0) * max(0, d[1]))]
    out.append(K.tube('neck', 'head', 'bn', [h + P(0, -4.4, 2.6), c + P(0, -2.0, 0.8)], [1.4, 1.3], 6))  # 首は背骨の中まで
    for s in (-1, 1):
        out.append(K.blob('sock%d' % (s > 0), 'head', 'sk', c + P(s * 1.6, 0.5, -4.2), [1.3, 1.4 if s < 0 else 1.0, 0.7], 6, 4))
        out.append(K.blob('eye%d' % (s > 0), 'head', 'gl', c + P(s * 1.6, 0.4, -4.65), [0.55 if s < 0 else 0.38] * 2 + [0.25], 4, 3))
    out.append(K.blob('nose', 'head', 'sk', c + P(0, -1.1, -4.4), [0.55, 0.7, 0.4], 4, 3))
    # 枝角: 左右で枝の数が違う
    for s, n in ((-1, 3), (1, 2)):
        b = c + P(s * 2.6, 3.2, 0.6)
        top = b + P(s * 6.0, 10.5, 2.0)
        out.append(K.tube('ant%d' % (s > 0), 'head', 'bn', [b, b + P(s * 2.6, 4.6, 0.8), top], [1.0, 0.8, 0.0], 5, tip1=True))
        for j in range(n):
            q = b + (top - b) * (0.35 + 0.22 * j)
            out.append(K.tube('ant%d_%d' % (s > 0, j), 'head', 'bn', [q, q + P(s * (3.4 - 0.6 * j), 3.6, -0.8 + 0.8 * j)], [0.6, 0.0], 4, tip1=True))
    jw = PIV['jaw']
    out.append(K.blob('jawb', 'jaw', 'bn', jw + P(0, 0.2, 0.2), [2.6, 1.0, 2.2], 8, 3,
                      fn=lambda p, d: p + P(0, 0, -0.4) * max(0, -d[2])))
    for j in range(4):
        out.append(K.blob('tooth%d' % j, 'jaw', 'bn', jw + P(-1.2 + 0.8 * j, 1.1, -1.7), [0.3, 0.55, 0.3], 4, 3))
    return out


def limbs(k):
    v = k['v']
    out = []
    for s in (-1, 1):
        a, f = ('arm_l', 'fore_l') if s < 0 else ('arm_r', 'fore_r')
        sh, el = PIV[a], PIV[f]
        out.append(K.blob(a + '_sh', a, 'bn', sh + P(-s * 0.8, 0.4, 0), [3.2, 2.2, 3.0], 6, 4))
        out.append(K.blob(a + '_scap', a, 'bn', sh + P(-s * 3.2, -2.6, 4.2), [3.0, 4.0, 0.9], 6, 3, rot=K.rot_m(0, s * 20, s * 12)))  # 肩甲骨の板
        out.append(K.tube(a + '_clav', a, 'bn', [sh + P(-s * 0.6, 0.6, 0), P(s * 1.0, 47.6, 2.4)], [0.9, 0.8], 5))  # 鎖骨: 背骨へ
        out.append(K.tube(a + '_hum', a, 'bn', [sh + P(-s * 1.0, 0, 0), el], [1.6, 1.4], 6))
        ln = 13.0 if v != 'C' else 10.0
        wr = el + P(s * 0.4, -ln, -1.0)
        out.append(K.blob(f + '_elb', f, 'bn', el, [1.2, 1.2, 1.2], 6, 4))
        out.append(K.tube(f + '_ul', f, 'bn', [el + P(-0.4 * s, 0, 0), wr + P(-0.4 * s, 0, 0)], [1.0, 0.9], 5))
        out.append(K.tube(f + '_ra', f, 'bn', [el + P(0.5 * s, 0, 0.2), wr + P(0.5 * s, 0, 0.2)], [0.9, 0.8], 5))
        out.append(K.blob(f + '_hand', f, 'bn', wr + P(0, -0.6, 0), [1.3, 1.1, 1.0], 6, 4))
        for j in range(4):
            b = wr + P(-1.0 + 0.66 * j, -1.2, -0.4)
            out.append(K.tube('%s_f%d' % (f, j), f, 'bn', [b, b + P(0, -2.0, -0.6), b + P(0, -3.4, 0.4)], [0.3, 0.25, 0.0], 4, tip1=True))
        if s > 0:  # 杖: 手を貫く長い竿、上に鉤と小さな鈴
            top = wr + P(0.6, 22.0, -1.0)
            out.append(K.tube('staff', 'socket_main', 'wd', [wr + P(0.6, -12.0, -1.0), top], [0.55, 0.5], 6))
            out.append(K.tube('hook', 'socket_main', 'ir', [top, top + P(0, 2.0, 0), top + P(-2.4, 3.0, 0), top + P(-3.2, 1.0, 0)], [0.45, 0.42, 0.4, 0.35], 4))
        lg, sn = ('leg_l', 'shin_l') if s < 0 else ('leg_r', 'shin_r')
        hp, kn = PIV[lg], PIV[sn]
        out.append(K.tube(lg + '_fem', lg, 'bn', [hp + P(-s * 1.2, 0.6, 0.8), kn], [1.7, 1.4], 6))
        ft = kn + P(s * 0.2, -14.2, -0.6)
        out.append(K.blob(sn + '_kn', sn, 'bn', kn, [1.3, 1.3, 1.3], 6, 4))
        out.append(K.tube(sn + '_tib', sn, 'bn', [kn, ft + P(0, 1.0, 0)], [1.3, 1.0], 6))
        out.append(K.blob(sn + '_ft', sn, 'bn', ft + P(0, 0.2, -1.4), [1.4, 0.7, 2.6], 6, 3))
    out.append(K.blob('pelvis', 'body', 'bn', P(0, 27.4, 1.2), [6.6, 3.0, 4.0], 8, 4))
    rows_f = [(27.6, 5.0, 3.6, 1.0), (22.0, 5.6, 4.2, 0.8), (15.5, 5.0, 4.4, 0.6)]
    rows_b = [(27.6, 5.0, 3.6, 1.2), (22.0, 5.8, 4.4, 1.6), (16.0, 5.4, 4.8, 2.0)]
    hf = [0.0, 2.4, 0.6, 3.2, 0.4, 2.0, 0.2]
    hb = [1.4, 0.0, 2.6, 0.6, 2.2, 0.0, 1.8, 0.4, 1.0]
    out.append(shell('cloth_f', 'body', 'cl', 120, 240, rows_f, 7, 0.6, hem=lambda j: hf[j]))
    out.append(shell('cloth_b', 'body', 'cl', -70, 70, rows_b, 9, 0.6, hem=lambda j: hb[j]))
    return out


def lamps(k):
    """灯 10 個: 支点（肋の脇）から鎖で吊る鉄の籠 + 光る芯。長さ不揃い。"""
    out = []
    for i in range(10):
        p0 = PIV['sw_lamp%d' % i]
        # 吊り元 = 支点のすぐ上の肋の前の弧の上の点（鎖が肋に巻き付く）
        sc = 1.45
        ys = [48.0 - 2.6 * j for j in range(7)]
        j = min(range(7), key=lambda j: abs(ys[j] - (p0[1] + 1.5 + 2.6 * (i % 2))))
        rx = (6.6 - 0.45 * abs(j - 1.8)) * sc
        rz = 4.8 * sc
        x = float(np.clip(p0[0], -0.92 * rx, 0.92 * rx))
        sa = abs(x) / rx
        top = P(x, ys[j] - 0.9 * sa, -rz * math.sqrt(1 - sa * sa))
        ch = [1.6, 2.6, 2.0, 3.4, 1.4, 2.8, 2.2, 1.8, 3.0, 2.4][i]
        c = top + P(0, -ch - 1.6, 0)
        out.append(K.tube('chain%d' % i, 'sw_lamp%d' % i, 'ir', [top + P(0, 0.5, 0.3), c + P(0, 1.2, 0)], 0.2, 4))
        out.append(K.blob('cage%d' % i, 'sw_lamp%d' % i, 'ir', c + P(0, 1.2, 0), [1.0, 0.45, 1.0], 4, 3, rot=K.rot_m(0, 45, 0)))  # 笠
        out.append(K.blob('base%d' % i, 'sw_lamp%d' % i, 'ir', c + P(0, -1.2, 0), [0.8, 0.35, 0.8], 4, 3, rot=K.rot_m(0, 45, 0)))  # 受け皿
        out.append(K.blob('flame%d' % i, 'sw_lamp%d' % i, 'gl', c, [0.8, 1.3, 0.8], 4, 3))  # 火は笠と受け皿の間で見える
    return out


def build(v='A'):
    k = dict(v=v)
    F = ribs(k) + head(k) + limbs(k) + lamps(k)
    if v == 'B':
        R = K.rot_m(32, 0, 0)
        piv = PIV['chest']
        for p in F:
            if p.bone in ('chest', 'lamps', 'head', 'jaw', 'arm_l', 'arm_r', 'fore_l', 'fore_r') or p.bone.startswith('sw_lamp'):
                p.V = (p.V - piv) @ R.T + piv
    return F


def tri_count(F):
    return sum(len(f) - 2 for p in F for f in p.F)


NAMES = {'A': 'A 檻の灯守（直立の骸・横の弧の肋の檻・脇に吊る灯・枝角・杖）',
         'B': 'B 檻を背負う者（大きな樽の檻・前屈み・頭が低い）',
         'C': 'C 灯の樹（肋が外へ長く伸びて先が上へ反る枝・灯は枝先）'}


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
            im = K.render(F, yaw, pit, (W, H), 5.0, VIEW_C, flat=(214, 206, 190))
            pl = K.render([], 0, 0, (W, H), 5.0, VIEW_C, bg=(0, 0, 0, 0), extra=[(p, (90, 130, 200)) for p in K.player_box(-24)])
            im.alpha_composite(pl)
            sheet.paste(im, (i * W, y + 30))
        res.append((v, tri_count(F)))
    sheet.save(out)
    print(out, res)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/lord_rib_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='lord_rib_' + sys.argv[2])
        print('parts', len(F), 'tris', tri_count(F))
