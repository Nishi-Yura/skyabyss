# -*- coding: utf-8 -*-
# UI 作り直しのラフ (11/30)。3 案 (A 鐘の譜面 / B 骨の頁 / C 帯と旗) を、同じ店・地図・部品の並びで描く。
# 骨組みと釦の形が案ごとに違う。原則は docs/review/ui_rough_1130/DESIGN.md。
# GUI の画素 (400x225) で座標を決め、4 倍 (1600x900) で描く。字はマイクラの字 (ascii.png と unifont の hex)。
# python -I tools/rough/ui_rough_1130.py --font <ascii.png と *.hex のあるフォルダ>
import argparse
import os

from PIL import Image, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ASSETS = os.path.join(ROOT, "src/main/resources/assets/skyabyss")
OUT = os.path.join(ROOT, "docs/review/ui_rough_1130")
BG = os.path.join(ROOT, "run/shots/land_tide/shots/land_shots_tide_before/town.png")
MAP = os.path.join(ASSETS, "textures/gui/map/blocks/all_1024.png")
S = 4
BRIGHT = os.path.join(ROOT, "run/shots/desert_land/shots/desert_land/dl_south.png")
BRIGHT_ON = False
GW, GH = 400, 225

# 世界の色 (doc 01 の 8 章・doc 56 の 2.1)
STONE = (24, 28, 40)
WELL = (16, 19, 28)
CU_HI = (242, 196, 124)
CU = (196, 138, 68)
CU_D = (131, 80, 42)
CU_DD = (76, 44, 26)
BONE = (236, 230, 214)
SOFT = (169, 171, 184)
OFF = (108, 112, 132)
TEAL_HI = (143, 224, 208)
TEAL = (95, 184, 168)
TEAL_D = (47, 128, 118)
TEAL_DD = (26, 76, 70)
RED = (240, 96, 122)
INK = (46, 42, 38)
INK_SOFT = (104, 96, 82)


