# -*- coding: utf-8 -*-
"""ダンジョンの主の専用の技の形の下地 (試作 d、128x64 の絵)。1 組目 = 5 体 10 種。

借りていた共通の形 (lava_pillar・fireball・bone_spike・bone_shard・rock・crystal_spike) を、主ごとの形に替える
(combat/prop/AttackProps.BOSS_KINDS。戦いのログ tools/shots/dungeon_fight_props_1209.txt で出る形を確かめた組だけ)。
ここは下地だけ。書き出したら Blockbench (MCP) で 1 つずつ手で直して保存し、BB_LOOK=d tools/gen/pixel/bb_import.py で取り込む。
既にある .bbmodel は手直し済みなので書き直さない (--force のときだけ)。
立つ形は +y、飛ぶ・落ちる形は前 = -z。絵の区画 A = 立つ光の板 / B = 輪・尾の板 / C = 床の印 / D = 前の顔の板。
使い方: python -I tools/models/skill_rough/d/dungeon_props.py [種類 ...] [--force]
"""
import math
import random
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import heart_props as H  # noqa: E402
import boss_props as BP  # noqa: E402  (ell・rays・trail を借りる)

HERE = H.HERE
PAL = {
    'forge': dict(dark='#2a1a14', mid='#5a3a2a', light='#8a6a52', seam='#ff8a2a', seam2='#ffe0a0', bone='#4a4a52', bone2='#24242a'),
    'ox': dict(dark='#3a2218', mid='#7a4a2e', light='#b07c52', seam='#ff5a2a', seam2='#ffd27a', bone='#d8cdb8', bone2='#8e8270'),
    'pit': dict(dark='#3a3226', mid='#6e6250', light='#a8987a', seam='#ffd27a', seam2='#fff4d0', bone='#e6dcc4', bone2='#a89c80'),
    'centi': dict(dark='#2a2420', mid='#5c4e44', light='#9a8878', seam='#c8f07a', seam2='#f2ffd0', bone='#ddd2bc', bone2='#8c8070'),
    'geode': dict(dark='#2a2236', mid='#4e4060', light='#8a7aa0', seam='#d08aff', seam2='#f6e0ff', bone='#7a7470', bone2='#4a4642'),
    # 2 組目 (12/09)
    'shell': dict(dark='#1a2a3a', mid='#2e5a6e', light='#7ab8c8', seam='#5ae0e0', seam2='#d8ffff', bone='#e8e0d0', bone2='#9a9080'),
    'lizard': dict(dark='#1e2e30', mid='#3a6a70', light='#8ad8d0', seam='#60ffe8', seam2='#e0fff8', bone='#b8c8c8', bone2='#607070'),
    'temple': dict(dark='#3a2430', mid='#8a4a5a', light='#e09090', seam='#ff6a8a', seam2='#ffd0d8', bone='#f0e0d8', bone2='#a08078'),
    'ice': dict(dark='#1a2a40', mid='#3a5a88', light='#a8d8f8', seam='#7ae0ff', seam2='#f0ffff', bone='#dff4ff', bone2='#7898b8'),
    'wyrm': dict(dark='#3a1408', mid='#8a2a10', light='#e86a2a', seam='#ffb020', seam2='#fff0a0', bone='#c09060', bone2='#6a4028'),
    'jelly': dict(dark='#2a1640', mid='#6a3aa0', light='#c8a0f0', seam='#ff9ae0', seam2='#ffe0f8', bone='#e8e0f8', bone2='#8a7aa8'),
    'owl': dict(dark='#1a2030', mid='#3a4a78', light='#9ab0e8', seam='#ffe04a', seam2='#fffbd0', bone='#d8d8e8', bone2='#808098'),
    'toad': dict(dark='#2a3a14', mid='#5a7a24', light='#a8c848', seam='#ff7a1a', seam2='#ffe0a0', bone='#e0e0a0', bone2='#808050'),
    'hermit': dict(dark='#3a2a1e', mid='#7a5a40', light='#c8a078', seam='#ffb8e0', seam2='#fff0f8', bone='#f4ead8', bone2='#a89878'),
}
# 種類 → (家, 立つ形か)
KIND = {
    'octo_column': ('shell', True), 'octo_ink': ('shell', False),
    'lizard_crystal': ('lizard', True),
    'temple_coral': ('temple', True),
    'ice_lord_spike': ('ice', True), 'ice_lord_icicle': ('ice', False),
    'wyrm_pillar': ('wyrm', True), 'wyrm_fire': ('wyrm', False),
    'jelly_orb': ('jelly', False),
    'owl_talon': ('owl', True), 'owl_feather': ('owl', False),
    'toad_bubble': ('toad', True),
    'hermit_shell': ('hermit', True), 'hermit_orb': ('hermit', False),
    'forge_vent': ('forge', True), 'forge_slag': ('forge', False),
    'ox_horn': ('ox', True), 'ox_anvil': ('ox', False),
    'pit_pick': ('pit', True), 'pit_vertebra': ('pit', False),
    'centi_leg': ('centi', True), 'centi_plate': ('centi', False),
    'geode_cluster': ('geode', True), 'geode_chunk': ('geode', False),
}
KINDS = list(KIND)


