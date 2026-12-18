# -*- coding: utf-8 -*-
"""乗り物「空の鱏」mount_sky_ray のメッシュの出発点（12/09 作り直し。道具は lordmesh.py）。

  python -I tools/models/mob/msr_gen.py bb <出力.bbmodel>
形は 12/03 の箱のモデルの大きさと骨のまま。鞍の上面は y 25.4（MountLook.seat 1.537）。
胴から翼の先まで 1 つの平面形（前縁は後ろへ流れ、後縁は浅く反る）を翼型の断面でつなぐ。
胴は厚く（背は盛り上がり腹は平ら）、翼は先へ行くほど薄く尖る。骨ごとに切り、子は親より少し細くして中に沈める。
前に内へ巻く 2 本の頭鰭、頭の脇の目、細い鞭の尾と小さな背鰭と棘。
翼の背を 1 本ずつ光る線が走る（空の水色）。前は -Z。
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
GEO = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/mount_sky_ray_lowpoly.geo.json'
VIEW_C = (0, 22, 2)
STAGE = 1
SEAT_TOP = 25.4

# 平面形（|x| ごと）: 前縁 z・後縁 z・厚み・断面の中心の高さ
PX = [0.0, 4.0, 8.0, 12.0, 16.0, 20.0, 24.0, 28.0, 33.0, 38.0, 43.0, 47.5, 51.0]
PLE = [-15.0, -14.0, -10.6, -7.0, -4.2, -1.8, 0.8, 3.4, 6.6, 9.8, 13.0, 16.0, 19.0]
PTE = [10.5, 9.6, 8.4, 7.4, 6.8, 6.8, 7.3, 8.2, 9.8, 11.6, 13.6, 16.2, 19.0]
PTH = [5.6, 5.4, 4.8, 4.2, 3.6, 3.0, 2.6, 2.2, 1.9, 1.6, 1.3, 1.0, 0.0]
PY = [21.2, 21.2, 21.5, 22.0, 22.6, 23.2, 23.9, 24.6, 25.2, 25.6, 25.6, 25.2, 24.4]
# 翼の芯の線（絵の光る線もこれに沿う）: 弦の 0.36 の所
WX = PX[3:12]
WZ = [PLE[i] + 0.36 * (PTE[i] - PLE[i]) for i in range(3, 12)]
# 断面の弦の位置（前縁 0 → 後縁 1）
TU = [0.06, 0.2, 0.42, 0.7]


def P(*a):
    return np.array(a, float)


def skeleton(stage=None):
    bones = json.loads(GEO.read_text(encoding='utf-8'))['minecraft:geometry'][0]['bones']
    return [{'name': b['name'], 'parent': b.get('parent'), 'pivot': [float(x) for x in b.get('pivot', [0, 0, 0])]} for b in bones]


def plan(ax):
    return (np.interp(ax, PX, PLE), np.interp(ax, PX, PTE), np.interp(ax, PX, PTH), np.interp(ax, PX, PY))


def _prof(t):
    return 2.6 * np.sqrt(t) * (1 - t)


# 腹の深さ（|x| ごと、厚みに掛ける）: 胴の真ん中は下へ深く膨らみ、翼の付け根の肉もまだ厚い
BX = [0.0, 8.0, 12.0, 16.0, 20.0, 26.0, 34.0, 51.0]
BY = [1.3, 1.25, 1.0, 0.75, 0.6, 0.48, 0.4, 0.38]
# 背の高さ（厚みに掛ける）: 鞍の脇から翼の付け根に肩の肉の盛り上がり
UX = [0.0, 7.0, 10.0, 13.0, 17.0, 24.0, 51.0]
UY = [0.62, 0.62, 0.78, 0.84, 0.76, 0.64, 0.62]


def section(x, scale=1.0, belly=None):
    """x の所の翼型の輪（10 点）。scale は弦の中心と厚みを縮める（子を親の中に沈める）。
    belly は腹の膨らみ（胴の円盤は下からも丸く見えるよう大きくする）。"""
    le, te, th, y = plan(abs(x))
    zc = (le + te) / 2
    half = (te - le) / 2 * scale
    le, te, th = zc - half, zc + half, th * scale
    if belly is None:
        belly = np.interp(abs(x), BX, BY)
    upf = np.interp(abs(x), UX, UY)
    ring = [P(x, y, le)]
    for t in TU:
        ring.append(P(x, y + th * upf * _prof(t), le + (te - le) * t))
    ring.append(P(x, y, te))
    for t in reversed(TU):
        # 腹の膨らみは弦の真ん中寄りへ（前縁の下は丸く、後ろは薄く絞る）
        ring.append(P(x, y - th * belly * _prof(min(t * 0.8 + 0.08, 0.9)), le + (te - le) * t))
    return ring


def span(name, bone, xs, scale, tip=False):
    out = []
    for s, sd in ((1, 'l'), (-1, 'r')):
        sc = scale if isinstance(scale, list) else [scale] * len(xs)
        rings = [section(s * x, k) for x, k in zip(xs, sc)]
        t1 = None
        if tip:
            le, te, th, y = plan(PX[-1])
            t1 = P(s * PX[-1], y, le)
        out.append(K.loft(name + '_' + sd, bone.replace('#', sd), 'sk', rings, tip1=t1))
    return out


def body_parts():
    out = []
    xs = [-14.5, -13.0, -11.0, -8.0, -5.0, -2.5, 0.0, 2.5, 5.0, 8.0, 11.0, 13.0, 14.5]
    SC = {14.5: 0.9, 13.0: 1.0}   # 12/14 付け根 2: |x| 13 で翼と同じ輪にそろえ、その外は翼の中へ潜る（浅い交わりのぎざぎざの線を消す）
    # 12/14 付け根: 端の輪（|x| 14）は翼より細く、翼の中へ隠す（胴の端の縁が段に見えないように）
    out.append(K.loft('disc', 'body', 'sk', [section(x, SC.get(abs(x), 1.06)) for x in xs]))
    # 頭鰭: 前へ伸びて内へ巻く 2 本の平たい角
    for s in (-1, 1):
        sd = 'l' if s < 0 else 'r'
        pts = [P(5.2 * s, 21.2, -12.6), P(6.4 * s, 21.0, -17.4), P(6.2 * s, 20.0, -21.2), P(4.9 * s, 19.5, -23.6), P(3.3 * s, 19.1, -24.2)]  # 12/14 Blockbench: 先を少し下へ、鋏に見えないよう外へ開く
        out.append(K.tube('horn_' + sd, 'body', 'sk', pts, [1.9, 1.8, 1.5, 1.0, 0.0], 6, flat=0.42, tip1=True))
        out.append(K.blob('eye_' + sd, 'body', 'ey', P(6.6 * s, 22.4, -11.6), [0.9, 1.0, 1.1], 6, 4))
        out.append(K.blob('brow_' + sd, 'body', 'sk', P(5.8 * s, 23.0, -10.8), [1.5, 0.8, 2.0], 6, 3))
    # 頭の下の口: 頭鰭のあいだに横長の口の唇（下へ張り出し、正面から口が読める）
    mo = K.blob('mouth', 'body', 'mo', P(0, 20.0, -14.4), [4.4, 0.9, 1.3], 10, 4)
    mo.V[np.abs(mo.V[:, 0]) > 3.0] += (0, 0.5, 0.7)   # 12/14 Blockbench: 口の端を上と後ろへ（笑う口）
    out.append(mo)
    # 腹の後ろの腹びれ 2 枚（尾の付け根の下に下がる小さな三角）
    for s in (-1, 1):
        sd = 'l' if s < 0 else 'r'
        out.append(K.tube('pelvic_' + sd, 'body', 'sk', [P(2.6 * s, 19.4, 6.0), P(4.4 * s, 18.6, 10.4), P(5.2 * s, 18.4, 13.0)], [1.6, 1.0, 0.0], 5, flat=0.35, tip1=True))
    # 背の稜（鞍の前から尾の付け根へ、低い畝）
    out.append(K.tube('ridge', 'body', 'sk', [P(0, 23.6, -8.0), P(0, 24.6, 4.0), P(0, 23.4, 10.0)], [1.2, 1.6, 0.9], 6, flat=0.6))
    # 鞍（濃い革）。上面 = SEAT_TOP
    out.append(K.blob('saddle', 'body', 'le', P(0, SEAT_TOP - 1.0, -1.0), [5.6, 1.0, 4.6], 10, 4))
    out.append(K.tube('pommel', 'body', 'le', [P(0, SEAT_TOP - 0.7, -5.0), P(0, SEAT_TOP + 0.9, -5.4)], [1.3, 0.9], 6))
    out.append(K.tube('cantle', 'body', 'le', [P(-4.2, SEAT_TOP - 0.5, 3.0), P(0, SEAT_TOP + 0.8, 3.5), P(4.2, SEAT_TOP - 0.5, 3.0)], [0.8, 1.0, 0.8], 5))
    out.append(K.blob('saddlecloth', 'body', 'cl', P(0, 23.9, -1.0), [7.6, 1.3, 6.0], 12, 4))
    # 鞍を留める帯（胴の上を左右へ渡し、翼の付け根で沈む）
    for s, sd in ((-1, 'l'), (1, 'r')):
        out.append(K.tube('strap_' + sd, 'body', 'le', [P(5.0 * s, 24.2, -0.8), P(9.0 * s, 23.4, -0.6), P(12.0 * s, 22.6, -0.4)], [0.55, 0.5, 0.45], 5, flat=0.5))
    return out


def wing_parts():
    out = []
    out += span('wing', 'wing_#', [11.0, 13.0, 15.0, 18.0, 21.0, 24.0, 27.0, 29.0], [0.94] + [1.0] * 6 + [0.94])  # 12/14 付け根: 端は翼の先より細く
    tips = span('wingtip', 'wing_#2', [27.0, 30.0, 33.0, 36.0, 39.5, 43.0, 47.5], 0.96, tip=True)
    # 12/14 Blockbench: 翼の先を垂らす（最後の輪 -0.5、尖り -1.2 と後ろへ 0.6）
    for t in tips:
        ax = np.abs(t.V[:, 0])
        t.V[ax > 47.0, 1] -= 0.5
        t.V[ax > 50.0] += (0, -0.7, 0.6)
    out += tips
    return out


def tail_parts():
    out = []
    pts = [P(0, 21.2, 8.0), P(0, 21.0, 16.0), P(0, 20.8, 26.0), P(0, 20.6, 36.0), P(0, 20.4, 46.0)]
    out.append(K.tube('tail', 'tail', 'sk', [pts[0], pts[1]], [2.8, 1.8], 8, flat=0.7))
    out.append(K.tube('whip', 'tail', 'sk', [pts[1] - P(0, 0, 0.6)] + pts[2:], [1.8, 1.1, 0.6, 0.0], 6, tip1=True))
    # 尾の付け根の小さな背鰭と、棘
    out.append(K.tube('dorsal', 'tail', 'fn', [P(0, 22.6, 11.4), P(0, 25.0, 14.6), P(0, 22.4, 17.6)], [1.6, 1.0, 0.0], 4, flat=0.3, tip1=True))
    out.append(K.tube('barb', 'tail', 'bk', [P(0, 21.6, 25.0), P(0, 23.4, 30.0)], [0.55, 0.0], 4, tip1=True))
    return out


def build(v=None, stage=None):
    return body_parts() + wing_parts() + tail_parts()


def tri_count(F):
    return sum(len(p.tris()) for p in F)


if __name__ == '__main__':
    if sys.argv[1] == 'bb':
        F = build()
        K.to_bb(F, skeleton(), sys.argv[2], name='mount_sky_ray')
        print('parts', len(F), 'tris', tri_count(F))
