# -*- coding: utf-8 -*-
"""道と見どころのあいだの野に置く、小さな自然物 (scenes.py の終わりに流れる)。
土地ごとに違う物を、64 マスの升に多くて 1 つ。道・見どころ・水・急な斜面は避ける。人の作った物は置かない (行き先と間違えないように)"""
from __future__ import annotations

import math

import numpy as np

import world as W
from world import hash3, mix

M = "minecraft:"
STONE = mix((M + "stone", 3), (M + "andesite", 3), (M + "mossy_cobblestone", 1), seed=601)
MOSSY = mix((M + "mossy_cobblestone", 2), (M + "moss_block", 2), (M + "stone", 2), seed=602)
SAND = mix((M + "sandstone", 3), (M + "smooth_sandstone", 2), (M + "calcite", 1), seed=603)
COLD = mix((M + "tuff", 3), (M + "stone", 2), (M + "snow_block", 2), seed=604, grade=0.6)
DARK = mix((M + "basalt[axis=y]", 3), (M + "blackstone", 2), (M + "smooth_basalt", 2), seed=605)
BONE = mix((M + "bone_block[axis=y]", 4), (M + "calcite", 2), seed=606)


def fallen(p, k, kind, cap=None, L=9):
    """倒木: 根の側が太く、地面なりに寝る。折れ口と、上に苔か茸"""
    a = k * 6.28
    dx, dz = math.cos(a), math.sin(a)
    w = lambda *_: f"{M}{kind}_wood[axis=y]"  # noqa: E731
    pts = [(dx * t, p.gy(dx * t, dz * t) + 0.5, dz * t) for t in (-L * 0.5, 0, L * 0.5)]
    p.tube(pts, 1.25, 0.7, w)
    x, y, z = pts[0]
    for i in range(5):
        b = i * 1.26
        p.tube([(x, y, z), (x - dx * 1.2 - dz * 2 * math.cos(b), y + 0.6 + 2 * math.sin(b), z - dz * 1.2 + dx * 2 * math.cos(b))], 0.6, 0.3, w)
    p.tube([(dx * 1.5, pts[1][1], dz * 1.5), (dx * 3 - dz * 2, pts[1][1] + 2.2, dz * 3 + dx * 2)], 0.6, 0.3, w)
    for t in np.arange(-L * 0.4, L * 0.45, 0.9):
        q = hash3(int(t * 10), int(k * 99), 0, 611)
        if cap and q < 0.55:
            for y in range(4, -1, -1):
                s = p.get(dx * t, pts[1][1] + y, dz * t)
                if s and not p.empty(s):
                    p.put(dx * t, pts[1][1] + y + 1, dz * t, M + cap, False)
                    break


def rocks(p, k, mat, n=5, r=2.4):
    """大小の岩の群れ: 大きいもの 1 つに寄りそう小さい岩"""
    p.boulder(0, 0, r + k, mat, int(k * 900))
    for i in range(n):
        a = i * 1.35 + k * 6
        d = r * 1.3 + 2.2 * hash3(i, int(k * 99), 1, 612)
        p.boulder(d * math.cos(a), d * math.sin(a), 0.7 + r * 0.5 * hash3(i, int(k * 99), 2, 612), mat, i + int(k * 500))


