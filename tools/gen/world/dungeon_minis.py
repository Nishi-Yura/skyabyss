# -*- coding: utf-8 -*-
"""小ダンジョン 6 つの道中 (docs/design/55 の 6)。間取りも建物も一つずつ別。

  build_mini_dungeons.py の "1" がここの FLOORS を呼ぶ
どれも守ること (MiniDungeons.java と自己テスト):
  entry・cp・leave → 部屋 a → door_1_cleara → 部屋 b → door_2_clearb → 部屋 c → door_3_clearc → next
  宝箱 2 つ。pack は骨の坑と消えた炉の坑、温石の台 warm_stand は消えた炉の坑。扉は鉄格子の箱で、横から抜けられない
  部屋は 17 マスまで近づくと起きる (高さの差が 10 未満のとき)
"""
import math

import numpy as np

import build_dungeons as B
import dungeon_kit as K
from dungeon_arch import CHAIN_Y, FALL, LAVA, LAVA_FALL, WATER, M, Hall, blend, bulb, masonry, rock, rod, spread
from dungeon_kit import fence, hsh, lantern, slab, stair, vnoise


# ====================================================================== 共通
def stands(cv, x, y, z):
    return cv.is_air(x, y, z) and cv.is_air(x, y + 1, z) and not cv.is_air(x, y - 1, z)


