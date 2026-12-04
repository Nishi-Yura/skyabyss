# -*- coding: utf-8 -*-
"""心臓の番人 heart_warden のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/hwrd_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/hwrd_gen.py bb <案> <出力.bbmodel>
モチーフ（heart_warden_final.py）: 五章 深淵の底「心臓の間」の主。錆の門番（鍵持ちの騎士）。爪・踏み込み・回し払い・叩きつけ・肋の棘・鼓動の波。
前は -Z。arm_l・leg_l は -X。骨は今の geo のまま（胴は ribs、body は腰だけ、heart は胸の錠）。
錆びた鉄の背骨の板から骨の肋が前へ回る胸の籠。籠の前に心臓の代わりの大きな錠前（鍵穴が光る）。-X の肩に門の格子の大きな肩当て、+X は小さな丸い肩当て。
-X の腕は前腕が骨で三本の骨の爪、+X の腕は鉄の籠手で地面へ届く大きな鍵を逆さに握る（鍵は敵の武器を分けるまで arm_r）。
兜は格子の面頬に骨の角（+X の角は折れている）、頭の後ろに鍵穴の形の古い金の枠。
材質: ir 錆びた鉄 / bn 骨 / au 古い金（錠前・鍵・枠）/ dk 籠の奥の暗がり / gl 鍵穴（深淵の青緑、光る）。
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
SKEL = json.loads((ROOT / 'tools/sources/heart_warden_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 32, 0)
PICK_V = 'C'
STAGE = 0


# 敵の武器（受け口の骨の形）は体と別のメッシュにする（lordmesh install → install_lowpoly.py --split。LowPolyGeoRenderer の OwnWeaponLayer が描く）
SPLIT = ('socket_main',)


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


def box(name, bone, mat, lo, hi, taper=1.0):
    """四角い箱（上の輪を taper 倍に絞れる）。"""
    lo, hi = P(*lo), P(*hi)
    c = (lo + hi) / 2
    h = (hi - lo) / 2
    def ring(y, t):
        return [P(c[0] - h[0] * t, y, c[2] - h[2] * t), P(c[0] + h[0] * t, y, c[2] - h[2] * t), P(c[0] + h[0] * t, y, c[2] + h[2] * t), P(c[0] - h[0] * t, y, c[2] + h[2] * t)]
    return K.loft(name, bone, mat, [ring(lo[1], 1.0), ring(hi[1], taper)])


def zbox(name, bone, mat, lo, hi):
    """前後（Z）へ伸ばす四角い箱。"""
    lo, hi = P(*lo), P(*hi)
    def ring(z):
        return [P(lo[0], lo[1], z), P(hi[0], lo[1], z), P(hi[0], hi[1], z), P(lo[0], hi[1], z)]
    return K.loft(name, bone, mat, [ring(lo[2]), ring(hi[2])])


def _fb(y0):
    def fn(p, d):
        q = p.copy()
        q[1] = max(q[1], y0)
        return q
    return fn


def lower(k):
    out = []
    out.append(K.blob('pelvis', 'body', 'ir', P(0, 23.0, 0), [7.4, 3.8, 4.6], 10, 4))
    out.append(K.tube('faulds', 'body', 'ir', [P(0, 22.0, 0), P(0, 17.6, 0), P(0, 14.6, 0)], [6.6, 7.0, 7.2], 8, flat=0.7, up=(1, 0, 0)))
    for s, sd in ((-1, 'l'), (1, 'r')):
        x = s * 3.6
        out.append(K.tube('thigh_' + sd, 'leg_' + sd, 'ir', [P(x * 0.8, 25.0, 0), P(x, 24.0, 0), P(x, 14.4, -0.6)], [2.9, 3.1, 2.7], 7))
        out.append(K.blob('knee_' + sd, 'leg_' + sd, 'ir', P(x, 13.4, -1.6), [2.4, 2.2, 1.6], 7, 3))
        out.append(K.tube('shin_' + sd, 'leg_' + sd, 'ir', [P(x, 13.6, -0.6), P(x, 7.6, 0.2), P(x, 2.6, 0.4)], [2.6, 2.8, 2.4], 7))
        out.append(K.blob('foot_' + sd, 'leg_' + sd, 'ir', P(x, 1.6, -1.6), [3.3, 1.9, 5.2], 8, 4, fn=_fb(0.0)))
        out.append(K.blob('toe_' + sd, 'leg_' + sd, 'ir', P(x, 1.0, -6.0), [2.0, 1.1, 1.4], 6, 3, fn=_fb(0.0)))
    return out


def chest(k):
    v = k['v']
    out = []
    out.append(K.tube('waist', 'ribs', 'ir', [P(0, 24.4, 0.4), P(0, 28.4, 0.6)], [3.6, 4.0], 8))
    out.append(K.blob('dark', 'ribs', 'dk', P(0, 35.0, -0.2), [6.2, 8.6, 3.6], 9, 5))
    out.append(K.blob('spine', 'ribs', 'ir', P(0, 35.0, 3.0), [7.4, 9.4, 2.2], 10, 5))
    for i in range(5):  # 背骨の椎の突起（背に縦の列）
        out.append(K.blob('vert%d' % i, 'ribs', 'ir', P(0, 28.6 + i * 3.4, 5.0), [1.2, 1.1, 0.9], 6, 3))
    flare = 1.18 if v == 'C' else 1.0
    for i, y in enumerate((28.2, 31.0, 33.8, 36.6, 39.4)):
        w = (5.6 + i * 0.5) * flare
        for s in (-1, 1):
            pts = [P(s * 1.2, y + 0.4, 3.0), P(s * (w + 0.8), y, 1.2), P(s * (w + 0.4), y - 0.4, -2.6), P(s * 2.0, y - 0.8, -4.4)]
            out.append(K.tube('rib%d%d' % (i, s > 0), 'ribs', 'bn', pts, [0.75, 0.8, 0.7, 0.5], 5))
            if v == 'C' and i in (1, 3):  # 肋の棘
                b = P(s * (w + 0.6), y - 0.2, -0.6)
                out.append(K.tube('ribspike%d%d' % (i, s > 0), 'ribs', 'bn', [b, b + P(s * 2.6, 0.6, -1.6)], [0.55, 0.0], 4, tip1=True))
    out.append(K.blob('gorget', 'ribs', 'ir', P(0, 42.4, 0.0), [8.8, 2.7, 5.2], 10, 4))
    out.append(K.blob('collar', 'ribs', 'ir', P(0, 44.6, -0.2), [4.8, 1.4, 3.4], 8, 3))
    # 胸の錠前（heart の骨）
    out.append(zbox('lockbody', 'heart', 'au', (-2.6, 29.6, -6.8), (2.6, 35.0, -3.2)))
    out.append(K.tube('shackle', 'heart', 'au', [P(-1.5, 34.6, -5.2), P(-1.5, 37.0, -5.2), P(0, 38.4, -5.2), P(1.5, 37.0, -5.2), P(1.5, 34.6, -5.2)], [0.5] * 5, 5))
    out.append(K.blob('keyhole', 'heart', 'gl', P(0, 32.8, -6.85), [0.7, 0.75, 0.2], 6, 3))
    out.append(K.tube('keyslot', 'heart', 'gl', [P(0, 32.6, -6.85), P(0, 30.8, -6.85)], [0.32, 0.28], 4, flat=0.6, up=(1, 0, 0)))
    if v == 'B':  # 錠前から垂れる鎖の切れ端
        for s in (-1, 1):
            out.append(K.tube('chain%d' % (s > 0), 'heart', 'ir', [P(s * 2.4, 30.2, -5.6), P(s * 3.0, 27.6, -5.4), P(s * 2.6, 25.0, -5.0)], [0.38, 0.36, 0.34], 4))
    return out


def head(k):
    v = k['v']
    out = []
    out.append(K.tube('neck', 'head', 'ir', [P(0, 43.4, -0.4), P(0, 46.2, -0.6)], [2.8, 2.8], 7))
    out.append(K.blob('helm', 'head', 'ir', P(0, 49.4, -0.6), [4.3, 4.8, 4.1], 9, 5))
    out.append(zbox('visor', 'head', 'ir', (-3.6, 46.2, -5.1), (3.6, 51.4, -3.6)))
    out.append(K.blob('brim', 'head', 'ir', P(0, 52.3, -0.8), [4.9, 0.75, 4.9], 10, 3))
    out.append(K.tube('crest', 'head', 'ir', [P(0, 53.0, -4.0), P(0, 55.4, -0.6), P(0, 54.4, 3.4)], [0.9, 1.1, 0.7], 5, flat=0.45, up=(0, 1, 0)))
    big = 1.2 if v in 'BC' else 1.0
    out.append(K.tube('horn_l', 'head', 'bn', [P(-3.4, 50.4, -0.6), P(-7.6, 52.2 * 1.0, -0.2), P(-11.2 * big, 56.2, 0.2), P(-12.4 * big, 60.4 * (1 + (big - 1) * 0.1), 0.5)], [1.25, 1.05, 0.7, 0.0], 6, tip1=True))
    out.append(K.tube('horn_r', 'head', 'bn', [P(3.4, 50.4, -0.6), P(6.4, 52.0, -0.2), P(7.6, 54.0, 0.0)], [1.25, 1.05, 0.85], 6))
    out.append(K.blob('horn_r_break', 'head', 'bn', P(7.7, 54.2, 0.0), [0.95, 0.5, 0.95], 5, 2))
    # 頭の後ろの鍵穴の形の枠（古い金）
    cy, r = 57.4, 5.0
    ring = [P(r * math.sin(a), cy + r * math.cos(a), 6.4) for a in np.linspace(math.radians(150), math.radians(-150), 13)]
    out.append(K.tube('frame_ring', 'head', 'au', ring, [0.75] * len(ring), 5))
    for s in (-1, 1):
        a = P(s * r * math.sin(math.radians(150)), cy + r * math.cos(math.radians(150)), 6.4)
        out.append(K.tube('frame_leg%d' % (s > 0), 'head', 'au', [a, P(s * 5.8, 41.8, 6.4)], [0.75, 0.75], 5))
    out.append(K.tube('frame_bar', 'head', 'au', [P(-6.6, 41.6, 6.4), P(6.6, 41.6, 6.4)], [0.8, 0.8], 5))
    out.append(K.tube('frame_post', 'head', 'ir', [P(0, 46.4, 2.4), P(0, 48.0, 5.6), P(0, 52.0, 6.4)], [1.1, 0.9, 0.8], 5))
    return out


def arms(k):
    v = k['v']
    out = []
    # -X: 門の格子の大きな肩当てと骨の前腕・三本の骨の爪
    out.append(K.tube('upper_l', 'arm_l', 'ir', [P(-5.0, 41.4, 0), P(-8.0, 40.6, 0), P(-8.4, 32.4, -0.2)], [2.2, 2.3, 2.0], 7))
    out.append(box('pauldron_l', 'arm_l', 'ir', (-14.2, 37.0, -5.0), (-6.6, 50.4, 5.0), taper=0.86))
    for i, z in enumerate((-3.0, 0.0, 3.0)):  # 格子の縦の桟が上へ突き出る
        out.append(K.tube('grill%d' % i, 'arm_l', 'ir', [P(-12.8, 48.6, z), P(-13.0, 53.6 + (0.8 if i == 1 else 0.0), z)], [0.55, 0.0], 4, tip1=True))
    out.append(K.blob('elbow_l', 'arm_l', 'bn', P(-8.6, 31.4, -0.4), [2.0, 1.8, 2.0], 6, 3))
    out.append(K.tube('fore_l', 'arm_l', 'bn', [P(-8.6, 31.4, -0.4), P(-8.8, 26.0, -2.0), P(-9.0, 21.6, -3.6)], [1.5, 1.2, 1.4], 6))
    out.append(K.blob('hand_l', 'arm_l', 'bn', P(-9.2, 21.0, -3.8), [1.8, 1.6, 1.8], 6, 3))
    for i, dx in enumerate((-2.2, -0.6, 1.0)):
        b = P(-9.2 + dx * 0.6, 20.4, -3.8)
        out.append(K.tube('claw%d' % i, 'arm_l', 'bn', [b, b + P(dx * 0.9, -4.0, -0.8), b + P(dx * 1.4, -8.6, -0.2)], [0.75, 0.55, 0.0], 5, tip1=True))
    # +X: 小さな丸い肩当てと鉄の籠手・逆さに握る大きな鍵
    out.append(K.tube('upper_r', 'arm_r', 'ir', [P(5.0, 41.4, 0), P(8.0, 40.4, 0), P(8.2, 32.4, -0.4), P(8.2, 26.0, -2.6)], [2.2, 2.2, 2.0, 1.9], 7))
    out.append(K.blob('pauldron_r', 'arm_r', 'ir', P(8.8, 42.4, 0), [4.2, 3.4, 4.6], 8, 4))
    out.append(K.blob('gauntlet', 'arm_r', 'ir', P(8.2, 23.2, -3.0), [2.3, 2.5, 2.4], 7, 4))
    x, z = 8.2, -3.0
    loop = [P(x, 29.8 + 4.4 * math.cos(a), z + 4.4 * math.sin(a)) for a in np.linspace(math.radians(200), math.radians(200 + 320), 10)]
    out.append(K.tube('key_bow', 'socket_main', 'au', loop, [0.85] * len(loop), 5))
    out.append(K.tube('key_shaft', 'socket_main', 'au', [P(x, 25.6, z), P(x, 13.0, z), P(x, 1.4, z)], [0.95, 0.9, 0.9], 6))
    out.append(K.blob('key_collar', 'socket_main', 'au', P(x, 17.4, z), [1.4, 0.7, 1.4], 6, 3))
    out.append(zbox('key_bit', 'socket_main', 'au', (x - 0.7, 0.8, -9.2), (x + 0.7, 6.0, -3.4)))
    out.append(zbox('key_bit2', 'socket_main', 'au', (x - 0.7, 2.4, -10.6), (x + 0.7, 4.2, -8.8)))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return lower(k) + chest(k) + head(k) + arms(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 錆の門番（ラフ）', 'B': 'B 長い左の角と錠前の鎖', 'C': 'C 開いた肋と肋の棘'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め後ろ', 150, 10)]
    W, H = 300, 360
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('ABC'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 4.4, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/heart_warden_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='heart_warden')
        print('parts', len(F), 'tris', tri_count(F))
