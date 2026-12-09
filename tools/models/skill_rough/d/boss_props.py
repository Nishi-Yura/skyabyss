# -*- coding: utf-8 -*-
"""終章・月のボス 9 体の専用の技の形 13 種の下地 (試作 d、128x64 の絵)。

借りていた共通の形 (light_pillar・pearl・wind_blade・feather・tentacle) を、ボスごとの形に替える (combat/prop/AttackProps.OWNER_KINDS)。
ここは下地だけ。書き出したら Blockbench (MCP) で 1 つずつ手で直して保存し、BB_LOOK=d tools/gen/pixel/bb_import.py で取り込む。
既にある .bbmodel は手直し済みなので書き直さない (--force のときだけ)。
立つ形は +y、飛ぶ・落ちる形は前 = -z。絵の区画 A = 立つ光の板 / B = 輪・尾の板 / C = 床の印 / D = 前の顔の板。
使い方: python -I tools/models/skill_rough/d/boss_props.py [種類 ...] [--force]
"""
import math
import random
import sys
from pathlib import Path

from PIL import ImageDraw, Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import heart_props as H  # noqa: E402  (絵と箱の道具を借りる。形と色はここで決める)

HERE = H.HERE
PAL = {
    'founder': dict(dark='#2a2c4a', mid='#5a5f8a', light='#a3a8cc', seam='#f3d27a', seam2='#fff6d0', bone='#d8d8e6', bone2='#9a9ab8'),
    'lamp': dict(dark='#1e1f3a', mid='#3d3f66', light='#8c8fb8', seam='#ffcf5a', seam2='#fff3c2', bone='#c9c9d6', bone2='#6e6f90'),
    'eye': dict(dark='#6b5020', mid='#a8822e', light='#e0b858', seam='#8fd0ff', seam2='#f0faff', bone='#ecebe6', bone2='#c2bfb5'),
    'moon': dict(dark='#2c3048', mid='#46506e', light='#7f8aa8', seam='#9fe8e0', seam2='#f0fffd', bone='#c6cce0', bone2='#6c7896'),
    'plume': dict(dark='#7a5d1e', mid='#b88d32', light='#e6c467', seam='#ffe8a0', seam2='#ffffff', bone='#e8e6e0', bone2='#9e9eae'),
    'bell': dict(dark='#1f2a3a', mid='#3f6464', light='#7fa6a2', seam='#a6f0e0', seam2='#effffb', bone='#b0b6c8', bone2='#5e6a80'),
    'full': dict(dark='#0f2a2a', mid='#3c5e62', light='#88aaa8', seam='#fff0c0', seam2='#ffffff', bone='#d6d6dc', bone2='#7c8496'),
    'mirror': dict(dark='#121420', mid='#4a4c58', light='#9a9caa', seam='#d8e8ff', seam2='#ffffff', bone='#e2e4ea', bone2='#8a8c98'),
    'core': dict(dark='#141838', mid='#2c3466', light='#6c78b0', seam='#c8d4ff', seam2='#ffffff', bone='#dcdff0', bone2='#8a90b8'),
}
FAMILY = {'founder_spire': 'founder', 'founder_moon': 'founder', 'lamp_wick': 'lamp', 'lamp_drop': 'lamp',
          'pilgrim_gaze': 'eye', 'pilgrim_tear': 'eye', 'moon_sickle': 'moon', 'moon_orb': 'moon', 'plume_quill': 'plume',
          'bell_toll': 'bell', 'full_pillar': 'full', 'mirror_shard': 'mirror', 'core_moon': 'core'}
KINDS = list(FAMILY)


def ell(img, cell, c, r, col, fill=None, w=1):
    ox, oy = H.CELL[cell]
    ImageDraw.Draw(img).ellipse([ox + c[0] - r, oy + c[1] - r, ox + c[0] + r, oy + c[1] + r], outline=H.hx(col), fill=None if fill is None else H.hx(fill), width=w)


