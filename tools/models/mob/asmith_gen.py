# -*- coding: utf-8 -*-
"""灰の鍛え手 ash_smith（中ボス）のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/asmith_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/asmith_gen.py bb <案> <出力.bbmodel>
モチーフ（ash_smith_final.py）: 背を丸めた巨体の鍛冶。前へ突き出た大きな鉄の兜（覗きの溝・顎の格子 5 本・頭頂に前へ伸びる金床の角）、
腹は炉（前の焚き口だけ光る）、膝までの厚い前掛け（怒ると隠れる骨 apron）。右は積み板の肩当て（上の 2 枚は浮く）と鉄の籠手で大鎚、
左は革巻きの細い腕で火箸。背の鞴は左が大きく右が小さい。前は +Z（root の 180° で返る）。骨は今の geo のまま。
大鎚は socket_main（柄は手を通って縦、頭は下）、火箸は socket_off（前へ水平）に付ける（箱の模型と同じ位置）。
tube の flat は「up と進む向きの両方に直交する向き」をつぶす（前後に薄くしたい縦の板は up=(1,0,0)）。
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
SKEL = json.loads((ROOT / 'tools/sources/ash_smith_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 40, 5)
PICK_V = 'A'
STAGE = 0
SQ = math.pi / 4  # 4 辺の筒を四角に


# 敵の武器（受け口の骨の形）は体と別のメッシュにする（lordmesh install → install_lowpoly.py --split。LowPolyGeoRenderer の OwnWeaponLayer が描く）
SPLIT = ('socket_main', 'socket_off',)


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def trunk(k):
    out = []
    # 丸めた背の胴（前へ傾く）。左右に広く、前後はやや薄い
    out.append(K.tube('chest', 'body', 'ir', [P(0, 31, 2), P(0, 44, 4), P(0, 58, 7), P(0, 68, 11), P(0, 72, 14)], [15, 20, 22, 18, 11], 8, flat=0.62, up=(1, 0, 0), phase=math.pi / 8))
    out.append(K.blob('hump', 'body', 'ir', P(0, 62, -2), [17, 11, 9], 7, 4))
    out.append(K.tube('collar', 'body', 'br', [P(0, 66, 11), P(0, 69, 13)], [18.5, 12], 8, flat=0.66, up=(1, 0, 0), phase=math.pi / 8))  # 青銅の首の箍
    # 腹の炉: 箍の巻いた樽、前に焚き口
    out.append(K.tube('furnace', 'belly', 'ir', [P(0, 19, 4), P(0, 23, 5), P(0, 30, 6), P(0, 35, 5)], [10, 13, 13.5, 12], 8, phase=math.pi / 8))
    for i, y in enumerate((22.5, 31.5)):
        out.append(K.tube('hoop%d' % i, 'belly', 'br', [P(0, y, 5), P(0, y + 1.6, 5)], [13.9, 14.0], 8, phase=math.pi / 8))
    out.append(K.tube('firebox', 'belly', 'ir', [P(0, 27, 15), P(0, 27, 19.5)], [8.4, 8.0], 4, phase=SQ, flat=0.7, up=(1, 0, 0)))  # 焚き口の枠
    out.append(K.tube('fire', 'belly', 'gl', [P(0, 27, 17.5), P(0, 27, 19.7)], [6.4, 6.4], 4, phase=SQ, flat=0.7, up=(1, 0, 0)))  # 奥の火
    for i in range(4):
        x = -4.2 + i * 2.8
        out.append(K.tube('grate%d' % i, 'belly', 'ir', [P(x, 22.0, 19.9), P(x, 32.0, 19.9)], [0.55, 0.55], 4, phase=SQ))
    # 前掛け（怒ると隠れる）: 厚い革の板、膝まで
    out.append(K.tube('apron_plate', 'apron', 'le', [P(0, 19.5, 15.4), P(0, 14, 16.4), P(0, 9, 17.0), P(0, 3.5, 17.4)], [11.0, 12.0, 11.5, 10.5], 6, flat=0.14, up=(1, 0, 0), phase=0))
    for s in (-1, 1):
        out.append(K.blob('apron_rivet%d' % (s > 0), 'apron', 'br', P(s * 8.0, 15.0, 17.7), [1.1, 1.1, 0.7], 5, 3))
    return out


def head(k):
    v = k['v']
    out = []
    if v == 'A':  # 前へ突き出た桶の兜
        out.append(K.tube('helm', 'head', 'ir', [P(0, 57, 14), P(0, 58, 24), P(0, 58, 35), P(0, 57, 40)], [11, 14, 14, 11.5], 8, flat=0.9, up=(0, 1, 0), phase=math.pi / 8))
    elif v == 'B':  # 丸い釜の兜と煙突
        out.append(K.blob('helm', 'head', 'ir', P(0, 57, 28), [14, 13, 13], 8, 5))
        out.append(K.tube('chimney', 'head', 'ir', [P(-5, 66, 24), P(-5.5, 76, 22), P(-6, 80, 21)], [3.2, 2.8, 3.4], 6))
    else:  # 金床そのものの頭
        out.append(K.tube('helm', 'head', 'ir', [P(0, 50, 18), P(0, 52, 30), P(0, 50, 40)], [10, 12, 9], 4, phase=SQ, flat=1.0))
        out.append(K.tube('anvil_top', 'head', 'ir', [P(0, 63, 14), P(0, 64, 30), P(0, 63, 42)], [8, 9, 7], 4, phase=SQ, flat=0.45, up=(0, 0, 1)))
    out.append(K.tube('jaw', 'head', 'ir', [P(0, 46, 21), P(0, 45.5, 33), P(0, 46.5, 39)], [10, 10, 8], 6, flat=0.45, up=(1, 0, 0), phase=math.pi / 6))
    zf = 40.8 if v != 'B' else 41.2
    out.append(K.tube('visor', 'head', 'gl', [P(-9, 60.5, zf - 1.4), P(0, 60.5, zf), P(9, 60.5, zf - 1.4)], [1.3, 1.3, 1.3], 4, phase=SQ))  # 覗きの溝
    for i in range(5):  # 顎の格子
        x = -6.0 + i * 3.0
        out.append(K.tube('grill%d' % i, 'head', 'ir', [P(x, 45.0, zf - 3.2 - abs(x) * 0.25), P(x, 53.5, zf - 1.6 - abs(x) * 0.25)], [0.8, 0.8], 4, phase=SQ))
    out.append(K.tube('mouth', 'head', 'dk', [P(0, 46.5, zf - 6.0), P(0, 53.0, zf - 4.6)], [6.5, 6.5], 4, phase=SQ, flat=0.4, up=(1, 0, 0)))  # 格子の奥の暗がり
    if v in ('A', 'C'):  # 頭頂の金床の角（前へ）
        y0 = 70 if v == 'A' else 67
        out.append(K.tube('anvil', 'head', 'ir', [P(0, y0, 16), P(0, y0 + 1, 30)], [5.5, 5.0], 4, phase=SQ, flat=0.6, up=(0, 0, 1)))
        out.append(K.tube('horn', 'head', 'ir', [P(0, y0 + 1, 29), P(0, y0 + 1.6, 38), P(0, y0 + 0.6, 47)], [3.6, 2.4, 0.0], 6, tip1=True))
    return out


def arms(k):
    out = []
    # 右: 積み板の肩当て（上の 2 枚は浮く）・鉄の籠手・大鎚
    a, f, s = PIV['arm_r'], PIV['forearm_r'], PIV['socket_main']
    out.append(K.blob('sh_r', 'arm_r', 'ir', a + P(1.5, 0, 0), [9.5, 8.5, 8.5], 7, 4))
    for i in range(4):
        gap = 2.2 if i >= 2 else 0.0
        c = a + P(-3.0 - i * 0.6, 4.0 + i * 3.4 + gap * (i - 1), 0)
        r = 13.0 - i * 2.2
        out.append(K.tube('plate%d' % i, 'arm_r', 'ir', [c - P(0, 1.4, 0), c + P(0, 1.4, 0)], [r, r * 0.96], 6, phase=math.pi / 6, flat=0.8, up=(0, 0, 1)))
    out.append(K.tube('up_r', 'arm_r', 'ir', [a + P(0, -1, 0), f + P(0, 1, 0)], [6.5, 6.0], 7))
    out.append(K.tube('gaunt_r', 'forearm_r', 'ir', [f + P(0, 4.5, 0), f + P(0, 0, 0), f + P(-0.4, -8, 0), f + P(-0.5, -13, 0)], [5.6, 6.2, 7.4, 7.8], 7))
    out.append(K.tube('cuff_r', 'forearm_r', 'br', [f + P(-0.4, -9, 0), f + P(-0.45, -11, 0)], [8.2, 8.3], 7))
    out.append(K.blob('fist_r', 'forearm_r', 'ir', s + P(0, 0.5, 0), [5.4, 5.0, 5.4], 6, 4))
    out.append(K.tube('handle', 'socket_main', 'le', [s + P(0, -24.0, 0), s + P(0, 9.5, 0)], [1.9, 1.8], 6))
    hh = s + P(0, -30.0, 0)
    out.append(K.tube('hammer', 'socket_main', 'ir', [hh + P(0, 0, -16), hh + P(0, 0, -12), hh + P(0, 0, 12), hh + P(0, 0, 16)], [7.4, 9.0, 9.0, 7.8], 4, phase=SQ))
    out.append(K.tube('hammer_band', 'socket_main', 'br', [hh + P(0, 0, -2.0), hh + P(0, 0, 2.0)], [9.6, 9.6], 4, phase=SQ))
    # 左: 革巻きの細い腕・火箸
    a, f, s = PIV['arm_l'], PIV['forearm_l'], PIV['socket_off']
    out.append(K.blob('sh_l', 'arm_l', 'le', a + P(-3.0, 0.5, 0), [7.0, 5.6, 6.2], 6, 4))  # 肩は胴へ沈める
    out.append(K.tube('up_l', 'arm_l', 'le', [a + P(0, -1, 0), f + P(0, 1, 0)], [4.0, 3.4], 6))
    out.append(K.tube('fore_l', 'forearm_l', 'le', [f + P(0, 4.0, 0), f + P(0, 0, 0), f + P(0.2, -8, 0.4), s + P(0, 2.4, 0.6)], [3.2, 3.5, 3.2, 3.0], 6))
    out.append(K.blob('hand_l', 'forearm_l', 'le', s + P(0, 0.6, 1.0), [3.4, 3.2, 3.6], 6, 3))
    for j in (-1, 1):  # 火箸の二本の脚（前へ開いて先で鉤）
        out.append(K.tube('tong%d' % (j > 0), 'socket_off', 'ir', [s + P(j * 0.4, 0.6, -5), s + P(j * 0.9, 0.6, 12), s + P(j * 2.6, 0.6, 24), s + P(j * 1.6, 0.6, 30)], [0.8, 0.8, 0.7, 0.5], 5))
    out.append(K.blob('tong_pin', 'socket_off', 'br', s + P(0, 0.6, 7), [1.6, 1.6, 1.4], 5, 3))
    return out


def back(k):
    v = k['v']
    out = []
    for bone, big in (('bellows_l', 1.0), ('bellows_r', 0.72 if v != 'B' else 1.0)):
        c = PIV[bone]
        x = c[0] + (2 if c[0] > 0 else -2)
        y0, y1 = 30, 30 + 58 * big
        w = 9 * big
        out.append(K.tube(bone + '_bag', bone, 'le', [P(x, y0 + 2, -13), P(x, (y0 + y1) / 2, -13.5), P(x, y1 - 3, -13)], [2.5, w * 0.9, w * 0.95], 6, flat=0.55, up=(1, 0, 0)))
        for j, z in enumerate((-6.5, -20.0)):  # 前後の板
            out.append(K.tube('%s_board%d' % (bone, j), bone, 'wd', [P(x, y0, z), P(x, y1, z)], [3.0, w], 4, phase=SQ, flat=0.16, up=(1, 0, 0)))
        out.append(K.tube(bone + '_nozzle', bone, 'ir', [P(x, y0 + 3, -13), P(x, y0 - 4, -12)], [2.4, 1.5], 6))
        out.append(K.tube(bone + '_grip', bone, 'wd', [P(x, y1 - 2, -6.5), P(x, y1 + 4, -6.0)], [1.2, 1.2], 5))
        # 鞴を背に留める青銅の帯（胴へ深く沈める）
        out.append(K.tube(bone + '_strap', bone, 'br', [P(x, 50, -4), P(x, 50, -16)], [2.0, 2.0], 4, phase=SQ, flat=0.5, up=(1, 0, 0)))
    return out


def legs(k):
    out = []
    for leg in ('leg_r', 'leg_l'):
        c = PIV[leg]
        s = -1 if c[0] < 0 else 1
        out.append(K.tube(leg + '_thigh', leg, 'ir', [c + P(0, 4, 1), c + P(s * 0.5, -10, 3)], [8.4, 7.4], 7))
        out.append(K.tube(leg + '_boot', leg, 'ir', [c + P(s * 0.5, -10, 3), P(c[0] + s * 0.5, 4, 4), P(c[0] + s * 0.5, 0.4, 5)], [7.4, 8.6, 9.0], 7))
        out.append(K.blob(leg + '_toe', leg, 'ir', P(c[0] + s * 0.5, 3.0, 13.5), [7.0, 3.2, 5.6], 6, 3))
        out.append(K.tube(leg + '_knee', leg, 'br', [c + P(s * 0.4, -8.6, 9.8), c + P(s * 0.5, -11.4, 10.0)], [4.2, 4.0], 6, flat=0.5, up=(1, 0, 0)))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=1)
    return trunk(k) + head(k) + arms(k) + back(k) + legs(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 前へ突き出た桶の兜・金床の角', 'B': 'B 丸い釜の兜と煙突・鞴は左右同じ', 'C': 'C 金床そのものの頭'}


def sil_sheet(out):
    views = [('前', 180, 5), ('横', 90, 5), ('斜め', 145, 15), ('後ろ', 0, 10)]
    W, H = 280, 320
    sheet = Image.new('RGBA', (W * 4, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('ABC'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 2.6, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/ash_smith_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='ash_smith')
        print('parts', len(F), 'tris', tri_count(F))
