# -*- coding: utf-8 -*-
# UI 作り直し 2 周目・作り込みの版 (12/01 夜)。売り物のサーバー GUI の水準 (太い額・紋章・角金具・材料の陰影) を狙う。
# 3 案: G 骨と鐘の祭具 / H 鐘楼の木組み / I 淵の石碑。額は GUI の画素で描き (ui_px_kit)、字はマイクラの字で上に書く。
# python -I tools/rough/ui_rough_1201c.py --font <フォルダ> --face <店主の顔>
import argparse
import os
import random
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ui_rough_1130 as R  # noqa: E402
import ui_px_kit as K  # noqa: E402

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


BRONZE = [hx("FFE9B0"), hx("E8B868"), hx("B87C3A"), hx("6E4220")]
BRONZE_D = hx("3E2412")
BELL = ["....oo....", "...ohbo...", "..ohbbmo..", "..ohbbmo..", "..ohbbmo..", ".ohbbbbmo.", ".ohbbbbmo.", "ohbbbbbbmo", "oddddddddo", "...oddo..."]


def bell(p, x, y):
    p.sprite(BELL, x, y, {"o": K.OUTLINE, "h": BRONZE[0], "b": BRONZE[1], "m": BRONZE[2], "d": BRONZE[3]})


def medallion(p, cx, cy, r, ramp, inner=None):
    for j in range(-r - 1, r + 2):
        for i in range(-r - 1, r + 2):
            d = (i * i + j * j) ** 0.5
            if d <= r + 0.5:
                if d > r - 0.5:
                    c = K.OUTLINE
                elif d > r - 1.6:
                    c = ramp[0] if (i + j) < 0 else ramp[3]
                elif d > r - 3:
                    c = ramp[1] if (i + j) < 0 else ramp[2]
                else:
                    c = inner or ramp[2]
                p.dot(cx + i, cy + j, c)


def text_all(cv, lst):
    for it in lst:
        x, y, s, col = it[:4]
        anchor = it[4] if len(it) > 4 else "l"
        sh = it[5] if len(it) > 5 else None
        cv.text(x, y, s, col, shadow=sh, anchor=anchor)


def item_all(cv, lst):
    for name, x, y, size in lst:
        cv.item(name, x, y, size)


def mark(p, x, y, c, outline=K.OUTLINE):
    p.sprite(["o...", "oco.", "occo", "oco.", "o..."], x, y, {"o": outline, "c": c})


# ================================================================ H 鐘楼の木組み
OAK = [hx("A87446"), hx("865630"), hx("6C4222"), hx("4A2A14")]
SPRUCE = [hx("4A3422"), hx("3A281A"), hx("302014"), hx("22160E")]
LOG = [hx("B8865A"), hx("96663E"), hx("7A4E2C"), hx("5A3418")]
PAPER = [hx("FBF1D6"), hx("EEDFB8"), hx("D8C292"), hx("A88A58")]
H_INK = hx("3C2814")
H_INK2 = hx("7A6040")
H_RED = hx("B0402A")
H_GREEN = [hx("C8F0A0"), hx("6DB044"), hx("4A8A2C"), hx("2A5418")]
H_WOODBTN = [hx("D8A878"), hx("A87446"), hx("865630"), hx("4A2A14")]


def h_beam(p, x, y, w, h, seed):
    K.slab(p, x, y, w, h, OAK, r=1)
    K.grain_h(p, x + 2, y + 3, w - 4, h - 6, OAK, seed)
    p.hl(x + 2, y + 2, w - 4, K.light(OAK[1], 0.15))


