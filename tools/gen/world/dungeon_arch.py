# -*- coding: utf-8 -*-
"""ダンジョンの「建てた部屋」の部品 (docs/design/55 の 5)。dungeon_halls.py (主の間) と dungeon_minis.py (小ダンジョン) が使う。

  Hall … dungeon_kit.Cave に、式で彫る carve・まだらにならない石の配り方 blend・柱・梁・弧・結晶・釣り灯り・部屋の明るさ glow を足したもの
座標は dungeon_kit と同じ (原点 = 入口の立つ所、y 0 が立つ高さ、床の石は y -1)
"""
import math

import numpy as np

import dungeon_kit as K
from dungeon_kit import AIR, CHAIN_Y, hsh, lantern, slab, stair, vnoise  # noqa: F401

M = "minecraft:"
BARS_X = M + "iron_bars[east=true,north=false,south=false,waterlogged=false,west=true]"
BARS_Z = M + "iron_bars[east=false,north=true,south=true,waterlogged=false,west=false]"
WATER = M + "water[level=0]"
FALL = M + "water[level=8]"
LAVA = M + "lava[level=0]"
LAVA_FALL = M + "lava[level=8]"


def rod(axis_or_face="up"):
    return M + f"lightning_rod[facing={axis_or_face},powered=false,waterlogged=false]"


def post(block):
    return M + f"{block}_wall[east=none,north=none,south=none,up=true,waterlogged=false,west=none]"


def bulb(kind="waxed_copper_bulb"):
    return M + f"{kind}[lit=true,powered=false]"


def candle(n=3, color=""):
    return M + f"{color + '_' if color else ''}candle[candles={n},lit=true,waterlogged=false]"


FACE = {(1, 0): "east", (-1, 0): "west", (0, 1): "south", (0, -1): "north"}