def crescent(img, cell, c, r, off, col, col2):
    """欠けた月 (円から少しずらした円を抜く)"""
    ox, oy = H.CELL[cell]
    m = Image.new('L', (32, 32), 0)
    d = ImageDraw.Draw(m)
    d.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], fill=255)
    d.ellipse([c[0] - r + off, c[1] - r - off * 0.3, c[0] + r + off, c[1] + r - off * 0.3], fill=0)
    layer = Image.new('RGBA', (32, 32), H.hx(col))
    img.paste(layer, (ox, oy), m)
    m2 = m.copy()
    ImageDraw.Draw(m2).ellipse([c[0] - r + 2, c[1] - r + 2, c[0] + r - 2, c[1] + r - 2], fill=0)
    img.paste(Image.new('RGBA', (32, 32), H.hx(col2)), (ox, oy), m2)


def rays(img, cell, c, n, r0, r1, col, col2, rnd, w=1):
    for i in range(n):
        a = 2 * math.pi * i / n + rnd.uniform(-0.1, 0.1)
        H.line(img, (c[0] + r0 * math.cos(a), c[1] + r0 * math.sin(a)), (c[0] + r1 * math.cos(a), c[1] + r1 * math.sin(a)), col if i % 2 else col2, cell, w)


def trail(img, s, s2, rnd, kind='streak'):
    """B: 後ろへ流れる尾 (上 = 前)"""
    if kind == 'streak':
        for i in range(5):
            x = 8 + i * 4
            H.line(img, (x, 2), (x + rnd.uniform(-2, 2), 30), s if i % 2 else s2, 'B', 1 + (i == 2))
    else:  # 粒の尾
        for _ in range(26):
            H.dot(img, (rnd.uniform(6, 26), rnd.uniform(2, 31)), rnd.choice([s, s2]), 'B')


