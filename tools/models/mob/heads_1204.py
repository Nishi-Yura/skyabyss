# -*- coding: utf-8 -*-
"""王・主の頭の作り直し（12/04 夜）。人の顔（目 2 つ・鼻・口）の並びを使わず、モチーフそのものを頭にする。

骨の王の頭（kbm_gen.skull、23 部品）と同じ密度で組む。
  灰 = 窯（丸い焚き口ひとつが目、煙突、銅の帯と排気の管）
  塩 = 割れた晶洞（左右の殻の割れ目に晶が詰まり、奥に縦の光）
  影 = 蜘蛛の頭（頭巾の中に頭胸の板、目 8 つ、大きな鋏角）
  雷 = 銅の籠に閉じた雷の玉（碍子を重ねた笠、玉から籠へ走る稲妻）
  肋の主 = 鹿の長い頭骨（横を向く眼窩、長い鼻づら、下顎枝で顎の支点を受ける）

  python -I tools/models/mob/heads_1204.py prev <王> [<出力.png>]          # 頭の寄りの絵（前・斜め・横）
  python -I tools/models/mob/heads_1204.py bb <王> <出力.bbmodel> [部品,...] # 新しい頭 + 消す部品（DEL_<名前>）を Blockbench へ
王: ash salt shadow storm rib
"""
from __future__ import annotations

import importlib
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402

Q = math.pi / 4


def P(*a):
    return np.array(a, float)


def disc(name, bone, mat, c, r, h, n=8, axis=(0, 1, 0)):
    a = K._unit(axis)
    return K.tube(name, bone, mat, [c - a * h / 2, c + a * h / 2], [r, r], n, phase=math.pi / n)


def circle(c, r, n, plane='xy'):
    out = []
    for i in range(n + 1):
        t = 2 * math.pi * i / n
        if plane == 'xy':
            out.append(c + P(r * math.cos(t), r * math.sin(t), 0))
        else:
            out.append(c + P(r * math.cos(t), 0, r * math.sin(t)))
    return out


# ---------------------------------------------------------------------- 灰の王: 窯
def ash():
    hy, hz = 42.2, -2.6
    B = 'head'
    c = P(0, hy, hz + 0.4)
    o = [K.tube('ak_kiln', B, 'ir2', [c + P(0, -3.4, 0), c + P(0, -0.4, 0), c + P(0, 2.4, 0)], [3.4, 3.9, 3.3], 8, phase=math.pi / 8)]
    o.append(K.tube('ak_dome', B, 'ir', [c + P(0, 2.2, 0), c + P(0, 3.4, 0.3), c + P(0, 4.0, 0.8)], [3.4, 2.4, 1.2], 8, phase=math.pi / 8))
    # 煙突（後ろ寄りに傾く）と笠
    s0 = c + P(0, 3.4, 1.0)
    s1 = c + P(0, 8.4, 2.6)
    o.append(K.tube('ak_stack', B, 'ir', [s0, s0 + (s1 - s0) * 0.5, s1], [1.1, 1.0, 0.9], 6))
    o.append(disc('ak_stackcap', B, 'cu', s1 + P(0, 0.2, 0.06), 1.5, 0.5, 6, axis=s1 - s0))
    o.append(K.blob('ak_smoke', B, 'gl', s1 + P(0, 0.6, 0.2), [0.8, 0.5, 0.8], 5, 3))
    # 銅の帯 2 本
    o.append(disc('ak_band0', B, 'cu', c + P(0, 1.7, 0), 3.75, 0.5))
    o.append(disc('ak_band1', B, 'cu', c + P(0, -2.6, 0), 3.85, 0.5))
    # 焚き口 = ひとつ目: 銅の丸枠・格子・奥の火・鋲・蝶番・閂
    d = c + P(0, -0.4, -3.75)
    o.append(K.tube('ak_door', B, 'cu', circle(d, 1.9, 10), 0.38, 4, phase=Q))
    o.append(K.blob('ak_fire', B, 'gl', d + P(0, 0, 0.5), [1.7, 1.7, 0.6], 8, 4))
    o.append(K.blob('ak_fireeye', B, 'gl', d + P(0.25, 0.1, 0.1), [0.45, 1.1, 0.3], 4, 3))
    for j, y in enumerate((-0.9, 0.0, 0.9)):
        w = math.sqrt(max(0.0, 1.9 ** 2 - y * y)) - 0.1
        o.append(K.tube('ak_grate%d' % j, B, 'ir2', [d + P(-w, y, -0.05), d + P(w, y, -0.05)], 0.18, 4))
    for j in range(8):
        t = 2 * math.pi * j / 8 + math.pi / 8
        o.append(K.blob('ak_rv%d' % j, B, 'cu', d + P(2.55 * math.cos(t), 2.55 * math.sin(t), 0.25), [0.28, 0.28, 0.28], 4, 3))
    o.append(K.blob('ak_hinge', B, 'cu', d + P(-2.2, 0, 0.1), [0.45, 1.3, 0.45], 4, 3))
    o.append(K.tube('ak_latch', B, 'ir2', [d + P(1.6, -0.2, -0.2), d + P(2.6, -0.4, -0.1)], 0.22, 4))
    # 横の排気の管（後ろへ回って上へ）
    for s in (-1, 1):
        a = c + P(s * 3.7, -0.6, 0.6)
        o.append(K.tube('ak_pipe%d' % (s > 0), B, 'cu', [a - P(s * 0.6, 0, 0), a + P(s * 1.2, 0.6, 1.0), a + P(s * 1.6, 2.8, 2.2), a + P(s * 1.4, 4.4, 2.8)],
                        [0.55, 0.55, 0.5, 0.45], 6))
        o.append(K.blob('ak_pipeg%d' % (s > 0), B, 'gl', a + P(s * 1.4, 4.7, 2.8), [0.4, 0.3, 0.4], 4, 3))
    # 下の灰受け（顎の代わり）
    o.append(K.tube('ak_ashpan', B, 'ir', [c + P(0, -3.4, -0.6), c + P(0, -4.0, -1.4)], [3.0, 2.4], 8, phase=math.pi / 8))
    dels = ['mask', 'hood', 'eyeL_s', 'eyeL', 'eyeR_s', 'eyeR', 'grill0', 'grill1']
    return o, dels, c