def foes(cv, room, c, rx, rz, kinds, seed, step=2):
    """部屋の中ほどの輪に、立てる所を選んで敵の印を置く。c = 部屋の真ん中 (x, y, z)"""
    cx, y, cz = c
    cv.mark(f"room_{room}", cx, y, cz)
    used = []
    for i, kind in enumerate(kinds):
        best = None
        for j in range(60):
            a = 2 * math.pi * (i + hsh(i, j, seed) * 0.8) / len(kinds)
            r = 0.35 + 0.5 * hsh(j, i, seed + 1)
            x, z = int(round(cx + math.cos(a) * rx * r)), int(round(cz + math.sin(a) * rz * r))
            fy = next((yy for yy in (y, y + 1, y - 1, y + 2, y - 2)[:1 + step * 2] if stands(cv, x, yy, z)), None)
            if fy is None or not all(cv.is_air(x + dx, fy + 1, z + dz) for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                continue
            near = min([math.hypot(x - u, z - v) for u, v in used] or [9])
            if best is None or near > best[0]:
                best = (near, x, fy, z)
            if near >= 3.5:
                break
        _, x, fy, z = best
        used.append((x, z))
        cv.mark(f"foe_{room}_{i + 1}_{kind}", x, fy, z)


def trap(cv, n, kind, x, y, z):
    cv.mark(f"trap_{n}_{kind}", x, y, z)


def start(cv, x=0, y=0, z=1, stone=(-2, 0, -2)):
    cv.mark("entry", x, y, z)
    cv.mark("cp", x, y, z)
    B.leave_stone(cv, *stone)


# ====================================================================== 骨の坑: 坑の駅 → あばらの大広間 → 頭の骨の間
def bone_pit(th):
    cv = Hall(-24, 24, -8, 24, -10, 108, 6101)
    cv.room(0, 0, 5, 5, 5, 0, seed=1)
    cv.tunnel([(0, 0, 4), (0, 0, 10)], 2, 4.2, seed=2)
    cv.cut(-10, 10, 0, 6, 9, 27)                                       # 駅: 木組みの四角い間
    cv.tunnel([(3, 0, 27), (6, -2, 34), (0, -4, 40)], 2, 4.4, seed=3)  # 下り坂
    cv.carve(lambda X, Y, Z: (np.abs(X - 2.5 * np.sin((Z - 40) * 0.09)) / 9.5) ** 2.3 + (np.clip(Y + 4, 0, 99) / 11.5) ** 2.1
             + (vnoise(X, Y, Z, 5.0, 4) - 0.5) * 0.3 <= 1, -16, 18, -4, 12, 38, 68)
    cv.tunnel([(0, -4, 67), (-3, -4, 74)], 2, 4.4, seed=5)
    cv.carve(lambda X, Y, Z: ((X + 3) / 12) ** 2 + (np.clip(Y + 4, 0, 99) / 13) ** 2 + ((Z - 86) / 12.5) ** 2 <= 1, -17, 12, -4, 12, 72, 100)
    cv.tunnel([(-3, -4, 97), (-3, -4, 104)], 2, 4.4, seed=6)

    def wall(x, y, z, b, f):
        if 73 < z < 99:                                                 # 頭の骨の内側
            return M + ("calcite" if hsh(x, y, z, 2) < 0.12 else "bone_block[axis=y]" if spread(b) < 0.8 else "smooth_sandstone")
        if 9 <= z <= 27 and abs(x) <= 11 and y >= 0:
            if y == 3 or x % 5 == 0 and abs(x) < 11 or (z - 9) % 6 == 0 and abs(x) >= 11:
                return M + "stripped_spruce_log[axis=y]"
            return M + "spruce_planks" if hsh(x, y, z, 6) < 0.85 else M + "stone"
        return rock_w(x, y, z, b, f)
    T = rock(["stone", "andesite", "tuff", "stone", "packed_mud"], ["coarse_dirt", "gravel", "packed_mud", "tuff"], ["deepslate", "tuff"], layers=(7, "bone_block[axis=x]"), seed=4)
    rock_w = T["wall"]

    def floor(x, y, z, b, f):
        if 73 < z < 99:
            return M + ("smooth_sandstone" if spread(b) < 0.55 else "calcite" if hsh(x, 1, z, 3) < 0.5 else "bone_block[axis=x]")
        if 9 <= z <= 27 and abs(x) <= 10 and y == -1:
            return M + ("spruce_planks" if x % 4 else "stripped_spruce_wood[axis=z]")
        return T["floor"](x, y, z, b, f)
    cv.paint({"wall": wall, "floor": floor, "ceil": lambda x, y, z, b, f: wall(x, y, z, b, f) if 73 < z < 99 or (9 <= z <= 27 and y > 6) else T["ceil"](x, y, z, b, f)})
    start(cv, stone=(-3, 0, -2))
    for x in (-3, 3):
        cv.column(x, 5, 0, 3, M + "spruce_log[axis=y]", r=0)
    cv.fill(-3, 3, 3, 3, 5, 5, M + "stripped_spruce_log[axis=x]")
    cv.put(0, 2, 5, lantern(True))
    # 駅: 梁・線路・吊り上げの腕木・荷
    for z in (10, 15, 20, 25):
        for x in (-10, 10):
            cv.column(x, z, 0, 6, M + "spruce_log[axis=y]", r=0)
        cv.fill(-10, 10, 6, 6, z, z, M + "spruce_log[axis=x]")
        for x in (-7, 7):
            cv.put(x, 5, z, lantern(True))
        for s in (-1, 1):
            cv.put(s * 9, 5, z, M + "stripped_spruce_log[axis=x]")
    B.rails_along(cv, [(-4, 0, 11), (-4, 0, 26)])
    cv.fill(5, 9, 0, 0, 17, 22, M + "stone_bricks")                      # 荷を積む台
    cv.fill(5, 5, 0, 0, 17, 22, stair("stone_brick", "east"))
    for (x, y, z, s) in ((7, 1, 18, "barrel[facing=up,open=false]"), (8, 1, 18, "barrel[facing=up,open=false]"), (8, 2, 18, "barrel[facing=south,open=false]"),
                         (8, 1, 20, "bone_block[axis=x]"), (8, 1, 21, "bone_block[axis=x]"), (7, 1, 21, "bone_block[axis=x]"), (8, 2, 21, "bone_block[axis=x]")):
        cv.put(x, y, z, M + s)
    cv.fill(9, 9, 1, 4, 19, 19, M + "spruce_log[axis=y]")
    cv.fill(4, 9, 5, 5, 19, 19, M + "stripped_spruce_log[axis=x]")
    cv.put(4, 4, 19, CHAIN_Y)
    cv.put(4, 3, 19, CHAIN_Y)
    cv.rubble(-8, 24, 0, 2.6, ["stone", "andesite", "tuff"], 3)
    # あばらの大広間: 両側から立つ肋骨と、天井の背骨
    bone = lambda x, y, z: M + ("bone_block[axis=y]" if hsh(x, y, z, 4) > 0.1 else "calcite")  # noqa: E731
    for k, z in enumerate(range(41, 67, 4)):
        cx = int(round(2.5 * math.sin((z - 40) * 0.09)))
        w = 9 if k % 6 else 8
        cv.arch((cx, z), w, 10, -4, "x", bone, depth=1, thick=1.6, power=2.2)
        for u in range(-2, 3):
            cv.put(cx + u, 6, z, bone(u, 6, z))
        cv.put(cx, 5, z, bone(cx, 5, z))
    for z in range(39, 68):
        cx = int(round(2.5 * math.sin((z - 40) * 0.09)))
        for u in (-1, 0, 1):
            cv.put(cx + u, 7, z, bone(u, 7, z))
    B.rails_along(cv, [(-3, -4, 42), (-3, -4, 55)])
    cv.rubble(-3, 57, -4, 2.8, ["stone", "bone_block[axis=x]", "andesite"], 9)
    for (x, z) in ((-5, 46), (8, 52), (-3, 63)):
        B.bone_pile(cv, x, -4, z, x + z)
    for (x, z) in ((-4, 43), (6, 49), (8, 59), (-4, 60)):
        top = cv.ceil_y(x, z, -3)
        cv.put(x, top, z, CHAIN_Y)
        cv.put(x, top - 1, z, lantern(True))
    trap(cv, 1, "rocks", 0, -4, 45)
    trap(cv, 2, "rocks", 3, -4, 54)
    trap(cv, 3, "rocks", 1, -4, 62)
    # 頭の骨の間: 歯の門・二つの眼の穴・ひびの入った丸屋根
    for x in range(-9, 4):
        if abs(x + 3) >= 3:
            h = 4 - (abs(x + 3) - 3) // 2
            for y in range(h):
                cv.putif_air(x, -4 + y, 76, M + "bone_block[axis=y]")
        for y in range(3 + (abs(x + 3) % 2)):
            cv.putif_air(x, 3 - y + 1, 76, M + ("bone_block[axis=y]" if y < 2 else "calcite"))
    for ex in (-9, 3):                                                   # 奥の壁の眼 (青い灯り)
        for dx in range(-3, 4):
            for dy in range(-3, 4):
                d = math.hypot(dx, dy)
                if d <= 3.3:
                    for z in range(92, 101):
                        q = (ex + dx, 2 + dy, z)
                        if cv.is_air(*q):
                            continue
                        if d <= 2.2 and q in cv.mats:
                            cv.mats[q] = M + ("sea_lantern" if d < 0.9 else "cyan_stained_glass" if d < 1.6 else "black_concrete")
                        elif q in cv.mats:
                            cv.mats[q] = M + "smooth_basalt"
    for k in range(9):                                                   # 天井のひび
        a = k * 0.7
        for t in range(9):
            x, z = int(-3 + math.cos(a) * t + math.sin(t * 1.3)), int(86 + math.sin(a) * t)
            y = cv.ceil_y(x, z, -3) + 1
            cv.face(x, y, z, M + "smooth_basalt")
    for (x, z) in ((-11, 84), (5, 84), (-9, 92), (3, 92)):
        cv.column(x, z, -4, 2, M + "bone_block[axis=y]", r=0)
        cv.put(x, -2, z, lantern(soul=True))
    foes(cv, "a", (0, 0, 18), 8, 7, th["foes"]["a"], 11)
    foes(cv, "b", (2, -4, 53), 7, 11, th["foes"]["b"], 12)
    foes(cv, "c", (-3, -4, 86), 9, 8, th["foes"]["c"], 13)
    B.bars(cv, "door_1_cleara", 0, 6, 0, 5, 28, 28)
    B.bars(cv, "door_2_clearb", -5, 2, -4, 1, 71, 71)
    B.bars(cv, "door_3_clearc", -7, 1, -4, 1, 101, 101)
    B.chest(cv, "chest_1", 7, -4, 63, "west")
    B.chest(cv, "chest_2", 5, -4, 88, "west")
    cv.put(-10, -4, 88, M + "barrel[facing=up,open=false]")
    cv.mark("pack", -10, -4, 88)
    cv.mark("next", -3, -4, 104)
    cv.put(-3, -5, 104, M + "sea_lantern")
    cv.mark("view_station", 8, 3, 12)
    cv.mark("view_station_to", -4, 1, 24)
    cv.mark("view_ribs", 2, -2, 41)
    cv.mark("view_ribs_to", 1, 0, 62)
    cv.mark("view_skull", -3, -1, 78)
    cv.mark("view_skull_to", -3, 1, 98)
    cv.glow(10, 6, high=9)
    return cv


# ====================================================================== 割れ殻の洞: 巻き貝の中を、口から芯へ
def cleft_shell(th):
    cv = Hall(-64, 14, -12, 22, -10, 46, 6202)
    CX, CZ, R0, G = -30, 12, 30.0, math.log(2.2)

    def spiral(t):
        """t = 巻き (0 = 口、1 = 一巻き)。芯に向かって細くなる"""
        r = R0 * math.exp(-G * t)
        return CX + r * math.cos(2 * math.pi * t), CZ + r * math.sin(2 * math.pi * t), r * 0.30, r
    cv.room(0, 0, 5, 5, 5, 0, seed=1)
    cv.tunnel([(0, 0, 4), (0, 0, 12)], 3, 5, seed=2)
    SEPTA = (0.245, 0.565, 0.80, 0.985)                                    # 隔ての壁の所

    def tube(X, Y, Z):
        d, a = np.hypot(X - CX, Z - CZ), (np.arctan2(Z - CZ, X - CX) / (2 * np.pi)) % 1.0
        out = np.zeros(np.broadcast(X, Y, Z).shape, bool)
        for turn in (0, 1):
            t = a + turn
            r = R0 * np.exp(-G * t)
            w = r * 0.30
            ok = (t <= 1.04) & (((d - r) / w) ** 2 + (np.clip(Y - 0.0, 0, 99) / (w * 1.25 + 1.5)) ** 2 <= 1)
            sep = np.zeros_like(ok)
            for s in SEPTA:
                bow = s + 0.035 * (((d - r) / w) ** 2)                      # 隔ては口の側へふくらむ弧
                sep |= np.abs(t - bow) * 2 * np.pi * r < 1.0
            hole = (np.abs(d - r) <= 1.8) & (Y <= 3.6)
            out |= ok & (~sep | hole)
        return out
    cv.carve(tube, y0=0, y1=16)
    cv.carve(lambda X, Y, Z: (np.hypot(X - CX, Z - CZ) / 7.4) ** 2 + (np.clip(Y, 0, 99) / 9.5) ** 2 <= 1, y0=0, y1=12)
    ex, ez, _, _ = spiral(1.02)                                            # 最後の巻き → 芯
    cv.tunnel([(ex, 0, ez), (CX + 5, 0, CZ + 1)], 1.7, 3.8, rough=0.05, seed=3)
    # 芯から下へ降りる段 (巻きの下をくぐる)
    for k in range(0, 9):
        cv.cut(CX - 1, CX + 1, -k, 3 if k < 4 else 3 - k + 1, CZ - 1 - k, CZ - 1 - k)
    cv.cut(CX - 1, CX + 1, -8, -5, CZ - 18, CZ - 9)
    cv.room(CX, CZ - 18, 3, 3, 4, -8, seed=4)

    def shell(x, y, z, b, f):
        d, a = math.hypot(x - CX, z - CZ), (math.atan2(z - CZ, x - CX) / (2 * math.pi)) % 1.0
        if y < -1 and d < 20 and z < CZ:
            return M + ("tuff" if spread(b) < 0.6 else "calcite")
        if z < 6 and x > -7:
            return M + ("tuff" if spread(b) < 0.5 else "stone")
        # 殻の色: 巻きに沿う縞 (外ほど桃、芯ほど白)
        k = int((a + (0 if d > 18 else 1)) * 34 + math.sin(y * 0.5) * 0.7)
        if k % 5 == 0:
            return M + "terracotta" if d > 18 else M + "pink_terracotta"
        return M + ("pink_terracotta" if d > 24 and k % 5 in (1, 4) else "white_terracotta" if k % 5 in (1, 4) else "calcite")

    def floor(x, y, z, b, f):
        if y < -1 or z < 6 and x > -7:
            return M + ("moss_block" if spread(b) < 0.4 else "tuff")
        return M + ("sand" if spread(b) < 0.45 else "smooth_quartz" if spread(b) < 0.7 else "calcite")
    cv.paint({"wall": shell, "floor": floor, "ceil": shell})
    # 隔ての穴の縁
    for i, s in enumerate(SEPTA):
        x, z, w, r = spiral(s)
        a = 2 * math.pi * s
        for u in (-2.4, 2.4):
            cv.line((x + math.cos(a) * u, 0, z + math.sin(a) * u), (x + math.cos(a) * u, 4, z + math.sin(a) * u), 0.5, M + "quartz_pillar[axis=y]")
    # 隔てごとの真珠の灯りと、住み着いた草と結晶
    for t in (0.06, 0.12, 0.18, 0.31, 0.38, 0.45, 0.51, 0.62, 0.68, 0.74, 0.86, 0.93):
        x, z, w, r = spiral(t)
        top = cv.ceil_y(int(x), int(z))
        cv.put(int(x), top, int(z), M + "pearlescent_froglight[axis=y]")
        for s in (-1, 1):
            q = (x + math.cos(2 * math.pi * t) * s * w * 0.78, z + math.sin(2 * math.pi * t) * s * w * 0.78)
            k = hsh(int(q[0]), int(q[1]), 3)
            if k < 0.45:
                cv.crystal((q[0], -1, q[1]), (q[0], 1.5 + k * 4, q[1]), 0.8, ["calcite", "calcite", "amethyst_block"])
            elif k < 0.8:
                cv.putif_air(int(q[0]), 0, int(q[1]), M + "moss_block")
                cv.putif_air(int(q[0]), 1, int(q[1]), M + "fern")
    cv.line((CX, 9, CZ), (CX, 6, CZ), 1.2, M + "pearlescent_froglight[axis=y]", 0.6)
    start(cv, stone=(-3, 0, -2))
    cv.put(3, 0, -2, M + "tuff_bricks")
    cv.put(3, 1, -2, lantern())
    c = [spiral(t) for t in (0.13, 0.41, 0.9)]
    foes(cv, "a", (int(c[0][0]), 0, int(c[0][1])), 7, 7, th["foes"]["a"], 21)
    foes(cv, "b", (int(c[1][0]), 0, int(c[1][1])), 6, 6, th["foes"]["b"], 22)
    foes(cv, "c", (CX, 0, CZ + 2), 6, 5, th["foes"]["c"], 23)
    # 扉は隔ての穴に (斜めなので、穴を箱でおおう)
    for n, (t, who) in enumerate(((SEPTA[0], "a"), (SEPTA[1], "b"))):
        x, z, w, r = spiral(t)
        door(cv, f"door_{n + 1}_clear{who}", x, 0, z, 2 * math.pi * t)
    B.bars(cv, "door_3_clearc", CX - 1, CX + 1, -8, -5, CZ - 11, CZ - 11)
    x, z, w, r = spiral(0.5)
    a = math.pi
    B.chest(cv, "chest_1", int(round(x + math.cos(a) * w * 0.55)), 0, int(round(z)), "east")
    x, z, w, r = spiral(0.72)
    B.chest(cv, "chest_2", int(round(x)), 0, int(round(z - w * 0.55)), "south")
    trap(cv, 1, "rocks", *[int(v) for v in (spiral(0.35)[0], 0, spiral(0.35)[1])])
    trap(cv, 2, "rocks", *[int(v) for v in (spiral(0.68)[0], 0, spiral(0.68)[1])])
    cv.mark("next", CX, -8, CZ - 18)
    cv.put(CX, -9, CZ - 18, M + "sea_lantern")
    for k in range(1, 9):
        cv.put(CX - 1, -k, CZ - 1 - k, stair("tuff_brick", "south")) if False else None
    v0, v1 = spiral(0.02), spiral(0.2)
    cv.mark("view_mouth", int(v0[0]), 4, int(v0[1]))
    cv.mark("view_mouth_to", int(v1[0]), 2, int(v1[1]))
    v0, v1 = spiral(0.29), spiral(0.46)
    cv.mark("view_whorl", int(v0[0]), 3, int(v0[1]))
    cv.mark("view_whorl_to", int(v1[0]), 2, int(v1[1]))
    cv.mark("view_core", CX + 4, 3, CZ + 3)
    cv.mark("view_core_to", CX - 4, 1, CZ - 4)
    cv.glow(11, 5)
    return cv


def door(cv, name, x, y, z, a):
    """斜めの穴をふさぐ鉄格子: 穴の線に沿う二重のマスだけに置き、箱はその全体"""
    pts = set()
    for i in range(-24, 25):
        u = i / 8
        for e in (-0.35, 0.35):
            pts.add((int(round(x + math.cos(a) * u - math.sin(a) * e)), int(round(z + math.sin(a) * u + math.cos(a) * e))))
    got = []
    for (px, pz) in pts:
        for yy in range(y, y + 5):
            if cv.is_air(px, yy, pz):
                cv.put(px, yy, pz, M + "iron_bars[east=true,north=true,south=true,waterlogged=false,west=true]")
                got.append((px, yy, pz))
    lo, hi = [min(q[i] for q in got) for i in range(3)], [max(q[i] for q in got) for i in range(3)]
    cv.mark(name + "_lo", *lo)
    cv.mark(name + "_hi", *hi)


# ====================================================================== 沈んだ塩の蔵: 積み荷の間 → 潮の水路の広間 → 石板の書庫
def salt_vault(th):
    cv = Hall(-20, 20, -8, 18, -10, 110, 6303)
    cv.vault(-4, 4, -5, 5, 0, 3, 3)
    cv.vault(-2, 2, 5, 11, 0, 3, 2)
    for x0 in (-11, -3, 5):                                                # 積み荷の間: 交差する丸天井 3×3
        cv.vault(x0, x0 + 6, 10, 32, 0, 3, 3, "z")
    for z0 in (10, 18, 26):
        cv.vault(-11, 11, z0, z0 + 6, 0, 3, 3, "x")
    cv.vault(-2, 2, 32, 40, 0, 3, 2)
    cv.vault(-12, 12, 39, 67, 0, 8, 5)                                     # 水路の広間 (二階の回廊つき)
    for k in range(5):                                                     # 水路: 両側から段で降りる
        cv.cut(-12, 12, -k, 0, 46 + k, 60 - k)
    cv.cut(-17, -12, -4, -1, 51, 55)                                       # 底の小部屋 (宝箱)
    cv.vault(-2, 2, 67, 75, 0, 3, 2)
    cv.cut(-13, 13, 0, 9, 74, 96)                                          # 書庫
    cv.vault(-2, 2, 96, 106, 0, 3, 2)

    def floor(x, y, z, b, f):
        if y < -1:
            return M + ("prismarine" if spread(b) < 0.55 else "dark_prismarine" if hsh(x, y, z, 1) < 0.5 else "prismarine_bricks")
        if 74 <= z <= 96:
            return M + ("dark_prismarine" if x % 5 == 0 and abs(x) < 13 else "smooth_quartz")
        if 39 <= z <= 67:
            return M + ("prismarine_bricks" if abs(x) in (4, 9) or z in (44, 62) else "cut_sandstone")
        if 10 <= z <= 32 and ((x + 11) % 8 == 7 or (z - 10) % 8 == 7):
            return M + "prismarine_bricks"
        return M + ("smooth_sandstone" if spread(b) < 0.75 else "sandstone")

    def ceil(x, y, z, b, f):
        if 39 <= z <= 67:
            return M + ("prismarine_bricks" if z % 7 == 4 else "smooth_sandstone")
        if 74 <= z <= 96:
            return M + ("dark_prismarine" if z % 4 == 0 or x % 5 == 0 else "smooth_sandstone")
        return M + "smooth_sandstone"
    cv.paint(masonry([(3, "smooth_sandstone"), (1, "prismarine_bricks"), (2, "cut_sandstone")], floor, ceil, plinth="prismarine_bricks", worn="calcite", wear=0.10))
    start(cv, stone=(-3, 0, -3))
    cv.put(3, 0, -3, M + "sea_lantern")
    # 積み荷の間: 塩の山・壺・樽
    for i, x in enumerate((-8, 0, 8)):
        for j, z in enumerate((13, 21, 29)):
            if x == 0:
                cv.put(0, cv.ceil_y(0, z), z, CHAIN_Y)
                cv.put(0, cv.ceil_y(0, z), z, lantern(True))
                continue
            k = (i // 2 * 3 + j) % 3
            sx = 1 if x > 0 else -1
            if k == 0:
                cv.rubble(x + sx * 1, z, 0, 3.0, ["calcite", "white_concrete_powder", "quartz_block"], 30 + j, 0.9)
            elif k == 1:
                cv.fill(x + sx * 2, x + sx * 3, 0, 1, z - 2, z + 1, M + "barrel[facing=%s,open=false]" % ("west" if sx > 0 else "east"))
                cv.put(x + sx * 3, 2, z - 1, M + "barrel[facing=up,open=false]")
            else:
                for zz in range(z - 2, z + 3):
                    cv.put(x + sx * 3, 0, zz, M + "decorated_pot[cracked=false,facing=north,waterlogged=false]")
            cv.put(x + sx * 3, 5, z, M + "sea_lantern") if not cv.is_air(x + sx * 3, 5, z) else None
    for x in (-4, 4):
        for z in (17, 25):
            cv.column(x, z, 0, 4, M + "quartz_pillar[axis=y]", M + "dark_prismarine", M + "chiseled_quartz_block", r=0)
    # 広間: 列柱と二階の回廊、水路の底の灯り
    for z in range(41, 67, 4):
        if 46 <= z <= 60:
            continue
        for x in (-8, 8):
            cv.column(x, z, 0, 9, M + "quartz_pillar[axis=y]", M + "dark_prismarine", M + "chiseled_quartz_block", r=0)
            cv.put(x + (1 if x < 0 else -1), 5, z, M + "sea_lantern")
    for s in (-1, 1):
        for z in range(39, 68):
            for x in range(10, 13):
                cv.put(s * x, 5, z, M + ("prismarine_bricks" if x == 10 else "cut_sandstone"))
            if z % 4 == 1:
                cv.put(s * 10, 4, z, stair("prismarine_brick", "east" if s > 0 else "west", "top"))
            cv.put(s * 10, 6, z, M + ("dark_prismarine" if z % 4 == 1 else "prismarine_wall[east=none,north=low,south=low,up=true,waterlogged=false,west=none]"))
        for z in (43, 63):                                                  # 回廊へ上る梯子
            cv.ladder(s * 10, z, 0, 6, (-s, 0), M + "prismarine_bricks")
        for z in (45, 53, 61):
            for y in (7, 8, 9):
                q = (s * 13, y, z)
                if q in cv.mats:
                    cv.mats[q] = M + "sea_lantern"
        # 塩の滝 (固まった塩)
        cv.line((s * 12, 4, 53), (s * 10, -3, 53), 1.5, lambda x, y, z, t: M + ("calcite" if hsh(x, y, z, 2) < 0.7 else "quartz_block"), 0.3) if s > 0 else None
    for k in range(5):
        for x in range(-12, 13):
            for (z, f) in ((46 + k - 1, "north"), (60 - k + 1, "south")):
                if k and cv.is_air(x, -k, z + (1 if f == "north" else -1)) and not cv.is_air(x, -k, z):
                    cv.face(x, -k, z, M + "prismarine_bricks")
    for x in range(-10, 11, 5):
        cv.put(x, -5, 53, M + "sea_lantern")
        cv.crystal((x + 2, -5, 52), (x + 2, -3 + hsh(x, 1, 1), 51), 0.7, ["calcite", "quartz_block"]) if x % 2 else None
    cv.mark("tide_1_lo", -12, -4, 46)
    cv.mark("tide_1_hi", 12, -1, 60)
    # 書庫: 塩の石板の棚の列
    for x in (-11, -6, 6, 11):
        for z in range(77, 94):
            if z in (85, 86):
                continue
            for y in range(0, 6):
                if y in (0, 3) or (z - 77) % 4 == 0:
                    cv.put(x, y, z, M + ("dark_prismarine" if y == 0 else "prismarine_bricks"))
                else:
                    h = hsh(x, y, z, 4)
                    if h < 0.8:
                        cv.put(x, y, z, M + ("quartz_bricks" if h < 0.4 else "chiseled_sandstone" if h < 0.55 else "smooth_quartz" if h < 0.7 else "calcite"))
            cv.put(x, 6, z, slab("prismarine_brick"))
    for z in (79, 85, 91):
        for x in (0, -9, 9):
            cv.drop(x, z, 7, 1, lantern(True))
    cv.fill(-2, 2, 0, 0, 85, 86, M + "smooth_quartz")                       # 読む台
    cv.put(0, 1, 85, M + "sea_lantern")
    cv.put(-1, 1, 86, M + "chiseled_quartz_block")
    foes(cv, "a", (0, 0, 21), 9, 9, th["foes"]["a"], 31)
    foes(cv, "b", (0, 0, 53), 8, 11, th["foes"]["b"], 32)
    # 水路の上に置かないよう、b の印は両岸へ
    for i, k in enumerate(sorted(k for k in cv.marks if k.startswith("foe_b_"))):
        x, z = ((-6, 42), (0, 64), (6, 42), (-6, 65), (6, 65))[i % 5]
        cv.mark(k, x, 0, z)
    cv.mark("room_b", 0, -4, 53)
    foes(cv, "c", (0, 0, 86), 9, 9, th["foes"]["c"], 33)
    B.bars(cv, "door_1_cleara", -3, 3, 0, 5, 34, 34)
    B.bars(cv, "door_2_clearb", -3, 3, 0, 5, 69, 69)
    B.bars(cv, "door_3_clearc", -3, 3, 0, 5, 98, 98)
    B.chest(cv, "chest_1", -16, -4, 53, "east")
    B.chest(cv, "chest_2", 12, 0, 86, "west")
    trap(cv, 1, "brine", 0, 0, 72)
    trap(cv, 2, "brine", 0, 0, 80)
    cv.mark("next", 0, 0, 104)
    cv.put(0, -1, 104, M + "sea_lantern")
    cv.mark("view_store", 0, 2, 11)
    cv.mark("view_store_to", -4, 2, 30)
    cv.mark("view_canal", 7, 7, 41) if cv.is_air(7, 7, 41) else cv.mark("view_canal", 6, 3, 42)
    cv.mark("view_canal_to", -4, -1, 60)
    cv.mark("view_archive", 2, 3, 76)
    cv.mark("view_archive_to", -4, 2, 92)
    cv.glow(11, 6)
    return cv


# ====================================================================== 避雷の塔の跡: 雷の通る縦穴を、まわりながら降りる
def storm_ruin(th):
    cv = Hall(-24, 24, -26, 14, -10, 50, 6404)
    CX, CZ, RI, RO = 0, 26, 6, 18
    cv.room(0, 0, 4, 4, 5, 0, rough=0.02, seed=1)
    cv.vault(-2, 2, 2, 10, 0, 3, 2)
    LV = (0, -6, -12, -18)
    TW = 2 * math.pi

    def ang(X, Z):
        """入口 (手前) を 0 に、一まわりで 1"""
        return ((np.arctan2(Z - CZ, X - CX) + np.pi / 2) / TW) % 1.0
    # 三つの部屋 (120 度ずつ、六つずつ低い)。部屋の頭に段
    for k in range(3):
        def sector(X, Y, Z, k=k):
            d, a = np.hypot(X - CX, Z - CZ), (ang(X, Z) + 0.03) % 1.0
            r = (d >= RI + 2) & (d <= RO) & (a >= k / 3) & (a < (k + 1) / 3 - 0.022)
            return r & (Y >= LV[k]) & (Y <= LV[k] + 5)
        cv.carve(sector, y0=-22, y1=9)
    # 縦穴
    cv.carve(lambda X, Y, Z: np.hypot(X - CX, Z - CZ) <= RI, y0=-23, y1=9)
    # 部屋から部屋への段 (輪に沿って降りる)
    for k in range(3):
        a0 = (k + 1) / 3 - 0.03 - 0.022
        for i in range(0, 60):
            t = i / 59
            a = (a0 - 0.02 + t * 0.105) * TW - math.pi / 2
            y = LV[k] - max(0, min(6, int((t - 0.18) / 0.68 * 7)))
            for r in np.arange(RO - 6, RO - 1.5, 0.5):
                x, z = int(round(CX + r * math.cos(a))), int(round(CZ + r * math.sin(a)))
                for yy in range(y, y + 5):
                    if cv.inside(x, yy, z):
                        cv.air[cv.idx(x, yy, z)] = True
    cv.carve(lambda X, Y, Z: (np.hypot(X - CX, Z - CZ) >= RI + 3) & (np.hypot(X - CX, Z - CZ) <= RO - 1) & (ang(X, Z) >= 0.02) & (ang(X, Z) <= 0.15), y0=-18, y1=-14)

    def floor(x, y, z, b, f):
        d = math.hypot(x - CX, z - CZ)
        if d < RI + 1:
            return M + ("waxed_copper_block" if d < 4 else "waxed_cut_copper")
        if abs(d - 13) < 0.6 or d > RO - 1.2 or d < RI + 3:
            return M + "waxed_cut_copper"
        return M + ("polished_diorite" if (int(d) // 3 + int(((math.atan2(z - CZ, x - CX) / TW) % 1) * 36)) % 2 else "polished_andesite")

    def ceil(x, y, z, b, f):
        k = int(((math.atan2(z - CZ, x - CX) / TW) % 1) * 36)
        return M + ("waxed_oxidized_copper" if k % 3 == 0 else "waxed_oxidized_cut_copper")
    # 階ごとに別の部屋: 上 = 空を測る明るい部屋、中 = 雷をためる蔵 (深い石と赤い銅)、下 = 水晶に食われた底
    def floor2(x, y, z, b, f):
        d = math.hypot(x - CX, z - CZ)
        if d < RI + 1:
            return floor(x, y, z, b, f)
        if d > RO - 1.2 or d < RI + 3 or int(((math.atan2(z - CZ, x - CX) / TW) % 1) * 36) % 3 == 0:
            return M + "waxed_cut_copper"
        return M + ("waxed_copper_grate[waterlogged=false]" if abs(d - 13) < 1.1 and hsh(x, y, z, 5) < 0.0 else "polished_deepslate" if int(d) % 3 else "deepslate_tiles")

    def floor3(x, y, z, b, f):
        d = math.hypot(x - CX, z - CZ)
        if d < RI + 1:
            return floor(x, y, z, b, f)
        return blend(["amethyst_block", "calcite", "tuff", "tuff_bricks", "polished_tuff"], spread(b), x, y, z, 8, 0.1)
    P = [masonry([(2, "polished_diorite"), (1, "waxed_exposed_cut_copper"), (2, "calcite"), (1, "waxed_oxidized_cut_copper")], floor, ceil, plinth="polished_andesite", worn="diorite"),
         masonry([(1, "waxed_cut_copper"), (3, "deepslate_bricks"), (1, "waxed_exposed_cut_copper"), (2, "deepslate_tiles")], floor2,
                 lambda x, y, z, b, f: M + ("waxed_exposed_copper" if int(((math.atan2(z - CZ, x - CX) / TW) % 1) * 36) % 3 == 0 else "deepslate_tiles"), plinth="polished_deepslate", worn="cracked_deepslate_bricks"),
         masonry([(3, "tuff_bricks"), (1, "waxed_oxidized_cut_copper"), (2, "polished_tuff")], floor3,
                 lambda x, y, z, b, f: blend(["amethyst_block", "calcite", "tuff_bricks", "tuff_bricks"], spread(f), x, y, z, 9, 0.1), plinth="chiseled_tuff_bricks", worn="tuff", wear=0.2)]
    cv.paint({"wall": lambda x, y, z, b, f: P[0 if y >= 0 else 1 if y >= -6 else 2]["wall"](x, y, z, b, f),
              "floor": lambda x, y, z, b, f: P[0 if y >= -2 else 1 if y >= -8 else 2]["floor"](x, y, z, b, f),
              "ceil": lambda x, y, z, b, f: P[0 if y >= 1 else 1 if y >= -5 else 2]["ceil"](x, y, z, b, f)})
    # 縦穴に臨む窓 (銅の格子)。ここから雷の柱が見える
    for k in range(3):
        for j in range(5):
            a = ((k + 0.12 + j * 0.17) / 3 - 0.03) * TW - math.pi / 2
            for w in (-1, 0, 1):
                for y in range(LV[k] + 1, LV[k] + 4):
                    for r in np.arange(RI, RI + 2.6, 0.4):
                        x, z = int(round(CX + r * math.cos(a) - w * math.sin(a))), int(round(CZ + r * math.sin(a) + w * math.cos(a)))
                        if (x, y, z) in cv.mats:
                            cv.mats[(x, y, z)] = M + "waxed_copper_grate[waterlogged=false]"
    # 雷の柱: 銅の芯と、輪・光る玉・避雷針
    for y in range(-23, 10):
        cv.put(CX, y, CZ, M + ("waxed_copper_block" if y % 6 else "waxed_chiseled_copper"))
        if y % 6 in (0, 3):
            for dx in range(-3, 4):
                for dz in range(-3, 4):
                    d = math.hypot(dx, dz)
                    r = 3.0 if y % 6 == 0 else 1.6
                    if r - 1.1 < d <= r:
                        cv.put(CX + dx, y, CZ + dz, M + ("waxed_cut_copper" if r > 2 else "waxed_exposed_copper"))
                    elif y % 6 == 0 and 0 < d < 1.2:
                        cv.put(CX + dx, y, CZ + dz, bulb())
        elif y % 6 == 1:
            for (dx, dz) in ((2, 2), (-2, 2), (2, -2), (-2, -2)):
                cv.putif_air(CX + dx, y, CZ + dz, rod())
    # 部屋の柱・割れた避雷針・綿の敷物
    for k in range(3):
        for j in range(4):
            a = ((k + 0.2 + j * 0.2) / 3 - 0.03) * TW - math.pi / 2
            for r in (RO - 1, RI + 3):
                x, z = int(round(CX + r * math.cos(a))), int(round(CZ + r * math.sin(a)))
                if cv.is_air(x, LV[k], z) and not cv.is_air(x, LV[k] - 1, z):
                    for y in range(LV[k], LV[k] + 6):
                        cv.putif_air(x, y, z, M + ("waxed_chiseled_copper" if y in (LV[k], LV[k] + 5) else "waxed_oxidized_copper"))
            if k == 1:                               # 雷をためた瓶の棚 (外の壁ぎわ)
                for w in range(-2, 3):
                    x, z = int(round(CX + 16.6 * math.cos(a + 0.22 + w * 0.055))), int(round(CZ + 16.6 * math.sin(a + 0.22 + w * 0.055)))
                    if cv.is_air(x, LV[k], z) and not cv.is_air(x, LV[k] - 1, z):
                        for y in range(LV[k], LV[k] + 4):
                            cv.putif_air(x, y, z, M + "waxed_exposed_cut_copper" if y % 2 == 0 else bulb() if (w + y) % 3 else M + "waxed_copper_grate[waterlogged=false]")
            elif k == 2:                             # 床と壁を割って伸びた紫水晶
                r = 15.5 if j % 2 else 9.5
                x, z = CX + r * math.cos(a + 0.12), CZ + r * math.sin(a + 0.12)
                if stands(cv, int(round(x)), LV[k], int(round(z))):
                    cv.crystal((x, LV[k] - 1, z), (CX + (r + (1.6 if j % 2 else -1.2)) * math.cos(a + 0.18), LV[k] + 3.6, CZ + (r + 1.0) * math.sin(a + 0.18)), 1.5, ["calcite", "amethyst_block", "amethyst_block", "purple_stained_glass"])
            elif j % 2 == 0:
                x, z = int(round(CX + 15 * math.cos(a + 0.09))), int(round(CZ + 15 * math.sin(a + 0.09)))
                if stands(cv, x, LV[k], z):
                    cv.put(x, LV[k], z, M + "waxed_copper_block")
                    cv.put(x, LV[k] + 1, z, bulb())
                    cv.put(x, LV[k] + 2, z, rod())
            x, z = int(round(CX + 12 * math.cos(a + 0.05))), int(round(CZ + 12 * math.sin(a + 0.05)))
            if cv.is_air(x, LV[k] + 5, z):
                cv.put(x, LV[k] + 5, z, CHAIN_Y)
                cv.put(x, LV[k] + 4, z, lantern(True))
    start(cv, stone=(-3, 0, -1))
    mid = []
    for k, room in enumerate("abc"):
        a = ((k + 0.44) / 3 - 0.03) * TW - math.pi / 2
        c = (int(round(CX + 12.5 * math.cos(a))), LV[k], int(round(CZ + 12.5 * math.sin(a))))
        mid.append((c, a))
        foes(cv, room, c, 7, 7, th["foes"][room], 41 + k)
        # 段の始まりの扉: 輪の線を横切る面
        e = (((k + 1) / 3 - 0.03 - 0.022) - 0.004) * TW - math.pi / 2
        got = []
        for r in np.arange(RI + 1.5, RO + 1, 0.25):
            for d in (0.0, 0.5):
                x, z = int(round(CX + r * math.cos(e) - d * math.sin(e))), int(round(CZ + r * math.sin(e) + d * math.cos(e)))
                for y in range(LV[k] - 1, LV[k] + 7):
                    if cv.is_air(x, y, z):
                        cv.put(x, y, z, M + "iron_bars[east=true,north=true,south=true,waterlogged=false,west=true]")
                        got.append((x, y, z))
        cv.mark(f"door_{k + 1}_clear{room}_lo", *[min(q[i] for q in got) for i in range(3)])
        cv.mark(f"door_{k + 1}_clear{room}_hi", *[max(q[i] for q in got) for i in range(3)])
    for n, k in ((1, 1), (2, 2)):
        c, a = mid[k]
        x, z = int(round(CX + 16 * math.cos(a + 0.25))), int(round(CZ + 16 * math.sin(a + 0.25)))
        fx = "north" if abs(math.sin(a + 0.25)) > 0.7 and math.sin(a + 0.25) > 0 else "south" if abs(math.sin(a + 0.25)) > 0.7 else "west" if math.cos(a + 0.25) > 0 else "east"
        B.chest(cv, f"chest_{n}", x, LV[k], z, fx)
        c2 = (int(round(CX + 10.5 * math.cos(a - 0.35))), LV[k], int(round(CZ + 10.5 * math.sin(a - 0.35))))
        trap(cv, n, "spark", *c2)
    a = 0.09 * TW - math.pi / 2
    x, z = int(round(CX + 13 * math.cos(a))), int(round(CZ + 13 * math.sin(a)))
    cv.mark("next", x, -18, z)
    cv.put(x, -19, z, M + "sea_lantern")
    for k, nm in enumerate(("top", "mid", "low")):
        c, a = mid[k]
        p = (int(round(CX + 14 * math.cos(a - 0.62))), LV[k] + 2, int(round(CZ + 14 * math.sin(a - 0.62))))
        cv.mark("view_" + nm, *p)
        cv.mark("view_" + nm + "_to", int(round(CX + 10 * math.cos(a + 0.35))), LV[k] + 1, int(round(CZ + 10 * math.sin(a + 0.35))))
    cv.mark("view_shaft", CX + 4, 7, CZ - 3)
    cv.mark("view_shaft_to", CX - 1, -14, CZ + 1)
    cv.glow(11, 5)
    return cv


# ====================================================================== 焼けた見張り塔: 四角い塔を、壁の中の段で登る
def scorched_watch(th):
    cv = Hall(-20, 20, -6, 46, -10, 34, 6505)
    F = (0, 11, 22)
    cv.vault(-3, 3, -5, 3, 0, 3, 2)
    cv.vault(-2, 2, 3, 9, 0, 3, 2)
    for y in F:
        cv.cut(-8, 8, y, y + 7, 9, 26)
    cv.carve(lambda X, Y, Z: (np.abs(X) <= 8 - np.clip(Y - 30, 0, 9) * 0.9) & (np.abs(Z - 17.5) <= 8.5 - np.clip(Y - 30, 0, 9) * 0.9), y0=30, y1=38)
    # 壁の中の段: 1 → 2 は東、2 → 3 は西、3 → 奥は東
    for (s, y0) in ((1, 0), (-1, 11)):
        cv.cut(*sorted((s * 9, s * 9)), y0, y0 + 3, 10, 12)                 # 戸口
        for z in range(10, 27):
            h = y0 + max(0, min(11, z - 12))
            cv.cut(*sorted((s * 10, s * 12)), h, h + 4, z, z)
        cv.cut(*sorted((s * 9, s * 9)), y0 + 11, y0 + 14, 24, 26)
    cv.cut(9, 9, 22, 25, 10, 12)
    cv.vault(9, 17, 10, 12, 22, 3, 1, "x")
    # 上の二つの階の大きな窓
    for y in (11, 22):
        for z in (14, 21):
            if y == 22:
                cv.cut(-10, -9, y + 1, y + 5, z - 1, z + 1)
            cv.cut(9, 9, y + 1, y + 5, z - 1, z + 1) if y == 22 and z > 14 else None
        cv.cut(-2, 2, y + 1, y + 6, 27, 28)

    def floor(x, y, z, b, f):
        if y < 5 or abs(x) > 8:
            return M + ("deepslate_tiles" if spread(b) < 0.6 else "cracked_deepslate_tiles")
        if spread(b) > 0.62:
            return M + ("coal_block" if hsh(x, 1, z, 4) < 0.3 else "black_concrete")
        return M + ("dark_oak_planks" if hsh(x // 4, y, z, 3) < 0.85 else "stripped_dark_oak_wood[axis=x]")

    def ceil(x, y, z, b, f):
        return M + ("dark_oak_planks" if spread(b) < 0.55 else "basalt[axis=x]") if abs(x) <= 8 and z > 8 and y < 30 else M + "deepslate_bricks"
    cv.paint(masonry([(3, "deepslate_bricks"), (1, "polished_deepslate"), (3, "cobbled_deepslate")], floor, ceil, plinth="polished_blackstone", worn="cracked_deepslate_bricks", wear=0.13))
    char = lambda x, y, z, t=0: M + ("polished_basalt[axis=y]" if hsh(x, y // 3, z, 6) < 0.18 else "basalt[axis=y]")  # noqa: E731
    # 各階: 隅の焼けた柱、天井の梁、落ちた梁
    for i, y in enumerate(F):
        for (x, z) in ((-7, 10), (7, 25), (-7, 25), (7, 14)):
            cv.fill(x, x, y, y + 7, z, z, char)
        for z in (13, 18, 23):
            if i == 2:
                continue
            for x in range(-8, 9):
                if not (z == 18 and -3 < x < 4):
                    cv.put(x, y + 7, z, M + "basalt[axis=x]")
        cv.line((-3, y + 6, 18), (-6, y, 21), 0.6, char)
        cv.line((4, y + 7, 18), (6, y + 2, 20), 0.6, char, 0.3)
        cv.rubble(-6, 22, y, 2.0, ["cobbled_deepslate", "black_concrete", "blackstone"], 60 + i)
        for (x, z) in ((-5, 13), (5, 23)):
            cv.put(x, y + 6, z, lantern(True))
    # 一階: 武器の架と寝台の跡 / 二階: 火を配る釜 / 三階: 消えた大きな合図の火皿
    for z in (19, 20, 21, 22):
        cv.put(-8, 0, z, M + "dark_oak_planks") if z % 2 else cv.put(-8, 0, z, M + "barrel[facing=east,open=false]")
    for z in (17, 19, 21):
        cv.put(8, 1, z, rod())
        cv.put(8, 0, z, M + "polished_deepslate")
    # 一階の詰め所: 壁の炉と煙の道、長い机と腰かけ、赤い敷物、壁の旗
    for z in range(13, 18):
        for y in range(0, 7):
            edge = z in (13, 17) or y >= 3
            if y < 4 or z in (14, 15, 16):
                cv.put(-8, y, z, M + ("polished_blackstone_bricks" if edge else "blackstone"))
                if y < 4 and (z in (13, 17) or y == 3):
                    cv.put(-7, y, z, M + ("polished_blackstone" if y == 3 else "polished_blackstone_bricks"))
    for z in (14, 15, 16):
        cv.put(-8, 0, z, M + "magma_block")
        cv.put(-7, 0, z, M + "campfire[facing=east,lit=%s,signal_fire=false,waterlogged=false]" % ("true" if z == 15 else "false"))
    for z in range(14, 23):
        cv.putif_air(0, 0, z, M + "red_carpet")
        cv.putif_air(1, 0, z, M + "red_carpet")
    for z in (16, 17, 18, 19):
        cv.put(4, 0, z, M + "dark_oak_fence[east=false,north=false,south=false,waterlogged=false,west=false]" if z in (16, 19) else M + "air")
        cv.put(4, 1, z, M + "dark_oak_slab[type=bottom,waterlogged=false]")
        cv.put(6, 0, z, M + "dark_oak_stairs[facing=east,half=bottom,shape=straight,waterlogged=false]")
    cv.put(4, 2, 17, M + "candle[candles=3,lit=true,waterlogged=false]")
    for x in (-5, -4, 4, 5):
        for y in range(2, 6):
            if (x, y, 27) in cv.mats:
                cv.mats[(x, y, 27)] = M + ("red_wool" if y > 2 or x in (-4, 4) else "deepslate_bricks")
    for x in range(-2, 3):
        for z in range(16, 21):
            r = max(abs(x), abs(z - 18))
            cv.put(x, 11, z, M + "polished_blackstone" if r == 2 else M + "coal_block") if abs(x) + abs(z - 18) < 4 and r <= 2 else None
    for (x, z) in ((-2, 16), (2, 16), (-2, 20), (2, 20)):
        cv.fill(x, x, 11, 14, z, z, M + "polished_blackstone_wall[east=none,north=none,south=none,up=true,waterlogged=false,west=none]")
    cv.fill(-2, 2, 15, 15, 16, 20, lambda x, y, z: M + "blackstone_slab[type=bottom,waterlogged=false]")
    for x in range(-4, 5):
        for z in range(14, 23):
            d = math.hypot(x, z - 18)
            if d <= 3.6:
                cv.put(x, 22, z, M + ("chiseled_polished_blackstone" if d > 2.6 else "coal_block" if hsh(x, 5, z) < 0.5 else "gray_concrete"))
                if 2.6 < d:
                    cv.put(x, 23, z, slab("polished_blackstone"))
    for (x, z) in ((-8, 10), (8, 10), (-8, 26), (8, 26)):                   # 屋根の焼け残った垂木
        cv.line((x, 29, z), (x * 0.25, 37, 18 + (z - 18) * 0.25), 0.7, char, 0.2)
    # 窓の外の白い空
    for (x, y, z) in list(cv.mats):
        if y > 11 and ((abs(x) >= 10 and y > 22 and z > 12) or (z >= 29 and abs(x) <= 2)) and any(cv.is_air(x + dx, y, z + dz) for dx, dz in ((1, 0), (-1, 0), (0, -1))):
            if (x < 0 or z >= 29 or z > 19) and not (abs(x) in (10, 11, 12) and y < 22):
                cv.mats[(x, y, z)] = M + "sea_lantern"
    for y in (11, 22):
        for x in (-2, 0, 2):
            for yy in range(y + 1, y + 7):
                if cv.is_air(x, yy, 27):
                    cv.put(x, yy, 27, M + "iron_bars[east=false,north=false,south=false,waterlogged=false,west=false]")
    start(cv, stone=(-3, 0, -4))
    cv.put(3, 0, -4, M + "polished_deepslate")
    cv.put(3, 1, -4, lantern())
    for i, room in enumerate("abc"):
        foes(cv, room, (0, F[i], 17), 7, 8, th["foes"][room], 51 + i, 0)
        cv.mark(f"room_{room}", 0, F[i], 13)
    for i, (s, y) in enumerate(((1, 0), (-1, 11), (1, 22))):
        x = s * 9
        for z in range(10, 13):
            for yy in range(y, y + 4):
                if cv.is_air(x, yy, z):
                    cv.put(x, yy, z, M + "iron_bars[east=false,north=true,south=true,waterlogged=false,west=false]")
        cv.mark(f"door_{i + 1}_clear{'abc'[i]}_lo", x, y, 10)
        cv.mark(f"door_{i + 1}_clear{'abc'[i]}_hi", x, y + 3, 12)
        cv.putif_air(s * 12, y + 3, 10, lantern(True)) if i < 2 else None
    for (s, y0) in ((1, 0), (-1, 11)):
        for z in (16, 21, 25):
            cv.face(s * 13, y0 + min(11, z - 12) + 2, z, M + "ochre_froglight[axis=y]")
    B.chest(cv, "chest_1", 7, 11, 17, "west")
    B.chest(cv, "chest_2", -7, 22, 18, "east")
    trap(cv, 1, "rocks", 2, 11, 13)
    trap(cv, 2, "rocks", -4, 22, 13)
    trap(cv, 3, "rocks", 11, 5, 17)
    cv.mark("next", 15, 22, 11)
    cv.put(15, 21, 11, M + "sea_lantern")
    for i, nm in enumerate(("low", "mid", "top")):
        cv.mark("view_" + nm, 6 if i != 1 else -6, F[i] + 3, 10)
        cv.mark("view_" + nm + "_to", -2, F[i] + 1, 25)
    # まだ赤い熾: 焦げた床の割れ目と、火の釜の底
    for (x, y, z) in list(cv.mats):
        if y in (10, 21) and abs(x) <= 7 and 9 < z < 27 and cv.mats[(x, y, z)].endswith("coal_block") and hsh(x, y, z, 12) < 0.4:
            cv.mats[(x, y, z)] = M + "magma_block"
    for (x, y, z) in ((0, 11, 18), (1, 11, 17), (-1, 22, 18), (1, 22, 19), (0, 22, 17)):
        cv.put(x, y, z, M + "shroomlight")
    for (x, y, z) in ((-8, 3, 13), (8, 3, 22), (-8, 14, 21), (8, 14, 14), (-8, 26, 12), (8, 26, 23)):
        cv.putif_air(x, y, z, M + "wall_torch[facing=%s]" % ("east" if x < 0 else "west"))
    cv.glow(13, 5)
    return cv


# ====================================================================== 消えた炉の坑: 鉱石置き場 → 鋳込みの間 → 送風の炉
def dead_forge(th):
    cv = Hall(-26, 26, -8, 22, -10, 104, 6606)
    cv.vault(-4, 4, -5, 5, 0, 3, 3)
    cv.vault(-2, 2, 5, 11, 0, 3, 2)
    cv.cut(-14, 6, 0, 8, 10, 28)                                           # 鉱石置き場 (左に寄る)
    cv.cut(-2, 2, 0, 4, 28, 36)
    cv.cut(-10, 16, 0, 11, 36, 62)                                         # 鋳込みの間 (右に寄る)
    cv.carve(lambda X, Y, Z: Y <= 11 + 3 - np.abs(X - 3) * 0.23, -10, 16, 11, 14, 36, 62)
    cv.cut(4, 8, 0, 4, 62, 71)
    cv.drum(4, 81, 12, 0, 6, 9)                                            # 送風の炉の前
    cv.vault(2, 6, 91, 100, 0, 3, 2)
    # 鋳込みの穴 (一段低い)
    cv.cut(-2, 8, -3, 0, 44, 55)
    for k in range(3):
        cv.cut(-2 - 3 + k, -2, -k, 0, 48, 50)
        cv.cut(8, 8 + 3 - k, -k, 0, 48, 50)

    def floor(x, y, z, b, f):
        if y < -1:
            return M + ("smooth_basalt" if spread(b) < 0.6 else "polished_basalt[axis=y]")
        if 36 <= z <= 62 and (x + 10) % 6 == 0 or 10 <= z <= 28 and (z - 10) % 6 == 0:
            return M + "polished_blackstone_bricks"
        if z > 70 and abs(math.hypot(x - 4, z - 81) - 8.5) < 0.6:
            return M + "chiseled_polished_blackstone"
        return blend(["blackstone", "polished_blackstone", "smooth_basalt", "polished_blackstone"], spread(b), x, y, z, 5)
    cv.paint(masonry([(3, "polished_blackstone_bricks"), (1, "polished_blackstone"), (2, "blackstone")], floor,
                     lambda x, y, z, b, f: M + ("polished_basalt[axis=x]" if z % 5 == 0 else "deepslate_tiles"),
                     plinth="chiseled_polished_blackstone", worn="cracked_polished_blackstone_bricks", wear=0.12))
    start(cv, stone=(-3, 0, -3))
    cv.put(3, 0, -3, M + "polished_blackstone")
    cv.put(3, 1, -3, lantern())
    P = M + "polished_blackstone_bricks"
    # 鉱石置き場: 仕切りの中の鉱石の山と、秤、斜めの滑り台
    for i, z in enumerate((11, 16, 21, 26)):
        cv.fill(-14, -10, 0, 2, z, z, P)
        cv.fill(-14, -10, 3, 3, z, z, slab("polished_blackstone_brick"))
        if i < 3:
            m = (["iron_ore", "stone", "raw_iron_block"], ["coal_block", "coal_ore", "blackstone"], ["copper_ore", "raw_copper_block", "tuff"])[i]
            for x in range(-14, -10):
                for zz in range(z + 1, z + 5):
                    for y in range(0, max(1, int(3.6 - (x + 14) * 0.9 + hsh(x, zz, i) * 0.8))):
                        cv.putif_air(x, y, zz, M + m[int(hsh(x, y, zz, 9) * 3)])
    for z in (13, 19, 25):
        cv.fill(-14, 6, 8, 8, z, z, M + "polished_basalt[axis=x]")
        for x in (-7, 3):
            cv.put(x, 7, z, CHAIN_Y)
            cv.put(x, 6, z, lantern(True))
    cv.fill(4, 6, 0, 1, 12, 14, P)
    cv.put(5, 2, 13, M + "damaged_anvil[facing=north]")
    cv.put(6, 0, 20, M + "blast_furnace[facing=west,lit=false]")
    cv.put(6, 1, 20, M + "blast_furnace[facing=west,lit=false]")
    cv.put(6, 0, 21, M + "smithing_table")
    cv.put(6, 0, 22, M + "water_cauldron[level=2]")
    # 温石の台
    cv.put(2, 0, 24, M + "basalt[axis=y]")
    cv.put(2, 1, 24, M + "smooth_basalt")
    cv.mark("warm_stand", 2, 1, 24)
    # 鋳込みの間: 壁の柱、吊り上げの梁、坩堝、固まった流し口、型の列
    for z in range(37, 63, 6):
        for x in (-10, 16):
            cv.fill(x, x, 0, 11, z, z, lambda x, y, z: M + ("chiseled_polished_blackstone" if y in (0, 8) else "polished_blackstone_bricks"))
        for x in range(-10, 17):
            cv.putif_air(x, 11, z, M + "polished_basalt[axis=x]")
    cv.fill(-10, 16, 9, 9, 49, 50, M + "iron_block")
    cv.fill(-10, 16, 10, 10, 49, 50, M + "polished_deepslate")
    for y in range(6, 9):
        cv.put(3, y, 49, CHAIN_Y)
    for y in range(2, 6):
        r = 1.6 + (y - 2) * 0.55
        for dx in range(-4, 5):
            for dz in range(-4, 5):
                d = math.hypot(dx, dz)
                if d <= r and (d > r - 1.1 or y == 2):
                    cv.put(3 + dx, y, 49 + dz, M + ("chiseled_polished_blackstone" if y == 4 else "polished_blackstone_bricks"))
                elif d <= r and y < 5:
                    cv.put(3 + dx, y, 49 + dz, M + "light_gray_concrete")
    for z in range(45, 55):
        for x in (-1, 1, 5, 7):
            if z % 3 and z not in (48, 49, 50):
                cv.putif_air(x, -3, z, M + ("iron_block" if hsh(x, 1, z, 4) < 0.3 else "gray_concrete" if hsh(x, 2, z, 4) < 0.6 else "polished_blackstone_slab[type=bottom,waterlogged=false]"))
    for (x, z) in ((-9, 41), (-9, 56), (15, 41), (15, 57)):                 # 壁の炉の口。奥にまだ熱が残る
        s = 1 if x > 0 else -1
        for dz in (-1, 0, 1):
            for y in range(0, 4):
                q = (x + s * 2, y, z + dz)
                if y in (0, 3) or dz:
                    cv.put(x + s, y, z + dz, P)
                else:
                    cv.put(x + s, y, z + dz, M + ("magma_block" if y == 1 else "coal_block"))
                    cv.put(x, y, z + dz, M + "iron_bars[east=false,north=true,south=true,waterlogged=false,west=false]") if y == 2 else None
        cv.put(x, 5, z, lantern())
        cv.put(x, 4, z, slab("polished_blackstone_brick"))
    # 送風の炉: 大きな炉の口 (扉のうしろが口の中)、両脇の鞴
    for x in range(-6, 15):
        for y in range(0, 14):
            d = math.hypot(x - 4, max(0, y - 2))
            if 3.2 < d < 8.4 and y < 12:
                for z in range(90, 95):
                    if cv.is_air(x, y, z):
                        cv.put(x, y, z, M + ("chiseled_polished_blackstone" if 3.2 < d < 4.4 and (x + y) % 2 == 0 else "gilded_blackstone" if hsh(x, y, z, 3) < 0.05 else "polished_blackstone_bricks" if y % 4 else "polished_blackstone"))
    for s in (-1, 1):                                                       # 鞴: 革の蛇腹と、口の管
        bx = 4 + s * 8
        for k in range(5):
            w = 1 if k % 2 else 2
            cv.fill(bx - w, bx + w, k, k, 84 - w, 84 + w, M + ("brown_wool" if k % 2 else "spruce_planks"))
        cv.line((bx, 1, 86), (4 + s * 5, 2, 90), 0.7, M + "polished_basalt[axis=z]")
        cv.fill(bx, bx, 5, 6, 84, 84, M + "spruce_log[axis=y]")
    for k in range(6):
        a = k * math.pi / 3 + 0.3
        x, z = int(round(4 + 7 * math.cos(a))), int(round(80 + 7 * math.sin(a)))
        cv.drop(x, z, cv.ceil_y(x, z) - 2, 1, lantern(True))
    # 冷えきらない流し口: 坩堝の下の溝と、炉の口の中の赤
    for z in range(38, 61):
        for x in (-7, 13):
            cv.face(x, -1, z, M + ("magma_block" if hsh(x, 1, z, 6) < 0.45 else "gray_concrete"))
            cv.face(x + (1 if x < 0 else -1), -1, z, M + "polished_blackstone_bricks")
    for (x, y, z) in list(cv.mats):
        if 44 <= z <= 55 and y == -4 and hsh(x, y, z, 15) < 0.12:
            cv.mats[(x, y, z)] = M + "magma_block"
    for x in range(1, 8):
        for y in range(-1, 5):
            for z in range(96, 98):
                if (x, y, z) in cv.mats and hsh(x, y, z, 5) < 0.35:
                    cv.mats[(x, y, z)] = M + "magma_block"
    for (x, z) in ((2, 72), (6, 72), (-6, 84), (14, 84), (5, 37), (1, 37), (-1, 62), (13, 61)):
        if stands(cv, x, 0, z):
            cv.put(x, 0, z, M + "polished_blackstone_wall[east=none,north=none,south=none,up=true,waterlogged=false,west=none]")
            cv.put(x, 1, z, lantern())
    foes(cv, "a", (-3, 0, 20), 7, 7, th["foes"]["a"], 61)
    foes(cv, "b", (3, 0, 49), 11, 11, th["foes"]["b"], 62)
    for i, k in enumerate(sorted(k for k in cv.marks if k.startswith("foe_b_"))):
        x, z = ((-6, 42), (12, 44), (-6, 57), (12, 56), (3, 58), (3, 40))[i % 6]
        cv.mark(k, x, 0, z)
    cv.mark("room_b", 3, -3, 46)
    foes(cv, "c", (4, 0, 79), 8, 8, th["foes"]["c"], 63)
    B.bars(cv, "door_1_cleara", -2, 2, 0, 4, 30, 30)
    B.bars(cv, "door_2_clearb", 4, 8, 0, 4, 64, 64)
    B.bars(cv, "door_3_clearc", 1, 7, 0, 5, 95, 95)
    B.chest(cv, "chest_1", 7, -3, 45, "south")
    B.chest(cv, "chest_2", -5, 0, 78, "east")
    cv.put(13, 0, 77, M + "barrel[facing=up,open=false]")
    cv.mark("pack", 13, 0, 77)
    trap(cv, 1, "steam", 0, 0, 33)
    trap(cv, 2, "steam", 9, 0, 46)
    trap(cv, 3, "steam", -4, 0, 53)
    trap(cv, 4, "steam", 6, 0, 68)
    cv.mark("next", 4, 0, 98)
    cv.put(4, -1, 98, M + "crying_obsidian")
    cv.mark("view_ore", 4, 4, 27)
    cv.mark("view_ore_to", -10, 1, 13)
    cv.mark("view_cast", 14, 5, 38)
    cv.mark("view_cast_to", -2, 1, 56)
    cv.mark("view_blast", 4, 3, 71)
    cv.mark("view_blast_to", 4, 4, 92)
    cv.glow(14, 5, high=12)
    return cv


FLOORS = {"ch1_bone_pit": bone_pit, "ch1_cleft_shell_cave": cleft_shell, "ch2_salt_vault": salt_vault,
          "storm_ruin": storm_ruin, "ch3_scorched_watch": scorched_watch, "ch4_dead_forge_pit": dead_forge}
