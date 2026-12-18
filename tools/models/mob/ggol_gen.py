# -*- coding: utf-8 -*-
"""晶洞の傀儡 geode_golem のメッシュの出発点（12/04 夜、docs/STYLE.md。道具は lordmesh.py）。

  python -I tools/models/mob/ggol_gen.py sil [<出力.png>]        # シルエット 3 案（胴の作りが違う 3 つ）
  python -I tools/models/mob/ggol_gen.py bb <案> <出力.bbmodel>
モチーフ（GeodeGolem.java）: 雷晶の空洞の中ボス。岩の傀儡、胸の晶洞が開いて結晶が弱点。右の岩の拳で突き、両の拳で地を叩く。
人の形にしない: 胴は縦に割れた晶洞の大岩（割れ目の奥に雷晶）。頭はなく、肩の間から晶の束が生える（head の骨）。
腕は地に届く岩の柱、拳は積んだ岩。骨の名前と支点は今の geo と同じ（前 = -Z、右 = -X）。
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
SKEL = json.loads((ROOT / 'tools/sources/geode_golem_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 24, 0)
PICK_V = 'A'


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def rock(name, bone, c, r, rot=(0, 0, 0), mat='rk'):
    return K.blob(name, bone, mat, c, r, 6, 4, rot=K.rot_m(*rot))


def crystal(name, bone, base, dirv, ln, r, mat='cy', n=6, phase=0.0):
    d = K._unit(dirv)
    return K.tube(name, bone, mat, [base - d * 1.6, base + d * ln * 0.78, base + d * ln], [r, r, 0.0], n, phase=phase, tip1=True)


def cluster(name, bone, c, up, k, ln, r, seed=0, mat='cy'):
    rng = np.random.RandomState(seed)
    out = []
    a = K._unit(up)
    t1 = K._unit(np.cross(a, P(0.3, 0.1, 1.0)))
    t2 = np.cross(a, t1)
    for i in range(k):
        ang = 2 * math.pi * i / k + rng.rand()
        sp = 0.35 + rng.rand() * 0.35 if i else 0.0
        d = a + (t1 * math.cos(ang) + t2 * math.sin(ang)) * sp
        out.append(crystal('%s%d' % (name, i), bone, c + (t1 * math.cos(ang) + t2 * math.sin(ang)) * r * 0.8 * (1 if i else 0), d, ln * (1.0 if i == 0 else 0.55 + rng.rand() * 0.35), r * (1.0 if i == 0 else 0.6), mat=mat, phase=rng.rand()))
    return out


# ---- 胴 ------------------------------------------------------------------
def torso(k):
    v = k['v']
    out = []
    b = PIV['body']
    out.append(rock('pelvis', 'body', b + P(0, 0.4, 0.6), [9.0, 5.6, 7.0], (8, 20, 4)))
    t = PIV['torso']
    if v == 'A':  # 縦に割れた晶洞の卵: 左右の半殻が前で割れ、奥に雷晶が詰まる
        # 肩を作らない大きな卵: 腕の支点は卵の中。前が縦に割れて左右の半殻が開く
        out.append(rock('back', 'torso', P(0, 35.0, 4.0), [15.6, 15.0, 10.0], (6, 0, 0)))
        for s in (-1, 1):
            out.append(rock('half%d' % (s > 0), 'torso', P(s * 9.2, 34.0, -3.0), [8.4, 14.0, 8.4], (4, s * 30, s * 8)))  # 12/05: 半殻を少し開く
        out.append(K.blob('cave', 'torso', 'cv', P(0, 34.0, -3.2), [5.2, 11.6, 4.6], 8, 4))
        # 12/05: 割れ目の晶を小さな 7 本から大きな 4 本へ（3 番が主の晶 = 視線の集まる所。前へ突き出す）
        for i, (y, dx, ln, r, dz) in enumerate(((26.6, 1.2, 8.0, 2.4, -0.7), (31.0, -1.4, 11.0, 3.0, -0.9), (36.0, 0.4, 15.5, 4.0, -1.0), (41.6, -0.8, 9.0, 2.6, -0.8))):
            out.append(crystal('core%d' % i, 'torso', P(dx * 0.6, y, -4.2), P(dx * 0.7, 0.4 + (y - 34) * 0.03, -1.0), ln, r, phase=i * 0.7))
        out.append(rock('brow', 'torso', P(0, 44.6, -1.6), [9.6, 3.6, 7.0], (12, 0, 0)))  # 割れ目の上の庇
    elif v == 'B':  # 積み石の胴: 大小 3 つの岩を積み、背と肩から結晶が噴く
        out.append(rock('st0', 'torso', P(0, 28.0, 0.4), [10.0, 6.4, 8.0], (0, 15, 3)))
        out.append(rock('st1', 'torso', P(0.6, 35.0, 0.0), [12.4, 6.6, 9.0], (0, -20, -4)))
        out.append(rock('st2', 'torso', P(-0.4, 41.6, 0.4), [11.0, 5.4, 8.0], (0, 30, 5)))
        out.append(K.blob('cave', 'torso', 'cv', P(0, 35.0, -7.4), [4.0, 3.6, 2.0], 8, 4))
        out += cluster('core', 'torso', P(0, 35.0, -8.4), P(0, 0.1, -1.0), 4, 5.0, 1.3, seed=1)
        out += cluster('backc', 'torso', P(0, 42.0, 6.0), P(0, 0.6, 1.0), 5, 10.0, 1.8, seed=2)
    else:  # C 輪の胴: 岩の輪の中に浮く大きな雷晶の心臓
        pts = [P(math.sin(a) * 9.0, 34.0 + math.cos(a) * 10.0, 0.0) for a in np.linspace(0, 2 * math.pi, 11)]
        out.append(K.tube('ring', 'torso', 'rk', pts, 5.2, 7))
        out.append(K.blob('heart', 'torso', 'cy', P(0, 34.0, 0.0), [4.0, 5.6, 4.0], 6, 3))
        out.append(rock('spine', 'torso', P(0, 34.0, 6.4), [6.0, 12.0, 4.0], (0, 0, 0)))
    # 肩の岩（支点のまわり）と背の晶
    for s in (-1, 1) if v != 'A' else ():
        a = PIV['arm_l' if s > 0 else 'arm_r']
        out.append(rock('shld%d' % (s > 0), 'torso', a + P(-s * 3.6, 1.6, 0.6), [6.6, 6.0, 7.0], (10, s * 25, s * 12)))
    if v != 'B':
        out += cluster('backc', 'torso', P(2.0, 44.0, 9.4), P(0.3, 0.7, 1.0), 5, 15.0, 2.6, seed=3)
        out += cluster('backd', 'torso', P(-6.0, 38.0, 12.0), P(-0.6, 0.4, 1.0), 3, 7.0, 1.5, seed=8)
    return out


# ---- 頭（晶の束） ---------------------------------------------------------
def head(k):
    v = k['v']
    out = []
    h = PIV['head']
    out.append(rock('hbase', 'head', h + P(0, 0.6, -0.6), [4.6, 3.4, 4.6], (0, 20, 0)))
    if v == 'A':  # 肩の間から前へ傾く晶の束 5 本（一番長いのが前上）
        out += cluster('hc', 'head', h + P(0, 3.4, -1.0), P(0, 1.0, -0.5), 7, 16.0, 2.9, seed=4)
    elif v == 'B':  # 頭の代わりに平たい岩の板と、その左右の割れ目から出る晶
        out.append(rock('slab', 'head', h + P(0, 3.6, -1.6), [5.6, 3.0, 4.6], (20, 0, 0)))
        for s in (-1, 1):
            out.append(crystal('hc%d' % (s > 0), 'head', h + P(s * 3.6, 4.0, -2.4), P(s * 0.8, 0.6, -0.4), 5.0, 1.0))
    else:
        out += cluster('hc', 'head', h + P(0, 2.0, 0.0), P(0, 1.0, 0.0), 3, 7.0, 1.4, seed=5)
    return out


# ---- 腕と脚 --------------------------------------------------------------
def limbs(k):
    out = []
    for nm, s in (('arm_l', 1), ('arm_r', -1)):
        a = PIV[nm]
        el = a + P(s * 4.6, -12.0, -1.0)
        wr = el + P(s * 0.6, -14.0, -2.6)
        out.append(rock(nm + '_up', nm, a + P(s * 1.6, -5.0, 0.0), [5.0, 8.0, 5.2], (0, 0, s * 10)))
        out.append(rock(nm + '_lo', nm, el + P(s * 0.4, -5.0, -0.8), [4.8, 7.4, 5.0], (0, s * 20, -s * 6)))
        out.append(rock(nm + '_el', nm, el, [3.6, 3.4, 3.6], (30, 0, 0)))
        out.append(K.tube(nm + '_bind', nm, 'rk', [a + P(-s * 1.0, 1.6, 0), el + P(0, 1.0, 0), wr + P(0, 2.0, 0)], [3.4, 3.0, 3.0], 6))  # 岩を貫く芯（関節を閉じる）
        sc = 1.6 if s < 0 else 1.1  # 右の拳が大きい
        f = wr + P(0, -3.4 * sc, -0.6)
        out.append(rock(nm + '_fist', nm, f, [5.6 * sc, 5.0 * sc, 5.6 * sc], (15, s * 30, 10)))
        out.append(rock(nm + '_knk', nm, f + P(0, -2.4 * sc, -3.2 * sc), [4.2 * sc, 2.6 * sc, 2.4 * sc], (0, 0, s * 8)))
        if s < 0:  # 大きい右の拳から晶が噴く
            out += cluster(nm + '_fx', nm, f + P(-1.0, 2.0 * sc, 1.0), P(-0.6, 1.0, 0.4), 4, 7.0, 1.4, seed=11)
        out += cluster(nm + '_fc', nm, el + P(s * 3.6, 1.0, 1.4), P(s * 1.0, 0.4, 0.4), 3, 4.4, 1.0, seed=6 + (s > 0))
    for nm, s in (('leg_l', 1), ('leg_r', -1)):
        l = PIV[nm]
        out.append(rock(nm + '_th', nm, l + P(s * 0.8, -4.0, 0.2), [5.6, 7.0, 6.0], (0, s * 15, 0)))
        out.append(rock(nm + '_sh', nm, P(l[0] + s * 1.2, 6.0, l[2] - 0.4), [5.0, 6.4, 5.6], (0, -s * 20, 0)))
        out.append(K.tube(nm + '_bind', nm, 'rk', [l + P(0, 1.0, 0), P(l[0] + s * 1.0, 4.0, l[2])], [3.4, 3.4], 6))
        out.append(rock(nm + '_ft', nm, P(l[0] + s * 1.4, 1.8, l[2] - 2.0), [6.0, 2.4, 7.4], (0, s * 10, 0)))
    return out


def build(v=None):
    v = v or PICK_V
    k = dict(v=v)
    return torso(k) + head(k) + limbs(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 縦に割れた晶洞の卵（割れ目の奥に雷晶、頭は晶の束）',
         'B': 'B 積み石の胴（背と肩から結晶が噴く、頭は岩の板）',
         'C': 'C 岩の輪の胴（輪の中に浮く雷晶の心臓）'}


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
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/geode_golem_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='geode_golem_' + sys.argv[2])
        print('parts', len(F), 'tris', tri_count(F))
