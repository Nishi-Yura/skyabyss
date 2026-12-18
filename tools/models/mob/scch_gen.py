# -*- coding: utf-8 -*-
"""煤の子 soot_child のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/scch_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/scch_gen.py bb <案> <出力.bbmodel> [形 0|1|2]
モチーフ（soot_child_final.py）: 淵の灰の層の群れの小さな敵。2〜4 匹で囲み、跳ねて噛む。前は -Z（root の回転なし）。骨は今の geo のまま。
丸い煤の団子の体に、蓋のように載る大きな頭（顎は体の骨 jaw。噛むと下へ開く）・骨の白の大きな歯・頭の上で燻る燠の塊（光る）と、
そこから後ろへ立ちのぼる煙の尾（骨 wisp・wisp_2）・短い腕と足に白い爪・体の脇と背に煤の毛羽の棘。
形: 0 = soot_child / 1 = _s1（歪み: 暗く、光る割れ目）/ 2 = _s2（崩れ: 頭の蓋の縁の欠片・燠の欠片・背の棘が離れて浮く）。
関節: 頭の根の玉は体の中、顎の根は体の前の下、腕の根は体の脇の中、足の根は体の下（脚は root の子）。
材質: st 煤の黒茶 / ab 灰白の腹 / bn 骨の白 / mo 口の中の暗い赤 / em 燠（光る）/ sm 煙の灰。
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
SKEL = json.loads((ROOT / 'tools/sources/soot_child_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 3.2, 0)
PICK_V = 'B'
STAGE = 0
UX = np.array((1.0, 0.0, 0.0))
UY = np.array((0.0, 1.0, 0.0))
UZ = np.array((0.0, 0.0, 1.0))


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def body(k):
    v, st = k['v'], k['st']
    out = [K.blob('ball', 'body', 'st', P(0, 2.1, 0.1), [1.75, 1.55, 1.7], 9, 5)]
    out.append(K.blob('belly', 'body', 'ab', P(0, 1.8, -1.0), [1.2, 1.0, 0.8], 7, 3))
    # 体の脇と背の毛羽の棘
    L = 1.0 if v == 'A' else 1.3
    spikes = [(1, P(1.5, 2.4, 0.4), P(1.0, 0.3, 0.2)), (-1, P(-1.5, 2.4, 0.4), P(-1.0, 0.3, 0.2)),
              (1, P(1.3, 1.6, 0.9), P(0.9, -0.3, 0.5)), (-1, P(-1.3, 1.6, 0.9), P(-0.9, -0.3, 0.5)),
              (0, P(0.0, 2.6, 1.5), P(0.0, 0.2, 1.0))]
    if v == 'C':
        spikes += [(1, P(0.7, 3.0, 1.3), P(0.4, 0.5, 0.8)), (-1, P(-0.7, 3.0, 1.3), P(-0.4, 0.5, 0.8))]
    for j, (s, b, dr) in enumerate(spikes):
        dr = dr / np.linalg.norm(dr)
        off = P(0.3, 0.5, 0.6) if (st >= 2 and j == 4) else P(0, 0, 0)
        b0 = b - dr * 0.5 + off * (1 if off.any() else 0)
        out.append(K.tube('fluff%d' % j, 'body', 'st', [b0, b0 + dr * (0.9 * L + 0.5), b0 + dr * (1.6 * L + 0.5)], [0.42, 0.3, 0.0], 5, tip1=True))
    return out


def head(k):
    v, st = k['v'], k['st']
    pv = PIV['head']
    W = 1.0 if v == 'A' else 1.12
    out = [K.blob('hk', 'head', 'st', pv + P(0, -0.3, 0.2), [1.0, 0.8, 1.0], 6, 3)]
    out.append(K.blob('lid', 'head', 'st', P(0, 3.9, -0.2), [2.3 * W, 1.25, 2.2 * W], 10, 5,
                      fn=lambda p, d: P(p[0], max(p[1], 3.5) if p[2] < 0.6 else p[1], p[2])))
    out.append(K.tube('rim', 'head', 'st', [P(-2.1 * W, 3.3, -0.6), P(0, 3.15, -2.0 * W), P(2.1 * W, 3.3, -0.6)], [0.4, 0.45, 0.4], 5))
    # 上の歯（蓋の縁から下へ）
    for j, x in enumerate((-1.3, -0.45, 0.45, 1.3)):
        z = -1.85 * W + 0.12 * abs(x)
        out.append(K.tube('tooth_u%d' % j, 'head', 'bn', [P(x * W, 3.35, z + 0.1), P(x * W, 2.55, z - 0.05)], [0.3, 0.0], 4, tip1=True))
    # 目（灰白の点は絵。ここは目の窪みの盛り上がり）
    for s in (1, -1):
        out.append(K.blob('brow_' + ('l' if s > 0 else 'r'), 'head', 'st', P(s * 0.95 * W, 4.3, -1.75 * W), [0.55, 0.3, 0.3], 6, 3))
    # 頭の上の燠の塊
    E = 1.0 if v == 'A' else 1.25
    em = P(0, 5.45, 0.3)
    out.append(K.blob('ember', 'head', 'em', em, [0.75 * E, 0.6 * E, 0.7 * E], 6, 3, rot=K.rot_m(rx=15, rz=20)))
    out.append(K.blob('ember2', 'head', 'em', em + P(0.55, -0.2, -0.3), [0.45 * E, 0.4 * E, 0.45 * E], 5, 2, rot=K.rot_m(ry=30, rz=-25)))
    if st >= 2:  # 崩れ: 燠の欠片と蓋の縁の欠片が浮く
        out.append(K.blob('ember_chip', 'head', 'em', em + P(-0.9, 1.0, -0.4), [0.3, 0.3, 0.3], 5, 2, rot=K.rot_m(rx=40, ry=20)))
        out.append(K.blob('lid_chip', 'head', 'st', P(1.9 * W, 4.9, -0.9), [0.55, 0.3, 0.45], 5, 2, rot=K.rot_m(rz=35, rx=15)))
    return out


def wisp(k):
    v = k['v']
    L = 1.0 if v == 'A' else 1.2
    a = PIV['wisp']
    b = PIV['wisp_2']
    out = [K.tube('smoke1', 'wisp', 'sm', [a + P(0, -0.4, -0.3), a + P(0.3, 0.6, 0.6), b + P(0, 0.35, 0.25)], [0.55, 0.6, 0.55], 6, flat=0.45, up=UX)]
    out.append(K.tube('smoke2', 'wisp_2', 'sm', [b + P(0, -0.9, -0.55), b + P(-0.4, 1.0 * L, 0.7 * L), b + P(0.3, 2.0 * L, 1.0 * L), b + P(0.7, 2.6 * L, 0.6 * L)],
                      [0.5, 0.48, 0.35, 0.0], 6, flat=0.45, up=UX, tip1=True))
    return out


def jaw(k):
    pv = PIV['jaw']
    W = 1.0 if k['v'] == 'A' else 1.12
    out = [K.blob('jaw', 'jaw', 'st', pv + P(0, -0.2, 0.25), [1.55 * W, 0.55, 0.75], 8, 3)]
    out.append(K.blob('mouth', 'jaw', 'mo', pv + P(0, 0.15, 0.45), [1.25 * W, 0.25, 0.5], 7, 3))
    for j, x in enumerate((-0.9, 0.0, 0.9)):
        out.append(K.tube('tooth_d%d' % j, 'jaw', 'bn', [pv + P(x * W, 0.0, -0.15), pv + P(x * W, 0.7, -0.2)], [0.25, 0.0], 4, tip1=True))
    return out


def arm(k, bone):
    pv = PIV[bone]
    s = 1 if pv[0] > 0 else -1
    hd = pv + P(s * 0.9, -1.0, -0.5)
    out = [K.blob('ak_' + bone[-1], bone, 'st', pv + P(-s * 0.2, 0, 0), [0.55, 0.55, 0.55], 6, 3)]
    out.append(K.tube('arm_' + bone[-1], bone, 'st', [pv, hd], [0.42, 0.38], 6))
    for j, dz in enumerate((-0.25, 0.25)):
        out.append(K.tube('claw%d_%s' % (j, bone[-1]), bone, 'bn', [hd + P(0, 0, dz), hd + P(s * 0.2, -0.6, dz - 0.3)], [0.16, 0.0], 4, tip1=True))
    return out


def leg(k, bone):
    pv = PIV[bone]
    s = 1 if pv[0] > 0 else -1
    ft = pv + P(s * 0.15, -0.8, -0.2)
    out = [K.blob('lk_' + bone[-1], bone, 'st', pv + P(0, 0.2, 0), [0.6, 0.55, 0.6], 6, 3)]
    out.append(K.tube('shin_' + bone[-1], bone, 'st', [pv + P(0, 0.1, 0), ft + P(0, 0.1, 0.1)], [0.45, 0.4], 6))
    out.append(K.blob('foot_' + bone[-1], bone, 'st', ft, [0.6, 0.3, 0.75], 6, 3))
    for j, dx in enumerate((-0.25, 0.25)):
        out.append(K.tube('toe%d_%s' % (j, bone[-1]), bone, 'bn', [ft + P(dx, -0.05, -0.5), ft + P(dx, -0.15, -1.0)], [0.15, 0.0], 4, tip1=True))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=STAGE if st is None else st)
    return body(k) + head(k) + wisp(k) + jaw(k) + arm(k, 'arm_l') + arm(k, 'arm_r') + leg(k, 'leg_l') + leg(k, 'leg_r')


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 煤の子（ラフ）', 'B': 'B 頭の蓋・燠・棘・煙を大きく', 'C': 'C B に背の棘を 2 本足す'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', -35, 15)]
    W, H = 300, 260
    sheet = Image.new('RGBA', (W * 4, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('ABC'):
        F = build(v, 0)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形（右端は形 2）' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 28.0, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
        sheet.paste(K.render(build(v, 2), -35, 15, (W, H), 28.0, VIEW_C, flat=(200, 190, 180)), (3 * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/soot_child_mesh_sil_1204.png'))
    elif cmd == 'bb':
        st = int(sys.argv[4]) if len(sys.argv) > 4 else 0
        F = build(sys.argv[2], st)
        K.to_bb(F, skeleton(), sys.argv[3], name='soot_child' + ('_s%d' % st if st else ''))
        print('parts', len(F), 'tris', tri_count(F))
