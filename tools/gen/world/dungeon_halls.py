# -*- coding: utf-8 -*-
"""ダンジョンの主の間 14 (docs/design/55 の 5)。一つずつ別の建物・別の洞として組む (使い回しの丸い部屋にしない)。

  build_dungeons.py と build_mini_dungeons.py の "boss" がここの HALLS を呼ぶ
守ること: 主が動く真ん中 (半径 12) の床は平らで物を置かない。入口 → 主 → 帰りの光は歩いて通れる (dungeon_check.py が見る)
"""
import math

import numpy as np

import dungeon_arch as A
import dungeon_kit as K
from dungeon_arch import BARS_X, BARS_Z, FALL, LAVA, LAVA_FALL, WATER, M, Hall, blend, bulb, candle, masonry, post, radius, rock, rod, spread
from dungeon_kit import CHAIN_X, CHAIN_Y, CHAIN_Z, fence, hsh, lantern, slab, stair, vnoise


def marks_big(cv, exit_=(0, 0, -14), view=((8, 4, 15), (-3, 3, -9))):
    """地下・外れの奥のダンジョンの主の間 (入口 z 22、主 z -3)"""
    cv.mark("entry", 0, 0, 22)
    cv.mark("cp", 0, 0, 22)
    cv.mark("boss", 0, 0, -3)
    cv.mark("exit", *exit_)
    cv.mark("view_lair", *view[0])
    cv.mark("view_lair_to", *view[1])


def marks_mini(cv, tablet=None, facing="south"):
    """小ダンジョンの主の間 (入口 z 27、主 z 0、壇 z -12、帰りの光 z -21)"""
    import build_dungeons as B
    cv.mark("entry", 0, 0, 27)
    cv.mark("cp", 0, 0, 27)
    B.leave_stone(cv, -2, 0, 29)
    cv.mark("boss", 0, 0, 0)
    cv.mark("exit", 0, 0, -21)
    if tablet:
        cv.put(0, 0, -12, f"skyabyss:tablet[facing={facing},standing=true]")
        cv.mark("tablet:" + tablet, 0, 0, -12)
    cv.mark("view_dais", 6, 2, 12)
    cv.mark("dais", -1, 3, -12)


def tan_floor(cv, f, y=-1, r=30):
    """見えている床の石を f(x, z) の石に替える (None なら替えない)"""
    for (x, yy, z) in list(cv.mats):
        if yy == y and cv.is_air(x, y + 1, z):
            s = f(x, z)
            if s:
                cv.mats[(x, y, z)] = s if ":" in s else M + s


# ====================================================================== 鯨骨の坑: 大百足の巣 (巨神のあばらの中)
def bone_pit_boss():
    cv = Hall(-31, 31, -5, 24, -31, 31, 1031)
    # 背骨に沿って長い、あばらの形の洞
    cv.carve(lambda X, Y, Z: (np.abs(X / 18.5) ** 2.2 + np.abs(Z / 20.5) ** 2.4 + np.clip(Y / 17.5, 0, 9) ** 2.2
                              - (vnoise(X, Y, Z, 6.0, 5) - 0.5) * 0.35) <= 1, y0=0)
    cv.tunnel([(0, 0, 18), (0, 0, 27)], 2.0, 4.2, seed=32)
    holes = []
    for k in range(6):
        a = math.radians(30 + k * 60)
        c, s = math.cos(a), math.sin(a)
        cv.tunnel([(16 * c, 0, 17 * s), (26 * c, 1, 26 * s)], 2.5, 5.2, rough=0.1, seed=33 + k)
        holes.append((int(round(19 * c)), 0, int(round(19 * s))))
    cv.paint(rock(["tuff", "stone", "andesite", "stone", "packed_mud"], ["coarse_dirt", "packed_mud", "coarse_dirt", "gravel", "tuff"],
                  ["deepslate", "tuff", "stone"], layers=(8, "bone_block[axis=x]"), seed=3))
    bone = lambda x, y, z: M + ("bone_block[axis=y]" if hsh(x, y, z, 4) > 0.12 else "calcite")  # noqa: E731
    # あばら五対と、天井の背骨
    for z, half, h in ((-17, 10, 11), (-6, 17, 15), (1, 18, 16), (4, 18, 16), (15, 12, 12)):
        cv.arch((0, z), half, h, 0, "x", bone, depth=2, thick=2.0, power=2.1)
    for z in range(-19, 19):
        top = cv.ceil_y(0, z, 6)
        w = 2 if z % 3 else 3
        for dx in range(-w, w + 1):
            for dy in range(0, 3 if abs(dx) < 2 else 1):
                cv.put(dx, top - dy + 1, z, bone(dx, dy, z))
        if z % 3 == 0:
            cv.put(0, top - 2, z, bone(0, top, z))
    # 掘り穴の口: 牙のように突き出た骨
    for k in range(6):
        a = math.radians(30 + k * 60)
        for j in range(-3, 4):
            t = j / 3 * 1.35
            px = 16.5 * math.cos(a) - math.sin(a) * 3.4 * math.sin(t)
            pz = 17.5 * math.sin(a) + math.cos(a) * 3.4 * math.sin(t)
            py = 0.5 + 4.6 * math.cos(t)
            cv.line((px, py, pz), (px - math.cos(a) * 1.6, py - 1.2, pz - math.sin(a) * 1.6), 0.6, M + "bone_block[axis=y]", 0.4)
    # 卵の房と、食べ残しの骨 (壁ぎわ)
    for k, a in enumerate((0, 62, 118, 180, 242, 300)):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        cx, cz = int(15 * c), int(15.5 * s)
        if abs(cx) < 4:
            continue
        for j in range(7):
            x, z = cx + int(hsh(j, k, 1) * 4) - 2, cz + int(hsh(j, k, 2) * 4) - 2
            if math.hypot(x, z) > 12.5 and cv.is_air(x, 0, z):
                cv.put(x, 0, z, M + ("ochre_froglight[axis=y]" if j == 0 else "end_stone" if j % 2 else "bone_block[axis=x]"))
                if j < 3 and cv.is_air(x, 1, z):
                    cv.put(x, 1, z, M + ("end_stone" if j else "bone_block[axis=z]"))
    marks_big(cv)
    for k, h in enumerate(holes):
        cv.mark(f"burrow_{k + 1}", *h)
    for x in (-3, 3):
        cv.column(x, 19, 0, 3, M + "spruce_log[axis=y]", r=0)
        cv.put(x, 3, 19, lantern())
    for (x, z) in ((-11, 1), (11, 1), (-10, -6), (10, -6), (-7, 15), (7, 15)):
        cv.drop(x, z, cv.ceil_y(x, z) - 2, 1, lantern(True))
    tan_floor(cv, lambda x, z: "bone_block[axis=x]" if hsh(x, 0, z, 77) < 0.03 else None)
    cv.glow(13, 5, high=13)
    return cv


