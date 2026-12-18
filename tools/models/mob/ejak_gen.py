# -*- coding: utf-8 -*-
"""熾の山犬 ember_jackal のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/ejak_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/ejak_gen.py bb <案> <出力.bbmodel>
モチーフ（ember_jackal_final.py）: 灰の荒野の群れの獣。一頭が座って吠えると仲間が背中側へ回り込んで噛む。前は -Z、左は +X。骨は今の geo のまま。
痩せた山犬: 肩が高く腰が低い前のめり・細くくびれた腹・首の後ろから背の中ほどまで逆立つ毛の板・大きく立った耳・細長い鼻面・
前脚は手先を前へ、後ろ脚は飛節を後ろへ・垂れた房の尾。光る所は尾の先の房（熾の橙と芯の黄）だけ。
材質: fr 灰の毛 / sd 炭色の鞍 / bl 淡い灰白の腹 / hk 逆立つ毛（割れ目に鈍い熾の赤）/ bn 歯と爪 / dk 鼻と目と口 / em 尾の房（光る）。
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
SKEL = json.loads((ROOT / 'tools/sources/ember_jackal_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 9, -1)
PICK_V = 'F'
STAGE = 0


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def body(k):
    v = k['v']
    out = []
    thin = 0.86 if v == 'C' else 1.0
    # 深い胸 → 細くくびれた腹 → 低い腰（前のめり）
    out.append(K.blob('chest', 'body', 'fr', P(0, 11.2, -4.0), [2.6, 3.4, 3.4], 8, 5))
    out.append(K.tube('waist', 'body', 'fr', [P(0, 12.0, -2.0), P(0, 11.4, 1.6), P(0, 11.0, 4.4)], [2.5, 1.9 * thin, 2.2], 7, flat=0.82, up=(0, 1, 0)))
    out.append(K.blob('hips', 'body', 'fr', P(0, 10.8, 5.0), [2.3, 2.3, 2.2], 8, 4))
    # 逆立つ毛の板（首の後ろから背の中ほどまで）
    big = 1.8 if v == 'B' else 1.0
    for i, (z, h) in enumerate(((-6.4, 1.6), (-4.8, 2.0), (-3.0, 1.9), (-1.2, 1.5), (0.6, 1.0)) if v not in ('D', 'F') else ()):
        y = 14.1 - i * 0.45
        out.append(K.tube('hackle%d' % i, 'body', 'hk', [P(0, y - 0.8, z + 0.5), P(0, y + h * big, z + 1.4)], [0.75, 0.0], 4, tip1=True, flat=0.45, up=(0, 0, 1)))
    if v == 'B':  # 胸のぼさぼさの房
        for i, x in enumerate((-1.2, 0.0, 1.2)):
            out.append(K.tube('ruff%d' % i, 'body', 'bl', [P(x, 10.6, -6.4), P(x * 1.1, 8.4, -7.0)], [0.75, 0.0], 4, tip1=True))
    if v in ('D', 'F'):  # 燃えさしの殻: 背・肩・腰を覆う炭の板（角ばった厚い欠片。継ぎ目から熾が見える）。逆毛の板の代わり
        for i, (c, r, rot) in enumerate((
                ((0, 14.4, -5.6), (1.5, 0.6, 1.5), (14, 0, 0)), ((0, 13.9, -3.2), (1.7, 0.65, 1.4), (6, 0, 0)), ((0, 13.2, -0.8), (1.6, 0.6, 1.3), (-2, 0, 0)),
                ((0, 12.6, 1.6), (1.5, 0.55, 1.3), (-6, 0, 0)), ((0, 12.6, 4.2), (1.7, 0.6, 1.6), (-12, 0, 0)),
                ((2.1, 12.8, -4.6), (0.7, 1.4, 1.5), (0, 0, -24)), ((-2.1, 12.8, -4.6), (0.7, 1.4, 1.5), (0, 0, 24)),
                ((2.1, 11.6, 5.2), (0.7, 1.3, 1.4), (0, 0, -18)), ((-2.1, 11.6, 5.2), (0.7, 1.3, 1.4), (0, 0, 18)))):
            cx, cy, cz = c
            lift = (0, 1.0, 0) if cx == 0 else (0.7 * (1 if cx > 0 else -1), 0.3, 0)
            out.append(K.blob('char%d' % i, 'body', 'cc', P(cx + lift[0], cy + lift[1], cz), [r[0] * 1.25, r[1] * 1.5, r[2] * 1.2], 5, 3, rot=K.rot_m(*rot)))
    if v == 'C':  # 浮いた肋
        for i, z in enumerate((-2.0, -0.6)):
            out.append(K.tube('rib%d' % i, 'body', 'fr', [P(-2.2, 10.0, z), P(0, 9.2, z - 0.2), P(2.2, 10.0, z)], [0.4, 0.4, 0.4], 4))
    return out


def head(k):
    out = []
    v = k['v']
    n0 = P(0, 11.8, -3.6)
    out.append(K.tube('neck', 'neck', 'fr', [n0, PIV['neck'], P(0, 14.0, -7.4)], [2.0, 1.8, 1.6], 7))
    out.append(K.blob('skull', 'head', 'fr', P(0, 14.7, -8.6), [1.9, 1.7, 1.9], 8, 4))
    out.append(K.tube('muzzle', 'head', 'fr', [P(0, 14.6, -9.0), P(0, 14.4, -11.4), P(0, 14.3, -13.4)], [1.25, 0.95, 0.7], 6, flat=0.85, up=(0, 1, 0)))
    out.append(K.blob('nose', 'head', 'dk', P(0, 14.5, -13.5), [0.45, 0.4, 0.35], 4, 2))
    for s in (-1, 1):
        out.append(K.blob('eye%d' % (s > 0), 'head', 'dk', P(s * 1.15, 15.2, -9.9), [0.35, 0.3, 0.35], 4, 2))
        b = P(s * 1.1, 15.8, -8.3)
        if k['v'] in ('E', 'F'):  # 炎の舌の耳: 大きく、先が外へ巻いて後ろへ流れる
            out.append(K.tube('ear%d' % (s > 0), 'ear_l' if s > 0 else 'ear_r', 'fr', [b + P(0, -0.8, 0.2), b + P(s * 0.5, 2.0, 0.4), b + P(s * 0.6, 4.4, 1.2),
                                                                                       b + P(s * 1.6, 5.8, 2.6), b + P(s * 2.6, 5.6, 3.8)], [1.15, 1.0, 0.75, 0.4, 0.0], 4, tip1=True, flat=0.4, up=(1, 0, 0)))
            continue
        out.append(K.tube('ear%d' % (s > 0), 'ear_l' if s > 0 else 'ear_r', 'fr', [b + P(0, -0.8, 0.2), b + P(s * 0.4, 1.6, 0.1), b + P(s * 0.7, 4.0, 0.3)], [0.95, 0.75, 0.0], 4, tip1=True, flat=0.4, up=(1, 0, 0)))
    out.append(K.tube('jawbar', 'jaw', 'fr', [P(0, 13.6, -9.0), P(0, 13.3, -11.2), P(0, 13.2, -12.8)], [0.85, 0.7, 0.45], 6, flat=0.6, up=(1, 0, 0)))
    for s in (-1, 1):
        out.append(K.tube('fang%d' % (s > 0), 'head', 'bn', [P(s * 0.55, 14.0, -12.6), P(s * 0.5, 13.2, -12.7)], [0.22, 0.0], 3, tip1=True))
    return out


def legs(k):
    out = []
    for side, s in (('l', 1), ('r', -1)):
        x = s * 2.0
        # 前脚: 肩 → 肘 → 手先を前へ
        a = PIV['leg_f' + side]
        el = PIV['leg_f%s_lo' % side]
        out.append(K.tube('farm_' + side, 'leg_f' + side, 'fr', [a + P(-s * 0.6, 1.2, 0.4), a, el + P(0, 0.2, 0)], [1.3, 1.1, 0.75], 6))
        paw = P(x, 0.6, -6.6)
        out.append(K.tube('fshin_' + side, 'leg_f%s_lo' % side, 'fr', [el + P(0, 0.4, 0), P(x, 2.0, -5.6), paw], [0.7, 0.55, 0.6], 5))
        out.append(K.blob('fpaw_' + side, 'leg_f%s_lo' % side, 'fr', P(x, 0.55, -7.0), [0.8, 0.55, 1.1], 5, 3))
        out.append(K.tube('fclaw_' + side, 'leg_f%s_lo' % side, 'bn', [P(x, 0.4, -7.6), P(x, 0.2, -8.4)], [0.35, 0.0], 3, tip1=True))
        # 後ろ脚: 腿 → 飛節を後ろへ → 足
        a = PIV['leg_b' + side]
        hk = PIV['leg_b%s_lo' % side]
        out.append(K.tube('thigh_' + side, 'leg_b' + side, 'fr', [a + P(-s * 0.6, 1.0, -0.6), a, P(x, 7.8, 5.0), hk + P(0, 0.3, 0)], [1.5, 1.45, 1.1, 0.7], 6))
        out.append(K.tube('bshin_' + side, 'leg_b%s_lo' % side, 'fr', [hk + P(0, 0.4, 0.1), P(x, 2.8, 5.6), P(x, 0.6, 5.0)], [0.65, 0.55, 0.6], 5))
        out.append(K.blob('bpaw_' + side, 'leg_b%s_lo' % side, 'fr', P(x, 0.55, 4.6), [0.8, 0.55, 1.0], 5, 3))
        out.append(K.tube('bclaw_' + side, 'leg_b%s_lo' % side, 'bn', [P(x, 0.4, 4.0), P(x, 0.2, 3.3)], [0.3, 0.0], 3, tip1=True))
    return out


def tail(k):
    v = k['v']
    out = []
    t0 = PIV['tail']
    t2 = PIV['tail2']
    out.append(K.tube('tail1', 'tail', 'fr', [t0 + P(0, -0.4, -1.4), t0, P(0, 11.2, 8.6), t2 + P(0, 0.4, 0)], [0.9, 0.85, 0.8, 0.75], 5))
    fat = 1.2 if v == 'B' else 1.0
    out.append(K.tube('tail2', 'tail2', 'fr', [t2 + P(0, 0.6, -0.4), t2, P(0, 8.0, 10.8), P(0, 6.6, 11.3)], [0.75, 0.85, 1.05 * fat, 1.1 * fat], 6))
    out.append(K.tube('brush', 'tail2', 'em', [P(0, 6.8, 11.2), P(0, 5.4, 11.6), P(0, 4.3, 11.5)], [1.15 * fat, 0.9 * fat, 0.0], 6, tip1=True))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return body(k) + head(k) + legs(k) + tail(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'D': 'D 燃えさしの殻（背と肩腰の炭の板）', 'E': 'E 炎の舌の耳', 'F': 'F D + E'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', -35, 15)]
    W, H = 300, 260
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('DEF'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 8.0, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/ember_jackal_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='ember_jackal')
        print('parts', len(F), 'tris', tri_count(F))
