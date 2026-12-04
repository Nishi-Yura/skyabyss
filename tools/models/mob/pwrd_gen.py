# -*- coding: utf-8 -*-
"""羽の番人 plume_warden のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/pwrd_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/pwrd_gen.py bb <案> <出力.bbmodel>
モチーフ（tools/rough/lowpoly/cloud/plume_warden.py）: 約束の島の敵。巡礼者の先触れに仕える番兵の抜け殻（2.3 ブロック）。
淡い金の鎧に、肩から脛まで白い羽の外套（骨 mantle）。兜は顔のない丸い面に横の切れ目（朝の光）、頂きに白い羽の飾り。
左腕（-X）に三日月の盾（骨 shield）、右手に下げて構えた長い槍（骨 lance、穂先は前 -Z）。槍を下げてまっすぐ突っ込む。
槍と盾は今は腕の子の骨に付ける（敵の武器を別の模型に分けるのは、敵を全部作り直した後）。
関節: 肩当ては胸の板に食い込ませ、股・首・外套の根は支点を中心にした玉。盾と槍は支点に握りの玉。
材質: gd 淡い金（縁・飾り）/ pl 鎧の板（金の暗め）/ fe 白い羽 / ud 下の布（紫がかった灰）/ wd 槍の柄 / gl 朝の光（兜の切れ目は絵で光らせる）。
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
SKEL = json.loads((ROOT / 'tools/sources/plume_warden_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 20, 0)
PICK_V = 'C'
STAGE = 0
UX = (1, 0, 0)


# 敵の武器（受け口の骨の形）は体と別のメッシュにする（lordmesh install → install_lowpoly.py --split。LowPolyGeoRenderer の OwnWeaponLayer が描く）
SPLIT = ('shield', 'lance',)


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}
HELM_C = P(0, 33.6, -0.6)
SLIT_Y = 33.5


def ell(y, rx, rz, cz=0.0, n=12, cx=0.0):
    return [P(cx + rx * math.sin(2 * math.pi * i / n), y, cz - rz * math.cos(2 * math.pi * i / n)) for i in range(n)]


def body(k):
    out = []
    # 胸の板: 上ほど広い（肩幅）、首の上へ襟
    out.append(K.loft('breast', 'body', 'pl', [ell(17.6, 3.0, 2.2, 0.0), ell(20.0, 3.3, 2.4, -0.1), ell(23.0, 4.2, 2.8, -0.3),
                                               ell(26.4, 5.0, 3.0, -0.2), ell(28.8, 4.4, 2.7, 0.0), ell(29.8, 2.6, 2.1, -0.2), ell(30.8, 1.9, 1.8, -0.3)]))
    # 前の稜線（縦の金の筋）
    out.append(K.tube('keel', 'body', 'gd', [P(0, 28.6, -2.5), P(0, 25.0, -3.0), P(0, 21.0, -2.6), P(0, 18.4, -2.1)], [0.45, 0.55, 0.5, 0.35], 4))
    # 腰の草摺（裾ほど広い）
    out.append(K.loft('skirt', 'body', 'pl', [ell(18.0, 3.3, 2.5), ell(16.0, 3.9, 3.0), ell(13.0, 4.5, 3.4)]))
    out.append(K.loft('belt', 'body', 'gd', [ell(17.4, 3.55, 2.75), ell(18.4, 3.45, 2.65)]))
    return out


def head(k):
    v = k['v']
    pv = PIV['head']
    out = [K.tube('neck', 'head', 'ud', [pv + P(0, -1.4, 0.2), pv + P(0, 2.2, -0.2)], [1.1, 1.0], 6)]
    c = HELM_C
    if v == 'C':  # 高い尖り兜
        out.append(K.loft('helm', 'head', 'pl', [ell(31.2, 2.3, 2.4, -0.6), ell(32.6, 2.8, 2.9, -0.6), ell(34.6, 2.8, 2.9, -0.6), ell(36.6, 2.1, 2.2, -0.5),
                                                ell(38.8, 0.9, 1.0, -0.3)], cap0='flat', cap1='tip', tip1=P(0, 41.6, 0.2)))
        top = P(0, 39.6, -0.2)
    else:
        out.append(K.blob('helm', 'head', 'pl', c, [2.7, 3.0, 2.8], 10, 6))
        top = c + P(0, 2.8, 0.1)
    # 頂きの羽の飾り（縦の薄い羽、後ろへなびく）
    out.append(K.blob('crest_cup', 'head', 'gd', top + P(0, -0.2, 0), [1.0, 0.7, 1.0], 6, 3))
    n = 3 if v == 'A' else 5
    S = 1.0 if v == 'A' else 1.35
    for j in range(n):
        f = (j - (n - 1) / 2) / max(1, (n - 1) / 2)  # -1..1
        x = 0.35 * f
        L = (7.0 - 2.0 * abs(f)) * S
        b = top + P(x, 0.1, 0.2 * f)
        out.append(K.tube('crest%d' % j, 'head', 'fe', [b, b + P(x * 0.6, L * 0.5, L * (0.25 + 0.2 * f)), b + P(x, L * 0.6, L * (0.85 + 0.25 * f))],
                          [0.9, 1.3, 0.0], 4, flat=0.18, up=(0, 1, 0), tip1=True))
    return out


def mantle(k):
    v = k['v']
    pv = PIV['mantle']
    out = [K.blob('mantle_root', 'mantle', 'fe', pv + P(0, 0.2, 0.2), [3.8, 1.3, 1.5], 9, 4)]
    yb = 8.5 if v == 'A' else 5.5
    if v == 'C':
        angs = [a for a in np.linspace(-82, 82, 12) if abs(a) > 18]
    else:
        angs = list(np.linspace(-78, 78, 9 if v == 'A' else 11))
    for j, a in enumerate(angs):
        r = math.radians(a)
        rad = P(math.sin(r), 0, math.cos(r))
        tan = P(math.cos(r), 0, -math.sin(r))
        off = 0.25 if j % 2 else 0.0
        top_y = 29.0
        bot_y = yb + 1.4 * abs(math.sin(r))
        if v == 'C':  # 翼のように畳んだ外套: 外ほど肩の上へ立ち上がる
            top_y = 29.0 + 6.5 * (abs(a) - 18) / 64
        p0 = P(0, top_y, 0.6) + rad * (3.4 + off) + P(0, 0, 0)
        p1 = P(0, (top_y + bot_y) / 2, 0.8) + rad * (4.6 + off)
        p2 = P(0, bot_y, 1.0) + rad * (5.4 + off)
        w = 1.7 if v == 'A' else 1.55
        out.append(K.tube('fe%d' % j, 'mantle', 'fe', [p0 + P(0, 0.4, 0) - rad * 0.6, p1, p2], [w, w * 1.15, 0.0], 4, flat=0.14, up=tuple(tan), tip1=True))
    # 上の短い段（羽の重なり）
    for j, a in enumerate(np.linspace(-70, 70, 8)):
        r = math.radians(a)
        rad = P(math.sin(r), 0, math.cos(r))
        tan = P(math.cos(r), 0, -math.sin(r))
        p0 = P(0, 29.6, 0.6) + rad * 3.3
        p1 = P(0, 22.0, 1.0) + rad * 4.9
        out.append(K.tube('fs%d' % j, 'mantle', 'fe', [p0 - rad * 0.5, p1], [1.6, 0.0], 4, flat=0.16, up=tuple(tan), tip1=True))
    return out


def arms(k):
    v = k['v']
    out = []
    for bone, s in (('arm_l', -1), ('arm_r', 1)):
        pv = PIV[bone]
        sd = bone[-1]
        # 肩当て: 2 段の丸い板、胸の板に食い込む
        # 外へ下がる平たい板（丸い頭に見えないよう低く、外ほど下げる）
        tilt = lambda p, d, x0=pv[0], y0=pv[1], ss=s: P(p[0], p[1] - 0.45 * max(0.0, ss * (p[0] - x0)), p[2])
        out.append(K.blob('pauldron_' + sd, bone, 'gd', pv + P(s * 1.0, 0.5, 0.0), [2.9, 1.2, 2.8], 9, 4, fn=tilt))
        out.append(K.blob('pauldron2_' + sd, bone, 'pl', pv + P(s * 1.7, -0.9, 0.0), [2.5, 0.8, 2.6], 8, 3, fn=tilt))
        if v != 'A':  # 肩当てから後ろ下へ短い羽 3 枚
            for j in range(3):
                b = pv + P(s * (1.6 + 0.6 * j), 0.4, 1.4)
                out.append(K.tube('pfe%d_%s' % (j, sd), bone, 'fe', [b, b + P(s * (1.2 + 0.4 * j), -2.4, 2.4), b + P(s * (1.8 + 0.6 * j), -5.0 - j, 3.2)],
                                  [0.9, 1.1, 0.0], 4, flat=0.16, up=(0, 1, 0), tip1=True))
        out.append(K.blob('shoulder_' + sd, bone, 'ud', pv, [1.4, 1.4, 1.4], 7, 3))
        if s < 0:
            el = P(-6.6, 22.8, 0.6)
            hd = PIV['shield']
        else:
            el = P(6.6, 22.6, 1.0)
            hd = PIV['lance']
        out.append(K.tube('upper_' + sd, bone, 'ud', [pv + P(s * 0.6, -1.0, 0), el], [1.0, 0.9], 6))
        out.append(K.blob('elbow_' + sd, bone, 'gd', el, [1.1, 1.1, 1.1], 6, 3))
        out.append(K.tube('vambrace_' + sd, bone, 'pl', [el + (hd - el) * 0.15, hd + (el - hd) * 0.32], [1.15, 1.0], 6))
        out.append(K.blob('gauntlet_' + sd, bone, 'gd', hd, [1.6, 1.7, 1.6], 7, 3))
    return out


def shield(k):
    v = k['v']
    pv = PIV['shield']
    nrm = P(-0.5, 0, -0.85)
    nrm /= np.linalg.norm(nrm)
    e2 = P(0, 1, 0)
    e1 = np.cross(e2, nrm)
    R = 5.8 if v == 'A' else 7.0
    span = 62 if v != 'C' else 74  # 三日月の角の開き（度、下を 0）
    c0 = pv + nrm * 0.9 + e2 * (R - 1.6)
    out = [K.blob('boss', 'shield', 'gd', pv + nrm * 0.4, [1.3, 1.3, 1.3], 7, 3)]
    secs = []
    n = 22
    for i in range(n + 1):
        t = i / n
        a = math.radians(-90 - span + 2 * span * t) if False else math.radians(270 - span - 30 + (2 * span + 60) * t)
        rad = e1 * math.cos(a) + e2 * math.sin(a)
        w = 0.25 + (2.9 if v == 'A' else 3.4) * math.sin(math.pi * t) ** 1.3
        cc = c0 + rad * (R - w / 2)
        secs.append([cc + rad * (w / 2) * math.cos(b) + nrm * 0.45 * math.sin(b) for b in np.linspace(0, 2 * math.pi, 7)[:-1]])
    out.append(K.loft('crescent', 'shield', 'pl', secs, cap0='flat', cap1='flat'))
    # 外の縁の金の線
    rim = []
    for i in range(n + 1):
        t = i / n
        a = math.radians(270 - span - 30 + (2 * span + 60) * t)
        rad = e1 * math.cos(a) + e2 * math.sin(a)
        rim.append(c0 + rad * (R + 0.05) - nrm * 0.15)
    out.append(K.tube('rim', 'shield', 'gd', rim, 0.42, 4))
    return out


def lance(k):
    v = k['v']
    pv = PIV['lance']
    back = P(6.6, 20.8, 9.5)
    d = pv - back
    d /= np.linalg.norm(d)
    L = 17.0 if v == 'A' else 19.0
    front = pv + d * L
    out = [K.blob('grip', 'lance', 'gd', pv, [0.9, 0.9, 0.9], 6, 3), K.tube('grip_axle', 'lance', 'gd', [pv + P(-1.5, 0, 0), pv + P(1.5, 0, 0)], [0.7, 0.7], 6)]
    out.append(K.tube('shaft', 'lance', 'wd', [back, pv, front], [0.5, 0.45, 0.42], 6))
    out.append(K.blob('pommel', 'lance', 'gd', back, [0.75, 0.75, 0.75], 6, 3))
    # 鍔（手の前の円錐）
    u = np.cross(d, UX)
    u /= np.linalg.norm(u)
    w = np.cross(d, u)
    vc = pv + d * 1.6

    def ring(c, r, m=10):
        return [c + (u * math.cos(t) + w * math.sin(t)) * r for t in np.linspace(0, 2 * math.pi, m + 1)[:-1]]
    vr = 1.8 if v == 'A' else 2.3
    out.append(K.loft('vamplate', 'lance', 'gd', [ring(vc, 0.6), ring(vc + d * 0.9, vr * 0.7), ring(vc + d * 1.6, vr)], cap0='flat', cap1='flat'))
    # 穂先: 4 面の葉の形
    hl = 6.0 if v == 'A' else 7.5
    out.append(K.loft('socket', 'lance', 'gd', [ring(front - d * 0.6, 0.62, 8), ring(front + d * 0.6, 0.62, 8)]))
    out.append(K.tube('head', 'lance', 'gd', [front + d * 0.4, front + d * hl * 0.35, front + d * hl], [0.6, 1.45 if v == 'A' else 1.7, 0.0], 4, tip1=True))
    # 穂先の下の羽の房
    b = front - d * 0.2
    out.append(K.tube('tassel', 'lance', 'fe', [b - w * 0.3, b - w * 2.0 - d * 0.6, b - w * 3.6 - d * 1.6], [0.7, 0.9, 0.0], 4, flat=0.2, up=UX, tip1=True))
    return out


def legs(k):
    out = []
    for bone in ('leg_l', 'leg_r'):
        pv = PIV[bone]
        s = 1 if pv[0] > 0 else -1
        sd = bone[-1]
        kn = P(s * 2.3, 8.6, -0.7)
        an = P(s * 2.5, 2.2, 0.0)
        out.append(K.blob('hip_' + sd, bone, 'ud', pv + P(0, -0.2, 0), [1.5, 1.5, 1.5], 7, 3))
        out.append(K.tube('thigh_' + sd, bone, 'ud', [pv, kn], [1.25, 1.05], 6))
        out.append(K.blob('knee_' + sd, bone, 'gd', kn + P(0, 0, -0.3), [1.25, 1.2, 1.2], 7, 3))
        out.append(K.tube('greave_' + sd, bone, 'pl', [kn + P(0, -0.5, 0.1), P(s * 2.45, 5.0, -0.1), an], [1.3, 1.25, 1.0], 7))
        out.append(K.tube('sabaton_' + sd, bone, 'gd', [an + P(0, -0.6, 1.0), an + P(0, -1.2, -1.2), an + P(0, -1.6, -3.6)], [1.2, 1.1, 0.0], 6, flat=0.6, up=UX, tip1=True))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return body(k) + head(k) + mantle(k) + arms(k) + shield(k) + lance(k) + legs(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 羽の外套の番兵（ラフ）', 'B': 'B 外套を長く、飾りと盾を大きく、肩に羽', 'C': 'C B に尖り兜と翼に畳んだ外套'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', -35, 15)]
    W, H = 300, 330
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('ABC'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 6.0, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/plume_warden_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='plume_warden')
        print('parts', len(F), 'tris', tri_count(F))
