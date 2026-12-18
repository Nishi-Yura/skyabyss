# -*- coding: utf-8 -*-
"""潮招き tide_beckoner のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/tdbk_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/tdbk_gen.py bb <案> <出力.bbmodel>
モチーフ（tide_beckoner_final.py）: 潮殻の中ボス。片方のはさみだけが大きな山のような蟹（体の幅 4 ブロック）。大鋏を振ると潮が呼ばれる。
座標は geo のまま: root が Y に 180° 回るので前は +Z、大鋏（claw_big）は -X、小鋏は +X。
三段に重なる瓦屋根の甲（寺の屋根。軒の角は反り上がり、棟の両端に鬼瓦）・屋根の上に藤壺の群れ・後ろに折れた帆柱と破れた帆（骨 sw_sail）・
体の 3/4 の長さの大鋏（掌は甲と同じ高さ、指は前へ長い。動く指は上の claw_big_pincer）・細い小鋏・左右 3 本ずつの膝の高い脚・
前の口の石の板・高い柄の目 2 本。
関節: 腕・脚・目の根の玉は胴の中、動く指の根は掌の中、帆の桁は帆柱を貫く。
材質: rf 屋根瓦の灰青 / bd 赤茶の体と脚 / cw 錆びた赤の大鋏 / bn 骨の白（指）/ bc 藤壺 / sl 帆の生成り / wd 帆柱の木 / st 口の石 / ey 目。
光る所は大鋏の指先だけ（絵）。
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
SKEL = json.loads((ROOT / 'tools/sources/tide_beckoner_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (-8, 40, 28)
PICK_V = 'C'
STAGE = 0
UX = np.array((1.0, 0.0, 0.0))
UY = np.array((0.0, 1.0, 0.0))
UZ = np.array((0.0, 0.0, 1.0))


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def rect(y, hx, hz, cz=0.0, up=0.0):
    """8 点の角の丸い四角（角は up だけ反り上がる）"""
    return [P(-hx, y + up, cz - hz), P(0, y, cz - hz * 1.02), P(hx, y + up, cz - hz), P(hx * 1.02, y, cz),
            P(hx, y + up, cz + hz), P(0, y, cz + hz * 1.02), P(-hx, y + up, cz + hz), P(-hx * 1.02, y, cz)]


def roof(nm, y0, y1, hx, hz, top_s, cz, up, th=1.6):
    return K.loft(nm, 'body', 'rf', [rect(y0 - th, hx * 0.92, hz * 0.92, cz, up * 0.6), rect(y0, hx, hz, cz, up),
                                     rect(y0 + (y1 - y0) * 0.45, hx * (0.5 + 0.5 * top_s) * 1.0, hz * (0.5 + 0.5 * top_s), cz, up * 0.3),
                                     rect(y1, hx * top_s, hz * top_s, cz)])


def body(k):
    v = k['v']
    U = 2.0 if v == 'A' else 3.4
    out = [K.blob('shell', 'body', 'bd', P(0, 26, 1), [33, 14, 24], 12, 5)]
    out.append(roof('roof1', 38.5, 45.0, 43, 32, 0.7, 1.0, U))
    out.append(K.loft('wall1', 'body', 'bd', [rect(44.0, 28, 19, 1.0), rect(51.5, 28, 19, 1.0)]))
    out.append(roof('roof2', 51.0, 57.5, 36, 25, 0.62, 1.0, U))
    out.append(K.loft('wall2', 'body', 'bd', [rect(56.5, 18, 9, 5.0), rect(60.5, 18, 9, 5.0)]))
    out.append(roof('roof3', 60.0, 66.5, 24, 13, 0.25, 5.0, U * 0.8))
    out.append(K.tube('ridge', 'body', 'rf', [P(-24, 67.0, 5), P(24, 67.0, 5)], 1.8, 6))
    for s in (1, -1):
        out.append(K.blob('onigawara_' + ('l' if s > 0 else 'r'), 'body', 'rf', P(s * 25.5, 68.4, 5), [2.6, 4.2, 3.6], 7, 3))
    # 前の額の板と口の石の板
    out.append(K.blob('brow', 'body', 'bd', P(0, 35.0, 26.5), [29, 4.2, 2.8], 10, 3))
    out.append(K.blob('mouth', 'body', 'st', P(0, 22.5, 25.2), [12.5, 7.5, 1.8], 9, 3))
    for s in (1, -1):
        out.append(K.blob('mouth_side_' + ('l' if s > 0 else 'r'), 'body', 'st', P(s * 9.0, 22.0, 26.4), [5.0, 6.0, 1.4], 6, 3, rot=K.rot_m(ry=s * 16)))
    # 屋根の上の藤壺
    barn = [(30, 46.2, 18, 2.2), (34, 46.2, -12, 1.6), (24, 58.2, 6, 1.6), (37, 45.4, 6, 1.1), (12, 67.0, 12, 1.3)]
    if v == 'C':
        barn += [(18, 46.2, 26, 1.8), (8, 58.4, 15, 1.4), (38, 45.4, -22, 1.4)]
    for j, (x, y, z, r) in enumerate(barn):
        for s in (1, -1):
            c = P(s * x, y, z)
            out.append(K.tube('barn%d_%s' % (j, 'l' if s > 0 else 'r'), 'body', 'bc', [c + P(0, -r * 0.8, 0), c + P(0, r * 0.7, 0)], [r, r * 0.75], 6))
    # 折れた帆柱
    out.append(K.tube('mast', 'body', 'wd', [P(-7, 52, -7.7), P(-7, 80, -7.7)], [1.6, 1.4], 6))
    out.append(K.tube('mast_top', 'body', 'wd', [P(-7, 79.4, -7.7), P(-9.6, 84.0, -6.6)], [1.3, 0.6], 5))
    return out


def sail(k):
    v = k['v']
    out = [K.tube('yard', 'sw_sail', 'wd', [P(-15, 71.9, -7.6), P(19, 71.9, -7.6)], 1.0, 6)]
    xs = np.linspace(-13, 17, 9)
    drop = [13.0, 10.0, 12.6, 7.4, 11.8, 9.6, 13.4, 6.8, 9.0] if v != 'C' else [14.0, 8.0, 15.0, 6.0, 13.6, 8.4, 15.2, 5.6, 10.4]
    secs = []
    for x, dd in zip(xs, drop):
        sz = 0.25
        secs.append([P(x, 71.0, -7.6 - sz), P(x, 71.0, -7.6 + sz), P(x, 71.0 - dd, -7.6 + sz + 0.8), P(x, 71.0 - dd, -7.6 - sz + 0.8)])
    out.append(K.loft('sail', 'sw_sail', 'sl', secs))
    return out


def eyes(k):
    pv = PIV['eyes']
    out = [K.blob('ek', 'eyes', 'bd', P(0, 23.0, 22.0), [12, 4.5, 3.5], 8, 3)]
    for s in (1, -1):
        sd = 'l' if s > 0 else 'r'
        out.append(K.tube('stalk_' + sd, 'eyes', 'bd', [P(s * 9.0, 24.0, 27.0), P(s * 9.0, 40.0, 29.0), P(s * 9.6, 54.0, 29.6)], [2.4, 2.1, 1.9], 6))
        out.append(K.blob('eye_' + sd, 'eyes', 'ey', P(s * 9.6, 57.0, 30.0), [3.4, 3.4, 3.4], 8, 4))
    return out


def claw_big(k):
    v = k['v']
    S = 1.0 if v == 'A' else 1.1
    out = [K.blob('cbk', 'claw_big', 'cw', P(-30, 25, 6), [6.5, 7.5, 7.5], 7, 3)]
    out.append(K.tube('carm', 'claw_big', 'cw', [P(-30, 25, 8), P(-40, 25, 22), P(-46, 26, 40)], [7.0, 7.6, 8.6], 8))
    secs = []
    for z, rx, ry, cy in ((40, 10, 13, 26), (48, 14 * S, 19 * S, 27), (62, 15 * S, 21 * S, 27), (76, 13 * S, 17 * S, 25), (82, 10 * S, 12 * S, 22)):
        secs.append([P(-48 + rx * math.sin(2 * math.pi * i / 10), cy + ry * math.cos(2 * math.pi * i / 10), z) for i in range(10)])
    out.append(K.loft('palm', 'claw_big', 'cw', secs))
    out.append(K.tube('finger_lo', 'claw_big', 'bn', [P(-48, 14, 76), P(-48, 11, 94 * S), P(-48, 15, 108 * S)], [7.0, 5.0, 0.0], 7, flat=0.7, up=UY, tip1=True))
    for j, (x, y, z) in enumerate(((-50, 50.5, 60), (-45.5, 48.5, 70), (-62, 32, 64))):
        out.append(K.tube('cbarn%d' % j, 'claw_big', 'bc', [P(x, y - 1.5, z), P(x, y + 1.3, z)], [1.9, 1.4], 6))
    return out


def pincer(k):
    v = k['v']
    S = 1.0 if v == 'A' else 1.1
    return [K.blob('pk', 'claw_big_pincer', 'cw', P(-48, 34, 66), [7.0, 6.5, 7.0], 7, 3),
            K.tube('finger_up', 'claw_big_pincer', 'bn', [P(-48, 36, 72), P(-48, 35, 92 * S), P(-48, 27, 109 * S)], [7.5, 5.5, 0.0], 7, flat=0.7, up=UY, tip1=True)]


def claw_small(k):
    out = [K.blob('csk', 'claw_small', 'bd', P(27, 21, 8), [5.0, 5.0, 5.0], 7, 3)]
    out.append(K.tube('csarm', 'claw_small', 'bd', [P(27, 20, 8), P(31, 19, 20), P(33, 18, 30)], [3.6, 3.8, 4.4], 7))
    out.append(K.blob('cshand', 'claw_small', 'cw', P(33, 17.5, 35.5), [6.5, 7.5, 7.5], 8, 3))
    out.append(K.tube('csf_lo', 'claw_small', 'bn', [P(33, 12.5, 40), P(33, 11.5, 48), P(33, 13.5, 54)], [2.8, 2.0, 0.0], 5, tip1=True))
    out.append(K.tube('csf_up', 'claw_small', 'bn', [P(33, 21.5, 40), P(33, 21.0, 48), P(33, 17.0, 54)], [2.6, 1.9, 0.0], 5, tip1=True))
    return out


def leg(k, bone):
    pv = PIV[bone]
    s = 1 if pv[0] > 0 else -1
    z0 = pv[2]
    kn = P(s * 50, 37, z0 * 1.9)
    ft = P(s * 62, 0.5, z0 * 2.2)
    out = [K.blob('lk_' + bone, bone, 'bd', P(s * 21, 18, z0 * 0.9), [5.5, 5.5, 5.5], 7, 3)]
    out.append(K.tube('thigh_' + bone, bone, 'bd', [P(s * 22, 18, z0 * 0.92), P(s * 38, 30, z0 * 1.45), kn], [4.2, 3.8, 3.4], 7))
    out.append(K.tube('shin_' + bone, bone, 'bd', [kn, kn + (ft - kn) * 0.5 + P(s * 1.5, 0, 0), ft], [3.6, 2.6, 0.0], 7, tip1=True))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    out = body(k) + sail(k) + eyes(k) + claw_big(k) + pincer(k) + claw_small(k)
    for sd in 'lr':
        for i in (1, 2, 3):
            out += leg(k, 'leg_%s%d' % (sd, i))
    return out


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 潮招き（ラフ）', 'B': 'B 軒の反りと大鋏を大きく', 'C': 'C B に藤壺を増やし、帆を長く破る'}


def sil_sheet(out):
    views = [('前', 180, 8), ('横', 90, 5), ('斜め', 145, 18)]   # geo の前は +Z
    W, H = 340, 300
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('ABC'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 2.2, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/tide_beckoner_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='tide_beckoner')
        print('parts', len(F), 'tris', tri_count(F))