def paint(kind):
    famname, rise = KIND[kind]
    fam = PAL[famname]
    rnd = random.Random(kind)
    img = Image.new('RGBA', (H.W, H.H), (0, 0, 0, 0))
    H.swatch(img, 'stone1', fam['mid'], fam['dark'], fam['light'], 'tiles', rnd)
    H.swatch(img, 'stone2', fam['bone'], fam['bone2'], '#ffffff' if famname in ('ox', 'pit', 'centi') else fam['light'], 'tiles', rnd)
    H.swatch(img, 'ember1', fam['seam'], fam['dark'], fam['seam2'], 'stripe', rnd)
    H.swatch(img, 'ember2', fam['light'], fam['mid'], fam['seam'], 'stripe', rnd)
    H.swatch(img, 'other1', fam['dark'], fam['dark'], fam['mid'], 'tiles', rnd)
    H.swatch(img, 'other2', fam['bone2'], fam['dark'], fam['bone'], 'tiles', rnd)
    s, s2 = fam['seam'], fam['seam2']
    # C: 床の印 (家ごとに形を替える)
    if famname == 'forge':
        H.ring(img, 'C', 13, s, s2, 4, 0.15)  # 炉の口の四つの切れ目
        for i in range(4):
            H.line(img, (16, 16), (16 + 12 * math.cos(i * math.pi / 2 + 0.78), 16 + 12 * math.sin(i * math.pi / 2 + 0.78)), s, 'C', 2)
    elif famname == 'ox':
        H.ring(img, 'C', 12, s, s2, 16, 0.3)
        BP.rays(img, 'C', (16, 16), 2, 4, 13, s2, s, rnd, 2)  # 角の二本の筋
    elif famname == 'pit':
        for i in range(3):  # 坑の割れ目
            a = rnd.uniform(0, 6.28)
            H.line(img, (16, 16), (16 + 13 * math.cos(a), 16 + 13 * math.sin(a)), s, 'C', 1)
        H.ring(img, 'C', 6, s, s2, 8, 0.3)
    elif famname == 'centi':
        H.ring(img, 'C', 13, s, s2, 18, 0.5)  # 足の跡の点の輪
        H.ring(img, 'C', 8, s2, s, 10, 0.5)
    else:
        BP.rays(img, 'C', (16, 16), 6, 3, 13, s, s2, rnd, 1)  # 晶の六方
        H.ring(img, 'C', 13, s, s2, 6, 0.2)
    if rise:
        # A: 立つ光 (家ごとに炎・火の粉・塵・晶)
        if famname in ('forge', 'ox', 'wyrm'):
            H.poly(img, [(16, 2), (25, 20), (22, 31), (10, 31), (7, 20)], s, 'A')
            H.poly(img, [(16, 11), (20, 22), (18, 31), (14, 31), (12, 22)], s2, 'A')
        elif famname == 'geode':
            for i in range(4):
                x = 6 + i * 7
                H.poly(img, [(x - 3, 31), (x, 4 + (i % 2) * 8), (x + 3, 31)], s if i % 2 else s2, 'A')
        else:
            for _ in range(30):
                H.dot(img, (rnd.uniform(4, 28), rnd.uniform(4, 31)), rnd.choice([s, s2, fam['bone']]), 'A')
        # B: 根元の輪の光 (下が濃い)
        for y in range(16, 32, 3):
            H.line(img, (0, y), (31, y), s if y > 24 else s2, 'B', 1)
    else:
        BP.trail(img, s, s2, rnd, 'streak' if famname in ('forge', 'ox', 'wyrm') else 'dots')
        BP.ell(img, 'D', (16, 16), 11, s, None, 2)
        BP.ell(img, 'D', (16, 16), 6, s2, None, 1)
    return img


def ring_of(m, n, r, fn):
    for i in range(n):
        fn(i, math.radians(360 / n * i), r)


