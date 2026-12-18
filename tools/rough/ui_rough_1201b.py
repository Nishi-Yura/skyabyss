# -*- coding: utf-8 -*-
# UI 作り直し 2 周目のやり直し (12/01 夕)。売り物のサーバー GUI (CoreTools・Class Selection) の水準を狙い、
# 額を画素一つずつ陰影まで描き込む。3 案: G 骨と鐘の祭具 / H 鐘楼の木組み / I 淵の石碑。
# 額は GUI の画素 (400x225) で描いて 4 倍にし、字はマイクラの字で上から書く。
# python -I tools/rough/ui_rough_1201b.py --font <フォルダ> --face <店主の顔>
import argparse
import os
import random
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ui_rough_1130 as R  # noqa: E402

S = R.S
GW, GH = R.GW, R.GH
OUT = os.path.join(R.ROOT, "docs/review/ui_rough_1201")
R.OUT = OUT
F = None
FACE = None
SHOP = R.SHOP
SEL = R.SEL


def hx(s):
    s = s.lstrip("#")
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


# ---------------------------------------------------------------- 画素の板 (GUI の解像度)
class P:
    def __init__(self, w=GW, h=GH):
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()
        self.w, self.h = w, h

    def dot(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            if len(c) == 4 and c[3] < 255:
                b = self.px[x, y]
                a = c[3] / 255
                self.px[x, y] = tuple(int(b[i] * (1 - a) + c[i] * a) for i in range(3)) + (max(b[3], c[3]),)
            else:
                self.px[x, y] = tuple(c[:3]) + (255,)

    def rect(self, x, y, w, h, c):
        for j in range(y, y + h):
            for i in range(x, x + w):
                self.dot(i, j, c)

    def hl(self, x, y, w, c):
        self.rect(x, y, w, 1, c)

    def vl(self, x, y, h, c):
        self.rect(x, y, 1, h, c)

    def sprite(self, rows, x, y, pal, flip=False):
        for j, r in enumerate(rows):
            n = len(r)
            for i in range(n):
                ch = r[n - 1 - i] if flip else r[i]
                if ch in pal:
                    self.dot(x + i, y + j, pal[ch])

    def noise(self, x, y, w, h, cols, seed, density=0.18):
        rnd = random.Random(seed)
        for j in range(y, y + h):
            for i in range(x, x + w):
                if rnd.random() < density:
                    self.dot(i, j, rnd.choice(cols))

    def onto(self, cv):
        big = self.im.resize((self.w * S, self.h * S), Image.NEAREST)
        cv.im.alpha_composite(big)


def round_mask(p, x, y, w, h, r, c):
    # 角を r 画素で丸く落とした塗り (画素の階段)
    cut = {1: [1], 2: [2, 1], 3: [3, 1, 1], 4: [4, 2, 1, 1]}[r]
    for j in range(h):
        k = cut[j] if j < r else (cut[h - 1 - j] if h - 1 - j < r else 0)
        p.hl(x + k, y + j, w - 2 * k, c)


def framed(p, x, y, w, h, ramp, thick, r=2, outline=(26, 18, 12), seed=1, grain=None):
    # 額: 外の線 → 明るい縁 → 太い本体 (上ほど明るい) → 内の暗い線。ramp = 明→暗 4 段以上
    round_mask(p, x, y, w, h, r, outline)
    round_mask(p, x + 1, y + 1, w - 2, h - 2, max(1, r - 1), ramp[0])
    round_mask(p, x + 2, y + 2, w - 4, h - 4, max(1, r - 1), ramp[1])
    for j in range(thick):
        c = ramp[1] if j < thick // 2 else ramp[2]
        p.rect(x + 2 + j, y + 2 + j, w - 4 - 2 * j, 1, ramp[1] if j == 0 else c)
    # 下と右は暗く
    for j in range(thick):
        p.hl(x + 2 + j, y + h - 3 - j, w - 4 - 2 * j, ramp[3] if j < 2 else ramp[2])
        p.vl(x + w - 3 - j, y + 2 + j, h - 4 - 2 * j, ramp[3] if j < 2 else ramp[2])
    if grain:
        p.noise(x + 2, y + 2, w - 4, thick, grain, seed, 0.22)
        p.noise(x + 2, y + h - 2 - thick, w - 4, thick, grain, seed + 1, 0.22)
        p.noise(x + 2, y + 2, thick, h - 4, grain, seed + 2, 0.22)
        p.noise(x + w - 2 - thick, y + 2, thick, h - 4, grain, seed + 3, 0.22)
    # 内側の穴の縁 (暗い線と、その内の 1 画素の影)
    ix, iy, iw, ih = x + 2 + thick, y + 2 + thick, w - 4 - 2 * thick, h - 4 - 2 * thick
    p.rect(ix - 1, iy - 1, iw + 2, 1, outline)
    p.rect(ix - 1, iy + ih, iw + 2, 1, ramp[0])
    p.rect(ix - 1, iy - 1, 1, ih + 2, outline)
    p.rect(ix + iw, iy - 1, 1, ih + 2, ramp[0])
    return ix, iy, iw, ih


def field(p, x, y, w, h, base, dark, light, pattern="cloth", seed=3):
    # 内側の面: 布 (細かい格子) / 紙 (斑) / 石 (割れ目)
    p.rect(x, y, w, h, base)
    rnd = random.Random(seed)
    if pattern == "cloth":
        for j in range(h):
            for i in range(w):
                if (i + j) % 4 == 0 and (i // 2 + j) % 2 == 0:
                    p.dot(x + i, y + j, dark)
        p.hl(x, y, w, dark)
        p.hl(x, y + 1, w, tuple(int((a + b) / 2) for a, b in zip(base, dark)))
    elif pattern == "paper":
        p.noise(x, y, w, h, [dark, light], seed, 0.05)
        for k in range(3):
            p.hl(x + k, y + k, w - 2 * k, tuple(int(a * 0.85) for a in base))
            p.hl(x + k, y + h - 1 - k, w - 2 * k, tuple(int(a * 0.85) for a in base))
    elif pattern == "stone":
        p.noise(x, y, w, h, [dark, light], seed, 0.08)
        for _ in range(w * h // 900):
            cx, cy = x + rnd.randrange(w), y + rnd.randrange(h)
            for _ in range(rnd.randrange(4, 10)):
                p.dot(cx, cy, dark)
                cx += rnd.choice([-1, 0, 1])
                cy += rnd.choice([0, 1])


def inset(p, x, y, w, h, base, tl, br):
    p.rect(x, y, w, h, base)
    p.hl(x, y, w, tl)
    p.vl(x, y, h, tl)
    p.hl(x, y + h - 1, w, br)
    p.vl(x + w - 1, y, h, br)
    p.hl(x + 1, y + 1, w - 2, tuple(int(a * 0.8) for a in base))


def button(p, x, y, w, h, face, kind="main", pressed=False, outline=(20, 14, 10)):
    # 厚い釦: 外の線・上の明るい縁・艶の帯・面の階調・下 2 画素の厚み。押すと 1 画素沈む
    hi, mid, lo, lip = face
    dy = 1 if pressed else 0
    lipn = 0 if kind == "off" else (1 if pressed else 2)
    bh = h - 2
    round_mask(p, x, y + dy, w, bh + lipn, 2, outline)
    if lipn:
        round_mask(p, x + 1, y + dy + bh - 1, w - 2, lipn + 1, 1, lip)
    round_mask(p, x + 1, y + dy + 1, w - 2, bh - 2, 1, mid)
    p.hl(x + 2, y + dy + 1, w - 4, hi)
    p.hl(x + 2, y + dy + 2, w - 4, tuple(int((a + b) / 2) for a, b in zip(hi, mid)))
    p.rect(x + 2, y + dy + bh - 3, w - 4, 1, lo)
    if kind != "off":
        # 艶: 左上の短い光
        p.hl(x + 3, y + dy + 3, 3, (255, 255, 255, 140))
        p.dot(x + 3, y + dy + 4, (255, 255, 255, 90))
    return y + dy


# ---------------------------------------------------------------- 絵柄ごとの部品
BRONZE = [hx("FFE6A8"), hx("F2C47C"), hx("C48A44"), hx("83502A"), hx("4C2C1A")]
BONE = [hx("FBF5E6"), hx("E9DEC2"), hx("CDBE98"), hx("9C8A66"), hx("5E5038")]
TEAL = [hx("B8F0E4"), hx("5FB8A8"), hx("2F8076"), hx("173E39")]
WOOD = [hx("C8925C"), hx("9E6A3E"), hx("74482A"), hx("4E2E1A")]
STONE = [hx("9AA0B2"), hx("6E7486"), hx("4C5264"), hx("30343F")]
NIGHT = hx("1E2438")

BELL = ["....hh....", "...hbbm...", "..hbbbbm..", "..hbbbbm..", "..hbbbbm..", ".hbbbbbbm.", ".hbbbbbbm.", "hbbbbbbbbm", "dddddddddd", "....dd...."]
BELL_PAL = {"h": BRONZE[0], "b": BRONZE[1], "m": BRONZE[2], "d": BRONZE[3]}
CAP = [".oooo.", "ohhbbo", "ohbbmo", "obbmmo", "obmmdo", ".oooo."]


def cap(p, x, y, ramp):
    p.sprite(CAP, x, y, {"o": (26, 18, 12), "h": ramp[0], "b": ramp[1], "m": ramp[2], "d": ramp[3]})


def emblem_bell(p, cx, y):
    # 鐘の紋: 丸い銅の座に鐘
    for j in range(16):
        for i in range(16):
            d = ((i - 7.5) ** 2 + (j - 7.5) ** 2) ** 0.5
            if d < 8:
                c = BRONZE[4] if d > 7 else BRONZE[3] if d > 6 else BRONZE[2] if (i + j) > 16 else BRONZE[1]
                p.dot(cx - 8 + i, y + j, c)
    p.sprite(BELL, cx - 5, y + 3, BELL_PAL)


def plaque(cv, p, cx, y, title, ramp, outline=(26, 18, 12), ink=(40, 24, 12)):
    w = int(cv.tw(title)) + 22
    x = cx - w // 2
    round_mask(p, x, y, w, 15, 2, outline)
    round_mask(p, x + 1, y + 1, w - 2, 13, 1, ramp[1])
    p.hl(x + 2, y + 1, w - 4, ramp[0])
    p.hl(x + 2, y + 12, w - 4, ramp[3])
    p.dot(x + 4, y + 7, ramp[3])
    p.dot(x + w - 5, y + 7, ramp[3])
    return (cx, y + 4, title, ink)


# ---------------------------------------------------------------- 文字 (P を貼ったあと)
def texts(cv, items):
    for it in items:
        x, y, s, col = it[:4]
        anchor = it[4] if len(it) > 4 else "c"
        sh = it[5] if len(it) > 5 else None
        cv.text(x, y, s, col, shadow=sh, anchor=anchor)


def items(cv, lst):
    for name, x, y, size in lst:
        cv.item(name, x, y, size)


def face(cv, x, y, size):
    im = Image.open(FACE).convert("RGBA").resize((size * S, size * S), Image.NEAREST)
    cv.im.alpha_composite(im, (int(x * S), int(y * S)))


# ================================================================ G 骨と鐘の祭具
def g_frame(p, cv, title, seed=7):
    # 巨神の骨の額 (骨の色 5 段・細かい斑)、上の梁は銅の帯に紋章と留め具。内側は夜の布
    ix, iy, iw, ih = framed(p, 14, 20, 372, 198, BONE, 6, 3, seed=seed, grain=[BONE[0], BONE[2]])
    field(p, ix, iy, iw, ih, NIGHT, hx("181D2E"), hx("2A3150"), "cloth")
    # 梁 (銅): 額の上に重ねる
    round_mask(p, 8, 12, 384, 16, 2, (26, 18, 12))
    p.rect(9, 13, 382, 14, BRONZE[2])
    p.hl(9, 13, 382, BRONZE[0])
    p.hl(9, 14, 382, BRONZE[1])
    p.hl(9, 25, 382, BRONZE[3])
    p.hl(9, 26, 382, BRONZE[4])
    for x in range(20, 380, 24):
        p.vl(x, 15, 9, BRONZE[3])
        p.dot(x + 1, 15, BRONZE[1])
    cap(p, 4, 14, BRONZE)
    cap(p, 390, 14, BRONZE)
    t = plaque(cv, p, 200, 6, title, BONE, ink=hx("4A3320"))
    emblem_bell(p, 200, 0) if False else None
    # 角の骨の節 (下の二隅)
    knob = [".oo.", "ohbo", "obmo", ".oo."]
    for x in (10, 386):
        p.sprite(knob, x, 210, {"o": (26, 18, 12), "h": BONE[0], "b": BONE[1], "m": BONE[3]})
    return (ix, iy, iw, ih), t


G_TXT = hx("ECE6D6")
G_SOFT = hx("A9ABB8")
G_GOLD = hx("F2C47C")
G_MAIN = (TEAL[0], TEAL[1], TEAL[2], TEAL[3])
G_SUB = (BONE[0], BONE[1], BONE[3], BONE[4])
G_OFF = (hx("3A3F52"), hx("2E3344"), hx("262A38"), hx("262A38"))


def g_shop():
    cv = R.Cv(R.backdrop(0.82), F)
    p = P()
    (ix, iy, iw, ih), t = g_frame(p, cv, "鍛冶場の誂え")
    tx = []
    # つまみ: 骨の札 (厚みなし)。選んだ札は銅の下線
    tx += [(48, 36, "買う", G_GOLD, "c"), (84, 36, "売る", G_SOFT, "c")]
    p.hl(38, 46, 20, G_GOLD)
    # 一覧: 骨の小さな升 + 名前 + 値段。行のあいだは骨の点線
    for i, (it, nm, pr) in enumerate(SHOP):
        y = 52 + i * 22
        on = i == SEL
        inset(p, 34, y, 18, 18, hx("141826"), hx("0C0F18"), hx("3A4260"))
        if on:
            p.sprite(["b..", "bb.", "bbb", "bb.", "b.."], 27, y + 6, {"b": G_GOLD})
        if i < len(SHOP) - 1:
            for x in range(58, 214, 3):
                p.dot(x, y + 20, hx("3A4260"))
        tx.append((58, y + 5, nm, G_GOLD if on else G_TXT, "l"))
        tx.append((206, y + 5, str(pr), G_TXT, "r"))
    # 縦の区切り: 骨の柱
    p.rect(220, 34, 2, 150, BONE[3])
    p.vl(220, 34, 150, BONE[2])
    for y in (34, 182):
        p.sprite([".o.", "obo", ".o."], 219, y - 1, {"o": (26, 18, 12), "b": BONE[1]})
    # 右: 品の台 (銅の皿) と説明
    for i in range(46):
        w = 46 - abs(i - 23) // 2
    p.rect(278, 88, 50, 3, BRONZE[3])
    p.hl(276, 87, 54, BRONZE[1])
    p.hl(280, 91, 46, BRONZE[4])
    tx += [(303, 96, SHOP[SEL][1], G_GOLD, "c"), (303, 108, "鯨道の旅装", G_SOFT, "c")]
    for j, (k, v) in enumerate(R.DETAIL):
        tx += [(232, 124 + j * 12, k, G_TXT, "l"), (372, 124 + j * 12, v, G_TXT, "r")]
    for j, ln in enumerate(R.FLAVOR):
        tx.append((232, 164 + j * 10, ln, G_SOFT, "l"))
    # 下の段: 骨の帯で分け、手持ちと釦
    p.hl(ix, 186, iw, BONE[3])
    p.hl(ix, 187, iw, BONE[1])
    by1 = button(p, 262, 192, 52, 17, G_SUB, "sub")
    by2 = button(p, 320, 192, 56, 17, G_MAIN, "main")
    tx += [(288, by1 + 4, "閉じる", hx("3A2A18"), "c"), (348, by2 + 4, "買う 10", (255, 255, 255), "c", TEAL[3])]
    tx += [(48, 196, "5,000", G_TXT, "l")]
    p.onto(cv)
    texts(cv, [t + ("c",)])
    texts(cv, tx)
    items(cv, [(s[0], 35, 53 + i * 22, 16) for i, s in enumerate(SHOP)])
    items(cv, [(SHOP[SEL][0], 279, 38, 48), ("bell_coin", 34, 195, 10)] + [("bell_coin", 208, 56 + i * 22, 10) for i in range(len(SHOP))])
    cv.save("G_shop.png")


def g_map():
    cv = R.Cv(R.backdrop(0.82), F)
    p = P()
    (ix, iy, iw, ih), t = g_frame(p, cv, "旅の地図", seed=9)
    p.hl(ix, 186, iw, BONE[3])
    p.hl(ix, 187, iw, BONE[1])
    p.onto(cv)
    R.map_view(cv, ix + 2, iy + 2, iw - 4, 186 - iy - 4, 2)
    q = P()
    for x0 in (ix + 1, ix + iw - 2):
        q.vl(x0, iy + 1, 186 - iy - 2, BONE[3])
    by1 = button(q, 236, 192, 22, 17, G_SUB, "sub")
    button(q, 262, 192, 22, 17, G_SUB, "sub")
    by3 = button(q, 300, 192, 76, 17, G_MAIN, "main")
    q.onto(cv)
    texts(cv, [t + ("c",), (247, by1 + 4, "-", hx("3A2A18"), "c"), (273, by1 + 4, "+", hx("3A2A18"), "c"),
               (338, by3 + 4, "閉じる", (255, 255, 255), "c", TEAL[3]), (36, 196, "半径 250", G_TXT, "l")])
    cv.save("G_map.png")


# ================================================================ H 鐘楼の木組み
H_PAPER = [hx("F2E8CC"), hx("E4D6B0"), hx("C9B486"), hx("8E7650")]
H_INK = hx("3E2A16")
H_INK_SOFT = hx("7A6446")
H_RED = hx("A8452E")
H_MAIN = (hx("9FE07A"), hx("5FA83C"), hx("3E7A24"), hx("244A14"))
H_SUB = (WOOD[0], WOOD[1], WOOD[2], WOOD[3])


def beam(p, x, y, w, h, seed):
    round_mask(p, x, y, w, h, 2, (30, 18, 10))
    p.rect(x + 1, y + 1, w - 2, h - 2, WOOD[1])
    p.hl(x + 1, y + 1, w - 2, WOOD[0])
    p.hl(x + 1, y + h - 2, w - 2, WOOD[3])
    rnd = random.Random(seed)
    for j in range(2, h - 2):
        x0 = x + 2
        while x0 < x + w - 3:
            L = rnd.randrange(6, 22)
            p.hl(x0, y + j, min(L, x + w - 3 - x0), WOOD[2] if (j + x0) % 3 else WOOD[1])
            x0 += L + rnd.randrange(2, 8)


def h_frame(p, cv, title, seed=11):
    # 木の柱と梁の額。中は紙の頁 2 枚 (左の一覧・右の説明)。梁から鐘を吊る
    beam(p, 12, 22, 12, 196, seed)
    beam(p, 376, 22, 12, 196, seed + 1)
    for x in (12, 376):
        p.rect(x + 2, 24, 8, 194, WOOD[1])
        for j in range(24, 216, 7):
            p.hl(x + 3, j, 6, WOOD[2])
        p.vl(x + 1, 24, 194, WOOD[0])
        p.vl(x + 10, 24, 194, WOOD[3])
    field(p, 24, 30, 352, 186, hx("2A1E16"), hx("221810"), hx("33251A"), "stone", seed)
    beam(p, 6, 14, 388, 14, seed + 2)
    # 梁の金具 (銅の帯) と、吊った鐘
    for x in (16, 376):
        p.rect(x, 14, 8, 14, BRONZE[2])
        p.hl(x, 14, 8, BRONZE[0])
        p.hl(x, 27, 8, BRONZE[4])
        p.dot(x + 3, 20, BRONZE[4])
    for bx in (60, 332):
        p.vl(bx + 4, 28, 4, hx("5A5A60"))
        p.sprite(BELL, bx, 32, BELL_PAL)
    # 下の台 (横木)
    beam(p, 6, 206, 388, 14, seed + 3)
    t = plaque(cv, p, 200, 6, title, [H_PAPER[0], H_PAPER[1], H_PAPER[2], H_PAPER[3]], ink=H_INK)
    return t


def paper(p, x, y, w, h, seed):
    round_mask(p, x, y, w, h, 1, hx("3A2612"))
    p.rect(x + 1, y + 1, w - 2, h - 2, H_PAPER[1])
    p.noise(x + 1, y + 1, w - 2, h - 2, [H_PAPER[0], H_PAPER[2]], seed, 0.06)
    p.hl(x + 1, y + h - 2, w - 2, H_PAPER[2])
    p.vl(x + w - 2, y + 1, h - 2, H_PAPER[2])
    # 鋲
    for (a, b) in ((x + 3, y + 3), (x + w - 4, y + 3)):
        p.dot(a, b, BRONZE[3])


def h_shop():
    cv = R.Cv(R.backdrop(0.7), F)
    p = P()
    t = h_frame(p, cv, "鍛冶場の誂え")
    tx = []
    # 左の頁: 店主の窓と一言 → 品の一覧
    paper(p, 30, 46, 196, 156, 21)
    paper(p, 232, 46, 138, 156, 22)
    # つまみ: 頁の上に挟んだ紙の札 (厚みなし)。選んだ札は赤い印
    for i, (s, on) in enumerate((("買う", True), ("売る", False))):
        x = 40 + i * 36
        p.rect(x, 38, 30, 9, H_PAPER[0] if on else H_PAPER[2])
        p.hl(x, 38, 30, hx("3A2612"))
        p.vl(x, 38, 9, hx("3A2612"))
        p.vl(x + 29, 38, 9, hx("3A2612"))
        if on:
            p.rect(x + 2, 40, 2, 5, H_RED)
        tx.append((x + 16, 39, s, H_INK if on else H_INK_SOFT, "c"))
    for i, (it, nm, pr) in enumerate(SHOP):
        y = 54 + i * 22
        on = i == SEL
        inset(p, 38, y, 18, 18, hx("D8C69C"), hx("A88E60"), hx("F4EAD0"))
        if on:
            p.sprite(["r..", "rr.", "rrr", "rr.", "r.."], 33, y + 6, {"r": H_RED})
        if i < len(SHOP) - 1:
            for x in range(62, 218, 2):
                p.dot(x, y + 20, H_PAPER[2])
        tx.append((62, y + 5, nm, H_RED if on else H_INK, "l"))
        tx.append((210, y + 5, str(pr), H_INK, "r"))
    # 右の頁: 品・名前・値段・説明
    inset(p, 274, 54, 54, 54, hx("D8C69C"), hx("A88E60"), hx("F4EAD0"))
    tx += [(301, 112, SHOP[SEL][1], H_RED, "c"), (301, 123, "鯨道の旅装", H_INK_SOFT, "c")]
    for j, (k, v) in enumerate(R.DETAIL):
        tx += [(240, 137 + j * 11, k, H_INK, "l"), (362, 137 + j * 11, v, H_INK, "r")]
    for j, ln in enumerate(R.FLAVOR):
        tx.append((240, 173 + j * 10, ln, H_INK_SOFT, "l"))
    # 下の横木の上: 手持ち (紙の札) と釦
    by1 = button(p, 252, 203, 52, 17, H_SUB, "sub")
    by2 = button(p, 310, 203, 60, 17, H_MAIN, "main")
    p.onto(cv)
    texts(cv, [t + ("c",)])
    tx += [(278, by1 + 4, "閉じる", (255, 240, 220), "c", WOOD[3]), (340, by2 + 4, "買う 10", (255, 255, 255), "c", H_MAIN[3]),
           (40, 209, "5,000", (255, 236, 200), "l", WOOD[3])]
    texts(cv, tx)
    items(cv, [(s[0], 39, 55 + i * 22, 16) for i, s in enumerate(SHOP)])
    items(cv, [(SHOP[SEL][0], 277, 57, 48), ("bell_coin", 26, 208, 10)] + [("bell_coin", 212, 58 + i * 22, 10) for i in range(len(SHOP))])
    cv.save("H_shop.png")


def h_map():
    cv = R.Cv(R.backdrop(0.7), F)
    p = P()
    t = h_frame(p, cv, "旅の地図", seed=31)
    paper(p, 30, 44, 340, 158, 33)
    p.onto(cv)
    R.map_view(cv, 34, 48, 332, 150, 2)
    q = P()
    for (a, b) in ((34, 48), (364, 48), (34, 196), (364, 196)):
        q.sprite([".o.", "obo", ".o."], a - 1, b - 1, {"o": (40, 24, 10), "b": BRONZE[1]})
    by1 = button(q, 236, 203, 22, 17, H_SUB, "sub")
    button(q, 262, 203, 22, 17, H_SUB, "sub")
    by3 = button(q, 296, 203, 74, 17, H_MAIN, "main")
    q.onto(cv)
    texts(cv, [t + ("c",), (247, by1 + 4, "-", (255, 240, 220), "c", WOOD[3]), (273, by1 + 4, "+", (255, 240, 220), "c", WOOD[3]),
               (333, by3 + 4, "閉じる", (255, 255, 255), "c", H_MAIN[3]), (40, 209, "半径 250", (255, 236, 200), "l", WOOD[3])])
    cv.save("H_map.png")


# ================================================================ I 淵の石碑
I_TXT = hx("E6E8F0")
I_SOFT = hx("9CA2B6")
I_TEAL = hx("8FE0D0")
I_MAIN = (hx("C8FFF2"), hx("5FB8A8"), hx("2F8076"), hx("123430"))
I_SUB = (STONE[0], STONE[1], STONE[2], STONE[3])


def runes(p, x, y, w, seed):
    rnd = random.Random(seed)
    glyphs = [["#.#", ".#.", "#.#"], ["##.", "#..", "##."], [".#.", "###", ".#."], ["#..", "##.", "#.#"], ["###", "..#", ".##"]]
    while x < w:
        g = rnd.choice(glyphs)
        p.sprite(g, x, y, {"#": hx("3E8C80")})
        x += 5


def i_frame(p, cv, title, seed=41):
    # 割った深層岩の板 (石 4 段・割れ目・苔)。上の縁に碑文の溝、割れ目から青緑の光
    ix, iy, iw, ih = framed(p, 14, 18, 372, 200, STONE, 7, 4, outline=(14, 16, 22), seed=seed, grain=[STONE[0], STONE[3]])
    field(p, ix, iy, iw, ih, hx("1A1D27"), hx("12141C"), hx("232735"), "stone", seed)
    # 上の縁に刻んだ碑文
    p.rect(40, 20, 320, 5, STONE[3])
    runes(p, 42, 21, 356, seed)
    # 割れ目 (青緑の光)
    for (cx, cy, n, d) in ((24, 120, 18, 1), (378, 60, 14, -1), (300, 214, 10, 1)):
        rnd = random.Random(cx)
        for _ in range(n):
            p.dot(cx, cy, hx("0C0E14"))
            p.dot(cx + d, cy, hx("2F8076"))
            cy += 1
            cx += rnd.choice([-1, 0, 1])
    # 苔 (下の縁)
    rnd = random.Random(seed)
    for x in range(18, 382):
        if rnd.random() < 0.35:
            p.dot(x, 214 + rnd.randrange(2), hx("4E7A34") if rnd.random() < 0.5 else hx("6E9A44"))
    t = plaque(cv, p, 200, 6, title, STONE, outline=(14, 16, 22), ink=hx("E6E8F0"))
    return (ix, iy, iw, ih), t


def i_shop():
    cv = R.Cv(R.backdrop(0.84), F)
    p = P()
    (ix, iy, iw, ih), t = i_frame(p, cv, "鍛冶場の誂え")
    tx = []
    # つまみ: 石に彫った字 (厚みなし)。選んだものは溝に青緑の光
    tx += [(48, 36, "買う", I_TEAL, "c"), (84, 36, "売る", I_SOFT, "c")]
    p.hl(38, 46, 20, hx("2F8076"))
    p.hl(38, 47, 20, hx("123430"))
    for i, (it, nm, pr) in enumerate(SHOP):
        y = 52 + i * 22
        on = i == SEL
        inset(p, 34, y, 18, 18, hx("10121A"), hx("08090E"), hx("3E4354"))
        if on:
            p.sprite(["t..", "tt.", "ttt", "tt.", "t.."], 27, y + 6, {"t": I_TEAL})
            p.rect(33, y - 1, 20, 1, hx("2F8076"))
            p.rect(33, y + 18, 20, 1, hx("2F8076"))
        if i < len(SHOP) - 1:
            for x in range(58, 214, 4):
                p.dot(x, y + 20, hx("30343F"))
                p.dot(x + 1, y + 20, hx("30343F"))
        tx.append((58, y + 5, nm, I_TEAL if on else I_TXT, "l"))
        tx.append((206, y + 5, str(pr), I_TXT, "r"))
    # 縦の割れ目で区切る
    cx = 220
    rnd = random.Random(5)
    for y in range(34, 184):
        p.dot(cx, y, hx("0C0E14"))
        p.dot(cx + 1, y, hx("3E4354"))
        if rnd.random() < 0.1:
            cx += rnd.choice([-1, 1])
    # 右: 品の台座 (石の段)
    p.rect(280, 88, 46, 4, STONE[1])
    p.hl(280, 88, 46, STONE[0])
    p.rect(276, 92, 54, 3, STONE[2])
    p.hl(276, 95, 54, STONE[3])
    tx += [(303, 100, SHOP[SEL][1], I_TEAL, "c"), (303, 112, "鯨道の旅装", I_SOFT, "c")]
    for j, (k, v) in enumerate(R.DETAIL):
        tx += [(232, 126 + j * 12, k, I_TXT, "l"), (372, 126 + j * 12, v, I_TXT, "r")]
    for j, ln in enumerate(R.FLAVOR):
        tx.append((232, 164 + j * 10, ln, I_SOFT, "l"))
    p.hl(ix, 186, iw, hx("0C0E14"))
    p.hl(ix, 187, iw, STONE[2])
    by1 = button(p, 262, 192, 52, 17, I_SUB, "sub", outline=(10, 12, 16))
    by2 = button(p, 320, 192, 56, 17, I_MAIN, "main", outline=(10, 12, 16))
    p.onto(cv)
    texts(cv, [t + ("c",)])
    tx += [(288, by1 + 4, "閉じる", I_TXT, "c", STONE[3]), (348, by2 + 4, "買う 10", (255, 255, 255), "c", I_MAIN[3]), (48, 196, "5,000", I_TXT, "l")]
    texts(cv, tx)
    items(cv, [(s[0], 35, 53 + i * 22, 16) for i, s in enumerate(SHOP)])
    items(cv, [(SHOP[SEL][0], 279, 38, 48), ("bell_coin", 34, 195, 10)] + [("bell_coin", 208, 56 + i * 22, 10) for i in range(len(SHOP))])
    cv.save("I_shop.png")


def i_map():
    cv = R.Cv(R.backdrop(0.84), F)
    p = P()
    (ix, iy, iw, ih), t = i_frame(p, cv, "旅の地図", seed=43)
    p.hl(ix, 186, iw, hx("0C0E14"))
    p.hl(ix, 187, iw, STONE[2])
    p.onto(cv)
    R.map_view(cv, ix + 2, iy + 2, iw - 4, 186 - iy - 4, 2)
    q = P()
    by1 = button(q, 236, 192, 22, 17, I_SUB, "sub", outline=(10, 12, 16))
    button(q, 262, 192, 22, 17, I_SUB, "sub", outline=(10, 12, 16))
    by3 = button(q, 300, 192, 76, 17, I_MAIN, "main", outline=(10, 12, 16))
    q.onto(cv)
    texts(cv, [t + ("c",), (247, by1 + 4, "-", I_TXT, "c", STONE[3]), (273, by1 + 4, "+", I_TXT, "c", STONE[3]),
               (338, by3 + 4, "閉じる", (255, 255, 255), "c", I_MAIN[3]), (36, 196, "半径 250", I_TXT, "l")])
    cv.save("I_map.png")


# ================================================================
def parts_row(name, bg_dark, faces, sub_ink, main_ink, outline=(20, 14, 10)):
    cv = R.Cv(R.backdrop(bg_dark).crop((0, 0, GW * S, 40 * S)), F)
    p = P(GW, 40)
    main, sub, off = faces
    a = button(p, 10, 12, 46, 17, main, "main", outline=outline)
    b = button(p, 62, 12, 46, 17, main, "main", pressed=True, outline=outline)
    c_ = button(p, 114, 12, 46, 17, sub, "sub", outline=outline)
    d = button(p, 166, 12, 46, 17, off, "off", outline=outline)
    p.onto(cv)
    cv.text(33, a + 4, "買う", (255, 255, 255), shadow=main[3], anchor="c")
    cv.text(85, b + 4, "買う", (255, 255, 255), shadow=main[3], anchor="c")
    cv.text(137, c_ + 4, "閉じる", sub_ink, anchor="c")
    cv.text(189, d + 4, "買う", (120, 120, 130), anchor="c")
    cv.text(230, 16, "主の釦 / 押した主の釦 / 釦 / 押せない釦", (200, 200, 200))
    cv.save(name)


def sheet():
    w, h = 800, 450
    out = Image.new("RGB", (w * 2 + 8, (h + 8) * 3), (8, 8, 10))
    for j, p in enumerate("GHI"):
        for i, n in enumerate(("shop", "map")):
            im = Image.open(os.path.join(OUT, "%s_%s.png" % (p, n)))
            out.paste(im.resize((w, h), Image.LANCZOS), (i * (w + 8), j * (h + 8)))
    out.save(os.path.join(OUT, "sheet2.png"), optimize=True)


def main():
    global F, FACE
    ap = argparse.ArgumentParser()
    ap.add_argument("--font", required=True)
    ap.add_argument("--face", required=True)
    a = ap.parse_args()
    F = R.Font(a.font)
    R.F = F
    FACE = a.face
    g_shop()
    g_map()
    h_shop()
    h_map()
    i_shop()
    i_map()
    parts_row("G_parts.png", 0.82, (G_MAIN, G_SUB, G_OFF), hx("3A2A18"), None)
    parts_row("H_parts.png", 0.7, (H_MAIN, H_SUB, G_OFF), (255, 240, 220), None)
    parts_row("I_parts.png", 0.84, (I_MAIN, I_SUB, G_OFF), I_TXT, None, outline=(10, 12, 16))
    sheet()
    print("wrote", OUT)


if __name__ == "__main__":
    main()
