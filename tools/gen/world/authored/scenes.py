# -*- coding: utf-8 -*-
"""見どころのまわりの大きな情景 (polish.py apply のあとに流す)。実際の地面の高さに合わせて区画へ直に組む。

    python -X utf8 tools/gen/world/authored/scenes.py <区画のフォルダ> <作業フォルダ (plan.npz)> [--look <絵のフォルダ>] [名前 ...]

見どころの部品 (data/skyabyss/opening/poi_*.json) のセルは上書きしない。PIECES = 名前 (種類か名の id) -> 作る関数。
座標は部品と同じ (前 = +z が道の側、y 0 = 立つ高さ)。名前を渡すとその分だけ (--look で等角の絵も書く。区画は書かない)
"""
from __future__ import annotations

import json
import math
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "structure"))
import bake as BAKE  # noqa: E402
import lowgap as LOWGAP  # noqa: E402
import scenes_new as NEW  # noqa: E402
import scenes_small as SMALL  # noqa: E402
import wild as WILD  # noqa: E402
import world as W  # noqa: E402
from world import hash3, mix  # noqa: E402

ROOT = Path(__file__).resolve().parents[4]
DATA = ROOT / "src/main/resources/data/skyabyss"
M = "minecraft:"
LANTERN, HANG = M + "lantern[hanging=false,waterlogged=false]", M + "lantern[hanging=true,waterlogged=false]"
SOUL = M + "soul_lantern[hanging=false,waterlogged=false]"
CHAIN = M + "chain[axis=y,waterlogged=false]"
BONE = mix((M + "bone_block[axis=y]", 5), (M + "calcite", 2), (M + "smooth_quartz", 1), (M + "diorite", 1), seed=11)
OLDBONE = mix((M + "bone_block[axis=y]", 3), (M + "calcite", 3), (M + "diorite", 2), (M + "mossy_cobblestone", 1), seed=12)
DEEPS = mix((M + "deepslate[axis=y]", 3), (M + "tuff", 2), (M + "cobbled_deepslate", 2), seed=13)
STONE = mix((M + "stone", 3), (M + "andesite", 2), (M + "cobblestone", 2), (M + "mossy_cobblestone", 1), seed=14)
BASALT = mix((M + "basalt[axis=y]", 3), (M + "blackstone", 3), (M + "smooth_basalt", 2), seed=15)


def log(kind, axis="y"):
    return f"{M}{kind}_log[axis={axis}]"


def fence(kind):
    return M + kind + "_fence"


def ring(n, r, a0=0.0, a1=2 * math.pi):
    for i in range(n):
        t = a0 + (a1 - a0) * i / max(1, n - 1 if a1 - a0 < 6.2 else n)
        yield t, r * math.sin(t), -r * math.cos(t)


def lamp(p, x, z, kind="spruce", h=3, light=LANTERN):
    g = p.gy(x, z)
    for k in range(h):
        p.put(x, g + k, z, fence(kind))
    p.put(x, g + h, z, light)


