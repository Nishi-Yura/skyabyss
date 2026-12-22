# -*- coding: utf-8 -*-
"""何もなかった土地に足した行き先の情景 (scenes.py が使う)。1 か所に 1 つ、遠くから形で分かる大きな物。
座標は部品と同じ (前 = +z、y 0 = 立つ高さ)。部品 (廃屋・塔など) は真ん中にあり、大きな物はその横か後ろに立つ"""
from __future__ import annotations

import math

from world import Site, hash3, mix, vnoise
from scenes_small import BONE, DARK, DEEP, FIRE, HANG, LANTERN, M, SNOWROCK, STONE, lamp, log, one

IRON = mix((M + "iron_block", 2), (M + "light_gray_concrete", 1), (M + "polished_andesite", 1), seed=401)
RUST = mix((M + "oxidized_cut_copper", 2), (M + "gray_concrete", 2), (M + "polished_deepslate", 2), (M + "waxed_weathered_copper", 1), seed=402)


class Shifted(Site):
    """同じ見どころを、横へ dx・奥へ dz ずらして組む (大きな物が建物に隠れないように)"""

    def __init__(self, p, dx, dz):
        self.__dict__ = p.__dict__.copy()  # 区画の窓・置いた物は共有
        self.dx, self.dz = dx, dz

    def gy(self, x, z):
        return super().gy(x + self.dx, z + self.dz)

    def _at(self, x, y, z):
        return super()._at(x + self.dx, y, z + self.dz)

    def clear_trees(self, hit):
        super().clear_trees(lambda x, z: hit(x - self.dx, z - self.dz))


def open_front(p, r=20, w=13, z1=30):
    """目印が木に埋もれないよう、まわりと前を空ける"""
    p.clear_trees(lambda x, z: math.hypot(x, z) < r or (abs(x) < w and 0 < z < z1))


def titan_anvil(p):
    """巨神の金床: 家より大きな黒い金床と、立てかけた大槌。上の面だけ熱が残る"""
    p.clear_trees(lambda x, z: math.hypot(x, z) < 16 or (abs(x) < 24 and -40 < z < 4))
    m = mix((M + "polished_blackstone", 3), (M + "blackstone", 2), (M + "gray_concrete", 2), (M + "deepslate_tiles", 1), seed=403)
    cz = -26
    g = min(p.gy(x, cz + z) for x in (-9, 0, 9) for z in (-6, 0, 6))
    for y in range(-4, 17):
        # 足・くびれ・胴
        w, d = (10.5, 7.5) if y < 3 else (10.5 - (y - 2) * 1.3, 7.5 - (y - 2) * 0.8) if y < 6 else (5.2, 4.2) if y < 9 else (5.2 + (y - 8) * 1.7, 4.2 + (y - 8) * 0.6) if y < 12 else (12, 6)
        for x in range(-13, 14):
            for z in range(-8, 9):
                if abs(x) <= w and abs(z) <= d and abs(x) + abs(z) <= w + d - 1.5:
                    hot = y == 16 and vnoise(x, 0, z, 4, 404) > 0.58
                    p.put(x, g + y, cz + z, M + "magma_block" if hot else m(x, y, z))
    for k in range(40):  # 角 (つの)
        t = k / 39
        r = 5.2 * (1 - t) ** 0.8 + 0.4
        for y in range(-6, 1):
            for z in range(-6, 7):
                if (y / 1.2) ** 2 + z * z <= r * r and y >= -r:
                    p.put(-12 - 12 * t, g + 16 + y + 1.2 * t, cz + z, m(-12 - k, y, z))
    # 大槌: 柄は地面から金床へ立てかけ、頭は上
    a, b = (22, p.gy(22, -8) - 1, -8), (12, g + 25, -24)
    p.tube([a, b], 1.4, 1.4, one("stripped_dark_oak_log[axis=y]"))
    ux, uz = 0.55, 0.83
    for q in range(-14, 15):
        for i in range(-4, 5):
            for j in range(-3, 4):
                if abs(i) + abs(j) < 6:
                    p.put(12 + ux * q * 0.5 - uz * i, g + 26 + j, -24 + uz * q * 0.5 * -1 - ux * i, M + "gold_block" if abs(q) in (11, 12) else m(q, i, j))
    for i in range(10):
        x, z = -17 + 34 * hash3(i, 0, 0, 405), -13 + 5 * hash3(i, 1, 0, 405)
        if abs(x) > 12:
            p.boulder(x, z, 0.9 + 1.3 * hash3(i, 2, 0, 405), DARK, 406 + i)


