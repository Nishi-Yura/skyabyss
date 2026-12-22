# -*- coding: utf-8 -*-
"""洞・坑・塚・集落・僧院・砦のまわりの情景 (scenes.py が使う)。形は、その場所の書き付けの話から取る。
座標は部品と同じ (前 = +z、y 0 = 立つ高さ)。前の通り道 (|x| < 4, z > 0) はふさがない"""
from __future__ import annotations

import math

from world import hash3, mix, vnoise

M = "minecraft:"
LANTERN, HANG = M + "lantern[hanging=false,waterlogged=false]", M + "lantern[hanging=true,waterlogged=false]"
SOUL = M + "soul_lantern[hanging=false,waterlogged=false]"
CHAIN = M + "chain[axis=y,waterlogged=false]"
FIRE = M + "campfire[facing=north,lit=true,signal_fire=true,waterlogged=false]"
STONE = mix((M + "stone", 4), (M + "andesite", 3), (M + "cobblestone", 2), (M + "mossy_cobblestone", 1), seed=101)
MOSSY = mix((M + "mossy_cobblestone", 3), (M + "moss_block", 3), (M + "stone", 2), (M + "andesite", 2), seed=102)
BONE = mix((M + "bone_block[axis=y]", 5), (M + "calcite", 3), (M + "diorite", 1), seed=103)
SNOWROCK = mix((M + "tuff", 3), (M + "stone", 2), (M + "calcite", 2), (M + "snow_block", 1), seed=104, grade=0.5)
DARK = mix((M + "blackstone", 3), (M + "basalt[axis=y]", 3), (M + "smooth_basalt", 2), seed=105)
DEEP = mix((M + "deepslate[axis=y]", 3), (M + "tuff", 3), (M + "cobbled_deepslate", 2), seed=106)
COPPER = mix((M + "oxidized_copper", 3), (M + "weathered_copper", 2), (M + "oxidized_cut_copper", 2), seed=107)


def one(s):
    return lambda *_: M + s


def log(kind, axis="y"):
    return f"{M}{kind}_log[axis={axis}]"


def lamp(p, x, z, kind="spruce", h=3, light=LANTERN):
    if p.road(x, z):
        return
    g = p.gy(x, z)
    for k in range(h):
        p.put(x, g + k, z, M + kind + "_fence")
    p.put(x, g + h, z, light)


def hut(p, x, z, w, d, wall, beam, roof, h=3, face="south", stone=STONE, light=True):
    """小さな納屋・小屋: 石の足もと、角の柱、切妻の屋根 (棟は z の向き)、軒が 1 マス出る。戸は face の側。地面が急・道の上なら建てない"""
    lo, hi = p.span(x, z, w + 1, d + 1)
    if hi - lo > 4 or p.road(x, z, max(w, d) + 1):
        return False
    y0 = hi if hi - lo < 2 else hi - 1
    p.clear_trees(lambda a, b: abs(a - x) <= w + 2 and abs(b - z) <= d + 2)
    for a in range(-w, w + 1):
        for b in range(-d, d + 1):
            for y in range(lo - 1, y0):
                p.put(x + a, y, z + b, stone(x + a, y, z + b))
            edge = abs(a) == w or abs(b) == d
            corner = abs(a) == w and abs(b) == d
            for y in range(y0, y0 + h + w + 1):
                p.put(x + a, y, z + b, M + "air")
            for y in range(y0, y0 + h):
                if edge:
                    p.put(x + a, y, z + b, beam if corner else stone(x + a, y, z + b) if y == y0 else wall)
            if edge and abs(b) == d:  # 妻の三角
                for k in range(0, w - abs(a)):
                    p.put(x + a, y0 + h + k, z + b, wall)
    for b in range(-d - 1, d + 2):
        for k in range(w + 1):
            for s, f in ((-1, "east"), (1, "west")):
                p.put(x + s * (w + 1 - k), y0 + h - 1 + k, z + b, f"{M}{roof}_stairs[facing={f},half=bottom,shape=straight,waterlogged=false]")
        p.put(x, y0 + h + w, z + b, f"{M}{roof}_slab[type=bottom,waterlogged=false]")
    dx, dz = {"south": (0, d), "north": (0, -d), "east": (w, 0), "west": (-w, 0)}[face]
    for k in range(2):
        p.put(x + dx, y0 + k, z + dz, M + "air")
    ox, oz = (dx > 0) - (dx < 0), (dz > 0) - (dz < 0)
    g = p.gy(x + dx + ox, z + dz + oz)
    for y in range(g, y0):
        p.put(x + dx + ox, y, z + dz + oz, M + "cobblestone_slab[type=double,waterlogged=false]" if y < y0 - 1 else M + "cobblestone_slab[type=top,waterlogged=false]")
    if light:
        p.put(x, y0 + h - 1 + (w > 1), z, HANG)
        for y in range(y0 + h + (w > 1), y0 + h + w):
            p.put(x, y, z, CHAIN)
    p.put(x - w + 1, y0, z - d + 1, M + "barrel[facing=up,open=false]")
    p.put(x + w - 1, y0, z - d + 1, M + "hay_block[axis=y]")
    return True