# ====================================================================== 潮の洞: 帆立の天蓋
def tide_cave_boss():
    n = 28

    def groove(X, Z):
        return np.floor((np.arctan2(Z, X) / (2 * np.pi) + 1) * n) % 2

    cv = Hall(-31, 31, -6, 26, -31, 31, 2031)

    def shell(X, Y, Z):
        d = np.hypot(X, Z)
        r = 18.4 + 0.9 * groove(X, Z)
        return (d <= r) & (Y <= 6 + 13 * np.sqrt(np.clip(1 - (d / r) ** 2, 0, 1)) + 0.8 * groove(X, Z))
    cv.carve(shell, y0=0)
    cv.tunnel([(0, 0, 17), (0, 0, 27)], 2.0, 4.2, seed=32)

    def wall(x, y, z, band, fossil):
        g = groove(np.array(float(x)), np.array(float(z)))
        ring = (int(math.hypot(x, z) * 0.6 + y * 0.9)) % 7
        if g:
            return M + ("white_terracotta" if ring == 0 else "calcite")
        return M + ("terracotta" if ring == 0 else "pink_terracotta" if ring < 4 else "white_terracotta")

    def floor(x, y, z, band, fossil):
        return blend(["sand", "smooth_sandstone", "sand", "sandstone"], spread(band), x, y, z, 5)
    cv.paint({"wall": wall, "floor": floor, "ceil": wall})
    # 床: 潮の輪 (海晶の石を輪に敷く) と、壁ぎわの水の溝・珊瑚
    for (x, y, z) in list(cv.mats):
        if y != -1 or not cv.is_air(x, 0, z):
            continue
        d = math.hypot(x, z)
        if 15.0 <= d <= 18 and not (abs(x) <= 3 and z > 0):
            cv.mats[(x, -1, z)] = WATER
            cv.mats[(x, -2, z)] = M + ("sea_lantern" if hsh(x, 1, z, 3) < 0.10 else "prismarine")
        elif abs(d - 14.2) < 0.75 or abs(d - 8.5) < 0.5:
            cv.mats[(x, -1, z)] = M + "dark_prismarine"
        elif abs(d - 11.4) < 1.0 and int((math.atan2(z, x) / math.pi + 1) * 12) % 2:
            cv.mats[(x, -1, z)] = M + "prismarine_bricks"
    corals = ["tube_coral_block", "brain_coral_block", "bubble_coral_block", "fire_coral_block", "horn_coral_block"]
    for k in range(9):
        a = math.radians(20 + k * 40)
        x, z = int(round(16.6 * math.cos(a))), int(round(16.6 * math.sin(a)))
        if abs(x) <= 4 and z > 0:
            continue
        s = M + corals[k % 5]
        cv.line((x, -1, z), (x + math.cos(a) * 1.5, 3 + hsh(k, 1, 1) * 3, z + math.sin(a) * 1.5), 1.1, s, 0.5)
        cv.line((x, 1, z), (x - math.sin(a) * 2.6, 4, z + math.cos(a) * 2.6), 0.5, s, 0.4)
    # 四方の滝
    for a in (45, 135, 225, 315):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        for w in (-1, 0, 1):
            x, z = int(round(16.8 * c - s * w)), int(round(16.8 * s + c * w))
            for y in range(0, 10):
                if cv.is_air(x, y, z):
                    cv.put(x, y, z, FALL)
    # 天蓋の真ん中の真珠
    top = cv.ceil_y(0, 0)
    cv.line((0, top - 1, 0), (0, top - 1, 0), 2.2, M + "pearlescent_froglight[axis=y]")
    for k in range(8):
        a = math.radians(k * 45)
        cv.line((3 * math.cos(a), top, 3 * math.sin(a)), (6 * math.cos(a), top - 2, 6 * math.sin(a)), 0.6, M + "quartz_block", 0.4)
    marks_big(cv)
    for x in (-3, 3):
        cv.column(x, 19, 0, 3, M + "prismarine_bricks", r=0)
        cv.put(x, 3, 19, M + "sea_lantern")
    cv.glow(10, 6, high=10)
    return cv


# ====================================================================== 雷晶の空洞: 晶洞の心
def storm_hollow_boss():
    import dungeons_more as D
    cv = Hall(-31, 31, -6, 27, -31, 31, 3031)
    cv.carve(lambda X, Y, Z: (np.hypot(X, Z) / 18.5) ** 2 + ((Y - 5) / 15.5) ** 2 + (vnoise(X, Y, Z, 4.5, 8) - 0.5) * 0.25 <= 1, y0=0)
    cv.tunnel([(0, 0, 16), (0, 0, 27)], 2.0, 4.2, seed=32)

    def wall(x, y, z, band, fossil):
        # 晶洞の断面: 外から 玄武岩・方解石・紫水晶
        d = math.sqrt((math.hypot(x, z) / 18.5) ** 2 + ((y - 5) / 15.5) ** 2) + (band - 0.5) * 0.25
        return M + ("smooth_basalt" if d > 1.13 else "calcite" if d > 1.09 else "amethyst_block")
    cv.paint({"wall": wall, "floor": lambda x, y, z, b, f: blend(["amethyst_block", "calcite", "polished_diorite", "calcite"], spread(b), x, y, z, 4), "ceil": wall})
    grow = ["amethyst_block", "amethyst_block", "purple_stained_glass", "magenta_stained_glass", "light_blue_stained_glass"]
    # 壁から真ん中へ向く大きな結晶。下は短く、上ほど長い
    for k in range(17):
        a = 2 * math.pi * k / 17 + 0.2
        if math.sin(a) > 0.93:
            continue
        y0 = 1 + hsh(k, 2, 2) * 5
        r = 1.5 + hsh(k, 3, 3) * 1.3
        out, tip = 18.5, 13.6 - hsh(k, 4, 4) * 0.8
        cv.crystal((out * math.cos(a), y0, out * math.sin(a)), (tip * math.cos(a + 0.15), y0 + 6 + hsh(k, 5, 5) * 5, tip * math.sin(a + 0.15)), r, grow)
        cv.crystal((out * math.cos(a + 0.1), y0, out * math.sin(a + 0.1)), (14.5 * math.cos(a + 0.3), y0 + 2.5, 14.5 * math.sin(a + 0.3)), r * 0.6, grow)
    for k in range(13):
        a, d = k * 2.4, 3 + 9 * hsh(k, 6, 6)
        x, z = d * math.cos(a), d * math.sin(a)
        top = cv.ceil_y(int(x), int(z), 6)
        cv.crystal((x, top + 1, z), (x * 0.92, top - 4 - hsh(k, 7, 7) * 4, z * 0.92), 1.3, grow)
    # 床の銅の道: 四つの結晶の台から真ん中の輪へ
    stands = ((-13, -8), (13, -8), (-13, 8), (13, 8))
    line = M + "waxed_cut_copper"
    for (x, z) in stands:
        for i in range(60):
            t = i / 59
            px, pz = int(round(x * (1 - t))), int(round(z * (1 - t)))
            if math.hypot(px, pz) >= 5 and cv.is_air(px, 0, pz):
                cv.face(px, -1, pz, line)
    tan_floor(cv, lambda x, z: line if 4.6 <= math.hypot(x, z) <= 5.6 or 14.0 <= math.hypot(x, z) <= 14.8 else
              "waxed_oxidized_cut_copper" if math.hypot(x, z) < 1.6 else None)
    marks_big(cv)
    for k, (x, z) in enumerate(stands):
        D.crystal(cv, f"crystal_{k + 1}_b", x, 0, z)
    for x in (-3, 3):
        cv.column(x, 18, 0, 3, M + "waxed_cut_copper", r=0)
        cv.put(x, 3, 18, bulb())
    cv.glow(11, 6, high=11)
    return cv