class Hall(K.Cave):
    zones = ()      # 建物の中 (x0, x1, y0, y1, z0, z1)。つらら石・草・光る苔を生やさない

    def wild(self, only=None):
        def ok(x, y, z):
            return not any(a <= x <= b and c <= y <= d and e <= z <= f for a, b, c, d, e, f in self.zones) and (only is None or only(x, y, z))
        return ok

    def ceiling_drips(self, mats, chance, seed, max_len=3, only=None):
        super().ceiling_drips(mats, chance, seed, max_len, self.wild(only))

    def floor_scatter(self, states, chance, seed, only=None):
        super().floor_scatter(states, chance, seed, self.wild(only))

    def wall_lichen(self, chance, seed):
        had = set(self.blk)
        super().wall_lichen(chance, seed)
        ok = self.wild()
        for q in [q for q in self.blk if q not in had and not ok(*q)]:
            del self.blk[q]

    def ladder(self, x, z, y0, y1, out, post):
        """上の足場 (x, z の床の上 y1) へ、y0 から上る梯子。out = 足場から見て梯子の側。手すりはそこだけ切る"""
        dx, dz = out
        for y in range(y0, y1):
            if self.is_air(x, y, z):
                self.put(x, y, z, post)
            self.put(x + dx, y, z + dz, "minecraft:ladder[facing=%s,waterlogged=false]" % FACE[out])
        for y in (y1, y1 + 1):
            self.put(x, y, z, "minecraft:air")
            self.put(x + dx, y, z + dz, "minecraft:air")

    def ladder_near(self, ax, az, y0, y1, post):
        """(ax, az) のいちばん近くで、段の縁に梯子を掛けられる所を探して掛ける"""
        best = None
        for x in range(self.x0 + 2, self.x1 - 1):
            for z in range(self.z0 + 2, self.z1 - 1):
                d = math.hypot(x - ax, z - az)
                if d > 9 or best and d >= best[0] or self.is_air(x, y1 - 1, z) or not self.is_air(x, y1 + 1, z):
                    continue
                for (dx, dz) in FACE:
                    lx, lz = x + dx, z + dz
                    back = self.is_air(x - dx, y1, z - dz) and not self.is_air(x - dx, y1 - 1, z - dz)
                    if back and all(self.is_air(lx, y, lz) for y in range(y0, y1 + 2)) and not self.is_air(lx, y0 - 1, lz):
                        best = (d, x, z, (dx, dz))
        assert best, ("梯子を掛ける所が無い", ax, az, y0, y1)
        self.ladder(best[1], best[2], y0, y1, best[3], post)
        return best

    def fix_views(self):
        """撮影の立ち位置 view_<名> を、そのそばで一番ひらけた所へ"""
        for k in [k for k in self.marks if k.startswith("view_") and k + "_to" in self.marks]:
            (x, y, z), to = self.marks[k], self.marks[k + "_to"]
            spots = [(x + dx, y + dy, z + dz) for dy in (0, -1, 1, -2, 2, -3) for dx in (0, 2, -2, 4, -4, 6, -6) for dz in (0, 2, -2, 4, -4)]
            self.mark(k, *best_view(self, to, spots))

    # ---------------------------------------------------------------- 彫る
    def carve(self, f, x0=None, x1=None, y0=None, y1=None, z0=None, z1=None, val=True):
        """f(X, Y, Z) が真の所を空きにする (範囲を省けば全体)"""
        b = self.box(self.x0 if x0 is None else x0, self.x1 if x1 is None else x1, self.y0 if y0 is None else y0,
                     self.y1 if y1 is None else y1, self.z0 if z0 is None else z0, self.z1 if z1 is None else z1)
        sl, X, Y, Z = b
        m = f(X, Y, Z)
        if val:
            self.air[sl] |= m
        else:
            self.air[sl] &= ~m

    def cut(self, x0, x1, y0, y1, z0, z1):
        self.fill_air(x0, x1, y0, y1, z0, z1)

    def vault(self, x0, x1, z0, z1, y0, spring, rise, along="z"):
        """かまぼこ形の部屋。spring まで真っすぐな壁、その上に半円の屋根 (高さ rise)"""
        if along == "z":
            c, r = (x0 + x1) / 2, (x1 - x0) / 2 + 0.6
            self.carve(lambda X, Y, Z: Y <= y0 + spring + rise * np.sqrt(np.clip(1 - ((X - c) / r) ** 2, 0, 1)), x0, x1, y0, y0 + spring + rise, z0, z1)
        else:
            c, r = (z0 + z1) / 2, (z1 - z0) / 2 + 0.6
            self.carve(lambda X, Y, Z: Y <= y0 + spring + rise * np.sqrt(np.clip(1 - ((Z - c) / r) ** 2, 0, 1)), x0, x1, y0, y0 + spring + rise, z0, z1)

    def drum(self, cx, cz, r, y0, spring, rise, sides=0, turn=0.0):
        """円い (sides = 0) か多角形の部屋に丸屋根"""
        def f(X, Y, Z):
            d = radius(X - cx, Z - cz, sides, turn) / r
            return (d <= 1) & (Y <= y0 + spring + rise * np.sqrt(np.clip(1 - d * d, 0, 1)))
        self.carve(f, cx - r * 1.2, cx + r * 1.2, y0, y0 + spring + rise, cz - r * 1.2, cz + r * 1.2)

    # ---------------------------------------------------------------- 置く
    def dig(self, x, y, z):
        """石を抜いて空きに"""
        if self.inside(x, y, z):
            self.air[self.idx(x, y, z)] = True
            self.mats.pop((x, y, z), None)
            self.blk.pop((x, y, z), None)

    def face(self, x, y, z, s):
        """見えている石だけ替える"""
        if (x, y, z) in self.mats:
            self.mats[(x, y, z)] = s

    def fill(self, x0, x1, y0, y1, z0, z1, s):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            for y in range(min(y0, y1), max(y0, y1) + 1):
                for z in range(min(z0, z1), max(z0, z1) + 1):
                    v = s(x, y, z) if callable(s) else s
                    if v:
                        self.put(x, y, z, v)

    def line(self, a, b, r, s, taper=0.0, keep=None):
        """太さ r の棒 (梁・根・結晶)。taper = 先で細くなる割合。keep(x, y, z) が偽の所には置かない"""
        a, b = np.array(a, float), np.array(b, float)
        L = max(1e-6, np.linalg.norm(b - a))
        n = int(L * 2) + 1
        seen = set()
        for i in range(n + 1):
            t = i / n
            p = a + (b - a) * t
            rr = r * (1 - taper * t)
            k = int(math.ceil(rr))
            for dx in range(-k, k + 1):
                for dy in range(-k, k + 1):
                    for dz in range(-k, k + 1):
                        q = (int(round(p[0])) + dx, int(round(p[1])) + dy, int(round(p[2])) + dz)
                        if q in seen or (q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2 + (q[2] - p[2]) ** 2 > (rr + 0.3) ** 2:
                            continue
                        seen.add(q)
                        if keep and not keep(*q):
                            continue
                        v = s(q[0], q[1], q[2], t) if callable(s) else s
                        if v:
                            self.put(*q, v)

    def crystal(self, base, tip, r, mats, cap=None):
        """根もとが太く先のとがる結晶。mats = 根もと → 先の石"""
        self.line(base, tip, r, lambda x, y, z, t: M + mats[min(len(mats) - 1, int(t * len(mats) + hsh(x, y, z, 5) * 0.8))], 0.85)
        if cap:
            self.put(int(round(tip[0])), int(round(tip[1])), int(round(tip[2])), cap)

    def arch(self, c, half, height, y0, along, s, depth=1, thick=1.0, power=2.0):
        """半円 (power 2) から尖った形 (1.4) までの弧の骨。c = (x, z) 真ん中、along = 弧の面 (x か z)"""
        cx, cz = c
        for u in range(-half - 2, half + 3):
            for v in range(0, height + 3):
                d = (abs(u) / half) ** power + (v / height) ** power
                e = (abs(u) / max(0.5, half - thick)) ** power + (v / max(0.5, height - thick)) ** power
                if d <= 1.02 and e > 1.0:
                    for k in range(depth):
                        q = (cx + u, y0 + v, cz + k) if along == "x" else (cx + k, y0 + v, cz + u)
                        val = s(*q) if callable(s) else s
                        if val:
                            self.put(*q, val)

    def column(self, x, z, y0, h, shaft, base=None, cap=None, r=1):
        """台と頭のある柱。r = 1 なら十字の太さ (3)、0 なら 1 マス、2 なら 5"""
        def ring(y, rr, s, corners):
            for dx in range(-rr, rr + 1):
                for dz in range(-rr, rr + 1):
                    if not corners and rr and abs(dx) == rr and abs(dz) == rr:
                        continue
                    v = s(x + dx, y, z + dz) if callable(s) else s
                    self.put(x + dx, y, z + dz, v)
        for y in range(y0, y0 + h):
            ring(y, r, shaft, False)
        if base:
            ring(y0, r, base, True)
        if cap:
            ring(y0 + h - 1, r, cap, True)
            if r:
                ring(y0 + h, r + 1, cap, True)

    def drop(self, x, z, y_top, length, s=None, link=CHAIN_Y):
        """天井から鎖で吊る。y_top から上へ天井まで鎖をつなぐ"""
        y = y_top
        while y < self.y1 and self.is_air(x, y + 1, z):
            y += 1
        for yy in range(y_top + 1, y + 1):
            self.put(x, yy, z, link)
        for k in range(length):
            self.put(x, y_top - k, z, link)
        if s:
            self.put(x, y_top - length, z, s)

    def ceil_y(self, x, z, y0=1):
        y = y0
        while y < self.y1 and self.is_air(x, y + 1, z):
            y += 1
        return y

    def wall_ring(self, cx, cz, n, f, turn=0.0):
        for k in range(n):
            f(k, turn + 2 * math.pi * k / n)

    # ---------------------------------------------------------------- 明るさ
    def glow(self, level, step=6, seed=9, high=None):
        """部屋じゅうの空きに、見えない灯りを step おきの格子で (床から天井まで同じ明るさ)。high = y 8 より上の明るさ"""
        xs, ys, zs = np.nonzero(self.air)
        for i in range(len(xs)):
            x, y, z = int(xs[i]) + self.x0, int(ys[i]) + self.y0, int(zs[i]) + self.z0
            if x % step or z % step or (y - 2) % step:
                continue
            lv = level if y < 8 or high is None else high
            if lv > 0 and self.is_air(x, y, z) and (x, y, z) not in self.blk:
                self.blk[(x, y, z)] = f"minecraft:light[level={lv},waterlogged=false]"

    def rubble(self, cx, cz, y, r, mats, seed, h=1.0):
        """くずれた石の山"""
        k = int(math.ceil(r))
        for dx in range(-k, k + 1):
            for dz in range(-k, k + 1):
                d = math.hypot(dx, dz) / r
                top = int(round((1 - d) * r * h * (0.7 + 0.6 * hsh(cx + dx, cz + dz, seed))))
                for yy in range(top):
                    if self.is_air(cx + dx, y + yy, cz + dz):
                        self.put(cx + dx, y + yy, cz + dz, M + mats[int(hsh(cx + dx, yy, cz + dz, seed + 1) * len(mats))])


def radius(X, Z, sides=0, turn=0.0):
    """円 (0) か正多角形 (辺の真ん中まで) の、真ん中からの隔たり"""
    if not sides:
        return np.hypot(X, Z)
    a = np.arctan2(Z, X) - turn
    s = 2 * np.pi / sides
    a = (a + s / 2) % s - s / 2
    return np.hypot(X, Z) * np.cos(a)


def blend(mats, v, x, y, z, seed=1, dither=0.25):
    """なめらかな値 v (0..1) で石を選ぶ。隣どうしがまとまり、境だけ少し混ざる"""
    k = v * len(mats) + (hsh(x, y, z, seed) - 0.5) * dither * 2
    return M + mats[max(0, min(len(mats) - 1, int(k)))]


def spread(band):
    """band (0.2〜0.8 に集まる) を 0..1 へ広げる"""
    return max(0.0, min(0.999, (band - 0.22) / 0.56))


def rock(walls, floors, ceils=None, layers=None, seed=1):
    """洞の岩: 壁は横の層に沿ってまとまる石、床は大きな斑、天井は暗い石。layers = (間隔, 石) の細い帯"""
    ceils = ceils or walls

    def wall(x, y, z, band, fossil):
        if layers and (y + int(band * 5)) % layers[0] == 0:
            return M + layers[1]
        return blend(walls, spread(band), x, y, z, seed)

    def floor(x, y, z, band, fossil):
        return blend(floors, spread(band), x, y, z, seed + 1)

    def ceil(x, y, z, band, fossil):
        return blend(ceils, spread(fossil), x, y, z, seed + 2)
    return {"wall": wall, "floor": floor, "ceil": ceil}


def masonry(courses, floor_fn, ceil_fn=None, plinth=None, worn=None, wear=0.05, seed=1):
    """積んだ石の壁: courses = [(段の数, 石)] を下から上へ繰り返す。plinth = 足もとの 2 段。worn = 欠けた石 (まとまって出る)"""
    total = sum(n for n, _ in courses)

    def wall(x, y, z, band, fossil):
        if plinth and -1 <= y <= 1:
            return M + plinth
        if worn and fossil > 1 - wear * 4 and hsh(x, y, z, seed) < 0.5:
            return M + worn
        k = y % total
        for n, s in courses:
            if k < n:
                return M + s
            k -= n
        return M + courses[-1][1]
    return {"wall": wall, "floor": floor_fn, "ceil": ceil_fn or (lambda x, y, z, b, f: wall(x, 2, z, b, f))}


def best_view(cv, to, spots):
    """to を撮るのに一番ひらけた立ち位置 (spots の中から)。すぐ前に物が無く、画面いっぱいに奥まで見える所"""
    best = (-1, None)
    for e in spots:
        if not all(cv.is_air(e[0] + dx, e[1] + dy, e[2] + dz) for dx in (-1, 0, 1) for dy in (0, 1, 2) for dz in (-1, 0, 1)):
            continue
        d = [to[i] - e[i] for i in range(3)]
        n = math.sqrt(sum(q * q for q in d))
        d = [q / n for q in d]
        r = (-d[2], 0, d[0])
        score = 0.0
        for a in (-0.8, -0.4, 0, 0.4, 0.8):
            for b in (-0.35, 0, 0.35):
                v = (d[0] + r[0] * a, d[1] + b, d[2] + r[2] * a)
                t = 0
                while t < 26 and cv.is_air(int(math.floor(e[0] + 0.5 + v[0] * t)), int(math.floor(e[1] + 1.6 + v[1] * t)), int(math.floor(e[2] + 0.5 + v[2] * t))):
                    t += 1
                score += min(t, 18) + (0 if t > 6 else -12)
        if score > best[0]:
            best = (score, e)
    return best[1] or spots[0]