def listening_ears(p):
    """聞き耳の石: 地面から立つ、大きな二つの石の耳。向かい合って空を聞く"""
    p.clear_trees(lambda x, z: math.hypot(x, z) < 25)
    for s in (-1, 1):
        cx, cz = s * 19, -5
        g = p.gy(cx, cz)
        H = 20
        for y in range(-3, H + 1):
            for q in range(-9, 10):
                v, u = (y - 9) / 11.2, q / (8.2 - 2.6 * max(0, (4 - y) / 7))
                d = math.hypot(u, v)
                if d > 1:
                    continue
                back = 2.6 * d * d  # 椀のようにくぼむ
                rim, inner = d > 0.80, 0.50 < math.hypot((q - 1) / 5.4, (y - 9.5) / 7.4) < 0.72
                hole = math.hypot(q - 1.5, y - 7.5) < 1.9
                th = 3.4 if rim else 2.6 if inner else 1.4
                for k in range(int(th * 2)):
                    if hole and k > 1:
                        continue
                    p.put(cx - s * (back - 3 + k * 0.5), g + y, cz + q, M + "black_concrete" if hole and k == 1 else STONE(cx + k, y, q))
        p.boulder(cx + s * 4, cz + 2, 2.4, STONE, 411)
        p.boulder(cx + s * 2, cz - 7, 1.8, STONE, 412)
        for k in range(8):  # 耳からこぼれる音の石
            x, z = s * (14 - k * 0.6), cz + 7 + k * 0.6
            p.put(x, p.gy(x, z) + 3 + 2 * math.sin(k * 1.1), z, M + "sea_lantern") if k % 3 == 1 else None


def fallen_tower(p):
    """逆さの塔: 屋根から地面に突き刺さった塔。上になった土台に、土と根がまだついている"""
    open_front(p)
    p.clear_trees(lambda x, z: math.hypot(x - 19, z + 13) < 16)
    x0, z0 = 19, -13
    g = p.gy(x0, z0)
    br = mix((M + "stone_bricks", 4), (M + "cracked_stone_bricks", 2), (M + "mossy_stone_bricks", 2), (M + "andesite", 1), seed=421)
    lx, lz = 0.16, 0.08
    for y in range(-4, 34):
        ox, oz = x0 + lx * y, z0 + lz * y
        r = 2.0 + (y + 4) * 0.95 if y < 1 else 6.4 if y in (1, 2, 3) else 5.2 if y < 26 else 6.6
        for a in range(-8, 9):
            for b in range(-8, 9):
                d = math.hypot(a, b)
                if d > r + 0.2:
                    continue
                ang = math.atan2(b, a)
                win = y > 5 and y < 25 and y % 7 in (2, 3, 4) and abs(math.sin(2 * ang)) < 0.16 and d > r - 1.6
                if y < 1:
                    p.put(ox + a, g + y, oz + b, M + ("dark_prismarine" if (y + a) % 3 else "cyan_terracotta"))
                elif d < r - 1.3 and y > 3:
                    p.put(ox + a, g + y, oz + b, M + "air" if y % 7 else M + "spruce_planks")
                else:
                    p.put(ox + a, g + y, oz + b, M + "air" if win else M + "polished_andesite" if y in (3, 26) else br(a, y, b))
    y = 34
    ox, oz = x0 + lx * y, z0 + lz * y
    soil = mix((M + "dirt", 3), (M + "coarse_dirt", 2), (M + "rooted_dirt", 2), (M + "stone", 2), seed=422)
    p.blob(ox, g + y + 1.5, oz, 8.4, 3.6, 8.0, soil, 0.45, 423)
    for a in range(-8, 9):
        for b in range(-8, 9):
            for k in range(6, -1, -1):
                if (p.get(ox + a, g + y + k, oz + b) or "").split("[")[0] in (M + "dirt", M + "coarse_dirt", M + "rooted_dirt"):
                    p.put(ox + a, g + y + k, oz + b, M + "grass_block[snowy=false]")
                    break
    for i in range(12):
        an = i * 0.52
        a = (ox + 7 * math.sin(an), g + y, oz + 7 * math.cos(an))
        p.tube([a, (a[0] + 2.4 * math.sin(an), a[1] - 2 - 3 * hash3(i, 0, 0, 424), a[2] + 2.4 * math.cos(an)), (a[0] + 2.8 * math.sin(an), a[1] - 5 - 5 * hash3(i, 0, 0, 424), a[2] + 2.8 * math.cos(an))], 0.8, 0.3, one("mangrove_wood[axis=y]"))
    p.tube([(ox - 1, g + y + 4, oz), (ox - 1.4, g + y + 8, oz)], 0.8, 0.6, one("oak_wood[axis=y]"))
    p.blob(ox - 1.4, g + y + 10, oz, 3.4, 2.4, 3.4, one("oak_leaves[distance=1,persistent=true,waterlogged=false]"), 0.4, 425, over=False)
    for k in range(20):  # 刺さってめくれた土
        an = k * math.pi / 10
        x, z = x0 + 8.4 * math.sin(an), z0 + 8.4 * math.cos(an)
        if math.hypot(x, z) > 9:
            p.ball(x, p.gy(x, z), z, 1.2 + 1.3 * hash3(k, 0, 0, 426), soil, 0.9)