# ====================================================================== 熔けた坑道: 大きな鍛冶場
def molten_mine_boss():
    cv = Hall(-31, 31, -6, 26, -31, 31, 4031)
    cv.vault(-17, 17, -18, 17, 0, 9, 8, "z")
    cv.vault(-7, 7, -26, -18, 0, 7, 5, "z")      # 奥の金床の間
    cv.tunnel([(0, 0, 17), (0, 0, 27)], 2.0, 4.2, rough=0.05, seed=32)
    for s in (-1, 1):                            # 両脇の炉の口
        cv.carve(lambda X, Y, Z: (Z + 2) ** 2 / 16 + (Y / 7.5) ** 2 <= 1, *sorted((s * 18, s * 24)), 0, 8, -7, 3)

    def floor(x, y, z, b, f):
        if abs(x) in (6, 12) or z % 12 == 0:
            return M + "chiseled_polished_blackstone" if abs(x) in (6, 12) and z % 12 == 0 else M + "polished_blackstone_bricks"
        return blend(["polished_deepslate", "smooth_basalt", "polished_blackstone", "deepslate_tiles"], spread(b), x, y, z, 5)
    cv.paint(masonry([(3, "polished_blackstone_bricks"), (1, "polished_blackstone"), (3, "blackstone")], floor,
                     lambda x, y, z, b, f: M + ("polished_basalt[axis=x]" if z % 6 == 0 else "deepslate_tiles"),
                     plinth="chiseled_polished_blackstone", worn="cracked_polished_blackstone_bricks"))
    # 壁の付け柱と、屋根の骨
    for z in range(-18, 18, 6):
        for s in (-1, 1):
            if z == 0 or z == -6:
                continue
            for y in range(0, 10):
                cv.fill(s * 17, s * 16, y, y, z, z + 1, M + ("chiseled_polished_blackstone" if y in (0, 9) else "polished_blackstone_bricks"))
            cv.put(s * 15, 6, z, slab("polished_blackstone_brick", "bottom"))
            cv.put(s * 15, 7, z, lantern())
        cv.arch((0, z), 17, 8, 9, "x", M + "polished_blackstone_bricks", depth=2, thick=1.3)
    # 炉: 口の縁・格子・中の熔けた流れ
    for s in (-1, 1):
        for z in range(-8, 5):
            for y in range(0, 11):
                d = (z + 2) ** 2 / 16 + (y / 7.5) ** 2
                if 1.0 < d <= 1.75:
                    cv.put(s * 17, y, z, M + ("chiseled_polished_blackstone" if (y + z) % 3 == 0 else "gilded_blackstone" if hsh(z, y, s, 3) < 0.25 else "polished_blackstone_bricks"))
                    cv.put(s * 16, y, z, M + "polished_blackstone_bricks") if 1.25 < d else None
                elif d <= 1.0:
                    if (z % 2 == 0) or y in (3, 6):
                        cv.put(s * 18, y, z, BARS_Z)
        for z in range(-6, 3):
            for x in range(19, 25):
                cv.put(s * x, -1, z, LAVA)
                cv.put(s * x, -2, z, M + "blackstone")
        for z in (-4, -2, 0):
            for y in range(0, 7):
                if cv.is_air(s * 22, y, z):
                    cv.put(s * 22, y, z, LAVA_FALL)
        # 炉から出る熔けた溝 (銅の格子の下を流れる。踏んでも焼けない)
        for x in range(11, 18):
            cv.face(s * x, -1, -2, M + "waxed_copper_grate[waterlogged=false]")
            cv.put(s * x, -2, -2, LAVA)
        for z in range(-16, 16):
            cv.face(s * 11, -1, z, M + "waxed_copper_grate[waterlogged=false]")
            cv.put(s * 11, -2, z, LAVA)
    # 奥の大きな金床 (段の上)
    for z in range(-25, -18):
        cv.fill(-7, 7, 0, 0 if z > -21 else 1, z, z, M + "polished_deepslate") if z < -18 else None
    for x in range(-7, 8):
        cv.put(x, 0, -18, stair("polished_blackstone_brick", "north"))
        cv.put(x, 1, -21, stair("polished_blackstone_brick", "north"))
    iron = lambda x, y, z: M + ("iron_block" if hsh(x, y, z, 8) < 0.12 else "polished_deepslate" if hsh(x, y, z, 9) < 0.2 else "gray_concrete")  # noqa: E731
    cv.fill(-3, 3, 2, 2, -25, -22, iron)
    cv.fill(-1, 1, 3, 4, -25, -23, iron)
    cv.fill(-4, 4, 5, 6, -25, -22, iron)
    cv.fill(5, 6, 6, 6, -24, -23, iron)
    for x in (-6, 6):
        cv.column(x, -20, 0, 4, M + "polished_blackstone_bricks", M + "chiseled_polished_blackstone", M + "chiseled_polished_blackstone", r=0)
        cv.put(x, 5, -20, M + "campfire[facing=south,lit=true,signal_fire=false,waterlogged=false]")
        for y in range(0, 8):
            cv.put(x, y, -26, LAVA_FALL)
    # 吊り上げの梁と、宙に吊った坩堝
    for x in range(-16, 17):
        cv.put(x, 12, 6, M + "polished_basalt[axis=x]")
        cv.put(x, 12, 7, M + "polished_basalt[axis=x]")
    for (x, z) in ((-9, 6), (9, 7)):
        for y in range(9, 12):
            cv.put(x, y, z, CHAIN_Y)
        for dx in range(-2, 3):
            for dz in range(-2, 3):
                r = max(abs(dx), abs(dz))
                if abs(dx) + abs(dz) < 4:
                    cv.put(x + dx, 6, z + dz, M + "polished_blackstone") if r < 2 else None
                    cv.put(x + dx, 7, z + dz, M + ("polished_blackstone_bricks" if r == 2 else "magma_block"))
                    if r == 2:
                        cv.put(x + dx, 8, z + dz, M + "chiseled_polished_blackstone")
    marks_big(cv)
    cv.glow(13, 5, high=13)
    return cv