def paint(kind):
    fam = PAL[FAMILY[kind]]
    rnd = random.Random(kind)
    img = Image.new('RGBA', (H.W, H.H), (0, 0, 0, 0))
    H.swatch(img, 'stone1', fam['mid'], fam['dark'], fam['light'], 'tiles', rnd)
    H.swatch(img, 'stone2', fam['bone'], fam['bone2'], '#ffffff', 'tiles', rnd)
    H.swatch(img, 'ember1', fam['seam'], fam['dark'], fam['seam2'], 'stripe', rnd)
    H.swatch(img, 'ember2', fam['light'], fam['mid'], fam['seam'], 'stripe', rnd)
    H.swatch(img, 'other1', fam['dark'], fam['dark'], fam['mid'], 'tiles', rnd)
    H.swatch(img, 'other2', fam['bone2'], fam['dark'], fam['bone'], 'tiles', rnd)
    s, s2 = fam['seam'], fam['seam2']
    if kind == 'founder_spire':
        # A: 細い光の刃の束が上へ (先が尖る)
        for i in range(5):
            x = 6 + i * 5
            H.poly(img, [(x - 2, 31), (x, 2 + (i % 2) * 6), (x + 2, 31)], s if i % 2 else s2, 'A')
        # B: 冠の縁の光 (上向きの三角の列)
        for i in range(4):
            H.poly(img, [(i * 8, 31), (i * 8 + 4, 12), (i * 8 + 8, 31)], s, 'B')
            H.poly(img, [(i * 8 + 2, 31), (i * 8 + 4, 20), (i * 8 + 6, 31)], s2, 'B')
        # C: 蓋の縁の輪と 8 方の筋
        H.ring(img, 'C', 13, s, s2, 16, 0.2)
        rays(img, 'C', (16, 16), 8, 4, 11, s, s2, rnd)
    elif kind == 'founder_moon':
        # D: 満ちた月に金の冠の輪
        ell(img, 'D', (16, 16), 13, s, s2, 2)
        ell(img, 'D', (16, 16), 9, s2, '#fffdf2')
        for _ in range(5):
            H.dot(img, (rnd.uniform(11, 21), rnd.uniform(11, 21)), fam['bone'], 'D')
        trail(img, s, s2, rnd)
        H.ring(img, 'C', 12, s, s2, 12, 0.3)
    elif kind == 'lamp_wick':
        # A: 灯の炎 (しずくの形が 2 重)
        H.poly(img, [(16, 2), (24, 18), (22, 28), (16, 31), (10, 28), (8, 18)], s, 'A')
        H.poly(img, [(16, 10), (20, 20), (18, 27), (14, 27), (12, 20)], s2, 'A')
        # B: 籠の格子から漏れる光 (縦の筋)
        for i in range(4):
            H.line(img, (4 + i * 8, 4), (4 + i * 8, 30), s, 'B', 2)
            H.line(img, (5 + i * 8, 10), (5 + i * 8, 24), s2, 'B', 1)
        # C: 灯の光の円 (点の輪)
        H.ring(img, 'C', 12, s, s2, 20, 0.5)
        ell(img, 'C', (16, 16), 5, s, s2)
    elif kind == 'lamp_drop':
        # D: 吊り灯の窓の光
        H.poly(img, [(16, 3), (26, 16), (16, 29), (6, 16)], s, 'D')
        H.poly(img, [(16, 9), (21, 16), (16, 23), (11, 16)], s2, 'D')
        trail(img, s, s2, rnd, 'dots')
        H.ring(img, 'C', 11, s, s2, 10, 0.4)
    elif kind == 'pilgrim_gaze':
        # A: 縦に開いた目 (金のまぶた、青い瞳、白い光)
        H.poly(img, [(16, 1), (25, 16), (16, 31), (7, 16)], fam['light'], 'A')
        H.poly(img, [(16, 5), (22, 16), (16, 27), (10, 16)], s, 'A')
        ell(img, 'A', (16, 16), 4, s2, '#ffffff')
        # B: まつげの光の筋
        for i in range(6):
            H.line(img, (3 + i * 5, 31), (6 + i * 5, 4), s if i % 2 else fam['light'], 'B', 1)
        # C: 瞳の輪
        ell(img, 'C', (16, 16), 13, fam['light'], None, 2)
        ell(img, 'C', (16, 16), 7, s, None, 2)
        rays(img, 'C', (16, 16), 12, 8, 12, s, s2, rnd)
    elif kind == 'pilgrim_tear':
        # D: 涙のしずく (金の縁、青い中)
        H.poly(img, [(16, 2), (23, 16), (21, 25), (16, 29), (11, 25), (9, 16)], fam['light'], 'D')
        H.poly(img, [(16, 7), (20, 17), (18, 24), (14, 24), (12, 17)], s, 'D')
        H.dot(img, (14, 18), '#ffffff', 'D')
        trail(img, s, s2, rnd)
        H.ring(img, 'C', 12, s, fam['light'], 14, 0.3)
    elif kind == 'moon_sickle':
        # D: 満ち欠けの刃の光 (三日月)
        crescent(img, 'D', (16, 16), 13, 6, s, s2)
        trail(img, s, s2, rnd)
        H.ring(img, 'C', 11, s, s2, 8, 0.4)
    elif kind == 'moon_orb':
        # D: 欠けかけの月 (影の側を暗く)
        ell(img, 'D', (16, 16), 13, fam['light'], fam['bone'])
        crescent(img, 'D', (16, 16), 13, 9, fam['mid'], fam['dark'])
        ell(img, 'D', (11, 12), 2, fam['bone2'], fam['bone2'])
        ell(img, 'D', (19, 20), 1, fam['bone2'], fam['bone2'])
        trail(img, s, s2, rnd, 'dots')
        H.ring(img, 'C', 13, s, s2, 16, 0.2)
        crescent(img, 'C', (16, 16), 6, 3, s, s2)
    elif kind == 'plume_quill':
        # D: 羽ペンの先の光
        H.poly(img, [(16, 1), (21, 14), (16, 31), (11, 14)], s, 'D')
        H.poly(img, [(16, 6), (18, 14), (16, 25), (14, 14)], s2, 'D')
        # B: 羽毛の尾 (羽枝の筋)
        H.line(img, (16, 2), (16, 31), fam['light'], 'B', 1)
        for i in range(8):
            y = 4 + i * 3.4
            H.line(img, (16, y), (5, y + 5), s if i % 2 else fam['light'], 'B', 1)
            H.line(img, (16, y), (27, y + 5), s if i % 2 else fam['light'], 'B', 1)
        H.ring(img, 'C', 12, s, fam['light'], 12, 0.3)
    elif kind == 'bell_toll':
        # A: 鐘の音の波 (上へ広がる弧)
        for i in range(4):
            r = 5 + i * 4
            ImageDraw.Draw(img).arc([16 - r, 31 - r, 16 + r, 31 + r], 200, 340, fill=H.hx(s if i % 2 else s2), width=2)
        # B: 音の粒
        for _ in range(16):
            H.dot(img, (32 + 0 + rnd.uniform(0, 31) - 32, rnd.uniform(2, 30)), rnd.choice([s, s2]), 'B')
        # C: 波紋の輪 3 重
        for r, w in ((14, 1), (10, 2), (5, 1)):
            ell(img, 'C', (16, 16), r, s if r != 10 else s2, None, w)
    elif kind == 'full_pillar':
        # A: 満月の光の柱 (上が丸い)
        H.poly(img, [(10, 31), (10, 12), (22, 12), (22, 31)], s, 'A')
        ell(img, 'A', (16, 10), 8, s, s)
        H.poly(img, [(13, 31), (13, 12), (19, 12), (19, 31)], s2, 'A')
        ell(img, 'A', (16, 10), 5, s2, s2)
        # B: 満ち欠けの並び (下から細→満)
        for i, off in enumerate((10, 6, 0)):
            if off:
                crescent(img, 'B', (16, 26 - i * 10), 4, off * 0.5, s, s2)
        ell(img, 'B', (16, 6), 4, s, s2)
        # C: 満月の印
        ell(img, 'C', (16, 16), 13, s, None, 1)
        ell(img, 'C', (16, 16), 8, s2, s)
    elif kind == 'mirror_shard':
        # D: 鏡の反射 (斜めの白い筋)
        H.poly(img, [(16, 2), (29, 10), (29, 22), (16, 30), (3, 22), (3, 10)], fam['light'], 'D')
        H.poly(img, [(16, 6), (25, 12), (25, 20), (16, 26), (7, 20), (7, 12)], fam['dark'], 'D')
        H.line(img, (9, 22), (21, 8), s2, 'D', 2)
        H.line(img, (14, 24), (23, 13), s, 'D', 1)
        trail(img, s, s2, rnd)
        # C: 割れた鏡の放射のひび
        rays(img, 'C', (16, 16), 9, 2, 14, s, fam['light'], rnd)
    elif kind == 'core_moon':
        # D: 満月 (青白く、海の影)
        ell(img, 'D', (16, 16), 14, s, fam['bone'])
        for c, r in (((11, 11), 3), ((20, 18), 4), ((13, 21), 2)):
            ell(img, 'D', c, r, fam['bone2'], fam['light'])
        trail(img, s, s2, rnd, 'dots')
        H.ring(img, 'C', 14, s, s2, 18, 0.25)
        H.ring(img, 'C', 9, s2, s, 10, 0.4)
    return img


