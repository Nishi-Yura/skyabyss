# -*- coding: utf-8 -*-
"""組み上がった区画 (polish.py の出力) を、世界の座標で読み書きする。scenes.py の土台。

    w = World(<区画のフォルダ>, H)      # H = plan.npz の高さ [z - ORG, x - ORG]
    b = w.box(x0, z0, x1, z1)            # 窓: b.a[y - y0, z - z0, x - x0] はブロックの番号 (w.names)
    w.put(b); w.save()

Site は見どころ 1 か所の局所の座標 (前 = +z、部品の JSON と同じ向き)。put は部品のセルを上書きしない
"""
from __future__ import annotations

import bisect
import gzip
import json
import math
from functools import lru_cache
from pathlib import Path

import numpy as np
from scipy import ndimage as nd

import alib

ORG = -2000
T = 256
Y0, Y1 = -64, 336
LANDS = ["meadow", "outskirts", "whale", "tide", "storm", "ember"]
TREE = ("_log", "leaves", "_wood", "vine", "_stem", "wart_block", "mushroom_block", "moss_carpet", "bee_nest", "hanging_roots", "mangrove_roots", "shroomlight", "cocoa")
SOFT = ("short_grass", "tall_grass", "fern", "bush", "dandelion", "poppy", "azure_bluet", "daisy", "cornflower", "allium", "orchid", "lily", "tulip", "petals", "moss_carpet",
        "peony", "lilac", "rose", "sunflower", "mushroom", "sapling", "roots", "sprouts", "fungus", "snow", "sugar_cane", "cactus", "pickle", "azalea", "carpet", "dripleaf")


def hash3(x, y, z, seed=0):
    n = (int(x) * 374761393 + int(y) * 668265263 + int(z) * 2147483647 + int(seed) * 1274126177) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFFFF) / 0x1000000


class Tile:
    def __init__(self, path):
        head, cols = alib.decode_tile(gzip.decompress(path.read_bytes()))
        self.path, self.head, self.cols, self.dirty = path, head, cols, False


class Box:
    def __init__(self, x0, z0, a, have):
        self.x0, self.z0, self.a, self.have = x0, z0, a, have
        self.old = a.copy()


