# -*- coding: utf-8 -*-
"""大きいダンジョン 8 つの道中 (層 1・2) の石の貼り方と、大広間・中ボスの間の建物。

  build_dungeons.py・dungeons_more.py・dungeons_deep.py・dungeons_deep2.py が呼ぶ
使い方: 彫る前に SHAPE[層] (形)、塗ったあとに DRESS[層] (柱・骨・灯り)。どちらも印の座標は動かさない
石の貼り方: 一マスごとに石を変えない。洞は横の層と大きな斑、建物は積み石 (dungeon_arch.rock / masonry)
"""
import math

import numpy as np

from dungeon_arch import CHAIN_Y, FALL, LAVA_FALL, WATER, M, blend, bulb, masonry, rock, spread
from dungeon_kit import hsh, lantern, slab, stair, vnoise


# ====================================================================== 石の貼り方
def _clump(base, kinds, cut=0.80):
    """base の壁・天井に、まとまった塊 (骨・晶・海晶) を混ぜる。kinds = 塊の外から芯への石"""
    def wrap(f):
        def g(x, y, z, band, fossil):
            if fossil > cut:
                return M + kinds[min(len(kinds) - 1, int((fossil - cut) / 0.05))]
            return f(x, y, z, band, fossil)
        return g
    return {"wall": wrap(base["wall"]), "floor": base["floor"], "ceil": wrap(base["ceil"])}


def bone(seed):
    return _clump(rock(["tuff", "stone", "andesite", "stone"], ["coarse_dirt", "packed_mud", "coarse_dirt", "gravel", "stone"], ["deepslate", "tuff", "stone"],
                       layers=(9, "packed_mud"), seed=seed % 97), ["calcite", "bone_block[axis=y]"], 0.80)


def tide(seed):
    base = rock(["tuff", "stone", "calcite", "diorite", "calcite"], ["sand", "sandstone", "sand", "smooth_sandstone", "gravel"], ["prismarine", "stone", "tuff"], layers=(7, "prismarine_bricks"), seed=seed % 97)
    return _clump(base, ["prismarine", "dark_prismarine", "dark_prismarine", "sea_lantern"], 0.80)


def storm(seed):
    base = rock(["deepslate", "smooth_basalt", "tuff", "deepslate"], ["polished_deepslate", "cobbled_deepslate", "tuff", "calcite"], ["deepslate", "smooth_basalt"], layers=(8, "polished_deepslate"), seed=seed % 97)
    return _clump(base, ["smooth_basalt", "calcite", "amethyst_block"], 0.74)


def ember(seed):
    base = rock(["blackstone", "basalt[axis=y]", "smooth_basalt", "tuff"], ["smooth_basalt", "tuff", "blackstone", "smooth_basalt"], ["basalt[axis=y]", "blackstone"], layers=(8, "polished_basalt[axis=y]"), seed=seed % 97)

    return base


def fort(seed):
    base = rock(["stone", "tuff", "andesite", "stone"], ["grass_block[snowy=false]", "coarse_dirt", "grass_block[snowy=false]", "podzol[snowy=false]", "gravel"], ["deepslate", "stone", "tuff"], layers=(9, "mossy_cobblestone"), seed=seed % 97)
    return _clump(base, ["moss_block"], 0.80)


