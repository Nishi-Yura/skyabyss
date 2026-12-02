# -*- coding: utf-8 -*-
"""灯り喰いの主（lord_ash）の箱の模型のラフ（12/02、手順 1・組 ember07）。
  python -I tools/models/mob/lord_ash_final.py <出力フォルダ>
深淵の灰の層の主（doc 15 の 9.7「A 灯の山を吊る黒い口」・doc 36 の灯喰い。燠の土地の敵ではない）。灯りへ寄って喰い、光を腹に溜める。
前は -Z、hooks_l は -X（geo の支点の符号どおり）。1 単位 = 2 画素。骨は今の geo のまま（body・jaw・lamps・hooks_l/r）。
形: 宙に浮く煤の黒い球。前の面いっぱいが口（上と左右は牙の輪、下あごは骨 jaw で前へ落ちて開く）。下あごの左から折れた大牙が一本突き出る。
  左右の脇から 3 本ずつ、外へ張って下へ曲がる鉤の脚（右の上の 1 本だけ大きい）。頭の上に煤の殻のかけらが 3 つ浮く（右寄り）。
  球の下に燠の腹（煤の肋の籠の中で熾が燃える）。腹から鎖で吊った灯の籠 8 つは喰われて消えている（煤けた硝子・黒い芯）。
色: 体は煤の黒（殻の割れ目は灰の明るい線）/ 口の中は暗い赤黒 / 牙・鉤の先は骨の白 / 灯の籠は黒鉄と煤けた硝子。
光る所は燠の腹だけ（doc 15「煤と燠」）。吊った灯は光らない（光は腹へ喰われた）。大胆な所: 口だけの大きな球・浮くかけら・左右で違う牙と鉤。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build  # noqa: E402
from ember07_kit import zseg, fit, both  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/lord_ash_lowpoly.geo.json'

MATS = {
    'so': {'ramp': ['#0c0a0a', '#131010', '#1a1615', '#221d1b', '#2b2522', '#352e2a', '#403733', '#4c423c'], 'pat': 'plain', 'noise': 0.4, 'bias': -1},
    'mo': {'ramp': ['#0e0404', '#170707', '#210a0a', '#2b0e0d', '#361311', '#421815', '#4e1d19', '#5a231e'], 'pat': 'plain', 'noise': 0.3},
    'bn': {'ramp': ['#6e6450', '#837861', '#988d74', '#aca288', '#bfb69c', '#d0c8b0', '#dfd8c3', '#ece7d5'], 'pat': 'plain', 'noise': 0.3},
    'ir': {'ramp': ['#0f0f12', '#16161a', '#1e1e23', '#27272d', '#303038', '#3a3a43', '#45454f', '#51515c'], 'pat': 'metal', 'noise': 0.2},
    'gl': {'ramp': ['#1e2224', '#262b2e', '#2f3538', '#383f42', '#42494c', '#4c5457', '#575f62', '#636b6e'], 'pat': 'plain', 'noise': 0.2},
    'hot': {'ramp': ['#8c2a10', '#b8401a', '#e46c20', '#fc9c38', '#ffb050', '#ffc868', '#ffdc90', '#ffefc0'], 'pat': 'plain', 'noise': 0.5,
            'glow': True},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'k': '#080606', 's': '#1a1615', 'S': '#352e2a', 'a': '#5e554d', 'A': '#8a8076',
    'w': '#ece7d5', 'W': '#bfb69c', 'v': '#988d74',
    'i': '#1e1e23', 'I': '#45454f', 'g': '#2f3538', 'G': '#575f62', 'x': '#0a0a0a',
    'r': '#b8401a', 'o': '#fc9c38', 'y': '#ffc868', 'Y': '#ffefc0',
}


def teeth_ring(w, h, top=True, sides=True, bottom=False, k=1.0):
    """口の縁の牙の板（1 字 = 1 画素）。上の縁から下へ垂れる牙・左右の縁から内へ向く牙・下の縁から上へ立つ牙"""
    g = [[' '] * w for _ in range(h)]

    def tri(x0, y0, length, width, dx, dy):
        # 根元の幅 width から先へ細る牙（dx,dy は向き）
        for t in range(length):
            half = max(0, int(round((width - 1) / 2 * (1 - t / length))))
            for o in range(-half, half + 1):
                if dy:
                    x, y = x0 + o, y0 + t * dy
                else:
                    x, y = x0 + t * dx, y0 + o
                if 0 <= x < w and 0 <= y < h:
                    g[y][x] = 'W' if (o == half and half > 0) else 'w'
    if top:
        for i, x in enumerate(range(int(4 * k), w - 2, int(7 * k))):
            tri(x, 0, int((9 if i % 2 == 0 else 6) * k), int(5 * k) | 1, 0, 1)
    if bottom:
        for i, x in enumerate(range(int(6 * k), w - 3, int(7 * k))):
            tri(x, h - 1, int((8 if i % 2 else 5) * k), int(5 * k) | 1, 0, -1)
    if sides:
        for i, y in enumerate(range(int(9 * k), h - 2, int(7 * k))):
            tri(0, y, int((6 if i % 2 else 4) * k), int(3 * k) | 1, 1, 0)
            tri(w - 1, y, int((6 if i % 2 else 4) * k), int(3 * k) | 1, -1, 0)
    return [''.join(r) for r in g]


# 殻の面（24 x 16、1 字 = 1 画素前後）: 煤の下地に灰の細い割れ目の線（乱数でなく手で）
CRUST = [
    '.........a..............',
    '.........a.........a....',
    '........a.........a.....',
    '.......a.aa......a......',
    '......a....a....a.......',
    'aa...a......a..a........',
    '..aaa........aa.........',
    '.....a........a.........',
    '......a........aa....aaa',
    '.......a.........aaaa...',
    '........a........a......',
    '.......a........a.......',
    '......a........a........',
    '.....a........a.........',
    '..............a.........',
    '...............a........',
]
ZCUT = -6.4   # 口の奥の壁の前。これより前は口の縁と下あご


def octa(tag, bone, y0, y1, R, mat, part='all', tf=0.4):
    """水平の八角の帯（箱 + 45 度に回した角の箱）。part = all / back（ZCUT より後ろ）/ front（前だけ）。tf は角の箱の厚さ（R の割合）"""
    s = R * 0.414
    c = R * 0.75
    out = []
    if part in ('all', 'back'):
        out += [Box(f'{tag}_x', bone, [-R, y0, -s], [R, y1, s], mat),
                Box(f'{tag}_zb', bone, [-s, y0, ZCUT if part == 'back' else -R], [s, y1, R], mat),
                Box(f'{tag}_c', bone, [-c, y0, ZCUT if part == 'back' else -c], [c, y1, c], mat)]
    if part == 'front':
        out += [Box(f'{tag}_zf', bone, [-s, y0, -R], [s, y1, ZCUT], mat),
                Box(f'{tag}_cf', bone, [-c, y0, -c], [c, y1, ZCUT], mat)]
    t = R * tf
    import math
    for k, th in enumerate((45, -45, 135, -135)):
        front = abs(th) == 135
        if (part == 'back' and front) or (part == 'front' and not front):
            continue
        d = R - t / 2
        cx, cz = math.sin(math.radians(th)) * d, math.cos(math.radians(th)) * d
        out.append(Box(f'{tag}_k{k}', bone, [cx - s, y0, cz - t / 2], [cx + s, y1, cz + t / 2], mat, rot=[0, th, 0], pivot=[cx, (y0 + y1) / 2, cz]))
    return out


def shell():
    b = []
    b += octa('b0', 'body', 10.6, 14.4, 11.0, 'so', 'back')
    b += octa('b1', 'body', 14.0, 18.4, 13.6, 'so', 'back')
    b += octa('b2', 'body', 18.0, 32.0, 15.0, 'so', 'back')
    b += octa('b2f', 'body', 18.0, 32.0, 15.0, 'so', 'front', tf=0.16)[2:]   # 口の左右の縁（角の箱だけ）
    b += octa('b3', 'body', 31.6, 36.4, 13.4, 'so')
    b += octa('b4', 'body', 36.0, 40.4, 10.0, 'so')
    for x in b:
        for f in ('east', 'west', 'south', 'north', 'up'):
            fit(x, f, CRUST, P)
    teeth = Box('teeth_up', 'body', [-12.0, 18.0, -14.2], [12.0, 32.0, -14.2], 'cl', rim=False)
    fit(teeth, 'north', teeth_ring(48, 28, k=1.2), P)
    fit(teeth, 'south', teeth_ring(48, 28, k=1.2), P, flip=True)
    maw = Box('maw', 'body', [-11.0, 15.0, -7.2], [11.0, 30.0, -6.4], 'mo')
    gullet = Box('gullet', 'body', [-4.0, 20.0, -7.6], [4.0, 26.0, -7.2], 'mo')
    gullet.art = {'north': (['k' * 16] * 12, P, '')}
    b += [teeth, maw, gullet]
    # 頭の上に浮く煤の殻のかけら（右 = +X 寄り）
    b += [
        Box('float_a', 'body', [1.0, 42.4, -6.0], [9.0, 45.4, 2.0], 'so', rot=[8, 20, -6], pivot=[5, 44, -2]),
        Box('float_b', 'body', [8.0, 41.4, 3.0], [13.0, 43.6, 8.0], 'so', rot=[-10, -14, 14], pivot=[10.5, 42.5, 5.5]),
        Box('float_c', 'body', [-6.0, 43.6, 2.0], [-1.0, 45.6, 6.0], 'so', rot=[6, 30, 10], pivot=[-3.5, 44.6, 4]),
    ]
    for x in b[-3:]:
        fit(x, 'up', CRUST, P)
    return b


def jaw():
    b = octa('j0', 'jaw', 10.6, 14.4, 11.0, 'so', 'front') + octa('j1', 'jaw', 14.0, 18.4, 13.6, 'so', 'front')
    for x in b:
        for f in ('east', 'west', 'north', 'down', 'up'):
            fit(x, f, CRUST, P)
    b += [Box('tongue', 'jaw', [-8.0, 18.0, -11.0], [8.0, 18.8, -6.4], 'mo')]
    b += [
        Box('teeth_lo', 'jaw', [-11.0, 18.6, -14.4], [11.0, 25.0, -14.4], 'cl', rim=False),
        # 下あごの左から突き出た折れた大牙（右は普通の牙）
        zseg('tusk', 'jaw', (-8.6, 15.0, -12.6), (-10.6, 23.0, -17.0), 3.4, 3.4, 'bn', ext0=1.0),
        zseg('tusk2', 'jaw', (-10.5, 22.4, -16.8), (-10.2, 30.0, -17.4), 2.4, 2.4, 'bn', ext0=0.6),
        zseg('tusk_r', 'jaw', (8.6, 17.0, -13.4), (9.6, 22.0, -15.4), 2.0, 2.0, 'bn', ext0=0.6),
    ]
    lo = teeth_ring(44, 13, top=False, sides=False, bottom=True, k=1.2)
    by = {x.name: x for x in b}
    fit(by['teeth_lo'], 'north', lo, P)
    fit(by['teeth_lo'], 'south', lo, P, flip=True)
    fit(by['tusk2'], 'up', ['vv', 'vW'], P)  # 折れた先は少し暗く
    return b


def belly():
    # 燠の腹: 球の下の煤の肋の籠と、その中の熾
    core = Box('ember', 'body', [-10.0, 6.0, -10.0], [10.0, 11.0, 10.0], 'hot')
    b = [core]
    for i, x in enumerate((-8.0, -4.0, 0.0, 4.0, 8.0)):
        b.append(Box(f'rib_x{i}', 'body', [x - 0.7, 5.4, -10.6], [x + 0.7, 11.2, 10.6], 'so'))
    for i, z in enumerate((-6.0, 0.0, 6.0)):
        b.append(Box(f'rib_z{i}', 'body', [-10.6, 5.4, z - 0.7], [10.6, 6.4, z + 0.7], 'so'))
    b.append(Box('ember_lo', 'body', [-6.6, 3.4, -6.6], [6.6, 6.4, 6.6], 'hot'))
    for i, x in enumerate((-4.0, 0.0, 4.0)):
        b.append(Box(f'rib_lo{i}', 'body', [x - 0.6, 3.0, -7.0], [x + 0.6, 6.4, 7.0], 'so'))
    b.append(Box('rib_lo_z', 'body', [-7.0, 3.0, -0.6], [7.0, 4.0, 0.6], 'so'))
    b.append(Box('belly_rim', 'body', [-11.4, 10.4, -11.4], [11.4, 11.8, 11.4], 'so'))
    return b


def hooks():
    # 左（-X）の 3 本: 根元は球の中、外へ上がってから下へ曲がり、骨の白い先
    spec = [  # (高さ, z, 大きさ)
        (34.0, -3.0, 1.0),
        (27.0, 2.0, 0.95),
        (20.0, 6.0, 0.85),
    ]
    b = []
    for side in (-1, 1):
        t = 'l' if side < 0 else 'r'
        bone = 'hooks_l' if side < 0 else 'hooks_r'
        for i, (y, z, k) in enumerate(spec):
            if side > 0 and i == 0:
                k = 1.35   # 右の上の 1 本だけ大きい
            sx = side
            p0 = (sx * 11.0, 28.0 + (y - 28.0) * 0.3, 2.0 + (z - 2.0) * 0.3)
            p1 = (sx * (10.0 + 9 * k), y + 5 * k, z - 1.5 * k)
            p2 = (sx * (10.0 + 14 * k), y + 3 * k, z - 3.0 * k)
            p3 = (sx * (10.0 + 15.5 * k), y - 5 * k, z - 4.5 * k)
            p4 = (sx * (10.0 + 14.5 * k), y - 9 * k, z - 5.0 * k)
            th = 3.4 * k
            b += [
                zseg(f'hk_{t}{i}a', bone, p0, p1, th, th, 'so', ext1=th / 2),
                zseg(f'hk_{t}{i}b', bone, p1, p2, th * 0.85, th * 0.85, 'so', ext1=th / 3),
                zseg(f'hk_{t}{i}c', bone, p2, p3, th * 0.7, th * 0.7, 'so', ext1=th / 4),
                zseg(f'hk_{t}{i}d', bone, p3, p4, th * 0.5, th * 0.5, 'bn', ext0=th / 4),
            ]
            for x in b[-4:-1]:
                x.tiles = [(('north', 'south', 'east', 'west', 'up'), ['A'], P, '', 0)]
    return b


def lamps():
    b = []
    spec = [(-7, -6, 4), (-2, -8, 8), (4, -7, 5), (8, -1, 9), (5, 6, 6), (-4, 6, 10), (-8, 1, 7), (0, 0, 12)]
    for i, (x, z, ln) in enumerate(spec):
        top = 11.6
        bot = top - ln
        ch = Box(f'chain{i}', 'lamps', [x - 0.4, bot, z - 0.4], [x + 0.4, top + 0.4, z + 0.4], 'ir', rim=False)
        ch.tiles = [(('north', 'south', 'east', 'west'), ['I'], P, '', y) for y in range(0, int(ln * 2), 3)]
        cage = Box(f'lamp{i}', 'lamps', [x - 1.6, bot - 5.0, z - 1.6], [x + 1.6, bot - 0.6, z + 1.6], 'gl')
        glass = ['i' + 'g' * 4 + 'i', 'iGggGi'.replace('GggG', 'gGgg'), 'igxxgi', 'iggxgi', 'iggggi', 'i' * 6, 'iggggi', 'iggggi', 'i' * 6]
        for f in ('north', 'south', 'east', 'west'):
            fit(cage, f, glass, P)
        b += [
            ch, cage,
            Box(f'lampcap{i}', 'lamps', [x - 2.0, bot - 1.0, z - 2.0], [x + 2.0, bot, z + 2.0], 'ir'),
            Box(f'lampfoot{i}', 'lamps', [x - 1.0, bot - 5.8, z - 1.0], [x + 1.0, bot - 5.0, z + 1.0], 'ir'),
        ]
    return b


def model():
    return shell() + jaw() + belly() + hooks() + lamps()


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(model(), MATS, BONES, out / 'lord_ash_F.geo.json', out / 'lord_ash_F.png', 2,
              'geometry.lord_ash_lowpoly', glow_png=out / 'lord_ash_glow.png')
    print(r)
