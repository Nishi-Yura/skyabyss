# -*- coding: utf-8 -*-
"""磯走り reef_scuttler のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/rscu_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/rscu_gen.py bb <案> <出力.bbmodel>
モチーフ（reef_scuttler_final.py）: 潮の地上の敵。瓦の殻を背負った小さな蟹で、群れで速く走る。跳びながらの会心で裏返る。描画は 0.45 倍。
前は +Z、左（leg_l・claw_l）は +X。低く平たい赤い甲（前に口の板と目の柄 2 本）・背に瓦屋根の殻（2 枚の瓦の板・棟・前の端の鬼瓦）・
左右 3 本ずつの細い脚（上へ折れて下へ）・右のはさみが大きく左が小さい。
関節: 脚とはさみの根は支点を中心にした玉を甲に埋める。
材質: rd 珊瑚の赤（甲・脚・はさみ）/ cr 生成り（はさみと脚の先）/ tl 暗い灰青の瓦 / ms 青緑の苔 / pk 桃の珊瑚 / ey 黒い目。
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
SKEL = json.loads((ROOT / 'tools/sources/reef_scuttler_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 5, 1)
PICK_V = 'B'
STAGE = 0
UX = (1, 0, 0)


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}
CARA = (P(0, 3.8, 0.8), [5.8, 2.2, 4.6])


def roof_plate(name, s, ridge_y, eave, z0, z1, mat='tl', th=0.45):
    """瓦の板: 棟 (0, ridge_y) から軒 (s*eave[0], eave[1]) へ傾いた板（z0〜z1）。"""
    r0 = P(0, ridge_y, 0)
    e = P(s * eave[0], eave[1], 0)
    u = (e - r0) / np.linalg.norm(e - r0)
    mid = (r0 + e) / 2
    half = np.linalg.norm(e - r0) / 2 + 0.3
    r = half / math.cos(math.pi / 4)
    return K.tube(name, 'body', mat, [mid + P(0, 0, z0), mid + P(0, 0, z1)], [r, r], 4, flat=th / half, phase=math.pi / 4, up=tuple(u))


def body(k):
    v = k['v']
    out = []
    c, rr = CARA
    out.append(K.blob('carapace', 'body', 'rd', c, rr, 10, 5, fn=lambda p, d: P(p[0], max(p[1], c[1] - 1.2), p[2])))
    out.append(K.blob('mouth', 'body', 'rd', P(0, 3.4, 5.2), [2.2, 1.0, 0.9], 7, 3))
    for s in (1, -1):
        sd = 'l' if s > 0 else 'r'
        out.append(K.tube('stalk_' + sd, 'body', 'rd', [P(s * 1.3, 5.0, 4.0), P(s * 1.8, 7.4, 4.8)], [0.38, 0.32], 5))
        out.append(K.blob('eye_' + sd, 'body', 'ey', P(s * 1.8, 7.6, 4.9), [0.62, 0.62, 0.62], 6, 3))
    # 瓦屋根の殻
    H = 9.4 if v == 'A' else 10.4
    z0, z1 = -4.4, 3.4
    out.append(K.blob('shell_base', 'body', 'tl', P(0, 5.4, -0.4), [4.2, 1.6, 3.6], 9, 4))
    for s in (1, -1):
        out.append(roof_plate('roof_' + ('l' if s > 0 else 'r'), s, H, (5.6, 4.8), z0, z1))
    out.append(K.tube('ridge', 'body', 'tl', [P(0, H + 0.2, z0 - 0.3), P(0, H + 0.2, z1 + 0.3)], [0.8, 0.8], 4, phase=math.pi / 4))
    # 鬼瓦（前の端）
    out.append(K.blob('onigawara', 'body', 'tl', P(0, H - 0.2, z1 + 0.5), [1.3, 1.5, 0.6], 7, 3))
    # 切妻の壁（前と後ろ）
    for j, z in enumerate((z1 - 0.4, z0 + 0.4)):
        out.append(K.blob('gable%d' % j, 'body', 'tl', P(0, 5.0, z), [4.6, H - 5.4, 0.45], 9, 3,
                          fn=lambda p, d, H=H: P(p[0] * max(0.0, 1 - max(0.0, p[1] - 5.0) / (H - 4.6)) if p[1] > 5.0 else p[0], max(p[1], 4.4), p[2])))
    if v != 'A':
        # 反り上がった軒の角（4 つ）
        for s in (1, -1):
            for z in (z0 - 0.2, z1 + 0.2):
                b = P(s * 5.4, 5.0, z)
                out.append(K.tube('eave_%s%d' % ('l' if s > 0 else 'r', 0 if z < 0 else 1), 'body', 'tl', [b + P(-s * 0.8, 0.6, 0), b + P(s * 0.6, 1.8, 0)], [0.55, 0.0], 4, tip1=True))
        # 屋根の苔と珊瑚の枝
        out.append(K.blob('moss', 'body', 'ms', P(-2.2, 8.0, -1.6), [1.8, 0.6, 1.6], 7, 3))
        cb = P(2.0, 8.6, -2.6)
        out.append(K.tube('coral0', 'body', 'pk', [cb + P(0, -0.6, 0), cb + P(0.4, 2.2, -0.2)], [0.42, 0.18], 5))
        out.append(K.tube('coral1', 'body', 'pk', [cb + P(0.2, 0.8, 0), cb + P(1.4, 1.8, 0.2)], [0.3, 0.14], 5))
    if v == 'C':  # 上の 2 段目の小さな屋根
        H2 = H + 3.2
        out.append(K.blob('tier_base', 'body', 'tl', P(0, H + 0.6, -0.4), [1.6, 1.0, 2.6], 7, 3))
        for s in (1, -1):
            out.append(roof_plate('roof2_' + ('l' if s > 0 else 'r'), s, H2, (3.0, H + 0.6), z0 + 1.6, z1 - 1.4))
        out.append(K.tube('ridge2', 'body', 'tl', [P(0, H2 + 0.15, z0 + 1.3), P(0, H2 + 0.15, z1 - 1.1)], [0.6, 0.6], 4, phase=math.pi / 4))
    return out


def legs(k):
    out = []
    for bone in ('leg_l', 'leg_r'):
        pv = PIV[bone]
        s = 1 if pv[0] > 0 else -1
        sd = bone[-1]
        out.append(K.blob('hip_' + sd, bone, 'rd', pv + P(-s * 0.4, 0.3, 0), [1.4, 1.2, 2.8], 7, 3))
        for j, z in enumerate((2.2, 0.0, -2.2)):
            r0 = P(s * 4.2, 3.4, z)
            kn = P(s * 7.6, 6.2, z * 1.35)
            ft = P(s * 9.6, 0.0, z * 1.7)
            out.append(K.tube('leg%d_%s' % (j, sd), bone, 'rd', [r0, kn], [0.62, 0.52], 5))
            out.append(K.blob('knee%d_%s' % (j, sd), bone, 'rd', kn, [0.56, 0.56, 0.56], 5, 3))
            out.append(K.tube('shin%d_%s' % (j, sd), bone, 'rd', [kn, kn + (ft - kn) * 0.6], [0.5, 0.4], 5))
            out.append(K.tube('foot%d_%s' % (j, sd), bone, 'cr', [kn + (ft - kn) * 0.58, ft], [0.4, 0.0], 5, tip1=True))
    return out


def claws(k):
    v = k['v']
    out = []
    for bone in ('claw_l', 'claw_r'):
        pv = PIV[bone]
        s = 1 if pv[0] > 0 else -1
        sd = bone[-1]
        S = (0.75 if s > 0 else 1.25) * (1.0 if v == 'A' else 1.1)
        out.append(K.blob('croot_' + sd, bone, 'rd', pv, [1.3, 1.3, 1.3], 6, 3))
        el = pv + P(s * 1.6, 0.8, 1.2)
        palm = el + P(s * 0.4, 0.6, 1.5 * S)
        out.append(K.tube('carm_' + sd, bone, 'rd', [pv, el, palm], [0.8, 0.7 * S, 0.9 * S], 6))
        out.append(K.blob('palm_' + sd, bone, 'rd', palm, [1.5 * S, 1.2 * S, 1.9 * S], 8, 4))
        tip = palm + P(0, -0.4 * S, 1.5 * S)
        out.append(K.tube('fixed_' + sd, bone, 'rd', [tip, tip + P(0, -0.2, 1.1 * S)], [0.9 * S, 0.6 * S], 5, flat=0.7, up=UX))
        out.append(K.tube('fixedtip_' + sd, bone, 'cr', [tip + P(0, -0.2, 1.0 * S), tip + P(-s * 0.2, 0.3, 2.2 * S)], [0.6 * S, 0.0], 5, tip1=True))
        mv = palm + P(0, 1.0 * S, 1.1 * S)
        out.append(K.tube('moving_' + sd, bone, 'cr', [mv, mv + P(0, 0.4 * S, 1.2 * S), mv + P(0, -0.5 * S, 2.3 * S)], [0.6 * S, 0.5 * S, 0.0], 5, flat=0.7, up=UX, tip1=True))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return body(k) + legs(k) + claws(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 瓦の殻の蟹（ラフ）', 'B': 'B 屋根を高く、軒の角を反らせ、苔と珊瑚', 'C': 'C B に 2 段目の小さな屋根'}


def sil_sheet(out):
    views = [('前', 180, 5), ('横', 90, 5), ('斜め', 145, 18)]
    W, H = 300, 260
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('ABC'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 11.0, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/reef_scuttler_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='reef_scuttler')
        print('parts', len(F), 'tris', tri_count(F))
