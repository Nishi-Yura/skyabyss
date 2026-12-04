# -*- coding: utf-8 -*-
"""雷の大梟 thunder_owl のメッシュの出発点（12/04 夜、docs/STYLE.md。道具は lordmesh.py）。

  python -I tools/models/mob/towl_gen.py sil [<出力.png>]        # シルエット 3 案（体の作りが違う 3 つ）
  python -I tools/models/mob/towl_gen.py bb <案> <出力.bbmodel>
モチーフ（ThunderOwl.java）: 吹雪の氷穴の中ボス。雷を帯びた大梟。急降下・雷の羽（前へ雷の風）・落雷。
梟の形そのものが主題: 顔盤の皿・稲妻に折れる耳羽・翼の縁が稲妻のぎざぎざ。骨の名前と支点は今の geo と同じ（前 = -Z、右 = -X）。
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
SKEL = json.loads((ROOT / 'tools/sources/thunder_owl_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 24, 0)
PICK_V = 'A'


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def zig(a, b, k, amp, side):
    """a から b へ k 回折れる稲妻の折れ線（side の向きへ振れる）。"""
    pts = []
    for i in range(k + 1):
        t = i / k
        off = side * amp * (1 if i % 2 else -1) * (0 if i in (0, k) else 1)
        pts.append(a + (b - a) * t + off)
    return pts


# ---- 胴 ------------------------------------------------------------------
def torso(k):
    v = k['v']
    out = []
    b = PIV['body']
    if v == 'A':  # 雷雲の胴: 丸い羽の塊に、雲の房 3 つが胸と脇でふくらむ
        out.append(K.blob('trunk', 'body', 'fe', P(0, 23.0, 1.4), [12.0, 14.6, 10.6], 10, 6))  # 洋梨: 下ぶくれで脚の付け根を包む
        out.append(K.blob('chest', 'body', 'fc', P(0, 24.0, -5.4), [9.0, 11.6, 5.6], 10, 5))
        for i, (c, r) in enumerate(((P(-7.4, 15.0, -3.0), [5.8, 5.2, 5.6]), (P(7.6, 17.0, -2.4), [5.2, 4.8, 5.2]), (P(0.6, 11.4, -3.6), [7.0, 4.4, 5.4]))):
            out.append(K.blob('cloud%d' % i, 'body', 'fc', c, r, 8, 4))
    elif v == 'B':  # 細い直立の胴（角梟）: 縦長の卵、胸に縦の縞の溝
        out.append(K.blob('trunk', 'body', 'fe', P(0, 27.0, 1.0), [7.6, 13.6, 7.6], 10, 6))
        out.append(K.blob('chest', 'body', 'fc', P(0, 27.0, -3.4), [5.6, 11.0, 4.4], 10, 5))
    else:  # C 頭でっかち: 小さな胴に大きな頭（雛の比率）
        out.append(K.blob('trunk', 'body', 'fe', P(0, 22.0, 1.0), [8.0, 9.0, 7.6], 10, 6))
        out.append(K.blob('chest', 'body', 'fc', P(0, 22.0, -3.6), [6.0, 7.0, 4.4], 10, 5))
    out.append(K.tube('neckf', 'body', 'fe', [P(0, 30.0, 0.8), P(0, 37.0, 0.2)], [10.4, 9.4], 10))
    return out


# ---- 頭 ------------------------------------------------------------------
def head(k):
    v = k['v']
    out = []
    h = PIV['head']
    big = 1.35 if v == 'C' else 1.0
    hc = h + P(0, 3.8 * big, -0.6)
    out.append(K.blob('skull', 'head', 'fe', hc, [10.0 * big, 7.2 * big, 8.4 * big], 10, 6))  # 平たく横に広い頭
    out.append(K.tube('hsock', 'head', 'fe', [h + P(0, -2.0, 0.4), hc], [6.6, 7.0], 10))  # 首へ沈む
    # 顔盤: 前へ浅い皿 2 枚（左右の目のまわり）、真ん中で嘴の稜
    # V の眉: 顔盤の上の縁から嘴の付け根へ下る暗い羽の稜（怒った顔。12/02 の決め）
    out.append(K.tube('vbrow', 'head', 'ft', [hc + P(7.8 * big, 4.4 * big, -6.4 * big), hc + P(0, 1.2 * big, -8.4 * big), hc + P(-7.8 * big, 4.4 * big, -6.4 * big)], [1.1, 1.4, 1.1], 5, flat=0.6, up=(0, 0, 1)))
    for s in (-1, 1):
        dc = hc + P(s * 4.0 * big, -0.4, -6.6 * big)
        out.append(K.blob('disc%d' % (s > 0), 'head', 'fd', dc, [5.4 * big, 5.6 * big, 1.8], 10, 4))
        out.append(K.blob('eye%d' % (s > 0), 'head', 'gl', dc + P(s * 0.2, 0.6, -1.4), [2.3 * big, 2.5 * big, 0.9], 8, 4))
        rim = [dc + P(math.cos(t) * 5.2 * big, math.sin(t) * 5.4 * big - 0.2, -0.4 + 0.6 * abs(math.cos(t))) for t in np.linspace(0, 2 * math.pi, 15)]
        out.append(K.tube('rim%d' % (s > 0), 'head', 'gl', rim, 0.45, 4))
        out.append(K.blob('pupil%d' % (s > 0), 'head', 'bk', dc + P(s * 0.2, 0.6, -2.1), [0.7 * big, 1.0 * big, 0.4], 6, 3))
    out.append(K.tube('beak', 'head', 'bk', [hc + P(0, 0.6, -7.4 * big), hc + P(0, -1.2, -9.4 * big), hc + P(0, -3.6, -9.0 * big)], [1.4, 1.0, 0.0], 5, tip1=True))
    # 耳羽: A = 稲妻に 3 回折れる / B = 長く真上に立つ角 / C = 短い房
    for s in (-1, 1):
        base = hc + P(s * 6.4 * big, 4.6 * big, -1.6)
        if v == 'A':
            pts = zig(base, base + P(s * 5.0, 10.0, 2.4), 3, 1.8, P(s, 0, 0))
            if s < 0:  # right tuft snapped off after two bends (struck by its own bolt)
                pts = pts[:3]
            out.append(K.tube('ear%d' % (s > 0), 'head', 'ft', pts, [3.0, 2.4, 1.6, 0.0][:len(pts) - 1] + [0.0 if s > 0 else 1.4], 5, flat=0.4, up=(0, 0, 1), tip1=(s > 0)))
        elif v == 'B':
            out.append(K.tube('ear%d' % (s > 0), 'head', 'ft', [base, base + P(s * 1.6, 7.0, 0.6), base + P(s * 2.0, 13.0, 1.4)], [2.2, 1.6, 0.0], 5, flat=0.5, up=(0, 0, 1), tip1=True))
        else:
            out.append(K.tube('ear%d' % (s > 0), 'head', 'ft', [base, base + P(s * 2.6, 4.0, 0.6)], [2.0, 0.0], 5, flat=0.5, up=(0, 0, 1), tip1=True))
    return out


# ---- 翼・尾・脚 -----------------------------------------------------------
def limbs(k):
    v = k['v']
    out = []
    for nm, s in (('wing_l', 1), ('wing_r', -1)):
        a = PIV[nm]
        if v == 'C':
            sh, mid, end = a + P(s * 0.6, 1.0, 0), a + P(s * 3.6, -8.0, 3.0), a + P(s * 2.6, -18.0, 7.0)
        else:
            sh, mid, end = a + P(s * 3.0, 0.6, 2.2), a + P(s * 4.6, -10.0, 6.0), a + P(-s * 1.2, -21.0, 12.4)  # 背に畳み、先が尾の上で交差
        out.append(K.tube(nm + '_arm', nm, 'wg', [a + P(-s * 2.0, 0.6, 0), sh, mid, end], [5.0, 6.6, 7.2, 3.0], 8, flat=0.36, up=(0, 0, 1)))
        # 風切り羽: 翼の下の縁から 5 枚。A は先が稲妻に折れる
        for i in range(5):
            t = 0.35 + i * 0.16
            r0 = sh + (end - sh) * t + P(s * 0.6, -1.0, 3.0 + i * 0.4)
            tipd = P(-s * 0.6, -5.0 - i * 1.0, 4.6 + i * 0.8)
            if v == 'A':
                pts = zig(r0, r0 + tipd, 2, 1.2, P(0, 0, 1))
                out.append(K.tube('%s_pf%d' % (nm, i), nm, 'wt', pts, [2.0, 1.6, 0.0], 5, flat=0.35, up=(0, 0, 1), tip1=True))
            else:
                out.append(K.tube('%s_pf%d' % (nm, i), nm, 'wt', [r0, r0 + tipd * 0.6, r0 + tipd], [2.0, 1.6, 0.0], 5, flat=0.35, up=(0, 0, 1), tip1=True))
        if v == 'B':  # 肩の角羽（外へ立つ 1 枚）
            out.append(K.tube(nm + '_horn', nm, 'ft', [sh, sh + P(s * 4.0, 7.0, 1.0)], [2.2, 0.0], 5, flat=0.4, up=(0, 0, 1), tip1=True))
    # 尾: 下後ろへ扇 5 枚
    t = PIV['tail']
    out.append(K.blob('tailb', 'tail', 'fe', t + P(0, 0.4, -0.6), [5.4, 3.6, 4.0], 8, 4))
    for i, a in enumerate((-0.5, -0.25, 0.0, 0.25, 0.5)):
        d = P(math.sin(a) * 6.0, -8.0 + abs(a) * 3.0, 6.0)
        out.append(K.tube('tf%d' % i, 'tail', 'wt', [t + P(0, 0.6, 0), t + d * 0.6, t + d], [2.2, 2.0, 0.0], 5, flat=0.35, up=(0, 1, 0), tip1=True))
    # 脚: 羽毛の脛（太い）と黄色い鱗の趾・黒い鉤爪 3+1
    for nm, s in (('leg_l', 1), ('leg_r', -1)):
        l = PIV[nm]
        out.append(K.blob(nm + '_thigh', nm, 'fe', l + P(s * 0.4, -2.4, -0.4), [3.8, 4.4, 4.0], 8, 4))  # 羽毛の脛（胴の下に半ば隠れる）
        ank = P(l[0] + s * 0.6, 3.0, l[2] - 1.4)
        out.append(K.tube(nm + '_shin', nm, 'sk', [l + P(0, -3.0, 0), ank, ank + P(0, -1.6, -0.4)], [2.4, 1.8, 1.8], 6))
        for j, ang in enumerate((-0.5, 0.0, 0.5, math.pi)):
            ln = 4.2 if ang != math.pi else 2.6
            dv = P(math.sin(ang) * ln, 0, -math.cos(ang) * ln)
            f0 = ank + P(0, -1.6, 0)
            out.append(K.tube('%s_toe%d' % (nm, j), nm, 'sk', [f0, f0 + dv * 0.8 + P(0, -0.6, 0)], [1.1, 0.9], 5))
            out.append(K.tube('%s_tal%d' % (nm, j), nm, 'bk', [f0 + dv * 0.7, f0 + dv * 1.05 + P(0, -0.4, 0), f0 + dv * 1.1 + P(0, -1.6, 0)], [0.8, 0.5, 0.0], 5, tip1=True))
    return out


def build(v=None):
    v = v or PICK_V
    k = dict(v=v)
    return torso(k) + head(k) + limbs(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 雷雲の梟（雲の房の胴・稲妻に折れる耳羽と風切り）',
         'B': 'B 角梟（細い直立の胴・長い角の耳羽・肩の角羽）',
         'C': 'C 頭でっかち（小さな胴に大きな顔盤）'}


def sil_sheet(out):
    views = [('前', 0, 0), ('横', 90, 0), ('後ろ斜め', 150, 20)]
    W, H = 380, 320
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    res = []
    for r, v in enumerate('ABC'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            im = K.render(F, yaw, pit, (W, H), 5.0, VIEW_C, flat=(200, 190, 180))
            pl = K.render([], yaw, pit, (W, H), 5.0, VIEW_C, bg=(0, 0, 0, 0), extra=[(p, (90, 130, 200)) for p in K.player_box(-22, -8)])
            im.alpha_composite(pl)
            sheet.paste(im, (i * W, y + 30))
        res.append((v, tri_count(F)))
    sheet.save(out)
    print(out, res)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/thunder_owl_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='thunder_owl_' + sys.argv[2])
        print('parts', len(F), 'tris', tri_count(F))