# ---------------------------------------------------------------------- 塩の王: 割れた晶洞
def salt():
    hy = 45.0
    B = 'head'
    c = P(0, hy, -1.0)
    o = []
    for s in (-1, 1):
        # 前で V に開いた殻（内側は平らに割れた面）
        o.append(K.blob('sg_shell%d' % (s > 0), B, 'sa2', c + P(s * 2.5, 0, 0.6), [1.7, 4.0, 3.0], 8, 5, rot=K.rot_m(0, s * -28, s * -5)))
        o.append(K.tube('sg_drip%d' % (s > 0), B, 'sa', [c + P(s * 2.2, -3.2, 0.2), c + P(s * 2.3, -5.2, 0.0)], [0.55, 0.0], 4, tip1=True))
    # 割れ目の奥の光と、詰まった晶（短く太い晶が外へ向く）
    o.append(K.blob('sg_glow', B, 'gl', c + P(0, 0.2, -0.6), [1.5, 3.4, 1.5], 6, 4))
    xs = ((0.0, 2.6, P(0, 1, -0.6), 2.2, 0.8), (-0.7, 1.2, P(-0.7, 0.3, -1), 1.8, 0.75), (0.8, 0.6, P(0.8, 0.1, -1), 1.9, 0.8),
          (-0.5, -0.8, P(-0.6, -0.3, -1), 1.6, 0.7), (0.6, -1.9, P(0.6, -0.6, -1), 1.7, 0.7), (0.0, -3.0, P(0, -1, -0.6), 1.5, 0.65),
          (0.1, 0.1, P(0.1, 0.2, -1), 1.3, 0.6))
    for j, (x, y, dv, ln, r) in enumerate(xs):
        dd = K._unit(dv)
        b = c + P(x * 0.8, y, -1.4)
        o.append(K.tube('sg_x%d' % j, B, 'cr', [b - dd * 0.8, b + dd * ln * 1.5], [r * 1.5, 0.0], 6, tip1=True))
    # 奥の縦の目
    o.append(K.blob('sg_eye', B, 'gl', c + P(0.2, 0.6, -2.6), [0.5, 1.5, 0.5], 4, 4))
    dels = ['face', 'eyeL_s', 'eyeL', 'eyeR_s', 'eyeR', 'tear', 'skull', 'cheek']
    # 12/05: 遠目で顔が小さい → 晶洞を 1.5 倍にして冠の晶より前へ出す（支点のまわりで拡げ、前へ 1.6）
    S, fwd = 1.5, P(0, 0.4, -1.6)
    for q in o:
        q.V = c + (q.V - c) * S + fwd
    return o, dels, c