def calf_rest(p):
    """子鯨の眠り: 地面から跳ね上がった形のまま石になった子鯨。頭と尾が両わきの土にもぐる"""
    open_front(p, 22, 16)
    p.clear_trees(lambda x, z: abs(x) < 34 and -36 < z < 6)
    skin = mix((M + "tuff", 3), (M + "stone", 2), (M + "deepslate[axis=y]", 2), (M + "moss_block", 1), seed=431)
    N, pts = 120, []
    for i in range(N):
        t = i / (N - 1)
        a = math.pi * (0.04 + 0.92 * t)
        x, y = -21 * math.cos(a), 21 * math.sin(a) - 3
        pts.append((t, x, y, -22 + 3 * math.sin(a * 2)))
    for t, x, y, z in pts:
        r = 6.6 * math.sin(math.pi * min(1, 0.14 + 0.92 * (1 - t))) ** 0.75 * (1 - 0.55 * t) + 1.1
        for a in range(-8, 9):
            for b in range(-8, 9):
                for c in (0,):
                    d = math.hypot(a, b)
                    if d <= r:
                        # 断面は体の向きに直角。a = 半径の向き、b = 横
                        ux, uy = x / 21, (y + 3) / 21
                        belly = a < -r * 0.45
                        groove = belly and b % 2 == 0
                        p.put(x + ux * a, y + uy * a, z + b, M + "calcite" if belly and not groove else M + "light_gray_terracotta" if groove else skin(x + ux * a, y + uy * a, z + b))
    for s in (-1, 1):
        t, x, y, z = pts[30]
        p.tube([(x, y, z + s * 5), (x + 4, y - 3, z + s * 11), (x + 9, y - 6, z + s * 14)], 1.9, 0.6, skin, 0.7)
        t, x, y, z = pts[16]
        p.ball(x - 1, y + 1, z + s * 6.2, 1.1, one("black_concrete"))
        t, x, y, z = pts[108]
        p.tube([(x, y, z), (x + 5, y + 4, z + s * 5), (x + 6, y + 9, z + s * 9)], 1.8, 0.6, skin, 0.8)
    for sx in (-20, 20):
        for k in range(14):
            an = k * math.pi / 7
            x, z = sx + 8 * math.sin(an), -22 + 8 * math.cos(an)
            p.ball(x, p.gy(x, z), z, 1.0 + 1.4 * hash3(k, sx, 0, 432), STONE, 0.8)


