# -*- coding: utf-8 -*-
"""炉の巨人 forge_giant のメッシュの出発点（12/04 夜、docs/STYLE.md。道具は lordmesh.py）。

  python -I tools/models/mob/fgiant_gen.py sil [<出力.png>]        # シルエット 3 案（胴の炉の形が違う 3 つ）
  python -I tools/models/mob/fgiant_gen.py bb <案> <出力.bbmodel>
モチーフ: 溶けた坑の主。鍛冶場そのものが歩く。人の体に炉を背負わせない（12/04 夜に作り直し）:
胴 = 煉瓦の炉（腹の焚き口が光る）、頭 = 炉の上に載る金床、腕 = 鉄の管の腕に大槌と火箸、脚 = 箍をはめた鉄の柱、背 = 鞴と炉の扉。
灰の王（窯の頭・煙突）と似せないよう、煙突は付けず、炉は胴、頭は金床。骨の名前と支点は今の geo と同じ（前 = -Z）。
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
SKEL = json.loads((ROOT / 'tools/sources/forge_giant_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 36, 4)
PICK_V = 'D'  # 樽の炉（E の鐘形は灰の王の衣と重なる、F は肩が箱に見える）


# 敵の武器（受け口の骨の形）は体と別のメッシュにする（lordmesh install → install_lowpoly.py --split。LowPolyGeoRenderer の OwnWeaponLayer が描く）
SPLIT = ('socket_main', 'socket_off')


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}

# 胴の炉の輪郭（高さ, 横の半径, 前後の半径, 前後の中心）。案ごとに形が違う
PROFILES = {
    'D': [(29, 10.5, 9.0, 2.0), (34, 14.0, 12.0, 2.0), (42, 16.0, 13.5, 1.5), (50, 15.5, 13.0, 0.5), (56, 12.5, 10.5, -1.0), (59.5, 7.5, 6.5, -2.5)],  # 樽の炉
    'E': [(29, 15.0, 13.0, 2.0), (35, 16.5, 14.0, 2.0), (43, 14.5, 12.5, 1.0), (51, 11.0, 9.5, 0.0), (57, 8.0, 7.0, -1.5), (60.5, 5.5, 5.0, -2.5)],  # 鐘の炉（下が広い）
    'F': [(29, 9.0, 8.0, 2.0), (36, 12.0, 10.5, 2.0), (45, 16.0, 13.0, 2.0), (53, 18.0, 14.5, 1.5), (57.5, 18.5, 15.0, 1.0), (58.5, 16.5, 13.0, 1.0)],  # 坩堝の胴（上が開く）
}


def ring(y, rx, rz, cz, n=12, ph=0.0):
    return [P(math.sin(2 * math.pi * i / n + ph) * rx, y, cz - math.cos(2 * math.pi * i / n + ph) * rz) for i in range(n)]


def band(name, bone, y, rx, rz, cz, th=1.0):
    """炉を巻く鉄の箍（閉じた輪の管）。"""
    pts = [P(math.sin(a) * (rx + 0.5), y, cz - math.cos(a) * (rz + 0.5)) for a in np.linspace(0, 2 * math.pi, 17)]
    return K.tube(name, bone, 'cu', pts, th, 4, flat=0.6)


def prof_at(v, y):
    pr = PROFILES[v]
    for (y0, a0, b0, c0), (y1, a1, b1, c1) in zip(pr, pr[1:]):
        if y0 <= y <= y1:
            t = (y - y0) / (y1 - y0)
            return a0 + (a1 - a0) * t, b0 + (b1 - b0) * t, c0 + (c1 - c0) * t
    return pr[-1][1:]


# ---- 胴（炉） ----------------------------------------------------------
def torso(k):
    v = k['v']
    out = []
    rings = [ring(y, rx, rz, cz) for y, rx, rz, cz in PROFILES[v]]
    out.append(K.loft('furnace', 'torso', 'br', rings))
    for j, y in enumerate((33.0, 47.0, 55.0) if v != 'F' else (34.0, 46.0, 56.5)):
        rx, rz, cz = prof_at(v, y)
        out.append(band('band%d' % j, 'torso', y, rx, rz, cz, 1.1 if j != 1 else 1.4))
    # 腹の焚き口: 暗い穴、奥の火、鉄の格子 5 本、上のアーチの要石
    fy = 39.5 if v != 'E' else 37.0
    rx, rz, cz = prof_at(v, fy)
    fz = cz - rz
    out.append(K.blob('mouth', 'torso', 'sk', P(0, fy, fz + 0.9), [6.4, 5.4, 2.0], 10, 4))
    out.append(K.blob('fire', 'torso', 'gl', P(0, fy - 0.6, fz + 0.1), [5.2, 4.2, 1.0], 10, 4))
    # 格子は縦 3・横 2 の升目（縦だけだと歯の並びに見えた）
    for j, x in enumerate((-2.6, 0.0, 2.6)):
        h = 4.8 - abs(x) * 0.3
        out.append(K.tube('grate%d' % j, 'torso', 'ir', [P(x, fy - h, fz - 0.6), P(x, fy + h, fz - 0.6)], 0.75, 4))
    for j, y in enumerate((-1.8, 1.8)):
        w = 5.6 - abs(y) * 0.2
        out.append(K.tube('grateh%d' % j, 'torso', 'ir', [P(-w, fy + y, fz - 0.4), P(w, fy + y, fz - 0.4)], 0.75, 4))
    out.append(K.tube('arch', 'torso', 'cu', [P(-7.0, fy - 1.0, fz + 0.4), P(-5.2, fy + 4.6, fz - 0.4), P(0, fy + 6.6, fz - 0.8), P(5.2, fy + 4.6, fz - 0.4), P(7.0, fy - 1.0, fz + 0.4)], 1.1, 5))
    # 焚き口の下の灰受けの棚と、こぼれた燠
    out.append(K.tube('ashlip', 'torso', 'ir', [P(-6.5, fy - 6.0, fz - 1.0), P(6.5, fy - 6.0, fz - 1.0)], [1.2, 1.2], 4, flat=0.5))
    out.append(K.blob('spill', 'torso', 'gl', P(2.4, fy - 6.6, fz - 1.6), [1.4, 0.6, 1.0], 6, 3))
    # 肩の鉄の軛（腕の支点を収める。腕を振り上げても肩が離れない）
    for s in (1, -1):
        out.append(K.blob('yoke%d' % (s > 0), 'torso', 'ir', P(s * 12.5, 55.0, -1.5), [8.4, 5.6, 7.4], 10, 5, rot=K.rot_m(rz=s * 0.32)))
    # 炉の壁の割れ目（光る）: 左の胸から斜めに 1 本、右の脇に短い 1 本
    out.append(K.tube('crackL', 'torso', 'gl', [P(9.0, 51.5, -11.0), P(11.5, 47.5, -10.0), P(10.5, 44.0, -11.6)], 0.45, 4))
    out.append(K.tube('crackR', 'torso', 'gl', [P(-14.6, 44.5, -2.0), P(-15.4, 41.0, 0.5)], 0.45, 4))
    # 腰の受け（脚の付け根を収める鉄の台）
    out.append(K.blob('hips', 'body', 'ir', P(0, 31.5, 2.0), [12.0, 4.4, 9.6], 10, 4))
    if v == 'F':  # 坩堝: 上の口に溶けた面
        out.append(K.blob('melt', 'torso', 'gl', P(0, 57.8, 1.0), [15.0, 0.8, 12.0], 10, 3))
    return out


def head(k):
    """金床の頭: 炉の上の鉄の台に載る。天板・角・踵・穴・欠け・鋲・掛けた鎖・刺さった鏨・こぼれる鉄滓。"""
    out = []
    h, j = PIV['head'], PIV['jaw']
    out.append(K.tube('neck', 'head', 'ir', [P(0, 56.5, -2.0), h + P(0, -1.0, 1.0)], [5.0, 4.2], 6))  # 炉の頂から頭への台
    out.append(K.tube('collar', 'head', 'ir', [h + P(0, -1.6, 2.6), h + P(0, -0.4, 2.6)], [5.4, 5.4], 8))
    out.append(K.tube('anvil', 'head', 'ir', [h + P(0, -0.6, 3.0), h + P(0, 0.4, -3.0), h + P(0, 0.4, -7.0)], [4.2, 3.4, 4.0], 4, phase=math.pi / 4, flat=0.75))
    out.append(K.tube('face', 'head', 'ir', [h + P(0, 4.2, 5.0), h + P(0, 4.2, -8.8)], [7.6, 7.6], 4, phase=math.pi / 4, flat=0.5, up=(1, 0, 0)))  # 天板は横に広く薄い
    out.append(K.tube('horn', 'head', 'ir', [h + P(0, 3.4, -7.6), h + P(0, 3.0, -11.6), h + P(0, 2.0, -14.6), h + P(0, 0.4, -16.4)], [4.4, 3.2, 1.6, 0.0], 7, flat=1.0, tip1=True))
    out.append(K.tube('heel', 'head', 'ir', [h + P(0, 3.8, 3.6), h + P(0, 3.8, 7.4)], [2.6, 2.0], 4, phase=math.pi / 4, flat=0.6))
    out.append(K.blob('hardy', 'head', 'gl', h + P(1.6, 6.9, 1.6), [1.0, 0.3, 1.0], 4, 2))
    out.append(K.blob('pritchel', 'head', 'gl', h + P(-2.0, 6.9, 2.6), [0.6, 0.3, 0.6], 4, 2))
    # 穴に刺さった鏨（斜め）
    out.append(K.tube('chisel', 'head', 'ir', [h + P(1.6, 5.8, 1.6), h + P(2.4, 10.6, 2.6)], [0.6, 0.45], 4))
    out.append(K.tube('chiselh', 'head', 'ir', [h + P(2.4, 10.2, 2.6), h + P(2.6, 11.6, 2.8)], [0.9, 0.9], 4))
    # 天板の横の鋲（左右 3 つずつ）
    for s in (1, -1):
        for i, z in enumerate((2.6, -1.6, -5.8)):
            out.append(K.blob('rivet%d%d' % (s > 0, i), 'head', 'ir', h + P(s * 5.4, 4.2, z), [0.7, 0.7, 0.7], 5, 3))
    # 角に掛けた鎖（輪 3 つ）
    for i in range(3):
        c = h + P(0, 1.2 - i * 2.0, -12.4 - i * 0.3)
        if i % 2 == 0:
            pts = [c + P(0, math.cos(a) * 1.1, math.sin(a) * 0.7) for a in np.linspace(0, 2 * math.pi, 7)]
        else:
            pts = [c + P(math.sin(a) * 0.7, math.cos(a) * 1.1, 0) for a in np.linspace(0, 2 * math.pi, 7)]
        out.append(K.tube('chain%d' % i, 'head', 'ir', pts, 0.32, 4))
    # 下顎: 鉄の板、口の隙間が光り、鉄滓が垂れる
    out.append(K.tube('jawp', 'jaw', 'ir', [j + P(0, -0.2, 2.6), j + P(0, -0.4, -3.0), j + P(0, 0.4, -6.4)], [4.0, 3.4, 2.0], 6, flat=0.45))
    out.append(K.blob('maw', 'head', 'gl', h + P(0, -1.6, -5.0), [3.0, 0.6, 3.4], 8, 3))
    for i, (x, ln) in enumerate(((-1.6, 1.4), (2.2, 2.2))):  # 鉄滓の滴は 2 つ、短く（長いと牙に見えた）
        b0 = j + P(x, -0.8, -4.6 + i * 0.6)
        out.append(K.tube('slag%d' % i, 'jaw', 'gl', [b0 + P(0, 0.8, 0), b0 - P(0, ln, 0)], [0.55, 0.0], 4, tip1=True))
    # 頭の両脇の通気の溝（光る）
    for s in (1, -1):
        out.append(K.blob('vent%d' % (s > 0), 'head', 'gl', h + P(s * 4.1, 0.6, -1.8), [0.3, 0.6, 2.0], 4, 2))
    for p in out[1:]:  # 実機で頭が小さく見えたので 1.35 倍（支点のまわり）。台（neck）は炉に届くようそのまま
        p.V = h + (p.V - h) * 1.35
    return out


# ---- 腕（鉄の管） ------------------------------------------------------
def arms(k):
    out = []
    for s, a, f in ((1, 'arm_l', 'fore_l'), (-1, 'arm_r', 'fore_r')):
        sh, el = PIV[a], PIV[f]
        out.append(K.tube(a + '_u', a, 'ir', [sh - P(s * 5.0, 0, 0), sh, (sh + el) / 2, el + P(0, -1.0, 0)], [4.8, 4.6, 4.0, 3.8], 8))
        for i, t in enumerate((0.35, 0.7)):
            c = sh + (el - sh) * t
            d = K._unit(el - sh)
            out.append(K.tube('%s_hoop%d' % (a, i), a, 'cu', [c - d * 0.9, c + d * 0.9], [5.0 - i * 0.4, 5.0 - i * 0.4], 8))
        out.append(K.blob(a + '_elbow', f, 'ir', el, [4.6, 4.6, 4.6], 8, 4))  # 管の継ぎ手（肘の支点そのもの、回しても形が変わらない）
        wr = el + P(s * 1.5, -12.5, -3.0)
        out.append(K.tube(f + '_t', f, 'ir', [el + P(0, 1.6, 0), (el + wr) / 2 + P(s * 0.6, 0, 0), wr], [4.0, 4.8, 4.4], 8))
        out.append(K.tube(f + '_cuff', f, 'br', [wr + P(0, 2.6, 0), wr + P(0, -0.6, 0)], [5.6, 5.6], 8))
        if s < 0:  # 右: 大槌の拳
            c = wr + P(0, -5.5, -0.5)
            out.append(K.tube('hammer', 'socket_main', 'ir', [c + P(0, 0, -7.5), c + P(0, 0, -6.0), c + P(0, 0, 6.0), c + P(0, 0, 7.5)], [5.0, 6.2, 6.2, 5.0], 8, phase=math.pi / 8))
            out.append(K.tube('haft', 'socket_main', 'ir', [wr + P(0, 1.0, 0), c + P(0, 2.0, 0)], [2.8, 3.2], 6))
            out.append(K.blob('hface', 'socket_main', 'gl', c + P(0, 0, -7.7), [3.4, 3.4, 0.5], 8, 3))
        else:  # 左: 火箸
            for j, sgn in enumerate((1, -1)):
                p0 = wr + P(sgn * 1.4, -1.0, 0)
                p1 = p0 + P(sgn * 2.6, -7.0, -2.0)
                p2 = p1 + P(-sgn * 1.6, -6.0, -2.5)
                out.append(K.tube('tong%d' % j, 'socket_off', 'ir', [p0 + P(0, 2.0, 0), p1, p2], [2.2, 1.6, 1.0], 5, flat=0.6))
                out.append(K.tube('tongt%d' % j, 'socket_off', 'ir', [p2, p2 + P(-sgn * 2.0, -1.0, -0.6)], [1.0, 0.0], 4, tip1=True))
            out.append(K.blob('ember', 'socket_off', 'gl', wr + P(0, -13.0, -4.6), [1.8, 1.6, 1.8], 6, 3))
    return out


# ---- 脚（箍の鉄の柱） --------------------------------------------------
def legs(k):
    out = []
    for s, a in ((1, 'leg_l'), (-1, 'leg_r')):
        hp, kn = PIV[a], PIV[a + '_lo']
        out.append(K.tube(a + '_u', a, 'ir', [hp + P(-s * 3.0, 2.0, 0), hp, (hp + kn) / 2, kn + P(0, -0.5, 0)], [5.6, 5.4, 5.0, 4.6], 8))
        out.append(K.tube(a + '_hoop', a, 'cu', [(hp + kn) / 2 + P(0, 1.2, 0), (hp + kn) / 2 - P(0, 1.2, 0)], [6.0, 6.0], 8))
        out.append(K.blob(a + '_knee', a + '_lo', 'ir', kn, [5.0, 5.0, 5.0], 8, 4))
        out.append(K.blob(a + '_kplate', a + '_lo', 'ir', kn + P(0, 0.4, -4.4), [4.4, 4.8, 1.2], 8, 3, rot=K.rot_m(rx=-0.2)))  # 膝の鉄板
        for i, (dx, dy) in enumerate(((-2.4, 2.4), (2.4, 2.4), (0.0, -2.8))):
            out.append(K.blob('%s_kbolt%d' % (a, i), a + '_lo', 'cu', kn + P(dx, 0.4 + dy, -5.6), [0.7, 0.7, 0.6], 5, 3))
        ft = P(kn[0] + s * 1.0, 3.0, kn[2] - 2.0)
        out.append(K.tube(a + '_l', a + '_lo', 'ir', [kn + P(0, 1.5, 0), (kn + ft) / 2, ft], [4.6, 4.2, 4.6], 8))
        out.append(K.blob(a + '_foot', a + '_lo', 'ir', P(ft[0], 2.0, ft[2] - 3.0), [5.8, 2.4, 7.8], 8, 4))
        for i, x in enumerate((-2.6, 0.0, 2.6)):  # 足先の鋲の爪
            out.append(K.tube('%s_claw%d' % (a, i), a + '_lo', 'ir', [P(ft[0] + x, 1.2, ft[2] - 8.6), P(ft[0] + x * 1.2, 0.6, ft[2] - 11.0)], [1.0, 0.0], 4, tip1=True))
    return out


# ---- 背（鞴と扉） ------------------------------------------------------
def forge(k):
    v = k['v']
    out = []
    dr = PIV['forge_door']
    # 背の窯: 炉の背から扉の支点まで後ろへ伸びる煉瓦の筒（扉が宙に浮かない）と箍 2 本
    out.append(K.tube('oven', 'forge', 'br', [P(0, 46.0, 6.0), P(0, 46.5, 16.0), P(0, 47.0, 26.8)], [8.0, 7.4, 6.8], 10))
    for i, z in enumerate((17.0, 24.0)):
        out.append(K.tube('ovenb%d' % i, 'forge', 'cu', [P(0, 46.5 + z * 0.02, z - 0.8), P(0, 46.5 + z * 0.02, z + 0.8)], [7.6 - i * 0.5, 7.6 - i * 0.5], 10))
    # 窯の上の鞴: 革の蛇腹 3 段を鉄の板で挟む、口金は炉へ
    for i in range(3):
        out.append(K.blob('bel%d' % i, 'forge', 'lt', P(0, 55.6 + i * 1.6, 19.0), [6.4 - i * 0.5, 1.1, 6.0 - i * 0.4], 10, 3))
    out.append(K.blob('belb', 'forge', 'ir', P(0, 54.0, 19.0), [7.0, 0.8, 6.6], 8, 3))
    out.append(K.blob('belt', 'forge', 'ir', P(0, 60.4, 19.5), [5.6, 0.8, 5.2], 8, 3))
    out.append(K.tube('nozzle', 'forge', 'ir', [P(0, 56.0, 13.0), P(0, 53.0, 9.0)], [1.4, 1.2], 6))
    # 炉の背の扉（forge_door の骨）と、扉の縁から漏れる火
    out.append(K.blob('doorfire', 'forge_door', 'gl', dr + P(0, -1.6, -1.4), [5.4, 5.4, 1.4], 8, 3))
    out.append(K.blob('door', 'forge_door', 'ir', dr + P(0, -1.6, -0.4), [4.8, 4.8, 1.2], 8, 3))
    out.append(K.tube('hinge', 'forge_door', 'ir', [dr + P(0, 3.6, -2.4), dr + P(0, 3.6, 0.2)], [1.0, 1.0], 5))
    out.append(K.tube('latch', 'forge_door', 'ir', [dr + P(3.4, -1.0, 0.6), dr + P(5.6, -1.0, 0.0)], [0.6, 0.6], 4))
    return out


def build(v=None):
    v = v or PICK_V
    k = dict(v=v)
    return torso(k) + head(k) + arms(k) + legs(k) + forge(k)


def tri_count(F):
    return sum(len(f) - 2 for p in F for f in p.F)


NAMES = {'D': 'D 樽の炉の胴（胴が丸い煉瓦の炉、腹の焚き口、上に金床の頭）',
         'E': 'E 鐘の炉の胴（下が広く上へ細る炉、どっしり低い重心）',
         'F': 'F 坩堝の胴（上が開いた坩堝、口に溶けた面、肩が張る）'}


def sil_sheet(out):
    views = [('前', 0, 0), ('横', 90, 0), ('後ろ斜め', 150, 20)]
    W, H = 380, 340
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    res = []
    for r, v in enumerate('DEF'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            im = K.render(F, yaw, pit, (W, H), 3.8, VIEW_C, flat=(200, 190, 180))
            pl = K.render([], yaw, pit, (W, H), 3.8, VIEW_C, bg=(0, 0, 0, 0), extra=[(p, (90, 130, 200)) for p in K.player_box(-30, -6)])
            im.alpha_composite(pl)
            sheet.paste(im, (i * W, y + 30))
        res.append((v, tri_count(F)))
    sheet.save(out)
    print(out, res)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/forge_giant_mesh_sil2_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='forge_giant_' + sys.argv[2])
        print('parts', len(F), 'tris', tri_count(F))
