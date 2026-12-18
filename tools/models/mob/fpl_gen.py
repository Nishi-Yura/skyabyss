# -*- coding: utf-8 -*-
"""落ち羽 fallen_plume のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/fpl_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/fpl_gen.py bb <案> <出力.bbmodel>
モチーフ（fallen_plume_final.py）: 約束の島の敵。巡礼者の翼から抜け落ちた白い大きな羽 1 枚が縦に浮く（撃つときは body を X に 75 度倒す）。
根の羽柄は下へ鋭く尖り金の輪 2 つ、軸のすぐ上に綿毛。羽弁は右が広く左が狭い（本物の風切羽）。羽弁は段ごとに上外へ流れ、中ほどに割れ目。
まわりを小さな羽根の矢 3 本（骨 quills、金の軸を下へ・十字の矢羽）が回る。巡礼者の羽（pplm、翼 1 枚に鈴と札）とは別物: 1 枚の羽だけ。
材質: fe 羽の白 / gd 金（軸・輪）/ gl 軸の芯の光。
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
SKEL = json.loads((ROOT / 'tools/sources/fallen_plume_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 24, 0)
PICK_V = 'D'
STAGE = 0


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, dtype=float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}
Y0, Y1 = 8.0, 45.0  # 羽弁の根と先


def cx(v, y):
    """軸の x（B は鎌のように右へ反る）。"""
    t = (y - 2.0) / (Y1 - 2.0)
    if v == 'B':
        return 5.0 * t * t
    if v == 'C':
        return 2.2 * t * t
    if v == 'D':
        return 3.0 * t * t - 0.8 * t
    return 0.0


def bend(F):
    """羽を後ろ（-Z）へ反らせる（横から見ても羽の弧が読める）。軸の根（y 2）は動かさない。"""
    for p in F:
        if p.bone == 'body':
            t = np.clip((p.V[:, 1] - 2.0) / (Y1 - 2.0), 0, None)
            p.V[:, 2] -= 4.2 * t * t
    return F


def width(y, side):
    t = (y - Y0) / (Y1 - Y0)
    base = math.sin(min(1.0, t * 1.25 + 0.08) * math.pi * 0.5)  # 根から広がる
    tip = math.cos(max(0.0, t - 0.62) / 0.38 * math.pi * 0.5) if t > 0.62 else 1.0  # 先で丸く細る
    return (6.4 if side > 0 else 3.0) * base * max(0.12, tip)


def slab(name, bone, mat, quad, th, zc=0.0):
    """xy の四角を z に厚み th で押し出した閉じた板。quad の 4 点は (x, y, z)。"""
    r0 = [q + P(0, 0, zc - th / 2) for q in quad]
    r1 = [q + P(0, 0, zc + th / 2) for q in quad]
    return K.loft(name, bone, mat, [r0, r1])


def vane(k):
    v = k['v']
    out = []
    step = 2.3
    torn = {(1, 9), (-1, 5), (1, 12), (-1, 11)} if v == 'B' else set()
    notch = 7  # 右の割れ目の段
    for side in (1, -1):
        n = int((Y1 - Y0) / step)
        for i in range(n):
            y = Y0 + i * step
            w = width(y + step / 2, side) * (1.22 if v == 'D' else 1.0)
            if w < 0.3 or (side, i) in torn:
                continue
            if v == 'B' and (side, i - 1) in torn:
                w *= 0.6  # 破れの次の段は短い
            lift = 1.0 + w * 0.32  # 外へ行くほど上へ流れる
            gap = 0.0
            h = step + 0.25
            if v == 'C':
                h = step - 0.45  # 段の間を空ける
                gap = 0.7 if w > 2.5 else 0.0  # 外の段は少し浮かせる
            if side > 0 and i == notch or (v == 'D' and side < 0 and i == 11):
                h = step - 0.9  # 割れ目（D は左にもう 1 つ）
            if v == 'D':
                lift = 1.0 + w * 0.38 + 0.25 * math.sin(i * 1.7)  # 段ごとに少しずれる（ふぞろいの羽枝）
            a, b = cx(v, y), cx(v, y + h)
            ao, bo = cx(v, y + lift), cx(v, y + h + lift)
            quad = [P(a + side * 0.3, y, 0), P(ao + side * (w + gap), y + lift, -0.5), P(bo + side * (w * 0.92 + gap), y + h + lift, -0.5), P(b + side * 0.3, y + h, 0)]
            if side < 0:
                quad = quad[::-1]
            out.append(slab('vane_%s%d' % ('r' if side > 0 else 'l', i), 'body', 'fe', quad, 0.5))
    # 先の丸い端（軸の先を包む）
    yt = Y1 - 0.4
    out.append(K.blob('vane_tip', 'body', 'fe', P(cx(v, yt) + 0.3, yt, -0.1), [1.3, 2.0, 0.3] if v == 'D' else [1.0, 1.6, 0.3], 6, 3))
    return out


def shaft(k):
    v = k['v']
    out = []
    ys = [1.0, 4.0, 8.0, 16.0, 26.0, 36.0, 44.5]
    rs = [0.0, 0.75, 0.7, 0.62, 0.52, 0.42, 0.2]
    pts = [P(cx(v, y), y, 0) for y in ys]
    out.append(K.tube('rachis', 'body', 'gd', pts, rs, 6, tip0=True))
    out.append(K.tube('rachis_core', 'body', 'gl', [P(cx(v, y), y, 0) for y in (9.0, 20.0, 32.0, 42.0)], [0.66, 0.56, 0.46, 0.3], 4, flat=0.3, up=(1, 0, 0)))
    for j, y in enumerate((4.6, 6.4)):  # 金の輪 2 つ
        out.append(K.tube('ring%d' % j, 'body', 'gd', [P(cx(v, y), y - 0.35, 0), P(cx(v, y), y + 0.35, 0)], [1.25, 1.25], 7))
    for j, (x, y, z, r) in enumerate(((1.2, 8.6, 0.4, 1.2), (-0.9, 8.0, -0.3, 1.0), (2.0, 9.6, -0.5, 0.9), (-1.6, 9.2, 0.4, 0.8))):  # 綿毛
        out.append(K.blob('down%d' % j, 'body', 'fe', P(cx(v, y) + x, y, z), [r * 1.2, r, r * 0.9], 6, 3))
    return out


def quills(k):
    out = []
    c = PIV['quills']
    for j in range(3):
        th = j / 3 * 2 * math.pi
        b = c + P(math.cos(th) * 8.6, -1.0 + j * 1.0, math.sin(th) * 8.6)
        out.append(K.tube('q%d_shaft' % j, 'quills', 'gd', [b + P(0, -6.0, 0), b + P(0, 5.0, 0)], [0.0, 0.42], 5, tip0=True))
        for m, ang in enumerate((0, 90)):  # 十字の矢羽
            a = math.radians(ang + math.degrees(th))
            d = P(math.cos(a), 0, math.sin(a))
            e = P(0, 0, 0)
            quad = [b + P(0, 0.6, 0), b + d * 2.0 + P(0, 2.0, 0), b + d * 1.7 + P(0, 5.0, 0), b + P(0, 4.7, 0)]
            r0 = [q + np.cross(d, P(0, 1, 0)) * 0.12 for q in quad]
            r1 = [q - np.cross(d, P(0, 1, 0)) * 0.12 for q in quad]
            out.append(K.loft('q%d_fl%d' % (j, m), 'quills', 'fe', [r0, r1]))
            quad2 = [b - d * 0.06 + P(0, 0.6, 0), b - d * 2.0 + P(0, 2.0, 0), b - d * 1.7 + P(0, 5.0, 0), b - d * 0.06 + P(0, 4.7, 0)]  # 外の矢羽と辺を共有しない（取り込みの向きそろえが裏返す）
            r0 = [q - np.cross(d, P(0, 1, 0)) * 0.12 for q in quad2]
            r1 = [q + np.cross(d, P(0, 1, 0)) * 0.12 for q in quad2]
            out.append(K.loft('q%d_fm%d' % (j, m), 'quills', 'fe', [r0, r1]))
            del e
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v)
    return bend(shaft(k) + vane(k)) + quills(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 風切羽（右が広い・段が上外へ流れ・割れ目 1）', 'B': 'B 鎌のように反った破れ羽', 'C': 'C 段が離れて浮く羽', 'D': 'D 広く続いた羽弁・S 字の軸・左右の割れ目・ふぞろいの羽枝'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', 35, 15), ('上', 20, 60)]
    W, H_ = 260, 340
    sheet = Image.new('RGBA', (W * 4, (H_ + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('CD'):
        y = r * (H_ + 30)
        F = build(v)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H_), 5.6, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/fallen_plume_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='fallen_plume')
        print('parts', len(F), 'tris', tri_count(F))