def ice(seed):
    def wall(x, y, z, band, fossil):
        v = 0.5 + 0.28 * math.sin((x + z) * 0.55 + band * 5) + 0.22 * math.sin((x - z) * 0.31 + fossil * 4)     # 縦のひだ
        return blend(["blue_ice", "packed_ice", "packed_ice", "snow_block"], max(0, min(0.99, v)), x, y // 4, z, 3, 0.12)

    def floor(x, y, z, band, fossil):
        return blend(["blue_ice", "packed_ice", "snow_block", "snow_block"], spread(band), x, y, z, 5, 0.12)

    def ceil(x, y, z, band, fossil):
        return blend(["packed_ice", "blue_ice", "snow_block"], spread(fossil), x, y, z, 6, 0.12)
    return {"wall": wall, "floor": floor, "ceil": ceil}


def built(natural, zones):
    """zones = [(x0, x1, y0, y1, z0, z1, 建物の貼り方)] の中は建物、外は洞の岩"""
    def pick(kind):
        def g(x, y, z, band, fossil):
            for (x0, x1, y0, y1, z0, z1, th) in zones:
                if x0 <= x <= x1 and y0 <= y <= y1 and z0 <= z <= z1:
                    return th[kind](x, y, z, band, fossil)
            return natural[kind](x, y, z, band, fossil)
        return g
    return {k: pick(k) for k in ("wall", "floor", "ceil")}


def quartz_hall(grid=6):
    def floor(x, y, z, b, f):
        return M + ("dark_prismarine" if x % grid == 0 or z % grid == 0 else "prismarine_bricks" if (x // grid + z // grid) % 2 else "smooth_quartz")
    return masonry([(2, "smooth_quartz"), (1, "prismarine_bricks"), (3, "calcite")], floor,
                   lambda x, y, z, b, f: M + ("dark_prismarine" if z % 5 == 0 else "prismarine_bricks"), plinth="dark_prismarine", worn="prismarine", wear=0.08)


def fort_hall():
    def floor(x, y, z, b, f):
        return M + ("polished_andesite" if (x + z) % 6 == 0 or (x - z) % 6 == 0 else "stone_bricks" if hsh(x // 2, 1, z // 2, 3) < 0.8 else "cracked_stone_bricks")
    return masonry([(4, "stone_bricks"), (1, "polished_andesite"), (2, "stone_bricks")], floor,
                   lambda x, y, z, b, f: M + ("spruce_planks" if z % 6 else "stripped_spruce_log[axis=x]"), plinth="cobblestone", worn="mossy_stone_bricks", wear=0.12)


def forge_hall():
    def floor(x, y, z, b, f):
        return M + ("polished_blackstone_bricks" if x % 6 == 0 or z % 6 == 0 else blend(["polished_blackstone", "smooth_basalt", "blackstone"], spread(b), x, y, z, 5)[10:])
    return masonry([(3, "polished_blackstone_bricks"), (1, "polished_blackstone"), (2, "blackstone")], floor,
                   lambda x, y, z, b, f: M + ("polished_basalt[axis=x]" if z % 5 == 0 else "deepslate_tiles"), plinth="chiseled_polished_blackstone",
                   worn="cracked_polished_blackstone_bricks", wear=0.10)


def copper_hall():
    def floor(x, y, z, b, f):
        return M + ("waxed_cut_copper" if x % 6 == 0 or z % 6 == 0 else "polished_deepslate" if (x // 6 + z // 6) % 2 else "deepslate_tiles")
    return masonry([(3, "deepslate_bricks"), (1, "waxed_oxidized_cut_copper"), (2, "polished_deepslate")], floor,
                   lambda x, y, z, b, f: M + ("waxed_oxidized_copper" if x % 6 == 0 or z % 6 == 0 else "deepslate_tiles"), plinth="waxed_weathered_cut_copper",
                   worn="cracked_deepslate_bricks", wear=0.08)


# ====================================================================== 部品
def ring_columns(cv, cx, cz, r, n, y0, h, shaft, base, cap, turn=0.0, lamp=None, skip=2.6):
    """円く並ぶ柱。道 (x = cx の前後) はあける"""
    for k in range(n):
        a = turn + 2 * math.pi * k / n
        x, z = int(round(cx + r * math.cos(a))), int(round(cz + r * math.sin(a)))
        if abs(x - cx) < skip + 1.5:
            continue
        cv.column(x, z, y0, h, shaft, base, cap)
        if lamp:
            q = (int(round(cx + (r - 2) * math.cos(a))), y0 + h - 3, int(round(cz + (r - 2) * math.sin(a))))
            cv.putif_air(*q, lamp)


def wall_columns(cv, xs, zs, y0, shaft, base, cap, depth=1):
    """壁に付いた柱 (床から天井まで)"""
    for z in zs:
        for x in xs:
            s = 1 if x > 0 else -1
            y = y0
            while cv.is_air(x, y, z):
                st = base if y == y0 else shaft
                for d in range(depth):
                    cv.put(x - s * d, y, z, M + st)
                    cv.put(x - s * d, y, z + 1, M + st)
                y += 1
                if y > y0 + 24:
                    break
            for d in range(depth + 1):
                for dz in (-1, 0, 1, 2):
                    if cv.is_air(x - s * d, y - 1, z + dz) or d < depth:
                        cv.put(x - s * d, y - 1, z + dz, M + cap)


def hang(cv, pts, y0, soul=False, link=2):
    for (x, z) in pts:
        if cv.is_air(x, y0 + 1, z):
            cv.drop(x, z, cv.ceil_y(x, z, y0 + 1) - 1, link, lantern(True, soul))


# ====================================================================== 形 (彫る前)
def tide2(cv):
    cv.drum(0, 48, 10.8, 0, 6, 8, 10, 0.3)


def storm2(cv):
    cv.cut(-13, 13, 0, 8, 38, 58)
    cv.vault(-13, 13, 38, 58, 8, 0, 4)


def molten2(cv):
    cv.vault(-12, 12, 38, 58, 0, 6, 7)


def fort2(cv):
    cv.cut(-13, 13, 0, 8, 21, 51)
    cv.carve(lambda X, Y, Z: Y <= 8 + 6 - np.abs(X) * 0.42, -13, 13, 9, 14, 21, 51)
    cv.drum(0, 80, 11.5, 0, 6, 5, 8, 0.0)
    cv.cut(-16, 16, 0, 12, 100, 124)


def temple1(cv):
    cv.vault(-9, 9, 18, 50, -1, 7, 6)
    cv.cut(-13, 13, -1, 4, 18, 50)                 # 側廊
    cv.drum(0, 86, 12.6, -1, 6, 9)


def temple2(cv):
    cv.vault(-9, 9, 20, 52, -1, 9, 7)
    cv.cut(-14, 14, -1, 4, 20, 52)
    cv.vault(-12, 12, 70, 90, -1, 5, 5)
    cv.drum(0, 111, 13.4, -1, 8, 8, 8, math.pi / 8)
    cv.carve(lambda X, Y, Z: np.hypot(X, Z - 111) <= 4.2, -5, 5, 14, 20, 107, 117)


def crevasse(cv, cz, rx, rz, y0, h, seed):
    """上へ高く狭まる氷の割れ目。壁に縦のひだ"""
    def f(X, Y, Z):
        a = np.arctan2((Z - cz) / rz, X / rx)
        fold = 0.05 * np.sin(a * 13 + seed) + 0.035 * np.sin(a * 29)
        d = np.hypot(X / rx, (Z - cz) / rz)
        up = np.clip((Y - y0) / h, 0, 1)
        return (d + fold <= 1.05 - 0.75 * up ** 1.6) & (Y <= y0 + h)
    cv.carve(f, -rx - 2, rx + 2, y0, y0 + h, cz - rz - 2, cz + rz + 2)


def ice1(cv):
    crevasse(cv, 36, 16, 17, 0, 20, 1)
    crevasse(cv, 80, 14, 12, 12, 15, 2)


def ice2(cv):
    crevasse(cv, 38, 15, 17, 0, 24, 3)
    crevasse(cv, 82, 12, 11, 12, 14, 4)
    crevasse(cv, 112, 17, 11.6, 12, 22, 5)


def tube(cv, x0, x1, z0, z1, y0, r, h, along):
    """熔岩の通った丸い管 (床は平ら、壁の下に棚)"""
    if along == "x":
        c = (z0 + z1) / 2
        cv.carve(lambda X, Y, Z: (np.abs(Z - c) / r) ** 2.4 + ((Y - y0 - h * 0.35) / (h * 0.65)) ** 2 <= 1, x0, x1, y0, y0 + h, z0, z1)
    else:
        c = (x0 + x1) / 2
        cv.carve(lambda X, Y, Z: (np.abs(X - c) / r) ** 2.4 + ((Y - y0 - h * 0.35) / (h * 0.65)) ** 2 <= 1, x0, x1, y0, y0 + h, z0, z1)


def lava1(cv):
    tube(cv, -24, 24, 28, 52, 0, 12, 12, "x")
    cv.drum(0, 90, 12.2, 0, 5, 7)


def lava2(cv):
    tube(cv, -24, 24, 27, 49, 0, 11, 13, "x")
    tube(cv, -11, 11, 24, 52, 0, 11, 11, "z")
    cv.cut(-12, 12, 0, 8, 77, 95)
    cv.carve(lambda X, Y, Z: (X / 16) ** 2 + ((Z - 113) / 12.4) ** 2 + (np.clip(Y - 5, 0, 99) / 11) ** 2 <= 1, y0=0, y1=17)


# ====================================================================== 仕上げ (塗ったあと)
def tide2_d(cv):
    ring_columns(cv, 0, 48, 9.6, 10, 0, 7, M + "prismarine_bricks", M + "dark_prismarine", M + "dark_prismarine", 0.3 + math.pi / 10, M + "sea_lantern")
    for k in range(10):                             # 骨組みが頂へ集まる
        a = 0.3 + math.pi / 10 + 2 * math.pi * k / 10
        cv.line((9.8 * math.cos(a), 7, 48 + 9.8 * math.sin(a)), (0, 13, 48), 0.5, M + "dark_prismarine")
    cv.line((0, 13, 48), (0, 11, 48), 1.3, M + "sea_lantern", 0.6)
    for (x, z) in ((-12, 45), (12, 51), (-11, 53)):
        for y in range(0, 7):
            cv.putif_air(x, y, z, FALL)


def storm2_d(cv):
    wall_columns(cv, (-13, 13), (39, 45, 51, 56), 0, "waxed_oxidized_copper", "waxed_chiseled_copper", "waxed_cut_copper", 2)
    for z in (39, 45, 51, 56):
        cv.arch((0, z), 13, 4, 8, "x", M + "waxed_oxidized_cut_copper", depth=2, thick=1.2)
    for (x, z) in ((-10, 42), (10, 48), (-10, 54), (10, 54)):
        cv.put(x, 0, z, M + "waxed_copper_block")
        cv.put(x, 1, z, bulb())
        cv.put(x, 2, z, M + "lightning_rod[facing=up,powered=false,waterlogged=false]")
    hang(cv, ((-6, 42), (6, 42), (-6, 54), (6, 54)), 0)


def molten2_d(cv):
    wall_columns(cv, (-12, 12), (39, 44, 51, 56), 0, "polished_blackstone_bricks", "chiseled_polished_blackstone", "chiseled_polished_blackstone", 1)
    for z in (39, 44, 51, 56):
        cv.arch((0, z), 12, 7, 6, "x", M + "polished_basalt[axis=x]", depth=1, thick=1.2)
    for s in (-1, 1):                               # 壁の中を落ちる熔岩 (鉄格子のうしろ)
        for z in (47, 48, 49):
            for y in range(0, 6):
                q = (s * 13, y, z)
                cv.put(*q, LAVA_FALL)
                cv.put(s * 14, y, z, M + "blackstone")
                cv.put(s * 12, y, z, M + "iron_bars[east=false,north=true,south=true,waterlogged=false,west=false]")
            cv.put(s * 13, -1, z, M + "blackstone")
            cv.put(s * 13, 6, z, M + "polished_blackstone_bricks")
        for y in range(0, 6):
            cv.put(s * 13, y, 46, M + "polished_blackstone_bricks")
            cv.put(s * 13, y, 50, M + "polished_blackstone_bricks")
    hang(cv, ((-6, 42), (6, 42), (-6, 54), (6, 54)), 0)


def fort2_d(cv):
    # 大広間: 棟木と合掌。壁の旗と高窓の明かり
    for z in range(24, 51, 6):
        for s in (-1, 1):
            cv.line((s * 13, 8, z), (0, 13, z), 0.6, M + "stripped_spruce_log[axis=y]")
            cv.putif_air(s * 12, 3, z + 3, M + "wall_torch[facing=%s]" % ("west" if s > 0 else "east"))
            for y in range(4, 8):
                for d in (0, 1):
                    q = (s * 14, y, z + 2 + d)
                    if q in cv.mats:
                        cv.mats[q] = M + ("red_wool" if y != 5 else "white_wool")
        cv.fill(-12, 12, 8, 8, z, z, lambda x, y, zz: M + "spruce_log[axis=x]" if cv.is_air(x, y, zz) else None)
    for z in range(21, 52):
        cv.putif_air(0, 13, z, M + "spruce_log[axis=z]")
    hang(cv, ((-4, 27), (4, 27), (-4, 39), (4, 39), (-4, 45), (4, 45)), 0)
    # 武具庫: 八角の角の柱と、槍立て
    ring_columns(cv, 0, 80, 10.5, 8, 0, 6, M + "stone_bricks", M + "polished_andesite", M + "chiseled_stone_bricks", math.pi / 8)
    for z in (74, 75, 85, 86):
        for s in (-1, 1):
            cv.putif_air(s * 7, 0, z, M + "lightning_rod[facing=up,powered=false,waterlogged=false]")
            cv.putif_air(s * 7, 1, z, M + "lightning_rod[facing=up,powered=false,waterlogged=false]")
    hang(cv, ((0, 80), (-4, 84), (4, 76)), 0)
    # 内郭: まわりの歩廊 (アーチの柱列と、上の胸壁)
    for x in range(-16, 17):
        for z in range(100, 125):
            d = min(16 - abs(x), z - 100, 124 - z)
            if d <= 2:
                cv.put(x, 6, z, M + "stone_bricks")
                if d == 2:
                    k = x if 103 <= z <= 121 and abs(x) != 14 or z in (102, 122) else z
                    post = k % 4 == 0
                    if post and not (abs(x) <= 2):
                        cv.fill(x, x, 0, 5, z, z, M + "stone_bricks")
                        cv.put(x, 0, z, M + "polished_andesite")
                    elif cv.is_air(x, 5, z):
                        cv.put(x, 5, z, stair("stone_brick", "north" if z == 102 else "south" if z == 122 else "west" if x > 0 else "east", "top") if k % 4 in (1, 3) else M + "stone_bricks")
                    cv.put(x, 7, z, M + ("stone_brick_wall[east=none,north=none,south=none,up=true,waterlogged=false,west=none]" if k % 2 else "stone_bricks"))
    for s in (-1, 1):                               # 歩廊へ上る梯子
        cv.ladder(s * 14, 112, 0, 7, (-s, 0), M + "stone_bricks")
    for (x, z) in ((-13, 103), (13, 103), (-13, 121), (13, 121)):
        cv.putif_air(x, 4, z, lantern(True))
        cv.put(x, 5, z, M + "stone_bricks")


def temple_nave(cv, zs, y0, h):
    for z in zs:
        for s in (-1, 1):
            cv.column(s * 10, z, y0, 6, M + "quartz_pillar[axis=y]", M + "dark_prismarine", M + "chiseled_quartz_block", r=0)
            cv.putif_air(s * 12, y0 + 3, z, M + "sea_lantern")
        cv.arch((0, z), 10, h, y0 + 5, "x", M + "dark_prismarine", depth=1, thick=1.2)


def temple1_d(cv):
    temple_nave(cv, range(20, 50, 5), -1, 7)
    for (x, z) in ((-12, 27), (12, 42)):
        cv.rubble(x, z, -1, 2, ["smooth_quartz", "calcite", "prismarine"], z)
    ring_columns(cv, 0, 86, 10.6, 12, -1, 7, M + "quartz_pillar[axis=y]", M + "dark_prismarine", M + "chiseled_quartz_block", math.pi / 12, M + "sea_lantern")
    for a in (40, 140):
        x, z = int(round(11.8 * math.cos(math.radians(a)))), int(round(86 + 11.8 * math.sin(math.radians(a))))
        for y in range(-1, 6):
            cv.putif_air(x, y, z, FALL)
    hang(cv, ((-5, 80), (5, 80)), -1)


def temple2_d(cv):
    temple_nave(cv, range(22, 52, 5), -1, 9)
    # 書庫: 壁いっぱいの本棚と、上の段の回廊
    for z in range(71, 90):
        for s in (-1, 1):
            for y in range(-1, 5):
                q = (s * 12, y, z)
                if cv.is_air(*q):
                    cv.put(*q, M + ("prismarine_bricks" if z % 5 == 0 or y == 2 else "chiseled_bookshelf[facing=%s,slot_0_occupied=true,slot_1_occupied=true,slot_2_occupied=true,slot_3_occupied=false,slot_4_occupied=true,slot_5_occupied=true]"
                                    % ("west" if s > 0 else "east") if hsh(s, y, z, 3) < 0.3 else "bookshelf" if hsh(s, y, z, 4) < 0.85 else "moss_block"))
    hang(cv, ((-5, 75), (5, 75), (-5, 85), (5, 85)), -1)
    # 珊瑚の中庭: 八角の骨組みと天窓から落ちる水、隅の珊瑚の木
    for k in range(8):
        a = math.pi / 8 + k * math.pi / 4
        cv.line((13.2 * math.cos(a), -1, 111 + 13.2 * math.sin(a)), (13.2 * math.cos(a), 7, 111 + 13.2 * math.sin(a)), 0.8, M + "prismarine_bricks")
        cv.line((13.2 * math.cos(a), 7, 111 + 13.2 * math.sin(a)), (4.5 * math.cos(a), 14, 111 + 4.5 * math.sin(a)), 0.7, M + "dark_prismarine")
    for k, (x, z) in enumerate(((-10, 104), (10, 104), (-10, 118), (10, 118))):
        s = M + ("tube_coral_block", "fire_coral_block", "bubble_coral_block", "horn_coral_block")[k]
        cv.line((x, -1, z), (x * 0.93, 5, z), 1.0, s, 0.4)
        for b in range(4):
            c = k + b * math.pi / 2
            cv.line((x, 3, z), (x + 2.6 * math.cos(c), 5.5, z + 2.6 * math.sin(c)), 0.4, s)


def icicles(cv, cz, rx, rz, y0, n, seed):
    for k in range(n):
        a, d = k * 2.4 + seed, math.sqrt(hsh(k, seed, 6)) * 0.85
        x, z = d * rx * math.cos(a), cz + d * rz * math.sin(a)
        top = cv.ceil_y(int(x), int(z), y0 + 1)
        if top > y0 + 8:
            cv.crystal((x, top + 1, z), (x, max(y0 + 6, top - 3 - hsh(k, 7, seed) * 6), z), 1.3, ["packed_ice", "packed_ice", "blue_ice", "ice"])


def frozen_fall(cv, x0, x1, z, y0, h, s):
    """壁に張りついた凍った滝 (s = 部屋の側の向き)"""
    for x in range(x0, x1 + 1):
        f = int(round(1.2 + math.sin(x * 1.3) + 0.7 * math.sin(x * 2.7)))
        for y in range(y0, y0 + h):
            for d in range(0, f + 1 + (1 if y < y0 + 2 else 0)):
                cv.putif_air(x, y, z + s * d, M + ("sea_lantern" if d == 0 and hsh(x // 2, y // 3, 5) < 0.25 else "blue_ice" if x % 3 == 0 else "packed_ice"))


def ice1_d(cv):
    icicles(cv, 36, 16, 17, 0, 18, 1)
    icicles(cv, 80, 14, 13, 12, 12, 2)
    for z in (30, 42):
        for s in (-1, 1):
            for dz in range(-3, 4):
                x = s * 15
                while abs(x) > 8 and not cv.is_air(x, 1, z + dz):
                    x -= s
                for y in range(0, 9 - abs(dz)):
                    cv.putif_air(x, y, z + dz, M + ("sea_lantern" if dz == 0 and y == 4 else "blue_ice" if dz % 2 else "packed_ice"))


def ice2_d(cv):
    icicles(cv, 38, 15, 17, 0, 20, 3)
    icicles(cv, 82, 12, 11, 12, 10, 4)
    icicles(cv, 112, 16, 14, 12, 22, 5)
    for (x0, x1) in ((-12, -4), (4, 12)):
        z = 125
        while z > 116 and not cv.is_air((x0 + x1) // 2, 14, z):
            z -= 1
        frozen_fall(cv, x0, x1, z, 12, 9, -1)


def basalt_columns(cv, pts, y0, seed):
    """太さと高さの違う石柱の束"""
    for (cx, cz) in pts:
        for dx in range(-2, 3):
            for dz in range(-2, 3):
                if abs(dx) + abs(dz) < 4:
                    h = int(2 + hsh(cx + dx, cz + dz, seed) * 3 + (2 - math.hypot(dx, dz)) * 2.2)
                    for y in range(h):
                        cv.putif_air(cx + dx, y0 + y, cz + dz, M + ("polished_basalt[axis=y]" if hsh(dx, dz, cx) < 0.4 else "basalt[axis=y]"))


def lava_wall(cv, x, zs, y0):
    """管の奥の壁をつたう熔岩の筋と、足もとの溜まり"""
    s = 1 if x > 0 else -1
    for z in zs:
        q = x
        while abs(q) > 6 and not cv.is_air(q, y0 + 1, z):
            q -= s
        for y in range(y0, cv.ceil_y(q, z, y0 + 1) + 1):
            cv.putif_air(q, y, z, LAVA_FALL)
        cv.mats[(q, y0 - 1, z)] = M + "magma_block"


def lava1_d(cv):
    lava_wall(cv, 23, (37, 38, 39), 0)
    lava_wall(cv, -23, (41, 42), 0)
    basalt_columns(cv, ((-18, 32), (18, 47), (-17, 48), (17, 32)), 0, 7)
    ring_columns(cv, 0, 90, 11, 10, 0, 7, M + "polished_basalt[axis=y]", M + "polished_blackstone", M + "polished_blackstone", 0.2)
    hang(cv, ((-5, 86), (5, 94), (-5, 94), (5, 86), (-8, 40), (8, 40)), 0)


def lava2_d(cv):
    lava_wall(cv, 23, (36, 37, 38, 39), 0)
    lava_wall(cv, -23, (37, 38, 39), 0)
    basalt_columns(cv, ((-19, 31), (19, 45), (-18, 45), (18, 31)), 0, 9)
    wall_columns(cv, (-12, 12), (78, 84, 90), 0, "polished_blackstone_bricks", "chiseled_polished_blackstone", "chiseled_polished_blackstone", 1)
    ring_columns(cv, 0, 113, 11.4, 12, 0, 8, M + "basalt[axis=y]", M + "polished_blackstone", M + "polished_blackstone", math.pi / 12)
    hang(cv, ((-6, 107), (6, 107), (-6, 119), (6, 119), (-5, 80), (5, 91)), 0)


SHAPE = {"tide_cave_2": tide2, "storm_hollow_2": storm2, "molten_mine_2": molten2, "deep_fort_2": fort2, "deep_temple_1": temple1, "deep_temple_2": temple2,
         "deep_ice_1": ice1, "deep_ice_2": ice2, "deep_lava_1": lava1, "deep_lava_2": lava2}
DRESS = {"tide_cave_2": tide2_d, "storm_hollow_2": storm2_d, "molten_mine_2": molten2_d, "deep_fort_2": fort2_d, "deep_temple_1": temple1_d, "deep_temple_2": temple2_d,
         "deep_ice_1": ice1_d, "deep_ice_2": ice2_d, "deep_lava_1": lava1_d, "deep_lava_2": lava2_d}
ZONES = {
    "tide_cave_2": lambda: [(-15, 15, -2, 16, 35, 58, quartz_hall(5))],
    "storm_hollow_2": lambda: [(-15, 15, -2, 14, 37, 59, copper_hall())],
    "molten_mine_2": lambda: [(-14, 14, -2, 15, 37, 59, forge_hall())],
    "deep_fort_1": lambda: [(-9, 9, 0, 16, 80, 97, fort_hall())],
    "deep_fort_2": lambda: [(-15, 15, -2, 16, 20, 52, fort_hall()), (-13, 13, -2, 13, 68, 92, fort_hall()), (-18, 18, -2, 14, 99, 125, fort_hall())],
    "deep_temple_1": lambda: [(-15, 15, -3, 14, 17, 51, quartz_hall()), (-16, 16, -3, 16, 72, 101, quartz_hall(4))],
    "deep_temple_2": lambda: [(-16, 16, -3, 17, 19, 53, quartz_hall()), (-14, 14, -3, 12, 69, 91, quartz_hall(5)), (-18, 18, -3, 21, 96, 128, quartz_hall(4))],
    "deep_lava_2": lambda: [(-14, 14, -2, 10, 76, 96, forge_hall())],
}


def theme(name, natural):
    return built(natural, ZONES[name]()) if name in ZONES else natural


def shape(name, cv):
    if name in SHAPE:
        SHAPE[name](cv)


def cracks(cv, n, seed):
    """壁を縦に走る熔けた割れ目 (上は細く途切れ、下ほど明るい)。まわりは焼けた石"""
    side = [(q, d) for q in cv.mats for d in ((1, 0), (-1, 0), (0, 1), (0, -1)) if hsh(q[0], q[1], q[2], seed) < 0.02 and cv.is_air(q[0] + d[0], q[1], q[2] + d[1])]
    side = [(q, d) for q, d in side if not any(a <= q[0] <= b and c <= q[1] <= e and f <= q[2] <= g for a, b, c, e, f, g in cv.zones) and cv.is_air(q[0] + 2 * d[0], q[1] - 5, q[2] + 2 * d[1]) and not cv.is_air(q[0], q[1] - 3, q[2])]
    side.sort(key=lambda e: hsh(e[0][0], e[0][1], e[0][2], seed + 1))
    used = []
    for (q, d) in side:
        if len(used) >= n or any(abs(q[0] - u[0]) + abs(q[2] - u[2]) < 9 for u in used):
            continue
        used.append(q)
        (x, y, z), gap = q, 0
        for k in range(15):
            # 壁の面に沿って下へ。面が出入りしたら付いていく
            for s in (0, 1, -1, 2, -2, 3, -3, 4):
                p = (x + d[0] * s, y - k, z + d[1] * s)
                if p in cv.mats and cv.is_air(p[0] + d[0], p[1], p[2] + d[1]):
                    x, z = p[0], p[2]
                    break
            else:
                gap += 1
                if gap > 2:
                    break
                continue
            cv.mats[(x, y - k, z)] = M + ("magma_block" if k > 1 and hsh(x, k, z, 7) < 0.86 else "blackstone")
            for w in (-1, 1):
                e = (x + d[1] * w, y - k, z + d[0] * w)
                if e in cv.mats and "magma" not in cv.mats[e]:
                    cv.mats[e] = M + ("blackstone" if hsh(*e, 3) < 0.7 else "polished_blackstone")
            if hsh(q[0], k, q[2], seed + 3) < 0.45:
                t = 1 if hsh(q[0], k, q[2], seed + 4) < 0.5 else -1
                x, z = x + d[1] * t, z + d[0] * t


def dress(name, cv):
    cv.zones = [z[:6] for z in ZONES[name]()] if name in ZONES else ()
    if name in ("molten_mine_1", "molten_mine_2", "deep_lava_1", "deep_lava_2"):
        cracks(cv, 18, 31 + len(name))
    if name in DRESS:
        DRESS[name](cv)
    cv.glow(*LIGHT.get(name, (9, 7)))


# 見えない灯り (明るさ, 間)。床の近くの灯り (cv.lights) に足して、天井まで見えるようにする
LIGHT = {"bone_pit_1": (12, 6), "bone_pit_2": (12, 6), "deep_fort_1": (13, 6), "deep_fort_2": (13, 6), "tide_cave_1": (12, 6), "tide_cave_2": (12, 6),
         "molten_mine_1": (14, 5), "molten_mine_2": (14, 5), "deep_lava_1": (14, 5), "deep_lava_2": (14, 5),
         "storm_hollow_1": (13, 6), "storm_hollow_2": (13, 6), "deep_ice_1": (15, 5), "deep_ice_2": (15, 5), "deep_temple_1": (13, 6), "deep_temple_2": (13, 6)}
