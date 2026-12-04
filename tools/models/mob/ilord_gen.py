# -*- coding: utf-8 -*-
"""氷の主 ice_lord のメッシュの出発点（12/04 夜、docs/STYLE.md。道具は lordmesh.py）。

  python -I tools/models/mob/ilord_gen.py sil [<出力.png>]        # シルエット 3 案（背の氷の作りが違う 3 つ）
  python -I tools/models/mob/ilord_gen.py bb <案> <出力.bbmodel>
モチーフ（IceLord.java）: 氷鎧の大熊。背と肩に氷の板の生えた白い大熊。前脚で薙ぎ、立ち上がって叩きつける。
顔は熊の顔にしない: 頭の上半分を氷の面が覆い、目は見せない（面の割れ目が青白く光る）。下は熊の口と牙。
肩の瘤（熊の肩の盛り上がり）を大きく。骨の名前と支点は今の geo と同じ（前 = -Z、右 = -X）。前脚は 150° 振り上げるので肩の筋は支点のまわりに置く。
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
SKEL = json.loads((ROOT / 'tools/sources/ice_lord_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 24, 2)
PICK_V = 'A'


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def xring(z, cy, rx, ry, n=14, flat_bottom=0.15):
    """z の位置の、xy 面の輪（下はやや平ら）。"""
    out = []
    for i in range(n):
        a = 2 * math.pi * i / n
        y = math.cos(a) * ry
        if y < 0:
            y *= (1 - flat_bottom)
        out.append(P(math.sin(a) * rx, cy + y, z))
    return out


def shard(name, bone, base, dirv, ln, r, n=5, phase=0.0, mat='ic', flat=1.0, up=(0, 1, 0)):
    """氷の欠片: 根は 2 埋め、先は尖る。断面は 4〜6 角。"""
    d = K._unit(dirv)
    return K.tube(name, bone, mat, [base - d * 2.0, base + d * ln * 0.62, base + d * ln], [r, r * 0.85, 0.0], n, phase=phase, tip1=True, flat=flat, up=up)


# ---- 胴 ------------------------------------------------------------------
def body(k):
    out = []
    prof = [(-20.0, 31.0, 7.4, 8.0), (-15.0, 31.0, 12.0, 12.4), (-7.0, 31.6, 13.8, 14.4), (2.0, 30.0, 13.2, 13.2),
            (12.0, 29.4, 12.4, 12.0), (20.0, 29.6, 10.6, 10.0), (26.0, 29.6, 7.4, 6.6)]
    out.append(K.loft('torso', 'body', 'fu', [xring(z, cy, rx, ry) for z, cy, rx, ry in prof], tip0=P(0, 31.0, -21.5), tip1=P(0, 29.6, 28.0)))
    # 首の毛の襟（頭の付け根を受ける）と腹の毛の房
    out.append(K.blob('ruff', 'body', 'fu', P(0, 31.5, -18.0), [9.0, 9.6, 6.0], 10, 5,
                      fn=lambda p, d: p + P(0, -1.4, 0) * max(0, -d[1]) ** 2))
    for j, z in enumerate(()):
        out.append(K.tube('belly%d' % j, 'body', 'fu', [P(-5.0, 21.8, z), P(0, 20.4, z + 1.2), P(5.0, 21.8, z)], [1.6, 1.8, 1.6], 5))
    return out


def ice_back(k):
    v = k['v']
    out = []
    sp = PIV['spines']
    if v == 'A':  # 背の氷の板の列: 大小 7 枚、左右へ互い違いに傾く。肩の瘤の上が最大
        spec = [(-12.0, 9.0, 0.18, 3.0), (-6.0, 15.0, -0.12, 4.2), (0.0, 13.0, 0.16, 3.8), (6.0, 10.5, -0.18, 3.4), (11.5, 8.0, 0.2, 2.8), (16.5, 6.0, -0.22, 2.3), (21.0, 4.2, 0.25, 1.8)]
        for j, (z, ln, tilt, w) in enumerate(spec):
            y = 41.5 - abs(z + 6.0) * 0.12 - (z > 10) * (z - 10) * 0.18
            base = P(0, y, z)
            out.append(shard('plate%d' % j, 'spines', base, P(tilt, 1.0, 0.25 + z * 0.012), ln * 1.35, w * 1.2, n=4, phase=0.4 * j, flat=0.3, up=(0, 0, 1)))
        for j, (x, z, ln) in enumerate(((5.6, -9.0, 5.0), (-5.0, -3.0, 6.0), (5.2, 3.0, 4.6), (-4.6, 9.0, 3.8))):
            out.append(shard('side%d' % j, 'spines', P(x, 40.0, z), P(x * 0.18, 1.0, 0.2), ln, 1.2, phase=j))
    elif v == 'B':  # 背に氷河の塊: 大きな角ばった氷の岩 1 つ、下へ氷柱が垂れる
        out.append(K.blob('glacier', 'spines', 'ic', sp + P(0, 3.0, 2.0), [9.0, 6.0, 12.0], 6, 4, rot=K.rot_m(8, 20, 6)))
        for j, (x, z) in enumerate(((-9.0, -6.0), (-8.0, 4.0), (8.6, -2.0), (8.0, 8.0), (-6.0, 12.0))):
            out.append(shard('icicle%d' % j, 'spines', sp + P(x, 0.0, z), P(x * 0.04, -1.0, 0), 5.0 + j % 2 * 2.0, 1.0))
    else:  # C 氷の甲冑: 背を覆う 4 段の重なる板（甲羅）と、縁の氷柱
        for j, z in enumerate((-10.0, -3.0, 4.0, 11.0)):
            c = sp + P(0, -0.6 - j * 0.6, z)
            out.append(K.blob('shell%d' % j, 'spines', 'ic', c, [12.0 - j * 0.6, 3.0, 5.0], 8, 3, rot=K.rot_m(-14, 0, 0)))
            for s in (-1, 1):
                out.append(shard('rim%d%d' % (j, s > 0), 'spines', c + P(s * 10.0, -1.0, 0), P(s * 0.3, -1.0, 0), 3.4, 0.8))
    return out


# ---- 頭 ------------------------------------------------------------------
def head(k):
    out = []
    h, j = PIV['head'], PIV['jaw']
    c = h + P(0, 0.4, -4.6)
    out.append(K.blob('skull', 'head', 'fu', c, [6.4, 6.0, 7.0], 10, 5))
    out.append(K.tube('snout', 'head', 'fu', [c + P(0, -0.6, -4.0), c + P(0, -1.8, -9.0), c + P(0, -2.2, -11.8)], [4.4, 3.4, 2.4], 8, flat=0.8))
    out.append(K.blob('nose', 'head', 'sk', c + P(0, -1.6, -12.2), [1.7, 1.1, 0.9], 6, 3))
    # 氷の面: 頭の上半分を覆う厚い板（前は斜めに割れた面、目は見せない）。割れ目は光る
    out.append(K.blob('visor', 'head', 'ic', c + P(0, 2.8, -2.8), [6.4, 2.4, 6.0], 6, 3, rot=K.rot_m(-14, 0, 0)))
    for i, (dx, ln) in enumerate(((-3.6, 7.6), (0.4, 10.4), (3.8, 6.4))):  # 眉の氷の欠片 3 本（前上へ。目を隠す）
        out.append(shard('brow%d' % i, 'head', c + P(dx, 3.4, -5.4), P(dx * 0.08, 0.5, -1.0), ln, 1.6, n=4, phase=0.4 * i))
    out.append(K.tube('vcrack', 'head', 'gl', [c + P(-4.6, 2.2, -8.4), c + P(-1.4, 1.6, -9.6), c + P(1.0, 2.4, -9.4), c + P(4.2, 1.8, -8.0)], [0.4, 0.5, 0.5, 0.4], 4, flat=0.5))
    # 面から後ろ上へ伸びる氷の角（左は長く、右は折れて短い）
    out.append(shard('hornl', 'head', c + P(4.0, 4.4, -1.0), P(0.7, 0.9, 0.7), 13.0, 2.0, phase=0.3))
    out.append(shard('hornr', 'head', c + P(-4.0, 4.4, -1.0), P(-0.8, 0.9, 0.5), 7.0, 1.9, phase=0.9))
    for s in (-1, 1):  # 耳（毛、氷の面の後ろ）
        out.append(K.blob('ear%d' % (s > 0), 'head', 'fu', c + P(s * 5.0, 5.0, 3.4), [1.6, 1.8, 1.0], 6, 3))
    # 上の牙（白い）
    for s in (-1, 1):
        out.append(K.tube('fang%d' % (s > 0), 'head', 'bn', [c + P(s * 2.0, -3.0, -10.0), c + P(s * 2.6, -6.4, -11.0), c + P(s * 2.4, -9.2, -10.2)], [1.0, 0.7, 0.0], 5, tip1=True))
    # 下顎
    out.append(K.tube('jawt', 'jaw', 'fu', [j + P(0, 0.4, 2.0), j + P(0, -1.0, -2.4), j + P(0, -1.2, -6.6)], [3.6, 3.0, 1.8], 8, flat=0.42, up=(1, 0, 0)))
    out.append(K.blob('tongue', 'jaw', 'mo', j + P(0, -0.2, -2.6), [2.2, 0.7, 3.2], 6, 3))
    for s in (-1, 1):
        out.append(K.tube('lfang%d' % (s > 0), 'jaw', 'bn', [j + P(s * 1.8, -0.6, -5.6), j + P(s * 1.9, 2.0, -6.0)], [0.6, 0.0], 5, tip1=True))
    return out


# ---- 脚 ------------------------------------------------------------------
def limbs(k):
    v = k['v']
    out = []
    for nm, s in (('arm_l', 1), ('arm_r', -1), ('leg_l', 1), ('leg_r', -1)):
        u, lo = PIV[nm], PIV[nm + '_lo']
        fore = nm.startswith('arm')
        # 肩・腿の筋: 支点のまわりの楕円（回しても胴に埋まる）
        out.append(K.blob(nm + '_mass', nm, 'fu', u + P(-s * 1.0, 0.6, 0), [7.4, 8.4, 7.8] if fore else [7.6, 8.8, 8.6], 10, 5))
        out.append(K.tube(nm + '_u', nm, 'fu', [u + P(-s * 0.6, 2.0, 0), u, (u + lo) / 2 + P(s * 0.8, 0, -0.6 if fore else 1.0), lo + P(0, 0.4, 0)],
                          [7.2, 7.0, 6.2, 5.2], 9, flat=0.9))
        foot = P(lo[0] + s * 0.8, 2.2, lo[2] - (2.6 if fore else 1.4))
        # 脛は細くしぼり、前脚は手首が前へ・後脚は踵が後ろへ折れる（柱に見せない）
        bend = P(0, 4.2, -1.6) if fore else P(0, 4.6, 2.8)
        out.append(K.tube(nm + '_l', nm + '_lo', 'fu', [lo + P(0, 2.4, 0.6), lo, foot + bend, foot + P(0, 1.2, 0.2), foot], [5.6, 5.0, 3.4, 3.2, 3.8], 9, flat=0.9))
        for j, (dy, ln) in enumerate(((0.0, 4.6), (-2.6, 3.4))):  # 肘・膝の後ろの毛の房（下向きに垂れる）
            r0 = lo + P(s * 0.6, dy, 3.4)
            out.append(K.tube('%s_tuft%d' % (nm, j), nm + '_lo', 'fu', [r0 + P(0, 0.6, -2.4), r0, r0 + P(s * 0.6, -ln * 0.7, ln * 0.6)], [2.4, 1.8, 0.0], 5, tip1=True))
        out.append(K.blob(nm + '_paw', nm + '_lo', 'fu', foot + P(0, -0.6, -1.4), [5.0, 2.6, 5.6], 8, 4))
        for i, a in enumerate((-0.55, -0.18, 0.18, 0.55)):  # 爪 4 本（氷のように青白い）
            c0 = foot + P(math.sin(a) * 3.0, -0.8, -4.6)
            out.append(K.tube('%s_claw%d' % (nm, i), nm + '_lo', 'bn', [c0 + P(0, 0.4, 1.4), c0 + P(math.sin(a) * 0.8, -1.2, -1.8)], [0.75, 0.0], 5, tip1=True))
        if not fore:  # 腰の氷の板（後ろ外へ 2 枚）
            out.append(shard(nm + '_hip', nm, u + P(s * 4.6, 4.0, 1.4), P(s * 0.8, 0.7, 0.6), 7.0 if s > 0 else 5.4, 2.2, n=4, flat=0.35, up=(0, 0, 1)))
            out.append(shard(nm + '_hip2', nm, u + P(s * 5.0, 0.6, 3.6), P(s * 0.9, 0.2, 0.9), 4.4, 1.6, n=4, flat=0.35, up=(0, 0, 1)))
        if fore:  # 肩の氷の板（外へ反る 2 枚）と前腕の欠片
            out.append(shard(nm + '_paul', nm, u + P(s * 3.6, 5.0, -0.6), P(s * 0.9, 0.8, -0.1), 10.0 if s > 0 else 8.0, 2.8, n=4, flat=0.35, up=(0, 0, 1)))
            out.append(shard(nm + '_paul2', nm, u + P(s * 4.4, 2.0, 2.4), P(s * 1.0, 0.4, 0.5), 6.4, 2.2, n=4, flat=0.35, up=(0, 0, 1)))
            out.append(shard(nm + '_fsh', nm + '_lo', (lo + foot) / 2 + P(s * 3.0, 1.0, 0.8), P(s * 1.0, 0.5, 0.6), 3.2, 1.0))
    # 尾（短い毛の房）
    t = PIV['tail']
    out.append(K.tube('tailt', 'tail', 'fu', [t + P(0, 0.4, -2.0), t + P(0, 0.2, 2.0), t + P(0, -1.6, 4.6)], [3.0, 2.6, 0.0], 7, tip1=True))
    return out


def build(v=None):
    v = v or PICK_V
    k = dict(v=v)
    return body(k) + ice_back(k) + head(k) + limbs(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 背の氷の板の列（肩の瘤の上が最大、大小 7 枚が左右へ互い違い）',
         'B': 'B 背に氷河の塊（角ばった氷の岩 1 つと垂れる氷柱）',
         'C': 'C 氷の甲冑（背を覆う 4 段の重なる板と縁の氷柱）'}


def sil_sheet(out):
    views = [('前', 0, 0), ('横', 90, 0), ('後ろ斜め', 150, 20)]
    W, H = 380, 300
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    res = []
    for r, v in enumerate('ABC'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            im = K.render(F, yaw, pit, (W, H), 4.0, VIEW_C, flat=(200, 190, 180))
            pl = K.render([], yaw, pit, (W, H), 4.0, VIEW_C, bg=(0, 0, 0, 0), extra=[(p, (90, 130, 200)) for p in K.player_box(-28, -10)])
            im.alpha_composite(pl)
            sheet.paste(im, (i * W, y + 30))
        res.append((v, tri_count(F)))
    sheet.save(out)
    print(out, res)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/ice_lord_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='ice_lord_' + sys.argv[2])
        print('parts', len(F), 'tris', tri_count(F))