# ---------------------------------------------------------------------- 影の王: 頭巾の中の蜘蛛の頭
def shadow():
    h = P(0, 43.3, -7.0)
    c = h + P(0, -1.0, -1.6)
    B = 'head'
    o = [K.blob('sp_head', B, 'sh2', c + P(0, 0.2, 0.3), [2.5, 2.1, 2.6], 8, 5,
                fn=lambda p, d: p + P(0, 0, 0.4) * max(0, -d[2]) * max(0, -d[1]))]
    o.append(K.tube('sp_mark', B, 'cr', [c + P(0, 2.1, 1.4), c + P(0, 2.4, 0.0), c + P(0, 2.0, -1.4)], [0.2, 0.35, 0.2], 4, flat=0.4, up=(0, 1, 0)))
    eyes = [(-0.75, 0.5, -2.3, 0.6), (0.75, 0.5, -2.3, 0.6), (-1.7, 1.0, -1.8, 0.42), (1.7, 1.0, -1.8, 0.42),
            (-0.55, 1.75, -1.7, 0.32), (0.55, 1.75, -1.7, 0.32), (-2.3, 0.1, -0.7, 0.3), (2.3, 0.1, -0.7, 0.3)]
    for i, (x, y, z, r) in enumerate(eyes):
        o.append(K.blob('sp_sock%d' % i, B, 'sk', c + P(x, y, z + 0.2), [r * 1.3] * 3, 6, 4))
        o.append(K.blob('sp_eye%d' % i, B, 'gl', c + P(x, y, z - 0.15), [r, r, r * 0.8], 6, 4))
    for s in (-1, 1):
        b = c + P(s * 0.95, -1.5, -1.9)
        o.append(K.blob('sp_chel%d' % (s > 0), B, 'sh', b, [1.0, 1.6, 1.0], 6, 4, rot=K.rot_m(20, 0, 0)))
        o.append(K.tube('sp_fang%d' % (s > 0), B, 'gy', [b + P(0, -1.2, -0.6), b + P(s * 0.3, -2.4, -1.5), b + P(-s * 0.7, -3.4, -1.3)],
                        [0.45, 0.3, 0.0], 4, tip1=True))
        p0 = c + P(s * 2.1, -1.4, -0.6)
        o.append(K.tube('sp_palp%d' % (s > 0), B, 'sh', [p0, p0 + P(s * 1.0, -0.6, -1.6), p0 + P(s * 0.6, -2.6, -2.8)], [0.5, 0.42, 0.32], 4))
        o.append(K.blob('sp_palpt%d' % (s > 0), B, 'cr', p0 + P(s * 0.6, -2.8, -2.9), [0.42, 0.5, 0.42], 4, 3))
    dels = ['mask', 'eyeL_s', 'eyeL', 'eyeR_s', 'eyeR', 'mark', 'mark2']
    # 12/05: 面が小さい → 蜘蛛の頭を 1.4 倍にして頭巾の口から前へ 1.4 出す
    S, fwd = 1.4, P(0, 0.0, -1.4)
    for q in o:
        q.V = c + (q.V - c) * S + fwd
    return o, dels, c


