# -*- coding: utf-8 -*-
"""戻し手 rewinder のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/rwnd_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/rwnd_gen.py bb <案> <出力.bbmodel>
モチーフ（rewinder_final.py）: 終章「雲海」の炉の島の主。前の灰炉の最後の鍛冶頭の影。槌の打ち下ろし・薙ぎ・燃える足跡（どれも巻き戻ってもう一度）。
プレイヤーの 1.5 倍の背の、ひょろ長い猫背の鍛冶頭。前は -Z、左（arm_l・火箸）は -X。膝まで届く長い腕（左に火箸、右に頭が前後に長い大槌）。
白い長い髭と編んだ先、革の帽子に押し上げた眼鏡。革の前掛けと後ろに割れた裾。右肩だけ鉄の肩当て。
背に浮く割れた金の歯車の輪（骨 wheel、Z で回る。上の左が欠ける）と、輪に噛む大小の歯車（骨 sw_gear0・1）。
関節: 輪は軸を背の瘤へ差す。歯車は歯を輪の歯に重ねる。腕・脚・首の根は支点を中心にした玉。火箸と槌は握りの玉と大きな手。
材質: cl 灰の雲の体 / lt 深い灰青の革 / wh 雲の白の髭 / gd 淡い金 / ir 灰青の鉄 / gl 輪の目盛り（絵で光らせる）。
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
SKEL = json.loads((ROOT / 'tools/sources/rewinder_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 26, 0)
PICK_V = 'B'
STAGE = 0
UX = (1, 0, 0)
UZ = (0, 0, 1)


# 敵の武器（受け口の骨の形）は体と別のメッシュにする（lordmesh install → install_lowpoly.py --split。LowPolyGeoRenderer の OwnWeaponLayer が描く）
SPLIT = ('tongs', 'hammer',)


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}
WC = PIV['wheel']
GAP = (100.0, 148.0)  # 輪の欠け（度、+X から反時計回り。後ろから見て上の左 = -X 側）


def ell(y, rx, rz, cz=0.0, n=12, cx=0.0):
    return [P(cx + rx * math.sin(2 * math.pi * i / n), y, cz - rz * math.cos(2 * math.pi * i / n)) for i in range(n)]


def ring_dims(v):
    return (10.0, 1.4, 0.9) if v == 'A' else (11.0, 1.6, 1.0)  # 半径・幅（径方向の半分）・厚み（z の半分）


def body(k):
    v = k['v']
    out = []
    out.append(K.loft('torso', 'body', 'cl', [ell(23.0, 3.4, 2.4, 0.4), ell(30.0, 3.6, 2.6, 0.2), ell(36.0, 4.4, 3.0, -0.6),
                                             ell(41.0, 5.4, 3.4, -1.4), ell(44.6, 4.8, 3.0, -1.7), ell(46.8, 2.4, 2.2, -1.8)]))
    # 肩の横木（腕の支点を胴の中に収める。大きく振る腕でも付け根が抜けない）
    out.append(K.blob('yoke', 'body', 'cl', P(0, 44.0, -0.2), [7.6, 2.8, 3.0], 10, 4))
    out.append(K.blob('hump', 'body', 'cl', P(0, 41.4, 2.8), [4.8, 4.6, 3.8], 9, 4))
    # 前掛け（胸から膝へ）・後ろに割れた裾
    out.append(K.tube('apron', 'body', 'lt', [P(0, 41.0, -4.2), P(0, 28.0, -3.4), P(0, 12.0, -4.4)], [3.6, 3.9, 4.3], 4, flat=0.1, up=UX))
    for s in (1, -1):
        out.append(K.tube('tail_' + ('l' if s < 0 else 'r'), 'body', 'lt', [P(s * 1.8, 27.0, 1.6), P(s * 2.6, 18.0, 3.4), P(s * 3.4, 10.0, 4.6)], [2.2, 2.3, 2.0], 4, flat=0.12, up=UX))
    out.append(K.loft('belt', 'body', 'lt', [ell(26.0, 3.75, 2.75, 0.35), ell(27.6, 3.7, 2.7, 0.3)]))
    out.append(K.blob('buckle', 'body', 'gd', P(0, 26.8, -2.6), [1.1, 1.0, 0.5], 6, 3))
    if v == 'C':  # 前掛けの道具袋
        for s in (1, -1):
            out.append(K.blob('pouch_' + ('l' if s < 0 else 'r'), 'body', 'lt', P(s * 2.4, 22.0, -4.6), [1.3, 1.6, 0.8], 7, 3))
    return out


def head(k):
    v = k['v']
    pv = PIV['head']
    out = [K.tube('neck', 'head', 'cl', [pv + P(0, -2.0, 1.2), pv + P(0, 1.4, -1.0)], [1.6, 1.4], 6)]
    hc = P(0, 50.2, -3.4)
    out.append(K.blob('skull', 'head', 'cl', hc, [2.7, 3.0, 2.8], 9, 5))
    out.append(K.tube('nose', 'head', 'cl', [hc + P(0, 0.2, -2.4), hc + P(0, -1.2, -4.0)], [0.8, 0.4], 5))
    out.append(K.tube('brow', 'head', 'cl', [hc + P(-2.0, 1.2, -1.8), hc + P(0, 1.4, -2.7), hc + P(2.0, 1.2, -1.8)], [0.7, 0.8, 0.7], 5))
    # 革の帽子と押し上げた眼鏡
    out.append(K.blob('cap', 'head', 'lt', hc + P(0, 1.8, 0.2), [3.0, 2.0, 3.1], 9, 4, fn=lambda p, d: P(p[0], max(p[1], hc[1] + 1.2), p[2])))
    out.append(K.loft('cap_band', 'head', 'lt', [ell(hc[1] + 1.1, 3.05, 3.15, hc[2] + 0.2, 14), ell(hc[1] + 1.9, 3.05, 3.15, hc[2] + 0.2, 14)]))
    for s in (1, -1):
        c = hc + P(s * 1.3, 2.4, -2.7)
        ring = [c + P(0.75 * math.cos(t), 0.75 * math.sin(t), 0) for t in np.linspace(0, 2 * math.pi, 11)]
        out.append(K.tube('goggle_' + ('l' if s < 0 else 'r'), 'head', 'gd', ring, 0.26, 4))
    # 白い長い髭（編んだ先）
    L = 1.0 if v == 'A' else 1.2
    b0 = hc + P(0, -2.0, -2.2)
    out.append(K.tube('beard', 'head', 'wh', [b0 + P(0, 1.0, 0.6), b0, b0 + P(0, -5.0 * L, -0.8), b0 + P(0, -9.0 * L, -0.6)], [2.4, 2.6, 2.0, 1.0], 6, flat=0.55, up=UX))
    nb = 1 if v == 'A' else 2
    for j in range(nb):
        x = 0.0 if nb == 1 else (j - 0.5) * 1.4
        t0 = b0 + P(x, -8.6 * L, -0.6)
        out.append(K.tube('braid%d' % j, 'head', 'wh', [t0, t0 + P(x * 0.3, -3.0 * L, 0.2), t0 + P(x * 0.5, -5.6 * L, 0.6)], [0.75, 0.6, 0.0], 5, tip1=True))
        out.append(K.loft('braid_band%d' % j, 'head', 'gd', [ell(t0[1] - 2.2 * L, 0.72, 0.72, t0[2] + 0.1, 8, t0[0] + x * 0.2), ell(t0[1] - 1.4 * L, 0.72, 0.72, t0[2] + 0.1, 8, t0[0] + x * 0.2)]))
    for s in (1, -1):  # 口ひげ
        out.append(K.tube('mous_' + ('l' if s < 0 else 'r'), 'head', 'wh', [hc + P(0, -1.0, -2.9), hc + P(s * 1.8, -1.6, -2.6), hc + P(s * 2.6, -3.0, -2.0)], [0.6, 0.55, 0.0], 5, tip1=True))
    return out


def arms(k):
    v = k['v']
    out = []
    for bone, s in (('arm_l', -1), ('arm_r', 1)):
        pv = PIV[bone]
        sd = bone[-1]
        hd = PIV['tongs' if s < 0 else 'hammer']
        el = P(s * 7.6, 33.0, -1.4)
        out.append(K.blob('shoulder_' + sd, bone, 'cl', pv, [2.5, 2.4, 2.4], 7, 3))
        out.append(K.blob('shcore_' + sd, bone, 'cl', pv, [1.2, 1.2, 1.2], 6, 3))
        out.append(K.tube('upper_' + sd, bone, 'cl', [pv, el], [1.4, 1.2], 6))
        out.append(K.blob('elbow_' + sd, bone, 'cl', el, [1.2, 1.2, 1.2], 6, 3))
        out.append(K.tube('fore_' + sd, bone, 'cl', [el, hd + P(0, 2.6, 0.5)], [1.15, 1.0], 6))
        out.append(K.tube('glove_' + sd, bone, 'lt', [hd + P(0, 4.6, 0.8), hd + P(0, 1.4, 0.2)], [1.45, 1.6], 6))
        out.append(K.blob('hand_' + sd, bone, 'lt', hd, [1.7, 1.8, 1.7], 7, 3))
        if s > 0:  # 右肩だけ鉄の肩当て（2 段）
            tilt = lambda p, d, x0=pv[0]: P(p[0], p[1] - 0.4 * max(0.0, p[0] - x0), p[2])
            out.append(K.blob('pauldron', bone, 'ir', pv + P(1.4, 1.2, 0), [2.6, 1.3, 2.7], 9, 4, fn=tilt))
            out.append(K.blob('pauldron2', bone, 'ir', pv + P(2.0, -0.4, 0), [2.2, 0.9, 2.4], 8, 3, fn=tilt))
    return out


def tongs(k):
    pv = PIV['tongs']
    out = [K.blob('tg_grip', 'tongs', 'ir', pv, [0.8, 0.8, 0.8], 6, 3), K.tube('tg_axle', 'tongs', 'ir', [pv + P(-1.4, 0, 0), pv + P(1.4, 0, 0)], [0.55, 0.55], 6)]
    hinge = pv + P(0, -9.0, -0.4)
    for s in (1, -1):
        out.append(K.tube('tg_rod%d' % (s > 0), 'tongs', 'ir', [pv + P(0, 0.8, s * 0.5), hinge + P(0, 0, s * 0.35), hinge + P(0, -7.0, s * 1.4), hinge + P(0, -8.4, s * 0.5)], [0.42, 0.42, 0.42, 0.35], 4))
    out.append(K.blob('tg_hinge', 'tongs', 'ir', hinge, [0.75, 0.75, 0.75], 6, 3))
    return out


def hammer(k):
    v = k['v']
    pv = PIV['hammer']
    out = [K.blob('hm_grip', 'hammer', 'ir', pv, [0.8, 0.8, 0.8], 6, 3), K.tube('hm_axle', 'hammer', 'ir', [pv + P(-1.4, 0, 0), pv + P(1.4, 0, 0)], [0.55, 0.55], 6)]
    S = 1.0 if v == 'A' else 1.2
    hy = pv[1] - 13.0
    out.append(K.tube('hm_haft', 'hammer', 'lt', [pv + P(0, 2.4, 0), pv + P(0, -6.0, -0.1), P(pv[0], hy, pv[2] - 0.2)], [0.55, 0.55, 0.6], 6))
    # 頭: 前後に長い（前は平たい打ち面、後ろは細い）
    hz = pv[2] - 0.2
    out.append(K.tube('hm_head', 'hammer', 'ir', [P(pv[0], hy, hz - 6.0 * S), P(pv[0], hy, hz - 2.0 * S), P(pv[0], hy, hz + 2.0 * S), P(pv[0], hy, hz + 5.0 * S)],
                      [2.2 * S, 2.3 * S, 2.0 * S, 1.0 * S], 4, phase=math.pi / 4))
    for j, z in enumerate((-4.2 * S, 0.6 * S)):
        out.append(K.tube('hm_band%d' % j, 'hammer', 'gd', [P(pv[0], hy, hz + z - 0.4), P(pv[0], hy, hz + z + 0.4)], [2.55 * S, 2.55 * S], 4, phase=math.pi / 4))
    return out


def wheel(k):
    v = k['v']
    R, w, th = ring_dims(v)
    out = [K.tube('axle', 'wheel', 'gd', [WC + P(0, 0, -4.0), WC + P(0, 0, 0.8)], [1.3, 1.3], 8), K.blob('hub', 'wheel', 'gd', WC + P(0, 0, 0.4), [1.8, 1.8, 0.9], 8, 3)]

    def arc_secs(a0, a1, rr, ww, tt):
        secs = []
        for a in np.linspace(a0, a1, max(3, int((a1 - a0) / 8)) + 1):
            r = math.radians(a)
            rad = P(math.cos(r), math.sin(r), 0)
            c = WC + rad * rr
            secs.append([c + rad * ww + P(0, 0, tt), c - rad * ww + P(0, 0, tt), c - rad * ww - P(0, 0, tt), c + rad * ww - P(0, 0, tt)])
        return secs
    a0, a1 = GAP[1], GAP[0] + 360
    out.append(K.loft('ring', 'wheel', 'gd', arc_secs(a0, a1, R, w, th), cap0='flat', cap1='flat'))
    if v == 'C':  # 内の細い輪
        out.append(K.loft('ring_in', 'wheel', 'gd', arc_secs(a0 + 10, a1 - 10, R - 3.4, 0.45, 0.5), cap0='flat', cap1='flat'))
    # 外の歯
    for j, a in enumerate(np.arange(a0 + 6, a1 - 3, 15)):
        r = math.radians(a)
        rad = P(math.cos(r), math.sin(r), 0)
        tan = P(-math.sin(r), math.cos(r), 0)
        out.append(K.tube('rtooth%d' % j, 'wheel', 'gd', [WC + rad * (R + w - 0.4), WC + rad * (R + w + 1.1)], [0.75, 0.55], 4, flat=th / 0.75 * 0.9, up=tuple(tan), phase=math.pi / 4))
    # 歯車の腕木と軸受け（歯車は自分の支点で回るので、芯を軸受けに差す）
    for j, bone in enumerate(('sw_gear0', 'sw_gear1')):
        gp = PIV[bone].copy()
        gp[2] = WC[2]
        dr = (gp - WC) / np.linalg.norm(gp - WC)
        out.append(K.tube('bracket%d' % j, 'wheel', 'gd', [WC + dr * (R - 0.4) + P(0, 0, th + 0.3), gp + P(0, 0, th + 0.9)], [0.6, 0.6], 5))
        out.append(K.tube('boss%d' % j, 'wheel', 'gd', [gp + P(0, 0, -2.0), gp + P(0, 0, th + 1.3)], [1.9, 1.9], 8))
    # 輻（3 本）
    for j, a in enumerate((30, 200, 290)):
        r = math.radians(a)
        rad = P(math.cos(r), math.sin(r), 0)
        out.append(K.tube('spoke%d' % j, 'wheel', 'gd', [WC + rad * 1.2 + P(0, 0, 0.4), WC + rad * (R - w * 0.5)], [0.5, 0.42], 5))
    return out


def gear(name, bone, c, r, nt, th=0.8):
    out = [K.tube(name + '_disc', bone, 'gd', [c + P(0, 0, -th), c + P(0, 0, th)], [r, r], 12)]
    for j in range(nt):
        a = 2 * math.pi * j / nt
        rad = P(math.cos(a), math.sin(a), 0)
        tan = P(-math.sin(a), math.cos(a), 0)
        out.append(K.tube('%s_t%d' % (name, j), bone, 'gd', [c + rad * (r - 0.3), c + rad * (r + 0.9)], [0.6, 0.45], 4, flat=th / 0.6 * 0.85, up=tuple(tan), phase=math.pi / 4))
    out.append(K.blob(name + '_pin', bone, 'ir', c, [r * 0.35, r * 0.35, th + 0.25], 7, 3))
    return out


def gears(k):
    v = k['v']
    out = []
    for j, (bone, r, nt) in enumerate((('sw_gear0', 3.6, 9), ('sw_gear1', 2.6, 7))):
        c = PIV[bone].copy()
        c[2] = WC[2]
        out += gear('gear%d' % j, bone, c, r * (1.0 if v == 'A' else 1.1), nt)
    return out


def legs(k):
    out = []
    for bone in ('leg_l', 'leg_r'):
        pv = PIV[bone]
        s = 1 if pv[0] > 0 else -1
        sd = bone[-1]
        kn = P(s * 2.6, 12.0, -0.8)
        an = P(s * 2.8, 2.4, 0.2)
        out.append(K.blob('hip_' + sd, bone, 'cl', pv + P(0, -0.4, 0), [1.8, 1.8, 1.8], 7, 3))
        out.append(K.tube('thigh_' + sd, bone, 'cl', [pv, kn], [1.5, 1.2], 6))
        out.append(K.blob('knee_' + sd, bone, 'cl', kn, [1.2, 1.2, 1.2], 6, 3))
        out.append(K.tube('shin_' + sd, bone, 'cl', [kn, an + P(0, 2.0, 0)], [1.15, 1.0], 6))
        out.append(K.tube('boot_' + sd, bone, 'lt', [an + P(0, 3.4, 0.4), an + P(0, -0.4, 0.2)], [1.45, 1.55], 7))
        out.append(K.blob('foot_' + sd, bone, 'lt', an + P(0, -1.0, -1.4), [1.6, 1.3, 2.8], 8, 3, fn=lambda p, d: P(p[0], max(p[1], 0.0), p[2])))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return body(k) + head(k) + arms(k) + tongs(k) + hammer(k) + wheel(k) + gears(k) + legs(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 猫背の鍛冶頭と割れた輪（ラフ）', 'B': 'B 輪と槌を大きく、髭の編み 2 本', 'C': 'C B に内の細い輪と前掛けの袋'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('後ろ斜め', 145, 12)]
    W, H = 300, 330
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('ABC'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 5.4, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/rewinder_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='rewinder')
        print('parts', len(F), 'tris', tri_count(F))
