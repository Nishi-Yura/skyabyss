# -*- coding: utf-8 -*-
"""雷角の兜虫 horn_beetle のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/hbtl_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/hbtl_gen.py bb <案> <出力.bbmodel>
モチーフ（horn_beetle_final.py）: 雷晶の空洞の道中の敵。頭を上げて二本の角の間に雷を溜め、前へ放つ（bolt で head が 22° 上がる）。前は -Z、_l は +X。
ヘラクレス型の上下二本の角（上の角は胸の盾から前へ伸びて先が下へ曲がり、下の角は小さな頭から前へ伸びて先が上へ反る。間の隙間が雷の溜まる所）・
高く丸い藍の鞘翅（真ん中の合わせ目）・胸の盾（head の骨）・片側 3 本の節の脚（前は前へ、後ろは後ろへ開く。先は白い爪）。
光る所は二本の角の向き合う内側の縁だけ（絵で描く）。
材質: sh 濃い藍の殻 / ul 黒い藍の腹と脚 / bn 骨の白の爪 / ey 琥珀の目。
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
SKEL = json.loads((ROOT / 'tools/sources/horn_beetle_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 9, -4)
PICK_V = 'D'
STAGE = 0


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def _fb(y0):
    def fn(p, d):
        q = p.copy()
        q[1] = max(q[1], y0)
        return q
    return fn


def body(k):
    v = k['v']
    out = []
    out.append(K.blob('elytra', 'body', 'sh', P(0, 9.6, 1.6), [6.7, 5.2, 7.9], 12, 5, fn=_fb(5.6)))
    out.append(K.blob('belly', 'body', 'ul', P(0, 6.6, 1.0), [5.4, 1.9, 6.8], 10, 4))
    out.append(K.blob('scutellum', 'body', 'sh', P(0, 13.6, -4.6), [2.2, 0.8, 1.6], 6, 3))
    for s in (-1, 1):  # 鞘翅の縁の張り出し
        out.append(K.tube('rim%d' % (s > 0), 'body', 'sh', [P(s * 6.3, 7.0, -4.8), P(s * 6.9, 6.8, 1.6), P(s * 6.0, 7.0, 8.6)], [0.75, 0.85, 0.7], 5))
    return out


def head(k):
    v = k['v']
    out = []
    w = 1.15 if v == 'C' else 1.0
    out.append(K.blob('pronotum', 'head', 'sh', P(0, 10.8, -9.2), [5.6 * w, 3.4, 3.8], 10, 4))
    out.append(K.tube('neck', 'head', 'ul', [P(0, 8.6, -5.2), P(0, 8.4, -8.0)], [3.6, 3.2], 8))
    if v == 'C':
        for s in (-1, 1):
            out.append(K.tube('flare%d' % (s > 0), 'head', 'sh', [P(s * 5.0, 11.0, -9.4), P(s * 7.6, 12.6, -10.6)], [1.1, 0.0], 5, tip1=True))
    out.append(K.blob('face', 'head', 'ul', P(0, 8.2, -13.2), [2.9, 2.2, 2.0], 8, 4))
    for s in (-1, 1):
        out.append(K.blob('eye%d' % (s > 0), 'head', 'ey', P(s * 2.7, 8.9, -13.9), [0.6, 0.7, 0.6], 5, 3))
    # 上の角（胸の盾から前へ、先は下へ）と下の角（頭から前へ、先は上へ）
    out.append(K.tube('horn_up', 'head', 'sh', [P(0, 12.6, -9.6), P(0, 15.0, -13.4), P(0, 16.8, -17.6), P(0, 16.6, -21.0), P(0, 14.6, -23.6)], [1.9, 1.6, 1.25, 0.9, 0.0], 7, tip1=True, flat=0.8, up=(1, 0, 0)))
    if v == 'B':  # 上の角の内側の歯
        for i, z in enumerate((-15.6, -18.6)):
            out.append(K.tube('tooth%d' % i, 'head', 'sh', [P(0, 15.4 + i * 0.6, z), P(0, 14.0 + i * 0.6, z - 0.5)], [0.6, 0.0], 4, tip1=True))
    out.append(K.tube('horn_lo', 'head', 'sh', [P(0, 7.8, -13.0), P(0, 8.2, -16.6), P(0, 8.8, -20.0), P(0, 10.4, -22.8), P(0, 12.0, -24.4)], [1.5, 1.3, 1.05, 0.7, 0.0], 7, tip1=True, flat=0.8, up=(1, 0, 0)))
    return out


def legs(k):
    out = []
    for bone, s in (('legs_l', 1), ('legs_r', -1)):
        for i, (z0, kz, fz) in enumerate(((-4.4, -8.4, -11.8), (0.4, 0.6, 1.6), (4.6, 9.4, 12.6))):
            a = P(s * 4.0, 6.4, z0)
            kn = P(s * 9.6, 7.6, kz)
            ft = P(s * 11.2, 0.3, fz)
            out.append(K.tube('coxa_%s%d' % (bone[-1], i), bone, 'ul', [a + P(-s * 1.0, 0.2, 0), a, kn], [1.2, 1.1, 0.9], 5))
            out.append(K.tube('tibia_%s%d' % (bone[-1], i), bone, 'ul', [kn, kn + (ft - kn) * 0.55 + P(s * 0.4, 0, 0), ft + P(0, 0.6, 0)], [0.9, 0.75, 0.55], 5))
            out.append(K.tube('spur_%s%d' % (bone[-1], i), bone, 'ul', [kn + (ft - kn) * 0.5, kn + (ft - kn) * 0.5 + P(s * 1.0, 0.4, 0)], [0.35, 0.0], 3, tip1=True))
            out.append(K.tube('claw_%s%d' % (bone[-1], i), bone, 'bn', [ft + P(0, 0.6, 0), ft + P(s * 0.4, -0.1, (ft[2] - kn[2]) * 0.08)], [0.42, 0.0], 3, tip1=True))
    return out

def body_d(k):
    """D: tall elytra dome with three thunder-crystal clusters breaking through, wide rim"""
    out = []
    out.append(K.blob('elytra', 'body', 'sh', P(0, 10.0, 1.6), [6.9, 5.8, 8.0], 12, 5, fn=_fb(5.6)))
    out.append(K.blob('belly', 'body', 'ul', P(0, 6.6, 1.0), [5.4, 1.9, 6.8], 10, 4))
    out.append(K.blob('scutellum', 'body', 'sh', P(0, 14.0, -4.4), [2.2, 0.8, 1.6], 6, 3))
    for s in (-1, 1):
        out.append(K.tube('rim%d' % (s > 0), 'body', 'sh', [P(s * 6.5, 7.0, -4.8), P(s * 7.2, 6.8, 1.6), P(s * 6.2, 7.0, 8.6)], [0.8, 0.95, 0.75], 5))
    for i, (c, d, ln) in enumerate(((P(2.6, 14.6, 3.0), (0.35, 1, 0.25), 5.4), (P(-2.4, 14.4, 5.2), (-0.4, 1, 0.45), 4.4), (P(0.6, 13.2, 7.4), (0.1, 0.7, 1), 3.6))):
        d = np.array(d) / np.linalg.norm(d)
        out.append(K.tube('crys%d' % i, 'body', 'cr', [c - d * 0.8, c + d * ln], [1.25, 0.0], 4, tip1=True, phase=0.4 * i))
        sd = np.cross(d, (0, 0, 1.0)); sd = sd / max(np.linalg.norm(sd), 1e-6)
        out.append(K.tube('crys%db' % i, 'body', 'cr', [c - d * 0.5 + sd * 0.4, c + d * ln * 0.55 + sd * 1.0], [0.8, 0.0], 4, tip1=True))
    return out


def head_d(k):
    """D: wide pronotum with side stubs, upper horn shaped as a lightning bolt (zigzag blade), forked lower horn"""
    out = []
    out.append(K.blob('pronotum', 'head', 'sh', P(0, 11.0, -9.2), [6.2, 3.6, 3.9], 10, 4))
    out.append(K.tube('neck', 'head', 'ul', [P(0, 8.6, -5.2), P(0, 8.4, -8.0)], [3.6, 3.2], 8))
    for s in (-1, 1):
        out.append(K.tube('flare%d' % (s > 0), 'head', 'sh', [P(s * 5.2, 11.4, -9.6), P(s * 7.4, 13.4, -11.4)], [1.2, 0.0], 5, tip1=True))
    out.append(K.blob('face', 'head', 'ul', P(0, 8.2, -13.2), [2.9, 2.2, 2.0], 8, 4))
    for s in (-1, 1):
        out.append(K.blob('eye%d' % (s > 0), 'head', 'ey', P(s * 2.7, 8.9, -13.9), [0.65, 0.75, 0.65], 5, 3))
    zig = [P(0, 12.8, -9.4), P(0, 16.6, -12.8), P(0, 15.0, -15.2), P(0, 18.4, -18.4), P(0, 16.6, -20.4), P(0, 17.0, -22.6), P(0, 14.4, -24.2)]
    out.append(K.tube('horn_up', 'head', 'sh', zig, [2.1, 1.8, 1.6, 1.35, 1.05, 0.7, 0.0], 6, tip1=True, flat=0.75, up=(1, 0, 0)))
    out.append(K.tube('horn_lo', 'head', 'sh', [P(0, 7.8, -13.0), P(0, 8.2, -16.4), P(0, 9.0, -19.4), P(0, 10.6, -21.6), P(0, 12.0, -22.6)], [1.6, 1.4, 1.15, 0.8, 0.0], 6, tip1=True, flat=0.8, up=(1, 0, 0)))
    for s in (-1, 1):  # 下の角の先の二股
        out.append(K.tube('fork%d' % (s > 0), 'head', 'sh', [P(0, 9.0, -19.2), P(s * 1.4, 10.4, -20.6), P(s * 1.9, 11.8, -21.2)], [0.7, 0.5, 0.0], 4, tip1=True))
    return out


def legs_d(k):
    out = []
    for bone, s in (('legs_l', 1), ('legs_r', -1)):
        for i, (z0, kz, fz) in enumerate(((-4.4, -8.4, -11.8), (0.4, 0.6, 1.6), (4.6, 9.4, 12.6))):
            a = P(s * 4.0, 6.4, z0)
            kn = P(s * 9.8, 8.0, kz)
            ft = P(s * 11.4, 0.3, fz)
            out.append(K.tube('coxa_%s%d' % (bone[-1], i), bone, 'ul', [a + P(-s * 1.0, 0.2, 0), a, kn], [1.4, 1.35, 1.0], 5, flat=0.6, up=(0, 1, 0)))
            out.append(K.tube('tibia_%s%d' % (bone[-1], i), bone, 'ul', [kn, kn + (ft - kn) * 0.55 + P(s * 0.4, 0, 0), ft + P(0, 0.6, 0)], [0.95, 0.85, 0.6], 5))
            for j, t in enumerate((0.35, 0.7)):
                m = kn + (ft - kn) * t
                out.append(K.tube('spur_%s%d_%d' % (bone[-1], i, j), bone, 'ul', [m, m + P(s * 1.0, 0.3, 0)], [0.35, 0.0], 3, tip1=True))
            out.append(K.tube('claw_%s%d' % (bone[-1], i), bone, 'bn', [ft + P(0, 0.6, 0), ft + P(s * 0.4, -0.1, (ft[2] - kn[2]) * 0.08)], [0.45, 0.0], 3, tip1=True))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    if v == 'D':
        return body_d(k) + head_d(k) + legs_d(k)
    return body(k) + head(k) + legs(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 上下二本の角（ラフ）', 'B': 'B 上の角の内側の歯', 'C': 'C 胸の盾の左右の張り出し', 'D': 'D 稲妻の形の上の角・二股の下の角・鞘翅を破る雷晶'}


def sil_sheet(out):
    views = [('前', 0, 10), ('横', 90, 5), ('斜め', -35, 20)]
    W, H = 300, 230
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('BD'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 7.5, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/horn_beetle_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='horn_beetle')
        print('parts', len(F), 'tris', tri_count(F))