def build(kind):
    m = H.Model('prop_' + kind)
    if kind == 'forge_vent':
        # 床を割って立つ炉の煙突: 煉瓦の四つの壁・鉄の帯 2 本・口から熔けた芯
        for i in range(4):
            a = math.radians(90 * i)
            m.solid('wall', [4 * math.cos(a), 10, 4 * math.sin(a)], [8.8, 20, 1.6], [0, -math.degrees(a) + 90, 0], 'stone1')
        for y in (6, 15):
            m.solid('band', [0, y, 0], [10.4, 1.6, 10.4], [0, 0, 0], 'stone2')
        m.solid('core', [0, 13, 0], [6.4, 24, 6.4], [0, 0, 0], 'ember1')
        m.solid('lip', [0, 20.6, 0], [10.8, 1.4, 10.8], [0, 45, 0], 'other1')
        H.cross_figs(m, 12, 14, 'A', 3, 20)
        H.ring_boards(m, 7, 0.4, 8)
        H.seal(m, 14)
    elif kind == 'forge_slag':
        # 投げる坩堝: 鉄の鉢 (斜めの板 4 枚と底)・縁からあふれる熔けた塊 (前 = -z)
        for i in range(4):
            a = math.radians(90 * i)
            m.solid('pot', [3.6 * math.cos(a), 0, 3.6 * math.sin(a)], [7, 6, 1.4], [0, -math.degrees(a) + 90, 0], 'stone2')
        m.solid('pot', [0, -3, 0], [6, 1.4, 6], [0, 0, 0], 'stone2')
        m.solid('melt', [0, 1.6, 0], [6.6, 4, 6.6], [0, 45, 0], 'ember1')
        m.solid('melt', [0, 3.6, -1], [3.6, 3, 3.6], [20, 30, 0], 'ember1')
        m.seg('drip', [3, 2, -3], [4.4, -4, -4.4], 1.4, 'ember1')
        m.board('trail', [-5, 0, 3], [5, 0, 20], 'B')
        m.board('face', [-7, -7, -4.4], [7, 7, -4.4], 'D')
    elif kind == 'ox_horn':
        # 熔けた溜まりから突き上がる牛の角 2 本 (外へ反って上へ巻く)・間に額の骨の板
        for sx in (-1, 1):
            pts = [[sx * 3, 0, 0], [sx * 8, 7, 0], [sx * 10, 15, -1], [sx * 8, 22, -2], [sx * 5, 26, -2]]
            ws = [3.4, 2.8, 2.2, 1.5]
            for i in range(4):
                m.seg('horn', pts[i], pts[i + 1], ws[i], 'stone2' if i < 3 else 'ember1')
        m.solid('brow', [0, 3, 0], [6, 5, 2.4], [-10, 0, 0], 'stone1')
        ring_of(m, 6, 6, lambda i, a, r: m.solid('pool', [r * math.cos(a), 0.5, r * math.sin(a)], [4.6, 1, 2.4], [0, -math.degrees(a) + 90, 0], 'ember1'))
        H.cross_figs(m, 10, 10, 'A', 2, 0)
        H.seal(m, 14)
    elif kind == 'ox_anvil':
        # 投げる赤熱の金床: 台・くびれ・天板・角 (前 = -z に角)
        m.solid('base', [0, -3, 0], [6, 2, 8], [0, 0, 0], 'stone1')
        m.solid('waist', [0, -0.8, 0], [3, 2.6, 4.4], [0, 0, 0], 'stone1')
        m.solid('top', [0, 1.4, 0], [5, 2, 9], [0, 0, 0], 'ember1')
        m.seg('beak', [0, 1.4, -4.4], [0, 1.8, -8.6], 2.2, 'ember1')
        m.solid('heel', [0, 1.6, 4.8], [4.2, 1.6, 1.6], [0, 0, 0], 'stone1')
        m.board('trail', [-4, 0, 5], [4, 0, 22], 'B')
    elif kind == 'pit_pick':
        # 床に刺さった骨の鶴嘴 3 本 (斜めに。柄は黒い木、頭は骨)
        for i in range(3):
            a = math.radians(120 * i + 20)
            base = [3.5 * math.cos(a), 0, 3.5 * math.sin(a)]
            top = [6.5 * math.cos(a), 16 + i * 2, 6.5 * math.sin(a)]
            m.seg('haft', base, top, 1.4, 'other1')
            d = [-math.sin(a), 0, math.cos(a)]
            m.seg('head', [top[0] - d[0] * 5, top[1] - 2, top[2] - d[2] * 5], [top[0] + d[0] * 5, top[1] + 1, top[2] + d[2] * 5], 2.2, 'stone2')
            m.solid('lamp', [top[0], top[1] + 0.2, top[2]], [2, 2, 2], [45, 0, 45], 'ember1')
        ring_of(m, 6, 5, lambda i, a, r: m.solid('rubble', [r * math.cos(a), 0.6, r * math.sin(a)], [2.6, 1.2, 2.2], [0, math.degrees(a) * 2, 0], 'stone1'))
        H.cross_figs(m, 12, 12, 'A', 2, 0)
        H.seal(m, 14)
    elif kind == 'pit_vertebra':
        # 投げる鯨の背骨の節: 丸い椎体・左右の横突起・上の棘・灯の穴 (前 = -z)
        m.solid('body', [0, 0, 0], [6, 6, 4], [0, 0, 45], 'stone2')
        m.solid('body', [0, 0, 0], [6, 6, 4], [0, 0, 0], 'stone2')
        for sx in (-1, 1):
            m.seg('wing', [sx * 3, 0.5, 0], [sx * 8, 2.5, 0.5], 2, 'stone2')
        m.seg('spine', [0, 3, 0], [0, 9, 1.5], 1.8, 'other2')
        m.solid('hole', [0, 0, -2.1], [2.4, 2.4, 0.6], [0, 0, 45], 'ember1')
        m.board('trail', [-5, 0, 3], [5, 0, 20], 'B')
    elif kind == 'centi_leg':
        # 床から輪に突き出す大百足の脚 6 本 (3 節、先は内へ鉤)
        for i in range(6):
            a = math.radians(60 * i)
            c, s_ = math.cos(a), math.sin(a)
            p0 = [5 * c, 0, 5 * s_]
            p1 = [8 * c, 9, 8 * s_]
            p2 = [7 * c, 17, 7 * s_]
            p3 = [3.5 * c, 21, 3.5 * s_]
            m.seg('leg', p0, p1, 2.4, 'stone1')
            m.seg('leg', p1, p2, 1.8, 'stone2')
            m.seg('leg', p2, p3, 1.1, 'ember2')
        m.solid('hole', [0, 0.3, 0], [7, 0.6, 7], [0, 45, 0], 'other1')
        H.ring_boards(m, 6, 0.4, 6)
        H.seal(m, 14)
    elif kind == 'centi_plate':
        # 投げる背の殻: 弧に並ぶ節の板 5 枚 (前 = -z)、腹に短い脚 2 対
        for i in range(5):
            t = (i - 2) * 0.32
            m.solid('plate', [0, 3.2 * math.cos(t) - 3.2, 9 * math.sin(t) * 0.7], [8 - abs(i - 2), 1.4, 3.2], [-math.degrees(t), 0, 0], 'stone1' if i % 2 else 'stone2')
        for z in (-2, 2):
            for sx in (-1, 1):
                m.seg('foot', [sx * 2.5, -1.5, z], [sx * 4.5, -4, z], 0.9, 'ember2')
        m.board('trail', [-4, -1, 4], [4, -1, 20], 'B')
    elif kind == 'geode_cluster':
        # 床に割れて開いた晶洞: 岩の鉢の板 5 枚と、中から突き上がる紫の晶 5 本
        for i in range(5):
            a = math.radians(72 * i)
            m.solid('shell', [5.5 * math.cos(a), 2.5, 5.5 * math.sin(a)], [6, 5, 2], [-20, -math.degrees(a) + 90, 0], 'stone2')
        hs = [20, 13, 15, 11, 9]
        for i in range(5):
            a = math.radians(72 * i + 36)
            r = 0 if i == 0 else 2.5
            m.seg('xtal', [r * math.cos(a), 0, r * math.sin(a)], [(r + 2) * math.cos(a) if i else 0, hs[i], (r + 2) * math.sin(a) if i else 0], 2.6 if i == 0 else 1.8, 'ember1' if i % 2 == 0 else 'ember2')
        H.cross_figs(m, 12, 16, 'A', 3, 2)
        H.seal(m, 14)
    elif kind == 'geode_chunk':
        # 投げる晶洞の塊: 岩の珠の前が割れて紫の晶がのぞく (前 = -z)
        for rot in ([0, 45, 0], [45, 0, 0], [0, 0, 45]):
            m.solid('rock', [0, 0, 0.6], [6, 6, 6], rot, 'stone2')
        for d in ([0, 0, -1], [0.6, 0.5, -1], [-0.6, 0.4, -1], [0.2, -0.6, -1]):
            n = math.sqrt(sum(v * v for v in d))
            m.seg('xtal', [0, 0, -2], [d[0] / n * 7, d[1] / n * 7, d[2] / n * 7], 1.6, 'ember1')
        m.board('trail', [-4, 0, 4], [4, 0, 20], 'B')
    elif kind == 'octo_column':
        # 床を割って立つ蛸の腕 (2 組目 12/09 作り直し): 太い根から細る腕が上で内へ巻く・内側に光る吸盤の列・脇に短い腕・割れた床の板
        pts = [[0, 0, 0], [2, 5, 1], [3, 10, -1], [1.5, 15, -3], [-1.5, 19, -3.5], [-4, 22, -1.5], [-4.5, 24, 1.5], [-2.5, 24.5, 3.5]]
        ws = [6, 5.4, 4.8, 4.2, 3.4, 2.6, 1.8]
        for i in range(7):
            m.seg('arm', pts[i], pts[i + 1], ws[i], 'stone1')
        for i in range(1, 7):
            a, b = pts[i - 1], pts[i]
            c = [(a[0] + b[0]) / 2 + 0.25 * ws[i - 1], (a[1] + b[1]) / 2, (a[2] + b[2]) / 2 + 0.35 * ws[i - 1]]
            m.solid('sucker', c, [1.8, 1.8, 1.8], [0, 45, 0], 'ember1')
        small = [[5, 0, 3], [6.5, 4, 4], [7.5, 8, 2.5], [6.5, 11, 0.5], [5, 12, -0.5]]
        for i, w in enumerate([3.4, 2.8, 2.2, 1.4]):
            m.seg('arm2', small[i], small[i + 1], w, 'stone1')
        ring_of(m, 6, 6.5, lambda i, a, r: m.solid('slab', [r * math.cos(a), 0.6, r * math.sin(a)], [4.2, 1.4, 3], [15 + (i % 2) * 10, -math.degrees(a) + 90, 0], 'other1'))
        H.cross_figs(m, 12, 14, 'A', 3, 0)
        H.ring_boards(m, 6, 0.4, 6)
        H.seal(m, 14)
    elif kind == 'octo_ink':
        # 投げる墨の塊: ふくらみ 3 つの核・前の上に濡れた照り・後ろへ引く墨の糸 4 本 (前 = -z)
        m.solid('ink', [0, 0, 0], [7, 7, 7], [0, 45, 0], 'other1')
        for c in ([2.4, 1.6, 1], [-2.2, -1.4, 1.6], [0.4, 2.4, 2.4]):
            m.solid('ink', c, [5, 5, 5], [20, 30, 0], 'other1')
        m.solid('gloss', [-1.2, 2.6, -3.4], [2.4, 1.4, 1], [0, 0, 0], 'ember2')
        m.solid('gloss', [1.6, 1.2, -3.6], [1.2, 1.2, 1], [0, 0, 0], 'ember1')
        for sx, sy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
            p0, p1, p2 = [sx * 2, sy * 2, 3], [sx * 3.2, sy * 3, 9], [sx * 2.2, sy * 4.2, 14]
            m.seg('drip', p0, p1, 1.8, 'other1')
            m.seg('drip', p1, p2, 1.1, 'ember1')
        m.board('trail', [-5, 0, 3], [5, 0, 20], 'B')
        m.board('face', [-7, -7, -4.4], [7, 7, -4.4], 'D')
    elif kind == 'lizard_crystal':
        # 床から突き上がる背晶の群れ: 中の太い晶・外へ傾く 5 本 (光る晶と骨色の晶を交互)・鱗の板の輪
        m.seg('shard', [0, 0, 0], [0.8, 22, 0.4], 4.6, 'stone2')
        m.seg('shard', [0.8, 22, 0.4], [1, 26, 0.5], 2.2, 'ember1')
        hs = [15, 11, 17, 9, 13]
        for i in range(5):
            a = math.radians(72 * i + 18)
            b = [2.2 * math.cos(a), 0, 2.2 * math.sin(a)]
            t = [6 * math.cos(a), hs[i], 6 * math.sin(a)]
            m.seg('shard', b, t, 3.2 if i % 2 == 0 else 2.6, 'ember1' if i % 2 else 'stone2')
            m.seg('shard', t, [6.6 * math.cos(a), hs[i] + 3, 6.6 * math.sin(a)], 1.2, 'ember1')
        ring_of(m, 8, 5.5, lambda i, a, r: m.solid('scale', [r * math.cos(a), 0.8, r * math.sin(a)], [3.6, 1.4, 2.6], [20, -math.degrees(a) + 90, 0], 'stone1'))
        H.cross_figs(m, 12, 12, 'A', 2, 0)
        H.seal(m, 14)
    elif kind == 'temple_coral':
        # 床を割って伸びる珊瑚の木: 太い幹が三つに分かれ、さらに枝分かれして先に光る芽・根元に崩れた祭壇の石
        m.seg('trunk', [0, 0, 0], [0.5, 10, 0], 4.2, 'stone2')
        forks = [([-4.5, 16, 1], [[-8, 22, 2], [-3, 24, 3]]), ([4.5, 15, -1], [[8, 21, -2], [5, 24, 1]]), ([0, 18, 3.5], [[1, 25, 6], [-2, 23, 7]])]
        for mid, tips in forks:
            m.seg('branch', [0.5, 10, 0], mid, 3, 'stone2')
            for t in tips:
                m.seg('twig', mid, t, 1.8, 'stone2')
                m.solid('bud', t, [2.2, 2.2, 2.2], [45, 0, 45], 'ember1')
        m.solid('bud', [0, 18.6, 3.5], [1.6, 1.6, 1.6], [45, 45, 0], 'ember2')
        for i, (x, z, r) in enumerate([(-6, 3, 15), (5.5, 4, -20), (1, -6.5, 10)]):
            m.solid('altar', [x, 1.4, z], [3.6, 2.8 + i, 3.6], [r, 30 * i, 0], 'stone1')
        H.ring_boards(m, 6, 0.4, 6)
        H.seal(m, 14)
    elif kind == 'ice_lord_spike':
        # 床から突き上がる氷の群れ: 中の太い錐・外へ傾く 4 本・足元に小さな氷の欠片 6・凍った床の板
        m.seg('spike', [0, 0, 0], [0, 18, 0], 5.6, 'stone2')
        m.seg('spike', [0, 18, 0], [0.3, 26, 0], 2.6, 'ember2')
        for i, h in enumerate([14, 10, 16, 11]):
            a = math.radians(90 * i + 30)
            t = [6 * math.cos(a), h, 6 * math.sin(a)]
            m.seg('spike', [2 * math.cos(a), 0, 2 * math.sin(a)], t, 3.4, 'ember2' if i % 2 else 'stone2')
            m.seg('spike', t, [7 * math.cos(a), h + 3, 7 * math.sin(a)], 1.4, 'ember1')
        ring_of(m, 6, 7, lambda i, a, r: m.seg('chip', [r * math.cos(a), 0, r * math.sin(a)], [(r + 1.5) * math.cos(a), 3 + (i % 3), (r + 1.5) * math.sin(a)], 1.6, 'ember2'))
        m.solid('frost', [0, 0.3, 0], [12, 0.6, 12], [0, 45, 0], 'other2')
        H.cross_figs(m, 12, 14, 'A', 2, 0)
        H.seal(m, 14)
    elif kind == 'ice_lord_icicle':
        # 天から落ちる大氷柱 (先が下・前 = -z): 上の割れた氷の冠・太さが段で細る本体・光る先・冠から垂れる小さな氷柱 2 本
        m.solid('crown', [0, 9, 0], [9, 3, 9], [0, 45, 0], 'stone2')
        m.solid('crown', [1.5, 10.8, -1], [5, 2, 4], [0, 20, 10], 'stone2')
        for a, b, w in (([0, 8, 0], [0, 2, 0], 5.6), ([0, 2, 0], [0.3, -4, 0], 4), ([0.3, -4, 0], [0.4, -9, 0], 2.6)):
            m.seg('icicle', a, b, w, 'stone2')
        m.seg('icicle', [0.4, -9, 0], [0.5, -13, 0], 1.4, 'ember1')
        for sx in (-1, 1):
            m.seg('small', [sx * 3.6, 8, sx * 1.2], [sx * 3.4, 2, sx * 1.4], 2, 'ember2')
            m.seg('small', [sx * 3.4, 2, sx * 1.4], [sx * 3.2, -1, sx * 1.5], 1, 'ember1')
        m.board('trail', [-4, 0, 4], [4, 0, 20], 'B')
        m.board('face', [-7, -7, -4.4], [7, 7, -4.4], 'D')
    elif kind == 'wyrm_pillar':
        # 床を割って噴き上がる竜の炎の柱: ねじれて細る炎の塊 4 段・白い芯・外へはねる火の舌・割れた玄武岩の板
        for y, s, r in ((4, 6.4, 0), (10, 5, 20), (16, 3.8, 40), (21, 2.6, 60)):
            m.solid('flame', [0, y, 0], [s, 7, s], [0, r, 0], 'ember1')
        m.solid('core', [0, 11, 0], [2.2, 20, 2.2], [0, 45, 0], 'ember2')
        for i in range(4):
            a = math.radians(90 * i + 45)
            m.seg('tongue', [2.4 * math.cos(a), 12 + i * 2, 2.4 * math.sin(a)], [5.4 * math.cos(a), 19 + i * 2, 5.4 * math.sin(a)], 1.6, 'ember2')
        m.seg('tongue', [0, 24, 0], [0.8, 30, 0.4], 2, 'ember2')
        ring_of(m, 6, 6, lambda i, a, r: m.solid('basalt', [r * math.cos(a), 0.8, r * math.sin(a)], [4, 1.6, 3], [20, -math.degrees(a) + 90, 0], 'stone1'))
        H.cross_figs(m, 16, 28, 'A', 3, 0)
        H.ring_boards(m, 6, 0.4, 7)
        H.seal(m, 14)
    elif kind == 'wyrm_fire':
        # 投げる竜の火玉 (前 = -z): 白い芯と炎の殻・前の上へ反る角 2 本・後ろへ細る炎の尾 3 段・脇の火の舌
        m.solid('fire', [0, 0, 0], [8, 8, 8], [0, 45, 0], 'ember1')
        m.solid('core', [0, 0, -0.5], [5, 5, 5], [45, 0, 45], 'ember2')
        for sx in (-1, 1):
            m.seg('horn', [sx * 3, 2.5, -1], [sx * 5, 5.5, 2], 1.8, 'stone2')
            m.seg('horn', [sx * 5, 5.5, 2], [sx * 4.4, 7.5, 5.5], 1.1, 'stone2')
            m.seg('lick', [sx * 3.5, -1, 1], [sx * 6, -2, 7], 1.4, 'ember2')
        for a, b, w in (([0, 0, 3.5], [0, 1, 10], 5), ([0, 1, 10], [0, 2, 15], 3.2), ([0, 2, 15], [0, 3, 19], 1.6)):
            m.seg('tail', a, b, w, 'ember1')
        m.board('trail', [-5, 0, 3], [5, 0, 20], 'B')
        m.board('face', [-7, -7, -4.4], [7, 7, -4.4], 'D')
    elif kind == 'jelly_orb':
        # 投げる海月 (前 = -z): 三段に丸めた傘・中の光る核・傘の縁のひだ 8・波打つ触手 6・中の口の腕 2
        m.solid('bell', [0, 2, 0], [10, 3, 10], [0, 45, 0], 'other2')
        m.solid('bell', [0, 4.4, 0], [7, 2.4, 7], [0, 45, 0], 'other2')
        m.solid('bell', [0, 6, 0], [4, 1.4, 4], [0, 45, 0], 'other2')
        m.solid('core', [0, 2.6, 0], [4, 3, 4], [0, 0, 0], 'ember1')
        ring_of(m, 8, 5, lambda i, a, r: m.solid('frill', [r * math.cos(a), 0.4, r * math.sin(a)], [2.6, 1.6, 1], [0, -math.degrees(a) + 90, 0], 'ember2'))
        for i in range(6):
            a = math.radians(60 * i + 30)
            p0 = [3.2 * math.cos(a), 0, 3.2 * math.sin(a)]
            p1 = [4.4 * math.cos(a + 0.3), -5, 4.4 * math.sin(a + 0.3)]
            p2 = [3.4 * math.cos(a - 0.2), -10, 3.4 * math.sin(a - 0.2)]
            m.seg('tent', p0, p1, 1.2, 'other2')
            m.seg('tent', p1, p2, 0.8, 'ember2')
        for sx in (-1, 1):
            m.seg('oral', [sx * 0.8, 0, 0], [sx * 1.6, -8, 0.6], 2, 'ember1')
        m.board('trail', [-4, 0, 4], [4, 0, 20], 'B')
        m.board('face', [-7, -7, -4.4], [7, 7, -4.4], 'D')
    elif kind == 'owl_talon':
        # 床から掴みかかる梟の足: 鱗の太い脛・足首の輪・前 3 本と後ろ 1 本の指が上へ曲がり、光る鉤が内へ・根元の羽毛の房・脇の雷の折れ線
        m.seg('shin', [0, 0, 0], [0, 12, 0], 4.4, 'stone1')
        m.solid('ankle', [0, 12, 0], [5.4, 2, 5.4], [0, 45, 0], 'stone2')
        for i, a0 in enumerate([0, 120, 240, 180 + 0]):
            a = math.radians(a0 + (0 if i < 3 else 0))
            r1 = 6 if i < 3 else 4.5
            k = [r1 * math.cos(a), 17, r1 * math.sin(a)]
            m.seg('toe', [0, 13, 0], k, 2.8, 'stone1')
            m.seg('claw', k, [(r1 - 2) * math.cos(a), 23, (r1 - 2) * math.sin(a)], 1.6, 'ember1')
        ring_of(m, 6, 3, lambda i, a, r: m.solid('down', [r * math.cos(a), 2.4, r * math.sin(a)], [1.2, 5, 2.4], [0, -math.degrees(a) + 90, -25], 'stone2'))
        zz = [[6, 2, 4], [8, 7, 3], [6.5, 10, 4.5], [8.5, 15, 3.5]]
        for i in range(3):
            m.seg('bolt', zz[i], zz[i + 1], 1, 'ember2')
        H.cross_figs(m, 10, 12, 'A', 2, 0)
        H.seal(m, 14)
    elif kind == 'owl_feather':
        # 投げる大羽 (前 = -z): 軸・後ろほど広がる羽の板 5 段 (左右で後ろへ流す)・外の縁に雷の色の筋・先の火花
        m.seg('quill', [0, 0, -9], [0, 0, 9], 1.2, 'stone2')
        for j, z in enumerate((-6, -3, 0, 3, 6)):
            w = [2.4, 3.6, 4.6, 4.6, 3.4][j]
            for sx in (-1, 1):
                m.solid('vane', [sx * (w / 2 + 0.5), 0, z], [w, 0.8, 2.6], [0, sx * 18, 0], 'stone1')
                m.solid('edge', [sx * (w + 0.7), 0, z + 0.6], [0.8, 1, 2.2], [0, sx * 18, 0], 'ember1')
        m.solid('spark', [0, 0, -10], [1.6, 1.6, 1.6], [45, 45, 0], 'ember2')
        m.board('trail', [-4, 0, 4], [4, 0, 20], 'B')
        m.board('face', [-7, -7, -4.4], [7, 7, -4.4], 'D')
    elif kind == 'toad_bubble':
        # 床に盛り上がる熔岩の泡: 割れた土の丘・丸い大泡 (芯と 3 方向の箱)・脇の小泡 2・はじけて飛ぶ滴 3
        m.solid('mound', [0, 1.5, 0], [12, 3, 12], [0, 45, 0], 'stone1')
        for i in range(4):
            a = math.radians(90 * i)
            m.seg('crack', [2 * math.cos(a), 3.05, 2 * math.sin(a)], [7.5 * math.cos(a), 1.6, 7.5 * math.sin(a)], 1, 'ember1')

        def ball(c, s, mat):
            m.solid('bubble', c, [s, s, s], [0, 0, 0], mat)
            m.solid('bubble', c, [s * 1.25, s * 0.7, s * 0.7], [0, 0, 0], mat)
            m.solid('bubble', c, [s * 0.7, s * 1.25, s * 0.7], [0, 0, 0], mat)
            m.solid('bubble', c, [s * 0.7, s * 0.7, s * 1.25], [0, 0, 0], mat)
        ball([0, 8, 0], 8, 'ember1')
        ball([5, 4.5, 3], 3.6, 'ember2')
        ball([-4.5, 4.5, -3.5], 3, 'ember2')
        for x, y, z in ((2, 15, 1), (-2, 17, -1), (0.5, 19.5, 2)):
            m.solid('drop', [x, y, z], [1.4, 1.4, 1.4], [45, 45, 0], 'ember2')
        H.cross_figs(m, 12, 12, 'A', 2, 0)
        H.ring_boards(m, 6, 0.4, 6)
        H.seal(m, 14)
    elif kind == 'hermit_shell':
        # 床から立ち上がる鐘の巻貝: 裾の広がった鐘の口・ねじれて細る巻き 5 段・巻きをなぞる光る筋・外へ開く棘 5
        m.solid('lip', [0, 0.8, 0], [12, 1.6, 12], [0, 45, 0], 'stone1')
        for y, s, h, r in ((4, 10, 6, 0), (9, 8, 5, 25), (13.5, 6, 4, 50), (17, 4, 3, 75), (19.6, 2.4, 2.4, 100)):
            m.solid('whorl', [0, y, 0], [s, h, s], [0, r, 0], 'stone2')
        prev = None
        for k in range(10):
            t = k / 9
            a = math.radians(360 * 1.6 * t)
            r = 5.4 - 3.8 * t
            p = [r * math.cos(a), 2 + 17 * t, r * math.sin(a)]
            if prev:
                m.seg('ridge', prev, p, 1, 'ember1')
            prev = p
        ring_of(m, 5, 4.6, lambda i, a, r: m.seg('spine', [r * math.cos(a), 5 + (i % 2) * 3, r * math.sin(a)], [(r + 3.4) * math.cos(a), 9 + (i % 2) * 3, (r + 3.4) * math.sin(a)], 1.6, 'stone2'))
        H.cross_figs(m, 12, 14, 'A', 2, 0)
        H.seal(m, 14)
    elif kind == 'hermit_orb':
        # 投げる貝の真珠 (前 = -z): 開いた二枚貝の上下の殻 (筋 3 本ずつ)・間の丸い真珠 (芯と 3 方向の箱)
        # 殻は前 (-z) へ開き、後ろ (+z) の蝶番で閉じる: 上の殻は X +28°、下の殻は -28° (12/09 夜に符号を直した。逆だと後ろへ開く)
        # 筋は殻の内側の面に沿う: 殻と同じ回転の中心で、殻の角度 +90° (縦の棒を寝かせて殻に重ねる)。殻の角度を変えても付いてくる
        for sy in (1, -1):
            a = sy * 28
            pivot = [0, sy * 3.6, 1.6]
            m.solid('valve', pivot, [9, 1.6, 8], [a, 0, 0], 'stone2')
            for x in (-2.86, 0, 2.86):
                r = m.solid('rib', [x, sy * 3.6 - 0.3, 1.6 + sy * 1.1], [0.8, 6.4, 0.8], [a + 90, 0, 0], 'stone1')
                r['origin'] = list(pivot)
        m.solid('pearl', [0, 0, -0.6], [5, 5, 5], [0, 0, 0], 'ember2')
        m.solid('pearl', [0, 0, -0.6], [6.2, 3.6, 3.6], [0, 0, 0], 'ember2')
        m.solid('pearl', [0, 0, -0.6], [3.6, 6.2, 3.6], [0, 0, 0], 'ember2')
        m.solid('pearl', [0, 0, -0.6], [3.6, 3.6, 6.2], [0, 0, 0], 'ember2')
        m.solid('hinge', [0, 0, 5.4], [4, 3, 1.6], [0, 0, 0], 'stone1')
        m.board('trail', [-5, 0, 3], [5, 0, 20], 'B')
        m.board('face', [-7, -7, -4.4], [7, 7, -4.4], 'D')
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
