# -*- coding: utf-8 -*-
"""雷狼 thunder_wolf のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/thwf_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/thwf_gen.py bb <案> <出力.bbmodel>
モチーフ（thunder_wolf_final.py）: 嵐の高地の夜に群れで走る、帯電した毛の狼。群れの一頭が吠えると雷が落ちる。前は -Z、左は +X。
肩が高く腰が低い前のめりの構え・深い胸・長い鼻づらと大きな立ち耳・首から肩へ逆立つギザギザの鬣（先が光る）・
頬の毛の房・節ごとに角度を変えた脚と白い大きな爪・後ろ下へ流れる太い尾（先は稲妻の形に折れる）。
関節: 頭の根の玉は胸の前の中、顎の根は頭の中、耳の根は頭の中、脚の根の玉は胴の中、尾の根は腰の中。
材質: fu 青みの灰の毛 / lt 灰白（胸・腹・頬）/ bn 骨の白（爪・牙）/ dk 黒い鞍と鼻 / mn 鬣（先は絵で光る）。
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
SKEL = json.loads((ROOT / 'tools/sources/thunder_wolf_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 12, 0)
PICK_V = 'D'
STAGE = 0
UX = np.array((1.0, 0.0, 0.0))
UY = np.array((0.0, 1.0, 0.0))
UZ = np.array((0.0, 0.0, 1.0))


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def sec(z, yc, rx, ry, n=10, yb=0.0):
    return [P(rx * math.sin(2 * math.pi * i / n), yc + ry * math.cos(2 * math.pi * i / n) - (yb if math.cos(2 * math.pi * i / n) < 0 else 0.0), z) for i in range(n)]


def body(k):
    v = k['v']
    out = [K.loft('torso', 'body', 'fu', [sec(-9.6, 15.4, 2.6, 3.4), sec(-7.2, 15.0, 4.2, 5.4, yb=0.6), sec(-3.6, 14.8, 4.0, 4.6, yb=0.4),
                                          sec(0.6, 14.6, 3.3, 3.4), sec(4.4, 14.4, 3.4, 3.4), sec(7.0, 14.0, 2.6, 2.8), sec(8.4, 13.8, 1.4, 1.6)])]
    out.append(K.blob('chest', 'body', 'lt', P(0, 11.6, -7.0), [3.0, 2.6, 2.8], 8, 3))
    if v == 'D':
        out += cloud_ruff()
        return out
    # 首から肩へ逆立つ鬣（ギザギザの板を 5 枚、後ろほど低い）
    M = 1.0 if v == 'A' else 1.3
    for j, (z, h, lean) in enumerate(((-10.4, 4.2, -0.6), (-8.6, 5.0, -0.2), (-6.6, 4.6, 0.3), (-4.6, 3.6, 0.6), (-2.6, 2.4, 0.8))):
        for s in (1, -1):
            b = P(s * 1.6, 17.6 - 0.3 * j, z)
            t = b + P(s * 1.4 * M, h * M, lean * M + 0.6)
            out.append(K.tube('mane%d_%s' % (j, 'l' if s > 0 else 'r'), 'body', 'mn', [b + P(-s * 0.6, -1.0, 0), b + (t - b) * 0.5, t], [1.4, 0.9, 0.0], 4,
                              flat=0.3, up=UZ, tip1=True))
        b = P(0, 18.6 - 0.3 * j, z + 0.4)
        out.append(K.tube('crest%d' % j, 'body', 'mn', [b + P(0, -1.2, 0), b + P(0, h * 0.6 * M, 0.5), b + P(0, h * 1.05 * M, 1.0)], [1.3, 0.8, 0.0], 4, flat=0.3, up=UX, tip1=True))
    return out


def head(k):
    v = k['v']
    pv = PIV['head']
    out = [K.blob('neck', 'head', 'fu', pv + P(0, 0.4, 0.4), [2.6, 2.8, 2.4], 8, 3)]
    out.append(K.blob('skull', 'head', 'fu', P(0, 14.6, -11.0), [2.9, 2.8, 3.0], 9, 4))
    out.append(K.tube('muzzle', 'head', 'fu', [P(0, 14.2, -12.4), P(0, 13.8, -15.0), P(0, 13.6, -16.8)], [1.9, 1.5, 1.1], 7))
    out.append(K.blob('nose', 'head', 'dk', P(0, 14.2, -17.0), [0.75, 0.55, 0.5], 6, 3))
    for s in (1, -1):
        sd = 'l' if s > 0 else 'r'
        C = 1.0 if v != 'C' else 1.3
        b = P(s * 2.6, 13.4, -10.4)
        out.append(K.tube('cheek_' + sd, 'head', 'lt', [b + P(-s * 0.8, 0, 0), b + P(s * 0.8 * C, -0.6, 0.6), b + P(s * 1.9 * C, -1.6, 1.4)], [1.4, 0.9, 0.0], 4,
                          flat=0.35, up=UZ, tip1=True))
        out.append(K.tube('fang_u_' + sd, 'head', 'bn', [P(s * 0.8, 13.2, -16.0), P(s * 0.8, 12.2, -16.1)], [0.28, 0.0], 4, tip1=True))
    return out


def jaw(k):
    pv = PIV['jaw']
    out = [K.blob('jk', 'jaw', 'fu', pv + P(0, -0.2, 0.2), [1.3, 0.9, 1.2], 6, 3)]
    out.append(K.tube('jaw', 'jaw', 'lt', [pv + P(0, -0.3, 0.0), pv + P(0, -0.8, -2.6), pv + P(0, -0.9, -4.4)], [1.2, 1.0, 0.7], 6, flat=0.65, up=UY))
    for s in (1, -1):
        out.append(K.tube('fang_d_' + ('l' if s > 0 else 'r'), 'jaw', 'bn', [pv + P(s * 0.6, -0.5, -3.8), pv + P(s * 0.6, 0.5, -3.9)], [0.24, 0.0], 4, tip1=True))
    return out


def ear(k, bone):
    v = k['v']
    pv = PIV[bone]
    s = 1 if pv[0] > 0 else -1
    L = 1.0 if v == 'A' else 1.2
    out = [K.blob('ek_' + bone[-1], bone, 'fu', pv + P(0, -0.4, 0), [1.1, 0.8, 0.9], 6, 3)]
    out.append(K.tube('ear_' + bone[-1], bone, 'fu', [pv, pv + P(s * 0.5, 2.6 * L, 0.5), pv + P(s * 0.8, 5.6 * L, 1.0)], [1.4, 1.0, 0.0], 4, flat=0.45, up=UZ, tip1=True))
    return out


def fore(k, bone):
    pv = PIV[bone]
    s = 1 if pv[0] > 0 else -1
    x = pv[0] + s * 0.6
    el = P(x, 6.8, -6.0)
    wr = P(x, 1.8, -6.6)
    out = [K.blob('fk_' + bone[-1], bone, 'fu', P(x, 11.6, -5.6), [1.9, 2.6, 2.4], 7, 3)]
    out.append(K.tube('fup_' + bone[-1], bone, 'fu', [P(x, 11.0, -5.4), el], [1.6, 1.2], 6))
    out.append(K.tube('flo_' + bone[-1], bone, 'fu', [el, wr], [1.15, 0.9], 6))
    out.append(K.blob('fpaw_' + bone[-1], bone, 'fu', P(x, 0.9, -7.6), [1.3, 0.85, 1.7], 7, 3))
    for j, dx in enumerate((-0.6, 0.0, 0.6)):
        b = P(x + dx, 0.6, -9.0)
        out.append(K.tube('fclaw%d_%s' % (j, bone[-1]), bone, 'bn', [b + P(0, 0.2, 0.6), b + P(0, -0.3, -0.6)], [0.25, 0.0], 4, tip1=True))
    return out


def hind(k, bone):
    pv = PIV[bone]
    s = 1 if pv[0] > 0 else -1
    x = pv[0] + s * 0.8
    st = P(x, 7.0, 3.6)
    hk = P(x, 4.4, 7.6)
    out = [K.blob('hk_' + bone[-1], bone, 'fu', P(x, 11.2, 5.4), [1.9, 3.0, 2.8], 7, 3)]
    out.append(K.tube('hup_' + bone[-1], bone, 'fu', [P(x, 10.6, 5.2), st], [1.8, 1.3], 6))
    out.append(K.tube('hmid_' + bone[-1], bone, 'fu', [st, hk], [1.25, 0.9], 6))
    out.append(K.tube('hlo_' + bone[-1], bone, 'fu', [hk, P(x, 1.2, 7.0)], [0.9, 0.85], 6))
    out.append(K.blob('hpaw_' + bone[-1], bone, 'fu', P(x, 0.8, 6.2), [1.2, 0.8, 1.6], 7, 3))
    for j, dx in enumerate((-0.5, 0.5)):
        b = P(x + dx, 0.5, 4.8)
        out.append(K.tube('hclaw%d_%s' % (j, bone[-1]), bone, 'bn', [b + P(0, 0.2, 0.6), b + P(0, -0.3, -0.5)], [0.22, 0.0], 4, tip1=True))
    return out


def zig(name, bone, base, d, side, n=4, w=0.8):
    """稲妻の折れ線（d の向きへ進みながら side へ交互に折れる）。先は尖る"""
    d = np.asarray(d, float)
    side = np.asarray(side, float)
    pts = [base]
    for i in range(1, n):
        pts.append(base + d * (i / (n - 1)) + side * (0.9 if i % 2 else -0.5) * (1 if i < n - 1 else 0))
    rad = [w * (1 - i / (n - 1)) for i in range(n)]
    return K.tube(name, bone, 'mn', pts, rad, 4, flat=0.35, up=UX if abs(side[0]) < 0.5 else UZ, tip1=True)


def cloud_ruff():
    """D: 首と肩を包む雷雲の襟（丸い塊 8 つ）。雲から稲妻が 3 本、後ろ上へ走る"""
    out = []
    for j, (c, r) in enumerate(((P(0, 18.8, -8.2), [4.2, 3.2, 3.4]), (P(3.4, 16.4, -8.4), [2.8, 3.0, 3.0]), (P(-3.4, 16.4, -8.4), [2.8, 3.0, 3.0]),
                               (P(1.4, 19.4, -4.4), [3.4, 2.6, 3.2]), (P(-1.8, 18.8, -3.4), [2.6, 2.2, 2.6]))):
        out.append(K.blob('cloud%d' % j, 'body', 'cl', c, r, 7, 4))
    out.append(zig('bolt0', 'body', P(0.4, 21.2, -6.4), (0.6, 6.0, 4.2), (0, -1.0, 1.6), 5, 1.5))
    out.append(zig('bolt1', 'body', P(3.4, 18.8, -5.2), (3.4, 4.2, 3.2), (0, 0.6, 1.6), 4, 1.2))
    out.append(zig('bolt2', 'body', P(-3.2, 19.4, -7.0), (-3.2, 4.6, 2.0), (0, 0.6, 1.6), 4, 1.2))
    return out


def tail(k):
    v = k['v']
    pv = PIV['tail']
    if v == 'D':  # 尾は雲の房（塊 3 つ）、先から稲妻が地へ垂れる
        out = [K.blob('tk', 'tail', 'fu', pv + P(0, 0, -0.4), [1.6, 1.6, 1.6], 6, 3)]
        out.append(K.tube('tail', 'tail', 'fu', [pv + P(0, 0, -0.2), pv + P(0, -2.0, 2.4), pv + P(0, -4.0, 3.8)], [1.4, 1.3, 1.0], 6))
        for j, (c, r) in enumerate(((P(0, -4.8, 4.4), [2.4, 2.1, 2.3]), (P(0.4, -6.8, 4.6), [1.9, 1.8, 1.9]))):
            out.append(K.blob('tcloud%d' % j, 'tail', 'cl', pv + c, r, 6, 3))
        out.append(zig('tbolt', 'tail', pv + P(0, -7.8, 4.8), (0, -3.4, 1.4), (0, 0, 1.4), 4, 1.0))
        return out
    T = 1.0 if v != 'C' else 1.3
    out = [K.blob('tk', 'tail', 'fu', pv + P(0, 0, -0.4), [1.6, 1.6, 1.6], 6, 3)]
    out.append(K.tube('tail', 'tail', 'fu', [pv + P(0, 0, -0.2), pv + P(0, -2.8, 2.8), pv + P(0, -6.6, 4.6), pv + P(0, -9.0, 5.2)], [1.5, 1.8, 1.4, 0.8], 7))
    b = pv + P(0, -9.0, 5.2)
    zz = [b + P(0, 0.6, -0.3), b + P(0, -1.6 * T, 1.6 * T), b + P(0, -2.4 * T, 0.2 * T), b + P(0, -4.6 * T, 2.0 * T)]
    out.append(K.tube('bolt', 'tail', 'mn', zz, [0.9, 0.8, 0.6, 0.0], 4, flat=0.3, up=UX, tip1=True))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    out = body(k) + head(k) + jaw(k) + ear(k, 'ear_l') + ear(k, 'ear_r') + tail(k)
    out += fore(k, 'fore_l') + fore(k, 'fore_r') + hind(k, 'hind_l') + hind(k, 'hind_r')
    return out


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 雷狼（ラフ）', 'B': 'B 鬣と耳を大きく', 'C': 'C B に頬の房と尾の稲妻を大きく', 'D': 'D 首を包む雷雲の襟から稲妻 3 本・尾も雲'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', -35, 15)]
    W, H = 300, 300
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('CD'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 9.0, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/thunder_wolf_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='thunder_wolf')
        print('parts', len(F), 'tris', tri_count(F))
