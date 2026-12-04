# -*- coding: utf-8 -*-
"""雷獣 raiju のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/rjmb_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/rjmb_gen.py bb <案> <出力.bbmodel>
モチーフ（tools/models/mob/raiju_final.py）: 嵐の上の中ボス。稲妻と落ちてくる狼に近い四足の獣。頭は +Z、左は +X。
肩が高く頭が低い前のめり。厚い胸と肩の瘤・頬の白い毛の房・重い眉・長い鼻面と白い牙と爪。
背の鬣（骨 mane）は首から腰まで稲妻の棘の板（光る）、肩で一番高い。その上に浮く稲光の欠片 2 つ。尾は 3 節の折れ線で先に光る稲妻の板。
左右非対称: 左（+X）の角は長く後ろへ反り、右の角は折れて短い。右の目に古い雷の傷（絵）。
関節: 胸は胴に深く重ね、首は胸に差し、脚の根と尾の根は支点を中心にした玉を胴・胸に埋める。
材質: fr 暗い灰青の毛 / pf 青白い毛 / bn 骨の白（牙・爪）/ hn 黒鉄の角 / mo 口の中 / gl 稲妻の光。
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
SKEL = json.loads((ROOT / 'tools/sources/raiju_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 24, -6)
PICK_V = 'C'
STAGE = 0
UX = (1, 0, 0)
UZ = (0, 0, 1)


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def zs(z, cy, rx, ry, n=12, cx=0.0, flatb=0.0):
    """z の面の楕円（z が増える向きに並べると外向きの面になる）。flatb: 腹を平らにする割合。"""
    out = []
    for i in range(n):
        t = 2 * math.pi * i / n
        y = math.cos(t)
        if flatb and y < 0:
            y *= (1 - flatb)
        out.append(P(cx + rx * math.sin(t), cy + ry * y, z))
    return out


def body(k):
    v = k['v']
    out = []
    # 腰から胴: 尻（尾の根を受ける）→ 腰の張り → 細い胴 → 胸へ深く重ねる
    out.append(K.loft('torso', 'body', 'fr', [zs(-32, 25.5, 3.6, 3.8), zs(-27, 25.0, 7.0, 7.2), zs(-20, 24.4, 8.6, 9.0), zs(-12, 24.6, 8.2, 9.0, flatb=0.2),
                                             zs(-4, 25.4, 7.6, 8.8, flatb=0.25), zs(4, 26.4, 8.2, 9.6, flatb=0.2), zs(10, 27.2, 8.8, 10.2)], cap0='flat', cap1='flat'))
    return out


def chest(k):
    v = k['v']
    h = 1.0 if v == 'A' else 1.18  # 肩の瘤の高さ
    out = []
    out.append(K.loft('chest', 'chest', 'fr', [zs(3, 26.8, 7.4, 8.8), zs(9, 27.6 + 0.8 * h, 9.0, 10.6 * h), zs(15, 28.4 + 1.4 * h, 9.8, 11.6 * h),
                                              zs(21, 29.4 + 1.2 * h, 9.0, 10.6 * h), zs(26, 31.0, 6.6, 7.6), zs(31, 33.0, 4.8, 5.2)], cap0='flat', cap1='flat'))
    # 胸の前の青白い毛の房（下へ垂れる）
    for j, x in enumerate((-3.0, 0.0, 3.0)):
        b = P(x, 20.0, 22.5 - abs(x) * 0.4)
        out.append(K.tube('ruff%d' % j, 'chest', 'pf', [b + P(0, 2.5, -1.4), b, b + P(x * 0.15, -3.4, 0.8)], [2.0, 1.8, 0.0], 5, tip1=True))
    return out


def head(k):
    v = k['v']
    pv = PIV['head']
    out = [K.tube('neck', 'head', 'fr', [P(0, 31.0, 24.0), P(0, 34.0, 29.0), pv + P(0, 0.4, 2.0)], [5.0, 4.6, 4.2], 8)]
    sk = P(0, 37.2, 34.0)
    out.append(K.blob('cranium', 'head', 'fr', sk, [4.6, 4.0, 4.8], 9, 5))
    out.append(K.tube('muzzle', 'head', 'fr', [sk + P(0, -0.6, 1.6), sk + P(0, -1.4, 6.4), sk + P(0, -2.4, 11.2)], [3.4, 2.9, 2.2], 8))
    out.append(K.blob('nose', 'head', 'hn', sk + P(0, -2.2, 11.4), [1.5, 1.1, 1.0], 6, 3))
    # 重い眉
    for s in (1, -1):
        out.append(K.tube('brow_' + ('l' if s > 0 else 'r'), 'head', 'fr', [sk + P(s * 0.6, 2.0, 3.6), sk + P(s * 3.0, 2.4, 3.0), sk + P(s * 4.8, 1.6, 1.4)], [1.3, 1.4, 0.9], 5))
        # 頬の白い毛の房（後ろ外へ）
        c = sk + P(s * 4.0, -1.8, 0.6)
        for j in range(3):
            out.append(K.tube('cheek%d_%s' % (j, 'l' if s > 0 else 'r'), 'head', 'pf', [c + P(-s * 0.8, 0.6 * j - 0.6, 0.6), c + P(s * (2.2 + 0.6 * j), 0.9 * j - 1.6, -3.0 - j)],
                              [1.4, 0.0], 5, tip1=True))
        # 上の大きな牙
        out.append(K.tube('fang_' + ('l' if s > 0 else 'r'), 'head', 'bn', [sk + P(s * 1.6, -3.4, 9.0), sk + P(s * 1.8, -6.6, 9.6)], [0.75, 0.0], 5, tip1=True))
    # 角: 左は長く後ろへ反る、右は折れて短い
    L = 1.0 if v == 'A' else 1.25
    out.append(K.tube('horn_l', 'head', 'hn', [sk + P(2.6, 2.4, 0.6), sk + P(4.6, 5.6 * L, -2.0), sk + P(6.4, 7.0 * L, -7.0 * L), sk + P(6.8, 6.4 * L, -12.0 * L)], [1.4, 1.1, 0.7, 0.0], 6, tip1=True))
    out.append(K.tube('horn_r', 'head', 'hn', [sk + P(-2.6, 2.4, 0.6), sk + P(-4.2, 4.6, -1.4), sk + P(-5.0, 5.4, -2.6)], [1.4, 1.15, 1.0], 6))
    return out


def jaw(k):
    pv = PIV['jaw']
    out = [K.blob('jaw_root', 'jaw', 'fr', pv, [2.2, 1.6, 2.2], 7, 3)]
    out.append(K.tube('jaw_bone', 'jaw', 'fr', [pv + P(0, -0.8, -1.4), pv + P(0, -2.2, 3.0), pv + P(0, -3.0, 7.6)], [2.6, 2.2, 1.6], 7, flat=0.7, up=(0, 1, 0)))
    out.append(K.tube('tongue', 'jaw', 'mo', [pv + P(0, -1.6, 0.0), pv + P(0, -2.0, 6.0)], [1.4, 1.0], 5, flat=0.5, up=(0, 1, 0)))
    for s in (1, -1):
        out.append(K.tube('lfang_' + ('l' if s > 0 else 'r'), 'jaw', 'bn', [pv + P(s * 1.3, -2.4, 6.2), pv + P(s * 1.4, -0.2, 6.6)], [0.55, 0.0], 5, tip1=True))
    return out


def zig_plate(name, bone, base, H, w, lean, n_zig=2):
    """縦の稲妻の板（x に薄い）。base から上へ、z に折れながら。"""
    pts = [base]
    for i in range(1, n_zig * 2 + 1):
        t = i / (n_zig * 2)
        pts.append(base + P(0, H * t, lean * t + (1.2 if i % 2 else -1.2) * (1 - t)))
    rad = [w] + [w * (1 - 0.8 * i / (len(pts) - 1)) for i in range(1, len(pts) - 1)] + [0.0]
    return K.tube(name, bone, 'gl', pts, rad, 4, flat=0.22, up=UZ, tip1=True)


def mane(k):
    v = k['v']
    out = []
    # 背の線（胸と胴の上の高さ）に沿って棘の板を並べる（根は毛の中へ 2 沈める）
    S = 1.0 if v == 'A' else 1.3
    zl = np.linspace(26, -18, 11 if v != 'C' else 14)
    for j, z in enumerate(zl):
        top = np.interp(z, [-20, -12, -4, 4, 9, 15, 21, 26], [32.0, 32.2, 32.4, 34.4, 38.8, 41.6 if v == 'A' else 43.2, 40.0, 37.6])
        H = (3.4 + 5.0 * math.exp(-((z - 15) / 9.0) ** 2)) * S
        out.append(zig_plate('spike%d' % j, 'mane', P(0, top - 2.2, z), H + 2.2, 2.2 * S if v != 'C' else 2.6, -2.6 * S))
    # 浮く稲光の欠片
    nf = 2 if v != 'C' else 4
    for j in range(nf):
        c = P(0, 54.0 + 2 * j, 14.0 - 6 * j) if v != 'A' else P(0, 50.0 + 2 * j, 14.0 - 6 * j)
        if v == 'C':
            c = P((1 if j % 2 else -1) * 3.0, 52.0 + 1.5 * j, 18.0 - 5 * j)
        out.append(K.tube('shard%d' % j, 'mane', 'gl', [c + P(0, 4.8, 1.2), c + P(0, 0.8, -1.6), c + P(0, -0.4, 1.6), c + P(0, -4.8, -0.8)], [0.0, 2.0, 2.0, 0.0], 4, flat=0.25, up=UZ, tip0=True, tip1=True))
    return out


def legs(k):
    v = k['v']
    out = []
    P2 = 1.0 if v == 'A' else 1.15
    for side in ('l', 'r'):
        s = 1 if side == 'l' else -1
        # 前脚
        b = 'leg_f' + side
        pv = PIV[b]
        lo = PIV[b + '_lo']
        out.append(K.blob('shoulder_' + side, b, 'fr', pv + P(-s * 1.0, 1.0, -0.6), [3.6, 5.6, 4.4], 8, 4))
        out.append(K.tube('upper_f' + side, b, 'fr', [pv, lo + P(0, 0.6, -0.6)], [4.4, 3.4], 7))
        out.append(K.blob('elbow_f' + side, b, 'fr', lo + P(0, 0.4, -0.6), [3.3, 3.3, 3.3], 7, 3))
        b2 = b + '_lo'
        wr = P(lo[0] + s * 0.3, 4.2, lo[2] + 1.6)
        out.append(K.blob('fknob_' + side, b2, 'fr', lo, [2.8, 2.8, 2.8], 7, 3))
        out.append(K.tube('fore_f' + side, b2, 'fr', [lo, wr], [3.0, 2.4], 7))
        out.append(K.tube('fstripe_' + side, b2, 'pf', [lo + P(0, -3.0, 1.9), wr + P(0, 1.0, 1.5)], [0.9, 0.0], 4, tip1=True))
        paw = P(wr[0], 2.2, wr[2] + 1.6)
        out.append(K.blob('fpaw_' + side, b2, 'fr', paw, [2.8 * P2, 2.4, 3.4 * P2], 8, 4, fn=lambda p, d: P(p[0], max(p[1], 0.0), p[2])))
        for c in range(3):
            x = (c - 1) * 1.5 * P2
            out.append(K.tube('fclaw%d_%s' % (c, side), b2, 'bn', [paw + P(x, 0.2, 2.2 * P2), paw + P(x * 1.1, -0.6, 4.4 * P2)], [0.55, 0.0], 4, tip1=True))
        # 後ろ脚
        b = 'leg_b' + side
        pv = PIV[b]
        lo = PIV[b + '_lo']
        out.append(K.blob('haunch_' + side, b, 'fr', pv + P(-s * 0.8, 0.4, 0.4), [3.6, 6.2, 6.0], 8, 4))
        out.append(K.tube('thigh_' + side, b, 'fr', [pv, lo + P(0, 0.6, 0)], [4.6, 3.4], 7))
        out.append(K.blob('stifle_' + side, b, 'fr', lo + P(0, 0.4, 0.2), [3.3, 3.3, 3.3], 7, 3))
        b2 = b + '_lo'
        hk = P(lo[0] + s * 0.2, 6.2, lo[2] - 5.2)
        out.append(K.blob('bknob_' + side, b2, 'fr', lo, [2.8, 2.8, 2.8], 7, 3))
        out.append(K.tube('shank_' + side, b2, 'fr', [lo, hk], [2.9, 2.2], 7))
        out.append(K.blob('hock_' + side, b2, 'fr', hk, [2.2, 2.2, 2.2], 6, 3))
        paw = P(hk[0], 2.2, hk[2] + 3.0)
        out.append(K.tube('meta_' + side, b2, 'fr', [hk, paw + P(0, 0.6, -0.8)], [2.1, 2.0], 6))
        out.append(K.blob('bpaw_' + side, b2, 'fr', paw, [2.7 * P2, 2.3, 3.2 * P2], 8, 4, fn=lambda p, d: P(p[0], max(p[1], 0.0), p[2])))
        for c in range(3):
            x = (c - 1) * 1.4 * P2
            out.append(K.tube('bclaw%d_%s' % (c, side), b2, 'bn', [paw + P(x, 0.2, 2.0 * P2), paw + P(x * 1.1, -0.6, 3.8 * P2)], [0.5, 0.0], 4, tip1=True))
    return out


def tail(k):
    v = k['v']
    out = []
    t1, t2, t3 = PIV['tail'], PIV['tail_2'], PIV['tail_3']
    out.append(K.blob('tail_root', 'tail', 'fr', t1, [2.8, 2.8, 2.8], 7, 3))
    out.append(K.tube('tail1', 'tail', 'fr', [t1, P(3.2, 28.6, -38.0), t2], [2.6, 2.2, 1.9], 7))
    out.append(K.blob('tail2_root', 'tail_2', 'fr', t2, [1.9, 1.9, 1.9], 6, 3))
    out.append(K.tube('tail2', 'tail_2', 'fr', [t2, P(-3.4, 29.6, -54.0), t3], [1.9, 1.6, 1.4], 7))
    out.append(K.blob('tail3_root', 'tail_3', 'fr', t3, [1.4, 1.4, 1.4], 6, 3))
    # 先の稲妻の板（縦、折れ線）
    S = 1.0 if v == 'A' else 1.3
    pts = [t3, t3 + P(0, 3.4 * S, -4.0 * S), t3 + P(0, 1.4 * S, -7.0 * S), t3 + P(0, 6.0 * S, -11.0 * S), t3 + P(0, 4.0 * S, -14.0 * S), t3 + P(0, 9.6 * S, -18.0 * S)]
    out.append(K.tube('tail_bolt', 'tail_3', 'gl', pts, [1.2, 2.2 * S, 2.0 * S, 1.8 * S, 1.4 * S, 0.0], 4, flat=0.22, up=UX, tip1=True))
    if v == 'C':
        out.append(K.tube('tail_bolt2', 'tail_3', 'gl', [t3 + P(0, 1.4 * S, -7.0 * S), t3 + P(0, -2.0 * S, -11.0 * S), t3 + P(0, -1.0 * S, -14.5 * S)], [1.2, 1.0, 0.0], 4, flat=0.22, up=UX, tip1=True))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return body(k) + chest(k) + head(k) + jaw(k) + mane(k) + legs(k) + tail(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 稲妻の狼（ラフ）', 'B': 'B 肩の瘤と鬣の棘を高く、角と爪を大きく', 'C': 'C B に鬣の棘を密に、浮く欠片 4 つ、尾の先を二股'}


def sil_sheet(out):
    views = [('前', 180, 5), ('横', 90, 5), ('斜め', 145, 15)]
    W, H = 320, 300
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('ABC'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 3.0, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/raiju_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='raiju')
        print('parts', len(F), 'tris', tri_count(F))
