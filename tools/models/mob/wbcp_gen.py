# -*- coding: utf-8 -*-
"""鯨骨の番兵長 whalebone_captain のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/wbcp_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/wbcp_gen.py bb <案> <出力.bbmodel>
モチーフ（whalebone_captain_final.py）: 岩鯨の背の中ボス。前は -Z、右は -X。骨は今の geo のまま（鉾は socket_main の骨）。
胴より広い鯨の頭骨の兜（前へ突き出た吻・暗い眼窩・左右の下あごの骨が後ろへ反る角。左は途中で折れる）・肩が高く前へ傾いた厚い石の胴に
鯨の肋の帯と胸骨の竜骨・背の椎骨 8 つ（spine0..7。継ぎ目から鯨の髄の水色が光る）・右肩は石の大板に椎骨、左肩は立った肩甲骨の扇・
太い腕と骨の腕甲・短い柱の脚と骨の爪先・右肩からだけ垂れる破れた紅の外套・肩の房（紅の紐）・右手に鯨骨の鉾（下へ尾びれの刃、前へ骨の穂先）。
関節: 腕は付け根の筒を胸の中から出す。前腕・拳は重ねる。鉾の柄は拳の中。椎骨は背の中へ差す。外套は胸の背に巻いた筒から。
材質: st 青灰の石 / sd 暗い石 / bn 骨の白 / cr 紅の布 / wd 柄の木 / dk 眼窩 / gl 鯨の髄（光る）。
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
SKEL = json.loads((ROOT / 'tools/sources/whalebone_captain_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 22, -4)
PICK_V = 'C'
STAGE = 0
UX = np.array((1.0, 0.0, 0.0))
UY = np.array((0.0, 1.0, 0.0))
UZ = np.array((0.0, 0.0, 1.0))
X0, Y0 = -14.5, 8.5     # 鉾の柄の通り


# 敵の武器（受け口の骨の形）は体と別のメッシュにする（lordmesh install → install_lowpoly.py --split。LowPolyGeoRenderer の OwnWeaponLayer が描く）
SPLIT = ('socket_main',)


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


def tf(pts, rot=None, pivot=None):
    if rot is None:
        return pts
    R = K.rot_m(*rot)
    pv = np.asarray(pivot, float)
    return [pv + R @ (np.asarray(p) - pv) for p in pts]


def er(y, cx, cz, rx, rz, n=8, rot=22.5, wob=None):
    out = []
    for i in range(n):
        t = math.radians(rot + 360.0 * i / n)
        k = 1.0 + (wob[i % len(wob)] if wob else 0.0)
        out.append(P(cx + rx * k * math.sin(t), y, cz - rz * k * math.cos(t)))
    return out


def oct_ring(y, x0, x1, z0, z1, ch):
    return [P(x0 + ch, y, z0), P(x1 - ch, y, z0), P(x1, y, z0 + ch), P(x1, y, z1 - ch),
            P(x1 - ch, y, z1), P(x0 + ch, y, z1), P(x0, y, z1 - ch), P(x0, y, z0 + ch)]


def cbox(name, bone, mat, lo, hi, ch=1.0, rot=None, pivot=None):
    x0, y0, z0 = lo
    x1, y1, z1 = hi
    c = min(ch, (x1 - x0) / 3, (y1 - y0) / 3, (z1 - z0) / 3)
    rings = [oct_ring(y0, x0 + c, x1 - c, z0 + c, z1 - c, c), oct_ring(y0 + c, x0, x1, z0, z1, c * 1.4),
             oct_ring(y1 - c, x0, x1, z0, z1, c * 1.4), oct_ring(y1, x0 + c, x1 - c, z0 + c, z1 - c, c)]
    return K.loft(name, bone, mat, [tf(r, rot, pivot) for r in rings])


def legs(k):
    out = []
    for s, nm, bone in ((-1, 'r', 'legR'), (1, 'l', 'legL')):
        cx = s * 4.7
        out.append(K.loft('thigh_' + nm, bone, 'st', [er(y, cx, -0.5, 4.3 * f, 4.2 * f) for y, f in ((14.5, 1.0), (9.0, 0.95), (3.6, 0.92))]))
        out.append(K.blob('knee_' + nm, bone, 'bn', P(cx, 7.4, -4.9), [3.6, 2.4, 1.2], 6, 3))
        out.append(K.loft('foot_' + nm, bone, 'sd', [[P(cx + x, y, z) for x, y in ((-5.0, 0.0), (5.0, 0.0), (4.6, 3.6), (-4.6, 3.6))] for z in (4.0, -2.0, -9.0)]))
        for i, dx in enumerate((-3.5, 0.0, 3.5)):
            out.append(K.tube('toe_%s%d' % (nm, i), bone, 'bn', [P(cx + dx, 1.2, -7.8), P(cx + dx, 0.8, -10.4), P(cx + dx, 0.2, -12.0)], [1.2, 1.0, 0.0], 5, tip1=True))
    return out


def torso(k):
    out = []
    out.append(K.loft('pelvis', 'body', 'st', [er(9.0, 0, -1, 9.5, 6.2), er(15.5, 0, -1, 10.2, 6.4)]))
    out.append(K.loft('belt', 'body', 'sd', [er(13.0, 0, -1, 10.8, 6.9), er(16.0, 0, -1, 10.8, 6.9)]))
    out.append(K.blob('buckle', 'body', 'bn', P(0, 14.5, -8.0), [2.2, 2.0, 0.8], 6, 3))
    out.append(K.loft('abdomen', 'body', 'st', [er(14.5, 0, -1.5, 9.8, 7.0), er(22.5, 0, -2.0, 10.6, 7.4)]))
    # 胸: 肩が高く前へ傾く（上ほど前へ）
    out.append(K.loft('chest', 'body', 'st', [er(21.0, 0, -2.5, 11.5, 8.2), er(27.0, 0, -3.5, 13.4, 9.2, wob=[0.0, 0.03, -0.02, 0.02]),
                                             er(32.0, 0, -4.0, 13.6, 9.0), er(35.4, 0, -4.2, 11.0, 7.6)]))
    out.append(K.tube('keel', 'body', 'bn', [P(0, 22.0, -12.6), P(0, 28.0, -13.6), P(0, 34.2, -13.0)], [1.6, 1.9, 1.5], 5, flat=0.7, up=UX))
    out.append(K.loft('gorget', 'body', 'bn', [er(32.4, 0, -4.0, 11.8, 7.8), er(36.2, 0, -4.0, 10.6, 7.2)]))
    # 鯨の肋の帯（胸の前と脇を回る 3 本）
    for i, y in enumerate((24.0, 28.0, 31.6)):
        for s in (1, -1):
            pts = [P(s * 1.4, y + 0.6, -12.4 - 0.3 * i), P(s * 7.0, y - 0.3, -11.6), P(s * 12.4, y - 1.2, -6.0), P(s * 13.4, y - 1.6, 1.0)]
            out.append(K.tube('rib%d%s' % (i, 'r' if s < 0 else 'l'), 'body', 'bn', pts, [0.9, 1.0, 1.0, 0.8], 5, flat=0.6, up=UY))
    out.append(K.loft('marrow', 'body', 'gl', [er(y, 0, 5.0, 1.5, 1.8, 6) for y in (16.4, 34.4)]))
    # 前垂れ・後ろ垂れ（紅の布の板）
    for nm, z, fl in (('tabard_f', -8.2, -1.2), ('tabard_b', 5.3, 1.0)):
        rows = [[P(x, y, z + fl * (14 - y) / 12) + (P(0, 0, 0.6) if j else P(0, 0, 0)) for x in (-6.5, 0.0, 6.5) for j in (0,)] for y in (14.0, 8.0, 2.5)]
        out.append(K.loft(nm, 'body', 'cr', [[r[0], r[1], r[2], r[2] + P(0, 0, 0.7), r[1] + P(0, 0, 0.7), r[0] + P(0, 0, 0.7)] for r in rows]))
    return out


def spine(k):
    out = []
    lens = (2.5, 3.5, 5.0, 6.0, 6.5, 5.5, 4.2, 2.8)
    for i, L in enumerate(lens):
        y = 18 + 2 * i
        bone = 'spine%d' % i
        out.append(K.loft('vert%d' % i, bone, 'bn', [er(y + dy, 0, 5.4, 2.1, 3.0, 6, 30) for dy in (-0.55, 0.55)]))
        b = P(0, y, 7.6)
        d = P(0, math.sin(math.radians(28)), math.cos(math.radians(28)))
        out.append(K.tube('proc%d' % i, bone, 'bn', [b, b + d * L * 0.6, b + d * L], [0.7, 0.55, 0.0], 4, flat=0.6, up=UX, tip1=True))
    return out


def arms(k):
    v = k['v']
    out = []
    for s, nm in ((-1, 'R'), (1, 'L')):
        arm, fa, hd = 'arm' + nm, 'forearm' + nm, 'hand' + nm
        cx = s * 14.5
        out.append(K.tube('uarm_' + nm, arm, 'st', [P(s * 9.0, 28.0, -1.0), P(cx, 25.0, 0), P(cx, 18.6, 0)], [4.4, 4.6, 4.2], 7))
        out.append(K.tube('farm_' + nm, fa, 'st', [P(cx, 20.4, 0), P(cx, 15.0, 0), P(cx, 11.2, -0.3)], [4.3, 4.6, 4.2], 7, phase=0.3))
        out.append(K.tube('bracer_' + nm, fa, 'bn', [P(cx, 17.0, 0), P(cx, 12.2, 0)], [5.2, 5.0], 7, phase=0.3))
        out.append(K.loft('fist_' + nm, hd, 'sd', [er(y, cx, -0.5, 4.6, 4.3, 8) for y in (12.0, 8.5, 4.9)]))
        out.append(K.loft('knuck_' + nm, hd, 'bn', [[P(cx + x, y, z) for x, z in ((-4.8, -3.0), (4.8, -3.0), (4.8, -5.2), (-4.8, -5.2))] for y in (4.6, 7.4)]))
    # 右肩: 石の大板と、上に寝かせた鯨の椎骨
    S = 1.0 if v == 'A' else 1.15
    out.append(cbox('paul_r', 'armR', 'st', (-25 * S + 2.5 * (S - 1), 28.5, -9 * S), (-8.5, 35, 8 * S), 1.6, (0, 0, 12), (-12, 31, 0)))
    out.append(cbox('paul_r_rim', 'armR', 'bn', (-25.6 * S, 27.6, -9.6 * S), (-16, 29.6, 8.6 * S), 0.6, (0, 0, 12), (-12, 31, 0)))
    out.append(K.loft('pvert_r', 'armR', 'bn', [er(y, -17.0, 0, 3.0, 3.0, 6, 30) for y in (34.0, 39.0)]))
    out.append(K.tube('pwing_r', 'armR', 'bn', [P(-23.5, 37.6, 0), P(-17, 38.2, 0), P(-10.5, 37.6, 0)], [0.8, 1.2, 0.8], 5, flat=0.6, up=UY))
    out.append(K.tube('pspike_r', 'armR', 'bn', [P(-17, 38.5, 0), P(-17.4, 42.0, 0), P(-17.9, 45.0 + 2 * (S - 1) * 10, 0)], [1.2, 0.8, 0.0], 5, tip1=True))
    # 左肩: 石の帽子と、立った肩甲骨の扇
    out.append(cbox('paul_l', 'armL', 'st', (8.5, 28.5, -7.5), (21, 34, 6.5), 1.6))
    for j, (x, h, w, rz) in enumerate(((19.6, 15.5, 9.5, -16), (16.6, 10.5, 6.5, -10))):
        h *= S
        w *= S
        pts = [P(x, 29.0, 0), P(x - rz * 0.05, 29.0 + h * 0.55, 0), P(x - rz * 0.12, 29.0 + h, 0)]
        out.append(K.tube('scap_l%d' % j, 'armL', 'bn', pts, [w * 0.55, w, w * 0.2], 5, flat=0.11, up=UZ, phase=0.0))
    if v == 'C':   # 石の肩に藤壺の房
        for j, (x, y, z, r) in enumerate(((-21.0, 34.6, -4.0, 1.1), (-18.6, 35.2, 4.2, 0.9), (-23.0, 33.4, 3.0, 0.8), (12.0, 34.6, -4.6, 1.0), (14.6, 34.8, 3.4, 0.8))):
            bone = 'armR' if x < 0 else 'armL'
            c = P(x, y, z)
            out.append(K.tube('barn%d' % j, bone, 'bn', [c + P(0, -r, 0), c + P(0, r * 0.9, 0)], [r, r * 0.7], 6))
    # 肩の房（紅の紐。肩当ての縁の下から垂れる）
    for s, nm, bone, x0, x1, zf, zb in ((-1, 'r', 'sw_fringe_armR', -24, -11, -9.0, 8.0), (1, 'l', 'sw_fringe_armL', 10, 20.5, -7.4, 6.4)):
        for j, x in enumerate(np.linspace(x0, x1, 5)):
            for z, tag in ((zf, 'f'), (zb, 'b')):
                top = P(x, 29.4, z * 0.85)
                out.append(K.tube('fr_%s%s%d' % (nm, tag, j), bone, 'cr', [top, top + P(0, -3.4, z * 0.04), top + P(0, -6.6, z * 0.07)], [0.55, 0.5, 0.0], 4, tip1=True))
    return out


def head(k):
    v = k['v']
    out = []
    out.append(K.loft('neck', 'head', 'sd', [er(y, 0, -4.0, 6.0, 5.0) for y in (31.0, 36.5)]))
    out.append(K.loft('skull', 'head', 'bn', [er(34.5, 0, -3.5, 10.4, 8.4), er(38.5, 0, -3.5, 11.0, 8.8), er(42.6, 0, -3.5, 10.0, 8.2), er(45.2, 0, -3.5, 7.6, 6.4)]))
    SN = 1.0 if v == 'A' else 1.2
    def xy_ring(z, cy, rx, ry, n=8):
        return [P(rx * math.sin(2 * math.pi * i / n + math.pi / n), cy + ry * math.cos(2 * math.pi * i / n + math.pi / n), z) for i in range(n)]
    zt = -21.0 * SN
    sn = [xy_ring(-9.0, 38.4, 8.0, 3.4), xy_ring(-14.0, 38.0, 7.2, 2.9), xy_ring((-14.0 + zt) / 2 - 1.5, 37.6, 5.8, 2.4), xy_ring(zt, 37.2, 3.6, 1.7)]
    out.append(K.loft('snout', 'head', 'bn', sn, tip1=P(0, 37.0, zt - 1.6)))
    out.append(K.tube('snout_ridge', 'head', 'bn', [P(0, 41.2, -11), P(0, 40.6, -16), P(0, 39.4, -20.5 * SN)], [1.6, 1.4, 0.8], 5, flat=0.6, up=UX))
    out.append(K.blob('cavity', 'head', 'dk', P(0, 35.6, -11.6), [8.6, 2.0, 1.6], 8, 3))
    out.append(K.tube('brow', 'head', 'bn', [P(-11, 40.6, -11.2), P(0, 41.4, -13.4), P(11, 40.6, -11.2)], [1.3, 1.5, 1.3], 5, flat=0.8, up=UY))
    out.append(K.loft('crest_cloth', 'head', 'cr', [[P(x, y, 4.6) for x in (-3, 3)] + [P(x, y, 6.4) for x in (3, -3)] for y in (37.0, 44.0)]))
    J = 1.0 if v == 'A' else 1.2
    jr = [P(-10, 36, -6), P(-14.8, 40, 0), P(-15.2, 46 + 3 * (J - 1) * 5, 6), P(-11.5, 51 + 6 * (J - 1) * 5, 10.5 + 2 * (J - 1) * 5)]
    out.append(K.tube('jaw_r', 'head', 'bn', jr, [1.7, 1.6, 1.3, 0.0], 6, tip1=True))
    out.append(K.tube('jaw_l', 'head', 'bn', [P(10, 36, -6), P(14.8, 40, 0), P(15.2, 43.6, 3.8)], [1.7, 1.6, 1.4], 6))
    out.append(K.blob('jaw_l_break', 'head', 'sd', P(15.3, 44.2, 4.0), [1.9, 1.3, 1.7], 5, 3, rot=K.rot_m(30, 0, 10)))
    return out


def cape(k):
    v = k['v']
    out = [K.tube('cape_roll', 'sw_cape', 'cr', [P(-14, 34.0, 6.8), P(-7, 34.4, 7.4), P(-1, 33.8, 6.8)], [1.9, 2.1, 1.8], 6)]
    xs = (-13.5, -10.5, -7.5, -4.5, -1.5)
    bot = 6.0 if v == 'A' else 4.0
    for i in range(len(xs) - 1):
        cols = []
        for y in (33.0, 20.0, bot + (2.5 if i % 2 else 0.0)):
            f = (33.0 - y) / 27.0
            z = 8.6 + 1.6 * f
            a, b = P(xs[i], y, z + 0.3 * math.sin(i * 1.9) * f), P(xs[i + 1], y, z + 0.3 * math.sin((i + 1) * 1.9) * f)
            cols.append([a, b, b + P(0, 0, 0.7), a + P(0, 0, 0.7)])
        out.append(K.loft('cape%d' % i, 'sw_cape', 'cr', cols))
    return out


def pike(k):
    v = k['v']
    out = [K.tube('shaft', 'socket_main', 'wd', [P(X0, Y0, -24), P(X0, Y0, 15.5)], 1.05, 6)]
    for nm, z0, z1, r in (('wrap0', -15, -12.5, 1.45), ('wrap1', 7, 9.5, 1.45), ('butt', 15, 18, 1.7), ('collar', -27, -22, 1.9)):
        out.append(K.tube(nm, 'socket_main', 'st' if nm == 'butt' else 'bn', [P(X0, Y0, z0), P(X0, Y0, z1)], r, 6))
    T = 1.0 if v == 'A' else 1.2
    out.append(K.tube('tip', 'socket_main', 'bn', [P(X0, Y0, -26.6), P(X0, Y0, -31.0), P(X0, Y0, -36.0 * T + 1.0 * (T - 1))], [1.5, 1.1, 0.0], 4, flat=0.55, up=UY, tip1=True))
    # 尾びれの刃: 柄の下で前と後ろへ分かれる二つの弧（X に薄い）
    for nm, pts in (('fin_f', [(-1.5, -19.5), (-5.0, -22.0), (-9.0, -26.5), (-12.5 * T, -31.5 * T + 3 * (T - 1))]),
                    ('fin_b', [(-1.5, -20.5), (-5.5, -19.5), (-9.5, -17.5), (-11.5 * T, -15.0)])):
        P3 = [P(X0, Y0 + y, z) for y, z in pts]
        T0 = K._unit(P3[1] - P3[0])
        out.append(K.tube(nm, 'socket_main', 'bn', P3, [2.2, 2.4, 1.8, 0.0], 4, flat=0.3, up=np.cross(UX, T0), tip1=True))
    out.append(K.tube('tassel', 'socket_main', 'cr', [P(X0, Y0 - 1.2, -22.0), P(X0 + 0.3, Y0 - 4.0, -22.2), P(X0, Y0 - 7.0, -21.8)], [0.6, 0.55, 0.0], 4, tip1=True))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return legs(k) + torso(k) + spine(k) + arms(k) + head(k) + cape(k) + pike(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 鯨骨の番兵長（ラフ）', 'B': 'B 吻・下あごの角・肩当て・肩甲骨・鉾の刃を大きく', 'C': 'C B に肩の藤壺'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', -35, 12)]
    W, H = 300, 320
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('ABC'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 4.6, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/whalebone_captain_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='whalebone_captain')
        print('parts', len(F), 'tris', tri_count(F))