def anchor_hill(p):
    """錨の丘: 半分埋まった、とほうもなく大きな錨。輪のつながった鎖が海へ向かって地面をくぐる"""
    p.clear_trees(lambda x, z: math.hypot(x, z) < 14 or (abs(x) < 28 and -36 < z < 0))
    cz = -22
    g = p.gy(0, cz)
    tilt = 0.24

    def at(x, y, dz=0.0):
        return x * math.cos(tilt) + y * math.sin(tilt), g + y * math.cos(tilt) - x * math.sin(tilt), cz + dz

    p.tube([at(0, -3), at(0, 34)], 3.3, 2.6, RUST)
    for s in (-1, 1):
        p.tube([at(0, 0), at(s * 8, 1.4), at(s * 15, 8), at(s * 17, 14)], 3.4, 2.2, RUST)
        for k in range(8):  # 爪: 三角の板
            w = 4.4 * (1 - k / 8)
            for q in range(-int(w * 2), int(w * 2) + 1):
                p.ball(*at(s * (17.4 - 0.55 * k), 11 + k * 0.95, q * 0.5), 1.2, RUST)
        p.tube([at(0, 29), at(s * 10, 29)], 2.0, 1.6, one("dark_oak_wood[axis=y]"))
        p.ball(*at(s * 10.6, 29), 2.5, RUST)
    for k in range(44):
        a = k * math.pi / 22
        p.ball(*at(3.6 * math.cos(a), 37.4 + 3.6 * math.sin(a)), 1.4, RUST)
    # 鎖: 輪を一つおきに寝かせ、地面をくぐりながら遠ざかる
    x, z, d = at(0, 40)[0] + 4, cz, (0.93, -0.36)
    y = at(0, 40)[1]
    for i in range(11):
        nx, nz = x + d[0] * 4.6, z + d[1] * 4.6
        ny = max(y - 7.5, p.gy(nx, nz) + (0.8 if i % 3 else -1.6)) if math.hypot(nx, nz) < p.r - 5 else y
        if math.hypot(nx, nz) >= p.r - 5:
            break
        ax = [(nx - x) / 2, (ny - y) / 2, (nz - z) / 2]
        side = (0, 1.5, 0) if i % 2 and abs(ny - y) < 3 else (-d[1] * 1.7, 0, d[0] * 1.7)
        for k in range(26):
            a = k * math.pi / 13
            p.ball(x + ax[0] * (1 + 1.25 * math.cos(a)) + side[0] * math.sin(a), y + ax[1] * (1 + 1.25 * math.cos(a)) + side[1] * math.sin(a),
                   z + ax[2] * (1 + 1.25 * math.cos(a)) + side[2] * math.sin(a), 1.05, RUST)
        x, y, z = nx, ny, nz
    for k in range(12):
        a = k * math.pi / 6
        X, Z = 5.5 * math.sin(a), cz + 5 * math.cos(a)
        p.ball(X, p.gy(X, Z), Z, 1.4 + hash3(k, 0, 0, 441), mix((M + "sandstone", 2), (M + "calcite", 1), (M + "stone", 1), seed=442), 0.8)


def spiral_frost(p):
    """渦氷の小屋: 上へ広がる竜巻がそのまま凍った氷の渦。中は空いていて見上げられる"""
    open_front(p)
    p.clear_trees(lambda x, z: math.hypot(x + 19, z + 14) < 18)
    x0, z0 = -19, -14
    g = p.gy(x0, z0)
    ice = mix((M + "blue_ice", 2), (M + "packed_ice", 4), (M + "snow_block", 2), seed=451, grade=0.6)
    for arm in range(3):
        N = 260
        for i in range(N):
            t = i / (N - 1)
            a = arm * 2.094 + t * 2 * math.pi * 1.7
            R = 3.2 + 10.5 * t ** 1.7
            y = -2 + 38 * t
            c = (x0 + R * math.cos(a) + 2.5 * t * math.sin(t * 5), g + y, z0 + R * math.sin(a))
            r = 1.9 - 1.0 * t
            for k in range(-2, 3):  # 帯のように縦に厚い
                p.ball(c[0], c[1] + k * 0.8, c[2], r * (1 - abs(k) * 0.12), ice, u=t)
            if i % 26 == 13 and t > 0.25:
                p.tube([c, (c[0] + 4 * math.cos(a + 0.7), c[1] + 1.5, c[2] + 4 * math.sin(a + 0.7))], 0.9, 0.3, ice)
    for i in range(16):
        a, R = i * 2.4, 6 + 6 * hash3(i, 0, 0, 452)
        x, z = x0 + R * math.cos(a), z0 + R * math.sin(a)
        if math.hypot(x, z) > 11:
            h = p.gy(x, z)
            p.tube([(x, h - 1, z), (x + 0.6 * math.cos(a), h + 2 + 3 * hash3(i, 1, 0, 452), z + 0.6 * math.sin(a))], 1.1, 0.3, ice)