# ---------------------------------------------------------------- 地下のダンジョンの口 (8)
def bone_pit(p):
    """鯨骨の坑: 地面に伏せた巨大な鯨の頭骨。上あごが坑口の屋根、下あごが左右の塀、うしろへ背骨と肋骨が続く"""
    p.clear_trees(lambda x, z: (abs(x) < 17 and -34 < z < 26) or (abs(x) < 13 and -66 < z <= -34))
    gap = lambda x, y, z: (y < 8 and abs(x) < 7 and z > -16) or (abs(abs(x) - 8) < 2.6 and 9.5 < y < 14.5 and -17 < z < -10)  # noqa: E731
    p.blob(0, 8, -17, 13, 10, 12, BONE, 0.10, 21, gap)
    for x in (-8, 8):  # 目の奥の暗がり
        p.ball(x * 0.72, 12, -14.5, 2.4, mix((M + "black_concrete", 3), (M + "coal_block", 1)))
    # 上あご: 鼻先へ細くなる。まん中に稜、両わきは歯の列
    p.tube([(0, 15, -12), (0, 14.5, -2), (0, 12, 8), (0, 9, 15)], 6.2, 1.6, BONE, 0.42)
    p.tube([(0, 18, -16), (0, 17.6, -6), (0, 14.6, 5)], 2.4, 0.8, BONE)
    for s in (-1, 1):
        p.tube([(s * 9, 11, -10), (s * 8.2, 11, -1), (s * 5.4, 9.6, 8), (s * 1.5, 8, 15)], 2.0, 1.0, BONE)
        for k in range(7):  # 上の歯
            t = k / 6
            x, z = s * (8.4 - 5.2 * t * t), -5 + 17 * t
            p.tube([(x, 10.2 - 1.6 * t, z), (x * 0.97, 7.6 - 1.4 * t, z + 0.4)], 0.9, 0.5, BONE)
        # 下あご: 半分土に埋まって前へ伸びる
        g = p.gy(s * 12, 4)
        p.tube([(s * 11.5, 5, -13), (s * 13.5, g + 1.2, -4), (s * 12, p.gy(s * 12, 7) + 1.0, 7), (s * 7.5, p.gy(s * 7, 15) + 0.6, 15)], 2.1, 1.1, OLDBONE)
        for k in range(5):
            z = -3 + k * 3.6
            x = s * (13.2 - 0.028 * (z + 3) ** 2)
            y = p.gy(x, z) + 1.5
            p.tube([(x, y, z), (x - s * 0.6, y + 2.8, z + 0.3)], 0.9, 0.5, BONE)
    # 背骨と肋骨 (うしろの地面に沿う)
    for k in range(8):
        z = -31 - k * 4.4
        x = 2.2 * math.sin(k * 0.55)
        g = p.gy(x, z)
        r = 2.1 - k * 0.14
        p.ball(x, g + 1.2, z, r, OLDBONE)
        p.tube([(x, g + 2, z), (x, g + 4.4 - k * 0.2, z - 1.2)], 0.9, 0.5, BONE)
        if k < 6:
            for s in (-1, 1):
                h, w = 9.5 - k * 0.9 - (3.5 if (k * 2 + (s > 0)) % 5 == 3 else 0), 9.5 - k * 0.7
                p.tube([(x + s * 1.5, g + 1, z), (x + s * w * 0.75, g + h * 0.75, z - 0.5), (x + s * w, g + h * 0.55, z), (x + s * w * 0.92, p.gy(x + s * w, z) - 1, z + 0.6)]
                       if (k * 2 + (s > 0)) % 5 != 3 else [(x + s * 1.5, g + 1, z), (x + s * w * 0.6, g + h, z - 0.5)], 1.1, 0.7, BONE)
    for x, z in ((-9, 11), (9, 11)):
        lamp(p, x, z)


def tide_cave(p):
    """潮の洞: 砂に横たわる巨大な巻き貝。貝の口が坑口をまたぎ、うずの段が斜め後ろへ高く細くなる。まわりに枝珊瑚と、波に削られた柱"""
    p.clear_trees(lambda x, z: math.hypot(x, z + 10) < 24)
    pale = mix((M + "white_terracotta", 3), (M + "smooth_sandstone", 2), (M + "calcite", 2), seed=31)
    rose = mix((M + "pink_terracotta", 3), (M + "terracotta", 2), seed=32)
    lip = mix((M + "smooth_quartz", 3), (M + "calcite", 2), seed=33)
    # うずの段: 軸 (口の奥 → 先) のまわりを回る管。先へ行くほど細い。段の境に紅の帯、肩に棘
    A, B = np.array((0.0, 7.0, -9.0)), np.array((13.0, 37.0, -25.0))
    n = (B - A) / np.linalg.norm(B - A)
    e1 = np.cross(n, (0, 0, 1.0))
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(n, e1)
    turns, N = 5.2, 900
    for i in range(N):
        t = i / (N - 1)
        k = (1 - t) ** 1.15
        c = A + (B - A) * (1 - (1 - t) ** 1.5)
        a = 2 * math.pi * turns * t + 2.4
        d = e1 * math.cos(a) + e2 * math.sin(a)
        q = c + d * (6.6 * k)
        p.ball(*q, 5.6 * k + 0.7, pale, u=t)
        q = c + d * (6.6 * k + 4.4 * k) - n * (3.4 * k)
        p.ball(*q, 1.9 * k + 0.4, rose, u=t)
        if i % 30 == 0 and t < 0.75:
            o = c + d * (11.6 * k + 0.5) + n * 1.6 * k
            p.tube([tuple(o), tuple(o + d * 4.6 * k + n * 1.8 * k)], 1.5 * k + 0.3, 0.4, lip)
    # 貝の口 (坑口をまたぐ大きなひれ。奥へ行くほど小さい)
    for k in range(0, 181, 2):
        a = math.radians(k)
        flare = 1 + 0.10 * math.sin(a * 5)
        for z, m, r, R in ((5, lip, 1.3, 12.2), (3, lip, 1.5, 11.0), (0, rose, 1.7, 10.4), (-3, pale, 2.0, 10.0), (-7, pale, 2.4, 9.8)):
            f = flare if z > 2 else 1
            p.ball(R * f * math.cos(a), 0.5 + (R - 0.6) * f * math.sin(a), z, r, m, u=k / 180)
    for i, (x, z) in enumerate(((-15, 4), (15, 7), (-17, -7), (19, -6), (-12, 13), (12, 15))):
        g, c = p.gy(x, z), M + ("fire", "horn", "tube", "brain", "bubble", "fire")[i] + "_coral_block"
        c = M + ("red_terracotta", "yellow_terracotta", "light_blue_terracotta", "pink_terracotta", "magenta_terracotta", "orange_terracotta")[i]
        for k in range(4):  # 枝珊瑚: 根もとから分かれ、途中でもう一度ふたまた
            a, h = k * 1.57 + i, 3.5 + 3 * hash3(i, k, 0, 5)
            dx, dz = math.sin(a) * 0.45, math.cos(a) * 0.45
            m = (x + dx * h * 0.6, g + h * 0.6, z + dz * h * 0.6)
            p.tube([(x, g - 1, z), m], 0.7, 0.55, lambda *_: c)
            for s in (-1, 1):
                p.tube([m, (m[0] + s * dz * 3 + dx, g + h + 1.2, m[2] - s * dx * 3 + dz)], 0.55, 0.3, lambda *_: c)
    for x, z, h in ((-23, -4, 9), (24, 1, 12), (23, -17, 7)):  # 波に削られた柱: 根もとがくびれる
        g = p.gy(x, z)
        for k in range(-1, h):
            r = 2.6 - 1.2 * math.sin(min(1, max(0, k / 4)) * math.pi) + 0.10 * k
            p.ball(x + 0.12 * k, g + k, z, r, mix((M + "sandstone", 3), (M + "smooth_sandstone", 2), (M + "calcite", 1), seed=36), 0.5)
    for x, z in ((-8, 12), (8, 12)):
        lamp(p, x, z, "spruce", 3, M + "sea_lantern")


