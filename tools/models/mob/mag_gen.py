# -*- coding: utf-8 -*-
"""乗り物「淵の守宮」mount_abyss_gecko のメッシュの出発点（12/09 作り直し。道具は lordmesh.py）。

  python -I tools/models/mob/mag_gen.py bb <出力.bbmodel>
形は 12/03 の箱のモデルの大きさと骨のまま。鞍の上面は y 21.4（MountLook.seat 1.287）。
平たく広い胴（首でくびれ腰で細る）、横に広い楔の頭と脇に飛び出した大きな目、
横へ張り出して肘から外へ斜めに下りる這う脚、5 本に開いた指の先は丸い吸盤。
太い根元から横へ曲がる尾と、尾の上の薄い鰭。背筋に沿って光る斑が 1 列に並ぶ（淵の青）。前は -Z。
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
GEO = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/mount_abyss_gecko_lowpoly.geo.json'
VIEW_C = (0, 14, -2)
STAGE = 1
SEAT_TOP = 16.4
DY = -5.0  # 12/09 夜: 胴を地面近くへ下ろした（鞍 21.4 → 16.4、MountLook.seat 0.975）

# 胴の輪: z, 半幅, 半高, 中心の高さ
TORSO = [(-15.0, 3.6, 3.2, 17.2), (-12.0, 5.4, 4.0, 16.6), (-8.0, 7.6, 4.8, 15.8), (-3.0, 8.6, 5.0, 15.3),
         (2.0, 8.4, 5.0, 15.2), (7.0, 7.6, 4.6, 15.0), (11.0, 5.8, 4.0, 15.3), (14.0, 4.2, 3.4, 15.8)]
HEAD = [(-13.6, 3.8, 3.4, 17.6), (-17.0, 5.4, 3.8, 18.0), (-20.5, 6.2, 3.6, 18.0), (-24.0, 5.6, 3.0, 17.6),
        (-27.0, 4.2, 2.4, 17.2), (-29.4, 2.6, 1.7, 16.9)]


PIVOT_Y = {'body': 11.0, 'head': 13.0, 'tail': 12.0, 'leg_fl': 9.0, 'leg_fr': 9.0, 'leg_bl': 9.0, 'leg_br': 9.0}


def P(*a):
    return np.array(a, float)


def skeleton(stage=None):
    bones = json.loads(GEO.read_text(encoding='utf-8'))['minecraft:geometry'][0]['bones']
    out = []
    for b in bones:
        pv = [float(x) for x in b.get('pivot', [0, 0, 0])]
        nm = b['name']
        if nm in ('body', 'head', 'tail') or (nm.startswith('leg_') and not nm.endswith('_lo')):
            pv[1] = PIVOT_Y.get(nm, pv[1])
        elif nm.endswith('_lo'):
            pv[1] = 12.0
        out.append({'name': nm, 'parent': b.get('parent'), 'pivot': pv})
    return out


def ell(z, w, h, yc, n=12, belly=0.72, x0=0.0):
    """z の所の楕円の輪。下側は少し平たい（腹）。"""
    ring = []
    for j in range(n):
        a = 2 * math.pi * j / n
        c, s = math.cos(a), math.sin(a)
        y = yc + h * s * (1.0 if s > 0 else belly)
        ring.append(P(x0 + w * c, y, z))
    return ring


def top_at(z):
    zs = [r[0] for r in TORSO]
    return float(np.interp(z, zs, [r[3] + r[2] + DY for r in TORSO]))


def body_parts():
    out = []
    out.append(K.loft('torso', 'body', 'sk', [ell(z, w, h, yc + DY, belly=1.0) for z, w, h, yc in TORSO]))
    # 鞍（濃い革）。上面 = SEAT_TOP
    out.append(K.blob('saddle', 'body', 'le', P(0, SEAT_TOP - 1.0, 1.0), [5.6, 1.0, 4.6], 10, 4))
    out.append(K.tube('pommel', 'body', 'le', [P(0, SEAT_TOP - 0.7, -3.0), P(0, SEAT_TOP + 0.9, -3.4)], [1.3, 0.9], 6))
    out.append(K.tube('cantle', 'body', 'le', [P(-4.2, SEAT_TOP - 0.5, 5.0), P(0, SEAT_TOP + 0.8, 5.5), P(4.2, SEAT_TOP - 0.5, 5.0)], [0.8, 1.0, 0.8], 5))
    out.append(K.blob('saddlecloth', 'body', 'cl', P(0, SEAT_TOP - 1.5, 1.0), [7.4, 1.3, 5.8], 12, 4))
    out.append(K.tube('girth', 'body', 'le', [P(-4.4, 14.8, 1.2), P(-8.3, 11.8, 1.2), P(-7.6, 7.6, 1.2), P(0, 4.9, 1.2), P(7.6, 7.6, 1.2), P(8.3, 11.8, 1.2), P(4.4, 14.8, 1.2)],  # 12/14 付け根: 脇腹から浮かないよう胴の面へ
                      [0.5] * 7, 5, flat=0.5))
    # 背筋の光る斑: 鞍の前と後ろに 1 列（左右へ少しずつずらす）
    for i, (x, z) in enumerate(((-0.8, -11.0), (0.8, -7.6), (-0.6, 7.4), (0.6, 10.4))):
        out.append(K.blob('spot_%d' % i, 'body', 'gl', P(x, top_at(z) - 0.15, z), [1.0, 0.45, 1.1], 6, 3))
    return out


def head_parts():
    out = []
    out.append(K.loft('skull', 'head', 'sk', [ell(z, w, h, yc + DY, belly=0.6) for z, w, h, yc in HEAD], tip1=P(0, 16.8 + DY, -30.6)))
    # 脇に飛び出した大きな目（台座の瞼 + 光る瞳の玉）と、目の上の稜
    for s in (-1, 1):
        sd = 'l' if s < 0 else 'r'
        out.append(K.blob('eyemound_' + sd, 'head', 'sk', P(5.9 * s, 20.1 + DY, -21.0), [1.9, 2.0, 2.4], 8, 5))
        out.append(K.blob('eye_' + sd, 'head', 'ey', P(6.9 * s, 20.3 + DY, -21.2), [1.3, 1.5, 1.8], 8, 5))
        out.append(K.blob('brow_' + sd, 'head', 'sk', P(3.6 * s, 21.4 + DY, -20.6), [1.6, 0.7, 2.4], 6, 3))  # 12/14 Blockbench の手直し（眉を内へ）を写した
        out.append(K.blob('nostril_' + sd, 'head', 'no', P(1.4 * s, 18.4 + DY, -29.4), [0.45, 0.35, 0.4], 5, 3))
    return out


def tail_x(z):
    """尾は根元から外（+x）へゆるく曲がる。"""
    t = max(0.0, (z - 12.0) / 24.0)
    return 5.0 * t * t


def tail_parts():
    out = []
    zs = [9.4, 15.0, 21.0, 27.0, 32.0, 36.4]
    pts = [P(tail_x(z), y, z) for z, y in zip(zs, [10.4, 8.6, 6.4, 4.4, 3.0, 2.4])]
    out.append(K.tube('tail', 'tail', 'sk', pts, [5.0, 4.0, 3.0, 2.0, 1.1, 0.0], 10, flat=0.8, tip1=True))
    # 尾の上の薄い鰭（ぎざぎざの縁）
    fz = [13.0, 17.4, 21.0, 24.6, 29.4]
    fy = [13.4, 13.6, 11.2, 8.8, 5.8]
    fp = [P(tail_x(z), y, z) for z, y in zip(fz, fy)]
    out.append(K.tube('fin', 'tail', 'fn', fp, [1.6, 2.2, 1.8, 1.6, 0.0], 4, flat=0.25, tip1=True))
    return out


def leg_parts():
    out = []
    # 名前, 肩 x, z, 肘 x, z, 手首の外への張り, 前後のずれ, 指の向き（0 = 前、正 = 外）
    for nm, x, z, kx, kz, ox, oz, aim in (('fl', 7.0, -10.0, 13.0, -11.0, 3.2, -3.0, 0.35), ('fr', -7.0, -10.0, -13.0, -11.0, 3.2, -3.0, 0.35),
                                          ('bl', 7.0, 8.0, 13.0, 7.0, 6.0, 3.0, 1.9), ('br', -7.0, 8.0, -13.0, 7.0, 6.0, 3.0, 1.9)):
        up, lo = 'leg_' + nm, 'leg_' + nm + '_lo'
        s = float(np.sign(x))
        hind = nm[0] == 'b'
        r0 = 3.2 if hind else 2.8
        # 上腕・腿: 横へ張り出し、中ほどが膨らむ
        out.append(K.tube('upper_' + nm, up, 'sk', [P(x * 0.6, 9.0, z), P((x + kx) / 2 + 0.4 * s, 11.6, (z + kz) / 2), P(kx - 0.55 * s, 12.39, kz + 0.11)],  # 12/14 付け根: 肘の玉をやめ、腕の端は少し手前で前腕の頭の中に収める
                          [r0 + 0.3, r0 + 0.4, 2.6], 8))
        # 前腕・脛: 肘から外へ斜めに下りる
        wx, wz = kx + ox * s, kz + oz
        mid = P(kx + (wx - kx) * 0.62 + 0.4 * s, 6.6, (kz + wz) / 2)
        out.append(K.tube('fore_' + nm, lo, 'sk', [P(kx - (1.19 if hind else 0.89) * s, 13.55 if hind else 13.73, kz + (-0.43 if hind else 0.48)), mid, P(wx, 2.0, wz)], [2.6, 2.1, 1.5], 8))  # 12/14 付け根: 前腕の頭を肘より上へ伸ばして腕の端を包む（肘の玉の代わり）
        # 前腕の膨らみ（肘の下で太く、手首へ細る。棒に見えないように）
        out.append(K.blob('fore_belly_' + nm, lo, 'sk', P((kx + mid[0]) / 2 + (-0.5 if hind else 0.5) * s, 9.9, (kz + mid[2]) / 2), [2.4, 2.0, 2.4], 8, 4))
        out.append(K.blob('palm_' + nm, lo, 'sk', P(wx, 1.0, wz), [2.6, 0.9, 2.6], 8, 4))
        # 5 本の指が扇に開き、先は丸い吸盤（淡い）
        for j in range(5):
            a = (aim + (-1.0 + 0.5 * j)) * s
            dv = P(math.sin(a) * 3.8, 0, -math.cos(a) * 3.8)
            if hind:
                dv = P(math.sin(a) * 4.0, 0, -math.cos(a) * 4.0)
            b0 = P(wx, 0.7, wz)
            out.append(K.tube('toe_%s%d' % (nm, j), lo, 'sk', [b0 + dv * 0.35, b0 + dv], [0.75, 0.6], 5))
            out.append(K.blob('pad_%s%d' % (nm, j), lo, 'be', b0 + dv * 1.1, [1.15, 0.5, 1.15], 6, 3))
    return out


HAND = ROOT / 'tools/sources/mount_abyss_gecko_mesh/hand_1215.json'   # Blockbench で動かした頂点の位置（正本 mag_hand7 と同じ）


def build(v=None, stage=None):
    F = body_parts() + head_parts() + tail_parts() + leg_parts()
    # 12/15: Blockbench の手直しを表から入れ、設計と正本の差を 0 にする（設計から作り直しても手直しが残る）。
    # 形を変えて頂点の数が変わった部品は表と合わないので止まる（その部品の行を表から消して、手直しをやり直す）
    if HAND.exists():
        tab = json.loads(HAND.read_text(encoding='utf-8'))
        for p in F:
            t = tab.get(p.name)
            if t:
                assert t['n'] == len(p.V) and abs(t['s'] - float(np.abs(p.V).sum())) < 0.02, 'hand_1215.json: %s の頂点の数が違う' % p.name
                for i, x, y, z in t['v']:
                    p.V[int(i)] = (x, y, z)
    return F


def tri_count(F):
    return sum(len(p.tris()) for p in F)


if __name__ == '__main__':
    if sys.argv[1] == 'bb':
        F = build()
        K.to_bb(F, skeleton(), sys.argv[2], name='mount_abyss_gecko')
        print('parts', len(F), 'tris', tri_count(F))