# ====================================================================== 崩れた見張りの砦: 天守の屋上 (大きな洞の中)
def deep_fort_boss():
    cv = Hall(-33, 33, -8, 30, -33, 33, 5031)
    cv.carve(lambda X, Y, Z: (np.hypot(X, Z) / 28.5) ** 2 + (np.clip(Y, 0, 99) / 25) ** 2 + (vnoise(X, Y, Z, 7.0, 9) - 0.5) * 0.3 <= 1, y0=-3)
    cv.tunnel([(0, 0, 20), (0, 0, 30)], 2.0, 4.2, seed=32)
    S = 16
    brick = lambda x, y, z: blend(["stone_bricks", "stone_bricks", "cracked_stone_bricks", "mossy_stone_bricks"], hsh(x // 3, y, z // 3, 6), x, y, z, 2)  # noqa: E731
    cv.paint(rock(["stone", "tuff", "andesite", "deepslate", "stone"], ["moss_block", "coarse_dirt", "podzol[snowy=false]", "stone"], ["deepslate", "tuff"], seed=5))
    # 屋上: 四角い石の台。縁は一段低い回り道と胸壁
    for x in range(-S - 1, S + 2):
        for z in range(-S - 1, S + 14):
            if z > S + 1 and abs(x) > 2:
                continue
            edge = max(abs(x), abs(z)) == S + 1 and z <= S + 1
            for y in range(-6, 0):
                if edge and y == -1:
                    cv.put(x, y, z, K.AIR)
                    continue
                cv.put(x, y, z, brick(x, y, z))
            if not edge and max(abs(x), abs(z)) < S:
                ring = max(abs(x), abs(z))
                cv.put(x, -1, z, M + ("polished_andesite" if ring in (13, 7) or (abs(x) == abs(z) and ring > 7) else "stone_bricks" if hsh(x // 2, 1, z // 2, 3) < 0.7 else "cracked_stone_bricks"))
    for k in range(-S, S + 1):
        for (x, z) in ((k, -S), (k, S), (-S, k), (S, k)):
            if z == S and abs(x) <= 2:
                continue
            m = (k + S) % 4
            if m < 3:
                cv.put(x, 0, z, brick(x, 0, z))
                cv.put(x, 1, z, brick(x, 1, z) if m != 1 else M + "stone_brick_slab[type=bottom,waterlogged=false]")
            else:
                cv.put(x, 0, z, slab("stone_brick"))
    # 台の外の斜面 (落ちても、段を上がって戻れる)
    for x in range(-28, 29):
        for z in range(-28, 29):
            d = max(abs(x), abs(z)) - S
            if d < 2 or (abs(x) <= 2 and z > S):
                continue
            h = -1 - (d - 1) if d < 4 else -3
            for y in range(-5, h):
                if cv.inside(x, y, z) and cv.air[cv.idx(x, y, z)]:
                    cv.put(x, y, z, M + ("moss_block" if y == h - 1 and hsh(x, 0, z, 5) < 0.6 else "coarse_dirt" if y == h - 1 else "stone"))
    # 四隅の丸い見張り塔。二つは立ち、二つはくずれている
    for (sx, sz, h, whole) in ((-1, -1, 11, True), (1, -1, 7, False), (-1, 1, 5, False), (1, 1, 9, True)):
        cx, cz = sx * 15, sz * 15
        for dx in range(-3, 4):
            for dz in range(-3, 4):
                d = math.hypot(dx, dz)
                if d > 3.4:
                    continue
                top = h if whole else h - int(hsh(cx + dx, 1, cz + dz, 4) * 4)
                for y in range(0, top):
                    if d > 2.2 or y == 0:
                        if whole and y == h - 3 and (dx == 0 or dz == 0):
                            continue
                        cv.put(cx + dx, y, cz + dz, brick(cx + dx, y, cz + dz))
        if whole:
            for y in range(0, 6):
                for dx in range(-4, 5):
                    for dz in range(-4, 5):
                        d = math.hypot(dx, dz)
                        r = 4.4 - y * 0.85
                        if r - 1.3 < d <= r:
                            cv.put(cx + dx, h + y, cz + dz, M + ("spruce_planks" if (dx + dz + y) % 5 else "stripped_spruce_wood[axis=y]"))
            cv.put(cx, h - 3, cz, M + "campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]")
            cv.put(cx, h - 4, cz, M + "stone_bricks")
        else:
            cv.rubble(cx - sx * 1, cz - sz * 1, 0, 2.2, ["cobblestone", "stone_bricks", "mossy_cobblestone"], 7)
    # 奥の旗竿と、野盗の獲物の山・篝火
    for x in (-6, 6):
        cv.column(x, -S + 1, 0, 9, M + "stripped_dark_oak_log[axis=y]", r=0)
        for y in range(3, 9):
            for w in range(1, 4):
                if y > 3 or w == 2:
                    cv.put(x + (w if x < 0 else -w), y, -S + 1, M + ("red_wool" if y != 6 else "white_wool"))
    cv.fill(-11, -9, 0, 0, -14, -13, M + "barrel[facing=up,open=false]")
    cv.put(-10, 1, -14, M + "barrel[facing=south,open=false]")
    cv.fill(9, 11, 0, 1, -14, -13, lambda x, y, z: M + "hay_block[axis=y]" if y == 0 or x == 10 else None)
    for (x, z) in ((-13, 4), (13, 4), (-13, -5), (13, -5)):
        cv.put(x, 0, z, M + "chiseled_stone_bricks")
        cv.put(x, 1, z, M + "campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]")
    # 洞の中の杉
    for k in range(16):
        a = 2 * math.pi * k / 16 + 0.15
        x, z = int(23.5 * math.cos(a)), int(23.5 * math.sin(a))
        if abs(x) < 5 and z > 0:
            continue
        h = 9 + int(hsh(k, 1, 1) * 6)
        for y in range(-4, h):
            if y >= 1:
                r = (h - y) * 0.32 * (0.6 if (h - y) % 3 == 0 else 1.0)
                for dx in range(-3, 4):
                    for dz in range(-3, 4):
                        if math.hypot(dx, dz) <= min(3, r) and (dx or dz):
                            cv.putif_air(x + dx, y, z + dz, M + "spruce_leaves[distance=1,persistent=true,waterlogged=false]")
            cv.put(x, y, z, M + "spruce_log[axis=y]") if y < h - 1 else cv.putif_air(x, y, z, M + "spruce_leaves[distance=1,persistent=true,waterlogged=false]")
    marks_big(cv, view=((11, 5, 14), (-4, 3, -8)))
    cv.glow(13, 5, high=13)
    return cv


# ====================================================================== 沈んだ神殿: 渦の円堂
def deep_temple_boss():
    cv = Hall(-31, 31, -6, 28, -31, 31, 6031)
    cv.drum(0, 0, 19.4, 0, 10, 9)
    cv.carve(lambda X, Y, Z: np.hypot(X, Z) <= 4.5, -5, 5, 15, 26, -5, 5)    # 天窓
    cv.tunnel([(0, 0, 18), (0, 0, 27)], 2.0, 4.2, rough=0.05, seed=32)

    def ceil(x, y, z, b, f):
        d, a = math.hypot(x, z), math.atan2(z, x)
        if int((a / math.pi + 1) * 12) % 2 == 0 or int(d) % 5 == 0:
            return M + "prismarine_bricks"
        return M + "dark_prismarine"
    cv.paint(masonry([(2, "smooth_quartz"), (1, "quartz_bricks"), (3, "calcite")], lambda x, y, z, b, f: M + "smooth_sandstone", ceil,
                     plinth="dark_prismarine", worn="prismarine", wear=0.06))
    # 床: 入口の渦と同じ、一本の渦巻き
    def floor(x, z):
        d = math.hypot(x, z)
        if d > 16.2 and not (abs(x) <= 3 and z > 0):
            return None
        a = (math.atan2(z, x) / (2 * math.pi)) % 1.0
        if d > 12.8:
            return "prismarine_bricks"
        return "dark_prismarine" if (d / 3.4 - a) % 1.0 < 0.36 else "smooth_quartz" if d > 1.5 else "sea_lantern"
    tan_floor(cv, floor)
    for (x, y, z) in list(cv.mats):
        if y == -1 and cv.is_air(x, 0, z) and math.hypot(x, z) > 16.2 and not (abs(x) <= 3 and z > 0):
            cv.mats[(x, -1, z)] = WATER
            cv.mats[(x, -2, z)] = M + ("sea_lantern" if hsh(x, 1, z, 3) < 0.12 else "dark_prismarine")
    # 十四本の柱と、柱をつなぐ輪の梁
    n = 14
    for k in range(n):
        a = 2 * math.pi * (k + 0.5) / n + math.pi / 2
        x, z = int(round(15 * math.cos(a))), int(round(15 * math.sin(a)))
        broken = k in (4, 9)
        cv.column(x, z, 0, 4 if broken else 9, lambda x, y, z: M + ("quartz_pillar[axis=y]" if y % 4 else "smooth_quartz"), M + "dark_prismarine",
                  None if broken else M + "chiseled_quartz_block")
        if broken:
            cv.rubble(x - int(2 * math.cos(a)), z - int(2 * math.sin(a)), 0, 1.6, ["smooth_quartz", "quartz_bricks", "calcite"], k)
        elif k % 2 == 0:
            cv.put(int(round(13 * math.cos(a))), 6, int(round(13 * math.sin(a))), M + "sea_lantern")
            cv.put(int(round(14 * math.cos(a))), 6, int(round(14 * math.sin(a))), M + "smooth_quartz")
    for x in range(-18, 19):
        for z in range(-18, 19):
            d = math.hypot(x, z)
            a = ((math.atan2(z, x) - math.pi / 2) / (2 * math.pi) * n) % n
            if 13.6 <= d <= 16.4 and not (3.6 < a < 5.4 or 8.6 < a < 10.4):
                cv.put(x, 10, z, M + ("dark_prismarine" if d < 14.4 else "smooth_quartz"))
                cv.put(x, 11, z, M + ("quartz_bricks" if d > 14.4 else "prismarine_bricks")) if d > 14.2 else None
    # 天窓から輪の溝へ落ちる水 (四方の斜め)
    for a in (45, 135, 225, 315):
        x, z = int(round(17.6 * math.cos(math.radians(a)))), int(round(17.6 * math.sin(math.radians(a))))
        for y in range(0, 9):
            if cv.is_air(x, y, z):
                cv.put(x, y, z, FALL)
    # 奥の壁の、珊瑚に覆われた一つ目の面
    for x in range(-7, 8):
        for y in range(1, 15):
            u, v = x / 6.5, (y - 7.5) / 7
            d = u * u + v * v
            if d > 1:
                continue
            depth = int(round(3.4 * math.sqrt(1 - d)))
            for k in range(depth + 1):
                z = -19 + k
                eye = (x / 3.2) ** 2 + ((y - 9) / 1.6) ** 2
                mouth = abs(x) <= 3 and y in (3, 4)
                s = "sea_lantern" if eye < 0.35 else "dark_prismarine" if eye < 1.0 or mouth else \
                    ("fire_coral_block" if hsh(x // 2, y // 2, 1, 5) < 0.22 else "brain_coral_block" if hsh(x // 2, y // 2, 2, 5) < 0.14 else "prismarine" if (x + y) % 4 == 0 else "quartz_bricks")
                cv.put(x, y, z - 1, M + s)
    for s in (-1, 1):
        cv.line((s * 6, 10, -17), (s * 11, 15, -13), 1.0, M + "tube_coral_block", 0.6)
        cv.line((s * 6, 6, -17), (s * 10, 3, -14.5), 0.9, M + "fire_coral_block", 0.6)
    marks_big(cv, view=((7, 4, 13), (-2, 5, -14)))
    cv.glow(10, 6, high=11)
    return cv


# ====================================================================== 吹雪の氷穴: 凍った大滝の下
def deep_ice_boss():
    cv = Hall(-31, 31, -6, 28, -31, 31, 7031)

    def cave(X, Y, Z):
        a = np.arctan2(Z, X)
        fold = 0.9 * np.sin(a * 11) + 0.6 * np.sin(a * 23 + 1)      # 凍った滝のひだ
        d = np.hypot(X / 1.04, Z)
        return (d <= 18 + fold + (vnoise(X, Y * 0.3, Z, 5.0, 3) - 0.5) * 2) & (Y <= 10 + 11 * np.sqrt(np.clip(1 - (d / 19.5) ** 2, 0, 1)))
    cv.carve(cave, y0=0)
    cv.tunnel([(0, 0, 16), (0, 0, 27)], 2.0, 4.2, seed=32)

    def wall(x, y, z, b, f):
        a = math.atan2(z, x)
        v = 0.5 + 0.35 * math.sin(a * 11) + 0.15 * math.sin(a * 37 + y * 0.12)
        if y > 13:
            return blend(["packed_ice", "snow_block", "packed_ice", "stone"], v, x, y, z, 3)
        return blend(["blue_ice", "packed_ice", "packed_ice", "snow_block"], v, x, y // 3, z, 3, 0.15)

    def floor(x, y, z, b, f):
        d = math.hypot(x, z)
        if d > 14.5 + (b - 0.5) * 5:
            return M + "snow_block"
        # 湖の氷に走るひび
        c = abs(vnoise(np.array(float(x)), np.array(0.0), np.array(float(z)), 5.0, 12) - 0.5)
        return M + ("snow_block" if c < 0.025 else "blue_ice" if spread(b) > 0.62 else "packed_ice")
    cv.paint({"wall": wall, "floor": floor, "ceil": wall})
    # 奥の三段の凍った滝。水の中に灯る青
    for x in range(-11, 12):
        for step, (z0, h) in enumerate(((-16, 5), (-17, 10), (-18, 16))):
            w = 11 - step * 2
            if abs(x) > w:
                continue
            f = 0.7 * math.sin(x * 1.3 + step) + 0.5 * math.sin(x * 2.9)
            z = z0 + int(round(f + x * x / 60))
            for y in range(0, h + int(round(f))):
                for zz in range(-22, z + 1):
                    if cv.inside(x, y, zz) and cv.air[cv.idx(x, y, zz)]:
                        cv.put(x, y, zz, M + ("sea_lantern" if zz < z and hsh(x // 2, y // 3, step, 5) < 0.22 else "blue_ice" if (x + step) % 3 == 0 else "packed_ice"))
            top = h + int(round(f))
            cv.putif_air(x, top, z, M + "snow[layers=%d]" % (2 + int(hsh(x, step, 1) * 5)))
    # 天井の大きなつらら (戦う真ん中の上は短い) と、壁ぎわの氷の柱
    ice = ["packed_ice", "packed_ice", "blue_ice", "ice"]
    for k in range(26):
        a, d = k * 2.4, 4 + 13 * math.sqrt(hsh(k, 6, 6))
        x, z = d * math.cos(a), d * math.sin(a)
        top = cv.ceil_y(int(x), int(z), 6)
        cv.crystal((x, top + 1, z), (x, top - (3 if d < 9 else 6) - hsh(k, 7, 7) * 5, z), 1.0 + (d > 9) * 0.9, ice)
    for k, a in enumerate((20, 52, 128, 160, 200, 340)):
        x, z = 15.8 * math.cos(math.radians(a)), 15.8 * math.sin(math.radians(a))
        cv.crystal((x, -1, z), (x * 0.96, 4 + 5 * hsh(k, 1, 9), z * 0.96), 2.0, ["snow_block", "packed_ice", "blue_ice", "ice"])
    marks_big(cv, view=((8, 4, 14), (-2, 5, -12)))
    cv.glow(15, 5, high=15)
    return cv


# ====================================================================== 熔岩の管の坑: 柱状の岩の円い谷
def deep_lava_boss():
    cv = Hall(-31, 31, -8, 28, -31, 31, 8031)
    cv.carve(lambda X, Y, Z: (np.hypot(X, Z) / 23) ** 2 + (np.clip(Y, 0, 99) / 21) ** 2 + (vnoise(X, Y, Z, 6.0, 4) - 0.5) * 0.25 <= 1, y0=0)
    cv.tunnel([(0, 0, 20), (0, 0, 29)], 2.0, 4.2, seed=32)

    def cell(x, z):
        """六角に近い石柱の番号と真ん中"""
        s = 3.0
        q = round(z / (s * 0.87))
        p = round(x / s - (q % 2) * 0.5)
        return p, q, (p + (q % 2) * 0.5) * s, q * s * 0.87

    def tone(x, y, z):
        p, q, _, _ = cell(x, z)
        h = hsh(p, q, 3)
        return M + ("basalt[axis=y]" if h < 0.45 else "polished_basalt[axis=y]" if h < 0.75 else "smooth_basalt" if h < 0.9 else "blackstone")
    cv.paint({"wall": lambda x, y, z, b, f: tone(x, y, z), "ceil": lambda x, y, z, b, f: tone(x, y, z),
              "floor": lambda x, y, z, b, f: tone(x, y, z) if hsh(*cell(x, z)[:2], 8) < 0.6 else M + "smooth_basalt"})
    # まわりの石柱: 外ほど高い階段状。入口は通す
    for x in range(-24, 25):
        for z in range(-24, 25):
            p, q, cx, cz = cell(x, z)
            d = math.hypot(cx, cz)
            if d < 14.5 or (abs(cx) <= 4.5 and cz > 0):
                continue
            h = int((d - 14) * 1.25 + hsh(p, q, 5) * 4)
            for y in range(0, h):
                if cv.is_air(x, y, z):
                    cv.put(x, y, z, tone(x, y, z))
    # 天井から下がる石柱
    for x in range(-22, 23):
        for z in range(-22, 23):
            p, q, cx, cz = cell(x, z)
            L = int(hsh(p, q, 11) ** 2 * (5 if math.hypot(cx, cz) < 9 else 9))
            top = cv.ceil_y(x, z, 8) if cv.is_air(x, 8, z) else 0
            for y in range(top - L + 1, top + 1):
                if y > 8 and cv.is_air(x, y, z):
                    cv.put(x, y, z, tone(x, y, z))
    # 奥の熔岩の湖 (主が潜る所) と、二すじの熔岩の滝
    for (x, y, z) in list(cv.mats):
        if y == -1 and cv.is_air(x, 0, z) and z < -8 and abs(x) > 4:
            cv.mats[(x, -1, z)] = LAVA
            cv.mats[(x, -2, z)] = M + "magma_block"
    for s in (-1, 1):
        for w in range(0, 2):
            x, z = s * (11 + w), -13
            top = cv.ceil_y(x, z, 1)
            for y in range(0, top + 1):
                cv.put(x, y, z, LAVA_FALL)
    for (cx, cz) in ((-16, 3), (16, 5), (-14, 12), (15, -4)):
        for x in range(cx - 3, cx + 4):
            for z in range(cz - 3, cz + 4):
                if math.hypot(x - cx, z - cz) < 3.2 and math.hypot(x, z) > 13:
                    for y in range(0, 14):
                        if cv.inside(x, y, z) and cv.air[cv.idx(x, y, z)] and not cv.is_air(x, y, z):
                            cv.put(x, y, z, K.AIR)
                    if cv.is_air(x, 0, z):
                        cv.put(x, -1, z, LAVA)
                        cv.put(x, -2, z, M + "magma_block")
        for y in range(0, 12):
            if math.hypot(cx * 1.16, cz * 1.16) < 20 and cv.is_air(int(cx * 1.16), y, int(cz * 1.16)):
                cv.put(int(cx * 1.16), y, int(cz * 1.16), LAVA_FALL)
    # 冷えた皮の割れ目 (灯る石は壁ぎわだけ)
    for k in range(10):
        a = math.radians(k * 36 + 12)
        cv.put(int(round(14.6 * math.cos(a))), 0 if math.sin(a) > -0.4 else 1, int(round(14.6 * math.sin(a))), M + "shroomlight") if abs(math.cos(a)) > 0.35 else None
    marks_big(cv, exit_=(0, 0, 10), view=((8, 4, 13), (-3, 3, -11)))
    cv.glow(14, 5, high=13)
    return cv


# ====================================================================== 小ダンジョン: 骨の坑 (冷えの戸)
def ch1_bone_pit_boss():
    cv = Hall(-28, 28, -6, 26, -28, 34, 6500)
    # 段々に掘り下げた坑の底
    for (r, y) in ((15.5, 0), (18.5, 4), (21.5, 9)):
        cv.carve(lambda X, Y, Z, r=r, y=y: (np.hypot(X, Z) + (vnoise(X, Y, Z, 5.0, 2) - 0.5) * 2.2 <= r) & (Y >= y) & (Y <= 20 - (np.hypot(X, Z) / 7) ** 2), y0=y)
    cv.tunnel([(0, 0, 28), (0, 0, 14)], 1.8, 4.2, seed=501)
    cv.cut(-1, 1, 0, 6, -20, -13)
    cv.room(0, -21, 4, 4, 6, 0, seed=504)
    cv.paint(rock(["stone", "andesite", "tuff", "stone", "cobbled_deepslate", "deepslate"], ["coarse_dirt", "gravel", "stone", "packed_mud"], ["deepslate", "tuff"],
                  layers=(9, "bone_block[axis=x]"), seed=5))
    # 段の縁の木の柵と、縁に渡した足場
    for (r, y) in ((15.9, 4), (18.9, 9)):
        for k in range(150):
            a = 2 * math.pi * k / 150
            x, z = int(round(r * math.cos(a))), int(round(r * math.sin(a)))
            if cv.is_air(x, y, z) and not cv.is_air(x, y - 1, z) and math.sin(a) > -0.75:
                cv.put(x, y, z, fence("spruce") if hsh(x, y, z, 2) < 0.8 else M + "spruce_log[axis=y]")
    for a in (25, 80, 155, 205, 335):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        x, z = int(round(14 * c)), int(round(14 * s))
        if abs(x) < 4:
            continue
        for y in range(0, 12):
            cv.put(x, y, z, M + ("stripped_spruce_log[axis=y]" if y % 4 == 3 else "spruce_log[axis=y]"))
        for t in range(1, 6):
            cv.putif_air(int(round((14 + t) * c)), 11, int(round((14 + t) * s)), M + "spruce_planks")
        cv.putif_air(int(round(13 * c)), 9, int(round(13 * s)), lantern(True))
        cv.putif_air(int(round(13 * c)), 10, int(round(13 * s)), M + "spruce_log[axis=y]")
    for (a, y0, y1, r) in ((8, 0, 4, 16), (172, 0, 4, 16), (52, 4, 9, 19), (128, 4, 9, 19)):      # 段へ上る梯子
        cv.ladder_near(r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), y0, y1, M + "spruce_log[axis=y]")
    # 奥の大戸: 深層岩の枠、少し開いた二枚の戸、すき間からもれる冷気
    for x in range(-8, 9):
        for y in range(0, 14):
            ax = abs(x)
            z = -14 if ax >= 7 or y >= 12 else -15
            if ax <= 1 and y <= 9:
                continue
            if ax >= 7 or y >= 12:
                s = "chiseled_deepslate" if (ax in (7, 8) and y % 5 == 4) or (y == 12 and x % 4 == 0) else "deepslate_bricks"
            elif ax == 2 or (y - x) % 9 == 0 and hsh(x, y, 1) < 0.7:
                s = "blue_ice" if hsh(x, y, 2) < 0.6 else "packed_ice"
            elif ax in (4, 5) and 3 <= y <= 9 and (ax + y) % 2 == 0:
                s = "chiseled_deepslate"
            else:
                s = "polished_deepslate"
            for zz in range(-17, z + 1):
                cv.put(x, y, zz, M + s)
    for (x, y, z) in list(cv.mats):
        if z < -17 and abs(x) < 7 and hsh(x, y, z, 3) < 0.55:
            cv.mats[(x, y, z)] = M + ("packed_ice" if hsh(x, y, z, 4) < 0.6 else "blue_ice")
    tan_floor(cv, lambda x, z: "packed_ice" if z < -10 and abs(x) < 5 and hsh(x, 1, z, 5) < 0.35 + (-10 - z) * 0.05 else None)
    cv.put(-3, 0, -22, M + "sea_lantern")
    cv.put(3, 0, -22, M + "sea_lantern")
    marks_mini(cv, "sign.skyabyss.ch1_cold_door")
    for x in (-4, 4):
        cv.column(x, -11, 0, 2, M + "deepslate_bricks", r=0)
        cv.put(x, 2, -11, lantern(soul=True))
    cv.glow(11, 6, high=9)
    return cv


# ====================================================================== 小ダンジョン: 割れ殻の洞 (空の見える割れ目と、割れた大貝)
def ch1_cleft_shell_cave_boss():
    cv = Hall(-26, 26, -6, 34, -28, 34, 6597)

    def cleft(X, Y, Z):
        n = (vnoise(X, Y, Z, 6.0, 3) - 0.5) * 4
        w = np.where(Y < 7, 14.5, 14.5 - (Y - 7) * 0.62) + n * 0.6      # 上ほど狭い割れ目
        c = np.sin(Z * 0.16) * np.clip(Y - 6, 0, 30) * 0.18
        return (np.abs(X - c) <= np.maximum(w, 0.8)) & (np.abs(Z) <= 16 + n * 0.5 - np.clip(Y - 10, 0, 30) * 0.12)
    cv.carve(cleft, y0=0, y1=31)
    cv.tunnel([(0, 0, 28), (0, 0, 14)], 1.8, 4.2, seed=501)
    cv.tunnel([(0, 0, -14), (0, 0, -20)], 1.6, 4.0, seed=503)
    cv.room(0, -21, 3, 3, 5, 0, seed=504)
    cv.paint(rock(["tuff", "stone", "calcite", "tuff", "stone"], ["moss_block", "tuff", "gravel", "moss_block"], ["tuff", "stone"], layers=(6, "polished_tuff"), seed=8))
    # 割れ目の上の空の光
    for (x, y, z) in list(cv.mats):
        if y >= 28 and cv.inside(x, y - 1, z) and cv.air[cv.idx(x, y - 1, z)]:
            cv.mats[(x, y, z)] = M + "sea_lantern" if (x + z) % 2 else M + "light_blue_stained_glass"
    # 奥の割れた大貝: 扇のすじ。真ん中は割れて道になる
    for k in range(-9, 10):
        a = math.radians(90 + k * 9.0)
        broke = abs(k) == 0
        L = 13.5 - (3.5 if k in (3, 4, -7) else 0)
        s = "calcite" if k % 2 else "pink_terracotta"
        if broke:
            continue
        cv.line((3.2 * math.copysign(1, k), 0, -15), (L * math.cos(a), L * math.sin(a), -14.5 + 3.0 * math.sin(a)), 1.15,
                lambda x, y, z, t, s=s: M + ("white_terracotta" if int(math.hypot(x, y)) in (6, 11) else s) if abs(x) > 1 or y > 5 else None)
    for (x, z) in ((-10, -9), (11, -7), (-12, 6), (12, 8)):
        # 落ちた殻のかけら
        cv.line((x, 0, z), (x + (3 if x < 0 else -1), 3, z - 3), 1.2, lambda x, y, z, t: M + ("calcite" if int(t * 6) % 2 else "pink_terracotta"), 0.5,
                keep=lambda x, y, z: math.hypot(x, z) > 11.5)
    # 光の落ちる所の草と、垂れるつた
    for (x, y, z) in list(cv.mats):
        if y == -1 and cv.is_air(x, 0, z) and cv.mats[(x, y, z)].endswith("moss_block") and math.hypot(x, z) > 5:
            h = hsh(x, 3, z, 6)
            if h < 0.16:
                cv.put(x, 0, z, M + ("fern" if h < 0.05 else "moss_carpet" if h < 0.12 else "azalea" if math.hypot(x, z) > 12 else "short_grass"))
    for k in range(40):
        x, z = int(hsh(k, 1, 5) * 26) - 13, int(hsh(k, 2, 5) * 28) - 14
        top = cv.ceil_y(x, z, 5)
        if top < 26 and cv.is_air(x, top, z):
            for y in range(top - 1 - int(hsh(k, 3, 5) * 5), top + 1):
                cv.putif_air(x, y, z, M + "cave_vines_plant[berries=%s]" % ("true" if hsh(x, y, z, 6) < 0.3 else "false"))
    marks_mini(cv)
    cv.glow(11, 6, high=12)
    return cv


# ====================================================================== 小ダンジョン: 沈んだ塩の蔵 (八角の宝蔵)
def ch2_salt_vault_boss():
    cv = Hall(-26, 26, -6, 24, -28, 34, 6694)
    T = math.pi / 8
    cv.drum(0, 0, 15.6, 0, 8, 8, 8, 0)
    for k in range(8):                          # 八つの壁のくぼみ (塩の棚)
        a = k * math.pi / 4
        if k in (2, 6):
            continue
        cx, cz = 16.5 * math.cos(a), 16.5 * math.sin(a)
        cv.carve(lambda X, Y, Z: (np.abs((X - cx) * math.cos(a) + (Z - cz) * math.sin(a)) <= 2.2) & (np.abs(-(X - cx) * math.sin(a) + (Z - cz) * math.cos(a)) <= 3.2)
                 & (Y <= 5 + np.sqrt(np.clip(9 - (-(X - cx) * math.sin(a) + (Z - cz) * math.cos(a)) ** 2, 0, 9)) * 0.7), y0=0, y1=9)
    cv.vault(-2, 2, 14, 31, 0, 3, 2)
    cv.vault(-2, 2, -24, -14, 0, 3, 2)

    def floor(x, y, z, b, f):
        d, a = math.hypot(x, z), math.atan2(z, x)
        star = 6.5 + 4.5 * abs(((a / (math.pi / 4)) % 1) - 0.5) * 2
        if abs(d - star) < 0.7 or abs(d - 13.4) < 0.6:
            return M + "dark_prismarine"
        return M + ("smooth_quartz" if d < star else "cut_sandstone" if (x + z) % 5 else "chiseled_sandstone")
    cv.paint(masonry([(4, "smooth_sandstone"), (1, "prismarine_bricks"), (2, "cut_sandstone")], floor, lambda x, y, z, b, f: M + "smooth_sandstone",
                     plinth="prismarine_bricks", worn="calcite", wear=0.09))
    # 角の付け柱から屋根の頂へ集まる八本の骨
    for k in range(8):
        a = k * math.pi / 4 + T
        x, z = 15.4 * math.cos(a), 15.4 * math.sin(a)
        cv.column(int(round(x)), int(round(z)), 0, 8, M + "prismarine_bricks", M + "dark_prismarine", None)
        for i in range(60):
            t = i / 59
            d = 15.4 * (1 - t)
            y = 8 + 8 * math.sqrt(max(0, 1 - (d / 15.8) ** 2)) - 0.6
            for dy in (0, 1):
                cv.put(int(round(d * math.cos(a))), int(round(y)) - dy + 1, int(round(d * math.sin(a))), M + "prismarine_bricks")
    cv.line((0, 15, 0), (0, 13, 0), 1.6, M + "sea_lantern", 0.6)
    for k in range(8):
        a = k * math.pi / 4
        cv.drop(int(round(8 * math.cos(a))), int(round(8 * math.sin(a))), 12, 1 + k % 2, lantern(True))
    # 棚の塩と壺、隅に育った塩の結晶
    for k in (0, 1, 3, 4, 5, 7):
        a = k * math.pi / 4
        for w in range(-2, 3):
            x, z = int(round(17 * math.cos(a) - w * math.sin(a))), int(round(17 * math.sin(a) + w * math.cos(a)))
            for y in range(0, 2 + int(hsh(k, w, 1) * 3)):
                cv.putif_air(x, y, z, M + ("calcite" if hsh(x, y, z, 2) < 0.6 else "quartz_block"))
            if w % 2:
                cv.putif_air(int(round(15.5 * math.cos(a) - w * math.sin(a))), 0, int(round(15.5 * math.sin(a) + w * math.cos(a))),
                             M + "decorated_pot[cracked=false,facing=north,waterlogged=false]")
        if k % 2:
            for j in range(4):
                b = a + (j - 1.5) * 0.12
                cv.crystal((17 * math.cos(b), 0, 17 * math.sin(b)), (14 * math.cos(b), 3 + hsh(k, j, 3) * 4, 14 * math.sin(b)), 0.9, ["calcite", "quartz_block", "white_stained_glass"])
    marks_mini(cv, "sign.skyabyss.ch2_salt_wall")
    for x in (-3, 3):
        cv.column(x, -12, 0, 3, M + "quartz_pillar[axis=y]", r=0)
        cv.put(x, 3, -12, M + "sea_lantern")
    cv.glow(10, 6, high=9)
    return cv


# ====================================================================== 小ダンジョン: 避雷の塔の跡 (銅の間)
def storm_ruin_boss():
    cv = Hall(-26, 26, -6, 24, -28, 34, 6791)
    cv.cut(-15, 15, 0, 12, -15, 15)
    for x in range(-12, 13, 6):                  # 格天井のくぼみ
        for z in range(-12, 13, 6):
            cv.cut(x - 2, x + 2, 13, 14, z - 2, z + 2)
    for z in (-10, 0, 10):                       # 両脇の高い窓のくぼみ
        for s in (-1, 1):
            cv.vault(*sorted((s * 16, s * 18)), z - 2, z + 2, 2, 6, 2, "x")
    cv.vault(-2, 2, 15, 31, 0, 3, 2)
    cv.vault(-2, 2, -24, -15, 0, 3, 2)

    def floor(x, y, z, b, f):
        d = math.hypot(x, z)
        if abs(d - 10.5) < 0.6 or abs(d - 4.5) < 0.6 or (10.5 < d < 15 and (abs(x) == abs(z) or x == 0 or z == 0)):
            return M + "waxed_cut_copper"
        return M + ("polished_diorite" if (x // 3 + z // 3) % 2 else "polished_andesite")
    cv.paint(masonry([(4, "polished_diorite"), (1, "waxed_exposed_cut_copper"), (3, "calcite"), (1, "waxed_oxidized_cut_copper")], floor,
                     lambda x, y, z, b, f: M + ("waxed_oxidized_copper" if y >= 14 else "waxed_oxidized_cut_copper"), plinth="polished_andesite", worn="diorite"))
    for s in (-1, 1):
        for z in (-10, 0, 10):
            for zz in range(z - 2, z + 3):
                for y in range(2, 10):
                    if cv.is_air(s * 18, y, zz):
                        cv.put(s * 18, y, zz, M + ("light_blue_stained_glass" if y % 3 else "white_stained_glass"))
                        cv.mats[(s * 19, y, zz)] = M + "sea_lantern" if y % 2 else M + "calcite"
        for z in (-15, -5, 5, 15):
            for y in range(0, 13):
                cv.fill(s * 15, s * 14, y, y, z - (z > 0), z - (z > 0) + 1, M + ("waxed_chiseled_copper" if y in (0, 12) else "waxed_oxidized_copper"))
    # 格天井の灯り
    for x in range(-12, 13, 6):
        for z in range(-12, 13, 6):
            cv.put(x, 14, z, bulb("waxed_oxidized_copper_bulb") if (x + z) % 12 == 0 else bulb())
    # 壇の両脇の、雷をためる二本の塔 (銅の輪を重ねる)
    for cx in (-9, 9):
        for y in range(0, 12):
            cv.put(cx, y, -11, M + "waxed_copper_block")
            for dx in range(-3, 4):
                for dz in range(-3, 4):
                    d = math.hypot(dx, dz)
                    r = {0: 3.2, 1: 2.3, 4: 2.4, 7: 2.9, 10: 2.0}.get(y)
                    if r and r - (3 if y < 2 else 1.1) < d <= r:
                        cv.put(cx + dx, y, -11 + dz, M + ("waxed_cut_copper" if y < 2 else "waxed_exposed_copper"))
        cv.put(cx, 12, -11, rod())
        for y in (4, 7, 10):
            for (dx, dz) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                cv.putif_air(cx + dx, y, -11 + dz, bulb())
    for (x, z) in ((-13, 13), (13, 13), (-13, 2), (13, 2)):
        cv.put(x, 0, z, M + "waxed_copper_block")
        cv.put(x, 1, z, rod())
        cv.put(x, 2, z, rod())
    marks_mini(cv, "sign.skyabyss.ch3_vault")
    cv.glow(10, 6, high=9)
    return cv


# ====================================================================== 小ダンジョン: 焼けた見張り塔 (焼け落ちた塔の頂)
def ch3_scorched_watch_boss():
    cv = Hall(-26, 26, -6, 30, -28, 34, 6888)
    cv.carve(lambda X, Y, Z: (np.hypot(X, Z) <= np.where(Y <= 10, 15.6, 15.6 - (Y - 10) * 0.95)), y0=0, y1=25)
    for k in range(8):                           # 細長い狭間
        a = 2 * math.pi * k / 8 + math.pi / 8
        cv.carve(lambda X, Y, Z: (np.abs(-X * math.sin(a) + Z * math.cos(a)) <= 1.1) & ((X * math.cos(a) + Z * math.sin(a)) > 13), -19, 19, 3, 8, -19, 19)
    cv.carve(lambda X, Y, Z: np.hypot(X, Z) <= 18.6, y0=20, y1=20, val=False)
    cv.vault(-2, 2, 14, 31, 0, 3, 2)
    cv.vault(-2, 2, -24, -14, 0, 3, 2)

    def floor(x, y, z, b, f):
        if y > 0:                                # 狭間の敷居
            return M + "polished_deepslate"
        if spread(b) > 0.66:
            return M + ("black_concrete" if hsh(x, 1, z, 4) < 0.35 else "coal_block" if hsh(x, 2, z, 4) < 0.12 else "deepslate_tiles")
        return M + ("dark_oak_planks" if hsh(x // 4, 0, z, 3) < 0.8 else "stripped_dark_oak_wood[axis=x]")
    cv.paint(masonry([(3, "deepslate_bricks"), (1, "polished_deepslate"), (2, "cobbled_deepslate")], floor,
                     lambda x, y, z, b, f: M + ("blackstone" if f < 0.5 else "deepslate_tiles"), plinth="polished_blackstone", worn="cracked_deepslate_bricks", wear=0.12))
    char = lambda x, y, z, t=0: M + ("polished_basalt[axis=y]" if hsh(x, y // 3, z, 6) < 0.18 else "stripped_dark_oak_wood[axis=y]" if hsh(x, y // 4, z, 7) < 0.16 else "basalt[axis=y]")  # noqa: E731
    # 壁の柱と、頂へ集まる黒く焼けた垂木。三本は途中で折れて落ちている
    for k in range(12):
        a = 2 * math.pi * k / 12 + math.pi / 12
        c, s = math.cos(a), math.sin(a)
        cv.line((15 * c, 0, 15 * s), (15 * c, 10, 15 * s), 0.8, char)
        if k in (1, 6, 9):
            cv.line((14.6 * c, 10, 14.6 * s), (11 * c, 14, 11 * s), 0.8, char, 0.3)
            cv.line((14.4 * c, 5, 14.4 * s), (11.5 * math.cos(a + 0.5), 0, 11.5 * math.sin(a + 0.5)), 0.7, char, keep=lambda x, y, z: math.hypot(x, z) > 11.4)
        else:
            cv.line((14.8 * c, 10, 14.8 * s), (1.5 * c, 23.5, 1.5 * s), 0.8, char)
    for r, y in ((9.3, 15), (5, 19.5)):
        for k in range(120):
            a = 2 * math.pi * k / 120
            if hsh(k // 9, int(r), 4) < 0.75:
                cv.put(int(round(r * math.cos(a))), int(y), int(round(r * math.sin(a))), char(k, y, 1))
    # 消えた大きな火皿 (鎖で宙に)
    for x in range(-5, 6):
        for z in range(-5, 6):
            d = math.hypot(x, z)
            if d <= 4.6:
                b = 9 + int(round((d / 4.6) ** 2 * 3))
                cv.put(x, b, z, M + ("polished_blackstone" if d > 3.8 else "blackstone"))
                if d > 3.8:
                    cv.put(x, b + 1, z, M + "chiseled_polished_blackstone")
                else:
                    for y in range(b + 1, 12):
                        cv.put(x, y, z, M + ("coal_block" if hsh(x, y, z, 3) < 0.4 else "gray_concrete"))
    for (x, z) in ((-4, 0), (4, 0), (0, -4), (0, 4)):
        for y in range(14, 20):
            cv.putif_air(x, y, z, CHAIN_Y)
    # 狭間の外の白い光と、床の灰・消えた焚き火
    for (x, y, z) in list(cv.mats):
        if 3 <= y <= 8 and math.hypot(x, z) > 18.4 and abs(x) > 4 and any(cv.is_air(x + dx, y, z + dz) for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            cv.mats[(x, y, z)] = M + "sea_lantern"
    for k in range(8):
        a = 2 * math.pi * k / 8 + math.pi / 8
        for y in range(3, 9):
            for w in (-1, 0, 1):
                x, z = int(round(17 * math.cos(a) - w * math.sin(a))), int(round(17 * math.sin(a) + w * math.cos(a)))
                cv.putif_air(x, y, z, M + "light_gray_stained_glass")
    for k, (x, z) in enumerate(((-12, 5), (12, 6), (-10, -9), (11, -8))):
        cv.rubble(x, z, 0, 2.4, ["cobbled_deepslate", "blackstone", "black_concrete"], 20 + k)
    marks_mini(cv)
    for x in (-3, 3):
        cv.put(x, 0, -12, M + "polished_deepslate")
        cv.put(x, 1, -12, lantern())
    cv.glow(14, 5, high=12)
    return cv


# ====================================================================== 小ダンジョン: 消えた炉の坑 (大炉の腹の中)
def ch4_dead_forge_pit_boss():
    cv = Hall(-26, 26, -6, 30, -28, 34, 6985)

    def belly(X, Y, Z):
        # 炉の腹: 下がすぼみ、真ん中がふくらみ、上へ細くなる
        r = np.interp(Y, [0, 2, 9, 14, 26], [15.2, 16, 17.2, 14, 6])
        return np.hypot(X, Z) <= r
    cv.carve(belly, y0=0, y1=26)
    n = 8
    for k in range(n):                           # 風を吹き込む穴
        a = 2 * math.pi * (k + 0.5) / n
        cv.carve(lambda X, Y, Z: (-X * math.sin(a) + Z * math.cos(a)) ** 2 + (Y - 4) ** 2 <= 4.2, y0=2, y1=6, val=True) if False else \
            cv.tunnel([(14 * math.cos(a), 3, 14 * math.sin(a)), (21 * math.cos(a), 5, 21 * math.sin(a))], 1.6, 3.4, rough=0.03, seed=5)
    cv.vault(-2, 2, 14, 31, 0, 3, 2)
    cv.vault(-2, 2, -24, -14, 0, 3, 2)

    def wall(x, y, z, b, f):
        course = y % 5
        if course == 0:
            return M + "polished_blackstone"
        heat = 1 - min(1.0, max(0.0, y) / 20) + (f - 0.5) * 0.5      # 下ほど焼けた色
        if hsh(x, y, z, 5) < 0.06:
            return M + "gilded_blackstone"
        return M + ("bricks" if heat > 0.72 else "tuff_bricks" if heat > 0.3 else "polished_tuff" if hsh(x, y, z, 6) < 0.2 else "deepslate_bricks")

    def floor(x, y, z, b, f):
        # 固まった鉄のたまり
        v = spread(b) + 0.35 * (1 - math.hypot(x, z) / 12)
        if v > 0.86:
            return M + ("iron_block" if hsh(x, 1, z, 3) < 0.25 else "light_gray_concrete")
        if v > 0.78:
            return M + "gray_concrete"
        return blend(["smooth_basalt", "tuff", "polished_deepslate", "tuff"], spread(f), x, y, z, 4)
    cv.paint({"wall": wall, "floor": floor, "ceil": wall})
    for k in range(n):
        a = 2 * math.pi * (k + 0.5) / n
        c, s = math.cos(a), math.sin(a)
        cx, cz = 16.4 * c, 16.4 * s
        for j in range(24):                      # 穴の縁の鉄の輪
            t = 2 * math.pi * j / 24
            u, v = 2.5 * math.cos(t), 2.3 * math.sin(t)
            cv.put(int(round(cx - s * u)), int(round(4.6 + v)), int(round(cz + c * u)), M + "polished_blackstone")
            cv.put(int(round(cx - s * u - c)), int(round(4.6 + v)), int(round(cz + c * u - s)), M + ("chiseled_polished_blackstone" if j % 3 == 0 else "polished_blackstone"))
        cv.put(int(round(20 * c)), 5, int(round(20 * s)), M + "shroomlight")
        cv.put(int(round(19 * c)), 6, int(round(19 * s)), M + "magma_block")
        # 穴からこぼれて固まった滓
        cv.line((15.5 * c, 3, 15.5 * s), (13 * c, 0, 13 * s), 1.0, lambda x, y, z, t: M + ("magma_block" if hsh(x, y, z, 2) < 0.12 else "smooth_basalt"), 0.2,
                keep=lambda x, y, z: math.hypot(x, z) > 12)
    # 上から吊られた大きな坩堝。口から垂れて固まった鉄
    for y in range(10, 17):
        r = np.interp(y, [10, 11, 16], [2.2, 3.6, 4.6])
        for x in range(-6, 7):
            for z in range(-6, 7):
                d = math.hypot(x, z)
                if d <= r and (d > r - 1.2 or y == 10):
                    cv.put(x, y, z, M + ("chiseled_polished_blackstone" if y == 13 else "polished_blackstone_bricks" if y % 2 else "polished_blackstone"))
                elif d <= r and y < 16:
                    cv.put(x, y, z, M + "light_gray_concrete")
    cv.line((5, 16, 1), (5.4, 8, 1), 0.7, M + "iron_block", 0.7)
    for (x, z) in ((-4, 0), (4, 0), (0, -4), (0, 4)):
        for y in range(17, 27):
            cv.putif_air(x, y, z, CHAIN_Y)
    marks_mini(cv, "sign.skyabyss.ch4_forge")
    for x in (-3, 3):
        cv.put(x, 0, -12, M + "polished_blackstone_bricks")
        cv.put(x, 1, -12, lantern())
    cv.glow(14, 5, high=13)
    return cv


def build(name):
    """主の間を組み、撮影の立ち位置を一番ひらけた所に決める"""
    cv = HALLS[name]()
    big = "view_lair" in cv.marks
    to = cv.marks["view_lair_to" if big else "dais"]
    spots = [(x, y, z) for z in (15, 13, 11, 9) for y in (3, 4, 2, 6) for x in (7, -7, 4, -4, 10, -10, 1)]
    cv.mark("view_lair" if big else "view_dais", *A.best_view(cv, to, spots))
    return cv


HALLS = {
    "bone_pit": bone_pit_boss, "tide_cave": tide_cave_boss, "storm_hollow": storm_hollow_boss, "molten_mine": molten_mine_boss,
    "deep_fort": deep_fort_boss, "deep_temple": deep_temple_boss, "deep_ice": deep_ice_boss, "deep_lava": deep_lava_boss,
    "ch1_bone_pit": ch1_bone_pit_boss, "ch1_cleft_shell_cave": ch1_cleft_shell_cave_boss, "ch2_salt_vault": ch2_salt_vault_boss,
    "storm_ruin": storm_ruin_boss, "ch3_scorched_watch": ch3_scorched_watch_boss, "ch4_dead_forge_pit": ch4_dead_forge_pit_boss,
}
