# -*- coding: utf-8 -*-
"""鼓動もどき heartbeat_mimic のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/hbmm_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/hbmm_gen.py bb <案> <出力.bbmodel>
モチーフ（heartbeat_mimic_final.py）: 深淵だけの敵（膜の袋）。溜まりの間の鼓動の音をまねる肉の塊で、動かず、近づくと口を開いて噛む。前は -Z。
地に根を張った偽の心臓: 灰紫の膜の袋（暗い血管の筋）の上の左右に赤黒い心房のこぶ（bulge_a は -X・bulge_b は +X）・上の後ろに太い血管の切り株（bulge_c）・
前に 4 枚の花弁が前へすぼまる弁の口（縁は骨の白の歯。petal_t/b/l/r、petal_l は +X）・4 本の血管の根が節で折れて地へ刺さる。
光る所は口の奥の偽の心臓（core。淡い薔薇色）だけ。三段の姿は絵だけ（_s1・_s2、meshstage）。
材質: mb 灰紫の膜 / fl 赤黒い肉 / rt 暗い紫の根 / bn 骨の白の歯 / cr 偽の心臓（光る）/ dk 血管の切り口。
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
SKEL = json.loads((ROOT / 'tools/sources/heartbeat_mimic_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 5.5, -1)
PICK_V = 'D'
STAGE = 0


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def body(k):
    v = k['v']
    out = []
    out.append(K.blob('sac', 'body', 'mb', P(0, 6.0, 0.2), [4.2, 3.7, 4.3], 10, 5))
    big = 1.2 if v == 'B' else 1.0
    out.append(K.blob('atrium_a', 'bulge_a', 'fl', P(-3.1, 7.6, 0.3), [2.5 * big, 2.3 * big, 2.4 * big], 8, 4))
    out.append(K.blob('atrium_b', 'bulge_b', 'fl', P(3.1, 7.6, 0.3), [2.5 * big, 2.3 * big, 2.4 * big], 8, 4))
    out.append(K.tube('stump', 'bulge_c', 'fl', [P(0, 8.6, 1.0), P(0, 10.6, 1.2), P(0, 12.2, 1.6)], [1.7, 1.6, 1.5], 8))
    out.append(K.blob('stumpcut', 'bulge_c', 'dk', P(0, 12.25, 1.6), [1.15, 0.25, 1.15], 7, 2))
    out.append(K.tube('branch', 'bulge_c', 'fl', [P(-0.6, 10.6, 1.2), P(-2.4, 11.6, 1.6), P(-3.4, 12.6, 1.8)], [0.75, 0.6, 0.5], 6))
    out.append(K.blob('branchcut', 'bulge_c', 'dk', P(-3.45, 12.65, 1.8), [0.35, 0.2, 0.35], 5, 2))
    if v == 'B':  # 膜の上を這う太い血管
        for i, (a, b, c) in enumerate((((-1.8, 9.0, -2.6), (-3.6, 5.6, -3.4), (-3.2, 2.8, -2.4)), ((1.6, 9.2, -2.4), (3.8, 6.4, -3.0), (4.0, 3.0, -1.6)), ((0.6, 9.4, 3.4), (2.6, 6.0, 4.2), (1.4, 3.0, 3.6)))):
            out.append(K.tube('vein%d' % i, 'body', 'fl', [P(*a), P(*b), P(*c)], [0.55, 0.5, 0.4], 5))
    if v == 'C':
        for i, (x, z) in enumerate(((-2.6, 2.6), (2.6, 2.8), (0, 3.6))):
            out.append(K.tube('spur%d' % i, 'body', 'fl', [P(x, 7.6, z), P(x * 1.3, 10.4, z * 1.4)], [0.7, 0.0], 5, tip1=True))
    # 弁の口のまわりの肉の縁と、奥の偽の心臓
    out.append(K.blob('rim', 'body', 'fl', P(0, 5.2, -3.9), [3.1, 3.1, 1.0], 9, 3))
    out.append(K.blob('core', 'core', 'cr', P(0, 5.2, -4.9), [1.4, 1.4, 1.0], 7, 4))
    return out

SAC_C, SAC_R, SAC_ROT = P(0, 6.0, 0.4), [4.0, 3.9, 4.6], (-12, 0, 0)


def _on_sac(u, lift=0.12):
    """unit direction u (body space) -> point on the sac surface, pushed out by lift"""
    R = K.rot_m(*SAC_ROT)
    ul = R.T @ (np.array(u, float) / np.linalg.norm(u))
    s = 1.0 / math.sqrt(sum((ul[i] / SAC_R[i]) ** 2 for i in range(3)))
    return SAC_C + R @ (ul * (s + lift))


def body_d(k):
    """D: anatomical heart lying with its apex (the valve mouth) forward: auricle flaps, aorta arch with branch stumps,
    a blue pulmonary trunk, vessels hugging the surface"""
    out = []
    out.append(K.blob('sac', 'body', 'mb', SAC_C, SAC_R, 10, 6, rot=K.rot_m(*SAC_ROT)))
    out.append(K.blob('atrium_a', 'bulge_a', 'fl', P(-3.3, 8.0, 1.6), [2.3, 1.5, 1.7], 8, 4, rot=K.rot_m(0, 20, 28)))
    out.append(K.blob('atrium_b', 'bulge_b', 'fl', P(3.3, 8.0, 1.6), [2.3, 1.5, 1.7], 8, 4, rot=K.rot_m(0, -20, -28)))
    arch = [P(0.3, 8.6, 1.2), P(0.5, 11.8, 1.0), P(-0.4, 13.6, 2.0), P(-1.9, 13.4, 3.4), P(-2.7, 11.8, 4.2)]
    out.append(K.tube('stump', 'bulge_c', 'fl', arch, [1.7, 1.6, 1.5, 1.4, 1.35], 8))
    out.append(K.blob('stumpcut', 'bulge_c', 'dk', P(-2.75, 11.55, 4.3), [1.05, 0.3, 1.05], 7, 2, rot=K.rot_m(-20, 0, -30)))
    for i, (b, t) in enumerate(((P(0.2, 13.0, 1.3), P(0.4, 14.9, 0.9)), (P(-0.7, 13.8, 2.3), P(-0.8, 15.5, 2.3)), (P(-1.6, 13.7, 3.1), P(-2.0, 15.1, 3.5)))):
        out.append(K.tube('branch%d' % i, 'bulge_c', 'fl', [b, t], [0.6, 0.5], 6))
        out.append(K.blob('branchcut%d' % i, 'bulge_c', 'dk', t + P(0, 0.05, 0), [0.4, 0.15, 0.4], 5, 2))
    out.append(K.tube('trunk', 'bulge_c', 'pv', [P(1.6, 8.4, 0.2), P(2.2, 10.6, 0.0), P(2.9, 11.8, 0.4)], [1.3, 1.15, 1.05], 7))
    out.append(K.blob('trunkcut', 'bulge_c', 'dk', P(2.95, 11.9, 0.42), [0.75, 0.2, 0.75], 6, 2, rot=K.rot_m(0, 0, -25)))
    # vessels hugging the surface: (material, list of directions)
    for i, (m, dirs, r0) in enumerate((('fl', [(-0.3, 0.75, -0.3), (-0.55, 0.35, -0.75), (-0.45, -0.2, -0.85), (-0.2, -0.55, -0.8)], 0.5),
                                       ('pv', [(0.35, 0.7, -0.35), (0.75, 0.25, -0.6), (0.8, -0.25, -0.45), (0.6, -0.6, -0.4)], 0.45),
                                       ('pv', [(-0.2, 0.75, 0.6), (-0.7, 0.3, 0.65), (-0.8, -0.3, 0.5)], 0.42),
                                       ('fl', [(0.3, 0.7, 0.6), (0.7, 0.2, 0.7), (0.65, -0.4, 0.6)], 0.4))):
        pts = [_on_sac(u, 0.05) for u in dirs]
        out.append(K.tube('vein%d' % i, 'body', m, pts, [r0] + [r0 * 0.85] * (len(pts) - 2) + [0.0], 5, tip1=True))
    out.append(K.blob('rim', 'body', 'fl', P(0, 5.2, -3.9), [3.0, 3.0, 1.1], 9, 3))
    out.append(K.blob('core', 'core', 'cr', P(0, 5.2, -4.9), [1.4, 1.4, 1.0], 7, 4))
    return out


def petals(k):
    out = []
    c = P(0, 5.2, -4.0)
    tip = P(0, 5.2, -7.2)
    for bone, d in (('petal_t', P(0, 1, 0)), ('petal_b', P(0, -1, 0)), ('petal_l', P(1, 0, 0)), ('petal_r', P(-1, 0, 0))):
        side = np.array([d[1], -d[0], 0.0])  # 花弁の幅の向き
        base = c + d * 2.4 + P(0, 0, 0.6)
        mid = c + d * 1.6 + P(0, 0, -1.8)
        end = tip + d * 0.35
        up = tuple(np.abs(side))
        out.append(K.tube(bone + '_leaf', bone, 'fl', [base, mid, end], [1.9, 1.5, 0.0], 6, flat=0.32, up=up, tip1=True))
        for j, t in enumerate((-0.7, 0.0, 0.7)):  # 縁の歯（内側へ向く）
            b = mid + side * t * 1.2 + P(0, 0, -0.6)
            out.append(K.tube(bone + '_tooth%d' % j, bone, 'bn', [b, b - d * 0.9 + P(0, 0, -0.3)], [0.3, 0.0], 3, tip1=True))
    return out


def roots(k):
    v = k['v']
    out = []
    for bone in ('root_fl', 'root_fr', 'root_bl', 'root_br'):
        a = PIV[bone]
        sx = 1 if a[0] > 0 else -1
        sz = -1 if a[2] < 0 else 1
        kn = P(sx * 5.2, 2.4, sz * 3.4)
        ft = P(sx * 7.8, -0.4, sz * 5.6)
        out.append(K.tube(bone, bone, 'rt', [a + P(-sx * 1.4, 0.6, -sz * 0.4), a, kn, P(sx * 6.8, 1.2, sz * 4.8), ft], [1.2, 1.1, 0.8, 0.55, 0.0], 6, tip1=True))
        out.append(K.blob(bone + '_knot', bone, 'rt', kn, [0.85, 0.8, 0.85], 6, 3))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return (body_d(k) if v == 'D' else body(k)) + petals(k) + roots(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 根を張った偽の心臓（ラフ）', 'B': 'B 大きな心房と這う血管', 'C': 'C 上へ突き出る肉の棘', 'D': 'D 先が弁の口の横たわる心臓・耳の心房・大動脈の弓・青い肺の幹'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', -35, 20)]
    W, H = 300, 240
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('BD'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 12.0, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/heartbeat_mimic_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='heartbeat_mimic')
        print('parts', len(F), 'tris', tri_count(F))
