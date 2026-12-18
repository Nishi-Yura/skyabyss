# -*- coding: utf-8 -*-
"""大海月の巫女 jelly_priestess のメッシュの出発点（12/04 夜、docs/STYLE.md。道具は lordmesh.py）。

  python -I tools/models/mob/jprie_gen.py sil [<出力.png>]        # シルエット 3 案（傘の形が違う 3 つ）
  python -I tools/models/mob/jprie_gen.py bb <案> <出力.bbmodel>
モチーフ（JellyPriestess.java）: 沈んだ神殿の中ボス。珊瑚の中庭に漂う大きな海月と、その傘の下に吊られた巫女。触手で払い、毒を降らせ、傘を縮めて輪を打つ。
人の形にしない: 巫女は人でなく、傘の下に吊られた白い薄布の繭（中に光る核が透ける）。頭の代わりに細い棘の冠と一つの光。
神殿の守り手（帆立と珊瑚の殻）と違えて、薄紫の透ける傘・紫の触手・白い繭・紫の光。骨の名前と支点は今の geo と同じ（前 = -Z、右 = -X）。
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
SKEL = json.loads((ROOT / 'tools/sources/jelly_priestess_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 30, 0)
PICK_V = 'A'


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def ring(y, r, n=16, scallop=0.0, rz=None):
    rz = rz if rz is not None else r
    out = []
    for i in range(n):
        a = 2 * math.pi * i / n
        rr = 1.0 + (scallop if i % 2 == 0 else -scallop)
        out.append(P(math.sin(a) * r * rr, y, -math.cos(a) * rz * rr))
    return out


# ---- 傘 ------------------------------------------------------------------
def bell(k):
    v = k['v']
    out = []
    b = PIV['bell']
    if v == 'A':  # 高い鐘形の傘
        prof = [(41.0, 14.6, 0.06), (43.0, 14.0, 0.03), (48.0, 12.6, 0.0), (53.0, 10.4, 0.0), (57.0, 7.4, 0.0), (59.4, 3.6, 0.0)]
        top = P(0, 60.4, 0)
    elif v == 'B':  # 平たい皿の傘（水海月）
        prof = [(42.0, 17.6, 0.06), (44.0, 17.0, 0.03), (47.0, 14.6, 0.0), (49.4, 10.0, 0.0), (50.6, 5.0, 0.0)]
        top = P(0, 51.0, 0)
    else:  # C 四角い箱の傘（箱海月）: 角が 4 つ
        prof = [(41.0, 13.6, 0.0), (47.0, 13.0, 0.0), (53.0, 11.6, 0.0), (57.0, 8.0, 0.0)]
        top = P(0, 58.0, 0)
    rings = []
    for i, (y, r, sc) in enumerate(prof):
        rg = ring(y, r, 16, sc)
        if v == 'C':
            rg = [p * P(1.0 + 0.18 * abs(math.cos(2 * math.atan2(p[0], -p[2]))), 1, 1.0 + 0.18 * abs(math.cos(2 * math.atan2(p[0], -p[2])))) + P(0, p[1] * 0, 0) for p in rg]
            rg = [P(p[0], y, p[2]) for p in rg]
        rings.append(rg)
    # 傘の内側（下の口から少し上へくぼむ）で閉じる
    inner = ring(prof[0][0] + 3.0, prof[0][1] * 0.72, 16)
    out.append(K.loft('dome', 'bell', 'je', rings + [inner], tip1=None))
    out.append(K.blob('domecap', 'bell', 'je', top - P(0, 1.2, 0), [prof[-1][1] + 0.4, 1.6, prof[-1][1] + 0.4], 10, 3))
    out.append(K.blob('inner', 'bell', 'je2', P(0, prof[0][0] + 3.4, 0), [prof[0][1] * 0.74, 1.2, prof[0][1] * 0.74], 12, 3))
    # 生殖腺の 4 つの馬蹄（傘の中に透けて光る、水海月の印）
    ys = [q[0] for q in prof]
    rs = [q[1] for q in prof]
    ymid = (prof[2][0] + prof[3][0]) * 0.5
    for j in range(4):  # 傘の横の面に貼る U の字（面の上 0.4）
        a0 = math.pi / 4 + j * math.pi / 2
        pts = []
        for t in np.linspace(-2.2, 2.2, 7):
            yy = ymid + 2.8 * math.cos(t)
            rr = float(np.interp(yy, ys, rs)) + 0.4
            aa = a0 + 0.22 * math.sin(t)
            pts.append(P(math.sin(aa) * rr, yy, -math.cos(aa) * rr))
        out.append(K.tube('gonad%d' % j, 'bell', 'gl', pts, 0.8, 5))
    # 傘の縁の短い触手の房（24 本）
    y0, r0 = prof[0][0], prof[0][1]
    for j in range(24):
        a = 2 * math.pi * (j + 0.5) / 24
        q = P(math.sin(a) * r0 * 0.98, y0 + 0.4, -math.cos(a) * r0 * 0.98)
        o = P(math.sin(a), 0, -math.cos(a))
        out.append(K.tube('fringe%d' % j, 'bell', 'tn', [q + P(0, 1.0, 0) - o * 0.8, q + P(0, -3.0, 0) + o * 0.6, q + P(0, -5.6 - (j % 3), 0) + o * 0.4], [0.55, 0.4, 0.0], 4, tip1=True))
    # 縁の感覚器（8 つの小さな光の点）
    for j in range(8):
        a = 2 * math.pi * j / 8
        out.append(K.blob('rhop%d' % j, 'bell', 'gl', P(math.sin(a) * r0 * 1.02, y0 + 1.0, -math.cos(a) * r0 * 1.02), [0.7, 0.7, 0.7], 4, 2))
    return out


# ---- 触手 ----------------------------------------------------------------
def tentacles(k):
    out = []
    for i in range(8):
        t = PIV['tent%d' % i]
        o = P(t[0], 0, t[2]) / max(1e-6, np.hypot(t[0], t[2]))
        side = np.cross(o, P(0, 1, 0))
        ln = 38.0 if i in (4, 5, 6, 7) else 32.0
        pts, rad = [], []
        for j in range(8):
            u = j / 7
            y = t[1] + 2.0 - u * ln
            wob = math.sin(u * 6.0 + i) * 2.4 * u
            pts.append(t + P(0, 2.0 - u * ln, 0) - o * (1.2 - u * 3.0) + side * wob)
            rad.append(1.6 * (1 - u) + 0.3 * u)
        rad[-1] = 0.0
        out.append(K.tube('tent%d_t' % i, 'tent%d' % i, 'tn', pts, rad, 6, tip1=True))
        # 触手の刺胞の帯（節ごとの小さな膨らみ）
        for j in (2, 4):
            out.append(K.blob('tent%d_n%d' % (i, j), 'tent%d' % i, 'tn', pts[j], [rad[j] * 1.6, 0.9, rad[j] * 1.6], 6, 2))
    return out


# ---- 巫女（繭） ------------------------------------------------------------
def priest(k):
    out = []
    p = PIV['priest']
    ph = PIV['phead']
    # 傘の口から吊る 4 本の口腕（薄布のひだ）
    for j in range(4):
        a = math.pi / 4 + j * math.pi / 2
        o = P(math.sin(a), 0, -math.cos(a))
        out.append(K.tube('oral%d' % j, 'priest', 'vl', [P(0, 44.0, 0) + o * 2.0, p + o * 4.4 + P(0, -6.0, 0), p + o * 3.0 + P(0, -18.0, 0), p + o * 1.6 + P(0, -26.0, 0)], [1.4, 1.8, 1.4, 0.0], 5, flat=0.3, up=(0, 1, 0), tip1=True))
    # 繭: 上が細く、中ほどが膨らみ、下で裂けて垂れる薄布
    prof = [(42.0, 2.2), (39.0, 4.4), (34.0, 6.0), (28.0, 6.4), (22.0, 5.4), (17.0, 3.6)]
    rings = [ring(y, r, 12, 0.08 if y < 30 else 0.0) for y, r in prof]
    out.append(K.loft('cocoon', 'priest', 'vl', rings, tip1=P(0, 13.0, 0.0)))
    # 繭の裂け目から透ける核（光）と、裂け目の縁
    out.append(K.blob('core', 'phead', 'gl', P(0, 29.0, -5.8), [2.5, 6.2, 1.7], 6, 3))  # 12/05: 繭の外へ出して前から見える縦の眼に  # phead = 繭の中の核（頷くと核が揺れる）
    for s in (-1, 1):
        out.append(K.tube('slit%d' % (s > 0), 'priest', 'tn', [P(s * 1.2, 35.6, -5.0), P(s * 2.5, 29.0, -6.6), P(s * 1.2, 22.4, -5.4)], [0.8, 1.1, 0.7], 5))  # 縁は触手の紫（瞼）
    # 繭を巻く金の細い鎖（神殿の祭具の名残）
    for j, y in enumerate((36.0, 24.0)):
        r = 5.6 if j == 0 else 5.8
        pts = [P(math.sin(a) * r, y + 1.4 * math.sin(a), -math.cos(a) * r) for a in np.linspace(0, 2 * math.pi, 13)]
        out.append(K.tube('chain%d' % j, 'priest', 'au', pts, 0.35, 4))
    # 頭の代わり: 繭の下端（phead）に細い棘の冠と一つの光。巫女は逆さに吊られている
    out.append(K.blob('crownb', 'priest', 'vl', ph + P(0, -18.6, 0), [2.6, 2.0, 2.6], 8, 3))
    for j in range(7):
        a = 2 * math.pi * j / 7
        q = ph + P(math.sin(a) * 2.0, -19.6, -math.cos(a) * 2.0)
        out.append(K.tube('spike%d' % j, 'priest', 'au', [q + P(0, 1.0, 0), q + P(math.sin(a) * 1.8, -4.4 - (j % 2) * 1.6, -math.cos(a) * 1.8)], [0.4, 0.0], 4, tip1=True))
    out.append(K.blob('peye', 'priest', 'gl', ph + P(0, -21.2, -0.4), [1.5, 2.0, 1.5], 6, 3))
    out.append(K.tube('pstem', 'phead', 'vl', [ph + P(0, 2.4, 0), ph + P(0, -6.0, -2.0)], [1.6, 1.6], 6))
    return out


def build(v=None):
    v = v or PICK_V
    k = dict(v=v)
    return bell(k) + tentacles(k) + priest(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 高い鐘形の傘（4 つの馬蹄の光）',
         'B': 'B 平たい皿の傘（水海月）',
         'C': 'C 四角い箱の傘（箱海月）'}


def sil_sheet(out):
    views = [('前', 0, 0), ('横', 90, 0), ('後ろ斜め', 150, 20)]
    W, H = 380, 340
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    res = []
    for r, v in enumerate('ABC'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            im = K.render(F, yaw, pit, (W, H), 4.4, VIEW_C, flat=(200, 190, 180))
            pl = K.render([], yaw, pit, (W, H), 4.4, VIEW_C, bg=(0, 0, 0, 0), extra=[(p, (90, 130, 200)) for p in K.player_box(-26, -14)])
            im.alpha_composite(pl)
            sheet.paste(im, (i * W, y + 30))
        res.append((v, tri_count(F)))
    sheet.save(out)
    print(out, res)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/jelly_priestess_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='jelly_priestess_' + sys.argv[2])
        print('parts', len(F), 'tris', tri_count(F))
