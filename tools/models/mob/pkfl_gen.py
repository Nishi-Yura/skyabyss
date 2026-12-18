# -*- coding: utf-8 -*-
"""峰の雛 peak_fledgling のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/pkfl_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/pkfl_gen.py bb <案> <出力.bbmodel>
モチーフ（peak_fledgling_final.py）: 三章の雷の峰の小物。岩棚の巣の鷲の子で、羽ばたいて上がり光る線の上を急降下する。
前は -Z、左は -X。翼は広げた形で作る（待機は Y 80° でたたむ。前縁を支点の z にそろえ、羽は後ろ = +Z へ伸ばす）。
胸を張った細身の胴・厚い眉の小さな頭と大きく曲がった嘴・頭の後ろへ流れる銅の冠羽と避雷針のような一本の銅の棒（先に光る玉）・
広い翼と先の分かれた風切羽・縞の扇の尾・白い綿毛の脛当てと黄土の脚、白く大きな爪。
関節: 翼・頭・脚・尾の根は支点を中心にした塊（どこまで回っても胴の中に残る）。
材質: bk 灰青の背と翼 / br 白青の胸 / cu 銅の冠羽と棒 / bn 骨の白（嘴・爪）/ dn 白い綿毛 / lg 黄土の脚 / gl 光る玉 / ey 目。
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
SKEL = json.loads((ROOT / 'tools/sources/peak_fledgling_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 6, 0)
PICK_V = 'D'
STAGE = 0
UX = (1, 0, 0)


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def ell(y, rx, rz, cz=0.0, n=12, cx=0.0):
    return [P(cx + rx * math.sin(2 * math.pi * i / n), y, cz - rz * math.cos(2 * math.pi * i / n)) for i in range(n)]


def body(k):
    out = []
    # 胸を張った胴: 前（-Z）が上がった卵形を 2 つ重ねる
    out.append(K.blob('torso', 'body', 'bk', P(0, 5.6, 0.4), [2.4, 2.4, 3.2], 9, 5, fn=lambda p, d: p + P(0, -d[2] * 0.6, 0)))
    out.append(K.blob('chest', 'body', 'br', P(0, 6.4, -1.5), [2.1, 2.5, 1.9], 8, 5))
    out.append(K.blob('ruff', 'body', 'bk', P(0, 7.9, -1.4), [1.9, 1.1, 1.8], 8, 3))  # 首の付け根の羽の襟（頭と胴をつなぐ）
    if k['v'] == 'D':
        # 雛の綿毛の房（脇・腹・背からはみ出す。巣立ち前のしるし）
        tufts = [(-1.9, 6.2, 0.8, (-1, 0.3, 0.2)), (1.9, 6.0, 1.0, (1, 0.2, 0.3)), (-1.6, 4.4, 1.6, (-0.8, -0.4, 0.5)), (1.5, 4.5, 1.7, (0.8, -0.4, 0.6)),
                 (0, 3.7, -0.6, (0, -1, -0.3)), (-1.0, 3.6, 0.8, (-0.4, -1, 0.1)), (1.0, 3.6, 0.8, (0.4, -1, 0.1)), (-0.7, 7.6, 1.4, (-0.3, 1, 0.6))]
        for j, (x, y, z, dv) in enumerate(tufts):
            b0, dv = P(x, y, z), P(*dv) / np.linalg.norm(dv)
            out.append(K.tube('tuft%d' % j, 'body', 'dn', [b0 - dv * 0.6, b0 + dv * 0.5, b0 + dv * 1.6 + P(0, 0.15, 0)], [0.62, 0.45, 0.0], 4, tip1=True))
        # 背に残った卵の殻のかけら（ふちがぎざぎざの丸い帽子）
        c = P(0, 6.7, 2.5)

        def egg(p, d):
            q = p.copy()
            if d[1] < -0.05:
                q[1] = c[1] + (p[1] - c[1]) * 0.25
            elif d[1] < 0.05:
                a = math.atan2(d[2], d[0])
                q[1] = p[1] + (0.45 if int(round(a / (math.pi / 4))) % 2 else -0.15)
            return q
        out.append(K.blob('eggshell', 'body', 'eg', c, [1.55, 1.15, 1.35], 8, 4, fn=egg, rot=K.rot_m(rx=-28)))
    return out


def head(k):
    v = k['v']
    pv = PIV['head']
    out = []
    out.append(K.blob('neck', 'head', 'br', pv + P(0, 0.4, 0.0), [1.35, 1.5, 1.35], 7, 4))
    hc = pv + P(0, 1.5, -0.5)
    hs = 1.15 if v == 'D' else 1.0  # 雛は頭が大きい
    out.append(K.blob('skull', 'head', 'bk', hc, [1.55 * hs, 1.45 * hs, 1.75 * hs], 8, 5))
    # 厚い眉の張り出し（左右）
    for s in (-1, 1):
        out.append(K.tube('brow%d' % (s > 0), 'head', 'bk', [hc + P(s * 0.4, 0.6, -1.3), hc + P(s * 1.25, 0.65, -0.6)], [0.42, 0.32], 5))
    # 大きく曲がった嘴: 根から前へ出て先が下へ鉤になる
    bs = 1.0 if v == 'A' else 1.25
    out.append(K.tube('beak', 'head', 'bn', [hc + P(0, 0.1, -1.0), hc + P(0, 0.05, -1.9 * bs), hc + P(0, -0.35, -2.6 * bs), hc + P(0, -1.0, -2.85 * bs)], [0.65, 0.5, 0.32, 0.0], 6, tip1=True))
    # 銅の冠羽（後ろへ流れる）
    nc = 3 if v == 'A' else 5
    if v == 'D':
        # 冠羽は稲妻の形に折れた 3 本（真ん中が長い）
        nc = 0
        for j, x in enumerate((-0.6, 0.0, 0.6)):
            L = 2.6 + (0.8 if x == 0 else 0.0)
            out.append(K.tube('crest%d' % j, 'head', 'cu', [hc + P(x, 1.0 * hs, 0.2), hc + P(x * 1.2, 1.75, 0.2 + L * 0.35), hc + P(x * 1.35, 1.3, 0.2 + L * 0.62), hc + P(x * 1.5, 2.15, 0.2 + L)],
                               [0.55, 0.45, 0.36, 0.0], 4, flat=0.4, up=UX, tip1=True))
    for j in range(nc):
        x = (j - (nc - 1) / 2) * 0.45
        L = 2.2 + (0.8 if j == nc // 2 else 0.0) + (0.6 if v == 'C' else 0.0)
        out.append(K.tube('crest%d' % j, 'head', 'cu', [hc + P(x, 0.9, 0.3), hc + P(x * 1.3, 1.25, 0.3 + L * 0.6), hc + P(x * 1.5, 1.7 - 0.3 * abs(x), 0.3 + L)], [0.5, 0.42, 0.0], 4, flat=0.4, up=UX, tip1=True))
    # 避雷針のような銅の棒と光る玉
    rod = 2.6 if v != 'C' else 3.6
    out.append(K.tube('rod', 'head', 'cu', [hc + P(0, 0.8, 0.2), hc + P(0, 0.8 + rod, 0.6)], [0.18, 0.14], 5))
    out.append(K.blob('rod_orb', 'head', 'gl', hc + P(0, 1.0 + rod, 0.62), [0.36, 0.36, 0.36], 6, 3))
    return out


def wings(k):
    v = k['v']
    span = 1.0 if v == 'A' else 1.2
    out = []
    for bone in ('wing_l', 'wing_r'):
        pv = PIV[bone]
        s = -1 if pv[0] < 0 else 1
        sd = bone[-1]
        wr = (0.5, [1.35, 1.2, 1.3]) if v == 'D' else (0.2, [1.0, 1.0, 1.1])  # D は付け根を胴へ深く沈める（たたんで上げても離れない）
        out.append(K.blob('wroot_' + sd, bone, 'bk', pv + P(-s * wr[0], 0, 0.2), wr[1], 7, 4))
        # 前縁の骨: 支点から外へ、肘で少し上がって先へ
        el = pv + P(s * 3.0 * span, 0.7, -0.1)
        tip = pv + P(s * 6.4 * span, 0.2, 0.6)
        out.append(K.tube('wbone_' + sd, bone, 'bk', [pv, el, tip], [0.55, 0.45, 0.2], 5))
        # 翼の膜: 前縁から後ろへ広がる平たい板（風切羽の列）
        nf = 7 if v == 'D' else (6 if v != 'A' else 5)
        for j in range(nf):
            t = (j + 0.5) / nf
            root = pv + (el - pv) * min(1, t * 2) if t < 0.5 else el + (tip - el) * ((t - 0.5) * 2)
            L = (3.6 - 1.4 * abs(t - 0.45)) * (1.0 if v == 'A' else 1.15)
            back = root + P(s * 0.6 * t, -0.3, L)
            out.append(K.tube('feather%d_%s' % (j, sd), bone, 'fe' if v == 'D' else ('bk' if j % 2 else 'fe'), [root + P(0, 0, -0.1), root + P(s * 0.3 * t, -0.15, L * 0.55), back], [0.85, 0.75, 0.0], 4, flat=0.22, up=UX, tip1=True))
        if v == 'D':
            # 雨覆い: 前縁の上に重なる短い暗い羽の列（翼が 2 段に見える）
            for j in range(4):
                t = (j + 0.5) / 4
                root = pv + (el - pv) * min(1, t * 2) if t < 0.5 else el + (tip - el) * ((t - 0.5) * 2)
                L = 1.7 - 0.5 * abs(t - 0.4)
                out.append(K.tube('covert%d_%s' % (j, sd), bone, 'bk', [root + P(0, 0.18, -0.15), root + P(s * 0.2 * t, 0.12, L * 0.6), root + P(s * 0.3 * t, 0.0, L)], [1.0, 0.85, 0.0], 4, flat=0.25, up=UX, tip1=True))
        # 先の分かれた初列風切（翼の先から外と後ろへ指のように）
        for j, (dx, dz) in enumerate(((1.6, 0.4), (1.4, 1.4), (0.9, 2.2))):
            out.append(K.tube('primary%d_%s' % (j, sd), bone, 'fe', [tip + P(-s * 0.4, 0, -0.1), tip + P(s * dx, -0.1, dz)], [0.45, 0.0], 4, flat=0.25, up=UX, tip1=True))
    return out


def tail(k):
    v = k['v']
    pv = PIV['tail']
    out = [K.blob('tail_root', 'tail', 'bk', pv + P(0, 0, -0.2), [1.0, 0.8, 1.0], 7, 3)]
    n = 5 if v != 'A' else 4
    for j in range(n):
        a = math.radians(-28 + 56 * j / (n - 1))
        L = 3.2 if v != 'C' else 3.8
        out.append(K.tube('tailf%d' % j, 'tail', 'tl', [pv + P(0, 0, 0.2), pv + P(math.sin(a) * L * 0.5, -0.7, 0.2 + math.cos(a) * L * 0.5), pv + P(math.sin(a) * L, -1.6, 0.2 + math.cos(a) * L)], [0.6, 0.8, 0.7], 4, flat=0.2, up=UX))
    return out


def legs(k):
    out = []
    for bone in ('leg_l', 'leg_r'):
        pv = PIV[bone]
        s = -1 if pv[0] < 0 else 1
        sd = bone[-1]
        dr = [1.15, 1.4, 1.15] if k['v'] == 'D' else [0.95, 1.2, 0.95]  # 雛の綿毛のズボン
        out.append(K.blob('down_' + sd, bone, 'dn', pv + P(s * 0.1, -0.5, 0), dr, 7, 4))
        ft = P(pv[0] + s * 0.1, 0.4, pv[2] - 0.2)
        out.append(K.tube('shank_' + sd, bone, 'lg', [pv + P(0, -1.2, 0), ft], [0.32, 0.28], 5))
        for j, (dx, dz) in enumerate(((-0.55, -0.9), (0.0, -1.1), (0.55, -0.9), (0.0, 0.7))):
            out.append(K.tube('talon%d_%s' % (j, sd), bone, 'bn', [ft, ft + P(dx, -0.3, dz)], [0.22, 0.0], 4, tip1=True))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return body(k) + head(k) + wings(k) + tail(k) + legs(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 鷲の子（ラフ）', 'B': 'B 広い翼・大きな嘴・冠羽 5 本', 'C': 'C B に長い避雷針と長い尾', 'D': 'D 雛: 大きな頭・稲妻の冠羽・綿毛の房・背の卵の殻・2 段の翼'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', -35, 25)]
    W, H = 300, 260
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('BD'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 16.0, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/peak_fledgling_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='peak_fledgling')
        print('parts', len(F), 'tris', tri_count(F))
