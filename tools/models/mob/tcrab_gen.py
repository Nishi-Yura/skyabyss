# -*- coding: utf-8 -*-
"""潮招きの大蟹 tide_crab のメッシュの出発点（12/04 夜、docs/STYLE.md。道具は lordmesh.py）。

  python -I tools/models/mob/tcrab_gen.py sil [<出力.png>]        # シルエット 3 案（甲の作りが違う 3 つ）
  python -I tools/models/mob/tcrab_gen.py bb <案> <出力.bbmodel>
モチーフ（doc 44 §5）: 潮の土地の名のある強敵。潮招き（片方だけ巨大な鋏）の大蟹。鋏の叩きつけ・泡。
鐘の大寄居蟹（立てた鐘の下の蟹）と見分ける: 低く横に広い台形の甲、右の鋏が体より大きい、目は高い柄の先。
骨の名前と支点は今の geo と同じ（前 = -Z、右 = -X。大きい鋏は右）。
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
SKEL = json.loads((ROOT / 'tools/sources/tide_crab_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 14, -6)
PICK_V = 'A'


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def shell_rings(cy, hw_f, hw_b, d_f, d_b, h, n=14):
    """台形の甲: 前が広く後ろが細る。上は低い丸み、縁は鋭い稜。"""
    rings = []
    for t, y, s in ((0.0, cy - h * 0.55, 0.78), (0.25, cy - h * 0.15, 1.0), (0.55, cy + h * 0.35, 0.86), (0.85, cy + h * 0.62, 0.5)):
        ring = []
        for i in range(n):
            a = 2 * math.pi * i / n
            x, z = math.sin(a), -math.cos(a)
            hw = hw_f if z < 0 else hw_b
            dd = d_f if z < 0 else d_b
            ring.append(P(x * hw * s, y, z * dd * s))
        rings.append(ring)
    return rings


# ---- 甲 ------------------------------------------------------------------
def torso(k):
    v = k['v']
    out = []
    b = PIV['body']
    if v == 'A':  # 藤壺の礁の甲: 横長の台形、縁に棘、背に藤壺の群れと海藻
        out.append(K.loft('cara', 'body', 'sh', shell_rings(14.0, 15.0, 11.0, 10.4, 8.4, 6.4), tip1=P(0, 18.6, 0.4)))
        for i in range(5):  # 前縁の歯
            x = -10.0 + i * 5.0
            q = P(x, 13.4, -10.4 + abs(x) * 0.12)
            out.append(K.tube('ftooth%d' % i, 'body', 'sh', [q + P(0, 0, 1.4), q + P(x * 0.04, 0.6, -2.4)], [1.4, 0.0], 5, tip1=True))
        for s in (-1, 1):  # 横の棘（甲の一番広い所）
            q = P(s * 15.0, 13.6, -3.0)
            out.append(K.tube('sspike%d' % (s > 0), 'body', 'sh', [q + P(-s * 1.6, 0, 0), q + P(s * 4.2, 0.8, -1.4)], [1.6, 0.0], 5, tip1=True))
        rng = np.random.RandomState(5)
        for i in range(9):  # 藤壺（左後ろに寄せて群れる）
            q = P(2.0 + rng.rand() * 8.0 - 2.0 * (i % 3), 17.0 + rng.rand() * 1.6, 1.0 + rng.rand() * 6.0)
            r = 1.0 + rng.rand() * 0.8
            out.append(K.tube('barn%d' % i, 'body', 'bn', [q - P(0, 0.8, 0), q + P(0, r * 1.2, 0)], [r, r * 0.6], 6))
        for i in range(3):  # 垂れる海藻
            q = P(-6.0 + i * 3.4, 15.6, 7.6 - i * 0.6)
            out.append(K.tube('kelp%d' % i, 'body', 'kp', [q, q + P(0.6, -2.0, 2.4), q + P(-0.4, -6.0, 3.6)], [1.2, 1.0, 0.0], 4, flat=0.3, up=(1, 0, 0), tip1=True))
    elif v == 'B':  # 潮だまりの甲: 平たい皿の甲に水が溜まり、光る
        out.append(K.loft('cara', 'body', 'sh', shell_rings(14.0, 14.0, 11.0, 10.0, 8.6, 5.0), tip1=None))
        out.append(K.blob('pool', 'body', 'gl', P(0, 16.4, 0.0), [9.0, 0.6, 6.4], 10, 3))
    else:  # C 棘の王の甲: 高い丸い甲に棘が並ぶ
        out.append(K.loft('cara', 'body', 'sh', shell_rings(15.0, 12.0, 10.0, 10.0, 9.0, 9.0), tip1=P(0, 21.0, 0.0)))
        for i in range(10):
            a = i * 0.63
            q = P(math.sin(a) * 8.0, 18.0, -math.cos(a) * 6.0)
            out.append(K.tube('kspike%d' % i, 'body', 'sh', [q, q + P(math.sin(a) * 1.4, 3.0, -math.cos(a) * 1.0)], [1.2, 0.0], 5, tip1=True))
    out.append(K.blob('under', 'body', 'bl', P(0, 10.6, -1.0), [11.0, 2.6, 8.0], 10, 3))  # 腹の殻
    out.append(K.blob('mouthp', 'body', 'bl', P(0, 11.6, -9.4), [4.4, 2.6, 1.6], 8, 3))  # 口の板
    return out


# ---- 目 ------------------------------------------------------------------
def eyes(k):
    out = []
    for nm, s in (('eye_l', 1), ('eye_r', -1)):
        e = PIV[nm]
        top = e + P(s * 1.4, 9.0, -1.6)
        out.append(K.tube(nm + '_stalk', nm, 'sh', [e + P(0, -5.0, 3.2), e, top], [1.9, 1.3, 0.9], 6))
        out.append(K.blob(nm + '_ball', nm, 'bk', top + P(0, 1.2, -0.2), [1.6, 2.0, 1.6], 8, 4))
        out.append(K.blob(nm + '_glow', nm, 'gl', top + P(s * 0.2, 1.6, -1.2), [0.9, 0.9, 0.6], 6, 3))
    return out


# ---- 鋏と脚 --------------------------------------------------------------
def limbs(k):
    out = []
    # 右の大鋏: 肩から前上へ、腕節 → 掌（太い楕円）→ 固定指、可動指は pincer
    a = PIV['claw_big']
    pn = PIV['pincer']
    el = a + P(-4.0, 1.6, -7.6)
    out.append(K.tube('cb_arm', 'claw_big', 'sh', [a + P(2.0, -0.4, 1.0), a, el, el + P(-2.6, 1.6, -4.0)], [3.0, 3.0, 3.4, 4.0], 8))
    palm_c = (el + pn) / 2 + P(0.8, -1.0, 1.6)
    out.append(K.blob('cb_palm', 'claw_big', 'cl', palm_c, [3.8, 6.4, 10.4], 10, 5, rot=K.rot_m(10, -22, 8)))  # flat long palm (fiddler)
    out.append(K.tube('cb_ridge', 'claw_big', 'tp', [palm_c + P(-1.6, 5.4, 7.0), palm_c + P(-2.6, 6.0, 0.0), palm_c + P(-2.0, 4.4, -7.4)], [0.9, 1.0, 0.6], 5))  # top ridge of pale bumps
    out.append(K.tube('cb_fix', 'claw_big', 'cl', [pn + P(1.6, -3.4, 3.4), pn + P(0.8, -5.4, -2.6), pn + P(0.2, -5.0, -7.4), pn + P(0.0, -3.6, -9.6)],
                      [3.0, 2.6, 1.6, 0.0], 7, flat=0.7, up=(1, 0, 0), tip1=True))
    for i in range(4):  # 固定指の内の歯
        q = pn + P(0.6, -3.8, -1.0 - i * 1.8)
        out.append(K.tube('cb_tooth%d' % i, 'claw_big', 'tp', [q, q + P(0, 1.2, -0.2)], [0.6, 0.0], 4, tip1=True))
    out.append(K.tube('pin_f', 'pincer', 'cl', [pn + P(0, -1.0, 4.2), pn + P(0, -0.4, 1.6), pn, pn + P(0.0, 0.6, -5.0), pn + P(-0.2, -1.6, -9.2)], [3.0, 2.8, 2.6, 1.8, 0.0], 7, flat=0.7, up=(1, 0, 0), tip1=True))
    # 左の小鋏（食べる手）: 細く短い、先が白い
    c = PIV['claw_small']
    e2 = c + P(3.0, -0.6, -4.4)
    w2 = e2 + P(-0.6, 0.6, -4.0)
    out.append(K.tube('cs_arm', 'claw_small', 'sh', [c + P(-1.6, 0.2, 1.0), c, e2, w2], [1.6, 1.5, 1.3, 1.6], 6))
    for j, dy in enumerate((0.8, -0.8)):
        out.append(K.tube('cs_f%d' % j, 'claw_small', 'tp', [w2, w2 + P(0, dy, -2.6), w2 + P(0, dy * 0.4, -3.8)], [0.8, 0.6, 0.0], 5, tip1=True))
    # 脚: 片側 4 本（a 骨に前 2 本、b 骨に後ろ 2 本）。横へ張って曲がり、先が尖る
    for nm, s, zs in (('leg_la', 1, (-5.0, -1.4)), ('leg_lb', 1, (2.2, 5.6)), ('leg_ra', -1, (-5.0, -1.4)), ('leg_rb', -1, (2.2, 5.6))):
        l = PIV[nm]
        for j, z in enumerate(zs):
            r0 = P(l[0] - s * (2.4 + max(0.0, z) * 0.75), l[1] - 0.4, z)  # the shell narrows toward the back
            kn = r0 + P(s * 7.0, 4.6, z * 0.25)
            tip = kn + P(s * 4.0, -16.0 + abs(z) * 0.3, z * 0.25)
            out.append(K.tube('%s_%d' % (nm, j), nm, 'sh', [r0 - P(s * 2.0, 0, 0), r0, kn, kn + (tip - kn) * 0.55, tip], [1.6, 1.6, 1.4, 1.0, 0.0], 6, flat=0.8, up=(0, 0, 1), tip1=True))
    return out


def build(v=None):
    v = v or PICK_V
    k = dict(v=v)
    return torso(k) + eyes(k) + limbs(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 藤壺の礁の甲（横長の台形、縁の歯と棘、藤壺の群れと海藻）',
         'B': 'B 潮だまりの甲（平たい皿に光る水）',
         'C': 'C 棘の王の甲（高い丸い甲に棘の列）'}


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
            pl = K.render([], yaw, pit, (W, H), 5.0, VIEW_C, bg=(0, 0, 0, 0), extra=[(p, (90, 130, 200)) for p in K.player_box(-34, -8)])
            im.alpha_composite(pl)
            sheet.paste(im, (i * W, y + 30))
        res.append((v, tri_count(F)))
    sheet.save(out)
    print(out, res)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/tide_crab_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='tide_crab_' + sys.argv[2])
        print('parts', len(F), 'tris', tri_count(F))
