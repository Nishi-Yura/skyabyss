# -*- coding: utf-8 -*-
"""羽守 feather_warden のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/fwrd_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/fwrd_gen.py bb <案> <出力.bbmodel>
モチーフ（feather_warden_final.py）: 雷翼の背の敵。外套を広げたまま空洞になった風の民の番人。凪は歩いて番をし、嵐で外套を広げて跳び突っ込む。
焼けた羽守（swrd_gen、名づき）の焼ける前の姿なので、こちらは左右そろって整った形: 銅の鷲兜（前へ出て下へ曲がる嘴の庇・頬当て・
両側の冠羽・頂のまっすぐな避雷針、兜の奥は空で黒い）・六角の銅の胸当て（真ん中を縦に稲妻の裂け目 = 唯一の光）・両肩に重ねた羽の板・
背から地面近くまで垂れる灰青の羽の外套 2 枚（突撃で翼のように開く。裾の羽は外套の骨）・右は鉤槍を握る拳（鉤槍は受け口の別の模型）・
左は白い大きな鉤爪の籠手・脚は鳥の爪の鉄靴。骨は焼けた羽守と同じ位置（裾の羽の骨はない）。前 -Z で組み、最後に flip_z。
材質: cu 銅 / ch 暗い灰青の衣 / fe 灰青の羽 / ir 黒い鉄 / bn 爪の白 / dk 兜の奥。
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
import swrd_gen as S  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
SKEL = json.loads((ROOT / 'tools/sources/feather_warden_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 20, 0)
PICK_V = 'C'
STAGE = 0
P = S.P
ell = S.ell
UX = (1, 0, 0)
UZ = (0, 0, 1)
PIV = {b['name']: P(b['pivot'][0], b['pivot'][1], -b['pivot'][2]) for b in SKEL['c0']['bones']}   # 設計の向き（前 -Z）


# 敵の武器（受け口の骨の形）は体と別のメッシュにする（lordmesh install → install_lowpoly.py --split。LowPolyGeoRenderer の OwnWeaponLayer が描く）
SPLIT = ('socket_main',)


def skeleton(c=0):
    return SKEL['c0']['bones']


def body(k):
    out = []
    # 六角の胸当て（角が前に来る六角の輪）
    out.append(K.loft('breast', 'body', 'cu', [ell(14.8, 3.8, 2.6, 0.0, 6), ell(17.6, 4.2, 3.0, -0.3, 6), ell(21.2, 4.8, 3.4, -0.5, 6),
                                               ell(24.0, 4.9, 3.2, -0.3, 6), ell(25.4, 3.9, 2.8, 0.0, 6), ell(26.2, 2.2, 2.0, 0.0, 6)]))
    out.append(K.loft('hips', 'body', 'ch', [ell(15.0, 3.9, 2.7), ell(12.6, 4.2, 2.9), ell(10.4, 4.4, 3.0)]))
    out.append(K.loft('belt', 'body', 'ir', [ell(14.2, 4.3, 3.1), ell(15.6, 4.2, 3.0)]))
    for s in (1, -1):  # 前の草摺は左右とも銅の板
        out.append(K.tube('tasset_' + ('l' if s > 0 else 'r'), 'body', 'cu', [P(s * 2.4, 14.0, -3.0), P(s * 2.7, 10.8, -3.6), P(s * 2.8, 8.6, -3.9)], [1.8, 1.9, 1.7], 4, flat=0.22, phase=math.pi / 4, up=UX))
    out.append(K.tube('tasset_b', 'body', 'ch', [P(0, 14.0, 3.0), P(0, 10.8, 3.6), P(0, 8.2, 4.0)], [3.4, 3.6, 3.4], 4, flat=0.15, phase=math.pi / 4, up=UX))
    return out


def head(k):
    v = k['v']
    pv = PIV['head']
    out = [K.tube('neck', 'head', 'ch', [pv + P(0, -1.4, 0.2), pv + P(0, 2.6, 0)], [1.7, 1.6], 7)]
    hc = P(0, 30.4, -0.2)
    out.append(K.blob('helm', 'head', 'cu', hc, [4.1, 4.3, 4.3], 11, 6))
    out.append(K.blob('void', 'head', 'dk', P(0, 29.0, -3.4), [2.6, 2.2, 1.4], 7, 3))  # 兜の奥の空
    out.append(K.tube('brow', 'head', 'cu', [P(-4.3, 33.0, -3.2), P(0, 34.0, -4.9), P(4.3, 33.0, -3.2)], [0.85, 1.05, 0.85], 5))
    out.append(K.tube('beak', 'head', 'cu', [P(0, 32.8, -3.4), P(0, 32.6, -7.0), P(0, 31.3, -9.4), P(0, 28.8, -9.8)], [1.7, 1.45, 0.9, 0.0], 6, flat=0.75, up=UX, tip1=True))
    for s in (1, -1):
        out.append(K.tube('cheek_' + ('l' if s > 0 else 'r'), 'head', 'cu', [P(s * 3.6, 31.8, -2.4), P(s * 3.9, 28.4, -3.4), P(s * 3.2, 26.2, -4.0)], [1.1, 1.0, 0.55], 4, flat=0.4, phase=math.pi / 4, up=UZ))
    if v == 'A':  # 両側の冠羽が後ろへ流れる
        for s in (1, -1):
            for j in range(3):
                b = P(s * (2.0 + 0.8 * j), 32.8 + 0.4 * j, 0.8)
                L = 7.4 - 1.1 * j
                out.append(K.tube('crest%s%d' % ('l' if s > 0 else 'r', j), 'head', 'fe', [b, b + P(s * (0.6 + 0.4 * j), L * 0.5, L * 0.4), b + P(s * (1.2 + 0.8 * j), L * 0.8, L * 1.0)], [0.95, 1.3, 0.0], 4, flat=0.16, up=UX, tip1=True))
    elif v == 'B':  # 頭の真ん中に縦の羽の鶏冠（前から後ろへ高くなる）
        for j in range(5):
            b = P(0, 33.6 + 0.2 * j, -2.4 + 1.3 * j)
            L = 4.0 + 1.1 * j
            out.append(K.tube('crest%d' % j, 'head', 'fe', [b, b + P(0, L * 0.6, L * 0.2), b + P(0, L, L * 0.6)], [1.2, 1.5, 0.0], 4, flat=0.14, up=UZ, tip1=True))
    else:  # 横へ開く翼の兜
        for s in (1, -1):
            for j in range(4):
                b = P(s * 3.6, 31.6 + 0.5 * j, 0.2 + 0.5 * j)
                L = 7.0 - 1.2 * j
                out.append(K.tube('crest%s%d' % ('l' if s > 0 else 'r', j), 'head', 'fe', [b, b + P(s * L * 0.55, L * 0.45, L * 0.2), b + P(s * L, L * 0.95, L * 0.45)], [1.0, 1.2, 0.0], 4, flat=0.16, up=UZ, tip1=True))
    top = hc + P(0, 4.2, 0.2)
    out.append(K.tube('rod', 'head', 'ir', [top + P(0, -0.8, 0), top + P(0, 4.0, 0.2), top + P(0, 7.0, 0.3)], [0.6, 0.5, 0.0], 5, tip1=True))
    out.append(K.tube('rod_ring', 'head', 'cu', [top + P(0, 2.4, 0.15), top + P(0, 3.0, 0.15)], [1.0, 1.0], 6))
    return out


def arms(k):
    v = k['v']
    out = []
    for s, arm, fore in ((-1, 'arm_r', 'forearm_r'), (1, 'arm_l', 'forearm_l')):
        pv = PIV[arm]
        el = PIV[fore]
        sd = arm[-1]
        out.append(K.blob('shoulder_' + sd, arm, 'ch', pv, [1.8, 1.8, 1.8], 7, 3))
        out.append(K.tube('upper_' + sd, arm, 'ch', [pv + P(s * 0.6, -1.0, 0), el], [1.6, 1.45], 7))
        # 重ねた羽の板の肩当て（3 枚、外へ下がる）
        tilt = lambda p, d, x0=pv[0], s=s: P(p[0], p[1] - 0.45 * max(0.0, s * (p[0] - x0)), p[2])
        for j in range(3):
            out.append(K.blob('pad%s%d' % (sd, j), arm, 'fe', pv + P(s * (0.8 + 0.8 * j), 1.3 - 1.4 * j, 0.2 * j), [3.2 - 0.35 * j, 0.9, 3.0 - 0.3 * j], 9, 3, fn=tilt))
        out.append(K.blob('elbow_' + sd, fore, 'ir', el, [1.8, 1.8, 1.8], 7, 3))
    fa, sk = PIV['forearm_r'], PIV['socket_main']
    # 籠手と拳は一つの長い塊（重ねると検査の内外が打ち消し合うので籠手の筒は作らない。柄は塊の真ん中を通る）
    out.append(K.blob('fist_r', 'forearm_r', 'ir', sk + (fa - sk) * 0.15, [2.3, 3.2, 2.3], 8, 4))
    # 左: 白い大きな鉤爪の籠手
    fa = PIV['forearm_l']
    hand = fa + P(0.3, -6.2, -1.4)
    out.append(K.tube('vamb_l', 'forearm_l', 'ir', [fa, hand], [1.45, 1.6], 7))
    out.append(K.blob('hand_l', 'forearm_l', 'ir', hand, [1.8, 1.6, 1.8], 7, 3))
    for j, dx in enumerate((-1.1, 0.0, 1.1)):
        b = hand + P(dx, -0.7, -0.6)
        out.append(K.tube('claw%d' % j, 'forearm_l', 'bn', [b + P(0, 0.8, 0.2), b + P(dx * 0.3, -1.6, -1.0), b + P(dx * 0.4, -3.2, 0.4)], [0.55, 0.42, 0.0], 4, tip1=True))
    b = hand + P(-1.6, 0.2, 0.2)
    out.append(K.tube('thumb', 'forearm_l', 'bn', [b + P(0.8, 0, 0), b + P(-0.6, -1.4, -0.8), b + P(-0.4, -2.6, 0.2)], [0.5, 0.38, 0.0], 4, tip1=True))
    return out


def cloak(k, bone):
    v = k['v']
    pv = PIV[bone]
    s = -1 if bone.endswith('l') else 1          # cloak_l は -X 側
    out = [K.blob('clasp_' + bone[-1], bone, 'cu', pv + P(s * 0.6, 0, 0.2), [1.5, 1.3, 1.1], 7, 3)]
    xc = s * 3.0
    bot = 6.0
    pts = [P(xc * 0.6, 25.0, 3.0), P(xc, 21.0, 3.8), P(xc * 1.08, 13.5, 4.4), P(xc * 1.12, bot, 4.8)]
    W = 3.4
    out.append(K.tube('panel_' + bone[-1], bone, 'ch', pts, [W * 0.8, W, W * 1.05, W * 1.05], 4, flat=0.14, phase=math.pi / 4, up=UX))
    out.append(K.blob('mantle_' + bone[-1], bone, 'fe', P(xc * 0.75, 24.6, 3.2), [3.2, 1.3, 1.5], 8, 3))
    # 外套の外に重なる羽の列（3 段）と裾の整った羽
    for r, y in enumerate((20.0, 14.6, 9.2)):
        for j in range(3):
            f = (j - 1) * 0.9
            b = P(xc * 1.05 + f * W * 0.7, y + 2.0, 4.6 + 0.2 * r)
            L = 5.6
            out.append(K.tube('row%d%d_%s' % (r, j, bone[-1]), bone, 'fe', [b, b + P(f * 0.2, -L * 0.55, 0.35), b + P(f * 0.4, -L, 0.45)], [1.0, 1.05, 0.0], 4, flat=0.2, up=UZ, tip1=True))
    return out


def legs(k):
    out = S.legs(k)
    for bone in ('leg_l', 'leg_r'):
        s = 1 if PIV[bone][0] > 0 else -1
        an = P(s * 2.3, 2.0, 0.0)
        for j, dx in enumerate((-0.9, 0.0, 0.9)):  # 鳥の爪の鉄靴: 前へ 3 本・後ろへ 1 本
            b = an + P(dx, -1.2, -2.4)
            out.append(K.tube('talon%d_%s' % (j, bone[-1]), bone, 'bn', [b, b + P(dx * 0.5, -0.4, -1.8), b + P(dx * 0.6, -1.2, -2.4)], [0.45, 0.35, 0.0], 4, tip1=True))
        b = an + P(0, -1.0, 1.4)
        out.append(K.tube('spur_' + bone[-1], bone, 'bn', [b, b + P(0, -0.6, 1.4), b + P(0, -1.2, 1.8)], [0.4, 0.3, 0.0], 4, tip1=True))
    return out


def glaive(k):
    """鉤槍（骨 socket_main。前の箱の模型と同じ大きさ: 骨の柄 y 1〜42、銅の穂先と外 (-X) へ曲がる鉤）。敵の武器を分けるときに受け口の装備へ移す。"""
    out = []
    x, z = -6.6, -4.3
    out.append(K.tube('gl_shaft', 'socket_main', 'bn', [P(x, 1.2, z), P(x, 21.0, z), P(x, 41.6, z)], [0.5, 0.48, 0.48], 6))
    out.append(K.blob('gl_butt', 'socket_main', 'cu', P(x, 0.9, z), [0.95, 0.95, 0.95], 6, 3))
    out.append(K.tube('gl_grip', 'socket_main', 'ch', [P(x, 15.6, z), P(x, 19.2, z)], [0.78, 0.78], 6))
    out.append(K.tube('gl_collar', 'socket_main', 'cu', [P(x, 40.8, z), P(x, 43.0, z)], [1.1, 1.0], 6))
    # 穂先: 縦の木の葉の刃
    out.append(K.loft('gl_head', 'socket_main', 'cu', [[P(x + dx, y, z + dz) for dx, dz in ((-hw, 0), (0, -0.45), (hw, 0), (0, 0.45))] for y, hw in ((42.6, 0.7), (44.6, 1.6), (47.0, 1.1), (49.2, 0.12))]))
    # 鉤: 外 (-X) へ伸びて先が下へ曲がる
    out.append(K.tube('gl_hook', 'socket_main', 'cu', [P(x, 42.0, z), P(x - 2.6, 43.4, z), P(x - 5.4, 44.2, z), P(x - 8.6, 43.4, z), P(x - 10.6, 41.0, z)], [0.75, 0.7, 0.62, 0.5, 0.0], 5, flat=0.5, up=(0, 1, 0), tip1=True))
    return out


def build(v=None, st=None, design=False):
    v = v or PICK_V
    k = dict(v=v, st=0)
    F = body(k) + head(k) + arms(k) + cloak(k, 'cloak_l') + cloak(k, 'cloak_r') + legs(k) + glaive(k)
    return F if design else S.flip_z(F)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 両側の冠羽が後ろへ', 'B': 'B 真ん中の羽の鶏冠', 'C': 'C 横へ開く翼の兜'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', 35, 12), ('斜め後ろ', 215, 12)]
    W, H_ = 260, 320
    sheet = Image.new('RGBA', (W * 4, (H_ + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('ABC'):
        y = r * (H_ + 30)
        F = build(v)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H_), 6.6, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/feather_warden_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='feather_warden')
        print('parts', len(F), 'tris', tri_count(F))
