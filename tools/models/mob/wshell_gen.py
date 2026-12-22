# -*- coding: utf-8 -*-
"""白い貝の番 abyss_white_shell_keeper のメッシュの出発点（12/04。道具は lordmesh.py。段は abyss_white_shell_keeper_s1〜s3）。

  python -I tools/models/mob/wshell_gen.py sil [<出力.png>]          # シルエット 3 案（形 1）
  python -I tools/models/mob/wshell_gen.py bb <案> <出力.bbmodel> [段]
モチーフ（abyss_white_shell_keeper_final.py・ラフ A「巻き貝」）: 貝の層の番人。殻にこもって道を塞ぎ、近づくとはさみを出す。
前は -Z、claw_l は -X 側。骨は今の geo のまま（root > shell > body > claw_l / claw_r）。
段: 1 螺旋の白い巻き貝・殻口から珊瑚色の身と目の柄・左右のはさみ / 2 殻に棘、目の柄が伸び、はさみが大きい /
3 殻の上の渦が割れて浮き、右のはさみの先が欠けて浮く。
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
SKEL = json.loads((ROOT / 'tools/sources/abyss_white_shell_keeper_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 8, 0)
PICK_V = 'A'
STAGE = 1


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def shell(k):
    v, st = k['v'], k['st']
    out = []
    s0 = PIV['shell']
    if v in ('A', 'B'):
        if v == 'A':  # 塔の巻き貝: 縦の円錐に螺旋の稜
            ax0, ax1 = s0 + P(0, 0.4, 3.0), s0 + P(0, 19.0, 3.4)
            rad = [6.6, 7.4, 7.0, 5.2, 5.6, 4.6, 3.4, 3.6, 2.4, 1.4, 0.0]  # 渦ごとに膨らむ段の塔
        else:  # 棘の法螺貝: 後ろ上へ寝た円錐
            ax0, ax1 = s0 + P(0, 1.0, 1.0), s0 + P(0, 12.0, 14.0)
            rad = [7.0, 7.2, 5.4, 3.4, 1.4, 0.0]
        pts = [ax0 + (ax1 - ax0) * t for t in np.linspace(0, 1, len(rad))]
        cut = st >= 3
        if cut:  # 上の渦が割れて浮く
            m = len(rad) // 2
            out.append(K.tube('whorl', 'shell', 'sh', pts[:m + 1], rad[:m] + [rad[m] * 0.8], 10))
            off = P(-0.8, 3.0, 0.6)
            out.append(K.tube('apex', 'shell', 'sh', [p + off for p in pts[m:]], [rad[m] * 0.8] + rad[m + 1:], 8, tip1=True))
        else:
            out.append(K.tube('whorl', 'shell', 'sh', pts, rad, 10, tip1=True))
        # 螺旋の稜（縫合線の盛り上がり）: 円錐の面に沿って 3 巻き
        ax = ax1 - ax0
        L = np.linalg.norm(ax)
        u = ax / L
        e1 = np.cross(u, P(1, 0, 0))
        e1 /= np.linalg.norm(e1)
        e2 = np.cross(u, e1)
        sp = []
        n = 44
        for i in range(n + 1):
            t = 0.08 + i / n * 0.82
            th = t * 4.0 * 2 * math.pi
            r = np.interp(t, np.linspace(0, 1, len(rad)), rad) * 0.96 + 0.2
            p = ax0 + ax * t + (e1 * math.cos(th) + e2 * math.sin(th)) * r
            if cut and t > 0.5:
                p = p + P(-0.8, 3.0, 0.6)
            sp.append(p)
        if cut:  # 割れ目で稜も途切れる
            i6 = int((0.5 - 0.08) / 0.82 * n)
            out.append(K.tube('ridge', 'shell', 'sh', sp[:i6], [0.75] * i6, 5))
            out.append(K.tube('ridge2', 'shell', 'sh', sp[i6 + 1:], [0.6] * (n - i6), 5))
        else:
            out.append(K.tube('ridge', 'shell', 'sh', sp, [0.8 - 0.4 * i / n for i in range(n + 1)], 5))
        if st >= 2 or v == 'B':  # 肩の棘
            for i in range(7):
                t = 0.22
                th = i / 7 * 2 * math.pi + 0.3
                r = np.interp(t, np.linspace(0, 1, len(rad)), rad)
                b0 = ax0 + ax * t + (e1 * math.cos(th) + e2 * math.sin(th)) * (r - 0.4)
                dv = (e1 * math.cos(th) + e2 * math.sin(th)) * 1.0 + u * 0.4
                out.append(K.tube('spike%d' % i, 'shell', 'sh', [b0, b0 + dv * 3.2], [0.9, 0.0], 5, tip1=True))
        lipc = ax0 + P(0, 2.6, -4.2)
    else:  # C 平巻き: 縦に立つ平たい渦（アンモナイト）
        c = s0 + P(0, 8.0, 2.4)
        pts, rr = [], []
        n = 26
        for i in range(n + 1):
            t = i / n
            th = -math.pi * 0.55 + t * 2.4 * 2 * math.pi
            R = 7.2 * (0.42 ** (t * 2.4))
            pts.append(c + P(0, math.sin(th) * R, -math.cos(th) * R))
            rr.append(max(0.3, 4.6 * (0.42 ** (t * 2.4))))
        out.append(K.tube('whorl', 'shell', 'sh', pts, rr, 8, flat=0.78, up=(0, 1, 0)))
        lipc = pts[0] + P(0, 0, -0.6)
    out.append(K.blob('mouth', 'shell', 'dk', lipc, [4.4, 3.4, 1.2], 8, 3))  # 殻口の奥の黒
    out.append(K.tube('lip', 'shell', 'sh', [lipc + P(-4.6, -1.0, 0.4), lipc + P(-2.6, 3.0, -0.6), lipc + P(2.6, 3.2, -0.6), lipc + P(4.8, -0.8, 0.4)], [1.1, 1.2, 1.2, 1.0], 6))  # 張り出した唇
    return out


def body(k):
    v, st = k['v'], k['st']
    out = []
    b = PIV['body']
    out.append(K.tube('foot', 'body', 'ro', [b + P(0, 1.2, 2.0), b + P(0, 1.0, -3.0), b + P(0, 0.8, -6.0)], [3.6, 3.4, 2.6], 8, flat=0.6, up=(1, 0, 0)))
    h = b + P(0, 3.6, -6.6)
    out.append(K.blob('head', 'body', 'ro', h, [2.4, 1.8, 2.0], 8, 3))
    sl = 3.2 + (1.8 if st >= 2 else 0)
    for s in (-1, 1):
        e = h + P(s * 1.1, 1.2 + sl, -0.4)
        out.append(K.tube('stalk%d' % (s > 0), 'body', 'ro', [h + P(s * 0.9, 0.6, 0), h + P(s * 1.3, 0.6 + sl * 0.6, 0.2), e], [0.45, 0.4, 0.35], 5))
        out.append(K.blob('eye%d' % (s > 0), 'body', 'gl', e + P(0, 0.5, 0), [0.75, 0.75, 0.75], 6, 3))
    return out


def claws(k):
    v, st = k['v'], k['st']
    out = []
    g = 1.7 if st >= 2 else 1.35  # はさみは大きく（殻に負けない）
    for bone in ('claw_l', 'claw_r'):
        c = PIV[bone]
        s = -1 if c[0] < 0 else 1
        el = c + P(s * 1.6, 0.6, -2.6)
        wr = c + P(s * 1.2, 1.0, -5.4 * g)
        out.append(K.tube(bone + '_arm', bone, 'ro', [c + P(-s * 0.6, 0, 1.0), el, wr], [0.9, 0.8, 0.9], 6))
        hand = wr + P(0, 0, -1.4 * g)
        out.append(K.blob(bone + '_hand', bone, 'sh', hand, [1.9 * g, 1.6 * g, 2.0 * g], 6, 3))
        tipcut = st >= 3 and s > 0
        for j, (dx, dy) in enumerate(((s * 0.6, 0.6), (-s * 0.5, -0.5))):  # 上の指と下の指（間が開いた鋏）
            f0 = hand + P(dx * g, dy * g, -1.4 * g)
            f1 = f0 + P(dx * 0.4, dy * 0.6, -3.2 * g)
            if tipcut and j == 0:
                off = P(s * 1.2, 1.6, -1.0)
                out.append(K.tube('%s_f%d' % (bone, j), bone, 'sh', [f0, (f0 + f1) / 2], [0.8 * g, 0.7 * g], 5))
                out.append(K.tube('%s_ff' % bone, bone, 'sh', [(f0 + f1) / 2 + off, f1 + off + P(-dx * 0.6, 0, 0)], [0.7 * g, 0.0], 5, tip1=True))
            else:
                out.append(K.tube('%s_f%d' % (bone, j), bone, 'sh', [f0, (f0 + f1) / 2, f1 + P(-dx * 0.6, -dy * 0.4, 0)], [0.8 * g, 0.65 * g, 0.0], 5, tip1=True))
    return out


def build(v=None, st=None):
    if v is None:  # 12/23: the shape in use lives in abyss_forms.py; a / b / c below are the 12/04 roughs
        import abyss_forms
        return abyss_forms.build('white_shell_keeper', PIV, st or STAGE or 1)
    v = v or PICK_V
    k = dict(v=v, st=st or STAGE or 1)
    return shell(k) + body(k) + claws(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 塔の巻き貝（螺旋の稜）', 'B': 'B 後ろへ寝た法螺貝・肩の棘', 'C': 'C 縦に立つ平巻き（アンモナイト）'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', -35, 20)]
    W, H = 300, 280
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('ABC'):
        F = build(v, 1)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 7.0, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/abyss_white_shell_keeper_mesh_sil_1204.png'))
    elif cmd == 'bb':
        st = int(sys.argv[4]) if len(sys.argv) > 4 else 1
        F = build(sys.argv[2], st)
        K.to_bb(F, skeleton(), sys.argv[3], name='abyss_white_shell_keeper_s%d' % st)
        print('parts', len(F), 'tris', tri_count(F))