def field(p, x, z, w, d, crop="wheat", kind="oak"):
    """段々の畑: 地面なりの畝、間に水、まわりに柵"""
    lo, hi = p.span(x, z, w + 1, d + 1)
    if hi - lo > 5 or p.road(x, z, max(w, d) + 1):
        return
    p.clear_trees(lambda a, b: abs(a - x) <= w + 2 and abs(b - z) <= d + 2)
    for a in range(-w - 1, w + 2):
        for b in range(-d - 1, d + 2):
            g = p.gy(x + a, z + b)
            if abs(a) == w + 1 or abs(b) == d + 1:
                if not (a == 0 and b == d + 1):
                    p.put(x + a, g, z + b, M + kind + "_fence")
                continue
            near = min(p.gy(x + a + i, z + b + j) for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            if a == 0 and near >= g:
                p.put(x + a, g - 1, z + b, M + "water[level=0]")
                p.put(x + a, g, z + b, M + "air")
            else:
                p.put(x + a, g - 1, z + b, M + "farmland[moisture=7]")
                p.put(x + a, g, z + b, f"{M}{crop}[age={7 if hash3(a, 0, b, 7) < 0.7 else 5}]")


def arch_rock(p, mat, h=11, w=12, back=9, seed=1, deep=0.0):
    """洞の口をまたぐ岩山 (部品の口は残る)"""
    gap = lambda x, y, z: abs(x) < 4.6 - max(0, y - 2) * 0.55 and y < 7 and z > -back - 4  # noqa: E731
    p.blob(0, h * 0.42, -back, w, h * 0.75, 7, mat, 0.5, seed, gap)
    p.blob(-w * 0.72, h * 0.2, -back + 3, 5, h * 0.55, 5, mat, 0.6, seed + 3, gap)
    p.blob(w * 0.75, h * 0.25, -back + 2, 5.5, h * 0.7, 5, mat, 0.6, seed + 5, gap)


# ---------------------------------------------------------------- 洞
def drip_cave(p):
    """水滴の洞: 岩のひさしから鍾乳石が下がり、滴が池に落ちる"""
    p.clear_trees(lambda x, z: math.hypot(x, z + 6) < 16)
    m = mix((M + "stone", 3), (M + "dripstone_block", 3), (M + "tuff", 2), (M + "mossy_cobblestone", 1), seed=111)
    arch_rock(p, m, 14, 12, 9, 112)
    drip = one("dripstone_block")
    for x in range(-9, 10):
        for z in range(-6, 1):
            p.put(x, 8 + hash3(x // 2, 0, z // 2, 113) * 2 - 0.03 * x * x, z, m(x, 8, z))
            p.put(x, 9 - 0.03 * x * x, z, m(x, 9, z))
    for i, (x, z, n) in enumerate(((-8, -1, 5), (-6, 0, 4), (-3, -1, 2), (3, 0, 2), (6, -1, 5), (8, 0, 3), (-7, -4, 3), (7, -4, 4), (0, -2, 1))):
        p.tube([(x, 8, z), (x, 8 - n, z)], 0.9, 0.2, drip)
        p.put(x, 7 - n, z, M + "pointed_dripstone[thickness=tip,vertical_direction=down,waterlogged=false]")
    for x, z, n in ((-9, 3, 4), (9, 2, 5), (-11, -1, 6), (12, -2, 4)):
        g = p.gy(x, z)
        p.tube([(x, g - 1, z), (x, g + n, z)], 1.4, 0.3, drip)


def foxfire_cave(p):
    """狐火の洞: 根に抱かれた岩が狐の頭の形。両の耳が立ち、青い火がともる"""
    p.clear_trees(lambda x, z: math.hypot(x, z + 6) < 17)
    m = mix((M + "podzol[snowy=false]", 1), (M + "mossy_cobblestone", 3), (M + "stone", 3), (M + "moss_block", 2), seed=121)
    arch_rock(p, m, 11, 11, 8, 122)
    for s in (-1, 1):
        for k in range(13):  # 耳: 厚い三角。内側だけ色が違う
            w = 4.6 * (1 - k / 13)
            for q in range(-5, 6):
                if abs(q) <= w:
                    for z in (-10, -9, -8, -7):
                        inner = z == -7 and abs(q) < w - 1.4
                        if z != -7 or not inner:
                            p.put(s * (7.5 + k * 0.3) + q, 6 + k, z, (one("orange_terracotta") if z == -8 and abs(q) < w - 1.4 else m)(q, k, z))
        p.ball(s * 5.2, 7.2, -2.4, 1.1, one("black_concrete"))
        p.put(s * 5, 7, -1.3, SOUL.replace("hanging=false", "hanging=true"))
        p.tube([(s * 8, 5, -5), (s * 11, 3, 0), (s * 10, p.gy(s * 10, 5), 5), (s * 14, p.gy(s * 14, 9) - 1, 9)], 1.3, 0.6, one("oak_wood[axis=y]"))
        p.tube([(s * 10, 3, -9), (s * 15, 2, -7), (s * 19, p.gy(s * 19, -4) - 1, -4)], 1.2, 0.5, one("oak_wood[axis=y]"))
    for i in range(14):
        a = i * 2.4
        x, z = (8 + 0.8 * i) * math.sin(a), (8 + 0.8 * i) * math.cos(a) - 2
        if abs(x) > 4 and not p.road(x, z):
            g = p.gy(x, z)
            p.put(x, g, z, M + "mossy_cobblestone")
            p.put(x, g + 1, z, M + "soul_campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]" if i % 3 == 0 else SOUL)


def whale_nostril(p):
    """鯨の鼻の洞: 地面から浮き上がった鯨の頭の岩。腹のすじが口の両わきに並び、上の二つの鼻の穴から白い息"""
    p.clear_trees(lambda x, z: math.hypot(x, z + 12) < 24 or (abs(x) < 14 and 0 < z < 26))
    skin = mix((M + "deepslate[axis=y]", 2), (M + "tuff", 3), (M + "light_gray_terracotta", 1), seed=131)
    gap = lambda x, y, z: abs(x) < 4.6 and y < 6 and z > -14  # noqa: E731
    p.blob(0, 5, -16, 13, 11, 18, skin, 0.08, 132, gap)
    for i in range(-6, 7):  # 腹のすじ
        if abs(i) > 2:
            x = i * 1.9
            for t in range(24):
                a = t / 23 * 1.5
                z = -16 + 18.4 * math.cos(a) * math.sqrt(max(0, 1 - (x / 13.4) ** 2))
                y = 5 - 1.2 - 7 * math.sin(a) * 0.4 - (t % 2) * 0
                p.put(x, y, z, M + "calcite")
                p.put(x, y - 1, z, M + "calcite")
    for s in (-1, 1):  # 目と鼻の穴
        p.ball(s * 11.4, 6.5, -10, 1.6, one("black_concrete"))
        p.put(s * 12.6, 7, -9, M + "sea_lantern")
        p.ball(s * 2.6, 15.6, -15, 2.0, skin)
        for k in range(5):
            p.put(s * 2.6, 17 - k, -15, M + "air")
        p.put(s * 2.6, 12, -15, FIRE)
        p.tube([(s * 12, 3, -20), (s * 18, 5, -17), (s * 23, p.gy(s * 23, -11) + 1, -11)], 2.2, 0.8, skin, 0.55)
    for x, z, r in ((-10, 7, 1.6), (12, 8, 2.0), (-15, 3, 2.4)):
        p.boulder(x, z, r, skin, 133)


def rumble_cave(p):
    """雷鳴の洞: 黒い岩山に、空から刺さった稲妻の形の硝子の柱"""
    p.clear_trees(lambda x, z: math.hypot(x, z + 8) < 18)
    arch_rock(p, DEEP, 14, 13, 9, 141)
    gold = mix((M + "yellow_stained_glass", 2), (M + "ochre_froglight[axis=y]", 2), (M + "gold_block", 1), seed=142)
    pts = [(11, 38, -20), (2, 29, -16), (8, 27, -15), (-4, 16, -11), (3, 15, -10), (-3, 9, -9)]
    for a, b in zip(pts, pts[1:]):
        p.tube([a, b], 1.7 if a[1] > 14 else 1.2, 1.4 if a[1] > 14 else 0.8, gold)
    for a, b in (((2, 29, -16), (-7, 24, -18)), ((-4, 16, -11), (-12, 11, -8))):
        p.tube([a, b], 1.0, 0.4, gold)
    for x, z in ((-13, 4), (13, 5)):
        g = p.gy(x, z)
        for k in range(6):
            p.put(x, g + k, z, COPPER(x, k, z))
        p.put(x, g + 6, z, M + "lightning_rod[facing=up,powered=false,waterlogged=false]")


# ---------------------------------------------------------------- 坑
def headframe(p, x, z, h, kind):
    """巻き上げの櫓: 四本の足と筋交い、上に滑車"""
    g = p.gy(x, z)
    w = lambda *_: log(kind)  # noqa: E731
    for a in (-1, 1):
        for b in (-1, 1):
            p.tube([(x + a * 4, p.gy(x + a * 4, z + b * 4) - 1, z + b * 4), (x + a * 1.2, g + h, z + b * 1.2)], 0.6, 0.6, w)
    for t in (0.35, 0.7):
        r, y = 4 - 2.8 * t, g + h * t
        for k in range(-int(r), int(r) + 1):
            for q in (-r, r):
                p.put(x + k, y, z + q, f"{M}stripped_{kind}_log[axis=x]")
                p.put(x + q, y, z + k, f"{M}stripped_{kind}_log[axis=z]")
    for a in range(-2, 3):
        for b in range(-2, 3):
            p.put(x + a, g + h, z + b, f"{M}{kind}_slab[type=bottom,waterlogged=false]")
    for k in range(24):
        a = k * math.pi / 12
        p.put(x, g + h + 3.4 + 2.6 * math.sin(a), z + 2.6 * math.cos(a), M + "iron_block")
    p.put(x, g + h + 3, z, f"{M}stripped_{kind}_log[axis=x]")
    for s in (-1, 1):
        for k in range(1, 4):
            p.put(x + s, g + h + k, z, log(kind))
    for k in range(g + 2, g + h + 1):
        p.put(x, k, z, CHAIN)


def heap(p, x, z, r, mat, seed):
    if not p.road(x, z, 2) and abs(x) > 5:
        p.blob(x, p.gy(x, z), z, r, r * 0.75, r, mat, 0.25, seed)


def bluestone_mine(p):
    """青石の坑道: 崖に青い石の大きな涙が埋まり、筋が流れ落ちる。櫓と青石の山"""
    p.clear_trees(lambda x, z: math.hypot(x, z + 6) < 20 or (abs(x) < 14 and 0 < z < 26))
    blue = mix((M + "lapis_block", 2), (M + "blue_terracotta", 2), (M + "light_blue_terracotta", 1), (M + "blue_ice", 1), seed=151)
    arch_rock(p, STONE, 15, 13, 11, 152)
    for k in range(60):  # 涙のしずく
        t = k / 59
        r = 4.6 * math.sin(math.pi * t ** 0.62)
        p.ball(8.5, 9 + 15 * t, -8.5 - 2 * t, max(0.5, r), blue, u=t)
    for i, x in enumerate((-8, -5, 5, 12)):
        for k in range(9):
            p.put(x + 0.6 * math.sin(k), 9 - k, -2.5 - abs(x) * 0.15, blue(x, k, i), False)
    headframe(p, -14, 5, 11, "spruce")
    for x, z, r in ((12, 7, 2.2), (15, 3, 2.8), (9, 11, 1.7)):
        heap(p, x, z, r, blue, 153)
    lamp(p, -6, 11)
    lamp(p, 6, 11)


def sulfur_mine(p):
    """硫黄の坑道: 黄色い棚田のような噴気の段と、煙を上げる口"""
    p.clear_trees(lambda x, z: math.hypot(x, z + 6) < 24)
    sul = mix((M + "yellow_terracotta", 3), (M + "yellow_concrete_powder", 2), (M + "honeycomb_block", 1), (M + "sandstone", 1), seed=161)
    arch_rock(p, DARK, 12, 12, 9, 162)
    for cx, cz, R in ((15, -3, 9), (-17, -9, 8)):
        g = p.gy(cx, cz)
        for lay in range(6):  # 縁の上がった皿を重ねる
            r = R * (1 - lay * 0.155)
            ox, oz = cx + 0.7 * lay * math.sin(lay), cz - 0.5 * lay
            y = g + lay * 1.0
            for a in range(-int(R) - 1, int(R) + 2):
                for b in range(-int(R) - 1, int(R) + 2):
                    d = math.hypot(a, b) + 1.4 * (vnoise(a + ox, lay, b + oz, 4, 163) - 0.5)
                    if d <= r and abs(ox + a) > 5:
                        for yy in range(min(int(y), p.gy(ox + a, oz + b) - 1), int(y) + (1 if d > r - 1.0 else 0)):
                            p.put(ox + a, yy, oz + b, sul(ox + a, yy, oz + b))
        p.ball(cx, g + 6, cz - 2.5, 1.8, DARK)
        p.put(cx, g + 7, cz - 2.5, M + "air")
        p.put(cx, g + 6, cz - 2.5, FIRE)
        p.put(cx, g + 5, cz - 2.5, M + "hay_block[axis=y]")
    headframe(p, -12, 8, 10, "dark_oak")
    for x, z, r in ((10, 11, 1.8), (-7, 14, 1.5)):
        heap(p, x, z, r, sul, 164)


def idol_mine(p):
    """灰像の坑道: 灰に胸まで埋まった大きな像。両の手を前の地面につき、坑夫の灯がならぶ"""
    p.clear_trees(lambda x, z: math.hypot(x, z + 10) < 22)
    ash = mix((M + "light_gray_concrete_powder", 2), (M + "andesite", 3), (M + "tuff", 3), (M + "stone", 1), seed=171)
    dk = one("black_concrete")
    gap = lambda x, y, z: abs(x) < 4.6 and y < 7 and z > -14  # noqa: E731
    p.blob(0, 4, -15, 16, 9, 8, ash, 0.15, 172, gap)  # 肩
    for y in range(9, 28):  # 頭: 面取りした四角、冠のように上が広がる
        t = (y - 9) / 19
        w = 5.0 + 1.6 * math.sin(math.pi * min(1, t * 1.25)) + (1.4 if t > 0.82 else 0)
        for x in range(-8, 9):
            for z in range(-22, -7):
                dx, dz = abs(x) / w, abs(z + 15) / (w * 0.9)
                if max(dx, dz, (dx + dz) * 0.68) <= 1:
                    p.put(x, y, z, ash(x, y, z, t))
    fz = -8
    for s in (-1, 1):
        for a in range(1, 5):  # 目: 閉じた長い線と眉、耳
            p.put(s * (a + 0.0), 19 + (a in (1, 4)) * 1, -9, dk())
            p.put(s * a, 22 - (a > 3), fz, ash(a, 22, 0))
            p.put(s * a, 21, fz, ash(a, 21, 0))
        p.tube([(s * 7, 22, -14), (s * 7.8, 16, -13), (s * 7, 13, -13)], 1.2, 0.9, ash)
        # 腕と手
        p.tube([(s * 14, 7, -14), (s * 18, 6, -5), (s * 13, p.gy(s * 13, 5) + 2, 5)], 3.4, 2.4, ash)
        for f in range(4):
            x = s * (9.5 + f * 2.1)
            p.tube([(x, p.gy(x, 6) + 2, 6), (x - s * 0.4, p.gy(x, 11) + 1.6, 9.5), (x - s * 0.5, p.gy(x, 12) - 1, 12)], 1.1, 0.8, ash)
    for k in range(15, 21):  # 鼻と口
        p.put(0, k, fz, ash(0, k, 0))
        if k < 18:
            p.put(0, k, fz + 1, ash(0, k, 1))
    for x in range(-2, 3):
        p.put(x, 13, -9, dk())
        p.put(x, 12, fz, ash(x, 12, 0))
    for i in range(12):
        x, z = (-1) ** i * (6 + (i // 2) * 0.5), 14 + (i // 2) * 1.4
        if not p.road(x, z):
            p.put(x, p.gy(x, z), z, M + "candle[candles=%d,lit=true,waterlogged=false]" % (1 + i % 4))


# ---------------------------------------------------------------- 塚 (部品は半径 12)
def seven_finger(p):
    """七つ指の塚: 塚をつかむように地面から出た大きな石の指が七本。二本は折れている"""
    p.clear_trees(lambda x, z: math.hypot(x, z) < 23)
    for i in range(7):
        a = math.radians(38 + i * 47.4)
        s, c = math.sin(a), math.cos(a)
        broken = i in (1, 5)
        R, H = 17.5, 15 + 4 * math.sin(i * 1.7)
        x, z = R * s, R * c
        g = p.gy(x, z)
        pts = [(x, g - 3, z), (x * 1.04, g + H * 0.42, z * 1.04), (x * 0.86, g + H * 0.86, z * 0.86), (x * 0.56, g + H * 0.92, z * 0.56)]
        if broken:
            pts = pts[:2]
            p.boulder(x * 1.3, z * 1.3, 2.0, STONE, 180 + i)
        p.tube(pts, 2.7, 2.1 if broken else 1.3, STONE)
        for q in pts[1:-1]:  # 節
            p.ball(*q, 2.75, STONE, 0.7)
        if not broken:  # 爪
            e = pts[-1]
            p.ball(e[0] * 0.95, e[1] + 0.9, e[2] * 0.95, 1.3, one("calcite"), 0.6)


def shepherd(p):
    """羊飼いの塚: 大きな羊飼いの杖の石と、まわりで草を食む白い石の羊たち。外に向いた黒い狼の岩"""
    p.clear_trees(lambda x, z: math.hypot(x, z) < 24)
    g = p.gy(-15, -6)
    p.tube([(-15, g - 2, -6), (-15, g + 14, -6), (-14.5, g + 19, -6), (-11, g + 21, -6), (-8, g + 18, -6), (-9, g + 15.5, -6)], 1.3, 0.9, STONE)
    white = mix((M + "calcite", 3), (M + "diorite", 2), (M + "white_wool", 2), seed=191)
    for i in range(9):
        a = 0.6 + i * 0.61
        x, z = (16 + 3 * (i % 3)) * math.sin(a), (16 + 3 * (i % 3)) * math.cos(a)
        if abs(x) < 5 and z > 0 or p.road(x, z, 2) or (x + 14) ** 2 + (z + 6) ** 2 < 16:
            continue
        h, dx, dz = p.gy(x, z), math.cos(a * 3), math.sin(a * 3)
        p.blob(x, h + 1.7, z, 1.9, 1.3, 1.6, white, 0.1, 192 + i)
        p.ball(x + dx * 2.2, h + (1.0 if i % 2 else 2.4), z + dz * 2.2, 0.9, one("black_terracotta"))
        for s, q in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
            p.put(x + s, h, z + q, M + "polished_blackstone_wall")
    x, z = 20, -12
    h = p.gy(x, z)
    p.tube([(x + 5, h + 1.2, z - 2), (x + 1, h + 3, z), (x - 2, h + 4.6, z + 1), (x - 4.6, h + 3.4, z + 2)], 2.0, 0.8, DEEP)
    for q in (0, 1.6):
        p.tube([(x - 1.6, h + 5, z + q), (x - 1.2, h + 7.6, z + q)], 0.6, 0.3, DEEP)
    for q in (-1, 2):
        p.tube([(x, h + 2, z + q), (x - 1, h - 1, z + q)], 0.9, 0.7, DEEP)
        p.tube([(x + 4, h + 1.4, z + q - 2), (x + 4, h - 1, z + q - 2)], 0.9, 0.7, DEEP)


def moss_barrow(p):
    """苔塚: 苔の岩が塚を抱き、根の橋がまたぐ。墓守の小さな灯"""
    p.clear_trees(lambda x, z: math.hypot(x, z) < 15 or (abs(x) < 11 and 0 < z < 26) or math.hypot(x, z) < 21)
    for i in range(9):
        a = 0.5 + i * 0.66
        x, z = 17 * math.sin(a), 17 * math.cos(a)
        if not (abs(x) < 5 and z > 0):
            g = p.gy(x, z)
            h = 5 + 6 * hash3(i, 0, 0, 201)
            p.tube([(x, g - 2, z), (x * 0.97, g + h, z * 0.97)], 2.3, 1.5, MOSSY)
            if i % 3 == 0:
                p.put(x * 0.97, g + h + 2, z * 0.97, LANTERN)
    root = mix((M + "oak_wood[axis=y]", 3), (M + "moss_block", 2), seed=202)
    p.tube([(-20, p.gy(-20, -6) - 2, -6), (-15, 6, -4), (-6, 12, -1), (6, 13, 1), (15, 8, 2), (21, p.gy(21, 5) - 2, 5)], 2.0, 1.2, root)
    p.tube([(-6, 12, -1), (0, 12, -8), (6, 7, -16), (8, p.gy(8, -20) - 1, -20)], 1.3, 0.8, root)
    for i in range(24):
        x = -15 + 30 * hash3(i, 1, 0, 203)
        y = 12.5 - 0.028 * x * x
        for k in range(2 + i % 4):
            p.put(x, y - 1 - k, 0.06 * x, M + "cave_vines[age=20,berries=%s]" % ("true" if k % 2 else "false") if k == 1 + i % 4 else M + "cave_vines_plant[berries=false]", False)


def windcut_barrow(p):
    """風切り塚: 風に削られた岩の刃が、みな同じ向き (北西) へなびく"""
    p.clear_trees(lambda x, z: math.hypot(x, z) < 23)
    for i in range(11):
        a = 0.45 + i * 0.55
        R = 17 + 3.5 * (i % 2)
        x, z = R * math.sin(a), R * math.cos(a)
        if abs(x) < 6 and z > 0:
            continue
        h, g = 8 + 9 * hash3(i, 2, 0, 211), p.gy(x, z)
        for k in range(int(h * 3) + 6):  # 平たい板が風下へ反る
            t = k / (h * 3 + 6)
            L = 3.4 * (1 - t) ** 0.7 + 0.4
            cx, cz = x - 7 * t * t, z - 7 * t * t
            for q in range(int(-L * 2), int(L * 2) + 1):
                for th in ((0,) if t > 0.6 else (-0.6, 0.6)):
                    p.put(cx + q * 0.35 + th, g - 2 + (h + 2) * t, cz + q * 0.35 - th, SNOWROCK(cx + q, k // 3, cz, t))


# ---------------------------------------------------------------- 集落 (部品は半径 15)
def yard(p, spots, wall, beam, roof, stone=STONE, crops=("wheat", "carrots"), kind="oak"):
    """集落の外まわり: 納屋・小屋・畑を、地面のなだらかな所へ"""
    n = 0
    for i, (what, x, z) in enumerate(spots):
        if what == "hut":
            n += bool(hut(p, x, z, 2 + i % 2, 3, wall, beam, roof, 3, "south" if z < 0 else "west" if x > 0 else "east", stone))
        elif what == "field":
            field(p, x, z, 4, 4 + i % 2, crops[i % 2], kind)
    return n


def pigeon(p):
    """鳩笛の集落: 高い鳩の塔。丸い巣穴が並び、上の棚から棒が出る"""
    p.clear_trees(lambda x, z: math.hypot(x, z) < 20 or math.hypot(x + 21, z + 9) < 9)
    x0, z0 = -21, -9
    g = p.gy(x0, z0)
    w = mix((M + "white_terracotta", 3), (M + "calcite", 2), (M + "smooth_sandstone", 1), seed=221)
    for y in range(-4, 24):
        r = 4.6 if y < 2 else 3.8 if y < 19 else 4.8 if y < 20 else 3.8
        for a in range(-5, 6):
            for b in range(-5, 6):
                d = math.hypot(a, b)
                if d <= r + 0.2:
                    ang = int(round((math.atan2(b, a) + math.pi) * 8 / math.pi))
                    hole = y > 5 and y % 3 == 0 and ang % 2 == 0 and d > r - 1.0 and y < 19
                    inner = d < r - 1.1 and y >= 0 and y < 23
                    p.put(x0 + a, g + y, z0 + b, M + "air" if inner else M + "black_concrete" if hole else (STONE if y < 2 else w)(a, y, b))
                    if hole:
                        p.put(x0 + a * 1.27, g + y - 1, z0 + b * 1.27, M + "spruce_slab[type=top,waterlogged=false]", False)
    for k in range(8):
        r = 5.6 - k * 0.72
        for a in range(-6, 7):
            for b in range(-6, 7):
                if r - 1.6 < math.hypot(a, b) <= r:
                    p.put(x0 + a, g + 24 + k, z0 + b, M + ("dark_oak_planks" if (a + b + k) % 5 else "spruce_planks"))
    p.put(x0, g + 32, z0, M + "lightning_rod[facing=up,powered=false,waterlogged=false]")
    for k in range(2):
        p.put(x0, g + k, z0 + 4, M + "air")
        p.put(x0, g + k, z0 + 3, M + "air")
    yard(p, [("hut", 21, -8), ("field", 22, 8), ("field", -22, 9), ("hut", 6, -21)], M + "oak_planks", log("oak"), "spruce")


def three_roofs(p):
    """三つ屋根: 一本の大きな木と、その下のぶらんこ・井戸・畑"""
    p.clear_trees(lambda x, z: math.hypot(x, z) < 19 or math.hypot(x + 21, z + 7) < 11)
    x, z = -21, -7
    g = p.gy(x, z)
    wood, leaf = one("oak_wood[axis=y]"), mix((M + "oak_leaves[distance=1,persistent=true,waterlogged=false]", 4), (M + "azalea_leaves[distance=1,persistent=true,waterlogged=false]", 1), seed=231)
    p.tube([(x, g - 2, z), (x + 0.8, g + 7, z), (x - 0.6, g + 14, z)], 2.2, 1.2, wood)
    for i in range(6):
        a = i * 1.05
        p.tube([(x, g - 1, z), (x + 4 * math.sin(a), p.gy(x + 4 * math.sin(a), z + 4 * math.cos(a)) - 0.4, z + 4 * math.cos(a))], 1.2, 0.5, wood)
        e = (x + 7 * math.sin(a + 0.4), g + 13 + 2.5 * math.sin(i * 2), z + 7 * math.cos(a + 0.4))
        p.tube([(x, g + 8 + i * 0.8, z), e], 1.0, 0.6, wood)
        p.blob(e[0], e[1] + 1, e[2], 4.2, 2.6, 4.2, leaf, 0.5, 232 + i, over=False)
    p.blob(x, g + 18, z, 5.2, 3.4, 5.2, leaf, 0.5, 239, over=False)
    for k in range(6):
        for q in (0, 2):
            p.put(x + 5, g + 10 - k, z + 1 + q, CHAIN)
    for q in range(3):
        p.put(x + 5, g + 4, z + 1 + q, M + "oak_slab[type=bottom,waterlogged=false]")
    yard(p, [("field", 22, -5), ("hut", 20, 11), ("field", -20, 13), ("hut", 3, -21)], M + "oak_planks", log("oak"), "dark_oak")


def jawbone(p):
    """顎骨の集落: 入口に、あごの骨を立てた大きな門。歯がならぶ"""
    p.clear_trees(lambda x, z: math.hypot(x, z) < 18 or (abs(x) < 16 and 0 < z < 32) or math.hypot(x, z) < 21)
    for s in (-1, 1):
        g = p.gy(s * 9, 20)
        pts = [(s * 8, g - 3, 21), (s * 11.5, g + 8, 20), (s * 9, g + 18, 19), (s * 2.5, g + 25, 18)]
        p.tube(pts, 2.6, 1.1, BONE)
        for k in range(8):
            t = 0.18 + k * 0.1
            x = s * (8 + 9.5 * math.sin(t * 2.6) * (1 - t * 0.55) - 7 * t * t)
            y = g + 27 * t - 2
            p.tube([(x, y, 20 - 2 * t), (x - s * 2.8, y + 0.8, 20 - 2 * t)], 0.8, 0.3, BONE)
    for k in range(4):
        p.put(0, p.gy(0, 20) + 22 - k, 18, CHAIN)
    p.put(0, p.gy(0, 20) + 18, 18, M + "bell[attachment=ceiling,facing=north,powered=false]")
    yard(p, [("hut", -21, -5), ("hut", 21, -8), ("field", 22, 7), ("hut", -8, -22)], M + "spruce_planks", log("spruce"), "spruce", kind="spruce", crops=("beetroots", "potatoes"))


def boat(p, x, z, kind="spruce"):
    """砂に引き上げた小舟"""
    g = p.gy(x, z)
    for b in range(-4, 5):
        w = 1.6 * math.sqrt(max(0, 1 - (b / 4.8) ** 2))
        lift = 1 if abs(b) == 4 else 0
        for a in (-1, 0, 1):
            if abs(a) <= w + 0.2:
                p.put(x + a, g + lift, z + b, M + kind + "_planks")
        for s in (-1, 1):
            if abs(b) < 4:
                p.put(x + s * 2, g + 1, z + b, f"{M}{kind}_slab[type=bottom,waterlogged=false]")
                p.put(x + s, g + 1, z + b, M + "air")


def net_rack(p, x, z):
    lo, hi = p.span(x, z, 4, 1)
    if hi - lo > 2:
        return
    for a in range(-4, 5):
        for k in range(4):
            if a % 4 == 0:
                p.put(x + a, hi + k - (k == 0) * 0, z, M + "spruce_fence")
            elif k == 3:
                p.put(x + a, hi + 3, z, f"{M}stripped_spruce_log[axis=x]")
            elif hash3(a, k, x, 241) < 0.75:
                p.put(x + a, hi + k, z, M + "cobweb" if False else M + "brown_stained_glass_pane")
        p.put(x + a, hi - 1, z, STONE(a, 0, z)) if a % 4 == 0 else None


def strand(p):
    """浜の三軒: 引き上げた舟、網干し、潮を告げる灯の柱"""
    p.clear_trees(lambda x, z: math.hypot(x, z) < 20)
    for x, z in ((-20, 6), (-20, -8), (21, -10)):
        boat(p, x, z)
    net_rack(p, 21, 8)
    net_rack(p, 22, 13)
    x, z = -9, 21
    g = p.gy(x, z)
    p.boulder(x, z, 3, mix((M + "sandstone", 3), (M + "calcite", 2), seed=242), 243)
    for k in range(12):
        p.put(x, g + k, z, log("stripped_spruce") if k < 11 else M + "sea_lantern")
    for d, (a, b) in enumerate(((1, 0), (-1, 0), (0, 1), (0, -1))):
        p.put(x + a, g + 10, z + b, M + "spruce_fence")
        p.put(x + a, g + 9, z + b, HANG)
    yard(p, [("hut", 5, -22), ("hut", -21, 17)], M + "stripped_birch_log[axis=y]", log("spruce"), "spruce", mix((M + "sandstone", 3), (M + "smooth_sandstone", 1), seed=244))


def shellroad(p):
    """貝の道の集落: 入口の両わきに立つ大きなほたて貝と、白い貝の道"""
    p.clear_trees(lambda x, z: math.hypot(x, z) < 20 or (abs(x) < 16 and 0 < z < 26))
    for s in (-1, 1):
        x0, g = s * 11, p.gy(s * 11, 20)
        for i in range(-34, 35):  # 扇: 放射のすじ
            a = i * 0.036
            for r in range(2, 25):
                R = r * 0.5
                edge = 11.6 + 0.8 * math.cos(i * 0.9)
                if R < edge:
                    m = "smooth_quartz" if (i + 34) // 5 % 2 else "pink_terracotta" if R < 8.5 else "white_terracotta"
                    p.put(x0 + s * 0 + R * math.sin(a) * 0.95, g - 1 + R * math.cos(a), 20 - 0.028 * R * R + (0.6 if m == "smooth_quartz" else 0), M + m)
        p.ball(x0, g, 20, 2, one("calcite"))
    for z in range(16, 32):
        for x in range(-2, 3):
            if hash3(x, 0, z, 251) < 0.6:
                p.paint(x, z, M + ("calcite" if hash3(x, 1, z, 251) < 0.6 else "smooth_quartz"))
    boat(p, -21, -4)
    net_rack(p, 21, -9)
    yard(p, [("hut", -20, 10), ("hut", 4, -22), ("hut", 22, 6)], M + "stripped_birch_log[axis=y]", log("spruce"), "spruce", mix((M + "sandstone", 3), (M + "smooth_sandstone", 1), seed=252))


def kite(p):
    """凧揚げの里: 高い柱から綱でつないだ大きな凧が三つ、空に上がる"""
    p.clear_trees(lambda x, z: math.hypot(x, z) < 20)
    for i, (x, z, kx, ky, kz, c1, c2, sz) in enumerate(((-20, -4, -31, 34, -14, "red_wool", "white_wool", 6), (20, 2, 30, 27, -8, "yellow_wool", "orange_wool", 5), (4, -21, 3, 42, -34, "light_blue_wool", "white_wool", 7))):
        g = p.gy(x, z)
        for k in range(9):
            p.put(x, g + k, z, log("spruce"))
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            p.put(x + a, g, z + b, M + "cobblestone_wall")
        n = 60
        for k in range(n):  # たるんだ綱
            t = k / (n - 1)
            p.put(x + (kx - x) * t, g + 8 + (ky - 8) * t - 5 * math.sin(math.pi * t) * (1 - t * 0.3), z + (kz - z) * t, M + "spruce_fence" if k % 2 else M + "chain[axis=y,waterlogged=false]", False)
        for a in range(-sz, sz + 1):  # 菱形の凧。上が短く下が長い。骨は十字
            for b in range(-int(sz * 1.5), sz + 1):
                w = sz * (1 - b / sz) if b > 0 else sz * (1 + b / (sz * 1.5))
                if abs(a) <= w * 0.9:
                    s = log("stripped_spruce", "y") if a == 0 else log("stripped_spruce", "x") if b == 0 else M + (c1 if (a > 0) == (b > 0) else c2)
                    p.put(kx + a, g + ky + b * 0.9, kz - 0.35 * b, s)
        for k in range(10):  # しっぽ
            q = -sz * 1.5 - k
            p.put(kx + 1.6 * math.sin(k * 0.8), g + ky + q * 0.9, kz + 0.5 * sz + 0.2 * k, M + (c1 if k % 3 else c2))
    yard(p, [("hut", -21, 10), ("hut", 21, -11), ("field", 20, 13)], M + "spruce_planks", log("spruce"), "deepslate_tile", DEEP, kind="spruce", crops=("beetroots", "potatoes"))


def charcoal(p):
    """炭焼きの里: 土をかぶせた丸い窯が三つ煙を上げ、薪の山がならぶ"""
    p.clear_trees(lambda x, z: math.hypot(x, z) < 20)
    clay = mix((M + "packed_mud", 3), (M + "coarse_dirt", 2), (M + "brown_terracotta", 2), (M + "gray_terracotta", 1), seed=261)
    for i, (x, z) in enumerate(((-22, -7), (-21, 8), (22, -4))):
        if p.road(x, z, 4):
            continue
        g = min(p.span(x, z, 4, 4))
        p.blob(x, g + 1, z, 5.6, 6.6, 5.6, clay, 0.08, 262 + i)
        s = 1 if x < 0 else -1
        for k in range(3):
            for b in (-1, 0, 1):
                for a in range(3, 7):
                    p.put(x + s * a, p.gy(x + s * 6, z) + k, z + b, M + "air" if k < 2 or b == 0 else clay(a, k, b))
        p.put(x + s * 3, p.gy(x + s * 6, z), z, M + "magma_block")
        for k in range(3):
            p.put(x, g + 7 + k, z, M + "air" if k < 0 else M + "mud_brick_wall")
        p.put(x, g + 7, z, M + "hay_block[axis=y]")
        p.put(x, g + 8, z, FIRE)
        p.put(x, g + 9, z, M + "air")
    for x, z, n in ((-14, 18, 5), (15, 17, 6), (19, 11, 4), (-7, -21, 6)):  # 薪の山
        if not p.road(x, z, 3):
            lo, hi = p.span(x, z, 3, 2)
            for k in range(4):
                for a in range(-(n // 2) + k, n // 2 - k + 1):
                    for b in range(-2, 3):
                        p.put(x + a, hi + k, z + b, log("dark_oak" if hash3(a, k, x, 263) < 0.7 else "stripped_dark_oak", "z"))
                        if k == 0:
                            p.foot(x + a, z + b, hi, one("coarse_dirt"))
    yard(p, [("hut", 10, -22)], M + "dark_oak_planks", log("dark_oak"), "blackstone", DARK)


def blacktile(p):
    """黒瓦の集落: 地面から生えた大きな黒い鱗が、里を守る垣になる。ふちが赤く光る"""
    p.clear_trees(lambda x, z: math.hypot(x, z) < 26)
    for i in range(13):
        a = 0.42 + i * 0.45
        s, c = math.sin(a), math.cos(a)
        x, z = 22 * s, 22 * c
        if abs(x) < 7 and z > 0 or p.road(x, z, 3):
            continue
        g, h = p.gy(x, z), 8 + 5 * hash3(i, 0, 0, 271)
        for k in range(int(h * 1.5) + 3):  # うろこ: 下が広く、先が丸い。外へ反る
            t = k / (h * 1.5 + 3)
            w = 4.2 * math.sqrt(max(0, 1 - max(0, (t - 0.45) / 0.55) ** 2))
            for q in range(int(-w * 2), int(w * 2) + 1):
                out = 1 + 0.18 * t * t + 0.004 * q * q * 0.25
                e = abs(q) > w * 2 - 1.6 or t > 0.93
                for d in (0, 0.8):
                    p.put(x * out + c * q * 0.5 + s * d, g - 2 + h * t, z * out - s * q * 0.5 + c * d,
                          M + ("magma_block" if hash3(i, k // 2, q // 2, 272) < 0.35 else "polished_blackstone") if e else M + ("deepslate_tiles" if (k + abs(q) // 2) % 4 else "blackstone"))
    yard(p, [("hut", 3, -19)], M + "dark_oak_planks", log("dark_oak"), "deepslate_tile", DARK)


# ---------------------------------------------------------------- 僧院と砦 (部品は半径 13)
def hushed(p):
    """祈り止めの僧院: 鎖で縛られ、土に半分沈んだ大きな鐘"""
    p.clear_trees(lambda x, z: math.hypot(x, z) < 17 or math.hypot(x + 22, z + 4) < 12)
    x0, z0 = -22, -4
    g = p.gy(x0, z0)
    br = mix((M + "oxidized_copper", 2), (M + "weathered_copper", 3), (M + "exposed_copper", 2), (M + "bronze", 0) if False else (M + "waxed_weathered_cut_copper", 1), seed=281)
    tilt = 0.32
    for k in range(-6, 70):
        t = k / 5.0
        r = 6.4 if t < 1.2 else 5.4 - 0.06 * t if t < 9 else 5.0 * math.sqrt(max(0, 1 - ((t - 9) / 5) ** 2))
        for i in range(48):
            a = i * math.pi / 24
            X, Z = r * math.cos(a), r * math.sin(a)
            y = t * math.cos(tilt) - X * math.sin(tilt)
            band = 2.0 < t < 2.6 or 7.6 < t < 8.2
            p.put(x0 + X * math.cos(tilt) + t * math.sin(tilt), g + y - 1.5, z0 + Z, M + "cut_copper" if band else br(X, y, Z))
    p.tube([(x0 + 4.4, g + 12, z0 - 1.6), (x0 + 5.6, g + 14.4, z0), (x0 + 4.8, g + 12, z0 + 1.6)], 0.8, 0.8, br)
    for s in (-1, 1):  # 四方の杭と太い鎖
        for e in (-1, 1):
            x, z = x0 + s * 10, z0 + e * 9
            h = p.gy(x, z)
            for k in range(-1, 6):
                for a, b in ((0, 0), (1, 0), (0, 1), (1, 1)):
                    p.put(x + a, h + k, z + b, M + "stone_bricks" if k < 5 else M + "stone_brick_slab[type=bottom,waterlogged=false]")
            n = 26
            for k in range(n):
                t = k / n
                p.put(x + (x0 + 3 - x) * t, h + 4 + (g + 11 - h - 4) * t - 1.6 * math.sin(math.pi * t), z + (z0 - z) * t, M + ("iron_block" if k % 3 == 0 else "iron_bars"), False)
    for x, z in ((-7, 19), (7, 19)):
        lamp(p, x, z)


def scriptorium(p):
    """写本の僧院: 立ち並ぶ白い石のページ。巨神の名が刻まれ、最後の一枚だけが白いまま"""
    p.clear_trees(lambda x, z: math.hypot(x, z) < 23)
    for i in range(7):
        a = math.radians(70 + i * 37)
        x, z = 19 * math.sin(a), 19 * math.cos(a)
        if p.road(x, z, 3):
            continue
        g, h = p.gy(x, z), 13 + 2 * (i % 3)
        c, s = math.cos(a), math.sin(a)
        for q in range(-9, 10):
            for k in range(-3, h * 2):
                bow = 0.9 * math.sin((q + 9) / 18 * math.pi)  # 紙のように反る
                u, y = q * 0.5, k * 0.5
                if y > h - 0.8 * hash3(q // 3, i, 0, 291):
                    continue
                line = i < 6 and 2 < y < h - 2 and k % 4 == 0 and abs(q) < 8 - 3 * hash3(k, i, 0, 292) and hash3(q // 2, k, i, 293) < 0.85
                for d in (0, 0.9):
                    p.put(x + c * u - s * (bow + d - 0.5) * -1, g + y, z - s * u + c * (bow + d - 0.5), M + ("gray_terracotta" if line and d == 0 else "calcite" if (k // 6 + i) % 3 else "smooth_quartz"))
    for x, z in ((-7, 19), (7, 19)):
        lamp(p, x, z)


def one_night(p):
    """一夜砦: 空から落ちた火の石。えぐれた輪と、赤く割れた大きな岩が三つ"""
    p.clear_trees(lambda x, z: math.hypot(x, z) < 22)
    hot = lambda x, y, z, t=0.5: M + "magma_block" if abs(vnoise(x, y, z, 4.5, 301) - 0.5) < 0.045 else DARK(x, y, z)  # noqa: E731
    for i, (x, z, r) in enumerate(((-20, -9, 5.0), (20, -14, 3.6), (19, 9, 2.8))):
        if p.road(x, z, 4):
            continue
        g = p.gy(x, z)
        for k in range(56):
            a = k * math.pi / 28
            R = r * 1.75 * (0.95 + 0.12 * math.sin(a * 3 + i))
            X, Z = x + R * math.sin(a), z + R * math.cos(a)
            p.ball(X, p.gy(X, Z) - 0.2, Z, 1.3 + 0.9 * hash3(k, i, 0, 302), DARK, 0.8)
        p.blob(x, g + r * 0.55, z, r, r * 0.95, r * 0.9, hot, 0.3, 303 + i)
        for k in range(7):  # 後ろに飛んだ跡のとげ
            a = 2.4 + k * 0.45
            p.tube([(x + r * math.sin(a) * 0.7, g + r * 0.8, z + r * math.cos(a) * 0.7), (x + r * 1.7 * math.sin(a), g + r * (1.1 + 0.8 * hash3(k, i, 1, 304)), z + r * 1.7 * math.cos(a))], 1.1, 0.3, DARK)


def ashwatch(p):
    """灰見砦: 焼け焦げた高い物見の塔。上は傾いて折れ、灯だけが残る"""
    p.clear_trees(lambda x, z: math.hypot(x, z) < 18 or math.hypot(x - 21, z + 6) < 9)
    x0, z0 = 21, -6
    g = p.gy(x0, z0)
    for a in (-1, 1):
        for b in (-1, 1):
            p.tube([(x0 + a * 5, p.gy(x0 + a * 5, z0 + b * 5) - 2, z0 + b * 5), (x0 + a * 2.4, g + 15, z0 + b * 2.4), (x0 + a * 2.6 + 1.2, g + 24, z0 + b * 2.6)], 0.9, 0.8, lambda x, y, z, t=0: M + "coal_block" if vnoise(x, y, z, 3, 311) > 0.62 else log("dark_oak"))
    for lev, r in ((8, 4), (15, 4), (23, 5)):
        for a in range(-r, r + 1):
            for b in range(-r, r + 1):
                if hash3(a // 2, lev, b // 2, 312) > (0.12 if lev < 20 else 0.2):
                    p.put(x0 + a + (1 if lev > 20 else 0), g + lev, z0 + b, M + ("dark_oak_planks" if hash3(a, lev, b, 313) < 0.6 else "blackstone"))
                    if max(abs(a), abs(b)) == r and hash3(a, lev, b, 314) < 0.75:
                        p.put(x0 + a + (1 if lev > 20 else 0), g + lev + 1, z0 + b, M + "dark_oak_fence")
    for k in range(-1, 24):
        p.put(x0 + (1 if k > 19 else 0), g + k, z0, log("dark_oak"))
        p.put(x0 + (1 if k > 19 else 0), g + k, z0 + 1, M + "ladder[facing=south,waterlogged=false]")
    p.put(x0 + 1, g + 24, z0, M + "polished_blackstone_bricks")
    p.put(x0 + 1, g + 25, z0, FIRE)
    for i in range(6):  # 焼けた杭の列
        x, z = -19 + 1.0 * math.sin(i), -10 + i * 4
        if not p.road(x, z, 1):
            h = p.gy(x, z)
            p.tube([(x, h - 1, z), (x - 1.5, h + 4 + 2 * hash3(i, 3, 0, 315), z)], 0.8, 0.5, one("coal_block"))


def south_cinder(p):
    """南の焼け砦: 余燼の巨神の爪が、砦のうしろの地面を割って出ている"""
    p.clear_trees(lambda x, z: math.hypot(x, z) < 24)
    claw = lambda x, y, z, t=0.5: M + "magma_block" if vnoise(x, y, z, 4, 321) > 0.70 and t < 0.75 else mix((M + "obsidian", 1), (M + "blackstone", 3), (M + "polished_blackstone", 2), seed=322)(x, y, z)  # noqa: E731
    for i, a in enumerate((-1.15, -0.45, 0.25, 0.95)):
        s, c = math.sin(a), -math.cos(a)
        h = 21 - 3 * abs(i - 1.5)
        x, z = 20 * s, 20 * c
        g = p.gy(x, z)
        p.tube([(x, g - 4, z), (x * 1.12, g + h * 0.5, z * 1.12), (x * 0.92, g + h * 0.95, z * 0.92), (x * 0.5, g + h * 0.86, z * 0.5)], 3.6, 0.5, claw)
        for k in range(18):
            b = k * math.pi / 9
            X, Z = x + 4.6 * math.sin(b), z + 4.6 * math.cos(b)
            if hash3(k, i, 0, 323) < 0.8 and math.hypot(X, Z) > 15:
                p.ball(X, p.gy(X, Z), Z, 1.2 + hash3(k, i, 1, 323), DARK, 0.8)


def furnaceguard(p):
    """炉番の砦: 大きな丸い炉。口が赤く光り、太い煙突が立つ"""
    p.clear_trees(lambda x, z: math.hypot(x, z) < 18 or math.hypot(x + 22, z + 5) < 11)
    x0, z0 = -22, -5
    g = min(p.span(x0, z0, 6, 6))
    br = mix((M + "bricks", 3), (M + "polished_blackstone_bricks", 3), (M + "mud_bricks", 1), seed=331)
    for y in range(-2, 13):
        r = 7.2 * math.sqrt(max(0, 1 - max(0, (y - 5) / 9) ** 2))
        for a in range(-8, 9):
            for b in range(-8, 9):
                d = math.hypot(a, b)
                if d <= r and not (d < r - 1.7 and y > 0):
                    band = y in (1, 6)
                    p.put(x0 + a, g + y, z0 + b, M + "polished_blackstone" if band else br(a, y, b))
    for y in range(1, 7):  # 口 (砦の側 = +x)
        for b in range(-3, 4):
            if math.hypot(b, max(0, y - 3)) < 3.2:
                for a in range(4, 9):
                    p.put(x0 + a, g + y, z0 + b, M + "air")
                p.put(x0 + 4, g + y, z0 + b, M + ("magma_block" if hash3(y, b, 0, 332) < 0.6 else "shroomlight"))
        for b in (-4, 4):
            p.put(x0 + 7, g + y, z0 + b * (1 if y < 5 else 0.8), M + "chiseled_polished_blackstone")
    for k in range(20):
        r = 2.9 - 0.05 * k + (0.6 if k > 17 else 0)
        for a in range(-4, 5):
            for b in range(-4, 5):
                if r - 1.3 < math.hypot(a, b) <= r:
                    p.put(x0 + a - 1, g + 10 + k, z0 + b, br(a, k, b))
    p.put(x0 - 1, g + 12, z0, FIRE)
    for x, z, r in ((-11, 20, 2.2), (17, 13, 2.0), (20, 6, 2.6)):
        heap(p, x, z, r, mix((M + "coal_block", 3), (M + "blackstone", 2), (M + "coarse_dirt", 1), seed=333), 334)


PIECES = {
    "drip_cave": (drip_cave, 26), "foxfire_cave": (foxfire_cave, 28), "whale_nostril": (whale_nostril, 38), "rumble_cave": (rumble_cave, 34),
    "bluestone_mine": (bluestone_mine, 30), "sulfur_mine": (sulfur_mine, 34), "idol_mine": (idol_mine, 34),
    "seven_finger_barrow": (seven_finger, 32), "shepherd_barrow": (shepherd, 32), "moss_barrow": (moss_barrow, 32), "windcut_barrow": (windcut_barrow, 34),
    "pigeon_hamlet": (pigeon, 36), "three_roofs": (three_roofs, 36), "jawbone_hamlet": (jawbone, 36), "strand_three": (strand, 34), "shellroad_hamlet": (shellroad, 36),
    "kite_hamlet": (kite, 48), "charcoal_hamlet": (charcoal, 34), "blacktile_hamlet": (blacktile, 36),
    "hushed_abbey": (hushed, 38), "scriptorium": (scriptorium, 32),
    "one_night_fort": (one_night, 34), "ashwatch_fort": (ashwatch, 34), "south_cinder_fort": (south_cinder, 34), "furnaceguard_fort": (furnaceguard, 36),
}