def storm_hollow(p):
    """雷晶の空洞: 坑口を抱える雷晶の大きな群れ。うしろに背の高い晶柱、先に銅の避雷針と鎖"""
    p.clear_trees(lambda x, z: math.hypot(x, z + 8) < 22)
    cry = mix((M + "blue_ice", 2), (M + "packed_ice", 2), (M + "light_blue_stained_glass", 3), (M + "white_stained_glass", 1), seed=41, grade=0.7)
    vio = mix((M + "amethyst_block", 4), (M + "purple_stained_glass", 2), (M + "magenta_stained_glass", 1), seed=42, grade=0.6)
    cu = mix((M + "oxidized_copper", 3), (M + "oxidized_cut_copper", 2), (M + "weathered_copper", 2), seed=43)

    def crystal(x, z, dx, dz, h, r, m):
        """六角の柱: 傾いて立ち、先がとがる"""
        g = p.gy(x, z) - 2
        for k in range(int(h * 1.3)):
            t = k / (h * 1.3)
            cx, cy, cz = x + dx * t, g + h * t, z + dz * t
            rr = r if t < 0.72 else r * (1 - (t - 0.72) / 0.28)
            R = int(r + 1)
            for i in range(-R, R + 1):
                for j in range(-R, R + 1):
                    if max(abs(i), abs(i) * 0.5 + abs(j) * 0.87) <= rr + 0.15:
                        core = abs(i) + abs(j) <= max(0.0, rr - 1.6)
                        p.put(cx + i, cy, cz + j, M + "sea_lantern" if core and k % 5 == 2 else m(round(cx + i), round(cy), round(cz + j), t))

    for x, z in ((-12, -4), (13, -6), (0, -20), (-9, -17), (10, -18)):
        p.boulder(x, z, 5, DEEPS, 44 + x)
    for q in ((-3, -20, -4, -5, 27, 3.2, cry), (6, -19, 6, -4, 20, 2.6, vio), (-11, -15, -8, -3, 18, 2.4, cry), (14, -11, 9, -1, 15, 2.1, cry), (-14, -5, -9, 3, 13, 2.0, vio),
              (0, -26, 1, -8, 15, 2.2, vio), (15, -2, 8, 5, 10, 1.6, vio), (-13, 3, -6, 5, 8, 1.4, cry), (9, -15, 3, 1, 12, 1.5, cry), (-6, -14, -2, 2, 13, 1.5, vio)):
        crystal(*q)
    for i, (x, z) in enumerate(((-19, 6), (19, 7), (-21, -14), (21, -13))):  # 避雷の塔
        g = p.gy(x, z)
        h = 11 + 3 * (i % 2)
        p.boulder(x, z, 2.4, DEEPS, 60 + i)
        for k in range(h):
            r = 1 if k < h * 0.45 else 0
            for a in range(-r, r + 1):
                for b in range(-r, r + 1):
                    if abs(a) + abs(b) <= r:
                        p.put(x + a, g + k, z + b, cu(x + a, g + k, z + b))
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            p.put(x + a, g + h - 2, z + b, M + "oxidized_cut_copper_slab[type=top,waterlogged=false]")
            p.put(x + a, g + h - 3, z + b, SOUL.replace("hanging=false", "hanging=true"))
        for k in range(3):
            p.put(x, g + h + k, z, M + "lightning_rod[facing=up,powered=false,waterlogged=false]")


