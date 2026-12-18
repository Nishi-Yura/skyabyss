# -*- coding: utf-8 -*-
"""帯電毛玉 static_puff のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/stpf_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/stpf_gen.py bb <案> <出力.bbmodel>
モチーフ（static_puff_final.py）: 三章の峰・高台を漂う綿毛の塊。人が寄ると 4 秒かけて毛を逆立てて帯電し、跳ぶ放電を撃つ。
前は -Z。骨は今の geo のまま（body の下に四方の房 tuft_n/s/e/w と頂の房 tuft_t。どれも玉の中心の近くで回る）。
丸い綿の玉（表に小さな綿のこぶ）・前髪の房（tuft_n。目に掛かるぎざぎざ）・左右へ張り出す頬の房（tuft_e/w）・
後ろへ流れて上へ跳ねる尾の房（tuft_s）・頂の稲妻の形に縮れた一房（tuft_t。先に火花の粒）・下の短い毛。
関節: 房の根の玉はどれも玉の中に沈める。
材質: wt 白の綿 / lv 藤色の房の奥 / sp 火花（光る）。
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
SKEL = json.loads((ROOT / 'tools/sources/static_puff_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 10, 0)
PICK_V = 'C'
STAGE = 0
UX = np.array((1.0, 0.0, 0.0))
UY = np.array((0.0, 1.0, 0.0))
UZ = np.array((0.0, 0.0, 1.0))
C0 = (0.0, 8.2, 0.0)


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def body(k):
    v = k['v']
    c = P(*C0)
    out = [K.blob('ball', 'body', 'wt', c, [5.6, 6.0, 5.6], 11, 6)]
    if v != 'A':  # 表の綿のこぶ
        for j, (a, e) in enumerate(((40, 15), (140, 10), (220, 20), (320, 5), (90, -30), (270, -25), (180, -35), (0, -40))):
            if j == 7:
                continue   # 顔の前は空ける
            t, f = math.radians(a), math.radians(e)
            p = c + P(4.8 * math.sin(t) * math.cos(f), 5.2 * math.sin(f), 4.8 * math.cos(t) * math.cos(f))
            out.append(K.blob('lump%d' % j, 'body', 'wt', p, [2.1, 1.8, 2.1], 8, 4))
    for j, x in enumerate((-2.0, 0.0, 2.0)):  # 下の短い毛
        b = P(x, 2.8, 0.4 * x)
        out.append(K.tube('under%d' % j, 'body', 'lv', [b + P(0, 1.0, 0), b + P(x * 0.15, -0.8, 0), b + P(x * 0.25, -2.0, 0)], [0.8, 0.5, 0.0], 5, tip1=True))
    return out


def fan(nm, bone, root, dirs, L, r, mat='wt'):
    """根の玉から何本かの尖った房を扇に出す。dirs は (方向, 曲がり) の組"""
    out = []
    for j, (d0, bend) in enumerate(dirs):
        d0 = np.array(d0, float)
        d0 /= np.linalg.norm(d0)
        bend = np.array(bend, float)
        a = root - d0 * 0.6
        m = root + d0 * L * 0.5 + bend * 0.4
        t = root + d0 * L + bend
        out.append(K.tube('%s%d' % (nm, j), bone, mat, [a, m, t], [r, r * 0.8, 0.0], 5, flat=0.5, up=np.cross(d0, UY) if abs(d0[1]) < 0.9 else UX, tip1=True))
    return out


def tufts(k):
    v = k['v']
    L = 1.0 if v == 'A' else 1.2
    out = []
    # 前髪（目に掛かるぎざぎざ）
    r = P(0, 12.2, -3.6)
    out.append(K.blob('nk', 'tuft_n', 'wt', r, [2.6, 1.8, 2.0], 7, 3))
    out += fan('fringe', 'tuft_n', r + P(0, 0.4, -0.8), [((-0.5, -0.5, -1), (-0.3, -1.0, 0.2)), ((0, -0.4, -1), (0, -1.3, 0.3)), ((0.5, -0.5, -1), (0.3, -1.0, 0.2)),
                                                         ((-1.0, -0.2, -0.7), (-0.2, -0.7, 0.1)), ((1.0, -0.2, -0.7), (0.2, -0.7, 0.1))], 2.6 * L, 1.0)
    # 尾（後ろへ流れて上へ跳ねる）
    r = P(0, 12.0, 3.6)
    out.append(K.blob('sk', 'tuft_s', 'wt', r, [2.6, 1.8, 2.0], 7, 3))
    for j, x in enumerate((-1.2, 0.0, 1.2)):
        a = r + P(x, 0, -0.4)
        out.append(K.tube('tail%d' % j, 'tuft_s', 'wt', [a, a + P(x * 0.3, 0.6, 3.2 * L), a + P(x * 0.5, 2.6 * L, 5.4 * L), a + P(x * 0.6, 5.0 * L, 5.8 * L)],
                          [1.2, 1.1, 0.8, 0.0], 5, flat=0.5, up=UX, tip1=True))
    # 頬の房（左右へ張り出す）
    for bone, s in (('tuft_e', 1), ('tuft_w', -1)):
        r = P(s * 4.0, 11.0, 0)
        out.append(K.blob('ck_' + bone[-1], bone, 'wt', r, [1.8, 1.8, 2.4], 7, 3))
        out += fan('cheek_' + bone[-1] + '_', bone, r + P(s * 0.6, 0, 0), [((s, 0.3, -0.4), (0, 0.6, 0)), ((s, 0.0, 0.2), (0, -0.4, 0)), ((s, 0.5, 0.6), (0, 0.8, 0.3))], 4.4 * L, 1.0)
    # 頂の稲妻の房
    r = P(0, 13.4, 0)
    out.append(K.blob('tk', 'tuft_t', 'wt', r, [2.0, 1.6, 2.0], 7, 3))
    T = 1.0 if v == 'A' else 1.2
    zz = [r + P(0, 0.4, 0), r + P(1.0 * T, 2.6 * T, 0), r + P(-0.8 * T, 4.2 * T, 0), r + P(0.9 * T, 6.2 * T, 0), r + P(0.2 * T, 7.4 * T, 0)]
    out.append(K.tube('bolt', 'tuft_t', 'lv', zz, [0.9, 0.75, 0.65, 0.45, 0.0], 5, flat=0.45, up=UZ, tip1=True))
    out.append(K.blob('spark', 'tuft_t', 'sp', zz[-1] + P(0.3, 0.8, 0), [0.55, 0.55, 0.55], 5, 2))
    if v == 'C':
        out.append(K.blob('spark2', 'tuft_t', 'sp', zz[2] + P(-1.0, 0.6, 0.3), [0.35, 0.35, 0.35], 5, 2))
        out.append(K.blob('spark3', 'tuft_t', 'sp', zz[3] + P(1.1, -0.2, -0.3), [0.3, 0.3, 0.3], 5, 2))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return body(k) + tufts(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 帯電毛玉（ラフ）', 'B': 'B 綿のこぶ・房を長く', 'C': 'C B に頂の火花の粒を足す'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', -35, 15)]
    W, H = 300, 300
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('ABC'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 11.0, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/static_puff_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='static_puff')
        print('parts', len(F), 'tris', tri_count(F))
