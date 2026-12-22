# -*- coding: utf-8 -*-
"""帯電の羽虫 abyss_charged_moth のメッシュの出発点（12/04。道具は lordmesh.py。段は abyss_charged_moth_s1〜s3）。

  python -I tools/models/mob/cmoth_gen.py sil [<出力.png>]          # シルエット 3 案（形 1）
  python -I tools/models/mob/cmoth_gen.py bb <案> <出力.bbmodel> [段]
モチーフ（abyss_charged_moth_final.py・ラフ A「細い羽虫」）: 雷の層の光る群れ。人に寄り、触れると小さく痺れる。
前は -Z、wing_l は -X 側。1 単位 = 1 画素（とても小さい）。骨は今の geo のまま（root > body > head / wing_l / wing_r / abd）。
段: 1 凝灰の胴・細い腹の先に雷の玉・前翅と後翅・銅の触角 / 2 触角が伸び、後翅の縁が欠ける /
3 前翅の外が割れて浮き、腹が折れて雷の玉が離れて浮く・眼が大きな穴。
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
SKEL = json.loads((ROOT / 'tools/sources/abyss_charged_moth_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 3, 1)
PICK_V = 'A'
STAGE = 1


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}
UPZ = (0, 0, 1)  # 横へ伸びる翅を上下に薄くする向き


def body(k):
    v, st = k['v'], k['st']
    out = []
    b = PIV['body']
    out.append(K.blob('thorax', 'body', 'tf', b + P(0, 0.6, -0.6), [1.5, 1.4, 1.9], 8, 4))
    out.append(K.blob('collar', 'body', 'tf', b + P(0, 0.8, -2.2), [1.2, 1.1, 0.7], 8, 3))  # 頭へ差し込む襟
    a = PIV['abd']
    if v == 'C':  # 蜻蛉: 細長い腹
        pts = [a + P(0, 0.4, -0.6), a + P(0, 0.2, 3.0), a + P(0, 0.0, 7.0), a + P(0, 0.2, 10.6)]
        rad = [1.0, 0.8, 0.6, 0.5]
    else:
        pts = [a + P(0, 0.5, -1.8), a + P(0, 0.2, 1.8), a + P(0, -0.1, 3.6), a + P(0, -0.3, 4.8)]
        rad = [1.1, 1.15, 0.85, 0.5]
    if st >= 3:  # 腹が折れて下へ垂れ、雷の玉が離れて浮く
        pts = pts[:2] + [pts[1] + P(0, -1.6, 1.8), pts[1] + P(0, -3.0, 2.6)]
        rad = rad[:2] + [0.9, 0.6]
    out.append(K.tube('abdom', 'abd', 'tf', pts, rad, 7))
    orb = pts[-1] + P(0, 0, 1.0) if st < 3 else pts[1] + P(0, 1.4, 5.0)
    out.append(K.blob('orb', 'abd', 'gl', orb, [1.1, 1.1, 1.1], 6, 3))
    return out


def head(k):
    v, st = k['v'], k['st']
    out = []
    h = PIV['head']
    out.append(K.blob('skull', 'head', 'tf', h + P(0, 0.2, -0.9), [1.3, 1.1, 1.1], 8, 4))
    er = 0.55 if st < 3 else 0.75
    for s in (-1, 1):
        out.append(K.blob('eye%d' % (s > 0), 'head', 'gl' if st < 3 else 'dk', h + P(s * 0.9, 0.4, -1.5), [er, er, er], 6, 3))
        ln = 2.4 if st == 1 else 3.6
        r0 = h + P(s * 0.5, 1.1, -1.6)
        if v == 'B':  # 羽毛の触角: 太い軸に横の櫛
            tip = r0 + P(s * 1.6, ln * 0.8, -ln * 0.6)
            out.append(K.tube('ant%d' % (s > 0), 'head', 'cu', [r0, tip], [0.28, 0.12], 4))
            out.append(K.tube('plume%d' % (s > 0), 'head', 'cu', [r0 + (tip - r0) * 0.3, tip + P(s * 0.3, 0.2, 0)], [0.7, 0.2], 4, flat=0.25, up=(0, 0, 1)))
        else:
            out.append(K.tube('ant%d' % (s > 0), 'head', 'cu', [r0, r0 + P(s * 0.8, ln * 0.6, -ln * 0.5), r0 + P(s * 1.8, ln * 0.8, -ln * 0.6)], [0.2, 0.16, 0.0], 4, tip1=True))
    return out


def wing(nm, bone, root, pts, rad, out):
    out.append(K.tube(nm, bone, 'wg', [root] + pts, rad, 6, flat=0.12, up=UPZ))


def wings(k):
    v, st = k['v'], k['st']
    out = []
    for bone in ('wing_l', 'wing_r'):
        w = PIV[bone]
        s = -1 if w[0] < 0 else 1
        sd = '_l' if s < 0 else '_r'
        r = w + P(s * 0.3, 0.2, 0)
        if v == 'A':  # 三角の前翅（後ろへ掃く）と丸い後翅
            fore = [r + P(s * 3.0, 0.8, 0.4), r + P(s * 6.0, 1.2, 1.4), r + P(s * 8.4, 1.0, 2.6)]
            frad = [0.8, 2.4, 2.0, 0.0]
            hind = [r + P(s * 2.0, -0.2, 2.6), r + P(s * 4.2, -0.4, 4.0), r + P(s * 5.4, -0.4, 4.8)]
            hrad = [0.7, 1.8, 1.4, 0.0]
        elif v == 'B':  # 幅の広い丸い翅
            fore = [r + P(s * 2.6, 1.0, -0.2), r + P(s * 5.6, 1.4, 0.6), r + P(s * 7.0, 1.2, 1.6)]
            frad = [1.2, 3.2, 2.6, 0.0]
            hind = [r + P(s * 2.0, -0.2, 2.6), r + P(s * 4.4, -0.4, 3.6), r + P(s * 5.6, -0.4, 4.2)]
            hrad = [1.0, 2.6, 2.0, 0.0]
        else:  # C 蜻蛉: 細長い 4 枚
            fore = [r + P(s * 3.6, 0.4, -0.6), r + P(s * 7.4, 0.6, -0.4), r + P(s * 9.6, 0.6, 0.0)]
            frad = [0.5, 1.1, 0.9, 0.0]
            hind = [r + P(s * 3.6, 0.2, 1.4), r + P(s * 7.2, 0.2, 2.0), r + P(s * 9.0, 0.2, 2.6)]
            hrad = [0.5, 1.1, 0.9, 0.0]
        if st >= 3:  # 前翅の外が割れて浮く（翅は付け根の半分だけ残る）
            out.append(K.tube('fore' + sd, bone, 'wg', [r, fore[0], fore[1]], [frad[0], frad[1], 1.0], 6, flat=0.12, up=UPZ))
            m = fore[1] + P(s * 1.2, 2.0, 0.2)  # 割れた外の翅: 三角の欠片が少し傾いて浮く
            out.append(K.tube('shard' + sd, bone, 'wg', [m, m + P(s * 1.6, 0.5, 0.8), m + P(s * 3.2, 0.8, 1.8)], [2.0, 1.8, 0.0], 6, flat=0.12, up=UPZ, tip1=True))
        else:
            wing('fore' + sd, bone, r, fore, frad, out)
        if st >= 2:  # 後翅の縁が欠ける: 先を短く
            cut = hind[1] + (hind[2] - hind[1]) * 0.4
            out.append(K.tube('hind' + sd, bone, 'wg', [r, hind[0], hind[1], cut], [hrad[0], hrad[1], 1.3, 0.6], 6, flat=0.12, up=UPZ))
        else:
            wing('hind' + sd, bone, r, hind, hrad, out)
    return out


def build(v=None, st=None):
    if v is None:  # 12/23: the shape in use lives in abyss_forms.py; a / b / c below are the 12/04 roughs
        import abyss_forms
        return abyss_forms.build('charged_moth', PIV, st or STAGE or 1)
    v = v or PICK_V
    k = dict(v=v, st=st or STAGE or 1)
    return body(k) + head(k) + wings(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 三角の前翅を後ろへ掃く', 'B': 'B 丸い幅広の翅・羽毛の触角', 'C': 'C 蜻蛉の細長い 4 枚・長い腹'}


def sil_sheet(out):
    views = [('上', 0, 70), ('横', 90, 0), ('斜め', -35, 25)]
    W, H = 300, 240
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('ABC'):
        F = build(v, 1)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 13.0, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/abyss_charged_moth_mesh_sil_1204.png'))
    elif cmd == 'bb':
        st = int(sys.argv[4]) if len(sys.argv) > 4 else 1
        F = build(sys.argv[2], st)
        K.to_bb(F, skeleton(), sys.argv[3], name='abyss_charged_moth_s%d' % st)
        print('parts', len(F), 'tris', tri_count(F))