# ---------------------------------------------------------------------- 雷の王: 銅の籠の雷の玉
def storm():
    h = P(0, 40.7, 0.0)
    c = h + P(0, 3.2, -1.2)
    B = 'head'
    o = [disc('st_collar', B, 'cu', c + P(0, -3.0, 0), 2.6, 0.8, 8)]
    o.append(disc('st_collar2', B, 'ir', c + P(0, -3.7, 0), 2.2, 0.7, 8))
    n = 6
    for j in range(n):
        t = 2 * math.pi * j / n + math.pi / 6
        u = P(math.cos(t), 0, math.sin(t))
        o.append(K.tube('st_bar%d' % j, B, 'cu', [c + u * 2.4 + P(0, -2.8, 0), c + u * 3.3 + P(0, 0, 0), c + u * 2.0 + P(0, 2.8, 0)], 0.26, 4))
    o.append(K.blob('st_core', B, 'gl', c, [1.9, 2.1, 1.9], 8, 5))
    o.append(K.blob('st_corein', B, 'wh', c + P(0, 0, -0.2), [1.1, 1.3, 1.1], 6, 4))
    # 玉から籠へ走る稲妻（折れ線）
    for j, (a, b2) in enumerate(((P(-1.2, 0.8, -1.2), P(-2.6, 1.9, -1.6)), (P(1.4, -0.4, -1.0), P(2.9, -1.2, -1.3)), (P(0.2, 1.6, 1.2), P(0.9, 2.4, 2.4)))):
        m = (a + b2) / 2 + P(0.4, -0.5, 0)
        o.append(K.tube('st_bolt%d' % j, B, 'gl', [c + a, c + m, c + b2], 0.16, 4))
    # 笠: 白い碍子 3 段 + 銅の竿
    for j, (y, r) in enumerate(((2.9, 2.6), (3.6, 2.0), (4.3, 1.4))):
        o.append(disc('st_ins%d' % j, B, 'wh', c + P(0, y, 0), r, 0.45, 8))
    o.append(K.tube('st_rod', B, 'cu', [c + P(0, 2.6, 0), c + P(0, 7.2, 0.4)], [0.4, 0.25], 6))
    o.append(K.blob('st_rodt', B, 'gl', c + P(0, 7.5, 0.4), [0.5, 0.7, 0.5], 4, 3))
    # 笠の上の鉄の台（避雷針の林の冠を受ける）
    o.append(K.blob('st_cap', B, 'ir', P(0, 46.6, 0.7), [3.4, 1.1, 3.2], 8, 4))
    dels = ['helm', 'visor', 'eyeL', 'eyeR']
    return o, dels, c


# ---------------------------------------------------------------------- 肋の主: 鹿の長い頭骨
def rib():
    c = P(0, 54.0, -1.4)
    jw = P(0, 50.5, -3.5)
    B = 'head'
    o = [K.blob('rd_cran', B, 'bn', c + P(0, 1.0, 1.2), [2.8, 2.6, 3.0], 8, 5)]
    o.append(K.tube('rd_snout', B, 'bn', [c + P(0, 0.4, -0.8), c + P(0, -0.4, -4.4), c + P(0, -1.0, -7.6)], [2.3, 1.6, 1.0], 6, phase=math.pi / 6))
    o.append(K.tube('rd_nasal', B, 'bn', [c + P(0, 1.9, -1.4), c + P(0, 1.0, -5.0), c + P(0, 0.0, -7.8)], [0.6, 0.55, 0.4], 4, phase=Q))
    o.append(K.blob('rd_nose', B, 'sk', c + P(0, -0.3, -7.9), [0.55, 0.45, 0.4], 4, 3))
    for s in (-1, 1):
        # 横を向く眼窩・眉の張り・目
        o.append(K.blob('rd_sock%d' % (s > 0), B, 'sk', c + P(s * 2.3, 0.9, -1.4), [0.6, 1.0, 1.25], 6, 4))
        o.append(K.blob('rd_eye%d' % (s > 0), B, 'gl', c + P(s * 2.6, 0.8, -1.4), [0.25, 0.45 if s < 0 else 0.3, 0.55], 4, 3))
        o.append(K.tube('rd_brow%d' % (s > 0), B, 'bn', [c + P(s * 1.4, 2.4, 0.2), c + P(s * 2.6, 2.1, -1.2), c + P(s * 2.2, 1.6, -2.8)], [0.5, 0.55, 0.4], 4, phase=Q))
        # 上の歯の列（奥歯）
        for j in range(4):
            z = -2.8 - 1.2 * j
            w = 1.4 - 0.12 * j
            o.append(K.tube('rd_tu%d%d' % (s > 0, j), B, 'bn', [c + P(s * w, -1.0 - 0.1 * j, z), c + P(s * w, -2.1 - 0.1 * j, z)], [0.32, 0.14], 4))
        # 下顎枝: 頭蓋から顎の支点の脇へ（顎の付け根を受ける）
        o.append(K.tube('rd_ramus%d' % (s > 0), B, 'bn', [c + P(s * 2.0, -0.6, 0.4), jw + P(s * 1.6, 0.1, 0.4)], [0.6, 0.55], 4, phase=Q))
        # 下顎（顎の骨）: 長く前へ
        o.append(K.tube('rd_mand%d' % (s > 0), 'jaw', 'bn', [jw + P(s * 1.6, 0.0, 0.6), jw + P(s * 1.3, -0.3, -2.0), jw + P(s * 0.6, -0.1, -5.4)], [0.55, 0.5, 0.4], 4, phase=Q))
    o.append(K.blob('rd_chin', 'jaw', 'bn', jw + P(0, -0.1, -5.5), [0.9, 0.5, 0.7], 6, 3))
    for j in range(3):
        o.append(K.tube('rd_tl%d' % j, 'jaw', 'bn', [jw + P(-0.5 + 0.5 * j, 0.0, -5.6), jw + P(-0.5 + 0.5 * j, 0.8, -5.8)], [0.22, 0.1], 4))
    o.append(K.tube('rd_crack', B, 'sk', [c + P(0.5, 3.4, 0.4), c + P(1.0, 2.6, -0.6), c + P(0.6, 2.2, -1.6)], 0.14, 4))
    dels = ['skull', 'sock0', 'eye0', 'sock1', 'eye1', 'nose', 'jawb', 'tooth0', 'tooth1', 'tooth2', 'tooth3']
    return o, dels, c + P(0, 0, -2.5)