def build(kind):
    m = H.Model('prop_' + kind)
    rnd = random.Random(kind + 'shape')
    if kind == 'founder_spire':
        # 床から冠のように突き上がる銀の刃 7 本 (外へ反る)。真ん中に高い 1 本、根に蓋の縁の板の輪
        m.seg('blade', [0, 0, 0], [0, 32, 0], 2.2, 'stone2')
        m.seg('blade', [0, 26, 0], [0, 36, 0], 1.2, 'ember1')
        for i in range(6):
            a = math.radians(60 * i)
            h = 18 + (i % 2) * 6
            p = [4 * math.cos(a), 0, 4 * math.sin(a)]
            q = [7 * math.cos(a), h, 7 * math.sin(a)]
            m.seg('blade', p, q, 1.8, 'stone2' if i % 2 else 'stone1')
            m.seg('blade', q, [8 * math.cos(a), h + 4, 8 * math.sin(a)], 0.9, 'ember1')
        for i in range(8):
            a = math.radians(45 * i)
            m.solid('rim', [9 * math.cos(a), 0.7, 9 * math.sin(a)], [4, 1.4, 1.6], [0, -math.degrees(a) + 90, 0], 'other1')
        H.cross_figs(m, 20, 38)
        H.ring_boards(m, 10, 0.5, 9)
        H.seal(m, 16)
    elif kind == 'founder_moon':
        # 金の冠の輪を着けた大きな月の珠 (前 = -z)
        m.solid('moon', [0, 0, 0], [7, 7, 7], [0, 45, 0], 'stone2')
        m.solid('moon', [0, 0, 0], [7, 7, 7], [45, 0, 0], 'stone2')
        m.solid('moon', [0, 0, 0], [7, 7, 7], [0, 0, 45], 'stone2')
        for i in range(8):
            a = math.radians(45 * i)
            m.solid('crown', [6.2 * math.cos(a), 6.2 * math.sin(a), 0], [1.6, 3.2, 1.2], [0, 0, math.degrees(a) - 90], 'ember1')
        H.Model.board(m, 'trail', [-7, 0, 4], [7, 0, 26], 'B')
        H.Model.board(m, 'trail2', [0, -7, 4], [0, 7, 26], 'B')
        m.board('face', [-10, -10, -4.5], [10, 10, -4.5], 'D')
    elif kind == 'lamp_wick':
        # 床から伸びる灯の柱: 細い鉄の柱、上に四角い籠、籠の中に炎の板
        m.seg('post', [0, 0, 0], [0, 18, 0], 1.6, 'other1')
        for x in (-3, 3):
            for z in (-3, 3):
                m.seg('cage', [x, 18, z], [x * 0.8, 28, z * 0.8], 0.8, 'stone1')
        m.solid('cage', [0, 18, 0], [7.4, 1.2, 7.4], [0, 0, 0], 'stone1')
        m.solid('cage', [0, 28.4, 0], [6.2, 1.2, 6.2], [0, 0, 0], 'stone1')
        m.solid('cap', [0, 30.2, 0], [3.4, 2.4, 3.4], [0, 45, 0], 'other1')
        m.solid('foot', [0, 0.8, 0], [5, 1.6, 5], [0, 45, 0], 'other1')
        H.cross_figs(m, 8, 10, 'A', 2, 19)
        H.ring_boards(m, 4.2, 18.6, 9, 'B', 4)
        H.seal(m, 14)
    elif kind == 'lamp_drop':
        # 落ちてくる吊り灯 (前 = -z): 菱の籠と上の鉤、中に光る窓
        m.solid('cage', [0, 0, 0], [6, 6, 6], [45, 0, 45], 'stone1')
        m.solid('core', [0, 0, 0], [3.6, 3.6, 3.6], [45, 0, 45], 'ember1')
        m.seg('hook', [0, 4, 0], [0, 8, 0], 1, 'other1')
        m.seg('hook', [0, 8, 0], [2, 9.5, 0], 1, 'other1')
        m.board('trail', [-6, 0, 3], [6, 0, 24], 'B')
        m.board('trail2', [0, -6, 3], [0, 6, 24], 'B')
        m.board('face', [-8, -8, -4.5], [8, 8, -4.5], 'D')
    elif kind == 'pilgrim_gaze':
        # 床から立つ縦の目の石碑: 金のまぶた 2 枚が左右から瞳を挟む
        for sx in (-1, 1):
            pts = [[sx * 2.5, 0, 0], [sx * 5.5, 8, 0], [sx * 6.5, 16, 0], [sx * 5.5, 24, 0], [sx * 2, 31, 0]]
            for p, q in zip(pts, pts[1:]):
                m.seg('lid', p, q, 2.4, 'stone1')
        m.solid('iris', [0, 16, 0], [5, 7, 1.6], [0, 0, 0], 'ember1')
        m.solid('iris', [0, 16, 0], [2.4, 3.4, 2.2], [0, 0, 0], 'stone2')
        m.solid('base', [0, 0.8, 0], [9, 1.6, 4], [0, 0, 0], 'other2')
        H.cross_figs(m, 18, 32, 'A', 2)
        H.ring_boards(m, 9, 0.5, 6)
        H.seal(m, 15)
    elif kind == 'pilgrim_tear':
        # 落ちてくる金の縁の涙 (前 = -z。先が前)
        m.solid('tear', [0, 0, 0.5], [5, 5, 5], [0, 45, 0], 'ember1')
        m.solid('tear', [0, 0, 0.5], [5, 5, 5], [45, 0, 0], 'ember1')
        m.seg('tip', [0, 0, -1.5], [0, 0, -7], 2.2, 'stone1')
        m.solid('rim', [0, 0, 2.6], [6.4, 6.4, 1], [0, 0, 45], 'stone1')
        m.board('trail', [-6, 0, 3], [6, 0, 24], 'B')
        m.board('trail2', [0, -6, 3], [0, 6, 24], 'B')
        m.board('face', [-7, -7, -4], [7, 7, -4], 'D')
    elif kind == 'moon_sickle':
        # 飛ぶ三日月の刃 (前 = -z): 寝た弧を 5 本の箱でつなぐ
        pts = []
        for k in range(6):
            t = math.radians(-70 + 140 * k / 5)
            pts.append([9 * math.sin(t), 0, -9 * math.cos(t) + 6])
        for k, (p, q) in enumerate(zip(pts, pts[1:])):
            m.seg('blade', p, q, 2.6 - abs(k - 2) * 0.5, 'stone2')
            m.seg('edge', [p[0], p[1], p[2] - 0.9], [q[0], q[1], q[2] - 0.9], 0.8, 'ember1')
        m.solid('grip', [0, 0, 3.6], [3, 2, 2], [0, 0, 0], 'other1')
        m.board('trail', [-9, 0, 2], [9, 0, 20], 'B')
        m.board('face', [-9, 0.1, -9], [9, 0.1, 9], 'D')
    elif kind == 'moon_orb':
        # 落ちてくる欠けかけの月: 丸い珠に影の側の殻、穴の石
        m.solid('moon', [0, 0, 0], [8, 8, 8], [0, 45, 0], 'stone2')
        m.solid('moon', [0, 0, 0], [8, 8, 8], [45, 0, 0], 'stone2')
        m.solid('shade', [2.4, 0, 0], [5, 9, 9], [0, 0, 0], 'other1')
        for i in range(3):
            a = math.radians(120 * i + 20)
            m.solid('crater', [-4.2, 3 * math.cos(a), 3 * math.sin(a)], [1.4, 2, 2], [45, 0, 0], 'stone1')
        m.board('trail', [-7, 0, 4], [7, 0, 24], 'B')
        m.board('trail2', [0, -7, 4], [0, 7, 24], 'B')
        m.board('face', [-10, -10, -5], [10, 10, -5], 'D')
    elif kind == 'plume_quill':
        # 金の羽ペンの槍 (前 = -z): 羽軸、両側に羽毛の板の段、先に金の筆先
        m.seg('shaft', [0, 0, -12], [0, 0, 14], 1.2, 'stone2')
        m.seg('nib', [0, 0, -12], [0, 0, -17], 2.4, 'ember1')
        for k in range(5):
            z = -6 + k * 4
            w = 3 + k * 0.8
            for sx in (-1, 1):
                m.solid('vane', [sx * (w / 2 + 0.4), 0, z], [w, 0.5, 4.4], [0, sx * -18, 0], 'stone1' if k % 2 else 'ember2')
        m.board('trail', [0, -6, 4], [0, 6, 26], 'B')
        m.board('face', [-6, -6, -14], [6, 6, -14], 'D')
    elif kind == 'bell_toll':
        # 床から迫り上がる伏せた小さな鐘: 肩・腰・口の縁の 3 段、上に吊りの輪
        m.solid('bell', [0, 10, 0], [5, 4, 5], [0, 45, 0], 'stone1')
        m.solid('bell', [0, 6.5, 0], [7, 4, 7], [0, 45, 0], 'stone1')
        m.solid('bell', [0, 3, 0], [9, 4, 9], [0, 45, 0], 'stone1')
        m.solid('lip', [0, 1, 0], [10.4, 1.2, 10.4], [0, 45, 0], 'ember1')
        m.solid('crown', [0, 13.2, 0], [3, 2.4, 1], [0, 0, 0], 'other1')
        H.cross_figs(m, 22, 24, 'A', 3, 4)
        H.ring_boards(m, 8, 0.5, 5)
        H.seal(m, 16)
    elif kind == 'full_pillar':
        # 満月の柱: 重ねた輪 4 段の柱、上に立つ満月の円盤
        for k in range(4):
            r = 5 - k * 0.6
            m.solid('ring', [0, 2 + k * 5, 0], [r * 2, 2, r * 2], [0, 45 * (k % 2), 0], 'stone1')
            m.solid('ring', [0, 4.5 + k * 5, 0], [r * 1.2, 3, r * 1.2], [0, 22.5, 0], 'other1')
        m.solid('disc', [0, 27, 0], [9, 9, 1.4], [0, 0, 0], 'stone2')
        m.solid('disc', [0, 27, 0], [9, 9, 1.4], [0, 0, 45], 'stone2')
        m.solid('disc', [0, 27, 0], [5, 5, 2], [0, 0, 22.5], 'ember1')
        H.cross_figs(m, 18, 36, 'A', 2)
        H.ring_boards(m, 7, 0.5, 8)
        H.seal(m, 15)
    elif kind == 'mirror_shard':
        # 回り飛ぶ鏡の欠片 (前 = -z): 六角の薄い板に銀の枠、裏に黒い背板
        for i in range(6):
            a = math.radians(60 * i)
            m.solid('frame', [5.4 * math.cos(a), 5.4 * math.sin(a), 0], [1.2, 6.4, 1.4], [0, 0, math.degrees(a)], 'stone2')
        m.solid('pane', [0, 0, 0], [8, 8, 0.6], [0, 0, 0], 'ember2')
        m.solid('pane', [0, 0, 0], [8, 8, 0.6], [0, 0, 45], 'ember2')
        m.solid('back', [0, 0, 0.8], [6, 6, 0.8], [0, 0, 22.5], 'other1')
        m.board('trail', [-6, 0, 2], [6, 0, 22], 'B')
        m.board('face', [-8, -8, -1], [8, 8, -1], 'D')
    elif kind == 'core_moon':
        # 落ちてくる大きな満月: 丸い珠に 2 本の斜めの輪 (月の核の軌道)
        m.solid('moon', [0, 0, 0], [10, 10, 10], [0, 45, 0], 'stone2')
        m.solid('moon', [0, 0, 0], [10, 10, 10], [45, 0, 0], 'stone2')
        m.solid('moon', [0, 0, 0], [10, 10, 10], [0, 0, 45], 'stone2')
        for t in (25, -35):
            for i in range(8):
                a = math.radians(45 * i)
                c = [8.6 * math.cos(a), 0, 8.6 * math.sin(a)]
                cy = c[2] * math.sin(math.radians(t))
                cz = c[2] * math.cos(math.radians(t))
                m.solid('orbit', [c[0], cy, cz], [3.6, 0.8, 1.2], [t, -math.degrees(a) + 90, 0], 'ember1')
        m.board('trail', [-8, 0, 5], [8, 0, 28], 'B')
        m.board('trail2', [0, -8, 5], [0, 8, 28], 'B')
        m.board('face', [-12, -12, -6], [12, 12, -6], 'D')
    return m


if __name__ == '__main__':
    force = '--force' in sys.argv
    for k in [a for a in sys.argv[1:] if a != '--force'] or KINDS:
        if (HERE / ('prop_' + k + '.bbmodel')).exists() and not force:
            print(k, 'exists (Blockbench edits kept; --force to overwrite)')
            continue
        m = build(k)
        p = m.save(paint(k))
        print(k, len(m.elements), 'elements ->', p.name)
