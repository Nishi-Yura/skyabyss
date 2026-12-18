# -*- coding: utf-8 -*-
"""鼓動まねの主 lord_storm のメッシュの出発点（12/04、docs/STYLE.md。道具は lordmesh.py）。

  python -I tools/models/mob/lstorm_gen.py sil [<出力.png>]        # シルエット 3 案（脚と袋の作りが違う 3 つ）
  python -I tools/models/mob/lstorm_gen.py bb <案> <出力.bbmodel>
モチーフ（15_high_poly 9.7「心臓むき出しの袋（六本脚）」・36「鼓動まね: 本物と写しに散る」）: 鼓動をまねて獲物を寄せる袋。
袋の前の裂け目から心臓（heart、脈打つ）が覗く。口は袋の下の 3 枚の弁（jaw）。背の芽（buds）は写しになる心臓の芽。
人の顔にしない（目を付けない）。影の王（蜘蛛）と被らないよう、脚は節のある虫の脚にしない。
骨の名前と支点は今の geo と同じ（前 = -Z）。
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
SKEL = json.loads((ROOT / 'tools/sources/lord_storm_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 24, 0)
PICK_V = 'C'  # 根を張った心臓（膝を立てないので蜘蛛に読めない）


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}

SACK = {'A': dict(c=(0, 27.0, 2.0), r=(11.5, 12.5, 12.0)),
        'B': dict(c=(0, 22.0, 2.0), r=(14.0, 9.5, 12.5)),
        'C': dict(c=(0, 23.0, 1.5), r=(13.0, 12.5, 12.5))}


def sack_surf(v, d):
    """袋の面の点（向き d）。左の室が大きい心臓の形の歪み。"""
    s = SACK[v]
    c, r = P(*s['c']), P(*s['r'])
    d = K._unit(d)
    p = c + d * r
    lobe = 1.0 + 0.10 * max(0.0, -d[0]) + 0.06 * math.sin(d[1] * 4.0 + d[0] * 2.0)  # 左（+x 画面左）が膨らむ
    p = c + (p - c) * lobe
    p = p + P(0, -2.2, 0) * max(0.0, -d[1]) ** 2 * (1 if v != 'B' else 0.3)  # 下が垂れる
    return p


def crack(name, bone, c, r, path, rad):
    """楕円の面に沿って折れて走る光る割れ目（path は (天頂角, 方位角)、方位 0 = 前）。"""
    c, r = np.asarray(c, float), np.asarray(r, float)
    pts = [c + P(math.sin(t) * math.sin(f), math.cos(t), -math.sin(t) * math.cos(f)) * r * 1.03 for t, f in path]
    return K.tube(name, bone, 'gl', pts, [rad * 0.6] + [rad] * (len(pts) - 2) + [rad * 0.6], 4)


def sack(k):
    v = k['v']
    s = SACK[v]
    out = [K.blob('sack', 'body', 'sk', s['c'], s['r'], 14, 8, fn=lambda p, d: sack_surf(v, d))]
    # 前の裂け目の縁（膜のめくれ）と心臓
    hc = PIV['heart'] + P(0, 0, -0.6)
    out.append(K.blob('heartc', 'heart', 'ht', hc, [4.6, 5.4, 4.0], 10, 6,
                      fn=lambda p, d: p + P(0, -1.4, 0) * max(0, -d[1]) ** 2 + P(-0.8, 0, 0) * max(0, d[0])))
    out.append(crack('heartg', 'heart', hc, [4.6, 5.4, 4.0], [(0.45, -0.55), (0.9, -0.15), (1.3, -0.4), (1.75, 0.12), (2.15, -0.05), (2.55, 0.42)], 0.34))  # 心臓の割れ目の光
    # 心臓を 2 つの室に: 右下にもう一つの室、上に心房の帽子 2 つ、室の境を走る冠の血管（光る筋）
    out.append(K.blob('heartv', 'heart', 'ht', hc + P(-2.6, -1.6, -0.8), [3.4, 4.2, 3.2], 8, 5))
    out.append(K.blob('atrl', 'heart', 'mb', hc + P(2.2, 4.4, 0.6), [2.2, 1.6, 2.0], 8, 4))
    out.append(K.blob('atrr', 'heart', 'mb', hc + P(-2.0, 4.0, 1.0), [1.8, 1.4, 1.8], 8, 4))
    out.append(K.tube('coron', 'heart', 'gl', [hc + P(-0.6, 4.6, -3.0), hc + P(-1.2, 1.6, -4.4), hc + P(-1.0, -1.6, -4.4), hc + P(-2.4, -4.6, -3.0)], [0.28, 0.34, 0.34, 0.2], 4))
    out.append(K.tube('coron2', 'heart', 'vn', [hc + P(1.4, 3.8, -3.4), hc + P(3.2, 1.0, -3.6), hc + P(3.6, -2.4, -2.4)], [0.45, 0.4, 0.3], 4))
    hd = K._unit(hc - P(*SACK[v]['c']))  # 袋の中心から心臓への向き
    e1 = K._unit(np.cross(hd, P(0, 1, 0)))
    e2 = np.cross(e1, hd)
    rim = [sack_surf(v, hd + e1 * math.cos(a) * 0.52 + e2 * math.sin(a) * 0.6) + hd * (0.5 + 0.5 * math.sin(a * 3))
           for a in np.linspace(0, 2 * math.pi, 15)]
    rim.append(rim[1])
    out.append(K.tube('rim', 'body', 'mb', rim, [1.3 + 0.5 * math.sin(i * 1.7) for i in range(16)], 5))
    # 縁から心臓へ張る膜の糸（ちぎれかけ）
    for j, a in enumerate(np.linspace(0.3, 2 * math.pi - 0.3, 6)):
        b = sack_surf(v, hd + e1 * math.cos(a) * 0.48 + e2 * math.sin(a) * 0.56)
        e = hc + P(math.cos(a) * 3.6, math.sin(a) * 4.2, -1.6)
        out.append(K.tube('strand%d' % j, 'body', 'mb', [b, (b + e) / 2 + P(0, -0.6, -0.4), e], [0.55, 0.35, 0.45], 4))
    # 袋の面を這う血管（上の芽から下へ）
    for j, (a0, a1) in enumerate(((0.3, -0.9), (1.4, 0.2), (-1.2, -2.4), (2.6, 1.6), (-2.2, -3.4))):
        pts = []
        for t in np.linspace(0, 1, 6):
            th = 0.25 + 1.05 * t  # 上から下へ
            ph = a0 + (a1 - a0) * t
            d = P(math.sin(th) * math.sin(ph), math.cos(th), -math.sin(th) * math.cos(ph))
            pts.append(sack_surf(v, d) + K._unit(d) * 0.35)
        out.append(K.tube('vein%d' % j, 'body', 'vn', pts, [0.9, 0.85, 0.75, 0.6, 0.45, 0.3], 5, tip1=True))
    # 大動脈の弧: 心臓の上から袋の背へ越える太い管 2 本（左が太く高い）
    for j, (s, hgt, r0) in enumerate(((1, 5.5, 2.5), (-1, 3.0, 1.8))):
        a0 = hc + P(s * 1.4, 2.6, 2.4)
        end = sack_surf(v, P(s * 0.7, 0.45, 0.85))
        topc = SACK[v]['c'][1] + SACK[v]['r'][1]
        ctrl = P(s * 5.0, topc + hgt * 2.0, -2.0)
        pts = [(1 - t) ** 2 * a0 + 2 * t * (1 - t) * ctrl + t * t * end for t in np.linspace(0, 1, 9)]
        pts.append(end - K._unit(end - P(*SACK[v]['c'])) * 2.4)
        out.append(K.tube('aorta%d' % j, 'body', 'vn', pts, [r0 * (1 - 0.18 * t) for t in np.linspace(0, 1, len(pts))], 8))
    # 口: 袋の下の 3 枚の弁
    jw = PIV['jaw']
    out.append(K.blob('throat', 'jaw', 'sk', jw + P(0, -0.4, 7.0), [3.6, 2.0, 3.4], 8, 4))  # 袋の真下（前から見て心臓の下に口が並ぶと顔に読めた）
    for j in range(3):
        a = math.radians(90 + 120 * j)
        b = jw + P(math.cos(a) * 2.2, -0.6, 7.0 + math.sin(a) * 1.8)
        tip = b + P(math.cos(a) * 2.2, -3.8, math.sin(a) * 1.8 - 0.6)
        out.append(K.tube('valve%d' % j, 'jaw', 'mb', [b, (b + tip) / 2 + P(0, 0.4, 0), tip], [1.9, 1.5, 0.0], 5, flat=0.35, tip1=True,
                          up=(math.cos(a), 0, math.sin(a))))
    return out


def buds(k):
    """背の芽: 太い血管の切り株が 3 本立ち、先に写しの心臓の芽が膨らむ。"""
    v = k['v']
    b = PIV['buds']
    out = []
    # 太い血管の根の盛り上がり（袋の上、芽の骨の支点のまわり）。芽の茎はここから出るので、芽が傾いても付け根が抜けない
    out.append(K.blob('vroot', 'body', 'mb', P(b[0], b[1] - 2.6, b[2] + 0.6), [8.2, 4.4, 6.4], 10, 5))
    for j, (o, h, r, br) in enumerate((((0.0, 0, 0.0), 10.0, 2.8, 4.0), ((-4.6, 0, 2.6), 6.0, 2.0, 2.6), ((3.8, 0, 3.6), 3.4, 1.6, 1.6))):
        base = sack_surf(v, P(o[0] / 8, 1.0, 0.25 + o[2] / 8))
        base = base + P(0, -1.5, 0)
        tip = base + P(o[0] * 0.5 - 0.6, h, 1.4 + o[2] * 0.4)
        mid = (base + tip) / 2 + P(0, 0.6, -0.9)
        # 根は袋の中心近くまで差す（死と雷の構えで芽が 30° 以上傾いても付け根が袋から抜けない）
        out.append(K.tube('stump%d' % j, 'buds', 'mb', [P(*SACK[v]['c']) + (base - P(*SACK[v]['c'])) * 0.25, base, mid, tip], [r * 0.9, r * 1.15, r, r * 1.08], 8))
        for i, t in enumerate((0.35, 0.75)):  # 茎の輪（気管のような節）
            c = base + (tip - base) * t
            out.append(K.tube('sring%d%d' % (j, i), 'buds', 'vn', [c - P(0, 0.35, 0), c + P(0, 0.35, 0)], [r * 1.25, r * 1.25], 8))
        # 芽は小さな心臓: 2 つ目の室と、頂から曲がって出る動脈の切れ端
        bc = tip + P(0, br * 0.9, 0)
        out.append(K.blob('budv%d' % j, 'buds', 'ht', bc + P(-br * 0.55, -br * 0.3, -br * 0.2), [br * 0.7, br * 0.85, br * 0.7], 8, 4))
        out.append(K.tube('budao%d' % j, 'buds', 'vn', [bc + P(0.2 * br, br * 0.7, 0.3 * br), bc + P(0.5 * br, br * 1.5, 0.2 * br), bc + P(1.1 * br, br * 1.7, -0.2 * br)],
                          [br * 0.32, br * 0.28, br * 0.22], 6))
        out.append(K.blob('bud%d' % j, 'buds', 'ht', tip + P(0, br * 0.9, 0), [br, br * 1.15, br], 8, 5,
                          fn=lambda p, d, br=br: p + P(0, -0.5 * br, 0) * max(0, -d[1]) ** 2))
        out.append(crack('budg%d' % j, 'buds', tip + P(0, br * 0.9, 0), [br, br * 1.15, br],
                         [(0.5, 0.9 + j), (1.0, 0.4 + j), (1.5, 0.75 + j), (2.1, 0.2 + j)], 0.22 + 0.04 * (2 - j)))
    return out


def legs(k):
    v = k['v']
    out = []
    for i in range(6):
        s = -1 if i % 2 == 0 else 1
        lg, sh = 'leg%d' % i, 'shin%d' % i
        hp, kn = PIV[lg], PIV[sh]
        zk = kn[2]
        if v == 'A':  # 血管の脚: 袋から高く弧を描いて地へ刺さる
            root = sack_surf(v, P(s * 1.0, -0.35, hp[2] / 12.0)) - P(s * 1.5, 0, 0)
            hh = 35.0 - 3.0 * abs(zk) / 12 + (1.5 if i in (0, 3) else 0.0)  # 輪の高さは不揃い
            pts = [root, P(s * 12.0, 24.0, zk * 0.95), P(s * 14.0, hh - 2.0, zk * 1.05), P(s * 16.5, hh, zk * 1.1),
                   P(s * 19.0, hh - 3.0, zk * 1.08), P(s * 19.0, 20.0, zk * 1.02), kn + P(0, 2.0, 0)]
            out.append(K.tube(lg + '_a', lg, 'vn', pts, [2.9, 2.7, 2.5, 2.4, 2.3, 2.2, 2.0], 7))
            ft = P(s * 23.5, 0.0, zk * 1.35)
            out.append(K.blob(sh + '_kv', sh, 'mb', kn + P(0, 1.2, 0), [2.5, 2.2, 2.5], 8, 4))  # 弁の膨らみ
            out.append(K.tube(sh + '_b', sh, 'vn', [kn + P(0, 1.2, 0), P(s * 21.0, 6.0, zk * 1.25), ft + P(0, 1.2, 0)], [2.0, 1.7, 1.4], 7))
            for j, (dx, dz) in enumerate(((1.0, 0.0), (0.3, 1.0), (0.3, -1.0))):  # 地に広がる根
                b0 = ft + P(0, 1.0, 0)
                out.append(K.tube('%s_rt%d' % (sh, j), sh, 'vn', [b0, b0 + P(s * dx * 2.4, -0.8, dz * 2.4), b0 + P(s * dx * 4.2, -1.0, dz * 3.8)], [1.1, 0.6, 0.0], 5, tip1=True))
        elif v == 'B':  # 甲殻の袋: 太く短い脚、板が重なる
            root = P(s * 9.5, 15.0, hp[2])
            out.append(K.tube(lg + '_a', lg, 'pl', [root, P(s * 14.0, 17.0, zk * 0.9), kn + P(0, 1.0, 0)], [3.0, 2.8, 2.4], 6))
            ft = P(s * 22.0, 0.0, zk * 1.2)
            out.append(K.blob(sh + '_kv', sh, 'mb', kn + P(0, 0.8, 0), [2.6, 2.6, 2.6], 8, 4))
            out.append(K.tube(sh + '_b', sh, 'pl', [kn + P(0, 0.8, 0), ft + P(0, 2.4, 0), ft], [2.4, 1.8, 0.0], 6, tip1=True))
        else:  # 根の袋: 脚は地を這う太い根、膝は低い
            root = sack_surf(v, P(s * 0.9, -0.55, hp[2] / 11.0)) - P(s * 1.6, -0.5, 0)
            kp = kn + P(s * 0.4, -3.4, 0)
            out.append(K.tube(lg + '_a', lg, 'vn', [P(s * 3.0, 19.0, hp[2] * 0.5), root, P(s * 12.6, 10.4, zk * 0.9), P(s * 15.2, 8.8, zk * 0.97), kp],
                              [3.0, 3.6, 3.2, 2.9, 2.7], 8))
            out.append(K.blob(sh + '_kv', sh, 'mb', kp + P(0, 0.4, 0), [3.0, 2.4, 3.0], 8, 4))  # 弁の膨らみ
            ft = P(s * 24.5, 1.4, zk * 1.38)
            out.append(K.tube(sh + '_b', sh, 'vn', [kp, P(s * 20.5, 4.2, zk * 1.18), ft], [2.6, 2.1, 1.7], 8))
            ln = [5.5, 4.0, 3.2] if i % 3 != 1 else [6.5, 3.4, 2.4]
            for j, (dx, dz) in enumerate(((1.0, 0.15), (0.55, 0.9), (0.55, -0.9))):  # 地を這う根に割れる
                L_ = ln[j]
                out.append(K.tube('%s_rt%d' % (sh, j), sh, 'vn', [ft, ft + P(s * dx * L_ * 0.55, -0.8, dz * L_ * 0.55 + zk * 0.05),
                                                                    ft + P(s * dx * L_, -1.3, dz * L_ + zk * 0.1)], [1.3, 0.8, 0.0], 5, tip1=True))
    if v == 'B':
        for j, (y, rz, ry) in enumerate(((33.0, 12.0, 0), (29.0, 13.5, 0), (24.5, 14.0, 0))):  # 背の甲の板
            out.append(K.blob('plate%d' % j, 'body', 'pl', P(0, y, 5.0 + 2.2 * j), [12.5 + j, 2.2, 8.0], 10, 3,
                              rot=K.rot_m(-28 + 10 * j, 0, 0)))
    return out


def build(v=None):
    v = v or PICK_V
    k = dict(v=v)
    return sack(k) + buds(k) + legs(k)


def tri_count(F):
    return sum(len(f) - 2 for p in F for f in p.F)


NAMES = {'A': 'A 血管の脚（袋から高く弧を描く 6 本の血管が地へ刺さり、先は根）',
         'B': 'B 甲殻の袋（低く広い袋に背の板、太く短い脚）',
         'C': 'C 根の袋（低い袋から太い根が地を這って広がる）'}


def sil_sheet(out):
    views = [('前', 0, 0), ('横', 90, 0), ('斜め上', -35, 25)]
    W, H = 340, 340
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    res = []
    for r, v in enumerate('ABC'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            im = K.render(F, yaw, pit, (W, H), 4.6, VIEW_C, flat=(214, 206, 190))
            pl = K.render([], yaw, pit, (W, H), 4.6, VIEW_C, bg=(0, 0, 0, 0), extra=[(p, (90, 130, 200)) for p in K.player_box(-34, -22)])
            im.alpha_composite(pl)
            sheet.paste(im, (i * W, y + 30))
        res.append((v, tri_count(F)))
    sheet.save(out)
    print(out, res)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/lord_storm_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='lord_storm_' + sys.argv[2])
        print('parts', len(F), 'tris', tri_count(F))
