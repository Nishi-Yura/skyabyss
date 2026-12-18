# -*- coding: utf-8 -*-
"""灰被りの大蜥蜴 ash_lizard のメッシュの出発点（12/04 夜、docs/STYLE.md。道具は lordmesh.py）。

  python -I tools/models/mob/alizd_gen.py sil [<出力.png>]        # シルエット 3 案（胴の作りが違う 3 つ）
  python -I tools/models/mob/alizd_gen.py bb <案> <出力.bbmodel>
モチーフ（doc 44 §5）: 灰の土地の名のある強敵。灰を被った大蜥蜴。吐く（燃える）・尾の薙ぎ・噛みつき。
晶の大蜥蜴（背に晶の列、細長い）と見分ける: 低く平たく横に広い胴（角蜥蜴）、縁に棘の輪、頭に角の冠。
骨の名前と支点は今の geo と同じ（前 = -Z、右 = -X）。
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
SKEL = json.loads((ROOT / 'tools/sources/ash_lizard_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 10, 6)
PICK_V = 'D'


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def spike(name, bone, q, d, ln, r, mat='sp'):
    d = K._unit(d)
    return K.tube(name, bone, mat, [q - d * 0.8, q + d * ln * 0.6, q + d * ln], [r, r * 0.7, 0.0], 5, tip1=True)


# ---- 胴 ------------------------------------------------------------------
def torso(k):
    v = k['v']
    out = []
    if v == 'D':  # D 灰の噴き口を背負う円盤: 縁の棘の輪・背に重なる灰の殻の板（背骨の列と左右の列）・後ろに熾の噴き口 3 つ
        out.append(K.blob('disc', 'body', 'sk', P(0, 13.6, 0.0), [16.0, 6.0, 19.0], 14, 6))
        out.append(K.blob('belly', 'body', 'bl', P(0, 9.4, 0.0), [13.0, 2.6, 16.0], 12, 3))
        for i in range(18):
            a = 2 * math.pi * i / 18
            if math.cos(a) > 0.85:
                continue
            q = P(math.sin(a) * 15.4, 12.8, -math.cos(a) * 18.2)
            ln = 4.8 + 3.6 * (1 - abs(math.cos(a))) + (2.0 if math.cos(a) < -0.3 else 0.0)
            out.append(spike('rim%d' % i, 'body', q, P(math.sin(a), 0.25, -math.cos(a)), ln, 1.8))

        def top(x, z):
            return 13.6 + 6.0 * math.sqrt(max(0.0, 1 - (x / 16) ** 2 - (z / 19) ** 2))
        # 背骨の列: 首の付け根から腰へ、真ん中が一番大きい。後ろの縁が持ち上がって鱗のように重なる
        for i, (z, s) in enumerate(((-13.0, 0.75), (-8.6, 0.95), (-4.0, 1.1), (0.6, 1.0), (5.0, 0.8))):
            out.append(K.blob('plate_c%d' % i, 'body', 'pl', P(0, top(0, z) + 0.3, z), [4.6 * s, 1.9 * s, 4.2 * s], 6, 3, rot=K.rot_m(-22, 0, 0)))
        for sd in (-1, 1):  # 左右の列: 胴の丸みに沿って外へ傾ける
            for i, (z, s) in enumerate(((-9.0, 0.85), (-3.4, 1.0), (2.4, 0.9))):
                x = sd * 7.4
                out.append(K.blob('plate_%s%d' % ('l' if sd > 0 else 'r', i), 'body', 'pl', P(x, top(x, z) + 0.1, z), [4.0 * s, 1.7 * s, 3.8 * s], 6, 3,
                                  rot=K.rot_m(-14, 0, -sd * 22)))
        for i, (x, z, hgt) in enumerate(((-5.0, 9.4, 5.6), (5.0, 9.4, 5.0), (0.0, 13.2, 4.2))):  # 熾の噴き口（吐く火の元）
            b = P(x, top(x, z) - 1.2, z)
            tip = b + P(x * 0.06, hgt + 1.2, 0.5)
            out.append(K.tube('vent%d' % i, 'body', 'vt', [b, b + (tip - b) * 0.55, tip], [3.2, 2.4, 1.9], 7))
            out.append(K.blob('ventm%d' % i, 'body', 'gl', tip + P(0, 0.05, 0), [1.5, 0.4, 1.5], 6, 2))
    elif v == 'A':  # 角蜥蜴の円盤: 横に広く平たい胴、縁に棘の輪、背に灰の殻の鱗板
        out.append(K.blob('disc', 'body', 'sk', P(0, 13.6, 0.0), [16.0, 6.0, 19.0], 14, 6))
        out.append(K.blob('belly', 'body', 'bl', P(0, 9.4, 0.0), [13.0, 2.6, 16.0], 12, 3))
        for i in range(18):  # 縁の棘の輪（前は短く、脇と後ろは長い）
            a = 2 * math.pi * i / 18
            q = P(math.sin(a) * 15.4, 12.8, -math.cos(a) * 18.2)
            ln = 4.8 + 3.6 * (1 - abs(math.cos(a))) + (2.0 if math.cos(a) < -0.3 else 0.0)
            if math.cos(a) > 0.85:
                continue  # 頭の付け根は空ける
            out.append(spike('rim%d' % i, 'body', q, P(math.sin(a), 0.25, -math.cos(a)), ln, 1.8))
        rng = np.random.RandomState(6)
        for i in range(12):  # 背の鱗板（灰の殻）: 大小、尖った背の稜を作る
            x = (rng.rand() - 0.5) * 20.0
            z = (rng.rand() - 0.5) * 28.0
            q = P(x, 13.6 + 5.6 * math.sqrt(max(0.0, 1 - (x / 16) ** 2 - (z / 19) ** 2)), z)
            out.append(spike('back%d' % i, 'body', q, P(x * 0.03, 1.0, z * 0.02), 2.0 + rng.rand() * 2.4, 1.6 + rng.rand() * 0.8))
    elif v == 'B':  # 大蜥蜴に灰の外套: 細長い胴に灰の殻の垂れ板が左右に並ぶ
        out.append(K.tube('trunk', 'body', 'sk', [P(0, 13.0, -18.0), P(0, 14.6, -6.0), P(0, 14.6, 8.0), P(0, 13.4, 19.0)], [6.0, 8.4, 8.0, 5.4], 12, flat=0.7, up=(1, 0, 0)))
        for i in range(5):
            for s in (-1, 1):
                z = -12.0 + i * 6.0
                out.append(K.blob('flap%d%d' % (i, s > 0), 'body', 'sp', P(s * 8.6, 13.0, z), [1.2, 5.0, 3.6], 6, 3, rot=K.rot_m(0, 0, s * 30)))
    else:  # C 皺の胴: 首と脇の皮がだぶつく（横の皺 5 本）
        out.append(K.tube('trunk', 'body', 'sk', [P(0, 13.0, -18.0), P(0, 14.6, -6.0), P(0, 14.6, 8.0), P(0, 13.4, 19.0)], [7.0, 10.4, 10.0, 6.0], 12, flat=0.6, up=(1, 0, 0)))
        for i in range(5):
            z = -14.0 + i * 3.0
            out.append(K.tube('fold%d' % i, 'body', 'sk', [P(-9.0, 11.0, z), P(0, 9.0, z - 0.6), P(9.0, 11.0, z)], 1.4, 5))
    return out


# ---- 頭 ------------------------------------------------------------------
def head(k):
    v = k['v']
    out = []
    h = PIV['head']
    out.append(K.tube('neck', 'head', 'sk', [h + P(0, -0.6, 6.0), h + P(0, 0.0, 0.0)], [7.4, 6.6], 10))
    out.append(K.tube('skull', 'head', 'sk', [h + P(0, 0.4, 0.4), h + P(0, 0.6, -3.0), h + P(0, -0.6, -6.4), h + P(0, -1.4, -8.4)], [6.0, 5.6, 4.0, 2.6], 10, flat=0.62, up=(1, 0, 0)))
    for s in (-1, 1):
        e = h + P(s * 4.0, 1.8, -3.4)
        out.append(K.blob('eyeb%d' % (s > 0), 'head', 'sk', e + P(0, -0.2, 0.4), [1.8, 1.4, 1.8], 6, 3))
        out.append(K.blob('eye%d' % (s > 0), 'head', 'gl', e + P(s * 0.6, 0.2, -0.2), [0.9, 0.7, 1.0], 6, 3))
    if v in ('A', 'D'):  # 角の冠: 後頭部から後ろ上へ 5 本、真ん中 2 本が一番長い
        for i, (x, ln) in enumerate(((-5.4, 6.4), (-2.6, 10.4), (0.0, 7.6), (2.6, 11.2), (5.4, 5.8))):
            q = h + P(x, 2.6, 2.0)
            out.append(spike('crown%d' % i, 'head', q, P(x * 0.12, 0.7, 1.0), ln, 2.2))
        for s in (-1, 1):  # 頬の棘
            out.append(spike('cheek%d' % (s > 0), 'head', h + P(s * 5.4, -0.4, -1.0), P(s, -0.1, 0.5), 3.0, 1.2))
    else:
        out.append(spike('crown0', 'head', h + P(0, 2.6, 1.0), P(0, 0.6, 1.0), 4.0, 1.4))
    j = PIV['jaw']
    out.append(K.tube('jawb', 'jaw', 'bl', [j + P(0, 0.6, 4.0), j + P(0, -0.4, 0.0), j + P(0, -0.6, -3.6)], [4.6, 3.6, 2.0], 9, flat=0.5, up=(1, 0, 0)))
    for i in range(4):  # 下顎の歯
        for s in (-1, 1):
            q = j + P(s * (2.2 - i * 0.4), 0.4, -0.6 - i * 0.8)
            out.append(K.tube('tooth%d%d' % (i, s > 0), 'jaw', 'tp', [q, q + P(0, 1.2, 0)], [0.45, 0.0], 4, tip1=True))
    out.append(K.blob('maw', 'jaw', 'gl', j + P(0, 0.6, 0.6), [2.6, 0.5, 3.0], 6, 3))  # 口の奥の熾（吐く前に光る）
    return out


# ---- 脚・尾 --------------------------------------------------------------
def limbs(k):
    v = k['v']
    out = []
    for nm in ('fore_l', 'fore_r', 'hind_l', 'hind_r'):
        l = PIV[nm]
        s = 1 if l[0] > 0 else -1
        fore = nm.startswith('fore')
        el = l + P(s * 5.6, -2.8, 0.0 if fore else 1.6)  # 横へ張り出す肘（蜥蜴の這う脚）
        ft = P(l[0] + s * 7.6, 0.8, l[2] + (-2.6 if fore else 1.4))
        out.append(K.tube(nm + '_u', nm, 'sk', [l + P(-s * 2.0, 0.4, 0), l, el], [3.8, 3.6, 3.0], 8))
        out.append(K.tube(nm + '_l', nm, 'sk', [el + P(0, 0.4, 0), el, ft + P(0, 1.6, 0), ft], [3.0, 2.8, 2.0, 2.0], 8))
        for i, ang in enumerate((-0.7, -0.2, 0.3, 0.8, 2.0)):
            d = P(math.sin(ang) * s, 0, -math.cos(ang)) if fore else P(math.sin(ang) * s, 0, -math.cos(ang) * 0.6)
            ln = 4.2 if i < 4 else 2.6
            q = ft + P(0, -0.2, 0)
            out.append(K.tube('%s_toe%d' % (nm, i), nm, 'sk', [q, q + d * ln]  , [0.8, 0.6], 5))
            out.append(K.tube('%s_cl%d' % (nm, i), nm, 'tp', [q + d * (ln - 0.3), q + d * (ln + 1.2) + P(0, -0.4, 0)], [0.5, 0.0], 4, tip1=True))
    t, t2 = PIV['tail'], PIV['tail2']
    w = 1.0 if v in ('A', 'D') else 0.8
    out.append(K.tube('tail1', 'tail', 'sk', [t + P(0, -0.4, -3.0), t, t + (t2 - t) * 0.55, t2], [6.0 * w, 5.4 * w, 4.0 * w, 3.0 * w], 10, flat=0.7, up=(1, 0, 0)))
    for i in range(4):
        q = t + (t2 - t) * (0.15 + i * 0.22) + P(0, 3.4 * w - i * 0.5, 0)
        out.append(spike('tsp%d' % i, 'tail', q, P(0, 1.0, 0.4), 2.6 - i * 0.3, 1.2))
    end = t2 + P(0, -1.8, 16.0)
    out.append(K.tube('tail2b', 'tail2', 'sk', [t2 + P(0, 0.2, -2.0), t2, t2 + (end - t2) * 0.5, end], [3.2 * w, 3.0 * w, 2.0, 0.0], 8, flat=0.7, up=(1, 0, 0), tip1=True))
    if v in ('A', 'D'):  # 尾の先の棘の塊（尾の薙ぎの槌）
        for i, a in enumerate((0.0, 2.1, 4.2)):
            q = t2 + (end - t2) * 0.62
            out.append(spike('club%d' % i, 'tail2', q, P(math.cos(a), math.sin(a) * 0.8 + 0.3, 0.2), 3.2, 1.3))
    return out


def build(v=None):
    v = v or PICK_V
    k = dict(v=v)
    return torso(k) + head(k) + limbs(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 角蜥蜴の円盤（平たい胴・縁の棘の輪・角の冠・尾の先の棘）',
         'B': 'B 灰の外套（細長い胴に灰の殻の垂れ板）',
         'C': 'C 皺の胴（首と脇の皮がだぶつく）',
         'D': 'D 噴き口の円盤（重なる灰の殻の板・背の熾の噴き口 3 つ）'}


def sil_sheet(out):
    views = [('前', 0, 10), ('横', 90, 0), ('後ろ斜め', 150, 30)]
    W, H = 380, 320
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    res = []
    for r, v in enumerate('AD'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            im = K.render(F, yaw, pit, (W, H), 4.0, VIEW_C, flat=(200, 190, 180))
            pl = K.render([], yaw, pit, (W, H), 4.0, VIEW_C, bg=(0, 0, 0, 0), extra=[(p, (90, 130, 200)) for p in K.player_box(-30, -8)])
            im.alpha_composite(pl)
            sheet.paste(im, (i * W, y + 30))
        res.append((v, tri_count(F)))
    sheet.save(out)
    print(out, res)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/ash_lizard_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='ash_lizard_' + sys.argv[2])
        print('parts', len(F), 'tris', tri_count(F))