def h_post(p, x, y, w, h, seed):
    # 丸太: 列ごとの陰影 (左が明るい)
    cols = [LOG[0], LOG[1], LOG[1], LOG[2], LOG[2], LOG[3]]
    p.rect(x, y, w, h, K.OUTLINE)
    for i in range(1, w - 1):
        c = cols[min(len(cols) - 1, (i - 1) * len(cols) // (w - 2))]
        p.vl(x + i, y, h, c)
    K.grain_v(p, x + 2, y, w - 4, h, LOG, seed)
    # 鉄の帯
    for by in (y + 26, y + h - 40):
        p.rect(x - 1, by, w + 2, 5, K.OUTLINE)
        p.rect(x, by + 1, w, 3, hx("5A5E68"))
        p.hl(x, by + 1, w, hx("8A909C"))
        K.rivet(p, x + w // 2 - 1, by + 1, [hx("C0C6D0"), hx("8A909C"), hx("5A5E68")])


def h_frame(p, cv, title, seed=5):
    # 奥の壁: 縦のトウヒの板 (暗い)。上は梁の影
    p.rect(22, 26, 356, 172, SPRUCE[1])
    for x in range(22, 378, 12):
        p.vl(x, 26, 172, SPRUCE[3])
        p.vl(x + 1, 26, 172, SPRUCE[0])
        K.grain_v(p, x + 3, 26, 8, 172, SPRUCE, seed + x)
    for k in range(6):
        p.hl(22, 26 + k, 356, K.mix(hx("100A06"), SPRUCE[1], k / 6))
    h_post(p, 8, 22, 16, 178, seed + 1)
    h_post(p, 376, 22, 16, 178, seed + 2)
    # 屋根の梁 (二段: 太い梁と下の細い縁木)
    h_beam(p, 2, 8, 396, 16, seed + 3)
    K.slab(p, 6, 22, 388, 6, [K.light(OAK[0], 0.1), OAK[0], OAK[1], OAK[3]], r=0)
    for x in range(20, 380, 40):
        K.bolt(p, x, 23, BRONZE)
    # 梁の端の銅の飾り
    for x in (0, 388):
        K.slab(p, x, 6, 12, 20, BRONZE, r=2)
        p.vl(x + 3, 9, 14, BRONZE[0])
        K.bolt(p, x + 4, 13, BRONZE)
    # 下の台 (帳場): 天板と前板
    K.slab(p, 2, 194, 396, 6, [K.light(OAK[0], 0.2), OAK[0], OAK[1], OAK[3]], r=0)
    h_beam(p, 6, 199, 388, 22, seed + 4)
    for x in (14, 380):
        K.slab(p, x, 201, 6, 18, BRONZE, r=0)
    # 題: 梁の真ん中に吊った板 (左右に鐘)
    w = int(cv.tw(title)) + 30
    x0 = 200 - w // 2
    p.vl(x0 + 8, 20, 6, hx("4A4E58"))
    p.vl(x0 + w - 9, 20, 6, hx("4A4E58"))
    K.slab(p, x0, 2, w, 19, [K.light(OAK[0], 0.3), hx("C29060"), hx("A87446"), OAK[3]], r=2)
    p.rect(x0 + 4, 5, w - 8, 13, hx("2A1A0E"))
    p.hl(x0 + 4, 17, w - 8, hx("C29060"))
    bell(p, x0 - 13, 6)
    bell(p, x0 + w + 3, 6)
    return (200, 7, title, hx("FFE6B0"), "c", hx("2A1A0E"))


def h_paper(p, x, y, w, h, seed):
    K.rounded(p, x, y, w, h, 1, hx("2A1A0C"))
    p.rect(x + 1, y + 1, w - 2, h - 2, PAPER[1])
    rnd = random.Random(seed)
    for _ in range(w * h // 40):
        p.dot(x + 1 + rnd.randrange(w - 2), y + 1 + rnd.randrange(h - 2), PAPER[0] if rnd.random() < 0.5 else PAPER[2])
    for k in range(3):
        c = K.mix(PAPER[3], PAPER[1], (k + 1) / 4)
        p.hl(x + 1 + k, y + h - 2 - k, w - 2 - 2 * k, c)
        p.vl(x + w - 2 - k, y + 1 + k, h - 2 - 2 * k, c)
    p.hl(x + 1, y + 1, w - 2, PAPER[0])
    # 角の折れ (右下)
    for k in range(5):
        p.hl(x + w - 6 + k, y + h - 2 - k, 5 - k, PAPER[2])
    p.sprite(["o....", "oo...", "obo..", "obbo.", "ooooo"], x + w - 7, y + h - 7, {"o": hx("7A5A30"), "b": PAPER[0]})
    K.bolt(p, x + 3, y + 3, BRONZE)
    K.bolt(p, x + w - 7, y + 3, BRONZE)


def h_tab(p, x, y, w, on):
    K.rounded(p, x, y, w, 12, 1, hx("2A1A0C"))
    p.rect(x + 1, y + 1, w - 2, 11, PAPER[1] if on else PAPER[2])
    p.hl(x + 1, y + 1, w - 2, PAPER[0] if on else PAPER[1])
    if on:
        p.rect(x + 3, y + 3, 2, 6, H_RED)


def h_shop():
    cv = R.Cv(R.backdrop(0.72), F)
    p = K.P(GW, GH)
    title = h_frame(p, cv, "鍛冶場の誂え")
    tx = [title]
    h_tab(p, 36, 32, 34, True)
    h_tab(p, 74, 32, 34, False)
    h_paper(p, 30, 42, 196, 148, 21)
    h_paper(p, 232, 42, 138, 148, 22)
    p.rect(37, 42, 32, 2, PAPER[1])
    tx += [(55, 34, "買う", H_INK, "c"), (91, 34, "売る", H_INK2, "c")]
    for i, (it, nm, pr) in enumerate(SHOP):
        y = 52 + i * 22
        on = i == SEL
        K.well(p, 38, y, 18, 18, hx("D9C49A"), hx("9C7E50"), hx("FFF6DC"))
        if on:
            mark(p, 32, y + 5, H_RED)
        if i < len(SHOP) - 1:
            for x in range(62, 216, 3):
                p.dot(x, y + 20, PAPER[2])
        tx += [(62, y + 5, nm, H_RED if on else H_INK), (208, y + 5, str(pr), H_INK, "r")]
    # 右の頁: 台に立てた品
    K.slab(p, 274, 94, 54, 5, [hx("C29060"), OAK[0], OAK[1], OAK[3]], r=0)
    K.slab(p, 280, 99, 42, 4, [OAK[0], OAK[1], OAK[2], OAK[3]], r=0)
    tx += [(301, 108, SHOP[SEL][1], H_RED, "c"), (301, 119, "鯨道の旅装", H_INK2, "c")]
    for j, (k, v) in enumerate(R.DETAIL):
        tx += [(240, 133 + j * 11, k, H_INK), (362, 133 + j * 11, v, H_INK, "r")]
    for j, ln in enumerate(R.FLAVOR):
        tx += [(240, 168 + j * 10, ln, H_INK2)]
    # 帳場: 手持ちの紙の札・釦
    K.slab(p, 26, 203, 54, 14, PAPER, r=1)
    t1 = K.button(p, 256, 200, 52, 19, H_WOODBTN, "sub")
    t2 = K.button(p, 314, 200, 60, 19, H_GREEN, "main")
    p.onto(cv, S)
    tx += [(282, t1 + 4, "閉じる", hx("FFF0D8"), "c", OAK[3]), (344, t2 + 4, "買う 10", (255, 255, 255), "c", H_GREEN[3]),
           (42, 206, "5,000", H_INK)]
    text_all(cv, tx)
    item_all(cv, [(s[0], 39, 53 + i * 22, 16) for i, s in enumerate(SHOP)] + [("bell_coin", 210, 56 + i * 22, 10) for i in range(len(SHOP))]
             + [(SHOP[SEL][0], 277, 46, 48), ("bell_coin", 29, 205, 10)])
    cv.save("H_shop.png")


def h_map():
    cv = R.Cv(R.backdrop(0.72), F)
    p = K.P(GW, GH)
    title = h_frame(p, cv, "旅の地図", seed=13)
    h_paper(p, 30, 32, 340, 158, 31)
    p.onto(cv, S)
    R.map_view(cv, 35, 37, 330, 148, 2)
    q = K.P(GW, GH)
    for (a, b) in ((33, 35), (363, 35)):
        K.bolt(q, a, b, BRONZE)
    K.slab(q, 26, 203, 64, 14, PAPER, r=1)
    t1 = K.button(q, 230, 200, 24, 19, H_WOODBTN, "sub")
    K.button(q, 258, 200, 24, 19, H_WOODBTN, "sub")
    t3 = K.button(q, 294, 200, 80, 19, H_GREEN, "main")
    q.onto(cv, S)
    text_all(cv, [title, (242, t1 + 4, "-", hx("FFF0D8"), "c", OAK[3]), (270, t1 + 4, "+", hx("FFF0D8"), "c", OAK[3]),
                  (334, t3 + 4, "閉じる", (255, 255, 255), "c", H_GREEN[3]), (32, 206, "半径 250", H_INK)])
    cv.save("H_map.png")


# ================================================================ G 骨と鐘の祭具
BONE = [hx("FFF8E8"), hx("ECE0C4"), hx("D2C29C"), hx("A08C66"), hx("6A5A40")]
NIGHT = hx("1C2236")
G_TXT = hx("ECE6D6")
G_SOFT = hx("A9ABB8")
G_GOLD = hx("F2C47C")
TEAL = [hx("C8FFF2"), hx("5FB8A8"), hx("2F8076"), hx("173E39")]
G_BONEBTN = [hx("FFFFFF"), BONE[1], BONE[3], BONE[4]]


def bone_run(p, x, y, length, thick, horizontal, seed):
    # 骨の縁: 長い骨を何本もつないだ形。つなぎ目は丸く張り出す関節 (両側に 2 画素)、骨の胴は少し細く反る
    rnd = random.Random(seed)
    pos = 0
    while pos < length:
        seg = min(length - pos, rnd.randrange(46, 70))
        for k in range(seg):
            e = min(k, seg - 1 - k)
            bulge = 2 if e < 2 else 1 if e < 4 else 0
            waist = 1 if seg > 20 and abs(k - seg / 2) < seg / 4 else 0
            t = thick + 2 * bulge - 2 * waist
            off = -bulge + waist
            for d in range(t):
                f = d / max(1, t - 1)
                c = BONE[0] if f < 0.2 else BONE[1] if f < 0.5 else BONE[2] if f < 0.78 else BONE[3]
                if d == 0 or d == t - 1:
                    c = K.OUTLINE
                if horizontal:
                    p.dot(x + pos + k, y + off + d, c)
                else:
                    p.dot(x + off + d, y + pos + k, c)
            # 骨の筋 (胴にだけ細い暗い線)
            if bulge == 0 and k % 9 == 4 and thick >= 8:
                if horizontal:
                    p.dot(x + pos + k, y + off + t // 2, BONE[3])
                else:
                    p.dot(x + off + t // 2, y + pos + k, BONE[3])
        pos += seg


def corner_plate(p, x, y, flipx, flipy):
    rows = ["oooooooooo", "ohhhhhhbbo", "ohbbbbbbmo", "ohbm.ooooo", "ohbmo.....", "ohbmo.....", "ohbmo.....", "ohbmo.....", "obmmo.....", "ooooo....."]
    p.sprite(rows, x, y, {"o": K.OUTLINE, "h": BRONZE[0], "b": BRONZE[1], "m": BRONZE[2], ".": None}, flip=flipx, flipv=flipy)
    K.bolt(p, x + (5 if flipx else 1), y + (5 if flipy else 1), BRONZE)


def g_frame(p, cv, title, seed=7):
    K.vignette(p, 18, 22, 364, 192, NIGHT, hx("0E1220"), 12)
    K.dither_fill(p, 30, 34, 340, 168, NIGHT, hx("20283E"), 0.12)
    bone_run(p, 12, 17, 376, 10, True, seed)
    bone_run(p, 12, 207, 376, 10, True, seed + 1)
    bone_run(p, 11, 22, 190, 10, False, seed + 2)
    bone_run(p, 379, 22, 190, 10, False, seed + 3)
    for (x, y, fx, fy) in ((8, 14, False, False), (382, 14, True, False), (8, 208, False, True), (382, 208, True, True)):
        corner_plate(p, x, y, fx, fy)
    # 上の真ん中の紋章 (銅の鐘の座) と題の骨の板
    w = int(cv.tw(title)) + 26
    x0 = 200 - w // 2
    K.slab(p, x0, 9, w, 17, [hx("FFFFFF"), BONE[1], BONE[2], BONE[4]], r=2)
    p.rect(x0 + 3, 12, w - 6, 11, BONE[0])
    p.hl(x0 + 3, 22, w - 6, BONE[2])
    medallion(p, x0 - 9, 17, 9, BRONZE, BRONZE[2])
    bell(p, x0 - 14, 12)
    medallion(p, x0 + w + 8, 17, 9, BRONZE, BRONZE[2])
    bell(p, x0 + w + 3, 12)
    return (200, 13, title, hx("4A3320"), "c")


def g_shop():
    cv = R.Cv(R.backdrop(0.82), F)
    p = K.P(GW, GH)
    title = g_frame(p, cv, "鍛冶場の誂え")
    tx = [title, (48, 36, "買う", G_GOLD, "c"), (86, 36, "売る", G_SOFT, "c")]
    p.hl(38, 46, 21, G_GOLD)
    for i, (it, nm, pr) in enumerate(SHOP):
        y = 52 + i * 22
        on = i == SEL
        K.well(p, 36, y, 18, 18, hx("121628"), hx("080A14"), hx("3A4466"))
        if on:
            mark(p, 29, y + 5, G_GOLD)
        if i < len(SHOP) - 1:
            for x in range(60, 214, 3):
                p.dot(x, y + 20, hx("343C5A"))
        tx += [(60, y + 5, nm, G_GOLD if on else G_TXT), (206, y + 5, str(pr), G_TXT, "r")]
    # 縦の骨で区切る
    bone_run(p, 218, 36, 148, 4, False, 99)
    # 品の台: 骨の皿
    K.slab(p, 276, 92, 54, 5, [hx("FFFFFF"), BONE[1], BONE[2], BONE[4]], r=1)
    tx += [(303, 100, SHOP[SEL][1], G_GOLD, "c"), (303, 112, "鯨道の旅装", G_SOFT, "c")]
    for j, (k, v) in enumerate(R.DETAIL):
        tx += [(234, 126 + j * 12, k, G_TXT), (370, 126 + j * 12, v, G_TXT, "r")]
    for j, ln in enumerate(R.FLAVOR):
        tx += [(234, 164 + j * 10, ln, G_SOFT)]
    bone_run(p, 26, 184, 348, 4, True, 77)
    t1 = K.button(p, 258, 189, 52, 19, G_BONEBTN, "sub")
    t2 = K.button(p, 316, 189, 58, 19, TEAL, "main")
    p.onto(cv, S)
    tx += [(284, t1 + 4, "閉じる", hx("4A3320"), "c"), (345, t2 + 4, "買う 10", (255, 255, 255), "c", TEAL[3]), (48, 196, "5,000", G_TXT)]
    text_all(cv, tx)
    item_all(cv, [(s[0], 37, 53 + i * 22, 16) for i, s in enumerate(SHOP)] + [("bell_coin", 208, 56 + i * 22, 10) for i in range(len(SHOP))]
             + [(SHOP[SEL][0], 279, 40, 48), ("bell_coin", 34, 195, 10)])
    cv.save("G_shop.png")


def g_map():
    cv = R.Cv(R.backdrop(0.82), F)
    p = K.P(GW, GH)
    title = g_frame(p, cv, "旅の地図", seed=17)
    p.onto(cv, S)
    R.map_view(cv, 24, 30, 352, 150, 2)
    q = K.P(GW, GH)
    bone_run(q, 22, 180, 356, 4, True, 71)
    t1 = K.button(q, 232, 189, 24, 19, G_BONEBTN, "sub")
    K.button(q, 260, 189, 24, 19, G_BONEBTN, "sub")
    t3 = K.button(q, 296, 189, 78, 19, TEAL, "main")
    q.onto(cv, S)
    text_all(cv, [title, (244, t1 + 4, "-", hx("4A3320"), "c"), (272, t1 + 4, "+", hx("4A3320"), "c"),
                  (335, t3 + 4, "閉じる", (255, 255, 255), "c", TEAL[3]), (30, 196, "半径 250", G_TXT)])
    cv.save("G_map.png")


# ================================================================ I 淵の石碑
STONE = [hx("8E94A8"), hx("646A7E"), hx("4E5466"), hx("343848")]
SLATE = hx("181B25")
I_TXT = hx("E6E8F0")
I_SOFT = hx("9CA2B6")
I_TEAL = hx("8FE0D0")
GLOW = [hx("E0FFF8"), hx("8FE0D0"), hx("3FA090"), hx("1A5048")]
I_STONEBTN = [hx("A8AEC0"), STONE[1], STONE[2], STONE[3]]
I_CRYSTAL = [hx("E0FFF8"), hx("6CC8B6"), hx("2F8076"), hx("123430")]
RUNES = [["#...#", ".#.#.", "..#..", ".#.#.", "#...#"], ["####.", "#....", "###..", "#....", "####."], ["..#..", ".###.", "#.#.#", "..#..", "..#.."],
         ["#....", "##...", "#.#..", "#..#.", "#####"], ["#####", "...#.", "..#..", ".#...", "#####"], ["#.#.#", "#.#.#", "#####", "..#..", "..#.."]]


def stone_run(p, x, y, length, thick, horizontal, seed):
    rnd = random.Random(seed)
    pos = 0
    while pos < length:
        seg = min(length - pos, rnd.randrange(14, 30))
        tone = rnd.choice([0, 0, 1])
        ramp = [K.light(STONE[0], 0.05 * tone), STONE[1], STONE[2], STONE[3]]
        if horizontal:
            K.slab(p, x + pos, y, seg, thick, ramp, r=0, outline=hx("0C0E14"))
        else:
            K.slab(p, x, y + pos, thick, seg, ramp, r=0, outline=hx("0C0E14"))
        pos += max(1, seg - 1)
    # 欠け
    for _ in range(length // 30):
        k = rnd.randrange(length)
        if horizontal:
            p.dot(x + k, y + 1, STONE[3])
        else:
            p.dot(x + 1, y + k, STONE[3])


def crystal(p, x, y, flip=False):
    rows = ["...o...", "..oho..", "..ohmo.", ".oohmo.", "ohbohmo", "ohbbmmo", "obbmmdo", "ooooooo"]
    p.sprite(rows, x, y, {"o": hx("0C0E14"), "h": I_CRYSTAL[0], "b": I_CRYSTAL[1], "m": I_CRYSTAL[2], "d": I_CRYSTAL[3]}, flip=flip)


def i_frame(p, cv, title, seed=41):
    K.vignette(p, 20, 24, 360, 190, SLATE, hx("0A0C12"), 12)
    rnd = random.Random(seed)
    for _ in range(140):
        p.dot(22 + rnd.randrange(356), 26 + rnd.randrange(186), hx("20242F"))
    stone_run(p, 10, 14, 380, 12, True, seed)
    stone_run(p, 10, 208, 380, 12, True, seed + 1)
    stone_run(p, 10, 25, 184, 12, False, seed + 2)
    stone_run(p, 378, 25, 184, 12, False, seed + 3)
    # 上の縁の碑文 (彫った溝に青緑の光)
    for x0, x1 in ((30, 150), (250, 370)):
        p.rect(x0, 15, x1 - x0, 10, hx("12141C"))
        p.hl(x0, 15, x1 - x0, hx("06070C"))
        p.hl(x0, 24, x1 - x0, STONE[0])
        x = x0 + 3
        while x < x1 - 6:
            g = rnd.choice(RUNES)
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                p.sprite(g, x + dx, 17 + dy, {"#": (63, 160, 144, 70)})
            p.sprite(g, x, 17, {"#": GLOW[1]})
            p.dot(x + 2, 19, GLOW[0])
            x += 8
    # 角の結晶と、下の縁の苔
    crystal(p, 4, 6)
    crystal(p, 389, 6, flip=True)
    crystal(p, 6, 204)
    crystal(p, 387, 204, flip=True)
    for x in range(14, 386):
        if rnd.random() < 0.4:
            n = rnd.randrange(1, 4)
            for k in range(n):
                p.dot(x, 219 + k - 1, hx("4E7A34") if k else hx("6E9A44"))
    w = int(cv.tw(title)) + 26
    x0 = 200 - w // 2
    K.slab(p, x0, 4, w, 18, [hx("B8BED0"), STONE[1], STONE[2], STONE[3]], r=1, outline=hx("0C0E14"))
    p.rect(x0 + 3, 7, w - 6, 12, hx("1A1D27"))
    return (200, 9, title, I_TEAL, "c", hx("0C2A26"))


def i_shop():
    cv = R.Cv(R.backdrop(0.84), F)
    p = K.P(GW, GH)
    title = i_frame(p, cv, "鍛冶場の誂え")
    tx = [title, (50, 36, "買う", I_TEAL, "c"), (88, 36, "売る", I_SOFT, "c")]
    p.hl(40, 46, 21, GLOW[2])
    p.hl(40, 47, 21, GLOW[3])
    for i, (it, nm, pr) in enumerate(SHOP):
        y = 52 + i * 22
        on = i == SEL
        K.well(p, 36, y, 18, 18, hx("0E1018"), hx("06070C"), hx("444A5E"))
        if on:
            mark(p, 29, y + 5, I_TEAL, hx("0C0E14"))
        if i < len(SHOP) - 1:
            for x in range(60, 214, 4):
                p.hl(x, y + 20, 2, hx("2C303C"))
        tx += [(60, y + 5, nm, I_TEAL if on else I_TXT), (206, y + 5, str(pr), I_TXT, "r")]
    # 区切りは割れ目 (光る筋)
    cx = 220
    for y in range(36, 182):
        p.dot(cx, y, hx("06070C"))
        p.dot(cx + 1, y, GLOW[3])
        if rnd_step(y):
            cx += 1 if (y // 9) % 2 else -1
    K.slab(p, 278, 90, 50, 6, STONE, r=0, outline=hx("0C0E14"))
    K.slab(p, 272, 95, 62, 5, STONE, r=0, outline=hx("0C0E14"))
    tx += [(303, 104, SHOP[SEL][1], I_TEAL, "c", hx("0C2A26")), (303, 116, "鯨道の旅装", I_SOFT, "c")]
    for j, (k, v) in enumerate(R.DETAIL):
        tx += [(234, 130 + j * 12, k, I_TXT), (370, 130 + j * 12, v, I_TXT, "r")]
    for j, ln in enumerate(R.FLAVOR):
        tx += [(234, 166 + j * 10, ln, I_SOFT)]
    p.hl(22, 184, 356, hx("06070C"))
    p.hl(22, 185, 356, STONE[3])
    t1 = K.button(p, 258, 188, 52, 19, I_STONEBTN, "sub", outline=hx("0C0E14"))
    t2 = K.button(p, 316, 188, 58, 19, I_CRYSTAL, "main", outline=hx("0C0E14"))
    p.onto(cv, S)
    tx += [(284, t1 + 4, "閉じる", I_TXT, "c", STONE[3]), (345, t2 + 4, "買う 10", (255, 255, 255), "c", I_CRYSTAL[3]), (48, 195, "5,000", I_TXT)]
    text_all(cv, tx)
    item_all(cv, [(s[0], 37, 53 + i * 22, 16) for i, s in enumerate(SHOP)] + [("bell_coin", 208, 56 + i * 22, 10) for i in range(len(SHOP))]
             + [(SHOP[SEL][0], 279, 38, 48), ("bell_coin", 34, 194, 10)])
    cv.save("I_shop.png")


def rnd_step(y):
    return y % 7 == 0


def i_map():
    cv = R.Cv(R.backdrop(0.84), F)
    p = K.P(GW, GH)
    title = i_frame(p, cv, "旅の地図", seed=43)
    p.onto(cv, S)
    R.map_view(cv, 24, 28, 352, 152, 2)
    q = K.P(GW, GH)
    q.hl(22, 182, 356, hx("06070C"))
    q.hl(22, 183, 356, STONE[3])
    t1 = K.button(q, 232, 188, 24, 19, I_STONEBTN, "sub", outline=hx("0C0E14"))
    K.button(q, 260, 188, 24, 19, I_STONEBTN, "sub", outline=hx("0C0E14"))
    t3 = K.button(q, 296, 188, 78, 19, I_CRYSTAL, "main", outline=hx("0C0E14"))
    q.onto(cv, S)
    text_all(cv, [title, (244, t1 + 4, "-", I_TXT, "c", STONE[3]), (272, t1 + 4, "+", I_TXT, "c", STONE[3]),
                  (335, t3 + 4, "閉じる", (255, 255, 255), "c", I_CRYSTAL[3]), (30, 195, "半径 250", I_TXT)])
    cv.save("I_map.png")


# ================================================================ 部品の並び
def parts(name, dark_, faces, ink_sub, outline=K.OUTLINE):
    cv = R.Cv(R.backdrop(dark_).crop((0, 0, GW * S, 40 * S)), F)
    p = K.P(GW, 40)
    main, sub = faces
    off = [hx("3A3F52"), hx("2E3344"), hx("262A38"), hx("262A38")]
    a = K.button(p, 10, 10, 48, 19, main, "main", outline=outline)
    b = K.button(p, 64, 10, 48, 19, main, "main", pressed=True, outline=outline)
    c_ = K.button(p, 118, 10, 48, 19, sub, "sub", outline=outline)
    d = K.button(p, 172, 10, 48, 19, off, "off", outline=outline)
    p.onto(cv, S)
    cv.text(34, a + 4, "買う", (255, 255, 255), shadow=main[3], anchor="c")
    cv.text(88, b + 4, "買う", (255, 255, 255), shadow=main[3], anchor="c")
    cv.text(142, c_ + 4, "閉じる", ink_sub, anchor="c")
    cv.text(196, d + 4, "買う", (110, 112, 126), anchor="c")
    cv.text(232, 16, "主の釦 / 押した主の釦 / 釦 / 押せない釦", (210, 210, 210), shadow=(20, 20, 20))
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
    ap.add_argument("--only", default="GHI")
    a = ap.parse_args()
    F = R.Font(a.font)
    R.F = F
    FACE = a.face
    if "G" in a.only:
        g_shop()
        g_map()
        parts("G_parts.png", 0.82, (TEAL, G_BONEBTN), hx("4A3320"))
    if "H" in a.only:
        h_shop()
        h_map()
        parts("H_parts.png", 0.72, (H_GREEN, H_WOODBTN), hx("FFF0D8"))
    if "I" in a.only:
        i_shop()
        i_map()
        parts("I_parts.png", 0.84, (I_CRYSTAL, I_STONEBTN), I_TXT, outline=hx("0C0E14"))
    sheet()
    print("wrote", OUT)


if __name__ == "__main__":
    main()