class World:
    def __init__(self, folder, H, lands=None):
        self.dir, self.H = Path(folder), H
        self.tiles, self.names, self.index = {}, [], {}
        self.air = self.id("minecraft:air")
        self.owner = {}
        for land in lands or LANDS:
            for p in (self.dir / land).glob("*.bin"):
                self.owner.setdefault(p.stem, []).append(land)

    def id(self, s):
        if s not in self.index:
            self.index[s] = len(self.names)
            self.names.append(s)
        return self.index[s]

    def mask(self, fn):
        return np.array([bool(fn(s)) for s in self.names])

    def tile(self, land, key):
        if (land, key) not in self.tiles:
            self.tiles[land, key] = Tile(self.dir / land / f"{key}.bin")
        return self.tiles[land, key]

    def each(self, x0, z0, x1, z1):
        """窓にかかる (区画, 区画の角 x, z)。二つの土地にまたがる区画は両方"""
        for tx in range(x0 // T, (x1 - 1) // T + 1):
            for tz in range(z0 // T, (z1 - 1) // T + 1):
                for land in self.owner.get(f"{tx}_{tz}", []):
                    yield self.tile(land, f"{tx}_{tz}"), tx * T, tz * T

    def box(self, x0, z0, x1, z1):
        a = np.full((Y1 - Y0, z1 - z0, x1 - x0), self.air, np.int32)
        have = np.zeros((z1 - z0, x1 - x0), bool)
        for t, X, Z in self.each(x0, z0, x1, z1):
            ids = np.array([self.id(s) for s in t.head["palette"]] or [0])
            for z in range(max(z0, Z), min(z1, Z + T)):
                for x in range(max(x0, X), min(x1, X + T)):
                    r = t.cols[(z - Z) * T + x - X]
                    if r is None:
                        continue
                    y = t.head["y0"] - Y0
                    a[:y, z - z0, x - x0] = self.id("minecraft:stone")
                    for n, p in r:
                        a[y:y + n, z - z0, x - x0] = ids[p]
                        y += n
                    have[z - z0, x - x0] = True
        return Box(x0, z0, a, have)

    def put(self, b):
        ch = (b.a != b.old).any(0)
        if not ch.any():
            return 0
        x1, z1 = b.x0 + ch.shape[1], b.z0 + ch.shape[0]
        for t, X, Z in self.each(b.x0, b.z0, x1, z1):
            idx = {s: i for i, s in enumerate(t.head["palette"])}
            for z in range(max(b.z0, Z), min(z1, Z + T)):
                for x in range(max(b.x0, X), min(x1, X + T)):
                    k = (z - Z) * T + x - X
                    if not ch[z - b.z0, x - b.x0] or t.cols[k] is None:
                        continue
                    c = b.a[t.head["y0"] - Y0:, z - b.z0, x - b.x0]
                    top = np.nonzero(c != self.air)[0]
                    c = c[:top[-1] + 1] if len(top) else c[:0]
                    cut = np.concatenate(([0], np.nonzero(c[1:] != c[:-1])[0] + 1, [len(c)])) if len(c) else [0]
                    out = []
                    for i, j in zip(cut[:-1], cut[1:]):
                        s = self.names[c[i]]
                        if s not in idx:
                            idx[s] = len(t.head["palette"])
                            t.head["palette"].append(s)
                        out.append((int(j - i), idx[s]))
                    t.cols[k] = out
                    t.dirty = True
        b.old = b.a.copy()
        return int(ch.sum())

    def save(self):
        n = 0
        for t in self.tiles.values():
            if not t.dirty:
                continue
            used = sorted({p for r in t.cols if r for _, p in r})
            re = {p: i for i, p in enumerate(used)}
            t.head["palette"] = [t.head["palette"][p] for p in used]
            t.cols = [None if r is None else [(k, re[p]) for k, p in r] for r in t.cols]
            total = sum(1 + 2 * len(r) for r in t.cols if r is not None)
            t.path.write_bytes(gzip.compress(alib.encode_tile(json.dumps(t.head, ensure_ascii=False).encode("utf-8"), t.cols, total), 9, mtime=0))
            t.dirty = False
            n += 1
        return n


TURN = {"north": "east", "east": "south", "south": "west", "west": "north"}


def rotate(state, rot):
    """ブロックの向きを時計回りに 90° × rot"""
    if "[" not in state or not rot & 3:
        return state
    name, rest = state[:-1].split("[")
    kv = dict(p.split("=") for p in rest.split(","))
    for _ in range(rot & 3):
        if kv.get("facing") in TURN:
            kv["facing"] = TURN[kv["facing"]]
        if kv.get("axis") in ("x", "z"):
            kv["axis"] = "z" if kv["axis"] == "x" else "x"
        if "north" in kv:
            kv.update({TURN[d]: v for d, v in [(d, kv[d]) for d in TURN]})
        if "rotation" in kv:
            kv["rotation"] = str((int(kv["rotation"]) + 4) % 16)
    return name + "[" + ",".join(f"{k}={v}" for k, v in kv.items()) + "]"


@lru_cache(maxsize=400000)
def _node(i, j, k, seed):
    return hash3(i, j, k, seed)


def vnoise(x, y, z, scale, seed=0):
    """なめらかなむら (0..1)"""
    x, y, z = x / scale, y / scale, z / scale
    i, j, k = math.floor(x), math.floor(y), math.floor(z)
    u, v, w = (t * t * (3 - 2 * t) for t in (x - i, y - j, z - k))
    n = [_node(i + a, j + b, k + c, seed) for a in (0, 1) for b in (0, 1) for c in (0, 1)]
    e = [n[q] + (n[q + 4] - n[q]) * u for q in range(4)]
    f = [e[q] + (e[q + 2] - e[q]) * v for q in range(2)]
    return f[0] + (f[1] - f[0]) * w


def mix(*weighted, seed=0, grade=0.0, scale=3.4):
    """石の混ぜ: (ブロック, 重み) を順に。同じ石がまとまって出て、隣の石へ少しずつ移る。
    grade = 高さの効き (0..1)、t は 0 (下・根) 〜 1 (上・先)"""
    names = [w[0] for w in weighted]
    c = np.cumsum([w[1] for w in weighted], dtype=float)
    c = (c / c[-1]).tolist()

    def f(x, y, z, t=0.5):
        a = (vnoise(x, y * 0.8, z, scale, seed) - 0.5) * 1.75 + 0.5 + (hash3(x, y, z, seed + 5) - 0.5) * 0.2
        v = min(0.999, max(0.0, a * (1 - grade) + min(0.999, max(0, t)) * grade))
        return names[bisect.bisect_left(c, v)]
    return f


class Site:
    """見どころ 1 か所。x・z は部品の座標 (前 = +z)、y は立つ高さが 0"""

    def __init__(self, w, pos, rot, r, cells=()):
        self.w, (self.X, self.Y, self.Z), self.rot, self.r = w, pos, rot & 3, r
        self.b = w.box(self.X - r, self.Z - r, self.X + r + 1, self.Z + r + 1)
        self.locked = {self.turn(x, z) + (y,) for x, y, z in cells}
        self.done = {}

    def turn(self, x, z):
        for _ in range(self.rot):
            x, z = -z, x
        return int(x), int(z)

    def gy(self, x, z):
        """その列の、地面のすぐ上の高さ (0 = 見どころの床と同じ)"""
        a, c = self.turn(round(x), round(z))
        return int(self.w.H[self.Z + c - ORG, self.X + a - ORG]) + 1 - self.Y

    def _at(self, x, y, z):
        a, c = self.turn(round(x), round(z))
        i, k, j = int(round(y)) + self.Y - Y0, c + self.r, a + self.r
        if not (0 <= k < self.b.a.shape[1] and 0 <= j < self.b.a.shape[2] and 0 <= i < self.b.a.shape[0]) or not self.b.have[k, j]:
            return None
        return i, k, j, (a, c, int(round(y)))

    def get(self, x, y, z):
        q = self._at(x, y, z)
        return None if q is None else self.w.names[self.b.a[q[:3]]]

    def put(self, x, y, z, s, over=True):
        q = self._at(x, y, z)
        if q is None or q[3] in self.locked:
            return False
        if not over and not self.empty(self.w.names[self.b.a[q[:3]]]):
            return False
        self.b.a[q[:3]] = self.w.id(rotate(s, self.rot))
        self.done[q[:3]] = s
        return True

    @staticmethod
    def empty(s):
        n = s.split("[")[0].replace("minecraft:", "")
        return n == "air" or (any(k in n for k in SOFT) and "block" not in n)

    # ------------------------------------------------ 形
    def tube(self, pts, r0, r1, mat, flat=1.0, over=True):
        """点を通るなめらかな管。太さ r0 → r1。flat = 縦のつぶれ"""
        P = np.array(pts, float)
        P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
        n = len(P) - 3
        for i in range(n):
            p0, p1, p2, p3 = P[i:i + 4]
            k = max(2, int(np.linalg.norm(p2 - p1) * 1.6))
            for j in range(k + 1):
                t = j / k
                c = 0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3)
                u = (i + t) / n
                self.ball(*c, r0 + (r1 - r0) * u, mat, flat, over, u)

    def ball(self, cx, cy, cz, r, mat, flat=1.0, over=True, u=None):
        R = int(math.ceil(r)) + 1
        for y in range(int(cy) - R, int(cy) + R + 1):
            for z in range(int(cz) - R, int(cz) + R + 1):
                for x in range(int(cx) - R, int(cx) + R + 1):
                    if (x - cx) ** 2 + ((y - cy) / flat) ** 2 + (z - cz) ** 2 <= max(r, 0.6) ** 2 + 0.05:
                        self.put(x, y, z, mat(x, y, z, u if u is not None else (y - cy + r) / (2 * r + 0.01)), over)

    def blob(self, cx, cy, cz, rx, ry, rz, mat, rough=0.25, seed=1, hollow=None, over=True):
        """でこぼこの楕円体。hollow(x, y, z) が真の所は置かない (くり抜き)"""
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for z in range(int(cz - rz - 1), int(cz + rz + 2)):
                for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                    d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 + ((z - cz) / rz) ** 2
                    n = hash3(x // 2, y // 2, z // 2, seed) * 0.6 + hash3(x, y, z, seed + 1) * 0.4
                    if d <= 1 + rough * (n - 0.6) and not (hollow and hollow(x, y, z)):
                        self.put(x, y, z, mat(x, y, z, (y - cy + ry) / (2 * ry)), over)

    def foot(self, x, z, y, mat, deep=8):
        """y の下を、地面に届くまで柱で埋める (浮かせない)"""
        for k in range(1, deep + 1):
            s = self.get(x, y - k, z)
            if s is None or not self.empty(s):
                break
            self.put(x, y - k, z, mat(x, y - k, z, 0))

    def boulder(self, x, z, r, mat, seed=1):
        g = self.gy(x, z)
        self.blob(x, g + r * 0.25, z, r, r * 0.85, r * 0.95, mat, 0.45, seed)

    def road(self, x, z, r=0):
        """まわり r に道があるか"""
        x, z = round(x), round(z)
        return any("dirt_path" in (self.get(x + a, self.gy(x + a, z + b) - 1, z + b) or "") for a in range(-r, r + 1) for b in range(-r, r + 1))

    def span(self, x, z, w, d):
        """x±w, z±d の地面の (いちばん低い, いちばん高い)"""
        g = [self.gy(x + a, z + b) for a in range(-w, w + 1) for b in range(-d, d + 1)]
        return min(g), max(g)

    def paint(self, x, z, s):
        """地面のいちばん上だけを替える"""
        self.put(x, self.gy(x, z) - 1, z, s)

    def clear_trees(self, hit):
        """hit(x, z) (局所の座標) の列にかかる木を、一本まるごと取る (枝葉が宙に残らない)"""
        names = self.w.names
        logs = np.array([any(k in s for k in ("_log", "_wood", "_stem")) for s in names])
        leaf = np.array([any(k in s for k in TREE) for s in names])
        a, r = self.b.a, self.r
        L = logs[a]
        hz = np.zeros(a.shape[1:], bool)
        g = np.zeros(a.shape[1:], int)
        for x in range(-r, r + 1):
            for z in range(-r, r + 1):
                i, k = self.turn(x, z)
                hz[k + r, i + r] = hit(x, z)
                g[k + r, i + r] = self.w.H[self.Z + k - ORG, self.X + i - ORG]
        above = (np.arange(a.shape[0])[:, None, None] + Y0) > g[None]
        L &= above
        lab, n = nd.label(L, np.ones((3, 3, 3)))
        bad = np.zeros(n + 1, bool)
        bad[np.unique(lab[:, hz])] = True
        bad[0] = False
        gone, stay = bad[lab], L & ~bad[lab]
        near = nd.binary_dilation(gone, np.ones((3, 3, 3)), iterations=5)
        keep = nd.binary_dilation(stay, np.ones((3, 3, 3)), iterations=4)
        kill = gone | (leaf[a] & above & (near & ~keep | hz[None]))
        a[kill] = self.w.air
        # 幹をなくした枝葉のかたまり (窓の縁にかかる物は隣の木かもしれないので残す)
        F = leaf[a] & above
        lab, n = nd.label(F, np.ones((3, 3, 3)))
        ok = np.zeros(n + 1, bool)
        ok[np.unique(lab[logs[a] & above])] = True
        for e in (lab[:, 0], lab[:, -1], lab[:, :, 0], lab[:, :, -1]):
            ok[np.unique(e)] = True
        ok[0] = True
        touched = np.zeros(n + 1, bool)
        touched[np.unique(lab[nd.binary_dilation(kill, np.ones((3, 3, 3)), iterations=3)])] = True
        a[(~ok & touched)[lab]] = self.w.air

    def connect(self):
        """置いた柵・壁・格子の、隣とのつながり"""
        a, names = self.b.a, self.w.names
        dirs = (("north", -1, 0), ("south", 1, 0), ("east", 0, 1), ("west", 0, -1))
        for (i, k, j) in list(self.done):
            s = names[a[i, k, j]]
            n = s.split("[")[0]
            if not (n.endswith("_fence") or n.endswith("_wall") or n.endswith("_bars") or n.endswith("_pane")):
                continue
            kv = {}
            for d, dz, dx in dirs:
                kk, jj = k + dz, j + dx
                if not (0 <= kk < a.shape[1] and 0 <= jj < a.shape[2]):
                    kv[d] = False
                    continue
                o = names[a[i, kk, jj]]
                on = o.split("[")[0]
                same = on.rsplit("_", 1)[-1] == n.rsplit("_", 1)[-1]
                solid = not self.empty(o) and not any(w in on for w in ("lantern", "slab", "stairs", "torch", "chain", "carpet", "water", "lava", "leaves", "fence", "wall", "bars", "pane", "banner", "door",
                                                                       "rail", "campfire", "candle", "button", "sign", "bell", "rod", "tablet", "skull", "pot"))
                kv[d] = same or solid
            if n.endswith("_wall"):
                up = not (kv["north"] and kv["south"] and not kv["east"] and not kv["west"] or kv["east"] and kv["west"] and not kv["north"] and not kv["south"])
                up = up or not self.empty(names[a[i + 1, k, j]])
                t = ",".join(f"{d}={'low' if v else 'none'}" for d, v in kv.items()) + f",up={'true' if up else 'false'},waterlogged=false"
            else:
                t = ",".join(f"{d}={'true' if v else 'false'}" for d, v in kv.items()) + ",waterlogged=false"
            a[i, k, j] = self.w.id(f"{n}[{t}]")

    def tidy(self):
        """置いた固い物のすぐ上に残った草花・すぐ下が空いた草花を取る"""
        a, names = self.b.a, self.w.names
        soft = np.array([self.empty(s) and s != "minecraft:air" for s in names])
        ground = np.array([any(k in s for k in ("grass_block", "dirt", "podzol", "moss_block", "mud", "sand", "terracotta", "snow_block", "nylium", "farmland", "gravel")) for s in names])
        for (i, k, j) in list(self.done):
            for d in (1, 2):
                if i + d < a.shape[0] and soft[a[i + d, k, j]] and (i + d, k, j) not in self.done and not ground[a[i + d - 1, k, j]] and not soft[a[i + d - 1, k, j]]:
                    a[i + d, k, j] = self.w.air

    def untrap(self):
        """組んだ物のすき間に落ちると出られない所 (1 段ずつしか登れない) を、まわりの石で浅くする"""
        a, names = self.b.a, self.w.names
        ch = (a != self.b.old).any(0)
        if not ch.any():
            return 0
        lo, hi = max(0, self.Y - Y0 - 24), min(a.shape[0] - 3, self.Y - Y0 + 60)
        sub = a[lo:hi + 3]
        soft = np.array([self.empty(s) or "water" in s for s in names])[sub]
        solid = ~soft
        ok = solid[:-2] & soft[1:-1] & soft[2:]  # 立てる床
        n = ok.shape[0]
        F = np.where(ok.any(0), n - 1 - np.argmax(ok[::-1], 0), 0)
        filled = 0
        for _ in range(6):
            R = np.zeros(F.shape, bool)
            R[0], R[-1], R[:, 0], R[:, -1] = True, True, True, True
            R |= ~nd.binary_dilation(ch, iterations=3)
            while True:
                Q = R.copy()
                for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    G, P = np.roll(F, (dz, dx), (0, 1)), np.roll(R, (dz, dx), (0, 1))
                    Q |= P & (G <= F + 1)
                if (Q == R).all():
                    break
                R = Q
            lab, k = nd.label(~R)
            if not k:
                break
            area = np.bincount(lab.ravel())
            todo = [(z, x) for z, x in zip(*np.nonzero(~R)) if area[lab[z, x]] <= 14 and 0 < z < F.shape[0] - 1 and 0 < x < F.shape[1] - 1]
            if not todo:
                break
            for z, x in todo:
                near = min(F[z + 1, x], F[z - 1, x], F[z, x + 1], F[z, x - 1])
                q = (int(F[z, x]) + 1 + lo, z, x)
                if near > F[z, x] + 1 or area[lab[z, x]] > 1:
                    if (x - self.r, z - self.r, q[0] + Y0 - self.Y) in self.locked:
                        continue
                    a[q] = a[q[0] - 1, z, x]
                    F[z, x] += 1
                    filled += 1
        return filled

    def commit(self):
        self.tidy()
        self.untrap()
        self.connect()
        return self.w.put(self.b)

    def dump(self, r=None, lo=-14, hi=70):
        """tools/structure/render.iso で描ける形 (前が手前・南に見えるよう局所の向きへ戻す)"""
        import sbd
        r = r or self.r
        c = self.r
        a = self.b.a[self.Y + lo - Y0:self.Y + hi - Y0, c - r:c + r + 1, c - r:c + r + 1]
        a = np.rot90(a, self.rot, axes=(1, 2))
        pal = [{"name": s.split("[")[0], "air": s.endswith(":air"), "collide": not self.empty(s), "fluid": "water" if "water[" in s or s == "minecraft:water" else "lava" if ":lava" in s else None,
                "source": True, "color": "#808080"} for s in self.w.names]
        return sbd.Dump({"origin": [0, 0, 0]}, a.astype(np.uint16), pal)