def molten_mine(p):
    """熔けた坑道: 傾いた巻き上げの櫓と大きな滑車、赤く割れた溶岩の裂け目、黒い石積みの炉の煙突"""
    p.clear_trees(lambda x, z: math.hypot(x, z + 6) < 26)
    wood = lambda x, y, z, t=0: log("dark_oak")  # noqa: E731
    top = 19
    # 櫓: 坑口の岩山をまたぐ四本足。前へ少し傾く
    for sx in (-1, 1):
        for z0, z1 in ((4, -5), (-19, -8)):
            g = p.gy(sx * 11, z0)
            p.tube([(sx * 11, g - 2, z0), (sx * 3, top, z1)], 1.15, 1.0, wood)
        for h in (0.36, 0.68):
            y = h * top
            x = sx * (11 - 8 * h)
            for z in range(int(round(-19 + 11 * h)), int(round(4 - 9 * h)) + 1):
                p.put(x, y, z, log("stripped_dark_oak", "z"))
    for z0, z1 in ((4, -5), (-19, -8)):
        for h in (0.36, 0.68):
            y, z, hw = h * top, z0 + (z1 - z0) * h, 11 - 8 * h
            for x in range(-int(hw), int(hw) + 1):
                p.put(x, y, z, log("stripped_dark_oak", "x"))
    for x in range(-4, 5):
        for z in range(-9, -3):
            p.put(x, top, z, M + "dark_oak_planks")
            if abs(x) == 4 or z in (-9, -4):
                p.put(x, top + 1, z, fence("dark_oak"))
    for k in range(48):  # 滑車
        a = k * math.pi / 24
        for r, m in ((5, M + "iron_block"), (4, M + "dark_oak_planks")):
            p.put(0, top + 6 + r * math.sin(a), -6.5 + r * math.cos(a), m)
        if k % 6 == 0:
            for r in (1, 2, 3):
                p.put(0, top + 6 + r * math.sin(a), -6.5 + r * math.cos(a), log("stripped_dark_oak", "z"))
    for s in (-2, 2):
        for k in range(1, 7):
            p.put(s, top + k, -6, wood(0, 0, 0))
            p.put(s, top + k, -7, wood(0, 0, 0))
        p.put(s // 2, top + 6, -6, M + "iron_block")
        p.put(s // 2, top + 6, -7, M + "iron_block")
    for k in range(5, top + 2):
        p.put(0, k, -1, CHAIN)
    # 溶岩の裂け目: うしろから左右へ折れて走る。縁は黒い石、底は光る
    for s, pts in ((-1, [(-12, -20), (-17, -12), (-15, -3), (-20, 6), (-18, 14)]), (1, [(13, -22), (17, -13), (15, -4), (21, 5)])):
        for (ax, az), (bx, bz) in zip(pts, pts[1:]):
            n = int(math.hypot(bx - ax, bz - az) * 2)
            for i in range(n):
                x, z = ax + (bx - ax) * i / n, az + (bz - az) * i / n
                g = min(p.gy(x + a, z + b) for a in (-2, 0, 2) for b in (-2, 0, 2))
                for a in range(-2, 3):
                    for b in range(-2, 3):
                        d = math.hypot(a, b)
                        if d < 1.2:
                            for y in range(g - 2, p.gy(x + a, z + b) + 1):
                                p.put(x + a, y, z + b, W.mix((M + "air", 1))(0, 0, 0))
                            p.put(x + a, g - 3, z + b, M + ("lava[level=0]" if d < 0.6 and hash3(x + a, 0, z + b, 3) < 0.45 else "magma_block"))
                            p.put(x + a, g - 4, z + b, M + "blackstone")
                        elif d < 2.5 and p.get(x + a, p.gy(x + a, z + b) - 1, z + b) not in (None, M + "air", M + "magma_block"):
                            for y in range(g - 4, p.gy(x + a, z + b)):
                                p.put(x + a, y, z + b, BASALT(x + a, y, z + b))
    for x, z, h in ((-25, -8, 15), (26, -10, 12), (-23, -20, 9)):  # 炉の煙突
        g = p.gy(x, z)
        for k in range(-3, h):
            r = 3.2 - 1.6 * k / h
            for a in range(-4, 5):
                for b in range(-4, 5):
                    d = math.hypot(a, b)
                    if d <= r + 0.3:
                        glow = k in (1, 2) and d > r - 0.9 and hash3(a, k, b, 9) < 0.4
                        p.put(x + a, g + k, z + b, M + "air" if d < r - 1.1 and k > 0 else M + "magma_block" if glow else
                              mix((M + "polished_blackstone_bricks", 3), (M + "cracked_polished_blackstone_bricks", 2), (M + "blackstone", 2), seed=52)(x + a, k, z + b))
        p.put(x, g + 1, z, M + "campfire[facing=north,lit=true,signal_fire=true,waterlogged=false]")
    for x, z, r in ((-9, 9, 2.2), (10, 10, 2.6), (13, 6, 1.8)):  # 鉱滓の山
        p.boulder(x, z, r, mix((M + "coarse_dirt", 2), (M + "gravel", 2), (M + "blackstone", 2), (M + "raw_copper_block", 0.3), seed=53), 54)
    for x, z in ((-7, 12), (7, 12)):
        lamp(p, x, z, "dark_oak")


def deep_fort(p):
    """深い砦: 森に埋もれた城門。左右に大きさの違う崩れた円塔、斜面に沿って続く城壁、絡んだ蔦"""
    p.clear_trees(lambda x, z: (abs(z + 8) < 14 and abs(x) < 40) or (abs(x) < 17 and 0 <= z < 30))
    br = mix((M + "stone_bricks", 4), (M + "mossy_stone_bricks", 3), (M + "cracked_stone_bricks", 2), (M + "mossy_cobblestone", 1), (M + "andesite", 1), seed=61)
    for x, z, r, h, cut in ((-15, -9, 5.5, 20, 0.2), (15, -11, 4.8, 13, 2.4)):
        g = min(p.gy(x + a, z + b) for a in (-5, 0, 5) for b in (-5, 0, 5))
        base = p.gy(x, z)
        for k in range(g - base - 2, h + 3):
            for a in range(-7, 8):
                for b in range(-7, 8):
                    d, an = math.hypot(a, b), math.atan2(b, a)
                    rr = r + (0.9 if k < 1 else 0) + (0.9 if h - 3 <= k else 0)
                    if d > rr + 0.3:
                        continue
                    # 上は斜めに崩れている
                    lim = h - 4.5 * (0.5 + 0.5 * math.cos(an - cut)) - 2.5 * hash3(a // 2, 0, b // 2, 62)
                    if k > lim or (k >= h - 1 and int(an * r) % 3 == 0):
                        continue
                    if d < rr - 1.5 and k >= 0:
                        p.put(x + a, base + k, z + b, M + "air" if (k % 6 or d < 1.5) else M + "spruce_planks")
                        continue
                    win = k % 6 in (3, 4) and abs(math.sin(an * 2)) < 0.12
                    p.put(x + a, base + k, z + b, M + "air" if win and k > 2 else br(x + a, k, z + b))
        for i in range(26):  # 蔦のかわりの葉
            an = i * 2.4
            k = int(h * 0.75 * hash3(i, 1, x, 63))
            for q in range(3 + i % 4):
                if k - q > 0:
                    p.put(x + (r + 1) * math.cos(an), base + k - q, z + (r + 1) * math.sin(an), M + "oak_leaves[distance=7,persistent=true,waterlogged=false]", False)
    for s in (-1, 1):  # 城壁: 斜面に沿って段で上がる。ところどころ崩れる
        for x in range(20, 39):
            z0 = -9 - (x - 20) * 0.25
            base = p.gy(s * x, z0)
            h = 7 - 5 * max(0, math.sin((x + (4 if s > 0 else 0)) * 0.62) - 0.35) - (x > 34) * (x - 34)
            for b in range(-1, 2):
                for k in range(p.gy(s * x, z0 + b) - base - 2, int(h) + (1 if b and x % 3 == 0 else 0)):
                    p.put(s * x, base + k, z0 + b, br(s * x, k, z0 + b))
        for i in range(9):
            p.boulder(s * (19 + 2.2 * i), -4 + 3 * hash3(i, s, 0, 64), 0.9 + hash3(i, s, 1, 64), br, 65 + i)
    # 門のアーチと旗
    for k in range(0, 181, 4):
        a = math.radians(k)
        for z in (-8, -9, -10):
            for r in (9, 10):
                p.put(r * 1.02 * math.cos(a), 4 + r * 0.92 * math.sin(a), z, br(k, r, z))
    for s in (-1, 1):
        for k in range(5):
            for r in (9, 10):
                for z in (-8, -9, -10):
                    p.put(s * r, k, z, br(r, k, z))
        for k in range(5):
            p.put(s * 6, 11 - k + (k > 2) * 0, -7, M + ("green_wool" if k % 2 else "gray_wool"))
    for x, z in ((-8, 11), (8, 11)):
        lamp(p, x, z, "spruce")


def deep_temple(p):
    """深い神殿: 潮に沈んでいた神殿の前庭。段の上に二列の大きな柱、折れた柱と落ちた破風、奥に巻き貝の紋の壁"""
    p.clear_trees(lambda x, z: abs(x) < 20 and -26 < z < 20)
    pr = mix((M + "prismarine", 3), (M + "prismarine_bricks", 4), (M + "dark_prismarine", 1), seed=71)
    wh = mix((M + "smooth_quartz", 3), (M + "calcite", 3), (M + "diorite", 1), (M + "smooth_sandstone", 1), seed=72)
    for i, (h, x, z) in enumerate([(h, s * 12.5, z) for z, hs in ((12, (13, 5)), (4, (13, 13)), (-4, (13, 13)), (-12, (13, 9))) for s, h in zip((-1, 1), hs)]):
        if p.road(x, z, 4):
            continue
        g = p.gy(x, z)
        for k in range(-3, h + 1):
            r = 2.7 if k < 1 or k >= 12 else 1.75
            for a in range(-3, 4):
                for b in range(-3, 4):
                    d = max(abs(a), abs(b)) * 0.8 + 0.2 * math.hypot(a, b) if r > 2 else math.hypot(a, b)
                    if d <= r and k <= h - (hash3(a, i, b, 73) * 2.5 if h < 13 else 0):
                        flute = r < 2 and d > 1.2 and (a + b) % 2 == 0
                        p.put(x + a, g + k, z + b, (pr if k < 1 or k >= 12 else wh)(x + a, k, z + b) if not flute else M + "quartz_pillar[axis=y]")
        if h < 13:  # 折れた上の部分が横たわる
            d = 1 if x > 0 else -1
            for k in range(6):
                xx = x + d * (3 + k)
                p.ball(xx, p.gy(xx, z + 2) + 1, z + 2 + k * 0.3, 1.75, wh)
    for s in (-1, 1):  # 柱の上の梁 (そろっている側だけつながる)
        z0, z1 = (-14, 6)
        for z in range(z0, z1 + 1):
            y = max(p.gy(s * 12.5, q) for q in (-12, -4, 4, 12)) + 13
            for a in range(-2, 3):
                for k in range(3):
                    if hash3(a, k, z, 74) > 0.06 and not (k == 2 and abs(a) == 2):
                        p.put(s * 12.5 + a, y + k, z, (pr if k != 1 else wh)(a, k, z))
    # 奥の壁: 大きな渦の紋
    y0 = 3
    for x in range(-15, 16):
        for y in range(-2, 25 - abs(x) // 2 + int(2 * hash3(x // 3, 0, 0, 75))):
            for z in (-19, -18, -17):
                if y > p.gy(x, z) - 3:
                    p.put(x, y, z, pr(x, y, z))
    for i in range(230):
        t = i / 229
        a = 5 * math.pi * t
        r = 0.6 + 7.4 * t
        p.put(r * math.cos(a), y0 + 11 + r * math.sin(a), -16, M + "sea_lantern" if i % 23 == 0 else wh(i, 0, 0))
    for i in range(12):
        x, z = (hash3(i, 0, 1, 76) - 0.5) * 34, 6 + 14 * hash3(i, 0, 2, 76)
        if abs(x) > 5:
            p.boulder(x, z, 0.8 + 1.2 * hash3(i, 0, 3, 76), pr, 77 + i)
    for s in (-1, 1):
        for z in (9, 15):
            g = p.gy(s * 6, z)
            for k in range(3):
                p.put(s * 6, g + k, z, M + "prismarine_wall")
            p.put(s * 6, g + 3, z, M + "sea_lantern")


def deep_ice(p):
    """深い氷: 吠える氷の狼のような大口。上下から反った氷の牙、額から枝分かれした氷の角、凍った滝"""
    p.clear_trees(lambda x, z: math.hypot(x, z + 8) < 25)
    ice = mix((M + "blue_ice", 3), (M + "packed_ice", 5), (M + "snow_block", 2), seed=81, grade=0.75)
    p.blob(0, 9, -18, 15, 14, 9, mix((M + "packed_ice", 4), (M + "blue_ice", 2), (M + "snow_block", 2), (M + "stone", 1), seed=82, grade=0.4), 0.35, 83,
           lambda x, y, z: y < 9 and abs(x) < 7 and z > -16)
    for s in (-1, 1):
        # 額の角
        p.tube([(s * 6, 19, -18), (s * 11, 26, -20), (s * 18, 29, -19), (s * 21, 35, -16)], 1.9, 0.5, ice)
        p.tube([(s * 11, 26, -20), (s * 11, 32, -22), (s * 8, 37, -21)], 1.3, 0.5, ice)
        p.tube([(s * 17, 29, -19), (s * 23, 28, -15)], 1.1, 0.4, ice)
        # 目 (青く光る)
        p.ball(s * 6.5, 14, -9.8, 1.5, mix((M + "sea_lantern", 2), (M + "blue_ice", 1)))
        # 上の牙と下の牙
        for k, (x, z, h) in enumerate(((3, -8, 3.4), (6, -8, 6.0), (9, -9, 4.2), (12, -11, 3.4))):
            p.tube([(s * x, 11.5, z), (s * x * 0.97, 11.5 - h * 0.6, z + 0.9), (s * x * 0.93, 11.5 - h, z + 1.2)], 1.3, 0.45, ice)
        for x, z, h, bend in ((9, 4, 7, 2.5), (12, -2, 10, 3.5), (14, -9, 13, 4), (11, 11, 4.5, 1.5), (18, 2, 6, 1.5), (20, -8, 8, 2)):
            g = p.gy(s * x, z)
            p.tube([(s * x, g - 2, z), (s * (x + 0.6), g + h * 0.55, z), (s * (x - bend), g + h, z + 1.2)], 1.9 if h > 6 else 1.4, 0.4, ice)
    for x in range(-15, 16):  # 凍った滝が額から両わきへ
        if abs(x) > 8:
            y = 17 - (abs(x) - 8) * 0.8
            n = int(7 + 6 * hash3(x, 0, 0, 84))
            for k in range(n):
                p.put(x, y - k, -9 - (abs(x) - 8) * 0.35, ice(x, y - k, 0, k / n), False)
    for i in range(16):
        a = i * 0.41
        x, z = 21 * math.sin(a) * (0.7 + 0.4 * hash3(i, 0, 0, 85)), -6 + 17 * math.cos(a)
        if abs(x) > 6:
            p.boulder(x, z, 0.8 + 1.4 * hash3(i, 1, 0, 85), ice, 86 + i)
    for x, z in ((-7, 12), (7, 12)):
        lamp(p, x, z, "spruce", 3, SOUL)


def deep_lava(p):
    """深い溶岩: 地面を割って突き上げた二本の大角と、角のあいだに口を開けた黒い火口。赤い筋が走る"""
    p.clear_trees(lambda x, z: math.hypot(x, z + 8) < 25)
    horn = lambda x, y, z, t: M + "magma_block" if (hash3(x // 2, y // 3, z // 2, 91) < 0.16 and t < 0.8) else M + "crying_obsidian" if t > 0.86 and hash3(x, y, z, 92) < 0.4 else \
        mix((M + "blackstone", 3), (M + "obsidian", 2), (M + "basalt[axis=y]", 2), (M + "polished_blackstone", 1), seed=93)(x, y, z)  # noqa: E731
    for s in (-1, 1):
        g = p.gy(s * 12, -12)
        p.tube([(s * 11, g - 4, -13), (s * 17, g + 8, -14), (s * 17, g + 19, -11), (s * 9, g + 28, -5), (s * 6, g + 30, 2)], 4.4, 0.6, horn)
        for k, (y, z, n) in enumerate(((10, -14, 5), (17, -12, 4), (23, -8.5, 3))):  # 角の節の棘
            x = s * (18.5 - 0.2 * k - (2 if k == 2 else 0))
            p.tube([(x, g + y, z), (x + s * n, g + y + 2.4, z - 1)], 1.3, 0.4, horn)
        p.tube([(s * 14, p.gy(s * 14, 3) - 2, 3), (s * 16.5, p.gy(s * 14, 3) + 5, 4), (s * 13, p.gy(s * 14, 3) + 9, 7)], 2.0, 0.5, horn)
    for t, x, z in ring(70, 13.5):  # 火口の縁
        if z > 4 and abs(x) < 7:
            continue
        zz = z - 12
        g = p.gy(x, zz)
        h = 3 + 4.5 * hash3(round(t * 5), 0, 0, 94) * (0.4 + 0.6 * (z < 0))
        for k in range(-2, int(h)):
            p.ball(x * (1 - 0.018 * k), g + k, zz, 1.7 - 0.12 * k, BASALT, 0.7)
    for i in range(7):  # 地面を走る赤い割れ目
        a = -1.3 + i * 0.43
        x, z = 6 * math.sin(a), 6 * math.cos(a) + 2
        for k in range(16):
            x += math.sin(a + 0.9 * (hash3(i, k, 0, 95) - 0.5))
            z += math.cos(a + 0.9 * (hash3(i, k, 1, 95) - 0.5))
            if abs(x) > 4 or z > 14:
                p.paint(x, z, M + "magma_block")
                for d in (-1, 1):
                    if hash3(round(x), d, round(z), 96) < 0.7:
                        p.paint(x + d, z, M + "blackstone")
    for x, z in ((-7, 13), (7, 13)):
        lamp(p, x, z, "crimson", 3, SOUL)


PIECES = {
    **SMALL.PIECES, **NEW.PIECES,
    "dungeon_bone_pit": (bone_pit, 72), "dungeon_tide_cave": (tide_cave, 34), "dungeon_storm_hollow": (storm_hollow, 34), "dungeon_molten_mine": (molten_mine, 38),
    "dungeon_deep_fort": (deep_fort, 48), "dungeon_deep_temple": (deep_temple, 34), "dungeon_deep_ice": (deep_ice, 34), "dungeon_deep_lava": (deep_lava, 34),
}


def places(idx, lands=None):
    """見どころの場所: 名前 -> (位置, 向き, 部品のセル)"""
    pois = json.loads((DATA / "continent/pois.json").read_text(encoding="utf-8"))
    out = {}
    for land in lands or W.LANDS:
        for e in idx[land]["sites"]["entries"]:
            if e["kind"] != "poi":
                continue
            q = pois[e["index"]]
            if q["kind"] == "gone" or math.hypot(q["x"] - e["pos"][0], q["z"] - e["pos"][2]) > 60:
                continue
            f = DATA / "opening" / ("poi_" + q["kind"] + ("__" + q["name"] if q.get("name") else "") + ".json")
            cells = [(x, y, z) for x, y, z, _ in json.loads(f.read_text(encoding="utf-8"))["blocks"]] if f.exists() else []
            out[q.get("name") or q["kind"]] = (tuple(e["pos"]), e["yaw"], cells)
    return out


def keep_clear(idx):
    """野の自然物を置かない所 (x, z, 半径): 見どころ・町・野営・隠し・巣の体の下・祠・自己テストが地面の穴を見る窓"""
    import check_land
    import lairs
    R = {"poi": 46, "town": 130, "hamlet": 75, "secret": 24, "far_cache": 20}
    used = [(e["pos"][0], e["pos"][2], R.get(e["kind"], 50)) for d in idx.values() for e in d["sites"]["entries"]]
    for f, k in (("secrets.json", "secrets"), ("camps.json", "camps")):
        used += [(e["x"], e["z"], 26) for e in json.loads((DATA / "continent" / f).read_text(encoding="utf-8"))[k]]
    used += [(x, z, 70) for x, z in lairs.shrines().values()]
    used += [(x, z, 62) for x, z in check_land.WINDOWS]
    used += sorted({(int(x) // 12 * 12, int(z) // 12 * 12, 30) for _, x, z, _ in lairs.body_columns()})
    return used


def one(args):
    """土地 1 つ分: 焼き込み → 情景 → 野の自然物"""
    folder, work, lands, names, look = args
    H = np.load(Path(work) / "plan.npz")["H"].astype(np.int32)
    w = W.World(folder, H, lands)
    idx = BAKE.run(w, folder, names, lands)
    at = places(idx, lands)
    t0 = time.time()
    for name in names or PIECES:
        if name not in PIECES or name not in at:
            continue
        fn, r = PIECES[name]
        pos, yaw, cells = at[name]
        s = W.Site(w, pos, yaw, r + 12, cells)
        fn(s)
        n = s.commit()
        if look:
            print(f"  scene {name}: {len(s.done)} blocks, {n} columns", flush=True)
            import eye
            d = s.dump()
            R = s.r
            views = (("front", (5, 3, 33), (0, 8, -8)), ("side", (30, 16, 24), (0, 7, -10))) if name.startswith("dungeon") else (("a", (15, 13, 40), (0, 6, -4)),)
            for tag, (ex, ey, ez), (tx, ty, tz) in views:
                eye.view(d, (ex + R + 0.5, ey + max(0, s.gy(ex, ez)) + 14, ez + R + 0.5), (tx + R, ty + 14, tz + R)).save(Path(look) / f"{name}_{tag}.png")
    if look:
        return
    road = np.load(Path(work) / "H.npz")["road"]
    used = keep_clear(idx)
    n = WILD.run(w, lands[0], road, used)
    if lands[0] == "ember":
        LOWGAP.run(w, "ember", idx)
    print(f"{lands[0]}: wild {n}, tiles {w.save()}, {time.time() - t0:.0f}s", flush=True)
    BAKE.save_index(folder, idx, lands)
    return n


def main(a):
    look = None
    if "--look" in a:
        i = a.index("--look")
        look = a[i + 1]
        Path(look).mkdir(parents=True, exist_ok=True)
        del a[i:i + 2]
    if look:
        return one((a[0], a[1], None, a[2:], look))
    with Pool(4) as pool:  # 土地ごと (大きい土地から)
        list(pool.imap_unordered(one, [(a[0], a[1], [n], a[2:], None) for n in ("ember", "whale", "storm", "tide", "meadow", "outskirts")]))


if __name__ == "__main__":
    main(sys.argv[1:])
