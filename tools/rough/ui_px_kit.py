# -*- coding: utf-8 -*-
# UI ラフの画素の道具 (12/01)。GUI の画素で額・金具・釦を陰影まで描く。ui_rough_1201c.py が使う。
import random

from PIL import Image

OUTLINE = (24, 16, 10)


def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def dark(c, t):
    return mix(c, (0, 0, 0), t)


def light(c, t):
    return mix(c, (255, 255, 255), t)


class P:
    def __init__(self, w, h):
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()
        self.w, self.h = w, h

    def get(self, x, y):
        return self.px[x, y] if 0 <= x < self.w and 0 <= y < self.h else (0, 0, 0, 0)

    def dot(self, x, y, c):
        x, y = int(x), int(y)
        if not (0 <= x < self.w and 0 <= y < self.h):
            return
        if len(c) == 4 and c[3] < 255:
            b = self.px[x, y]
            a = c[3] / 255
            self.px[x, y] = tuple(int(b[i] * (1 - a) + c[i] * a) for i in range(3)) + (max(b[3], c[3]),)
        else:
            self.px[x, y] = tuple(c[:3]) + (255,)

    def rect(self, x, y, w, h, c):
        for j in range(int(y), int(y + h)):
            for i in range(int(x), int(x + w)):
                self.dot(i, j, c)

    def hl(self, x, y, w, c):
        self.rect(x, y, w, 1, c)

    def vl(self, x, y, h, c):
        self.rect(x, y, 1, h, c)

    def sprite(self, rows, x, y, pal, flip=False, flipv=False):
        rr = rows[::-1] if flipv else rows
        for j, r in enumerate(rr):
            n = len(r)
            for i in range(n):
                ch = r[n - 1 - i] if flip else r[i]
                if ch in pal and pal[ch] is not None:
                    self.dot(x + i, y + j, pal[ch])

    def onto(self, cv, S, ox=0, oy=0):
        big = self.im.resize((self.w * S, self.h * S), Image.NEAREST)
        cv.im.alpha_composite(big, (ox * S, oy * S))


def rounded(p, x, y, w, h, r, c):
    cut = {0: [], 1: [1], 2: [2, 1], 3: [3, 1, 1], 4: [4, 2, 1, 1], 5: [5, 3, 2, 1, 1]}[r]
    for j in range(h):
        k = cut[j] if j < r else (cut[h - 1 - j] if h - 1 - j < r else 0)
        p.hl(x + k, y + j, w - 2 * k, c)


def slab(p, x, y, w, h, ramp, r=1, outline=OUTLINE):
    # 一枚の板: 外の線・上と左に光・面は上から下へ 2 段・下と右に影。ramp = 明, 面, 面の下, 影
    rounded(p, x, y, w, h, r + 1 if r else 0, outline)
    rounded(p, x + 1, y + 1, w - 2, h - 2, r, ramp[1])
    if h > 6:
        p.rect(x + 2, y + 1 + (h - 2) // 2, w - 4, (h - 2) - (h - 2) // 2 - 1, ramp[2])
    p.hl(x + 1 + r, y + 1, w - 2 - 2 * r, ramp[0])
    p.vl(x + 1, y + 1 + r, h - 2 - 2 * r, ramp[0])
    p.hl(x + 1 + r, y + h - 2, w - 2 - 2 * r, ramp[3])
    p.vl(x + w - 2, y + 1 + r, h - 2 - 2 * r, ramp[3])


def rivet(p, x, y, ramp, outline=OUTLINE):
    p.sprite([".o.", "ohm", ".m."], x, y, {"o": outline, "h": ramp[0], "m": ramp[2]})
    p.dot(x + 1, y + 2, outline)


def bolt(p, x, y, ramp, outline=OUTLINE):
    # 4x4 の丸い鋲
    p.sprite([".oo.", "ohbo", "obmo", ".oo."], x, y, {"o": outline, "h": ramp[0], "b": ramp[1], "m": ramp[3]})


def grain_h(p, x, y, w, h, ramp, seed, knots=True):
    # 横の木目: 面の上に長短の線 (暗い 2 段)、ところどころ節
    rnd = random.Random(seed)
    for j in range(h):
        i = 0
        while i < w:
            L = rnd.randrange(5, 26)
            if rnd.random() < 0.55:
                p.hl(x + i, y + j, min(L, w - i), ramp[2] if rnd.random() < 0.7 else ramp[3])
            i += L + rnd.randrange(1, 6)
    if knots:
        for _ in range(max(1, w // 60)):
            kx, ky = x + rnd.randrange(3, max(4, w - 4)), y + rnd.randrange(1, max(2, h - 1))
            p.sprite([".m.", "mdm", ".m."], kx, ky - 1, {"m": ramp[2], "d": ramp[3]})


def grain_v(p, x, y, w, h, ramp, seed):
    rnd = random.Random(seed)
    for i in range(w):
        j = 0
        while j < h:
            L = rnd.randrange(5, 24)
            if rnd.random() < 0.5:
                p.vl(x + i, y + j, min(L, h - j), ramp[2] if rnd.random() < 0.7 else ramp[3])
            j += L + rnd.randrange(1, 6)


def vignette(p, x, y, w, h, base, edge, depth=10):
    p.rect(x, y, w, h, base)
    for k in range(depth):
        c = mix(edge, base, k / depth)
        p.hl(x + k, y + k, w - 2 * k, c)
        p.hl(x + k, y + h - 1 - k, w - 2 * k, c)
        p.vl(x + k, y + k, h - 2 * k, c)
        p.vl(x + w - 1 - k, y + k, h - 2 * k, c)


def dither_fill(p, x, y, w, h, a, b, t):
    # a と b を t (0..1) の割合で 4x4 の網に混ぜる
    bay = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
    for j in range(h):
        for i in range(w):
            p.dot(x + i, y + j, b if (bay[j & 3][i & 3] + 0.5) / 16 < t else a)


def well(p, x, y, w, h, base, tl, br):
    # 沈んだ升: 上と左が暗く、下と右が明るい。内側の上 1 段も暗く
    p.rect(x, y, w, h, base)
    p.hl(x, y, w, tl)
    p.vl(x, y, h, tl)
    p.hl(x + 1, y + 1, w - 2, mix(tl, base, 0.5))
    p.hl(x, y + h - 1, w, br)
    p.vl(x + w - 1, y, h, br)


def button(p, x, y, w, h, ramp, kind="main", pressed=False, outline=OUTLINE):
    # 厚い釦: 外の線 (角 2)・面は上半分が明るい艶・内の縁・下 3 画素の厚み。押すと 2 画素沈み厚みが 1 に
    hi, mid, lo, lip = ramp
    off = kind == "off"
    lipn = 0 if off else (1 if pressed else 3)
    dy = (3 - lipn) if not off else 2
    top = y + dy
    bh = h - 3
    rounded(p, x, top, w, bh + lipn, 2, outline)
    if lipn:
        rounded(p, x + 1, top + bh - 2, w - 2, lipn + 1, 1, lip)
    rounded(p, x + 1, top + 1, w - 2, bh - 2, 1, mid)
    p.rect(x + 2, top + 2, w - 4, (bh - 4) // 2, light(mid, 0.12) if not off else mid)
    p.hl(x + 2, top + 1, w - 4, hi)
    p.hl(x + 2, top + bh - 3, w - 4, lo)
    if not off:
        p.hl(x + 3, top + 2, 4, (255, 255, 255, 170))
        p.dot(x + 3, top + 3, (255, 255, 255, 110))
        p.dot(x + w - 4, top + bh - 4, mix(lo, mid, 0.5))
    return top
