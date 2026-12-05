# -*- coding: utf-8 -*-
"""影の王 king_shadow のメッシュの出発点（12/04、docs/STYLE.md。見本は骨の王 kbm_gen.py・灰の王 kam_gen.py）。

  python -I tools/models/mob/kshm_gen.py sil [<出力.png>]          # シルエット 3 案（構造が違う 3 つ）
  python -I tools/models/mob/kshm_gen.py bb <案> <出力.bbmodel>     # 出発点を Blockbench（free）へ。開くのは kshm.py open
モチーフ（12/03 の箱の版から残すもの）: 黒い影の体、紅の差し色、白い面（縦の紅の筋・不揃いの目）、頭の後ろへ折れて伸びる灰色の角、
地に広がる影の触手 14 本（sw_train0〜13）。骨の名前と支点は今の geo（tools/sources/king_shadow_mesh/skeleton_1204.json の c0）と同じ。
座標は geo と同じ（1/16 ブロック、y 上、前 = -Z）。肩は高く（y 49）、頭は肩より前で低い（z -7）。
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
SKEL = json.loads((ROOT / 'tools/sources/king_shadow_mesh/skeleton_1204.json').read_text(encoding='utf-8'))


def skeleton(c=0):
    return SKEL['c%d' % c]['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


# ---------------------------------------------------------------------- 部品
def torso(k):
    """胴（chest）: 腰から肩へ。A は背が瘤に盛り上がる猫背、B は細い帳の筒、C は前へ倒れた短い胴。"""
    v = k['v']
    if v == 'A':
        prof = [(24.0, 4.6, 3.8, 1.0), (30.0, 5.6, 4.6, 1.6), (36.0, 6.6, 5.4, 2.8), (42.0, 8.4, 6.2, 3.6), (47.0, 9.6, 6.0, 3.0), (50.6, 6.4, 4.6, 1.4)]
    elif v == 'B':
        prof = [(24.0, 4.0, 3.4, 1.0), (32.0, 4.4, 3.6, 1.0), (40.0, 5.2, 4.0, 1.2), (46.0, 8.6, 4.8, 1.0), (49.6, 9.4, 4.4, 0.6), (51.4, 5.0, 3.4, 0.4)]
    else:
        prof = [(24.0, 4.4, 4.0, 3.0), (29.0, 3.8, 3.6, 2.6), (35.0, 5.6, 4.6, 1.2), (41.0, 8.6, 5.4, -0.6), (46.6, 10.4, 5.2, -2.0), (50.2, 6.0, 3.8, -3.0)]
    rings_ = [ring(0, y, cz, rx, rz, 10, math.pi / 10) for y, rx, rz, cz in prof]
    out = [K.loft('torso', 'chest', 'sh', rings_)]
    if v == 'C':
        # 蜘蛛の腹: 腰の後ろに張り出す大きな袋（背に紅の砂時計を描く）
        out.append(K.blob('abd', 'body', 'sh', P(0, 24.0, 13.0), [7.6, 7.0, 10.4], 10, 6, rot=K.rot_m(-25, 0, 0),
                          fn=lambda p, d: p + P(0, 1.4, 0) * max(0, d[1]) * max(0, d[2]) + P(0, -0.8, 0) * max(0, -d[1])))
    # 胸の紅: 縦の裂け目（光る）と襟の紅の V
    fz = min(cz - rz for y, rx, rz, cz in prof[2:4]) - 0.2
    out.append(K.tube('slit', 'chest', 'gl', [P(0, 33.0, fz + 0.9), P(0, 40.0, fz + 0.5)], [0.35, 0.5], 4, flat=0.5, tip0=True, tip1=True))
    out.append(K.tube('slit_rim', 'chest', 'cr', [P(0, 32.2, fz + 1.3), P(0, 40.8, fz + 0.9)], [0.9, 1.1], 6, flat=0.45, tip0=True, tip1=True))
    y4, rx4, rz4, cz4 = prof[4]
    collar = [P(-rx4 * 0.8, y4 + 0.6, cz4 - rz4 * 0.6), P(-2.0, y4 - 5.0, cz4 - rz4 - 0.3), P(0, y4 - 7.0, cz4 - rz4 - 0.2),
              P(2.0, y4 - 5.0, cz4 - rz4 - 0.3), P(rx4 * 0.8, y4 + 0.6, cz4 - rz4 * 0.6)]
    out.append(K.tube('collar', 'chest', 'cr', collar, 0.55, 4, phase=math.pi / 4))
    # 肩の棘（左右で数が違う）
    for s, n in ((-1, 3), (1, 2)):
        for i in range(n):
            b = P(s * (7.2 + 1.2 * i), y4 + 0.4 - 0.9 * i, cz4 - 1.0 + 1.6 * i)
            out.append(K.tube('spk%d%d' % (s > 0, i), 'chest', 'sh2', [b, b + P(s * (1.6 + 0.6 * i), 4.6 - 1.2 * i, 1.4 + 0.5 * i)],
                              [1.0 - 0.15 * i, 0.0], 4, tip1=True))
    return out


def head(k):
    """頭: 頭巾（影）の中に白い面。面は縦長、左目 = 長い縦の裂け目、右目 = 小さな点、左目の下に紅の筋。"""
    h = PIV['head']
    c = h + P(0, -1.0, -1.6)
    out = [K.blob('hood', 'head', 'sh', h + P(0, 0.6, 1.2), [4.2, 4.8, 4.6], 8, 5,
                  fn=lambda p, d: p + P(0, 1.4, 0.6) * max(0, d[1]) ** 2 + P(0, 0, 1.6) * max(0, -d[2]) * max(0, 1 - abs(d[0]) * 1.4))]
    out.append(K.blob('mask', 'head', 'ms', c, [2.6, 3.8, 1.8], 8, 5,
                      fn=lambda p, d: p - P(0, 1.2, 0) * max(0, -d[1]) ** 2 + P(0, 0, 0.5) * max(0, -d[2]) * abs(d[0])))
    fzm = c[2] - 1.8
    out.append(K.blob('eyeL_s', 'head', 'sk', c + P(-1.0, 0.5, -1.45), [0.65, 1.8, 0.4], 6, 4, rot=K.rot_m(0, 0, 10)))
    out.append(K.blob('eyeL', 'head', 'gl', c + P(-1.0, 0.4, -1.75), [0.32, 1.35, 0.25], 4, 3, rot=K.rot_m(0, 0, 10)))
    out.append(K.blob('eyeR_s', 'head', 'sk', c + P(1.2, 1.1, -1.4), [0.5, 0.5, 0.35], 6, 4))
    out.append(K.blob('eyeR', 'head', 'gl', c + P(1.2, 1.1, -1.7), [0.24, 0.24, 0.2], 4, 3))
    out.append(K.tube('mark', 'head', 'cr', [c + P(-1.1, -1.4, -1.55), c + P(-1.2, -3.4, -1.0)], [0.32, 0.2], 4, flat=0.5))
    out.append(K.tube('mark2', 'head', 'cr', [c + P(0.0, 3.6, -1.3), c + P(0.0, 1.8, -1.85)], 0.28, 4, flat=0.5))
    return out


def crown(k):
    """冠（crown）: 頭巾の後ろから後ろ上へ折れて伸びる灰色の角 2 本 + 小さな枝。A は折れ線、B は細い光輪の棘、C は長い鎌。"""
    v = k['v']
    h = PIV['head']
    out = []
    if v == 'B':
        cc = h + P(0, 3.2, 3.2)
        for i in range(7):
            a = math.radians(-75 + 25 * i)
            ln = [5.0, 7.0, 9.5, 12.0, 9.0, 6.5, 4.5][i]
            b = cc + P(math.sin(a) * 3.2, math.cos(a) * 3.2, 0.6)
            out.append(K.tube('horn%d' % i, 'crown', 'gy', [b, b + P(math.sin(a) * ln, math.cos(a) * ln, 1.8)], [0.6, 0.0], 4, tip1=True))
        out.append(loop_tube('halo', 'crown', 'gy', cc[0], cc[1], cc[2] + 0.6, 3.4, 3.4, 0.35, 14, 4))
        return out
    sc = 1.0 if v == 'A' else 1.35
    for s in (-1, 1):
        pts = [h + P(s * 1.2, 4.0, 1.0), h + P(s * 2.6, 7.4, 6.0), h + P(s * 4.2 * sc, 9.0 * sc, 12.0),
               h + P(s * 7.0 * sc, 14.5 * sc, 15.0 * sc), h + P(s * 11.0 * sc, 17.0 * sc, 13.0 * sc)]
        out.append(K.tube('horn%d' % (s > 0), 'crown', 'gy', pts, [1.0, 0.95, 0.8, 0.55, 0.0], 5, tip1=True))
        # 枝: 2 つ目の折れから外へ
        b = pts[2]
        out.append(K.tube('twig%d' % (s > 0), 'crown', 'gy', [b + P(0, 0, -0.4), b + P(s * 3.0, 2.4, 1.6)], [0.5, 0.0], 4, tip1=True))
    return out


def robe(k):
    """衣（robe_f / robe_b）: 腰から触手の付け根（y 8.8）まで。C は短い腰巻き。"""
    v = k['v']
    if v == 'C':
        rows_f = [(27.4, 4.6, 3.8, 1.3), (21.0, 7.0, 5.4, 1.6), (15.0, 7.8, 5.8, 1.6)]
        rows_b = [(27.4, 4.6, 3.8, 1.3), (21.0, 7.4, 5.8, 2.4), (14.6, 8.4, 6.4, 3.0)]
    elif v == 'B':
        rows_f = [(26.0, 4.4, 3.8, 1.0), (17.0, 5.6, 4.6, 1.0), (9.0, 7.0, 5.6, 1.0)]
        rows_b = [(26.0, 4.4, 3.8, 1.0), (17.0, 5.8, 4.8, 1.2), (9.0, 7.4, 6.0, 1.4)]
    else:
        rows_f = [(27.0, 5.0, 4.2, 1.2), (18.0, 6.4, 5.0, 1.0), (9.6, 7.4, 5.8, 0.8)]
        rows_b = [(27.0, 5.0, 4.2, 1.4), (18.0, 6.8, 5.6, 1.8), (9.6, 7.8, 6.4, 2.2)]
    hf = [0.0, 1.8, 0.4, 2.6, 0.2, 1.4, 0.0, 2.2, 0.6]
    hb = [1.4, 0.0, 2.2, 0.4, 1.8, 0.0, 2.6, 0.6, 1.0, 0.0, 1.6]
    out = [K.blob('waist', 'body', 'sh2', P(0, 26.0, 1.2), [4.8, 2.8, 4.0], 10, 4)]
    out.append(loop_tube('belt', 'body', 'cr', 0, 26.6, 1.2, 5.1, 4.3, 0.5, 16, 4))
    if v == 'C':
        # 脚の付け根の塊（頭胸部の下面）: 腰巻きの下から y 6 まで、脚 14 本の根元を受ける
        out.append(K.blob('hub', 'body', 'sh2', P(0, 11.0, 1.0), [8.8, 6.6, 8.4], 12, 5,
                          fn=lambda p, d: p + P(0, -1.6, 0) * max(0, -d[1]) ** 2))
    out.append(shell('robe_f0', 'robe_f', 'sh', 100, 260, rows_f, 9, 0.8, hem=lambda j: hf[j]))
    out.append(shell('robe_b0', 'robe_b', 'sh', -96, 96, rows_b, 11, 0.8, hem=lambda j: hb[j]))
    return out


def arm(s, k):
    """腕: 高い肩から下がる長い腕。A は地に届く細い腕と長い爪、B は平たい袖、C は前へ構える鎌の腕。"""
    v = k['v']
    a, f = ('arm_l', 'fore_l') if s < 0 else ('arm_r', 'fore_r')
    sh, el = PIV[a], PIV[f]
    out = []
    if v == 'B':
        out.append(K.tube(a + '_up', a, 'sh', [sh + P(-s * 1.0, 0.4, 0), el], [2.6, 2.4], 6, flat=0.5, up=(0, 0, 1)))
        wr = el + P(s * 1.6, -14.0, -1.0)
        out.append(K.tube(f + '_sl', f, 'sh', [el + P(0, 0.8, 0), el + (wr - el) * 0.5, wr], [2.4, 3.2, 4.0], 6, flat=0.45, up=(0, 0, 1)))
        out.append(loop_tube(f + '_cuff', f, 'cr', wr[0], wr[1] + 0.6, wr[2], 3.6, 1.6, 0.35, 12, 4))
        hand = wr + P(0, -1.0, -0.4)
    elif v == 'C':
        out.append(K.tube(a + '_up', a, 'sh', [P(s * 6.4, 47.6, -1.8), sh + P(0, -0.6, 0), el], [2.2, 2.0, 1.7], 6))
        wr = el + P(s * 1.0, 4.0, -12.0)
        out.append(K.tube(f + '_fa', f, 'sh', [el, wr], [1.6, 1.3], 6))
        # 12/05: 鎌を長く（前腕の 1.6 倍）。手首から前へ反り、下へ大きく曲がって先が内へ戻る
        out.append(K.tube(f + '_blade', f, 'gy', [wr + P(0, 0.6, 0.6), wr + P(0, -3.0, -5.5), wr + P(-s * 0.4, -10.0, -7.5), wr + P(-s * 0.8, -16.5, -4.5),
                                                 wr + P(-s * 1.2, -20.5, 1.5)], [1.25, 1.35, 1.1, 0.7, 0.0], 4, flat=0.32, up=(1, 0, 0), tip1=True))
        out.append(K.blob(f + '_elb', f, 'sh2', el, [1.9, 1.9, 1.9], 6, 4))
        return out
    else:
        out.append(K.tube(a + '_up', a, 'sh', [sh + P(-s * 1.0, 0.4, 0), el], [1.9, 1.5], 6))
        wr = el + P(s * 1.4, -16.0, -1.4)
        out.append(K.tube(f + '_fa', f, 'sh', [el, (el + wr) / 2 + P(s * 0.6, 0, 0), wr], [1.4, 1.2, 1.0], 6))
        out.append(K.blob(f + '_elb', f, 'sh2', el, [1.6, 1.6, 1.6], 6, 4))
        hand = wr + P(0, -0.8, -0.2)
    out.append(K.blob(f + '_hand', f, 'sh2', hand, [1.5, 1.4, 1.3], 6, 4))
    ln = 5.0 if v == 'A' else 3.4
    for j in range(4):
        x = (-1.5 + j) * 0.8
        b = hand + P(x, -0.8, -0.6)
        out.append(K.tube('%s_cl%d' % (f, j), f, 'gy', [b, b + P(x * 0.5, -ln * 0.6, -1.2), b + P(x * 0.8, -ln, 0.2)],
                          [0.4, 0.3, 0.0], 4, tip1=True))
    return out


def trains(k):
    """触手 14 本（sw_train0〜13）: A は地を這って外へ、B は上へ揺らぐ影の炎、C は弓なりの脚。先は紅。"""
    v = k['v']
    out = []
    for i in range(14):
        p0 = PIV['sw_train%d' % i]
        d = P(p0[0], 0, p0[2] - 1.0)
        d = d / max(np.linalg.norm(d), 1e-6)
        ln = [12, 16, 10, 14, 18, 11, 15, 9, 17, 13, 12, 16, 10, 14][i]
        pts = []
        for j in range(7):
            t = j / 6
            if v == 'A':
                q = p0 + d * (ln * t) + P(0, -8.0 * min(1.0, t * 2.2) + 1.6 * max(0.0, t - 0.8) * 5, 0)
                q[1] = max(q[1], 0.6 + 2.2 * max(0.0, t - 0.8) * 5) if t > 0.3 else q[1]
            elif v == 'B':
                q = p0 + d * (ln * 0.35 * t) + P(0, ln * 0.8 * t, 0) + P(math.sin(t * 4 + i) * 0.8, 0, 0)
                q = q - d * 1.0 * (1 - t)
            else:
                q = p0 + d * ((ln * 0.9 + 9.0) * t) + P(0, 13.0 * math.sin(math.pi * min(1.0, t * 1.1)) - 8.4 * t, 0)
            pts.append(q)
        pts[0] = pts[0] - d * 1.2
        rr = [1.3, 1.25, 1.1, 0.95, 0.75, 0.5, 0.0] if v != 'C' else [1.5, 1.4, 1.2, 1.0, 0.8, 0.5, 0.0]
        out.append(K.tube('tr%d' % i, 'sw_train%d' % i, 'sh', pts, rr, 4, phase=math.pi / 4, tip1=True, twist=0.3))
    return out


def build(v='A'):
    k = dict(v=v)
    return torso(k) + head(k) + crown(k) + robe(k) + arm(-1, k) + arm(1, k) + trains(k)


def tri_count(F):
    return sum(len(f) - 2 for p in F for f in p.F)


NAMES = {'A': 'A 吊られた影（猫背の瘤・前に垂れる頭・地まで届く爪・地を這う触手）',
         'B': 'B 影の帳（細い帳の柱・平たい袖・光輪の棘・上へ揺らぐ触手）',
         'C': 'C 影の蜘蛛（前へ倒れた胴・前に構える鎌・弓なりの脚 14 本・長い鎌の角）'}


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
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/king_shadow_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(0), sys.argv[3], name='king_shadow_' + sys.argv[2])
        print('parts', len(F), 'tris', tri_count(F))
