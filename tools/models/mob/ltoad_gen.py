# -*- coding: utf-8 -*-
"""熔岩の大蛙 lava_toad のメッシュの出発点（12/04 夜、docs/STYLE.md。道具は lordmesh.py）。

  python -I tools/models/mob/ltoad_gen.py sil [<出力.png>]        # シルエット 3 案（背の噴き口の作りが違う 3 つ）
  python -I tools/models/mob/ltoad_gen.py bb <案> <出力.bbmodel>
モチーフ（LavaToad.java）: 熔岩の管の坑の中ボス。背に熔岩の噴き口を負う大きな蛙。跳びかかり・噴き口から熔岩・長い舌。
同じ坑の溶岩の大蛇（黒い石の鱗）と見分ける: 低く平たい蛙の塊、背そのものが火山。骨の名前と支点は今の geo と同じ（前 = -Z、右 = -X）。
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
SKEL = json.loads((ROOT / 'tools/sources/lava_toad_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 14, 0)
PICK_V = 'A'


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def cone(name, bone, base, top, r0, r1, n=10, wob=0.0, seed=0, mat='rk', crater=True):
    """火山の円錐: base から top へ。口は内へくぼむ（火口）。"""
    rng = np.random.RandomState(seed)
    ax = K._unit(top - base)
    t1 = K._unit(np.cross(ax, P(0.3, 0.1, 1.0)))
    t2 = np.cross(ax, t1)
    jit = 1.0 + wob * (rng.rand(n) - 0.5)

    def rg(c, r, j=True):
        return [c + (t1 * math.cos(2 * math.pi * i / n) + t2 * math.sin(2 * math.pi * i / n)) * r * (jit[i] if j else 1.0) for i in range(n)]
    h = np.linalg.norm(top - base)
    rings = [rg(base, r0), rg(base + ax * h * 0.45, (r0 + r1) * 0.5 + (r0 - r1) * 0.12), rg(top, r1)]
    if crater:
        rings += [rg(top - ax * 0.2, r1 * 0.72, False), rg(top - ax * h * 0.22, r1 * 0.4, False)]
    return K.loft(name, bone, mat, rings)


def warts(name, bone, c, r, k, seed, ymin, mat='wt'):
    """背の疣: 楕円 c, r の表に小さな円錐（尖らない）。"""
    rng = np.random.RandomState(seed)
    out = []
    for i in range(k):
        th = rng.rand() * 2 * math.pi
        ph = 0.15 + rng.rand() * 0.9
        d = P(math.cos(th) * math.sin(ph), math.cos(ph), math.sin(th) * math.sin(ph))
        q = c + d * r
        if q[1] < ymin:
            continue
        nrm = K._unit(d / r)
        s = 0.8 + rng.rand() * 0.9
        out.append(K.tube('%s%d' % (name, i), bone, mat, [q - nrm * 0.8, q + nrm * s * 0.9, q + nrm * s * 1.3], [s, s * 0.6, s * 0.2], 5))
    return out


# ---- 胴と背の噴き口 -----------------------------------------------------
def torso(k):
    v = k['v']
    out = []
    b = PIV['body']
    BC, BR = P(0, 13.0, 2.0), np.array([14.0, 8.4, 14.6])
    out.append(K.blob('trunk', 'body', 'sk', BC, BR, 12, 6))
    out.append(K.blob('belly', 'body', 'bl', P(0, 8.6, -1.0), [11.6, 4.8, 11.4], 10, 4))
    out.append(K.blob('throat', 'body', 'bl', P(0, 11.0, -11.0), [8.6, 4.0, 4.4], 8, 4))  # 喉の袋
    out += warts('wart', 'body', BC, BR, 14, 3, 14.0)
    vt = PIV['vents']
    if v == 'A':  # 背そのものが火山: 一つの大きな円錐、火口に熔岩、斜面を垂れる熔岩の筋
        out.append(cone('volc', 'vents', P(0, 16.0, 4.0), P(0, 36.0, 7.0), 12.4, 5.6, n=12, wob=0.25, seed=1))
        out.append(K.blob('lava', 'vents', 'gl', P(0, 34.4, 7.0), [4.2, 1.6, 4.2], 8, 3))
        out.append(K.tube('plume', 'vents', 'gl', [P(0, 34.6, 7.0), P(0.6, 37.6, 7.4), P(-0.4, 39.4, 7.8)], [2.6, 1.8, 0.0], 6, tip1=True))  # the lava welling up
        for i, (a, ln) in enumerate(((0.4, 11.0), (2.0, 8.0), (3.4, 12.0), (4.8, 7.0))):
            d = P(math.sin(a), 0, math.cos(a))
            p0 = P(0, 35.6, 7.0) + d * 5.4
            out.append(K.tube('drip%d' % i, 'vents', 'gl', [p0, p0 + d * (ln * 0.28) + P(0, -ln * 0.5, 0), p0 + d * (ln * 0.5) + P(0, -ln, 0)], [1.4, 1.1, 0.6], 5))
        out.append(cone('volc2', 'vents', P(-6.0, 17.0, 11.0), P(-8.4, 23.6, 13.6), 4.4, 2.0, n=8, wob=0.3, seed=2))  # 寄生火山
        for i, (b0, t0, r0, r1) in enumerate(((P(7.4, 17.6, 10.0), P(10.2, 27.0, 12.6), 3.8, 1.6),
                                               (P(-8.0, 17.4, 2.0), P(-11.0, 23.6, 2.6), 3.0, 1.2),
                                               (P(4.2, 17.6, 14.6), P(5.2, 23.4, 17.4), 2.6, 1.0))):  # 大小ばらばらの噴き口（12/02 の決めの 5 つ）
            out.append(cone('volc%d' % (i + 3), 'vents', b0, t0, r0, r1, n=7, wob=0.3, seed=5 + i))
        # 左の肩だけに割れた玄武岩の殻 2 枚（左右非対称。左 = +X）
        out.append(K.blob('bshell0', 'body', 'rk', P(9.6, 18.8, -4.6), [5.0, 2.4, 4.4], 6, 3, rot=K.rot_m(10, 20, -28)))
        out.append(K.blob('bshell1', 'body', 'rk', P(11.8, 16.8, -0.4), [3.6, 2.0, 3.6], 6, 3, rot=K.rot_m(-8, -15, -40)))
    elif v == 'B':  # 煙突の束: 高さの違う 5 本の管が背から立つ
        for i, (x, z, h, r) in enumerate(((0, 4, 16, 2.8), (-5, 7, 11, 2.2), (5, 6, 12, 2.4), (-2, 11, 8, 1.8), (3.6, 0, 9, 2.0))):
            out.append(cone('pipe%d' % i, 'vents', P(x, 17.0, z), P(x * 1.15, 18.0 + h, z + 1.0), r * 1.3, r, n=8, seed=i))
            out.append(K.blob('pglow%d' % i, 'vents', 'gl', P(x * 1.15, 17.6 + h, z + 1.0), [r * 0.7, 0.6, r * 0.7], 6, 3))
    else:  # C 冷えた殻の板: 背を覆う割れた熔岩の殻（板 7 枚）、割れ目が光る、小さな口 3 つ
        for i in range(7):
            a = i * 0.9
            c = P(math.sin(a) * 6.4, 20.4 - (i % 3) * 0.6, 4.0 + math.cos(a) * 6.4)
            out.append(K.blob('crust%d' % i, 'vents', 'rk', c, [4.6, 1.6, 4.2], 6, 3, rot=K.rot_m(math.cos(a) * 22, i * 40, -math.sin(a) * 22)))
        out.append(K.blob('core', 'vents', 'gl', P(0, 19.4, 4.0), [9.6, 2.4, 9.6], 8, 3))
        for i in range(3):
            q = P((i - 1) * 5.0, 21.0, 4.0 + (i % 2) * 4.0)
            out.append(cone('vent%d' % i, 'vents', q, q + P(0, 4.6, 0.6), 2.4, 1.4, n=7, seed=i))
    return out


# ---- 頭・顎・舌 ----------------------------------------------------------
def head(k):
    out = []
    h = PIV['head']
    hc = h + P(0, 1.0, -4.4)
    out.append(K.blob('skull', 'head', 'sk', hc, [11.6, 5.6, 8.6], 12, 5))
    out.append(K.tube('hsock', 'head', 'sk', [h + P(0, -1.0, 4.0), hc + P(0, 0, 1.0)], [9.0, 9.0], 10))  # 胴へ沈む
    out += warts('hwart', 'head', hc, P(11.6, 5.6, 8.6), 6, 7, h[1] + 3.0)
    for s in (-1, 1):  # 頭の上に盛り上がる目（横長の瞳）と眉の稜
        e = hc + P(s * 6.6, 4.6, -1.4)
        out.append(K.blob('eyeb%d' % (s > 0), 'head', 'sk', e + P(0, -0.8, 0.6), [4.0, 3.0, 4.0], 8, 4))
        out.append(K.blob('eye%d' % (s > 0), 'head', 'gl', e + P(s * 0.2, 0.6, -0.6), [2.8, 2.3, 2.8], 8, 4))
        out.append(K.blob('pup%d' % (s > 0), 'head', 'bk', e + P(s * 0.3, 0.8, -3.2), [1.9, 0.6, 0.4], 6, 3))
        out.append(K.tube('brow%d' % (s > 0), 'head', 'rk', [e + P(-s * 3.0, 2.0, -1.6), e + P(s * 0.6, 3.2, -1.0), e + P(s * 3.6, 2.4, 1.2)], [1.2, 1.0, 0.0], 5, tip1=True))
        out.append(K.blob('gland%d' % (s > 0), 'head', 'wt', hc + P(s * 9.0, 2.4, 5.0), [2.6, 1.8, 4.4], 8, 3))  # 耳腺（熔岩の瘤）
    # 上顎の縁（口の線を見せる）
    pts = [h + P(math.sin(a) * 11.0, -2.0 + 0.8 * math.cos(a), -4.0 - math.cos(a) * 8.6) for a in np.linspace(-1.5, 1.5, 9)]
    out.append(K.tube('lip', 'head', 'rk', pts, 1.0, 5))
    j = PIV['jaw']
    out.append(K.blob('jawb', 'jaw', 'bl', j + P(0, -1.6, -2.6), [10.4, 2.6, 7.6], 10, 4))
    out.append(K.tube('jsock', 'jaw', 'bl', [j + P(0, -1.0, 3.6), j + P(0, -1.4, -1.0)], [6.0, 6.0], 8))
    t = PIV['tongue']
    out.append(K.tube('tng', 'tongue', 'tg', [t + P(0, -0.6, 6.0), t + P(0, -0.2, 2.0), t + P(0, 0.0, -0.6)], [2.4, 2.2, 2.0], 7, flat=0.5, up=(0, 0, 1)))
    out.append(K.blob('tngtip', 'tongue', 'tg', t + P(0, 0.0, -1.4), [2.8, 1.4, 2.0], 8, 3))
    return out


# ---- 脚 ------------------------------------------------------------------
def limbs(k):
    out = []
    for nm, s in (('arm_l', 1), ('arm_r', -1)):  # 前脚: 横へ張る肘、平たい手に 4 本の指
        a = PIV[nm]
        el = a + P(s * 5.6, -3.4, -2.6)
        wr = el + P(-s * 0.6, -6.2, -2.4)
        out.append(K.blob(nm + '_sh', nm, 'sk', a + P(-s * 1.0, 0.4, 0), [4.4, 4.0, 4.4], 8, 4))
        out.append(K.tube(nm + '_u', nm, 'sk', [a + P(-s * 1.4, 0.6, 0), a, el], [3.6, 3.4, 2.8], 8))
        out.append(K.tube(nm + '_f', nm, 'sk', [el + P(0, 0.6, 0.2), el, wr], [2.8, 2.6, 2.2], 8))
        out.append(K.blob(nm + '_palm', nm, 'sk', wr + P(0, -0.6, -1.2), [3.2, 1.2, 3.0], 8, 3))
        for i, ang in enumerate((-0.9, -0.3, 0.3, 0.9)):
            d = P(math.sin(ang) * s, 0, -math.cos(ang))
            q = wr + P(0, -0.8, -1.2)
            out.append(K.tube('%s_fg%d' % (nm, i), nm, 'sk', [q, q + d * 3.6 + P(0, -0.4, 0), q + d * 4.6 + P(0, -0.6, 0)], [0.9, 0.8, 1.0], 5))
    for nm, s in (('leg_l', 1), ('leg_r', -1)):  # 後脚: 折りたたんだ太い腿、前へ戻る脛、長い水かきの足
        l = PIV[nm]
        kn = l + P(s * 4.4, -3.0, -6.4)
        hk = P(l[0] + s * 5.6, 3.0, l[2] + 2.4)
        ft = P(l[0] + s * 6.0, 1.0, l[2] - 4.0)
        out.append(K.blob(nm + '_th', nm, 'sk', (l + kn) / 2 + P(s * 0.6, 1.0, 1.0), [5.6, 5.6, 8.0], 10, 5, rot=K.rot_m(0, s * 30, 0)))
        out.append(K.tube(nm + '_sh', nm, 'sk', [kn + P(0, 0.6, 0.6), kn, hk], [3.6, 3.2, 2.4], 8))
        out.append(K.tube(nm + '_mt', nm, 'sk', [hk + P(0, 0.8, 0.6), hk, ft + P(0, 0.4, 2.0)], [2.4, 2.0, 1.8], 7))
        out.append(K.blob(nm + '_web', nm, 'sk', ft + P(s * 0.6, -0.4, -1.4), [4.0, 0.8, 4.6], 8, 3))
        for i, ang in enumerate((-0.6, -0.15, 0.3, 0.75)):
            d = P(math.sin(ang) * s, 0, -math.cos(ang))
            q = ft + P(0, -0.2, 0.6)
            out.append(K.tube('%s_tg%d' % (nm, i), nm, 'sk', [q, q + d * 5.4, q + d * 6.6 + P(0, -0.2, 0)], [0.9, 0.8, 1.0], 5))
    return out


def build(v=None):
    v = v or PICK_V
    k = dict(v=v)
    return torso(k) + head(k) + limbs(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 背が火山（大きな円錐の火口・垂れる熔岩・寄生火山）',
         'B': 'B 煙突の束（高さの違う 5 本の管）',
         'C': 'C 冷えた殻の板（割れ目が光る・小さな口 3 つ）'}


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
            pl = K.render([], yaw, pit, (W, H), 5.0, VIEW_C, bg=(0, 0, 0, 0), extra=[(p, (90, 130, 200)) for p in K.player_box(-28, -8)])
            im.alpha_composite(pl)
            sheet.paste(im, (i * W, y + 30))
        res.append((v, tri_count(F)))
    sheet.save(out)
    print(out, res)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/lava_toad_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='lava_toad_' + sys.argv[2])
        print('parts', len(F), 'tris', tri_count(F))