class Font:
    def __init__(self, d):
        self.uni = {}
        hexf = [f for f in os.listdir(d) if f.endswith(".hex")][0]
        with open(os.path.join(d, hexf)) as f:
            for line in f:
                if ":" in line:
                    cp, h = line.strip().split(":")
                    self.uni[int(cp, 16)] = h
        self.asc = Image.open(os.path.join(d, "ascii.png")).convert("RGBA")
        self.cache = {}

    # 半画素 (GUI の 0.5) の点と送り幅 (半画素)
    def glyph(self, ch):
        if ch in self.cache:
            return self.cache[ch]
        cp = ord(ch)
        pts = []
        if ch == " ":
            r = ([], 8)
        elif cp < 127:
            cx, cy = (cp % 16) * 8, (cp // 16) * 8
            w = 0
            for y in range(8):
                for x in range(8):
                    if self.asc.getpixel((cx + x, cy + y))[3] > 0:
                        w = max(w, x + 1)
                        pts += [(x * 2 + dx, y * 2 + dy) for dy in range(2) for dx in range(2)]
            r = (pts, (w + 1) * 2)
        else:
            h = self.uni.get(cp, self.uni[0x25A1])
            bw = len(h) * 4 // 16
            xs = []
            for y in range(16):
                row = int(h[y * bw // 4:(y + 1) * bw // 4], 16)
                for x in range(bw):
                    if row >> (bw - 1 - x) & 1:
                        pts.append((x, y))
                        xs.append(x)
            if xs:
                lo, hi = min(xs), max(xs)
                pts = [(x - lo, y) for x, y in pts]
                r = (pts, hi - lo + 1 + 2)
            else:
                r = ([], 8)
        self.cache[ch] = r
        return r

    def width(self, s):
        return sum(self.glyph(c)[1] for c in s) / 2.0


class Cv:
    def __init__(self, im, font):
        self.im = im.convert("RGBA")
        self.f = font
        self.px = self.im.load()

    def rect(self, x, y, w, h, c):
        if w <= 0 or h <= 0:
            return
        x0, y0 = int(round(x * S)), int(round(y * S))
        x1, y1 = int(round((x + w) * S)), int(round((y + h) * S))
        if len(c) == 4 and c[3] < 255:
            patch = Image.new("RGBA", (x1 - x0, y1 - y0), c)
            self.im.alpha_composite(patch, (x0, y0))
        else:
            self.im.paste(c[:3] + (255,), (x0, y0, x1, y1))

    def dot(self, x, y, c):
        self.rect(x, y, 1, 1, c)

    def hline(self, x, y, w, c):
        self.rect(x, y, w, 1, c)

    def vline(self, x, y, h, c):
        self.rect(x, y, 1, h, c)

    def frame(self, x, y, w, h, c):
        self.hline(x, y, w, c)
        self.hline(x, y + h - 1, w, c)
        self.vline(x, y, h, c)
        self.vline(x + w - 1, y, h, c)

    def tw(self, s, k=1):
        return self.f.width(s) * k

    def text(self, x, y, s, c, shadow=None, k=1, anchor="l"):
        if anchor == "c":
            x -= self.tw(s, k) / 2
        elif anchor == "r":
            x -= self.tw(s, k)
        if shadow:
            self._text(x + k, y + k, s, shadow, k)
        self._text(x, y, s, c, k)

    def _text(self, x, y, s, c, k):
        cx = x
        h = S // 2 * k
        for ch in s:
            pts, adv = self.f.glyph(ch)
            for px_, py_ in pts:
                X = int(round(cx * S)) + px_ * h
                Y = int(round(y * S)) + py_ * h
                self.im.paste(c[:3] + (255,), (X, Y, X + h, Y + h))
            cx += adv / 2.0 * k

    def item(self, name, x, y, size=16):
        p = os.path.join(ASSETS, "textures/item", name + ".png")
        im = Image.open(p).convert("RGBA")
        im = im.crop((0, 0, im.width, im.width))
        im = im.resize((size * S, size * S), Image.NEAREST)
        self.im.alpha_composite(im, (int(x * S), int(y * S)))

    def save(self, name):
        os.makedirs(OUT, exist_ok=True)
        self.im.convert("RGB").save(os.path.join(OUT, name), optimize=True)


def backdrop(dark, tint=(10, 12, 18)):
    bg = Image.open(BRIGHT if BRIGHT_ON else BG).convert("RGB").resize((GW * S, GH * S))
    bg = bg.filter(ImageFilter.GaussianBlur(10))
    over = Image.new("RGB", bg.size, tint)
    return Image.blend(bg, over, dark)


# ---------------------------------------------------------------- 中身 (3 案で同じ)
SHOP = [
    ("rock_whetstone", "岩の砥石", 3),
    ("mount_whistle", "岩鯨の呼び笛", 3),
    ("whale_road_boots", "鯨道の旅靴", 8),
    ("whale_road_chestplate", "鯨道の旅着", 10),
    ("whale_road_helmet", "鯨道の旅帽", 8),
    ("whale_road_leggings", "鯨道の脚当て", 15),
]
SEL = 3
DETAIL = [("防御力", "+7"), ("防具強度", "+1.25"), ("必要 Lv", "7")]
FLAVOR = ["岩殻の肩当てを縫いつけた", "旅の装い。"]


# ---------------------------------------------------------------- A 鐘の譜面
def a_ornament(c, y, x0, x1):
    c.hline(x0 + 6, y, x1 - x0 - 12, CU_D)
    c.hline(x0 + 6, y - 1, x1 - x0 - 12, CU_DD)
    for x in (x0, x1 - 6):
        # 端の渦 (画素の巻き)
        flip = x == x0
        pts = [(0, 0), (1, -1), (2, -2), (3, -2), (4, -1), (4, 0), (3, 1), (2, 1), (2, 0), (5, 0)]
        for px_, py_ in pts:
            c.dot(x + (5 - px_ if not flip else px_), y + py_, CU)
    mid = (x0 + x1) // 2
    # 真ん中の小さな鐘
    bell = ["..#..", ".###.", ".###.", "#####", "..#.."]
    for j, row in enumerate(bell):
        for i, ch in enumerate(row):
            if ch == "#":
                c.dot(mid - 2 + i, y - 3 + j, CU_HI if j < 2 else CU)


def a_button(c, x, y, w, label, kind="main", pressed=False):
    """鐘の形の札: 肩が丸く、裾が 1 画素広がる。厚み 2 は釦だけ。"""
    h = 15
    face, hi, edge, txt = {
        "main": (CU, CU_HI, CU_DD, (42, 26, 16)),
        "sub": ((44, 50, 66), (70, 78, 98), CU_DD, BONE),
        "off": (WELL, WELL, (52, 56, 70), OFF),
    }[kind]
    dy = 1 if pressed else 0
    top = y + dy
    # 一段ごとの左右の詰め: 丸い肩 (4・2・1)、胴はまっすぐ、裾で 2 広がる
    ins = [4, 2, 1] + [0] * (h - 6) + [-1, -2, -2]
    # 厚み (押せないものは平ら)
    if kind != "off" and not pressed:
        c.rect(x - 2, y + h, w + 4, 2, edge)
    for j, d in enumerate(ins):
        c.rect(x + d, top + j, w - 2 * d, 1, edge)
    for j, d in enumerate(ins[1:-1], start=1):
        col = hi if j == 1 else face
        c.rect(x + d + 1, top + j, w - 2 * d - 2, 1, col)
    # 裾の口 (暗い線) と上のつまみ (鐘を吊る輪)
    c.rect(x - 1, top + h - 2, w + 2, 1, edge)
    if kind != "off":
        c.rect(x + w / 2 - 2, top - 2, 4, 2, edge)
        c.rect(x + w / 2 - 1, top - 2, 2, 1, hi)
    c.text(x + w / 2, top + 3, label, txt, anchor="c")


def a_tab(c, x, y, label, on):
    c.text(x, y, label, CU_HI if on else SOFT)
    if on:
        c.hline(x - 1, y + 10, c.tw(label) + 1, CU_HI)


def a_shop():
    c = Cv(backdrop(0.86), F)
    c.text(200, 7, "鍛冶場の誂え", CU_HI, anchor="c")
    a_ornament(c, 22, 20, 380)
    a_tab(c, 24, 28, "買う", True)
    a_tab(c, 52, 28, "売る", False)
    y0 = 46
    for i, (it, nm, pr) in enumerate(SHOP):
        y = y0 + i * 20
        on = i == SEL
        if on:
            for k in range(4):
                c.vline(18 + k, y + 4 + k, 8 - 2 * k, CU_HI)
        c.item(it, 26, y)
        c.text(46, y + 4, nm, CU_HI if on else BONE)
        c.item("bell_coin", 194, y + 3, 10)
        c.text(192, y + 4, str(pr), BONE, anchor="r")
        if i < len(SHOP) - 1:
            for x in range(46, 206, 3):
                c.dot(x, y + 18, (40, 44, 58))
    for y in range(32, 192, 3):
        c.dot(222, y, CU_DD)
    # 説明: 箱なし
    c.item(SHOP[SEL][0], 278, 34, 48)
    c.text(302, 88, SHOP[SEL][1], CU_HI, anchor="c")
    c.text(302, 100, "鯨道の旅装", SOFT, anchor="c")
    for j, (k, v) in enumerate(DETAIL):
        c.text(240, 118 + j * 13, k, BONE)
        c.text(366, 118 + j * 13, v, BONE, anchor="r")
    for j, ln in enumerate(FLAVOR):
        c.text(240, 162 + j * 12, ln, SOFT)
    a_ornament(c, 200, 20, 380)
    c.item("bell_coin", 24, 207, 10)
    c.text(37, 208, "5,000", BONE)
    a_button(c, 252, 204, 58, "やめる", "sub")
    a_button(c, 318, 204, 58, "買う 10", "main")
    c.save("A_shop_bright.png" if BRIGHT_ON else "A_shop.png")


def a_map():
    c = Cv(backdrop(0.86), F)
    c.text(200, 7, "旅の地図", CU_HI, anchor="c")
    a_ornament(c, 22, 20, 380)
    map_view(c, 20, 30, 360, 164, 2, line=None)
    a_ornament(c, 200, 20, 380)
    c.text(24, 208, "半径 250", SOFT)
    a_button(c, 252, 204, 24, "-", "sub")
    a_button(c, 282, 204, 24, "+", "sub")
    a_button(c, 318, 204, 58, "閉じる", "main")
    c.save("A_map.png")


# ---------------------------------------------------------------- B 骨の頁
BONE_EDGE = (184, 174, 152)
BONE_SLOT = (214, 204, 180)
BONE_SLOT_D = (176, 164, 138)


def b_slab(c, x, y, w, h):
    c.rect(x + 2, y + 2, w, h, (0, 0, 0, 120))
    c.rect(x, y, w, h, BONE_EDGE)
    c.rect(x + 1, y + 1, w - 2, h - 2, BONE)
    c.hline(x + 1, y + 1, w - 2, (248, 244, 234))


def b_slot(c, x, y, s):
    c.rect(x, y, s, s, BONE_SLOT)
    c.hline(x, y, s, BONE_SLOT_D)
    c.vline(x, y, s, BONE_SLOT_D)


def b_button(c, x, y, w, label, kind="main", pressed=False):
    """碑文の青緑の札。厚み 2 は釦だけ。"""
    h = 15
    face, hi, edge, txt = {
        "main": ((34, 100, 92), TEAL_D, TEAL_DD, (246, 242, 230)),
        "sub": ((36, 86, 79), (52, 112, 104), (18, 50, 46), (226, 238, 232)),
        "off": None,
    }[kind] or (None, None, None, None)
    dy = 1 if pressed else 0
    if kind == "off":
        # 押せない: 平ら。青緑がかった点線の縁と淡い字だけ (升とも板とも違う)
        for i in range(0, w, 2):
            c.dot(x + i, y, (122, 150, 144))
            c.dot(x + i, y + h - 2, (122, 150, 144))
        for j in range(0, h - 1, 2):
            c.dot(x, y + j, (122, 150, 144))
            c.dot(x + w - 1, y + j, (122, 150, 144))
        c.text(x + w / 2, y + 4, label, (120, 138, 134), anchor="c")
        return
    if kind != "off" and not pressed:
        c.rect(x, y + h - 1, w, 2, edge)
    c.rect(x + 1, y + dy, w - 2, h - 1, edge)
    c.rect(x, y + dy + 1, w, h - 3, edge)
    c.rect(x + 1, y + dy + 1, w - 2, h - 3, face)
    c.hline(x + 2, y + dy + 1, w - 4, hi)
    # 角の鋲 (釦だけの印)
    for ox in (2, w - 3):
        c.dot(x + ox, y + dy + h - 4, hi)
    c.text(x + w / 2, y + dy + 4, label, txt, anchor="c")


def b_tab(c, x, y, label, on):
    c.text(x, y, label, INK if on else INK_SOFT)
    if on:
        c.rect(x - 1, y + 10, c.tw(label) + 2, 2, TEAL_D)


def b_shop():
    c = Cv(backdrop(0.55), F)
    c.text(20, 9, "鍛冶場の誂え", BONE, shadow=(20, 20, 24))
    c.item("bell_coin", 352, 9, 10)
    c.text(348, 10, "5,000", BONE, shadow=(20, 20, 24), anchor="r")
    b_slab(c, 20, 26, 196, 172)
    b_tab(c, 30, 33, "買う", True)
    b_tab(c, 58, 33, "売る", False)
    c.hline(26, 47, 184, BONE_EDGE)
    for i, (it, nm, pr) in enumerate(SHOP):
        y = 52 + i * 23
        on = i == SEL
        if on:
            c.rect(24, y, 2, 20, TEAL_D)
        b_slot(c, 30, y, 20)
        c.item(it, 32, y + 2)
        c.text(56, y + 6, nm, TEAL_DD if on else INK)
        c.item("bell_coin", 196, y + 5, 10)
        c.text(194, y + 6, str(pr), INK, anchor="r")
    b_slab(c, 224, 26, 156, 172)
    b_slot(c, 278, 34, 48)
    c.item(SHOP[SEL][0], 282, 38, 40)
    c.text(302, 88, SHOP[SEL][1], INK, anchor="c")
    c.text(302, 100, "鯨道の旅装", INK_SOFT, anchor="c")
    for j, (k, v) in enumerate(DETAIL):
        c.text(234, 116 + j * 13, k, INK)
        c.text(370, 116 + j * 13, v, TEAL_DD, anchor="r")
    for j, ln in enumerate(FLAVOR):
        c.text(234, 156 + j * 12, ln, INK_SOFT)
    b_button(c, 234, 178, 50, "やめる", "sub")
    b_button(c, 290, 178, 80, "買う 10", "main")
    c.save("B_shop_bright.png" if BRIGHT_ON else "B_shop.png")


def b_map():
    c = Cv(backdrop(0.55), F)
    c.text(20, 9, "旅の地図", BONE, shadow=(20, 20, 24))
    c.text(380, 10, "半径 250", BONE, shadow=(20, 20, 24), anchor="r")
    b_slab(c, 20, 26, 360, 172)
    map_view(c, 26, 32, 348, 136, 2, line=BONE_EDGE)
    b_button(c, 26, 176, 24, "-", "sub")
    b_button(c, 54, 176, 24, "+", "sub")
    b_button(c, 314, 176, 60, "閉じる", "main")
    c.save("B_map.png")


# ---------------------------------------------------------------- C 帯と旗
BAND = (14, 16, 24)


def c_bands(c):
    c.rect(0, 0, GW, 24, BAND)
    c.hline(0, 24, GW, CU_D)
    c.rect(0, 201, GW, 24, BAND)
    c.hline(0, 200, GW, CU_D)


def c_flag(c, x, y, w, label, kind="main", left=False, pressed=False):
    """矢の形の旗。戻るは左向きで左下、決めるは右向きで右下。厚み 2 は釦だけ。"""
    h = 15
    face, hi, edge, txt = {
        "main": (CU, CU_HI, CU_DD, (42, 26, 16)),
        "sub": ((44, 50, 66), (70, 78, 98), (8, 9, 14), BONE),
        "off": (WELL, WELL, (52, 56, 70), OFF),
    }[kind]
    dy = 1 if pressed else 0
    tip = 7

    def body(ox, oy, col, inset):
        for j in range(h - 1):
            d = abs(j - (h - 2) / 2.0)
            t = int(round(tip * d / ((h - 2) / 2.0)))
            if left:
                c.rect(x + t + inset + ox, y + j + oy, w - t - 2 * inset, 1, col)
            else:
                c.rect(x + inset + ox, y + j + oy, w - t - 2 * inset, 1, col)

    if kind != "off" and not pressed:
        body(0, 2, edge, 0)
    body(0, dy, edge, 0)
    for j in range(1, h - 2):
        d = abs(j - (h - 2) / 2.0)
        t = int(round(tip * d / ((h - 2) / 2.0)))
        col = hi if j == 1 else face
        if left:
            c.rect(x + t + 2, y + j + dy, w - t - 3, 1, col)
        else:
            c.rect(x + 1, y + j + dy, w - t - 3, 1, col)
    cx = x + w / 2 + (tip / 2 if left else -tip / 2)
    c.text(cx, y + 4 + dy, label, txt, anchor="c")


def c_tab(c, x, y, label, on):
    c.text(x, y, label, BONE if on else SOFT)
    if on:
        c.rect(x - 1, y + 11, c.tw(label) + 2, 2, CU_HI)


def c_slot(c, x, y, s, on=False):
    c.rect(x, y, s, s, (12, 14, 20, 210))
    c.hline(x, y, s, (4, 5, 8))
    c.vline(x, y, s, (4, 5, 8))
    c.hline(x + 1, y + s - 1, s - 1, (40, 44, 58))
    c.vline(x + s - 1, y + 1, s - 1, (40, 44, 58))
    if on:
        c.frame(x - 2, y - 2, s + 4, s + 4, CU_HI)


def c_shop():
    c = Cv(backdrop(0.72), F)
    c_bands(c)
    c.text(12, 8, "鍛冶場の誂え", CU_HI)
    c_tab(c, 100, 8, "買う", True)
    c_tab(c, 128, 8, "売る", False)
    c.item("bell_coin", 376, 7, 10)
    c.text(372, 8, "5,000", BONE, anchor="r")
    s = 28
    for i, (it, nm, pr) in enumerate(SHOP):
        col, row = i % 4, i // 4
        x, y = 22 + col * (s + 8), 40 + row * (s + 18)
        c_slot(c, x, y, s, i == SEL)
        c.item(it, x + 6, y + 6)
        c.item("bell_coin", x + 2, y + s + 3, 8)
        c.text(x + 11, y + s + 3, str(pr), CU_HI if i == SEL else SOFT)
    # 説明の札: 画面でただ一つの箱
    x0, y0, w, h = 196, 36, 184, 152
    c.rect(x0, y0, w, h, STONE)
    c.hline(x0, y0, w, CU)
    c.item(SHOP[SEL][0], x0 + 8, y0 + 10, 32)
    c.text(x0 + 48, y0 + 14, SHOP[SEL][1], CU_HI)
    c.text(x0 + 48, y0 + 27, "鯨道の旅装", SOFT)
    for j, (k, v) in enumerate(DETAIL):
        c.text(x0 + 10, y0 + 56 + j * 13, k, BONE)
        c.text(x0 + w - 10, y0 + 56 + j * 13, v, BONE, anchor="r")
    for j, ln in enumerate(FLAVOR):
        c.text(x0 + 10, y0 + 104 + j * 12, ln, SOFT)
    c.text(200, 209, "左クリック: 選ぶ    シフト: 8 こ", SOFT, anchor="c")
    c_flag(c, 8, 205, 66, "やめる", "sub", left=True)
    c_flag(c, 318, 205, 74, "買う 10", "main")
    c.save("C_shop_bright.png" if BRIGHT_ON else "C_shop.png")


def c_map():
    c = Cv(backdrop(0.72), F)
    map_view(c, 0, 25, GW, 175, 2, line=None)
    c_bands(c)
    c.text(12, 8, "旅の地図", CU_HI)
    c.text(388, 8, "半径 250", SOFT, anchor="r")
    c.text(200, 209, "ホイール: 寄せる・引く    ドラッグ: 動かす", SOFT, anchor="c")
    c_flag(c, 8, 205, 66, "閉じる", "sub", left=True)
    c.save("C_map.png")


# ---------------------------------------------------------------- 地図の絵 (4 ブロックで 1 点の本物の絵)
def map_view(c, x, y, w, h, k, line=None):
    m = Image.open(MAP).convert("RGB")
    cx, cz = (-120 + 2048) // 4, (-760 + 2048) // 4
    mw, mh = w // k, h // k
    crop = m.crop((cx - mw // 2, cz - mh // 2, cx - mw // 2 + mw, cz - mh // 2 + mh))
    crop = crop.resize((mw * k * S, mh * k * S), Image.NEAREST)
    c.im.paste(crop, (int(x * S), int(y * S)))
    if line:
        c.frame(x - 1, y - 1, mw * k + 2, mh * k + 2, line)
    # 自分の印 (矢)
    px_, py_ = x + mw * k // 2, y + mh * k // 2
    arrow = ["...#...", "..###..", ".#####.", "###.###", "##...##"]
    for j, row in enumerate(arrow):
        for i, ch in enumerate(row):
            if ch == "#":
                c.dot(px_ - 3 + i, py_ - 2 + j, (250, 250, 250))
    c.text(px_ + 7, py_ - 4, "自分", (250, 250, 250), shadow=(10, 10, 10))


# ---------------------------------------------------------------- 部品の並び
def parts(name, draw):
    c = Cv(Image.new("RGB", (GW * S, 64 * S), (20, 22, 30)), F)
    draw(c)
    c.save(name)


def a_parts(c):
    c.im.paste(backdrop(0.86).crop((0, 0, GW * S, 64 * S)), (0, 0))
    a_button(c, 8, 14, 40, "買う", "main")
    a_button(c, 56, 14, 40, "買う", "main", pressed=True)
    a_button(c, 104, 14, 40, "やめる", "sub")
    a_button(c, 152, 14, 40, "買う", "off")
    a_tab(c, 196, 17, "買う", True)
    a_tab(c, 222, 17, "売る", False)
    for k in range(4):
        c.vline(254 + k, 18 + k, 8 - 2 * k, CU_HI)
    c.text(262, 18, "鯨道の旅着", CU_HI)
    c.item("whale_road_boots", 326, 14)
    c.item("bell_coin", 348, 18, 10)
    c.text(360, 18, "300", BONE)
    labels(c, [(28, "主の釦"), (76, "押した"), (124, "釦"), (172, "押せない"), (220, "つまみ"), (290, "選んだ行"), (334, "品"), (366, "数")], SOFT)


def b_parts(c):
    c.im.paste(backdrop(0.55).crop((0, 0, GW * S, 64 * S)), (0, 0))
    b_slab(c, 4, 6, 392, 36)
    b_button(c, 8, 14, 40, "買う", "main")
    b_button(c, 56, 14, 40, "買う", "main", pressed=True)
    b_button(c, 104, 14, 40, "やめる", "sub")
    b_button(c, 152, 14, 40, "買う", "off")
    b_tab(c, 196, 17, "買う", True)
    b_tab(c, 222, 17, "売る", False)
    c.rect(254, 13, 2, 18, TEAL_D)
    c.text(262, 18, "鯨道の旅着", TEAL_DD)
    b_slot(c, 324, 12, 20)
    c.item("whale_road_boots", 326, 14)
    c.item("bell_coin", 348, 18, 10)
    c.text(360, 18, "300", INK)
    labels(c, [(28, "主の釦"), (76, "押した"), (124, "釦"), (172, "押せない"), (220, "つまみ"), (290, "選んだ行"), (334, "品"), (366, "数")], BONE)


def c_parts(c):
    c.im.paste(backdrop(0.72).crop((0, 0, GW * S, 64 * S)), (0, 0))
    c_flag(c, 4, 14, 50, "やめる", "sub", left=True)
    c_flag(c, 58, 14, 44, "買う", "main")
    c_flag(c, 106, 14, 44, "買う", "main", pressed=True)
    c_flag(c, 154, 14, 40, "買う", "off")
    c_tab(c, 198, 17, "買う", True)
    c_tab(c, 224, 17, "売る", False)
    c_slot(c, 258, 10, 24, True)
    c.item("whale_road_chestplate", 262, 14)
    c_slot(c, 296, 10, 24)
    c.item("whale_road_boots", 300, 14)
    c.item("bell_coin", 330, 18, 10)
    c.text(342, 18, "300", BONE)
    labels(c, [(29, "戻る釦"), (80, "主の釦"), (128, "押した"), (174, "押せない"), (220, "つまみ"), (270, "選んだ品"), (308, "品"), (350, "数")], SOFT)


def labels(c, items, col):
    for x, s in items:
        c.text(x, 46, s, col, anchor="c")


def sheet():
    tiles = []
    for p in "ABC":
        row = [Image.open(os.path.join(OUT, "%s_%s.png" % (p, n))) for n in ("shop", "map")]
        tiles.append(row)
    w, h = 800, 450
    out = Image.new("RGB", (w * 2 + 8, (h + 8) * 3), (8, 8, 10))
    for j, row in enumerate(tiles):
        for i, im in enumerate(row):
            out.paste(im.resize((w, h), Image.LANCZOS), (i * (w + 8), j * (h + 8)))
    out.save(os.path.join(OUT, "sheet.png"), optimize=True)


def main():
    global F
    ap = argparse.ArgumentParser()
    ap.add_argument("--font", required=True)
    a = ap.parse_args()
    F = Font(a.font)
    a_shop()
    a_map()
    b_shop()
    b_map()
    c_shop()
    c_map()
    parts("A_parts.png", a_parts)
    parts("B_parts.png", b_parts)
    parts("C_parts.png", c_parts)
    sheet()
    global BRIGHT_ON
    BRIGHT_ON = True
    a_shop()
    b_shop()
    c_shop()
    print("wrote", OUT)


F = None
if __name__ == "__main__":
    main()