KINGS = {
    'ash': ('kam_gen', 'A', 'kam_paint', ash),
    'salt': ('ksm_gen', 'C', 'ksm_paint', salt),
    'shadow': ('kshm_gen', 'C', 'kshm_paint', shadow),
    'storm': ('kstm_gen', 'B', 'kstm_paint', storm),
    'rib': ('lrib_gen', 'A', 'lrib_paint', rib),
}


def assembled(king):
    gm, v, pm, fn = KINGS[king]
    G = importlib.import_module(gm)
    F = G.build(v)
    new, dels, c = fn()
    names = {p.name for p in new}
    F = [p for p in F if p.name not in dels and p.name not in names] + new
    return G, F, new, dels, c


def painter(king):
    gm, v, pm, fn = KINGS[king]
    KP = importlib.import_module(pm)
    if king == 'ash':
        return KP.painter_for(KP.PALETTES[1], [])
    return KP.painter_for(KP.PALETTES[getattr(KP, 'PICK', 1)])


def prev(king, out):
    G, F, new, dels, c = assembled(king)
    atlas, glow, uvs = K.bake(F, painter(king), 2.0, (1024, 1024))
    ims = [K.render(F, yaw, pit, (300, 300), 18.0, tuple(c), atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255))
           for yaw, pit in ((0, 4), (-35, 8), (90, 4))]
    s = Image.new('RGBA', (900, 300))
    for i, im in enumerate(ims):
        s.paste(im, (i * 300, 0))
    s.save(out)
    print(out, 'head parts', len(new), 'tris', sum(len(f) - 2 for p in new for f in p.F))


def bb(king, out, only=None):
    G, F, new, dels, c = assembled(king)
    if only:
        new = [p for p in new if p.name in only]
        dels = []
    sk = G.skeleton(0) if 'c' in G.skeleton.__code__.co_varnames else G.skeleton()
    marks = [K.blob('DEL_' + d, 'head', 'sk', P(0, -50, 0), [0.1, 0.1, 0.1], 4, 3) for d in dels]
    K.to_bb(new + marks, sk, out, name='head_' + king)
    print('parts', len(new), 'dels', len(dels))


if __name__ == '__main__':
    cmd, king = sys.argv[1], sys.argv[2]
    if cmd == 'prev':
        prev(king, sys.argv[3] if len(sys.argv) > 3 else 'C:/Users/nisimoto/AppData/Local/Temp/head_prev.png')
    elif cmd == 'bb':
        bb(king, sys.argv[3], sys.argv[4].split(',') if len(sys.argv) > 4 else None)