def stump(p, k, kind):
    """大きな切り株のような、折れた古木"""
    g = p.gy(0, 0)
    w = lambda *_: f"{M}{kind}_wood[axis=y]"  # noqa: E731
    for a in range(-3, 4):
        for b in range(-3, 4):
            d = math.hypot(a, b)
            if d <= 2.9:
                h = 2 + 4.5 * hash3(a // 2, int(k * 99), b // 2, 613) if d > 1.7 else 0.5
                for y in range(-2, int(h)):
                    p.put(a, g + y, b, w())
    for i in range(6):
        t = i * 1.05 + k
        p.tube([(2 * math.cos(t), g + 0.4, 2 * math.sin(t)), (5.4 * math.cos(t + 0.3), p.gy(5.4 * math.cos(t + 0.3), 5.4 * math.sin(t + 0.3)) - 0.5, 5.4 * math.sin(t + 0.3))], 1.0, 0.4, w)


def rib(p, k):
    """土から出た古い骨のかけら"""
    a = k * 6.28
    for i in range(3):
        o = (i - 1) * 3.2
        x, z = o * math.cos(a), o * math.sin(a)
        g = p.gy(x, z)
        h = 4.5 + 3 * hash3(i, int(k * 99), 0, 614)
        p.tube([(x - 2.4 * math.sin(a), g - 1, z + 2.4 * math.cos(a)), (x - 1.6 * math.sin(a), g + h * 0.8, z + 1.6 * math.cos(a)), (x + 1.2 * math.sin(a), g + h, z - 1.2 * math.cos(a))], 0.95, 0.4, BONE)


def spring(p, k):
    """岩のあいだの小さな泉"""
    if max(p.span(0, 0, 3, 3)) - min(p.span(0, 0, 3, 3)) > 1:
        return rocks(p, k, MOSSY)
    g = min(p.span(0, 0, 3, 3))
    for a in range(-4, 5):
        for b in range(-4, 5):
            d = math.hypot(a, b * 1.2) + 0.7 * hash3(a, b, int(k * 99), 615)
            if d < 2.7:
                p.put(a, g - 1, b, M + "water[level=0]")
                p.put(a, g - 2, b, M + "clay")
                for y in range(4):
                    p.put(a, g + y, b, M + "air")
            elif d < 4.2 and hash3(a, 1, b, 616) < 0.6:
                p.put(a, p.gy(a, b) - 1, b, MOSSY(a, 0, b))
    p.boulder(-3.6, -1.6, 1.9, MOSSY, 617)
    p.boulder(3.4, -2.4, 1.4, MOSSY, 618)


def basalt(p, k):
    """柱のような岩の束: 高さの違う六角の段"""
    for i in range(9):
        a, d = i * 2.4 + k, 1.5 * math.sqrt(i) * 1.25
        x, z = round(d * math.cos(a)), round(d * math.sin(a))
        g = p.gy(x, z)
        h = int(8 - d * 1.1 + 4 * hash3(i, int(k * 99), 0, 619))
        for a2, b2 in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            for y in range(-2, max(1, h)):
                p.put(x + a2, g + y, z + b2, M + "basalt[axis=y]" if hash3(x, i, z, 620) < 0.7 else M + "polished_basalt[axis=y]")
            p.put(x + a2, g + max(1, h), z + b2, M + "smooth_basalt")


def crack(p, k):
    """熱の残る割れ目"""
    a = k * 6.28
    for t in range(-6, 7):
        x, z = t * math.cos(a) + 1.2 * math.sin(t * 1.3) * math.sin(a), t * math.sin(a) - 1.2 * math.sin(t * 1.3) * math.cos(a)
        g = p.gy(x, z)
        p.put(x, g - 1, z, M + "magma_block")
        for d in (-1, 1):
            p.ball(x - d * 1.4 * math.sin(a), g - 0.4, z + d * 1.4 * math.cos(a), 0.7 + 0.7 * hash3(t, d, int(k * 99), 621), DARK, 0.8)


def charred(p, k):
    """焼けて立ち枯れた木"""
    g = p.gy(0, 0)
    w = lambda *_: M + ("coal_block" if hash3(*[int(v) for v in _[:3]], 622) < 0.3 else "dark_oak_wood[axis=y]")  # noqa: E731
    h = 8 + 4 * k
    p.tube([(0, g - 2, 0), (0.6, g + h * 0.5, 0.3), (-0.4, g + h, 0)], 1.1, 0.5, w)
    for i in range(4):
        a, y = i * 1.7 + k * 6, h * (0.45 + 0.13 * i)
        p.tube([(0.4, g + y, 0), (2.4 * math.cos(a), g + y + 1.4, 2.4 * math.sin(a)), (3.6 * math.cos(a + 0.3), g + y + 3.4, 3.6 * math.sin(a + 0.3))], 0.6, 0.3, w)


def bent(p, k):
    """風で同じ向き (北西) に曲がった枯れ木"""
    g = p.gy(0, 0)
    w = lambda *_: M + "spruce_wood[axis=y]"  # noqa: E731
    p.tube([(0, g - 2, 0), (-0.5, g + 4, -0.5), (-3, g + 7, -3), (-6.5, g + 8.4, -6.5)], 1.1, 0.4, w)
    for i in range(3):
        t = 2 + i * 1.6
        p.tube([(-t, g + 6.2 + i * 0.7, -t), (-t - 2.6, g + 7.8 + i * 0.5, -t - 0.6 * i)], 0.6, 0.3, w)
        p.blob(-t - 3, g + 8.2 + i * 0.4, -t - 1.4, 1.8, 0.9, 1.8, lambda *_: M + "spruce_leaves[distance=1,persistent=true,waterlogged=false]", 0.4, 623 + i, over=False)


def fins(p, k):
    """雪をかぶった岩の刃"""
    for i in range(4):
        x, z = (i - 1.5) * 2.6, 1.5 * math.sin(i * 2 + k * 5)
        g = p.gy(x, z)
        h = 4 + 5 * hash3(i, int(k * 99), 0, 624)
        p.tube([(x, g - 2, z), (x - 1.2, g + h * 0.6, z - 1.2), (x - 3, g + h, z - 3)], 1.6, 0.4, COLD)


def drift(p, k):
    """流れついた白い木と貝"""
    fallen(p, k, "stripped_birch", None, 8)
    for i in range(3):
        a = i * 2.1 + k * 6
        x, z = 4.6 * math.cos(a), 4.6 * math.sin(a)
        g = p.gy(x, z)
        for q in range(-2, 3):
            for y in range(3):
                if q * q + y * y <= 5:
                    p.put(x + q, g + y - 1, z, M + ("smooth_quartz" if q % 2 else "white_terracotta"))


LAND = {
    "meadow": [lambda p, k: fallen(p, k, "oak", "moss_carpet"), lambda p, k: rocks(p, k, STONE), lambda p, k: stump(p, k, "oak"), spring, lambda p, k: rocks(p, k, MOSSY, 6, 1.8)],
    "outskirts": [lambda p, k: fallen(p, k, "oak", "moss_carpet"), lambda p, k: rocks(p, k, MOSSY), spring],
    "whale": [lambda p, k: fallen(p, k, "spruce", "moss_carpet", 12), rib, lambda p, k: rocks(p, k, MOSSY, 6, 2.8), lambda p, k: stump(p, k, "spruce"), spring],
    "tide": [drift, lambda p, k: rocks(p, k, SAND), lambda p, k: rocks(p, k, SAND, 7, 1.7), spring],
    "storm": [bent, fins, lambda p, k: rocks(p, k, COLD), bent],
    "ember": [basalt, crack, charred, lambda p, k: rocks(p, k, DARK), basalt],
}


def run(w, land, road, used):
    """used = [(x, z, r)] の見どころを避けて置く"""
    H = w.H
    n = 0
    tiles = [tuple(int(v) for v in k.split("_")) for k, ls in w.owner.items() if land in ls]
    for tx, tz in sorted(tiles):
        for i in range(4):
            for j in range(4):
                cx, cz = tx * 256 + i * 64, tz * 256 + j * 64
                if hash3(cx, 7, cz, 631) > 0.8:
                    continue
                for t in range(10):  # 升の中で、置ける所を 10 回まで探す
                    x, z = cx + 6 + int(52 * hash3(cx, 10 + t, cz, 631)), cz + 6 + int(52 * hash3(cx, 30 + t, cz, 631))
                    if place(w, land, road, used, x, z, hash3(cx, 3, cz, 631), hash3(cx, 4, cz, 631)):
                        n += 1
                        break
    return n


def place(w, land, road, used, x, z, which, k):
    H = w.H
    a, b = z - W.ORG, x - W.ORG
    if not (20 < a < H.shape[0] - 20 and 20 < b < H.shape[1] - 20):
        return False
    h = H[a - 4:a + 5, b - 4:b + 5]
    if h.min() < 65 or h.max() - h.min() > 6 or road[a - 8:a + 9, b - 8:b + 9].any():
        return False
    if any(abs(x - u) < r and abs(z - v) < r for u, v, r in used):
        return False
    s = W.Site(w, (x, int(H[a, b]) + 1, z), 0, 15)
    if not s.b.have.all():
        return False
    y = int(H[a, b]) - W.Y0
    if any(not s.empty(w.names[v]) and not s.b.a[y + 6, 15 + dz, 15 + dx] == w.air
           for dz in range(-3, 4) for dx in range(-3, 4) for v in (s.b.a[y + 6, 15 + dz, 15 + dx],)):
        return False  # 木や建物の下
    pal = LAND[land]
    pal[int(which * len(pal))](s, k)
    s.commit()
    return True
