# -*- coding: utf-8 -*-
"""骨馬の槍騎兵 bone_lancer のメッシュの出発点（12/04 夜、docs/STYLE.md。道具は lordmesh.py）。

  python -I tools/models/mob/blance_gen.py sil [<出力.png>]        # シルエット 3 案（乗り手の作りが違う 3 つ）
  python -I tools/models/mob/blance_gen.py bb <案> <出力.bbmodel>
モチーフ（BoneLancer.java）: 崩れた見張りの砦の中ボス。骨の馬で駆ける野盗の騎兵。槍の突撃、棹立ち、槍の薙ぎ。
人の形にしない: 乗り手は人でなく、鞍から生えた背骨の柱に鳥の長い嘴の頭骨（赤い野盗の布をかぶる）と細長い骨の腕。
馬は肋の籠の中に熾の灯を抱く骨の馬。砦の将（黒い皮の獣と鯨の頭骨）と違えて、白い骨と赤い布と熾の橙。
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
SKEL = json.loads((ROOT / 'tools/sources/bone_lancer_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 26, 0)
PICK_V = 'A'


# 敵の武器（受け口の骨の形）は体と別のメッシュにする（lordmesh install → install_lowpoly.py --split。LowPolyGeoRenderer の OwnWeaponLayer が描く）
SPLIT = ('socket_main', 'socket_off')


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


# ---- 馬 ------------------------------------------------------------------
def horse(k):
    out = []
    b = PIV['body']
    # 背骨（首の付け根から尻まで）と椎骨の棘
    sp = [P(0, 30.0, -12.0), P(0, 31.4, -5.0), P(0, 31.0, 2.0), P(0, 30.0, 9.0), P(0, 28.4, 13.0)]
    out.append(K.tube('spine', 'body', 'bn', sp, [3.2, 3.6, 3.6, 3.2, 2.6], 8))
    for i, z in enumerate((-9.0, -5.0, -1.0, 3.0, 7.0, 11.0)):
        out.append(K.tube('sp%d' % i, 'body', 'bn', [P(0, 31.0, z), P(0, 36.0 - abs(z) * 0.1, z + 1.6)], [1.4, 0.0], 4, tip1=True))
    # 肋の籠: 左右 6 本ずつの肋が背骨から腹へ回る。下で胸骨につながる
    for i, z in enumerate((-9.0, -6.0, -3.0, 0.0, 3.0, 6.0)):
        dep = 11.0 - abs(z + 1.5) * 0.35
        wid = 8.8 - abs(z + 1.5) * 0.2
        for s in (-1, 1):
            out.append(K.tube('rib%d%d' % (i, s > 0), 'body', 'bn', [P(0, 30.6, z), P(s * wid, 27.0, z + 0.6), P(s * wid * 0.9, 31.0 - dep, z + 1.2), P(s * 1.0, 30.6 - dep - 1.0, z + 1.6)],
                              [1.3, 1.25, 1.15, 1.0], 5))
    out.append(K.tube('sternum', 'body', 'bn', [P(0, 20.4, -9.6), P(0, 19.6, -2.0), P(0, 21.6, 6.0)], [1.8, 2.0, 1.6], 6))
    out.append(K.blob('lamp', 'body', 'gl', P(0, 24.0, -2.0), [4.4, 4.8, 5.4], 6, 3))
    out.append(K.blob('lamp2', 'body', 'gl', P(0, 22.6, -10.4), [2.6, 3.0, 1.6], 6, 3))  # 胸の前の割れ目からのぞく熾  # 肋の籠に抱く熾の灯
    # 骨盤と肩甲骨（脚の付け根の受け）
    out.append(K.blob('pelvis', 'body', 'bn', P(0, 26.6, 9.6), [7.6, 5.0, 5.6], 8, 4))
    for s in (-1, 1):
        out.append(K.blob('scap%d' % (s > 0), 'body', 'bn', P(s * 7.4, 27.0, -9.4), [2.0, 8.0, 6.4], 6, 3, rot=K.rot_m(-20, 0, s * 14)))  # 鯨の肩甲骨の板（胸を守る）
    # 鞍（赤い布と革）と垂れる布
    out.append(K.blob('saddle', 'body', 'le', P(0, 32.4, 1.0), [5.6, 1.6, 6.4], 8, 3))
    for s in (-1, 1):
        out.append(K.tube('drape%d' % (s > 0), 'body', 'rag', [P(s * 5.6, 32.0, 1.0), P(s * 8.2, 25.0, 1.6), P(s * 8.6, 18.0, 2.6)], [3.6, 3.6, 3.0], 6, flat=0.18, up=(0, 0, 1)))
    # 首（骨の鎖）と頭骨
    n = PIV['neck']
    nk = [n + P(0, -1.6, 2.4), n, n + P(0, 4.6, -2.6), n + P(0, 8.4, -5.2)]
    out.append(K.tube('neckb', 'neck', 'bn', nk, [3.4, 3.4, 3.0, 2.7], 8))
    for i, t in enumerate((0.3, 0.6, 0.9)):
        q = nk[1] + (nk[3] - nk[1]) * t
        out.append(K.blob('nv%d' % i, 'neck', 'bn', q, [3.8, 2.6, 3.2], 6, 3))
    h = PIV['head']
    out.append(K.tube('hsock', 'head', 'bn', [h + P(0, -1.6, 3.0), h + P(0, 0.4, -1.0)], [3.6, 3.6], 7))  # 首の先を受ける
    out.append(K.tube('skull', 'head', 'bn', [h + P(0, 1.4, 2.0), h + P(0, 1.0, -2.0), h + P(0, -1.6, -8.0), h + P(0, -3.2, -11.4)], [4.2, 4.4, 3.0, 2.2], 8, flat=0.75, up=(1, 0, 0)))
    for s in (-1, 1):
        out.append(K.blob('orb%d' % (s > 0), 'head', 'sk', h + P(s * 3.4, 1.6, -2.0), [1.6, 1.6, 1.8], 6, 3))
        out.append(K.blob('orbg%d' % (s > 0), 'head', 'gl', h + P(s * 3.9, 1.6, -2.0), [1.0, 1.0, 1.0], 4, 2))
    out.append(K.tube('mjaw', 'head', 'bn', [h + P(0, -1.0, 0.6), h + P(0, -3.4, -4.0), h + P(0, -4.0, -9.6)], [2.2, 1.9, 1.4], 6, flat=0.6, up=(1, 0, 0)))
    for i in range(3):  # 頭の赤い房飾り（野盗の印）
        out.append(K.tube('plume%d' % i, 'head', 'rag', [h + P(0, 3.6, 1.0 + i * 1.4), h + P((i - 1) * 1.6, 8.4 - i, 4.6 + i * 1.8)], [1.4, 0.0], 4, tip1=True))
    # 脚: 細い骨、膝の節、黒い蹄
    for nm in ('leg_fl', 'leg_fr', 'leg_bl', 'leg_br'):
        l = PIV[nm]
        s = 1 if l[0] > 0 else -1
        front = l[2] < 0
        kn = l + P(s * 0.4, -9.0, 1.4 if front else -1.6)
        an = kn + P(0, -7.6, -1.0 if front else 2.4)
        ft = P(l[0] + s * 0.4, 1.6, an[2] - 0.4)
        out.append(K.tube(nm + '_u', nm, 'bn', [l + P(0, 3.6, 0), l, kn], [3.6, 3.0, 2.2], 7))
        out.append(K.blob(nm + '_kn', nm, 'bn', kn, [2.4, 2.4, 2.4], 6, 3))
        out.append(K.tube(nm + '_l', nm, 'bn', [kn, an, ft + P(0, 1.4, 0)], [2.0, 1.6, 1.4], 6))
        out.append(K.blob(nm + '_hoof', nm, 'ho', ft + P(0, -0.2, -0.2), [2.6, 2.2, 2.8], 6, 3))
    t = PIV['tail']
    out.append(K.tube('tailb', 'tail', 'bn', [t + P(0, 1.0, -1.6), t, t + P(0, -3.0, 4.0), t + P(0, -8.0, 6.0), t + P(0, -13.0, 6.6)], [1.6, 1.4, 1.1, 0.8, 0.0], 6, tip1=True))
    out.append(K.tube('tailrag', 'tail', 'rag', [t + P(0, -3.0, 4.4), t + P(0.8, -9.0, 7.6), t + P(1.4, -14.0, 9.0)], [1.4, 1.6, 0.0], 5, flat=0.25, up=(1, 0, 0), tip1=True))
    return out


# ---- 乗り手 ----------------------------------------------------------------
def rider(k):
    v = k['v']
    out = []
    r = PIV['rider']
    rh = PIV['rhead']
    # 鞍から生える背骨の柱（乗り手の胴）と小さな肋の籠
    col = [r + P(0, -0.6, 0.0), r + P(0, 4.0, 0.6), r + P(0, 9.0, 0.0), rh + P(0, 0.8, 0.4)]
    out.append(K.tube('rspine', 'rider', 'bn', col, [2.0, 1.8, 1.8, 1.6], 7))
    for i, y in enumerate((35.0, 37.6, 40.0)):
        for s in (-1, 1):
            out.append(K.tube('rrib%d%d' % (i, s > 0), 'rider', 'bn', [P(0, y, 1.4), P(s * 3.6, y - 1.0, -0.6), P(s * 1.0, y - 2.0, -2.4)], [0.6, 0.6, 0.5], 4))
    out.append(K.tube('mantle', 'rider', 'rag', [rh + P(0, -1.0, 1.0), r + P(0, 8.0, 5.0), r + P(0, 4.0, 11.0), r + P(0, 0.4, 15.0)], [3.4, 4.2, 3.6, 0.0], 6, flat=0.25, up=(0, 1, 0), tip1=True))  # 赤い布は肩に立てず、風で後ろへ流れる（人の肩幅を作らない）
    for s in (-1, 1):  # 外套の裾が左右へ裂けて広がる（前から見て人の肩幅にしない）。左右で長さが違う
        for j, (dz, ln) in enumerate(((0.0, 1.0), (2.6, 0.8))):
            q = rh + P(s * 1.6, -3.0 - dz, 1.6 + dz)
            out.append(K.tube('tat%d%d' % (j, s > 0), 'rider', 'rag', [q, q + P(s * 2.0, -1.0, 6.0) * ln, q + P(s * 3.6, -3.0, 13.0) * ln * (1.15 if s > 0 else 0.9)],
                              [2.8, 2.4, 0.0], 5, flat=0.22, up=(0, 0, 1), tip1=True))
    for i, t_ in enumerate((0.15, 0.35, 0.55, 0.75)):  # 背骨の節の突起（胴ではなく背骨の柱に見せる）
        q = r + (rh - r) * t_
        out.append(K.tube('vknob%d' % i, 'rider', 'bn', [q + P(0, 0, 0.8), q + P(0, 0.6, 3.4 - i * 0.4)], [1.0, 0.0], 4, tip1=True))
    al_, ar_ = PIV['arm_l'], PIV['arm_r']  # 鎖骨の横木: 腕の根を受ける（外套を後ろへ流したので肩を骨で作る）
    out.append(K.tube('yoke', 'rider', 'bn', [ar_ + P(-1.4, 0.0, 0.0), P(0, al_[1] + 1.0, al_[2] + 0.2), al_ + P(1.4, 0.0, 0.0)], [1.6, 1.4, 1.6], 6))
    out.append(K.tube('rneck', 'rhead', 'bn', [rh + P(0, -2.4, 0.4), rh + P(0, 2.4, 0.3)], [1.7, 1.7], 7))  # 頭を支点の下まで差し込む
    if v == 'A':  # 鶴の頭骨: 前へ長い嘴、赤い布の頭巾
        out.append(K.blob('rskull', 'rhead', 'bn', rh + P(0, 2.4, 0.2), [2.6, 2.6, 3.0], 8, 4))
        out.append(K.tube('beak', 'rhead', 'bn', [rh + P(0, 2.0, -2.0), rh + P(0, 0.8, -7.0), rh + P(0, -0.6, -11.4)], [1.4, 0.9, 0.0], 6, flat=0.6, up=(1, 0, 0), tip1=True))
        out.append(K.blob('hood', 'rhead', 'rag', rh + P(0, 3.4, 1.4), [3.4, 3.0, 3.6], 8, 4))
        out.append(K.tube('hoodtail', 'rhead', 'rag', [rh + P(0, 4.0, 3.6), rh + P(0, 2.0, 7.6), rh + P(0, -1.0, 9.6)], [1.6, 1.2, 0.0], 5, tip1=True))
        for s in (-1, 1):
            out.append(K.blob('reye%d' % (s > 0), 'rhead', 'gl', rh + P(s * 2.0, 2.4, -1.4), [0.5, 0.5, 0.5], 4, 2))
    elif v == 'B':  # 馬の二つ目の頭: 背骨の先に馬の頭骨がもう一つ
        out.append(K.tube('rskull', 'rhead', 'bn', [rh + P(0, 2.0, 2.0), rh + P(0, 2.0, -2.0), rh + P(0, 0.4, -8.0)], [2.6, 2.6, 1.6], 8, flat=0.75, up=(1, 0, 0)))
    else:  # C 案山子: 布の束の頭、骨の十字
        out.append(K.blob('rskull', 'rhead', 'rag', rh + P(0, 2.6, 0.0), [3.0, 3.6, 3.0], 8, 4))
        out.append(K.tube('cross', 'rhead', 'bn', [rh + P(-6.0, 3.0, 0.0), rh + P(6.0, 3.0, 0.0)], 0.7, 5))
    # 腕: 細く長い骨。右に長い槍、左に赤い布の旗
    for nm, s in (('arm_l', 1), ('arm_r', -1)):
        a = PIV[nm]
        out.append(K.blob(nm + '_sh', nm, 'bn', a + P(-s * 0.6, 0.2, 0), [1.8, 1.8, 1.8], 6, 3))
        el = a + P(s * 1.6, -7.0, -2.4)
        wr = el + P(-s * 0.6, -4.0, -6.0)
        out.append(K.tube(nm + '_b', nm, 'bn', [a + P(-s * 1.0, 0.6, 0), a, el, wr], [1.0, 0.9, 0.8, 0.7], 5))
        for j in range(3):
            out.append(K.tube('%s_f%d' % (nm, j), nm, 'bn', [wr, wr + P((j - 1) * 0.8, -1.6, -1.2)], [0.4, 0.0], 4, tip1=True))
    a = PIV['arm_r']
    g = a + P(-1.0, -11.6, -8.6)
    lance = [g + P(0, -1.0, 12.0), g, g + P(0, 1.6, -18.0), g + P(0, 2.2, -26.0)]
    out.append(K.tube('lance', 'socket_main', 'wd', lance, [1.2, 1.3, 1.2, 1.0], 6))
    tip = lance[-1]
    out.append(K.tube('lhead', 'socket_main', 'bn', [tip + P(0, 0, 0.6), tip + P(0, 0.4, -4.0), tip + P(0, 0.6, -9.0)], [2.6, 1.9, 0.0], 4, flat=0.4, up=(0, 1, 0), tip1=True))  # 鯨の歯の穂先
    out.append(K.tube('lrag', 'socket_main', 'rag', [tip + P(0, 0.6, 1.4), tip + P(0, -2.6, 4.0), tip + P(0, -4.6, 6.0)], [1.6, 1.6, 0.0], 4, flat=0.2, up=(1, 0, 0), tip1=True))
    out.append(K.blob('vamp', 'socket_main', 'ir', g + P(0, 0.2, -1.6), [1.8, 1.8, 2.6], 8, 3))
    al = PIV['arm_l']
    gl = al + P(1.0, -11.0, -8.0)
    out.append(K.tube('pole', 'socket_off', 'wd', [gl + P(0, -6.0, 0.6), gl, gl + P(0, 14.0, 1.0)], [0.6, 0.6, 0.5], 5))
    out.append(K.tube('flag', 'socket_off', 'rag', [gl + P(0, 13.0, 1.2), gl + P(0, 9.0, 6.0), gl + P(0, 6.0, 9.0)], [3.0, 2.8, 0.0], 5, flat=0.15, up=(1, 0, 0), tip1=True))
    return out


def build(v=None):
    v = v or PICK_V
    k = dict(v=v)
    return horse(k) + rider(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 乗り手は背骨の柱と鶴の頭骨（長い嘴、赤い頭巾）',
         'B': 'B 乗り手は馬の二つ目の頭（背骨の先に頭骨）',
         'C': 'C 乗り手は布の案山子（骨の十字）'}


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
            im = K.render(F, yaw, pit, (W, H), 4.6, VIEW_C, flat=(200, 190, 180))
            pl = K.render([], yaw, pit, (W, H), 4.6, VIEW_C, bg=(0, 0, 0, 0), extra=[(p, (90, 130, 200)) for p in K.player_box(-24, -10)])
            im.alpha_composite(pl)
            sheet.paste(im, (i * W, y + 30))
        res.append((v, tri_count(F)))
    sheet.save(out)
    print(out, res)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/bone_lancer_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='bone_lancer_' + sys.argv[2])
        print('parts', len(F), 'tris', tri_count(F))
