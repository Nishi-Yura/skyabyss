# -*- coding: utf-8 -*-
"""野盗の頭目 bandit_chief のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/bdch_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/bdch_gen.py bb <案> <出力.bbmodel>
モチーフ（bandit_chief_final.py）: 野盗・弓手の仲間で一回り大きい（骨 1.2 倍）。肩幅が広く、腹が出た樽の胴。
角の片方が折れた古い鉄の兜 / 右目の眼帯と顎ひげ / 右肩だけ大きな岩殻の板（2 枚重ね）/ 胸に斜めに打ち付けた鉄板（鋲）/
狼の毛皮の肩掛け / 赤い腰帯と前の垂れ（頭目の印）/ 右手に両手持ちの大きな手斧（三日月の刃）。前は -Z。骨は今の geo のまま。
斧の部品は骨 weapon だけに置く（あとで敵の武器を分けるため）。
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
SKEL = json.loads((ROOT / 'tools/sources/bandit_chief_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 19, 0)
PICK_V = 'D'
STAGE = 0


# 敵の武器（受け口の骨の形）は体と別のメッシュにする（lordmesh install → install_lowpoly.py --split。LowPolyGeoRenderer の OwnWeaponLayer が描く）
SPLIT = ('weapon',)


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def body(k):
    v = k['v']
    out = []
    # 樽の胴（腹が前へ出る）
    out.append(K.tube('torso', 'body', 'tn', [P(0, 14.6, 0.2), P(0, 18.0, -0.4), P(0, 22.6, 0.0), P(0, 27.6, 0.3)], [4.4, 5.0, 5.2, 4.6], 8, flat=0.66, up=(1, 0, 0), phase=math.pi / 8))
    # 赤い腰帯と前の垂れ
    out.append(K.tube('sash', 'body', 'rd', [P(0, 14.6, 0.0), P(0, 16.4, -0.2)], [4.9, 5.1], 8, flat=0.7, up=(1, 0, 0), phase=math.pi / 8))
    out.append(K.tube('sash_tail', 'body', 'rd', [P(-1.6, 15.4, -3.4), P(-1.9, 12.4, -3.6), P(-1.6, 9.6, -3.3)], [1.3, 1.2, 1.1], 4, flat=0.35, up=(0, 0, 1), phase=math.pi / 4))
    out.append(K.tube('skirt', 'body', 'le', [P(0, 15.0, 0.1), P(0, 11.6, 0.2)], [4.8, 5.2], 8, flat=0.66, up=(1, 0, 0), phase=math.pi / 8))
    # 胸に斜めに打ち付けた鉄板
    c = P(1.2, 22.4, -3.9)
    out.append(K.tube('chest_plate', 'body', 'ir', [c + P(-2.0, -1.6, 0.15), c + P(2.0, 1.6, -0.15)], [2.4, 2.4], 4, flat=0.25, up=(0, 0, 1), phase=math.pi / 4))
    for i, d in enumerate((P(-2.2, -0.4, -0.5), P(1.4, -2.6, -0.5), P(2.2, 0.4, -0.7), P(-1.4, 2.6, -0.7))):
        out.append(K.blob('rivet%d' % i, 'body', 'ir', c + d, [0.4, 0.4, 0.3], 4, 2))
    # 狼の毛皮の肩掛け（首の周りと背）
    out.append(K.tube('fur', 'body', 'fr', [P(0, 26.0, 0.4), P(0, 28.4, 0.6)], [5.6, 4.6], 9, flat=0.72, up=(1, 0, 0)))
    out.append(K.tube('fur_back', 'body', 'fr', [P(0, 27.6, 3.0), P(0, 23.4, 4.0), P(0.4, 19.4, 4.2)], [4.0, 3.6, 2.2], 6, flat=0.3, up=(1, 0, 0)))
    if v == 'D':  # 頭目の印: 背に差した旗竿（赤い破れ旗・横木に獲物の頭骨 2 つと鐘）。腹を樽に
        out.append(K.blob('belly', 'body', 'tn', P(0, 18.2, -1.6), [4.6, 3.8, 3.6], 8, 4))
        out.append(K.tube('pole', 'body', 'wd', [P(1.2, 15.0, 4.0), P(1.4, 34.0, 4.8), P(1.6, 46.0, 5.4)], [0.55, 0.5, 0.42], 5))
        out.append(K.blob('pole_cap', 'body', 'ir', P(1.6, 46.4, 5.4), [0.8, 1.0, 0.8], 5, 3))
        out.append(K.tube('bar', 'body', 'wd', [P(-5.0, 43.4, 5.2), P(1.5, 43.6, 5.3), P(5.6, 43.2, 5.4)], [0.4, 0.45, 0.4], 4))
        out.append(K.tube('flag', 'body', 'rd', [P(-4.8, 43.2, 5.3), P(-5.0, 39.0, 5.6), P(-4.6, 34.6, 5.4)], [0.25, 0.25, 0.25], 4))  # 旗の縁の縄
        # 旗: 竿と横木から垂れる布（燕尾に裂ける）
        out.append(K.loft('banner', 'body', 'rd', [[P(1.4, 43.0, 5.0), P(-4.7, 43.0, 5.2), P(-4.7, 43.0, 5.6), P(1.4, 43.0, 5.4)],
                                                    [P(1.4, 38.0, 5.0), P(-4.8, 37.6, 5.2), P(-4.8, 37.6, 5.6), P(1.4, 38.0, 5.4)],
                                                    [P(1.3, 33.6, 5.0), P(-4.7, 33.0, 5.2), P(-4.7, 33.0, 5.6), P(1.3, 33.6, 5.4)]]))
        for j, (x, ln) in enumerate(((-2.6, 4.2), (0.4, 3.0))):
            out.append(K.tube('tail%d' % j, 'body', 'rd', [P(x, 27.8, 5.3), P(x + 0.2, 27.8 - ln, 5.4)], [1.3, 0.0], 4, flat=0.25, up=(0, 0, 1), tip1=True))
        for j, x in enumerate((4.6, -2.2)):
            out.append(K.tube('cord%d' % j, 'body', 'le', [P(x, 37.2, 5.4), P(x, 35.2, 5.4)], [0.18, 0.18], 4))
        out.append(K.blob('trophy0', 'body', 'bn', P(4.6, 40.0, 5.4), [1.2, 1.3, 1.3], 6, 3))
        out.append(K.tube('bell', 'body', 'ir', [P(-2.2, 41.4, 5.4), P(-2.2, 40.6, 5.4), P(-2.2, 39.4, 5.4)], [0.4, 0.9, 1.2], 6))
    if v == 'C':  # 狼の頭の飾り（背に垂れる）
        out.append(K.blob('wolf_skull', 'body', 'bn', P(0, 29.2, 4.0), [1.8, 1.4, 2.4], 6, 3))
    return out


def head(k):
    v = k['v']
    out = []
    h = PIV['head']
    out.append(K.tube('neck', 'head', 'sk', [h + P(0, -2.0, 0.2), h + P(0, 1.8, 0)], [2.1, 2.0], 6))
    out.append(K.blob('face', 'head', 'sk', h + P(0, 4.0, -0.2), [3.4, 3.7, 3.4], 7, 4))
    out.append(K.tube('nose', 'head', 'sk', [h + P(0, 4.6, -3.2), h + P(0, 3.6, -3.9)], [0.7, 0.5], 4))
    # 顎ひげ（下へ尖る）
    out.append(K.tube('beard', 'head', 'hr', [h + P(0, 2.6, -2.6), h + P(0, 0.6, -3.2), h + P(0, -1.8, -3.0)], [2.6, 1.9, 0.0], 6, flat=0.55, up=(1, 0, 0), tip1=True))
    out.append(K.blob('eye1', 'head', 'dk', h + P(1.4, 5.0, -3.1), [0.5, 0.35, 0.3], 5, 3))
    # 右目の眼帯と紐
    out.append(K.tube('patch', 'head', 'le', [h + P(-1.4, 5.6, -3.3), h + P(-1.4, 4.4, -3.3)], [0.9, 0.8], 5, flat=0.4, up=(1, 0, 0)))
    out.append(K.tube('patch_cord', 'head', 'le', [h + P(-3.4, 6.2, -1.6), h + P(-1.4, 5.4, -3.4), h + P(1.6, 6.6, -3.2), h + P(3.4, 6.8, -1.4)], [0.2, 0.2, 0.2, 0.2], 4))
    # 鉄の兜
    if v in ('A', 'C', 'D'):
        out.append(K.tube('helm', 'head', 'ir', [h + P(0, 5.6, 0), h + P(0, 7.0, 0), h + P(0, 8.8, 0.2), h + P(0, 9.8, 0.2)], [3.9, 3.9, 3.0, 0.0], 8, tip1=True, phase=math.pi / 8))
        out.append(K.tube('helm_rim', 'head', 'ir', [h + P(0, 5.4, 0), h + P(0, 6.2, 0)], [4.2, 4.2], 8, phase=math.pi / 8))
        out.append(K.tube('nasal', 'head', 'ir', [h + P(0, 6.0, -3.9), h + P(0, 4.2, -4.0)], [0.45, 0.4], 4))
        # 角: 左は長く上へ反り、右は折れた根元
        out.append(K.tube('horn_l', 'head', 'bn', [h + P(3.2, 7.4, 0), h + P(5.2, 8.6, -0.2), h + P(6.4, 11.4, -0.6), h + P(6.0, 13.6, -1.0)], [1.0, 0.85, 0.55, 0.0], 5, tip1=True))
        out.append(K.tube('horn_r', 'head', 'bn', [h + P(-3.2, 7.4, 0), h + P(-4.8, 8.4, -0.2), h + P(-5.4, 9.2, -0.3)], [1.0, 0.9, 0.8], 5))
    else:  # B 両角の兜に毛皮の頭巾
        out.append(K.blob('helm', 'head', 'fr', h + P(0, 6.2, 0.6), [4.1, 3.6, 4.0], 7, 4))
        for s in (-1, 1):
            out.append(K.tube('horn%d' % (s > 0), 'head', 'bn', [h + P(s * 3.4, 7.4, 0), h + P(s * 5.6, 8.0, -0.4), h + P(s * 6.6, 10.6, -1.0)], [1.0, 0.7, 0.0], 5, tip1=True))
    return out


def limbs(k):
    v = k['v']
    out = []
    for arm, fore in (('left_arm', 'left_forearm'), ('right_arm', 'right_forearm')):
        a, f = PIV[arm], PIV[fore]
        s = 1 if a[0] > 0 else -1
        out.append(K.tube(arm + '_up', arm, 'sk', [a + P(-s * 0.6, 0.6, 0), f], [2.1, 1.9], 6))
        out.append(K.tube(fore + '_lo', fore, 'sk', [f + P(0, 0.8, 0), f + P(0, -5.6, -0.2)], [1.85, 1.7], 6))
        out.append(K.tube(fore + '_wrap', fore, 'le', [f + P(0, -2.4, -0.1), f + P(0, -5.8, -0.2)], [2.0, 2.0], 6))  # 革の籠手
        out.append(K.blob(fore + '_hand', fore, 'sk', f + P(s * 0.2, -7.0, -0.4), [1.6, 1.7, 1.6], 6, 3))
        if s < 0:  # 右肩だけ大きな岩殻の板（2 枚重ね）
            big = 1.5 if v in ('A', 'D') else 1.0
            out.append(K.blob('rock0', arm, 'rk', a + P(-0.6, 1.4, 0), [3.4 * big, 2.0 * big, 3.2 * big], 6, 3))
            out.append(K.blob('rock1', arm, 'rk', a + P(-1.8, -0.6, 0.2), [2.8 * big, 1.6 * big, 2.8 * big], 6, 3))
            out.append(K.tube('rock_spike', arm, 'rk', [a + P(-1.6, 2.6, 0.4), a + P(-3.4, 5.0, 0.8)], [1.0, 0.0], 4, tip1=True))
        else:
            out.append(K.blob(arm + '_sh', arm, 'fr', a + P(0.4, 0.8, 0), [2.6, 2.2, 2.6], 6, 3))
    for leg in ('leg_l', 'leg_r'):
        l = PIV[leg]
        s = 1 if l[0] > 0 else -1
        kn = l + P(s * 0.1, -6.6, -0.3)
        out.append(K.tube(leg + '_up', leg, 'tr', [l + P(0, 1.6, 0), kn], [2.3, 2.0], 6))
        out.append(K.tube(leg + '_lo', leg, 'tr', [kn, P(l[0] + s * 0.1, 3.2, 0)], [2.0, 1.8], 6))
        out.append(K.tube(leg + '_boot', leg, 'bt', [P(l[0] + s * 0.1, 4.2, 0.2), P(l[0] + s * 0.1, 0.7, 0)], [2.0, 2.2], 6))
        out.append(K.blob(leg + '_toe', leg, 'bt', P(l[0] + s * 0.1, 1.1, -2.0), [1.9, 1.1, 1.7], 6, 3))
    # 両手持ちの大きな手斧（骨 weapon）: 柄は前後に通り、先に三日月の刃
    w = PIV['weapon']
    x, y = w[0], w[1]
    out.append(K.tube('haft', 'weapon', 'wd', [P(x, y, 3.8), P(x, y, -12.4)], [0.75, 0.7], 6))
    out.append(K.tube('haft_wrap', 'weapon', 'le', [P(x, y, 2.2), P(x, y, -2.8)], [0.9, 0.9], 6))
    out.append(K.blob('axe_cheek', 'weapon', 'ir', P(x, y, -10.6), [1.0, 2.0, 1.8], 6, 3))
    out.append(K.tube('axe_back', 'weapon', 'ir', [P(x, y, -9.0), P(x, y, -7.2)], [1.0, 0.0], 4, tip1=True, up=(1, 0, 0)))
    # 三日月の刃: 上の角から下の角へ前へ膨らむ弧（左右に薄い）
    arc = [P(x, y + 7.8, -16.6), P(x, y + 5.0, -15.8), P(x, y + 1.6, -15.4), P(x, y - 1.6, -15.4), P(x, y - 5.0, -15.8), P(x, y - 7.8, -16.6)]
    out.append(K.tube('axe_edge', 'weapon', 'mt', arc, [0.0, 1.5, 1.9, 1.9, 1.5, 0.0], 4, flat=0.22, up=(0, 0, 1), phase=math.pi / 2, tip0=True, tip1=True))
    out.append(K.tube('axe_blade', 'weapon', 'ir', [P(x, y + 5.4, -14.0), P(x, y, -11.6), P(x, y - 5.4, -14.0)], [1.2, 2.2, 1.2], 4, flat=0.22, up=(0, 0, 1), phase=math.pi / 2))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return body(k) + head(k) + limbs(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 片角の兜・大きな岩殻の肩（ラフ）', 'B': 'B 毛皮の頭巾に両角', 'C': 'C 片角の兜・背に狼の頭', 'D': 'D A に背の旗竿（赤い燕尾の破れ旗・頭骨と鐘）と樽の腹'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', -35, 15)]
    W, H = 280, 320
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('AD'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 6.4, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/bandit_chief_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='bandit_chief')
        print('parts', len(F), 'tris', tri_count(F))
