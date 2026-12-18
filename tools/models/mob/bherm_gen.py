# -*- coding: utf-8 -*-
"""鐘負いの大寄居蟹 bell_hermit のメッシュの出発点（12/04 夜、docs/STYLE.md。道具は lordmesh.py）。

  python -I tools/models/mob/bherm_gen.py sil [<出力.png>]        # シルエット 3 案（鐘の背負い方が違う 3 つ）
  python -I tools/models/mob/bherm_gen.py bb <案> <出力.bbmodel>
モチーフ（BellHermit.java）: 潮の洞の中ボス。沈んだ寺の青銅の鐘を殻にした大寄居蟹。右の大鋏で挟み、鐘を揺すって波を鳴らし、鐘にこもって転がる。
鐘は中が空の閉じた殻（外の面と内の面を縁でつなぐ）。骨の名前と支点は今の geo と同じ（前 = -Z、右 = -X）。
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
SKEL = json.loads((ROOT / 'tools/sources/bell_hermit_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 14, 2)
PICK_V = 'B'


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def frame(axis):
    a = K._unit(axis)
    u = K._unit(np.cross(a, P(1, 0, 0))) if abs(a[0]) < 0.9 else P(0, 1, 0)
    if u[1] < 0:
        u = -u
    w = np.cross(a, u)
    return a, u, w


def bell(name, bone, mouth, axis, R, L, n=16):
    """寺の鐘（梵鐘）: 口 mouth から axis の向きへ長さ L。外は口の縁が厚く、肩で丸まり、頂は平ら。中は空。"""
    a, u, w = frame(axis)

    def rg(t, r):
        c = mouth + a * t
        return [c + (u * math.cos(2 * math.pi * i / n) + w * math.sin(2 * math.pi * i / n)) * r for i in range(n)]
    outer = [(0.0, R * 1.2), (L * 0.05, R * 1.22), (L * 0.13, R * 1.06), (L * 0.4, R * 0.88), (L * 0.7, R * 0.8), (L * 0.9, R * 0.72), (L, R * 0.5)]  # 口が開く（樽に見せない）
    inner = [(L * 0.86, R * 0.4), (L * 0.78, R * 0.66), (L * 0.3, R * 0.78), (L * 0.04, R * 1.04)]
    rings = [rg(t, r) for t, r in outer] + [rg(t, r) for t, r in inner]
    return K.loft(name, bone, 'bz', rings, tip0=None, tip1=None)


def ring_band(name, bone, c, axis, R, th=0.7, mat='bz', n=16):
    a, u, w = frame(axis)
    pts = [c + (u * math.cos(2 * math.pi * i / n) + w * math.sin(2 * math.pi * i / n)) * R for i in range(n + 1)]
    return K.tube(name, bone, mat, pts, th, 4)


def anemone(name, bone, c, up, r, k=7, mat='an', seed=0):
    out = [K.tube(name, bone, mat, [c - up * 0.6, c + up * r * 0.8], [r * 0.7, r * 0.6], 6)]
    top = c + up * r * 0.8
    a, u, w = frame(up)
    for i in range(k):
        ang = 2 * math.pi * i / k + seed
        d = u * math.cos(ang) + w * math.sin(ang)
        out.append(K.tube('%s_t%d' % (name, i), bone, mat, [top + d * r * 0.3, top + d * r * 0.9 + up * r * 0.7, top + d * r * 1.3 + up * r * 0.5], [r * 0.18, r * 0.13, 0.0], 4, tip1=True))
    return out


# ---- 鐘（shell の骨） -----------------------------------------------------
def shell(k):
    v = k['v']
    out = []
    s = PIV['shell']
    if v == 'A':  # 横倒しの鐘: 口が前、竜頭が後ろ上。後ろがやや上がる
        mouth, axis, R, L = s + P(0, -1.0, -8.0), P(0, 0.22, 1.0), 11.6, 24.0
    elif v == 'B':  # 立てた鐘: 口が下、蟹は鐘の下から出る（鐘をかぶる）
        mouth, axis, R, L = s + P(0, -4.0, 2.0), P(0, 1.0, 0.12), 15.0, 24.0
    else:  # C 斜めの鐘（口が前下）、上に流木の鐘楼の梁
        mouth, axis, R, L = s + P(0, -3.0, -6.0), P(0, 0.75, 0.7), 11.6, 22.0
    a, u, w = frame(axis)
    out.append(bell('bell', 'shell', mouth, axis, R, L))
    # 帯（袈裟襷）: 縦の帯 4 本と横の帯 2 本
    for j, t in enumerate((L * 0.34, L * 0.7)):
        out.append(ring_band('band%d' % j, 'shell', mouth + a * t, axis, R * (0.92 if j == 0 else 0.82), 0.75))
    for j in range(0):  # 縦の帯はやめた（樽の箍に見えた）
        ang = math.pi / 4 + j * math.pi / 2
        d = u * math.cos(ang) + w * math.sin(ang)
        out.append(K.tube('vband%d' % j, 'shell', 'bz', [mouth + a * (L * 0.12) + d * R * 1.0, mouth + a * (L * 0.5) + d * R * 0.93, mouth + a * (L * 0.84) + d * R * 0.88], 0.7, 4))
    # 乳（いぼ）の列: 上の区画に 3 × 3
    for j in range(3):
        for i in range(3):
            ang = -0.5 + i * 0.5
            d = u * math.cos(ang) + w * math.sin(ang)
            q = mouth + a * (L * (0.5 + j * 0.09)) + d * R * 0.84
            out.append(K.blob('nub%d%d' % (j, i), 'shell', 'gl', q, [1.0, 1.0, 1.0], 6, 3))
    # 撞座（左右の蓮の座）: 鳴らすと光る
    for sd in (-1, 1):
        q = mouth + a * (L * 0.26) + w * sd * R * 0.96
        out.append(K.blob('boss%d' % (sd > 0), 'shell', 'bz', q, [2.6, 2.6, 2.6], 8, 3))
        out.append(K.blob('bossg%d' % (sd > 0), 'shell', 'gl', q + w * sd * 1.2, [1.2, 1.2, 1.2], 6, 3))
    # 竜頭（頂の吊り手）: 二つの頭が背中合わせの輪
    top = mouth + a * L
    pts = [top + a * 0.6 + u * 0.0 + w * 3.2]
    for ang in np.linspace(0, math.pi, 7):
        pts.append(top + a * (1.6 + math.sin(ang) * 4.6) + w * math.cos(ang) * 3.2)
    out.append(K.tube('ryuzu', 'shell', 'bz', pts, 1.1, 6))
    out.append(K.blob('ryuzub', 'shell', 'bz', top + a * 0.4, [3.4, 3.4, 1.6], 8, 3))
    # 内の口の縁の光（鐘の鳴りの名残）
    out.append(ring_band('lipglow', 'shell', mouth + a * 0.4, axis, R * 1.06, 0.5, 'gl'))
    # 殻に付いた藤壺とイソギンチャク（左右で違う）
    for j, (ang, t, r) in enumerate(((0.3, 0.3, 1.4), (1.9, 0.62, 1.2), (-1.0, 0.8, 1.0), (2.8, 0.2, 1.1))):
        d = u * math.cos(ang) + w * math.sin(ang)
        q = mouth + a * (L * t) + d * R * (1.0 - 0.3 * t)
        out.append(K.tube('barn%d' % j, 'shell', 'sh', [q - d * 0.6, q + d * 1.4], [r, r * 0.55], 6))
    out += anemone('anem0', 'shell', mouth + a * (L * 0.45) + u * R * 0.9 + w * 2.0, u, 2.4, seed=0.2)
    out += anemone('anem1', 'shell', mouth + a * (L * 0.72) + (u * 0.6 - w * 0.8) * R * 0.9, K._unit(u * 0.6 - w * 0.8), 1.8, seed=0.7)
    if v == 'C':
        for sd in (-1, 1):
            out.append(K.tube('post%d' % (sd > 0), 'shell', 'wd', [s + P(sd * 9.0, 2.0, 6.0), s + P(sd * 8.0, 16.0, 4.0)], 1.2, 6))
        out.append(K.tube('beam', 'shell', 'wd', [s + P(-11.0, 15.0, 4.0), s + P(11.0, 16.6, 4.0)], 1.3, 6))
    return out


# ---- 胴・眼・鋏・脚 ------------------------------------------------------
def body(k):
    out = []
    b = PIV['body']
    out.append(K.blob('ceph', 'body', 'cr', b + P(0, 1.6, -7.0), [6.4, 4.6, 5.6], 10, 5))
    out.append(K.blob('abdo', 'body', 'cr', b + P(0, 3.6, 3.0), [6.0, 5.0, 8.0], 8, 4))  # 鐘の中の柔らかい腹
    for s in (-1, 1):  # 眼の柄と黒い眼
        e0 = b + P(s * 2.0, 4.6, -10.6)
        e1 = e0 + P(s * 1.4, 6.4, -1.4)
        out.append(K.tube('stalk%d' % (s > 0), 'body', 'cr', [e0 - P(0, 1.4, -0.4), e0, e1], [0.9, 0.8, 0.7], 6))
        out.append(K.blob('eye%d' % (s > 0), 'body', 'sk', e1 + P(0, 0.9, 0), [1.7, 2.1, 1.7], 6, 4))  # 12/05: 眼を大きく
        out.append(K.blob('eyeg%d' % (s > 0), 'body', 'gl', e1 + P(s * 0.2, 1.3, -1.45), [0.55, 0.75, 0.3], 4, 3))  # 前を向いた光る瞳
        a0 = b + P(s * 1.0, 3.0, -11.6)
        out.append(K.tube('ant%d' % (s > 0), 'body', 'cr', [a0, a0 + P(s * 3.0, 5.0, -5.0), a0 + P(s * 7.0, 7.0, -6.0)], [0.4, 0.3, 0.0], 4, tip1=True))
    for j in range(3):  # 口の脚
        out.append(K.tube('maxi%d' % j, 'body', 'cr', [b + P((j - 1) * 1.4, 0.4, -11.4), b + P((j - 1) * 1.6, -2.4, -12.4)], [0.6, 0.0], 4, tip1=True))
    # 鋏: 右が大きい
    for nm, s, sc in (('claw_r', -1, 1.8), ('claw_l', 1, 0.7)):  # 12/05: 右の大鋏を 1.35 → 1.8（遠目に寄居蟹と読ませる）
        c = PIV[nm]
        el = c + P(s * 2.0 * sc, 4.6 * sc, -2.0 * sc)  # 上へ畳み、鋏は顔の前に下を向けて構える
        wr = el + P(-s * 1.6, -1.0, -3.4 * sc)
        out.append(K.blob(nm + '_root', nm, 'cr', c + P(0, 0, 0.8), [2.6 * sc + 0.8, 2.4 * sc + 0.6, 2.6 * sc + 0.8], 8, 4))  # 12/05: 付け根の塊を小さく
        out.append(K.tube(nm + '_arm', nm, 'cr', [c + P(0, 0, 1.4), c, el, wr], [2.6 * sc + 0.6, 2.6 * sc + 0.5, 2.4 * sc + 0.4, 2.6 * sc + 0.4], 8))
        palm = wr + P(-s * 0.6, -2.4 * sc, -2.0 * sc)
        out.append(K.blob(nm + '_palm', nm, 'cr', palm, [2.7 * sc, 4.9 * sc, 5.8 * sc], 10, 5, rot=K.rot_m(0, -s * 10, 0)))  # 12/05: 鋏の掌は左右に薄い楕円（本物の寄居蟹の鋏）
        tip = palm + P(0, -4.6 * sc, -3.0 * sc)
        out.append(K.tube(nm + '_fix', nm, 'cr', [palm + P(0, -1.6 * sc, -3.0 * sc), tip + P(-s * 0.6, -1.4 * sc, -2.0 * sc), tip + P(-s * 0.4, -0.2, -4.6 * sc)], [2.0 * sc, 1.4 * sc, 0.0], 6, tip1=True))
        out.append(K.tube(nm + '_dac', nm, 'cr', [palm + P(0, 2.4 * sc, -2.6 * sc), tip + P(s * 0.4, 2.0 * sc, -1.6 * sc), tip + P(s * 0.2, 0.2, -4.4 * sc)], [1.8 * sc, 1.3 * sc, 0.0], 6, tip1=True))
        for j in range(4 if sc > 0.9 else 2):  # 鋏の表の粒（瘤）
            q = palm + P(s * 3.6 * sc, 1.6 - j * 1.2, -1.0 - j * 1.2)
            out.append(K.blob('%s_gr%d' % (nm, j), nm, 'cr', q, [0.9 * sc + 0.3] * 3, 5, 3))
    # 歩く脚: 左右 2 本ずつ（脚の骨ひとつに 2 本）
    for nm, s in (('legs_l', 1), ('legs_r', -1)):
        c = PIV[nm]
        out.append(K.blob(nm + '_hip', nm, 'cr', c + P(-s * 1.0, 0.4, 0), [3.6, 3.2, 6.0], 8, 4))
        for j, (dz, spread) in enumerate(((-3.2, -0.25), (2.8, 0.25))):
            h = c + P(0, 0.2, dz)
            kn = h + P(s * 9.0, 7.0, spread * 10.0)
            an = kn + P(s * 4.6, -9.0, spread * 6.0)
            ft = an + P(s * 1.4, -9.4, spread * 4.0)
            ft[1] = 0.0
            out.append(K.tube('%s_%d' % (nm, j), nm, 'cr', [h + P(-s * 1.4, 0, 0), h, kn, an, ft], [2.2, 2.1, 1.8, 1.4, 0.0], 7, tip1=True))
            out.append(K.blob('%s_kn%d' % (nm, j), nm, 'cr', kn, [2.0, 2.0, 2.0], 6, 3))
    return out


def build(v=None):
    v = v or PICK_V
    k = dict(v=v)
    return shell(k) + body(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 横倒しの鐘（口が前、竜頭が後ろ）',
         'B': 'B 立てた鐘をかぶる（口が下）',
         'C': 'C 斜めの鐘と流木の鐘楼の梁'}


def sil_sheet(out):
    views = [('前', 0, 0), ('横', 90, 0), ('後ろ斜め', 150, 20)]
    W, H = 380, 300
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
            pl = K.render([], yaw, pit, (W, H), 5.0, VIEW_C, bg=(0, 0, 0, 0), extra=[(p, (90, 130, 200)) for p in K.player_box(-26, -8)])
            im.alpha_composite(pl)
            sheet.paste(im, (i * W, y + 30))
        res.append((v, tri_count(F)))
    sheet.save(out)
    print(out, res)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/bell_hermit_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='bell_hermit_' + sys.argv[2])
        print('parts', len(F), 'tris', tri_count(F))
