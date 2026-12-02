# -*- coding: utf-8 -*-
"""淵の杭（circuit_stake）の箱の模型（12/02、手順 1 のラフ）。
  python -I tools/models/mob/circuit_stake_final.py <出力フォルダ>
巡り路の「壊す」課題で、土地の敵が打ち込んだ杭（doc 54 の 3.1.1、`endgame/CircuitStake`）。動かない。どの土地でも同じ形（淵の汚れなので土地の色を持たない）。
  打つと割れ目が広がる（体力 2/3・1/3 で姿の段 2・3 → 絵 _s1・_s2。箱は同じで割れ目の長さだけ変えて 3 枚書く）。脈で頭の結晶の房（骨 crown）が持ち上がって回る。
形: 黒い石の杭が 3 段で細りながら前へ少し傾いて地面に刺さる。段の継ぎ目に錆びた鎖の帯が 3 本（傾きを変えて巻く）。
  頭に淵の結晶の房（真ん中の太い柱 + 交差した板の結晶 4 本、高さを揃えない）。根もとに骨の破片の棘と小石の輪、盛り土。
色: 杭は紫がかった黒い石（縦の鑿の跡）/ 結晶と割れ目は淵の紫 / 鎖は錆の茶 / 骨の破片は生成り / 小石は灰。
光る所: 淵の紫（割れ目と結晶の芯。同じ一つの色）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, build, seg, face_wh  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/circuit_stake_lowpoly.geo.json'
PPU = 2

MATS = {
    'st': {'ramp': ['#0e0c12', '#141219', '#1b1921', '#23202a', '#2b2833', '#34313d', '#3e3a48', '#484453'], 'pat': 'plain', 'noise': 0.3},
    'vo': {'ramp': ['#4a2690', '#5a30a8', '#6c3cc0', '#8050d4', '#9666e4', '#ac80f0', '#c4a0f8', '#dcc4ff'], 'pat': 'crystal', 'noise': 0.2, 'glow': True},
    'ru': {'ramp': ['#2a160e', '#3a1f13', '#4b2818', '#5d331e', '#6f3f25', '#814c2d', '#935a36', '#a46a42'], 'pat': 'plain', 'noise': 0.3},
    'bn': {'ramp': ['#6e6656', '#837a68', '#988f7c', '#aca390', '#bfb7a4', '#d0c9b7', '#dfd9c9', '#ece8db'], 'pat': 'plain', 'noise': 0.3},
    'pb': {'ramp': ['#2e2e32', '#3a3a3f', '#47474c', '#55555a', '#636368', '#727277', '#818186', '#909095'], 'pat': 'plain', 'noise': 0.3},
    'er': {'ramp': ['#141015', '#1a151b', '#201a21', '#262027', '#2c252d', '#322a33', '#383039', '#3e353f'], 'pat': 'plain', 'noise': 0.3},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'k': '#07060a', 'd': '#100e15', 'L': '#5a5568', 'v': '#8050d4', 'V': '#b48cff', 'W': '#e8dcff',
    'c': '#c4a0f8', 'C': '#f2ebff', 'm': '#6c3cc0', 'r': '#a46a42', 'R': '#4b2818', 'o': '#2a160e',
}
STAGE = 0   # 0 = 無傷・1 = 割れ（体力 2/3）・2 = 崩れかけ（1/3）


def paint(b, faces, fn, glow=''):
    dims = dict(zip(('north', 'south', 'east', 'west', 'up', 'down'), face_wh(b, PPU)))
    for f in faces:
        w, h = dims[f]
        b.art[f] = ([''.join(fn(x, y, w, h, f) for x in range(w)) for y in range(h)], P, glow)
    return b


# 割れ目の道: 行ごとに左右へ 1 画素まで動く歩み（面ごとに始まりをずらす）。段が進むほど下から上へ長く、枝が増える
STEPS = '+0+0-0--0-+0++0-0'
CRACK_LEN = (0.35, 0.7, 1.0)    # 段ごとに面の高さの何割まで割れるか（下から）
BRANCH = (0, 1, 3)              # 段ごとの枝の数


def crack_x(y, w, seed):
    x = w // 2 + (seed % 3) - 1
    for i in range(y):
        ch = STEPS[(i + seed * 5) % len(STEPS)]
        x += {'+': 1, '-': -1}.get(ch, 0)
        x = max(2, min(w - 3, x))
    return x


def chisel(x, y, w, h, f):
    """杭の面: 無地・角の明るい縁・割れ目（光る淵の紫）"""
    seed = {'north': 0, 'east': 3, 'south': 6, 'west': 9}.get(f, 0)
    top = int(h * (1 - CRACK_LEN[STAGE]))
    if y >= top:
        cx = crack_x(h - 1 - y, w, seed)
        if x == cx:
            return 'W'
        if abs(x - cx) == 1:
            return 'V'
        for i in range(BRANCH[STAGE]):
            by = top + (i + 1) * (h - top) // (BRANCH[STAGE] + 2)
            d = (1 if (i + seed) % 2 else -1)
            if by <= y < by + 5 and x == cx + d * (y - by + 2):
                return 'V'
    if x in (0, w - 1):
        return 'L'
    return '.'


def chain(x, y, w, h, f):
    """錆びた鎖: 輪を横に並べる（暗い穴と明るい上の縁）"""
    if x % 4 in (1, 2) and y == 1:
        return 'o'
    if y == 0:
        return 'r'
    return '.'


LEAN = dict(rot=[5, 0, 0], pivot=[0, -5.0, 1.8])


def stake():
    sides = ('north', 'south', 'east', 'west')
    b = [
        # 3 段の杭: 根もとは地面へ沈め、前（-Z）へ少し傾いて頭の結晶（crown の支点 0,38,-2）へ届く
        paint(Box('tier1', 'body', [-5.5, -5.0, -3.7], [5.5, 14.0, 7.3], 'st', **LEAN), sides, chisel, 'WV'),
        paint(Box('tier2', 'body', [-4.3, 13.0, -2.5], [4.3, 28.0, 6.1], 'st', **LEAN), sides, chisel, 'WV'),
        paint(Box('tier3', 'body', [-3.2, 27.0, -1.4], [3.2, 38.6, 5.0], 'st', **LEAN), sides, chisel, 'WV'),
        # 段の継ぎ目の欠け（45 度に回した角の箱で八角に見せる）
        Box('collar1', 'body', [-4.8, 12.2, -4.0], [4.8, 15.0, 5.6], 'st', rot=[0, 45, 0], pivot=[0, 13.5, 0.8]),
        Box('collar2', 'body', [-3.8, 26.4, -4.4], [3.8, 29.0, 3.2], 'st', rot=[0, 45, 0], pivot=[0, 27.7, -0.6]),
        Box('cap', 'body', [-2.6, 38.0, -4.6], [2.6, 39.4, 0.6], 'st', rot=[0, 45, 0], pivot=[0, 38.7, -2.0]),
        # 錆びた鎖の帯（傾きを変えて 3 本）
        paint(Box('chain1', 'body', [-6.0, 8.0, -4.6], [6.0, 9.6, 7.4], 'ru', rot=[0, 0, 7], pivot=[0, 8.8, 1.4]), sides, chain),
        paint(Box('chain2', 'body', [-4.9, 19.0, -4.4], [4.9, 20.6, 5.4], 'ru', rot=[6, 0, -8], pivot=[0, 19.8, 0.5]), sides, chain),
        paint(Box('chain3', 'body', [-3.9, 31.4, -5.0], [3.9, 33.0, 2.8], 'ru', rot=[-5, 0, 6], pivot=[0, 32.2, -1.1]), sides, chain),
        # 垂れた鎖の端（1 本目から）
        seg('chain_tail', 'body', (5.6, 8.4, -2.0), (6.4, 2.0, -3.0), 1.2, 1.2, 'ru'),
        # 盛り土と小石の輪
        Box('mound', 'body', [-8.0, 0.0, -6.5], [8.0, 1.6, 9.5], 'er'),
        Box('mound2', 'body', [-6.0, 1.4, -4.5], [6.0, 2.6, 7.5], 'er', rot=[0, 30, 0], pivot=[0, 2, 1.5]),
    ]
    for i, (x, z, s, ry) in enumerate(((-10, -2, 2.4, 20), (-7, 8, 2.0, 50), (2, 11, 2.6, 10), (9, 6, 2.2, 35),
                                       (11, -4, 2.0, 70), (4, -9, 2.4, 15), (-5, -9.5, 2.0, 40))):
        b.append(Box(f'pebble{i}', 'body', [x - s / 2, 0, z - s / 2], [x + s / 2, s * 0.7, z + s / 2], 'pb',
                     rot=[0, ry, 0], pivot=[x, 0, z]))
    # 骨の破片の棘（根もとから外へ傾く。長さと向きを揃えない）
    for i, (a, t, w) in enumerate((((-5.5, 0.5, -3.5), (-8.5, 7.0, -5.5), 1.4), ((5.0, 0.5, 4.0), (8.0, 6.0, 7.0), 1.2),
                                   ((4.5, 0.5, -4.5), (6.5, 8.5, -7.5), 1.6), ((-4.5, 0.5, 5.5), (-6.0, 5.0, 8.5), 1.1),
                                   ((0.5, 0.5, 7.0), (1.0, 4.5, 10.5), 1.0))):
        b.append(seg(f'shard{i}', 'body', a, t, w, w, 'bn'))
    return b


SPIKE = [
    '...C...',
    '..cWc..',
    '..cWc..',
    '.ccWVc.',
    '.cVWVc.',
    'cVVWVVc',
    'cVVWVVc',
    'cVmWmVc',
    'cmmVmmc',
    'mmmVmmm',
]


def crown():
    b = [seg('core', 'crown', (0, 37.6, -2.0), (0.3, 45.0, -2.3), 2.8, 2.8, 'vo')]
    # 交差した板の結晶（中心の柱のまわりに 4 本、外へ傾く。高さを揃えない）
    for i, (dx, dz, hgt, tilt, ry) in enumerate(((0, 0, 16, 0, 0), (2.2, 0.5, 9, -22, 30), (-2.0, -0.8, 11, 20, -25),
                                                 (0.6, -2.6, 8, 24, 70), (-0.8, 2.2, 7, -18, 110))):
        x, z = dx, -2.0 + dz
        for sd, r2 in (('a', 0), ('b', 90)):
            b.append(Box(f'spike{i}{sd}', 'crown', [x, 37.5, z - hgt * 0.16], [x, 37.5 + hgt, z + hgt * 0.16], 'cl',
                         rot=[tilt, ry + r2, tilt * 0.4], pivot=[x, 37.5, z], rim=False,
                         art={'east': (SPIKE, P, 'WVc'), 'west': ([ln[::-1] for ln in SPIKE], P, 'WVc')}))
    return b


def model():
    return stake() + crown()


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    for st, sfx in ((0, ''), (1, '_s1'), (2, '_s2')):
        STAGE = st
        r = build(model(), MATS, BONES, out / 'circuit_stake_F.geo.json', out / f'circuit_stake_F{sfx}.png', PPU,
                  'geometry.circuit_stake_lowpoly', glow_png=out / f'circuit_stake_glow{sfx}.png')
        print(sfx or 'base', r)