def ash_hourglass(p):
    """灰の砂時計: 黒い柱に抱えられた大きな硝子の砂時計。灰は下から上へ細くのぼっている"""
    open_front(p)
    p = Shifted(p, -19, 8)
    p.clear_trees(lambda x, z: math.hypot(x, z + 21) < 15)
    cz = -21
    g = min(p.gy(x, cz + z) for x in (-9, 0, 9) for z in (-9, 0, 9))
    H = 32
    fr = mix((M + "polished_blackstone_bricks", 3), (M + "polished_blackstone", 2), (M + "blackstone", 1), seed=461)
    ash = mix((M + "light_gray_concrete_powder", 3), (M + "gray_concrete_powder", 2), (M + "white_concrete_powder", 1), seed=462)
    for y in range(-5, H + 5):
        plate = y < 3 or y > H - 1
        for x in range(-11, 12):
            for z in range(-11, 12):
                d = math.hypot(x, z)
                if plate:
                    R = 10.6 if y in (0, 1, H + 1, H + 2) or y < 0 else 9.2
                    if d <= R and (y <= H + 2 or d <= 5 - (y - H - 3)):
                        p.put(x, g + y, cz + z, M + "gold_block" if y in (2, H) and 8.2 < d <= 9.2 and (x * 3 + z) % 7 == 0 else fr(x, y, z))
                    continue
                t = (y - 3) / (H - 4)
                r = 1.4 + 6.4 * abs(math.cos(math.pi * t)) ** 0.75
                if d <= r and d > r - 1.0:
                    p.put(x, g + y, cz + z, M + "light_gray_stained_glass" if hash3(x, y, z, 463) < 0.12 else M + "glass")
                elif d <= r - 1.0:
                    low = y - 3 < 5 - d * 0.35
                    up = t > 0.62 and y > H - 10 + d * 0.5
                    thread = d < 0.8
                    p.put(x, g + y, cz + z, ash(x, y, z) if low or up else M + "gray_stained_glass" if thread else M + "air")
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        x, z = 9.2 * math.cos(a), 9.2 * math.sin(a)
        for y in range(2, H + 1):
            tw = 0.5 * math.sin(y * 0.8 + k)
            p.ball(x + tw, g + y, cz + z + tw, 1.0 if y not in (3, 4, H - 1, H - 2, H // 2) else 1.6, fr)
    for x, z in ((-12, -10), (12, -10)):
        h = p.gy(x, z)
        for k in range(3):
            p.put(x, h + k, z, M + "polished_blackstone_wall")
        p.put(x, h + 3, z, FIRE)


def lone_wing(p):
    """片翼の岩: 斜面から空へ伸びる、羽根の一枚一枚まで石でできた大きな翼"""
    p.clear_trees(lambda x, z: math.hypot(x, z) < 15 or (abs(x) < 34 and -36 < z < -4))
    cz = -23
    g = p.gy(-12, cz)
    p.tube([(-14, g - 4, cz), (-13, g + 9, cz), (-6, g + 20, cz), (6, g + 26, cz), (20, g + 27, cz)], 3.0, 1.0, DEEP)
    arm = [(-13.4, 6), (-12, 12), (-9.5, 16.4), (-6, 20), (-1.5, 22.8), (3.5, 25), (9, 26.2), (15, 26.8), (20, 27)]
    for i, (x, y) in enumerate(arm):
        L = 9 + 12.5 * math.sin(math.pi * min(1, 0.22 + i / 11))
        lean = -0.10 + 0.105 * i
        for k in range(int(L * 2)):
            t = k / (L * 2)
            w = 1.9 * math.sqrt(max(0, 1 - max(0, (t - 0.7) / 0.3) ** 2))
            X, Y = x + lean * k * 0.5, y - k * 0.5 * (1 - 0.35 * lean)
            for q in range(-int(w * 2), int(w * 2) + 1):
                edge = abs(q) >= int(w * 2) - 0
                m = SNOWROCK(X + q, Y, i, 0.25 + 0.6 * t) if q else M + "light_blue_terracotta" if k % 3 else M + "polished_deepslate"
                p.put(X + q * 0.5, g + Y, cz + (0 if i % 2 else 1) + (1 if edge else 0), M + "deepslate_tiles" if edge and t < 0.9 else m)
    for k in range(9):  # 上の短い羽根
        x, y = -13 + k * 3.6, 9 + 18 * math.sin(min(1.45, 0.12 + k * 0.19))
        p.tube([(x, g + y, cz + 2), (x + 1.4, g + y - 5, cz + 2.4)], 1.4, 0.7, SNOWROCK)
    for k in range(14):
        a = k * math.pi / 7
        p.boulder(-14 + 6 * math.sin(a), cz + 5 * math.cos(a), 1.3 + 1.6 * hash3(k, 0, 0, 471), DEEP, 472 + k)
    for i in range(6):  # 落ちた羽根
        x, z = 12 + 3.4 * i, -13 + 4 * hash3(i, 0, 0, 473)
        h = p.gy(x, z)
        p.tube([(x, h - 1, z), (x + 1, h + 3 + 2 * hash3(i, 1, 0, 473), z - 1)], 1.0, 0.4, SNOWROCK)


def moon_shell(p):
    """落ちた月の殻: 割れて地面にめりこんだ、白く大きな球。中は空で、奥が静かに光る"""
    open_front(p)
    p = Shifted(p, -18, 10)
    p.clear_trees(lambda x, z: math.hypot(x + 4, z + 25) < 19)
    cx, cz, R = -4, -25, 14.5
    g = p.gy(cx, cz)
    cy = g + 8
    crust = mix((M + "calcite", 3), (M + "smooth_quartz", 2), (M + "diorite", 2), (M + "light_gray_concrete", 1), seed=481, scale=5)
    craters = [(hash3(i, 0, 0, 482) * 2 - 1, hash3(i, 1, 0, 482) * 2 - 1, hash3(i, 2, 0, 482) * 2 - 1, 0.2 + 0.18 * hash3(i, 3, 0, 482)) for i in range(16)]
    n = int(R + 2)
    for x in range(-n, n + 1):
        for y in range(-n, n + 1):
            for z in range(-n, n + 1):
                d = math.sqrt(x * x + y * y + z * z)
                if d > R + 0.3 or d < 1:
                    continue
                u = (x / d, y / d, z / d)
                # 割れ目: 前 (+z) の上から右へ。ぎざぎざの縁
                ang = u[2] * 0.80 + u[1] * 0.42 + u[0] * 0.30 + 0.16 * (vnoise(x, y, z, 3.2, 483) - 0.5) * 2
                if ang > 0.62:
                    continue
                crater = 0
                for a, b, c, q in craters:
                    m = math.sqrt(a * a + b * b + c * c) + 1e-6
                    e = math.acos(max(-1, min(1, (u[0] * a + u[1] * b + u[2] * c) / m)))
                    if e < q:
                        crater = max(crater, 1.7 * (1 - (e / q) ** 2))
                if d > R - crater:
                    continue
                if d > R - 2.6:
                    p.put(cx + x, cy + y, cz + z, M + "light_gray_concrete" if crater > 0.4 else crust(x, y, z))
                elif d > R - 3.6:
                    p.put(cx + x, cy + y, cz + z, M + ("pearlescent_froglight[axis=y]" if hash3(x // 2, y // 2, z // 2, 484) < 0.2 else "smooth_basalt" if hash3(x, y, z, 485) < 0.3 else "end_stone"))
                elif cy + y > g - 1:
                    p.put(cx + x, cy + y, cz + z, M + "air")
    for k in range(9):  # はがれた殻のかけら
        a = -0.9 + k * 0.32
        x, z = cx + 18 * math.sin(a), cz + 17 * math.cos(a)
        if math.hypot(x + p.dx, z + p.dz) > 11:
            p.boulder(x, z, 1.2 + 1.8 * hash3(k, 0, 0, 486), crust, 487 + k)


def stair_to_sky(p):
    """空への階段: 柱のまわりを回って登る石の段。上の台から土地を見わたせる。段はそこで終わる"""
    p.clear_trees(lambda x, z: math.hypot(x, z) < 11 or math.hypot(x, z + 20) < 12)
    cz = -20
    g = p.gy(0, cz)
    H = 38
    pale = mix((M + "calcite", 3), (M + "polished_diorite", 2), (M + "smooth_quartz", 1), (M + "tuff", 1), seed=491)
    for y in range(-4, H):
        r = 2.4 if y < 2 else 1.5 if y < H - 3 else 1.5 + (y - H + 4) * 0.8
        for a in range(-5, 6):
            for b in range(-5, 6):
                if math.hypot(a, b) <= r and not (12 < y < H - 5 and hash3(a, y, b, 492) < 0.05):
                    p.put(a, g + y, cz + b, pale(a, y, b))
    for i in range(H * 2 - 1):  # 半段ずつ
        a = i * 0.30 + math.pi / 2
        y = i / 2
        for r in range(4, 13):
            for da in (-0.13, 0, 0.13):
                R = 1.4 + r * 0.4
                x, z = R * math.cos(a + da), cz + R * math.sin(a + da)
                p.put(x, g + int(y), z, M + "polished_diorite_slab[type=%s,waterlogged=false]" % ("top" if i % 2 else "bottom"))
                for h in (1, 2, 3):
                    if not (p.get(x, g + int(y) + h, z) or "").endswith("top,waterlogged=false]"):
                        p.put(x, g + int(y) + h, z, M + "air") if h < 3 else None
        if i % 9 == 4:
            x, z = 6.6 * math.cos(a), cz + 6.6 * math.sin(a)
            p.put(x, g + int(y), z, pale(0, i, 0))
            p.put(x, g + int(y) + 1, z, M + "diorite_wall")
            p.put(x, g + int(y) + 2, z, LANTERN)
    for a in range(-6, 7):
        for b in range(-6, 7):
            d = math.hypot(a, b)
            if d <= 6 and not (d > 1.8 and abs(math.atan2(b, a) - ((H * 2 - 2) * 0.30 + math.pi / 2 + math.pi) % (2 * math.pi) + math.pi) < 1.15 and d > 1.8):
                p.put(a, g + H - 1, cz + b, pale(a, 0, b))
                if d > 5.2 and (a + b) % 2 == 0:
                    p.put(a, g + H, cz + b, M + "diorite_wall")
    p.put(0, g + H, cz, M + "polished_diorite")
    p.put(0, g + H + 1, cz, LANTERN)
    for k in range(5):  # 続きの段だけが宙に残る
        a = 0.7 + k * 0.42
        for r in range(3):
            p.put((4 + r) * math.cos(a) * 1.4, g + H + 3 + k * 2, cz + (4 + r) * math.sin(a) * 1.4, pale(r, k, 0))


def ship_tree(p):
    """舟を抱く木: 大木のわきで、太い根の腕に高く持ち上げられた古い帆船"""
    p.clear_trees(lambda x, z: math.hypot(x, z) < 16 or (abs(x + 26) < 14 and abs(z + 4) < 18))
    x0, z0 = -26, -4
    g = max(p.gy(x0, z0 + b) for b in (-10, 0, 10))
    y0 = g + 12
    wood = mix((M + "spruce_planks", 3), (M + "dark_oak_planks", 2), (M + "stripped_spruce_log[axis=z]", 1), seed=501, scale=4)
    for b in range(-15, 16):
        t = b / 15
        W = 5.4 * (1 - abs(t) ** 2.6) + (0.5 if t < 0 else 0)
        keel, rail = 2.6 * abs(t) ** 2.4, 6.2 + 2.6 * abs(t) ** 2
        for y in range(0, 11):
            if y < keel or y > rail:
                continue
            u = min(1, (y - keel) / 4.2)
            w = W * math.sqrt(u) if u > 0 else 0.4
            for a in range(-7, 8):
                if abs(a) <= w + 0.3:
                    shell = abs(a) > w - 0.9 or y - keel < 1
                    hole = 3 < b < 8 and a > 2 and 1 < y < 5  # 横腹の破れ
                    deck = y == 5
                    p.put(x0 + a, y0 + y, z0 + b, M + "air" if hole or (not shell and not deck) else M + "stripped_dark_oak_log[axis=z]" if y >= rail - 1 else wood(a, y, b))
    for zz, h in ((-5, 17), (6, 12)):  # 帆柱と、破れた帆
        for k in range(h):
            p.put(x0, y0 + 5 + k, z0 + zz, log("stripped_spruce"))
        for a in range(-6, 7):
            p.put(x0 + a, y0 + 5 + h - 3, z0 + zz, log("stripped_spruce", "x"))
            for k in range(int((h - 7) * (1 - 0.5 * hash3(a // 2, zz, 0, 502)))):
                if abs(a) < 6 and hash3(a, k, zz, 503) > 0.08:
                    p.put(x0 + a, y0 + 5 + h - 4 - k, z0 + zz + 1 + round(1.2 * math.sin(k * 0.5)), M + "white_wool" if (a + 6) // 3 % 2 else M + "light_gray_wool")
    root = mix((M + "oak_wood[axis=y]", 4), (M + "moss_block", 1), seed=504)
    for s in (-1, 1):
        for zz, k in ((-9, 0), (0, 1), (9, 2)):
            x = x0 + s * (10 + k % 2)
            h = p.gy(x, z0 + zz)
            p.tube([(x + s * 2, h - 2, z0 + zz), (x, h + 6, z0 + zz + 1), (x0 + s * 6.6, y0 + 3, z0 + zz), (x0 + s * 5.4, y0 + 9, z0 + zz - 1), (x0 + s * 2.6, y0 + 10.5, z0 + zz)], 1.9, 0.7, root)
    for zz in (-9, 9):
        p.tube([(x0, p.gy(x0, z0 + zz) - 2, z0 + zz), (x0 + 1, g + 6, z0 + zz), (x0, y0 + 1, z0 + zz * 0.8)], 2.2, 1.4, root)
    p.tube([(-9, 4, -2), (-14, 7, -3), (x0 + 5, y0 + 1, z0)], 1.6, 1.2, root)


def giant_torch(p):
    """灯を持つ手: 岩から突き出た大きな腕が、鉄の灯を海へかざす"""
    open_front(p, 24, 16)
    p = Shifted(p, 18, 8)
    p.clear_trees(lambda x, z: math.hypot(x, z + 20) < 15)
    cz = -20
    g = p.gy(0, cz)
    st = mix((M + "stone", 3), (M + "andesite", 3), (M + "smooth_stone", 1), (M + "mossy_cobblestone", 1), seed=511)
    p.tube([(-3, g - 5, cz - 2), (-1.5, g + 9, cz - 1), (0, g + 20, cz)], 5.2, 3.9, st)
    for k in range(40):  # 手首の輪
        a = k * math.pi / 20
        p.ball(-0.7 + 4.9 * math.cos(a), g + 15, cz + 4.9 * math.sin(a), 1.0, IRON)
    p.blob(0, g + 24, cz, 5.6, 5.0, 4.4, st, 0.06, 512)
    p.tube([(0, g + 14, cz + 6.4), (0, g + 38, cz + 5.2)], 1.6, 1.8, one("stripped_dark_oak_log[axis=y]"))  # 灯の柄
    for i in range(4):  # 四本の指が柄を握る
        y = g + 21 + i * 2.5
        p.tube([(4.6 - 0.3 * i, y, cz + 1), (4.4, y + 0.3, cz + 6.4), (0, y + 0.3, cz + 8.6), (-3.2, y, cz + 7)], 1.45, 1.1, st)
    p.tube([(-4.4, g + 22, cz + 1), (-4.8, g + 26, cz + 5), (-1.6, g + 28.5, cz + 7.4)], 1.7, 1.2, st)
    for y in range(9):  # 火皿と火
        r = 2.4 + 0.55 * y if y < 6 else 5.6
        for a in range(-7, 8):
            for b in range(-7, 8):
                d = math.hypot(a, b)
                if d <= r and (d > r - 1.2 or y < 2):
                    if y < 7 or (a * 2 + b) % 3 == 0:
                        p.put(a, g + 37 + y, cz + 5 + b, IRON(a, y, b))
                elif d <= r and y in (2, 3, 4):
                    p.put(a, g + 37 + y, cz + 5 + b, M + ("shroomlight" if hash3(a, y, b, 513) < 0.4 else "magma_block"))
    for k in range(5):
        a = k * 1.26
        p.tube([(2.4 * math.cos(a), g + 41, cz + 5 + 2.4 * math.sin(a)), (1.4 * math.cos(a + 0.8), g + 46 + 3 * hash3(k, 0, 0, 514), cz + 5 + 1.4 * math.sin(a + 0.8))], 1.5, 0.4,
               mix((M + "shroomlight", 2), (M + "orange_stained_glass", 2), (M + "yellow_stained_glass", 2), seed=515, grade=0.7))
    for k in range(18):
        a = k * math.pi / 9
        p.boulder(-3 + 8 * math.sin(a), cz - 2 + 7.5 * math.cos(a), 1.5 + 1.9 * hash3(k, 0, 0, 516), st, 517 + k)


PIECES = {
    "titan_anvil": (titan_anvil, 44), "listening_ears": (listening_ears, 34), "fallen_tower": (fallen_tower, 38), "calf_rest": (calf_rest, 42),
    "anchor_hill": (anchor_hill, 48), "spiral_frost": (spiral_frost, 40), "ash_hourglass": (ash_hourglass, 36), "lone_wing": (lone_wing, 42),
    "moon_shell": (moon_shell, 46), "stair_to_sky": (stair_to_sky, 34), "ship_tree": (ship_tree, 46), "giant_torch": (giant_torch, 36),
}
__all__ = ["PIECES", "BONE", "HANG", "lamp"]
