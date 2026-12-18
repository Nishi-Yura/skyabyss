# -*- coding: utf-8 -*-
"""灰の鍛え手 ash_smith（中ボス）のメッシュの出発点（12/15 に作り直し。道具は lordmesh.py）。

  python -I tools/models/mob/asmith_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/asmith_gen.py bb <案> <出力.bbmodel>
  python -I tools/models/mob/asmith_gen.py view <出力.png>            # 絵を塗った確かめの絵（Blockbench を通す前の下見）
モチーフ（12/02 から同じ）: 背を丸めた巨体の鍛冶。前へ突き出た大きな鉄の兜（覗きの溝・顎の格子 5 本・頭頂に前へ伸びる金床の角）、
腹は炉（前の焚き口が光る）、膝までの厚い前掛け（怒ると隠れる骨 apron）。右は積み板の肩当てと鉄の籠手で大鎚、
左は革巻きの細い腕で火箸（焼けた塊をつかむ）。背の鞴は左が大きく右が小さい。前は +Z（root の 180° で返る）。骨は今の geo のまま。
12/15 の作り直しで変えた所:
- 兜は前後の筒のふた（平らな円盤）をやめ、丸い鉢・前へ張る眉庇・沈めた覗きの溝・鼻筋・前へ出た顎当て（格子 5 本）に分けた。
- 肩当ては「上の 2 枚が浮く」をやめ、3 枚の重ね板を肩の玉に沈め、首を守る立て板と鋲で留めた（浮かせない）。
- 二つ目の大きさの形: 鋲・蝶番・焚き口の扉とひさし・腰に下げた小鎚・前掛けの帯と物入れ・籠手の節・脛当て・鞴のひだと弁。
- 体に付く小物は体の骨に付ける（socket_main・socket_off は武器として別のメッシュに分かれる）。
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
R2 = math.sqrt(2.0)

# 敵の武器（受け口の骨の形）は体と別のメッシュにする（lordmesh install → install_lowpoly.py --split。LowPolyGeoRenderer の OwnWeaponLayer が描く）
SPLIT = ('socket_main', 'socket_off',)

BLOBS = {}  # 玉の部品の中心・半径・回し（絵の傷の線が向きで場所を決めるのに使う）


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def blob(name, bone, mat, c, r, nu=8, nv=5, rot=None, fn=None):
    BLOBS[name] = (np.asarray(c, float), np.asarray(r, float), None if rot is None else np.asarray(rot))
    return K.blob(name, bone, mat, c, r, nu, nv, fn=fn, rot=rot)


def stud(name, bone, c, r=0.9, mat='br'):
    """鋲（8 面）。半分を相手に沈めて置く。"""
    r = [r, r, r] if np.isscalar(r) else r
    return K.blob(name, bone, mat, P(*c), r, 4, 2)


def slab(name, bone, mat, pts, a, b, up=(0, 1, 0)):
    """四角い断面の棒・板。a は up 向きの半分の幅（点ごとの並びでもよい）、b はもう一方の半分の幅。"""
    aa = [a] * len(pts) if np.isscalar(a) else list(a)
    return K.tube(name, bone, mat, pts, [v * R2 for v in aa], 4, flat=b / aa[0], phase=SQ, up=up)


def on_blob(name, th, ph, k=1.0):
    """玉の表の点（th は下から 0〜180 度、ph は +x から +z へ回る度）。"""
    c, r, rot = BLOBS[name]
    t, p = math.radians(th), math.radians(ph)
    d = np.array([math.sin(t) * math.cos(p), -math.cos(t), math.sin(t) * math.sin(p)]) * r * k
    if rot is not None:
        d = rot @ d
    return c + d


# ---------------------------------------------------------------------- 胴・腹・前掛け
def trunk(k):
    out = []
    # 丸めた背の胴（前へ傾く）。左右に広く、前後はやや薄い
    out.append(K.tube('chest', 'body', 'ir', [P(0, 31, 2), P(0, 44, 4), P(0, 58, 7), P(0, 68, 11), P(0, 72, 14)], [15, 20, 22, 18, 11], 8, flat=0.62, up=(1, 0, 0), phase=math.pi / 8))
    out.append(blob('hump', 'body', 'ir', P(0, 62, -2), [17, 11, 9], 7, 4))
    out.append(K.tube('collar', 'body', 'br', [P(0, 66, 11), P(0, 69, 13)], [18.5, 12], 8, flat=0.66, up=(1, 0, 0), phase=math.pi / 8))  # 青銅の首の箍
    # 胴を回る革の帯（鞴を背に留める）と脇の留め金
    out.append(K.tube('harness', 'body', 'le', [P(0, 45.6, 4.4), P(0, 48.4, 5.0)], [21.0, 21.4], 8, flat=0.62, up=(1, 0, 0), phase=math.pi / 8))
    for s in (-1, 1):
        out.append(slab('harness_buckle%d' % (s > 0), 'body', 'br', [P(s * 19.2, 45.2, 9.4), P(s * 19.0, 48.8, 10.0)], 1.9, 0.8, up=(0, 0, 1)))
    # 腹の炉: 箍の巻いた樽、前に焚き口
    out.append(K.tube('furnace', 'belly', 'ir', [P(0, 19, 4), P(0, 23, 5), P(0, 30, 6), P(0, 35, 5)], [10, 13, 13.5, 12], 8, phase=math.pi / 8))
    for i, y in enumerate((22.5, 31.5)):
        out.append(K.tube('hoop%d' % i, 'belly', 'br', [P(0, y, 5), P(0, y + 1.6, 5)], [13.9, 14.0], 8, phase=math.pi / 8))
    out.append(K.tube('firebox', 'belly', 'ir', [P(0, 27, 15), P(0, 27, 19.5)], [9.6, 9.2], 4, phase=SQ, flat=0.7, up=(1, 0, 0)))  # 焚き口の枠
    out.append(K.tube('fire', 'belly', 'gl', [P(0, 27, 17.5), P(0, 27, 19.7)], [7.4, 7.4], 4, phase=SQ, flat=0.7, up=(1, 0, 0)))  # 奥の火
    for i in range(4):
        x = -3.9 + i * 2.6
        out.append(K.tube('grate%d' % i, 'belly', 'ir', [P(x, 22.6, 19.9), P(x, 31.4, 19.9)], [0.55, 0.55], 4, phase=SQ))
    out.append(slab('fire_hood', 'belly', 'ir', [P(-8.0, 31.6, 17.2), P(0, 33.2, 17.8), P(8.0, 31.6, 17.2)], 0.9, 3.4))  # 焚き口のひさし
    out.append(slab('fire_door', 'belly', 'ir', [P(-6.6, 27, 19.0), P(-12.6, 27, 22.6)], 4.6, 0.6))  # 開いた扉
    out.append(stud('door_knob', 'belly', (-11.6, 27, 22.9), [1.1, 1.1, 1.1]))
    for i, y in enumerate((24.2, 29.8)):
        out.append(stud('door_hinge%d' % i, 'belly', (-6.9, y, 19.7), [1.3, 1.0, 1.0]))
    # 鞴の口を炉へつなぐ管
    for nm, x in (('duct_l', 12.0), ('duct_r', -12.0)):
        out.append(K.tube(nm, 'belly', 'ir', [P(x * 0.5, 27, -4.5), P(x, 26.6, -11.5), P(x, 30.0, -13)], [2.4, 2.4, 2.6], 6))
    # 箍に下げた小鎚
    out.append(stud('tool_ring', 'belly', (12.3, 32.0, 12.4), [1.3, 1.3, 1.3]))
    out.append(K.tube('tool_handle', 'belly', 'wd', [P(12.6, 31.6, 12.8), P(13.5, 23.4, 13.8)], [0.75, 0.75], 5))
    out.append(slab('tool_head', 'belly', 'ir', [P(13.6, 22.6, 11.4), P(13.6, 22.6, 16.0)], 1.5, 1.5))
    out.append(stud('tool2_ring', 'belly', (-12.3, 32.0, 12.4), [1.3, 1.3, 1.3]))  # 反対の腰に下げた鑢
    out.append(slab('tool2_rasp', 'belly', 'ir', [P(-12.7, 31.4, 12.8), P(-13.4, 22.0, 13.6)], 1.2, 0.4, up=(0, 0, 1)))
    out.append(K.tube('tool2_grip', 'belly', 'wd', [P(-13.4, 22.4, 13.6), P(-13.7, 19.0, 13.9)], [0.9, 0.8], 5))
    # 前掛け（怒ると隠れる）: 厚い革の板、膝まで
    out.append(K.tube('apron_plate', 'apron', 'le', [P(0, 19.5, 15.4), P(0, 14, 16.4), P(0, 9, 17.0), P(0, 3.5, 17.4)], [11.0, 12.0, 11.5, 10.5], 6, flat=0.14, up=(1, 0, 0), phase=0))
    out.append(slab('apron_belt', 'apron', 'le', [P(-12.6, 18.4, 14.6), P(0, 18.4, 16.0), P(12.6, 18.4, 14.6)], 1.4, 1.5))
    out.append(slab('apron_buckle', 'apron', 'br', [P(-2.2, 18.4, 17.5), P(2.2, 18.4, 17.5)], 2.0, 0.55))
    for s in (-1, 1):
        out.append(stud('apron_rivet%d' % (s > 0), 'apron', (s * 8.6, 18.4, 16.6), [1.1, 1.1, 0.8]))
    out.append(slab('apron_pocket', 'apron', 'le', [P(5.4, 10.6, 17.0), P(5.4, 10.6, 18.9)], 3.7, 2.7, up=(1, 0, 0)))
    out.append(K.tube('pocket_tool0', 'apron', 'wd', [P(4.0, 11.5, 18.1), P(3.7, 16.6, 18.5)], [0.85, 0.85], 5))
    out.append(K.tube('pocket_tool1', 'apron', 'ir', [P(6.8, 11.5, 18.1), P(7.4, 15.4, 18.4)], [0.6, 0.6], 4, phase=SQ))
    out.append(slab('apron_patch', 'apron', 'le', [P(-5.6, 8.6, 17.3), P(-5.6, 8.6, 18.1)], 2.9, 2.4, up=(1, 0, 0)))
    return out


# ---------------------------------------------------------------------- 頭
def _face_carve(p, d):
    """鉢の前の下半分を奥へ押し、覗きの溝を沈める。"""
    if d[2] > 0.3 and p[1] < 60.0:
        p = p.copy()
        p[2] -= 3.0 if d[2] > 0.7 else 1.5
    return p


def head(k):
    v = k['v']
    out = []
    if v == 'A':  # 丸い鉢・眉庇・沈めた覗きの溝・前へ出た顎当て
        out.append(blob('skull', 'head', 'ir', P(0, 58.5, 27), [13, 10.5, 14.5], 10, 6, fn=_face_carve))
        out.append(slab('brow', 'head', 'ir', [P(-13, 60.5, 30.2), P(-7.5, 62.5, 38.2), P(0, 63.8, 41.4), P(7.5, 62.5, 38.2), P(13, 60.5, 30.2)], 2.6, 2.3))
        out.append(slab('slot', 'head', 'dk', [P(-10.6, 58.3, 33.5), P(-4, 58.3, 37.4), P(4, 58.3, 37.4), P(10.6, 58.3, 33.5)], 1.9, 1.2))  # 覗きの溝の暗がり
        for s in (-1, 1):  # 溝の奥の目（内が下がる）
            out.append(slab('eye%d' % (s > 0), 'head', 'gl', [P(s * 1.7, 57.8, 38.8), P(s * 4.0, 58.2, 38.8), P(s * 9.2, 59.1, 35.7)], 0.75, 0.5))
        out.append(slab('nasal', 'head', 'ir', [P(0, 63.6, 43.0), P(0, 55.4, 38.3)], 1.3, 0.9, up=(1, 0, 0)))  # 鼻筋
        out.append(K.tube('jaw', 'head', 'ir', [P(0, 50, 19), P(0, 49.3, 31), P(0, 48.8, 39.5), P(0, 49.6, 44)], [11.5, 12.2, 10.6, 8.8], 8, flat=0.58, up=(1, 0, 0), phase=math.pi / 8))
        out.append(slab('mouth', 'head', 'dk', [P(0, 49.6, 41.5), P(0, 49.6, 44.4)], 6.2, 3.2, up=(1, 0, 0)))  # 格子の奥の暗がり
        for i in range(5):  # 顎の格子
            x = -4.8 + i * 2.4
            out.append(K.tube('grill%d' % i, 'head', 'ir', [P(x, 45.6, 44.7), P(x, 53.6, 44.7)], [0.62, 0.62], 4, phase=SQ))
        for s in (-1, 1):
            out.append(K.blob('cheek%d' % (s > 0), 'head', 'br', P(s * 12.3, 55, 29), [1.6, 2.6, 2.6], 6, 3))  # 顎当ての蝶番
            out.append(stud('brow_stud%da' % (s > 0), 'head', (s * 4.65, 63.15, 41.9)))
            out.append(stud('brow_stud%db' % (s > 0), 'head', (s * 12.15, 61.5, 35.5)))
        for s in (-1, 1):  # 鉢を左右に渡る補強の帯と鋲、顎当ての脇の息抜きの穴
            arc = [P(s * 13.3 * math.cos(math.radians(t)), 58.5 + 10.8 * math.sin(math.radians(t)), 28.0) for t in (6, 28, 50, 70)]
            out.append(slab('skull_band%d' % (s > 0), 'head', 'ir', arc, 1.7, 0.7, up=(0, 0, 1)))
            for j, t in enumerate((17, 39, 60)):
                out.append(stud('skull_band%d_stud%d' % (s > 0, j), 'head', (s * 14.0 * math.cos(math.radians(t)), 58.5 + 11.5 * math.sin(math.radians(t)), 28.0)))
            for j in range(3):
                out.append(slab('vent%d_%d' % (s > 0, j), 'head', 'dk', [P(s * 10.75, 47.7, 30.0 + j * 2.3), P(s * 10.75, 50.9, 30.9 + j * 2.3)], 0.5, 0.45, up=(1, 0, 0)))
        # 頭頂の金床（台・面・前へ伸びる角・後ろの段）
        # 正面の下から見ても金床と分かるよう、広い面・細い腰・広い台の T 字にする
        out.append(slab('anvil_base', 'head', 'ir', [P(0, 67.0, 17.5), P(0, 67.0, 30.5)], 5.2, 1.0, up=(1, 0, 0)))
        out.append(slab('anvil_foot', 'head', 'ir', [P(0, 66.5, 24), P(0, 70.9, 24)], [6.0, 4.2], 2.4))
        out.append(slab('anvil', 'head', 'ir', [P(0, 72.6, 12.5), P(0, 72.9, 20), P(0, 72.9, 31), P(0, 72.6, 35)], [5.6, 6.8, 6.8, 5.4], 1.9, up=(1, 0, 0)))
        out.append(blob('nape', 'head', 'ir', P(0, 53.5, 15.5), [12.6, 3.0, 6.5], 8, 4))  # 首の後ろの垂れ
        out.append(K.tube('horn', 'head', 'ir', [P(0, 72.9, 34), P(0, 74.4, 41), P(0, 78.0, 46.5)], [3.2, 2.3, 0.0], 6, tip1=True))  # 上へ反る角（正面の下からも角と分かる）
        # 鉢の後ろ: 頂から首へ走る峰、両脇の耳の息抜き
        out.append(slab('comb', 'head', 'ir', [P(0, 68.8, 23.5), P(0, 67.0, 18.2), P(0, 63.4, 14.4), P(0, 58.5, 12.8)], 1.3, 1.2, up=(1, 0, 0)))
        for s in (-1, 1):
            out.append(K.blob('ear%d' % (s > 0), 'head', 'br', P(s * 11.9, 61.6, 22.6), [1.0, 2.7, 2.7], 8, 3))
            out.append(K.blob('ear%d_hole' % (s > 0), 'head', 'dk', P(s * 12.4, 61.6, 22.6), [0.9, 1.5, 1.5], 6, 3))
        return out
    if v == 'B':  # 丸い釜の兜と煙突
        out.append(K.blob('helm', 'head', 'ir', P(0, 57, 28), [14, 13, 13], 8, 5))
        out.append(K.tube('chimney', 'head', 'ir', [P(-5, 66, 24), P(-5.5, 76, 22), P(-6, 80, 21)], [3.2, 2.8, 3.4], 6))
        zf = 41.2
    else:  # 溶接の面のような縦長の板の顔と金床の頭
        out.append(K.tube('helm', 'head', 'ir', [P(0, 50, 18), P(0, 52, 30), P(0, 50, 38)], [10, 12, 9], 4, phase=SQ, flat=1.0))
        out.append(slab('mask', 'head', 'ir', [P(0, 42, 39.5), P(0, 66, 41)], 9.5, 1.4, up=(1, 0, 0)))
        out.append(K.tube('anvil_top', 'head', 'ir', [P(0, 68, 12), P(0, 69, 30), P(0, 68, 46)], [8, 9, 6], 4, phase=SQ, flat=0.45, up=(1, 0, 0)))
        zf = 42.4
    out.append(K.tube('jaw', 'head', 'ir', [P(0, 46, 21), P(0, 45.5, 33), P(0, 46.5, 39)], [10, 10, 8], 6, flat=0.45, up=(1, 0, 0), phase=math.pi / 6))
    out.append(K.tube('visor', 'head', 'gl', [P(-9, 60.5, zf - 1.4), P(0, 60.5, zf), P(9, 60.5, zf - 1.4)], [1.3, 1.3, 1.3], 4, phase=SQ))
    for i in range(5):
        x = -6.0 + i * 3.0
        out.append(K.tube('grill%d' % i, 'head', 'ir', [P(x, 45.0, zf - 3.2 - abs(x) * 0.25), P(x, 53.5, zf - 1.6 - abs(x) * 0.25)], [0.8, 0.8], 4, phase=SQ))
    return out


# ---------------------------------------------------------------------- 腕と武器
def arms(k):
    v = k['v']
    out = []
    # 右: 重ね板の肩当て・鉄の籠手・大鎚
    a, f, s = PIV['arm_r'], PIV['forearm_r'], PIV['socket_main']
    out.append(blob('sh_r', 'arm_r', 'ir', a + P(1.5, 0, 0), [9.5, 8.5, 8.5], 7, 4))
    if v == 'A':
        # 3 枚の重ね板: 下ほど大きく外へ垂れる。どれも肩の玉と上の板に沈む
        for i, (off, r, rz) in enumerate(((P(-3.5, 3.0, 0), [12.5, 4.2, 11.5], 24), (P(-1.5, 6.6, 0), [10.5, 3.8, 10.0], 18), (P(0.8, 9.8, 0.4), [8.2, 3.4, 8.4], 12))):
            out.append(blob('lame%d' % i, 'arm_r', 'ir', a + off, r, 8, 4, rot=K.rot_m(0, 0, rz)))
            for j, ph in enumerate((70, 112, 150)):  # 前の縁の鋲
                out.append(stud('lame%d_stud%d' % (i, j), 'arm_r', on_blob('lame%d' % i, 90, ph, 0.97)))
        # 首を守る立て板（上の板に沈める）
        out.append(slab('haute', 'arm_r', 'ir', [a + P(5.2, 11.0, -6.5), a + P(4.0, 12.6, 0.4), a + P(5.2, 11.0, 7.0)], 4.4, 0.9))
    elif v == 'B':  # 釣鐘のような一枚の肩当て
        out.append(K.blob('bell_r', 'arm_r', 'ir', a + P(-2, 5, 0), [13, 9, 12], 8, 4))
    else:  # 縦に立つ 3 枚のひれ
        for i in range(3):
            out.append(slab('fin%d' % i, 'arm_r', 'ir', [a + P(-2 - i * 4, 2, 0), a + P(-3 - i * 5, 16 - i * 3, 0)], 6.5 - i, 1.0, up=(0, 0, 1)))
    out.append(K.tube('up_r', 'arm_r', 'ir', [a + P(0, -1, 0), f + P(0, 1, 0)], [6.5, 6.0], 7))
    out.append(blob('couter_r', 'arm_r', 'ir', f + P(-2.6, 0.6, -1.6), [5.0, 5.2, 5.8], 6, 4))  # 肘当て
    out.append(stud('couter_stud', 'arm_r', f + P(-7.4, 0.6, -1.6), [1.0, 1.2, 1.2]))
    out.append(K.tube('gaunt_r', 'forearm_r', 'ir', [f + P(0, 4.5, 0), f + P(0, 0, 0), f + P(-0.4, -8, 0), f + P(-0.5, -13, 0)], [5.6, 6.2, 7.4, 7.8], 7))
    out.append(K.tube('gaunt_rib', 'forearm_r', 'ir', [f + P(-0.16, -3.2, 0), f + P(-0.22, -4.6, 0)], [7.3, 7.5], 7))  # 籠手の節
    out.append(K.tube('cuff_r', 'forearm_r', 'br', [f + P(-0.4, -9, 0), f + P(-0.45, -11, 0)], [8.2, 8.3], 7))
    out.append(blob('fist_r', 'forearm_r', 'ir', s + P(0, 0.5, 0), [5.4, 5.0, 5.4], 6, 4))
    out.append(K.blob('knuckle_r', 'forearm_r', 'ir', s + P(0, 1.2, 4.2), [4.8, 2.6, 2.2], 6, 3))  # 拳の甲の板
    for j in (-1, 0, 1):
        out.append(stud('knuckle_stud%d' % (j + 1), 'forearm_r', s + P(j * 2.7, 1.2, 6.2), 0.85))
    # 大鎚（socket_main）: 両端の打ち面に縁、中ほどに青銅の帯、頬に鋲、柄の口金と石突
    out.append(K.tube('handle', 'socket_main', 'le', [s + P(0, -24.0, 0), s + P(0, 9.5, 0)], [1.9, 1.8], 6))
    out.append(K.tube('h_cap', 'socket_main', 'br', [s + P(0, 8.6, 0), s + P(0, 11.2, 0)], [2.7, 2.2], 6))
    out.append(K.tube('h_collar', 'socket_main', 'br', [s + P(0, -21.6, 0), s + P(0, -24.6, 0)], [2.6, 3.4], 6))
    hh = s + P(0, -30.0, 0)
    zs = (-16.0, -14.8, -12.4, -11.4, 11.4, 12.4, 14.8, 16.0)
    rs = (7.2, 9.0, 9.4, 8.3, 8.3, 9.4, 9.0, 7.2)
    out.append(K.tube('hammer', 'socket_main', 'ir', [hh + P(0, 0, z) for z in zs], list(rs), 4, phase=SQ))
    out.append(K.tube('hammer_band', 'socket_main', 'br', [hh + P(0, 0, -2.4), hh + P(0, 0, 2.4)], [9.1, 9.1], 4, phase=SQ))
    for i, (sx, sy, sz) in enumerate([(sx, sy, sz) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]):
        out.append(stud('hammer_stud%d' % i, 'socket_main', hh + P(sx * 5.9, sy * 3.3, sz * 7.2), [0.8, 1.0, 1.0]))
    # 左: 革巻きの細い腕・火箸
    a, f, s = PIV['arm_l'], PIV['forearm_l'], PIV['socket_off']
    out.append(blob('sh_l', 'arm_l', 'le', a + P(-3.0, 0.5, 0), [7.0, 5.6, 6.2], 6, 4))  # 肩は胴へ沈める
    out.append(blob('sh_l_pad', 'arm_l', 'le', a + P(-1.2, 3.4, 0), [7.4, 2.4, 6.8], 6, 4, rot=K.rot_m(0, 0, -14)))  # 革の肩の当て
    out.append(stud('sh_l_stud', 'arm_l', on_blob('sh_l_pad', 90, 90, 0.97), 1.0))
    out.append(K.tube('up_l', 'arm_l', 'le', [a + P(0, -1, 0), f + P(0, 1, 0)], [4.0, 3.4], 6))
    out.append(K.blob('elbow_l', 'arm_l', 'ir', f + P(1.4, 0.4, -0.8), [3.4, 3.6, 4.0], 6, 4))  # 小さな鉄の肘当て
    out.append(K.tube('fore_l', 'forearm_l', 'le', [f + P(0, 4.0, 0), f + P(0, 0, 0), f + P(0.2, -8, 0.4), s + P(0, 2.4, 0.6)], [3.2, 3.5, 3.2, 3.0], 6))
    out.append(K.tube('brace_l', 'forearm_l', 'br', [f + P(0.15, -9.6, 0.45), f + P(0.18, -11.4, 0.5)], [3.9, 4.0], 6))  # 手首の青銅の輪
    out.append(K.tube('glove_l', 'forearm_l', 'le', [f + P(0.18, -11.4, 0.5), s + P(0, 3.0, 0.6)], [4.3, 3.7], 6))  # 手袋の口
    out.append(K.blob('hand_l', 'forearm_l', 'le', s + P(0, 0.6, 1.0), [3.4, 3.2, 3.6], 6, 3))
    for j in (-1, 1):  # 火箸の二本の脚（前へ開いて先で鉤）
        out.append(K.tube('tong%d' % (j > 0), 'socket_off', 'ir', [s + P(j * 0.4, 0.6, -5), s + P(j * 0.9, 0.6, 12), s + P(j * 2.6, 0.6, 24), s + P(j * 1.6, 0.6, 30)], [0.8, 0.8, 0.7, 0.5], 5))
    out.append(K.blob('tong_pin', 'socket_off', 'br', s + P(0, 0.6, 7), [1.6, 1.6, 1.4], 5, 3))
    out.append(slab('lump', 'socket_off', 'gl', [s + P(0, 0.6, 27.6), s + P(0, 0.6, 32.4)], 2.0, 1.6, up=(1, 0, 0)))  # 焼けた塊
    return out


# ---------------------------------------------------------------------- 背の鞴
def back(k):
    v = k['v']
    out = []
    for bone, big in (('bellows_l', 1.0), ('bellows_r', 0.72 if v != 'B' else 1.0)):
        c = PIV[bone]
        x = c[0] + (2 if c[0] > 0 else -2)
        y0, hgt, w = 30.0, 52.0 * big, 9.0 * big
        ym = y0 + hgt / 2
        zf, zb = -6.5, -6.5 - 13.5 * (1.0 if big == 1.0 else 0.82)
        r = w + 0.8
        fl = (hgt / 2) / (r * math.cos(math.pi / 8))

        def pear(p, x=x, y0=y0, hgt=hgt):  # 下（口の側）を細く
            t = (p[1] - y0) / hgt
            g = 0.36 + 0.64 * min(1.0, max(0.0, t) / 0.55)
            return np.array([x + (p[0] - x) * g, p[1], p[2]])

        for j, z in enumerate((zf, zb)):  # 前後の板
            out.append(K.tube('%s_board%d' % (bone, j), bone, 'wd', [P(x, ym, z + 0.8), P(x, ym, z - 0.8)], [r, r], 8, flat=fl, up=(1, 0, 0), phase=math.pi / 8).move(pear).orient())
        n = 5  # 革の袋（板に平行なひだ）
        zz = [zf - 0.6 + (zb + 0.6 - zf + 0.6) * i / (n - 1) for i in range(n)]
        out.append(K.tube(bone + '_bag', bone, 'le', [P(x, ym, z) for z in zz], [r * (0.95 if i % 2 == 0 else 0.84) for i in range(n)], 8, flat=fl, up=(1, 0, 0), phase=math.pi / 8).move(pear).orient())
        zm = (zf + zb) / 2
        out.append(K.tube(bone + '_nozzle', bone, 'ir', [P(x, y0 + 5, zm), P(x, y0 - 3.5, zm + 0.8)], [2.8, 1.7], 6))
        y1 = y0 + hgt
        out.append(K.tube(bone + '_grip', bone, 'wd', [P(x, y1 - 2, zb), P(x, y1 + 4.4, zb - 0.4)], [1.2, 1.2], 5))
        out.append(K.tube(bone + '_bar', bone, 'wd', [P(x - 3.4 * big, y1 + 4.2, zb - 0.4), P(x + 3.4 * big, y1 + 4.2, zb - 0.4)], [1.0, 1.0], 5))
        out.append(K.blob(bone + '_valve_ring', bone, 'br', P(x, y0 + hgt * 0.62, zb - 0.7), [3.9 * big, 3.9 * big, 0.6], 8, 3))  # 吸い口の弁の青銅の枠
        out.append(K.blob(bone + '_valve', bone, 'dk', P(x, y0 + hgt * 0.62, zb - 1.0), [2.5 * big, 2.5 * big, 0.5], 6, 3))  # 吸い口の弁
        for i, (t, hw) in enumerate(((0.84, 0.86), (0.36, 0.74))):  # 後ろの板を締める鉄の帯と両端の鋲
            yb = y0 + hgt * t
            out.append(slab('%s_band%d' % (bone, i), bone, 'ir', [P(x - w * hw, yb, zb - 0.75), P(x + w * hw, yb, zb - 0.75)], 1.3, 0.5))
            for j, sx in enumerate((-1, 1)):
                out.append(stud('%s_stud%d' % (bone, i * 2 + j), bone, (x + sx * w * (hw - 0.16), yb, zb - 1.3), [0.9, 0.9, 0.6]))
    return out


# ---------------------------------------------------------------------- 脚
def legs(k):
    out = []
    for leg in ('leg_r', 'leg_l'):
        c = PIV[leg]
        s = -1 if c[0] < 0 else 1
        cx = c[0] + s * 0.5
        out.append(K.tube(leg + '_thigh', leg, 'ir', [c + P(0, 4, 1), c + P(s * 0.5, -10, 3)], [8.4, 7.4], 7))
        out.append(K.tube(leg + '_boot', leg, 'ir', [c + P(s * 0.5, -10, 3), P(cx, 4, 4), P(cx, 0.4, 5)], [7.4, 8.6, 9.0], 7))
        out.append(blob(leg + '_toe', leg, 'ir', P(cx, 3.0, 13.5), [7.0, 3.2, 5.6], 6, 3))
        out.append(K.tube(leg + '_knee', leg, 'br', [c + P(s * 0.4, -8.6, 9.8), c + P(s * 0.5, -11.4, 10.0)], [4.2, 4.0], 6, flat=0.5, up=(1, 0, 0)))
        out.append(slab(leg + '_greave', leg, 'ir', [P(cx, 10.6, 10.2), P(cx, 4.6, 12.0)], [2.6, 3.4], 0.9, up=(1, 0, 0)))  # 脛当ての峰
        out.append(K.tube(leg + '_strap', leg, 'le', [P(cx, 5.6, 4.3), P(cx, 7.4, 4.1)], [9.0, 8.8], 7))  # 足首の革帯
        out.append(stud(leg + '_strap_stud', leg, (cx + s * 6.6, 6.5, 9.4), 1.0))
        out.append(K.tube(leg + '_sole', leg, 'ir', [P(cx, 0.0, 5.6), P(cx, 1.5, 5.6)], [9.7, 9.6], 7))  # 靴底
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=1)
    return trunk(k) + head(k) + arms(k) + back(k) + legs(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 丸い鉢と眉庇・沈めた目・前へ出た顎当て / 重ね板の肩当て', 'B': 'B 丸い釜の兜と煙突 / 釣鐘の肩当て・鞴は左右同じ', 'C': 'C 縦長の面の板と金床の頭 / 縦のひれの肩当て'}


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
            sheet.paste(K.render(F, yaw, pit, (W, H), 2.6, VIEW_C, flat=(200, 190, 180), extra=[(p, (120, 150, 200)) for p in K.player_box(-48.0, 10.0)]), (i * W, y + 30))
    sheet.save(out)
    print(out)


def view_sheet(out, parts=None):
    """絵を塗った下見（前・斜め 2 つ・横・後ろ・顔の寄り）。"""
    import asmith_paint as KP
    F = parts or build()
    atlas, glow, uvs = K.bake(F, KP.painter_for(KP.PALETTES[KP.PICK]), 2.0, KP.ATLAS)
    bg = (120, 150, 200, 255)
    tiles = [K.render(F, yaw, pit, (360, 440), 4.4, VIEW_C, atlas=atlas, uvs=uvs, bg=bg) for yaw, pit in ((180, 4), (145, 10), (215, 10), (90, 4), (0, 8))]
    tiles.append(K.render(F, 180, -8, (360, 440), 11.0, (0, 58, 30), atlas=atlas, uvs=uvs, bg=bg))
    tiles.append(K.render(F, 150, 6, (360, 440), 11.0, (-14, 58, 20), atlas=atlas, uvs=uvs, bg=bg))
    tiles.append(K.render(F, 180, 0, (360, 440), 9.0, (0, 22, 10), atlas=atlas, uvs=uvs, bg=bg))
    sheet = Image.new('RGBA', (360 * 4, 440 * 2), (20, 22, 30, 255))
    for i, im in enumerate(tiles):
        sheet.paste(im, ((i % 4) * 360, (i // 4) * 440))
    sheet.save(out)
    flat = np.asarray(atlas).reshape(-1, 4)
    print(out, 'tris', tri_count(F), 'colours', len(set(map(tuple, flat[flat[:, 3] > 0].tolist()))))


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/ash_smith_mesh_sil_1215.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='ash_smith')
        print('parts', len(F), 'tris', tri_count(F))
    elif cmd == 'view':
        view_sheet(sys.argv[2])
