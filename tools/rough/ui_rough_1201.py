# -*- coding: utf-8 -*-
# UI 作り直し 2 周目のラフ (12/01)。3 案 (D 石と銅のブロック / E 冒険の盤 / F 建てた台) を、店・地図・部品の並びで描く。
# 原則は docs/review/ui_rough_1201/DESIGN.md。字と画の道具は ui_rough_1130.py を使う。
# python -I tools/rough/ui_rough_1201.py --font <ascii.png と *.hex のあるフォルダ> --blocks <ブロックの絵のフォルダ> --face <店主の顔の絵>
import argparse
import os
import sys

from PIL import Image, ImageEnhance

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ui_rough_1130 as R  # noqa: E402

S = R.S
GW, GH = R.GW, R.GH
OUT = os.path.join(R.ROOT, "docs/review/ui_rough_1201")
R.OUT = OUT
BLOCKS = None
FACE = None
F = None

WHITE = (255, 255, 255)
GREY7 = (170, 170, 170)
GOLD6 = (255, 170, 0)
SHADOW = (40, 40, 40)
BLACK = (0, 0, 0)
SHOP = R.SHOP
SEL = R.SEL


def cv(dark, tint=(10, 12, 18)):
    return R.Cv(R.backdrop(dark, tint), F)


def tex(c, name, x, y, w, h, bright=1.0, px=1):
    # ブロックの絵を、絵の 1 画素 = GUI の px 画素で敷く
    t = Image.open(os.path.join(BLOCKS, name + ".png")).convert("RGBA")
    t = t.crop((0, 0, 16, 16))
    if bright != 1.0:
        t = ImageEnhance.Brightness(t).enhance(bright)
    t = t.resize((16 * px * S, 16 * px * S), Image.NEAREST)
    tile = Image.new("RGBA", (int(w * S), int(h * S)))
    for yy in range(0, tile.height, t.height):
        for xx in range(0, tile.width, t.width):
            tile.paste(t, (xx, yy))
    c.im.alpha_composite(tile, (int(x * S), int(y * S)))


def notch_outline(c, x, y, w, h, col=BLACK):
    c.hline(x + 1, y, w - 2, col)
    c.hline(x + 1, y + h - 1, w - 2, col)
    c.vline(x, y + 1, h - 2, col)
    c.vline(x + w - 1, y + 1, h - 2, col)


def bevel(c, x, y, w, h, hi, lo):
    c.hline(x, y, w - 1, hi)
    c.vline(x, y, h - 1, hi)
    c.hline(x + 1, y + h - 1, w - 1, lo)
    c.vline(x + w - 1, y + 1, h - 1, lo)


def text_s(c, x, y, s, col, anchor="l", sh=None):
    # マイクラの字の影 (右下に 1 画素、色の 1/4)
    c.text(x, y, s, col, shadow=sh or tuple(v // 4 for v in col), anchor=anchor)


# ================================================================ D 石と銅のブロック
D_FACE = (58, 59, 66)
D_HI = (96, 98, 108)
D_LO = (30, 31, 36)
D_SLOT = (34, 35, 40)
D_TEAL = (58, 143, 128)
D_TEAL_HI = (95, 184, 168)
D_TEAL_LO = (28, 78, 70)
D_GREY = (208, 209, 212)
D_GREY_LO = (88, 88, 90)


def d_panel(c, x, y, w, h):
    c.rect(x, y, w, h, D_FACE)
    bevel(c, x + 1, y + 1, w - 2, h - 2, D_HI, D_LO)
    notch_outline(c, x, y, w, h)


def d_slot(c, x, y, s=18, on=False):
    c.rect(x, y, s, s, D_SLOT)
    bevel(c, x, y, s, s, (20, 20, 24), (110, 112, 122))
    if on:
        c.frame(x + 1, y + 1, s - 2, s - 2, WHITE)


def d_button(c, x, y, w, label, kind="main", pressed=False, h=16):
    face, hi, lo, txt = {
        "main": (D_TEAL, D_TEAL_HI, D_TEAL_LO, WHITE),
        "sub": (D_GREY, WHITE, D_GREY_LO, (30, 30, 31)),
        "off": ((72, 73, 78), (72, 73, 78), (72, 73, 78), (130, 130, 136)),
    }[kind]
    dy = 1 if pressed else 0
    lip = 0 if kind == "off" else (1 if pressed else 2)
    c.rect(x, y + dy, w, h - 2 + (2 - lip), BLACK)
    c.rect(x + 1, y + dy + 1, w - 2, h - 4, face)
    c.hline(x + 1, y + dy + 1, w - 2, hi)
    if lip:
        c.rect(x + 1, y + dy + h - 3, w - 2, lip, lo)
    notch_outline(c, x, y + dy, w, h - dy)
    if kind == "main":
        text_s(c, x + w / 2, y + dy + 4, label, txt, anchor="c")
    else:
        c.text(x + w / 2, y + dy + 4, label, txt, anchor="c")


def d_toggle(c, x, y, labels, on, w=40):
    # Ore UI の二択: 横に並んだ釦。選んだものは沈んで青緑、ほかは明るい灰で厚み
    for i, s in enumerate(labels):
        bx = x + i * (w - 1)
        sel = i == on
        c.rect(bx, y, w, 16, BLACK)
        if sel:
            c.rect(bx + 1, y + 2, w - 2, 13, D_TEAL_LO)
            c.rect(bx + 1, y + 3, w - 2, 12, D_TEAL)
            text_s(c, bx + w / 2, y + 6, s, WHITE, anchor="c")
        else:
            c.rect(bx + 1, y + 1, w - 2, 12, D_GREY)
            c.rect(bx + 1, y + 13, w - 2, 2, D_GREY_LO)
            c.text(bx + w / 2, y + 4, s, (30, 30, 31), anchor="c")


def d_title(c, s):
    w = c.tw(s) + 24
    c.rect(200 - w / 2, 6, w, 14, BLACK)
    text_s(c, 200, 9, s, WHITE, anchor="c")


def d_shop():
    c = cv(0.62)
    d_title(c, "鍛冶場の誂え")
    d_panel(c, 14, 22, 372, 196)
    d_toggle(c, 22, 30, ["買う", "売る"], 0)
    for i, (it, nm, pr) in enumerate(SHOP):
        y = 52 + i * 22
        on = i == SEL
        d_slot(c, 22, y, 18, on)
        c.item(it, 23, y + 1)
        text_s(c, 46, y + 5, nm, GOLD6 if on else WHITE)
        c.item("bell_coin", 196, y + 4, 10)
        text_s(c, 192, y + 5, str(pr), WHITE, anchor="r")
    # 右: 沈んだ窓に品を大きく
    c.rect(220, 30, 158, 152, D_SLOT)
    bevel(c, 220, 30, 158, 152, (20, 20, 24), (110, 112, 122))
    c.item(SHOP[SEL][0], 275, 38, 48)
    text_s(c, 299, 92, SHOP[SEL][1], GOLD6, anchor="c")
    c.text(299, 104, "鯨道の旅装", GREY7, anchor="c")
    for j, (k, v) in enumerate(R.DETAIL):
        text_s(c, 230, 122 + j * 12, k, WHITE)
        text_s(c, 368, 122 + j * 12, v, WHITE, anchor="r")
    for j, ln in enumerate(R.FLAVOR):
        c.text(230, 160 + j * 10, ln, GREY7)
    c.item("bell_coin", 24, 194, 10)
    text_s(c, 37, 195, "5,000", WHITE)
    d_button(c, 258, 190, 56, "閉じる", "sub")
    d_button(c, 320, 190, 58, "買う 10", "main")
    c.save("D_shop.png")


def d_map():
    c = cv(0.62)
    d_title(c, "旅の地図")
    d_panel(c, 14, 22, 372, 196)
    c.rect(21, 29, 358, 156, BLACK)
    R.map_view(c, 22, 30, 356, 154, 2)
    bevel(c, 21, 29, 358, 156, (20, 20, 24), (110, 112, 122))
    text_s(c, 24, 195, "半径 250", WHITE)
    d_button(c, 236, 190, 22, "-", "sub")
    d_button(c, 262, 190, 22, "+", "sub")
    d_button(c, 300, 190, 78, "閉じる", "main")
    c.save("D_map.png")


def d_parts(c):
    c.im.paste(R.backdrop(0.62).crop((0, 0, GW * S, 64 * S)), (0, 0))
    d_panel(c, 2, 4, 396, 36)
    d_button(c, 8, 14, 40, "買う", "main")
    d_button(c, 54, 14, 40, "買う", "main", pressed=True)
    d_button(c, 100, 14, 40, "閉じる", "sub")
    d_button(c, 146, 14, 40, "買う", "off")
    d_toggle(c, 192, 14, ["買う", "売る"], 0, 34)
    d_slot(c, 268, 13, 18, True)
    c.item("whale_road_chestplate", 269, 14)
    text_s(c, 290, 18, "旅着", GOLD6)
    d_slot(c, 322, 13)
    c.item("whale_road_boots", 323, 14)
    c.item("bell_coin", 346, 18, 10)
    text_s(c, 358, 18, "300", WHITE)
    R.labels(c, [(28, "主の釦"), (74, "押した"), (120, "釦"), (166, "押せない"), (225, "つまみ"), (290, "選んだ品"), (331, "升"), (366, "数")], GREY7)


# ================================================================ E 冒険の盤
E_TINT = (14, 22, 16)
E_CELL = (24, 32, 28)
E_EDGE = (56, 66, 60)
E_LINE = (232, 228, 208)
E_GOLD = (242, 196, 124)


def e_backdrop():
    c = cv(0.9, E_TINT)
    # 周りを暗く (ぼかしの縁)
    v = Image.new("RGBA", (GW * S, GH * S), (0, 0, 0, 0))
    px = v.load()
    for yy in range(0, GH * S, 4):
        for xx in range(0, GW * S, 4):
            dx = (xx / (GW * S) - 0.5) * 2
            dy = (yy / (GH * S) - 0.5) * 2
            a = int(min(1, max(0, (dx * dx + dy * dy - 0.4))) * 150)
            for j in range(4):
                for i in range(4):
                    px[xx + i, yy + j] = (0, 0, 0, a)
    c.im.alpha_composite(v)
    return c


def e_cell(c, x, y, s, item=None, on=False):
    c.rect(x, y, s, s, E_CELL)
    if item is None:
        for k in range(-s, s, 4):
            for t in range(s):
                xx, yy = x + t, y + t + k
                if y <= yy < y + s:
                    c.dot(xx, yy, (30, 40, 34))
    c.frame(x, y, s, s, E_EDGE)
    if on:
        c.frame(x - 1, y - 1, s + 2, s + 2, E_LINE)
        c.frame(x, y, s, s, E_LINE)
    if item:
        c.item(item, x + (s - 16) / 2, y + (s - 16) / 2)


def e_tabs(c, on):
    icons = ["bell_coin", "whale_road_chestplate", "rock_whetstone", "mount_whistle", "whale_road_boots"]
    x0 = 200 - len(icons) * 20 / 2
    for i, it in enumerate(icons):
        x = x0 + i * 20 + 2
        c.item(it, x, 8)
        if i == on:
            c.hline(x - 1, 26, 18, E_LINE)


def e_button(c, x, y, w, label, kind="main", pressed=False, h=16):
    dy = 1 if pressed else 0
    lip = 0 if kind == "off" else (1 if pressed else 2)
    face = {"main": (120, 92, 44), "sub": (34, 44, 38), "off": (28, 34, 30)}[kind]
    edge = {"main": E_GOLD, "sub": E_LINE, "off": (70, 80, 74)}[kind]
    if lip:
        c.rect(x, y + h - 2, w, lip, (10, 12, 10))
    c.rect(x, y + dy, w, h - 2, face)
    c.frame(x, y + dy, w, h - 2, edge)
    c.frame(x + 1, y + dy + 1, w - 2, h - 4, edge if kind == "main" else face)
    col = WHITE if kind != "off" else (110, 118, 112)
    c.text(x + w / 2, y + dy + 3, label, col, anchor="c")


def e_shop():
    c = e_backdrop()
    c.text(18, 10, "鍛冶場の誂え", E_GOLD)
    e_tabs(c, 0)
    # 左: 店主
    face = Image.open(FACE).convert("RGBA").resize((64 * S, 64 * S), Image.NEAREST)
    c.im.alpha_composite(face, (30 * S, 46 * S))
    c.text(62, 116, "鍛冶屋のオド", E_LINE, anchor="c")
    c.text(22, 132, "鯨の骨は硬い。", (190, 196, 186))
    c.text(22, 144, "鉄で包めば、", (190, 196, 186))
    c.text(22, 156, "長く持つ。", (190, 196, 186))
    # 真ん中: 升の格子
    items = [s[0] for s in SHOP] + [None] * 6
    for i, it in enumerate(items):
        col, row = i % 4, i // 4
        e_cell(c, 128 + col * 32, 42 + row * 32, 28, it, i == SEL)
    # 右: 選んだ物
    c.item(SHOP[SEL][0], 300, 36, 48)
    c.text(324, 90, SHOP[SEL][1], E_GOLD, anchor="c")
    c.text(324, 102, "アンコモン ・ 鯨道の旅装", (150, 170, 156), anchor="c")
    for j, (k, v) in enumerate(R.DETAIL):
        c.text(270, 118 + j * 12, k, E_LINE)
        c.text(380, 118 + j * 12, v, E_LINE, anchor="r")
    c.hline(270, 155, 110, (60, 72, 64))
    c.item("bell_coin", 290, 164, 10)
    c.text(304, 164, "10", WHITE)
    e_button(c, 320, 160, 60, "買う", "main")
    c.item("bell_coin", 18, 206, 10)
    c.text(31, 207, "5,000", E_LINE)
    c.text(382, 207, "Esc 閉じる", (150, 170, 156), anchor="r")
    c.save("E_shop.png")


def e_map():
    c = e_backdrop()
    c.text(18, 10, "旅の地図", E_GOLD)
    e_tabs(c, 3)
    R.map_view(c, 18, 32, 264, 170, 2)
    c.frame(17, 31, 266, 172, E_EDGE)
    marks = [("bell_coin", "町・碑"), ("rock_whetstone", "見どころ"), ("mount_whistle", "祠・巨神"), ("whale_road_boots", "名のある敵")]
    for j, (it, s) in enumerate(marks):
        c.item(it, 296, 38 + j * 22, 12)
        c.text(314, 40 + j * 22, s, E_LINE)
    c.text(296, 140, "半径 250", (150, 170, 156))
    e_button(c, 296, 156, 22, "-", "sub")
    e_button(c, 324, 156, 22, "+", "sub")
    c.text(382, 207, "Esc 閉じる", (150, 170, 156), anchor="r")
    c.save("E_map.png")


def e_parts(c):
    c.im.paste(e_backdrop().im.crop((0, 0, GW * S, 64 * S)), (0, 0))
    e_button(c, 8, 14, 40, "買う", "main")
    e_button(c, 54, 14, 40, "買う", "main", pressed=True)
    e_button(c, 100, 14, 40, "やめる", "sub")
    e_button(c, 146, 14, 40, "買う", "off")
    for i, it in enumerate(["bell_coin", "whale_road_chestplate"]):
        c.item(it, 196 + i * 20, 14)
    c.hline(195, 32, 18, E_LINE)
    e_cell(c, 252, 8, 28, "whale_road_chestplate", True)
    e_cell(c, 290, 8, 28)
    c.item("bell_coin", 330, 18, 10)
    c.text(342, 18, "300", WHITE)
    R.labels(c, [(28, "主の釦"), (74, "押した"), (120, "釦"), (166, "押せない"), (215, "つまみ"), (266, "選んだ升"), (304, "空の升"), (352, "数")], (150, 170, 156))


# ================================================================ F 建てた台
INK = (59, 42, 20)
PAPER = (232, 224, 204)
PAPER_LO = (196, 184, 156)


def plank(c, x, y, w, h, base, seam):
    # 字を載せる板: 平らな色に木目の継ぎ目だけ (絵のままだと字が読めない)
    c.rect(x, y, w, h, base)
    for yy in range(4, int(h), 5):
        c.hline(x + 1, y + yy, w - 2, seam)
    for k, yy in enumerate(range(0, int(h), 5)):
        jx = x + ((k * 23) % max(8, int(w) - 8)) + 4
        c.vline(jx, y + yy, min(4, h - yy), seam)


def f_sign(c, x, y, w, h, text_=None):
    plank(c, x, y, w, h, (196, 158, 100), (168, 130, 78))
    notch_outline(c, x, y, w, h, (40, 28, 14))
    if text_:
        c.text(x + w / 2, y + (h - 8) / 2, text_, INK, anchor="c")


def f_button(c, x, y, w, label, kind="main", pressed=False, h=16):
    dy = 1 if pressed else 0
    lip = 0 if kind == "off" else (1 if pressed else 2)
    if lip:
        c.rect(x + 1, y + h - 2, w - 2, lip, (40, 26, 12))
    base, seam = {"main": ((200, 128, 72), (170, 100, 54)), "sub": ((196, 158, 100), (168, 130, 78)), "off": ((96, 84, 70), (86, 74, 60))}[kind]
    plank(c, x, y + dy, w, h - 2, base, seam)
    notch_outline(c, x, y + dy, w, h - 2, (30, 20, 10))
    c.hline(x + 1, y + dy + 1, w - 2, (255, 255, 255, 70))
    col = INK if kind != "off" else (90, 80, 70)
    c.text(x + w / 2, y + dy + 3, label, col, anchor="c")


def f_tag(c, x, y, s, on):
    # 梁から吊った布の旗 (つまみ。厚みなし)
    w = c.tw(s) + 10
    c.vline(x + w / 2, y - 4, 4, (90, 90, 96))
    col = (150, 60, 40) if on else (70, 62, 54)
    c.rect(x, y, w, 12, col)
    for i in range(int(w / 2)):
        c.dot(x + i, y + 12 + i * 4 // int(w), col)
        c.dot(x + w - 1 - i, y + 12 + i * 4 // int(w), col)
    c.text(x + w / 2, y + 2, s, PAPER if on else (190, 180, 164), anchor="c")


def f_stall(c, title):
    # 梁 (濃い樫)・柱 (剥いたトウヒ)・奥の壁 (暗いトウヒ)・台 (樫)
    tex(c, "spruce_planks", 28, 24, 344, 160, 0.32)
    tex(c, "dark_oak_planks", 12, 10, 376, 14, 0.9)
    tex(c, "stripped_spruce_log", 12, 24, 16, 194, 0.85)
    tex(c, "stripped_spruce_log", 372, 24, 16, 194, 0.85)
    tex(c, "oak_planks", 28, 184, 344, 34, 0.95)
    c.hline(28, 184, 344, (60, 40, 18))
    w = c.tw(title) + 24
    f_sign(c, 200 - w / 2, 3, w, 18, title)


def f_shop():
    c = cv(0.45)
    f_stall(c, "鍛冶場の誂え")
    f_tag(c, 36, 28, "買う", True)
    f_tag(c, 72, 28, "売る", False)
    # 左の窓: 店主
    face = Image.open(FACE).convert("RGBA").resize((40 * S, 40 * S), Image.NEAREST)
    tex(c, "stripped_spruce_log", 34, 48, 48, 48, 0.8)
    c.im.alpha_composite(face, (38 * S, 52 * S))
    c.rect(34, 100, 76, 40, PAPER)
    c.frame(34, 100, 76, 40, PAPER_LO)
    c.text(38, 104, "鯨の骨は", INK)
    c.text(38, 115, "硬い。鉄で", INK)
    c.text(38, 126, "包めば持つ。", INK)
    # 棚の品: 額縁の升と紙の値札
    for i, (it, nm, pr) in enumerate(SHOP):
        y = 48 + i * 22
        on = i == SEL
        tex(c, "birch_planks", 118, y, 20, 20, 1.0)
        c.rect(120, y + 2, 16, 16, (60, 44, 28))
        c.item(it, 120, y + 2)
        if on:
            c.frame(117, y - 1, 22, 22, (255, 220, 120))
        c.text(144, y + 6, nm, (255, 230, 170) if on else (236, 230, 214))
        c.rect(222, y + 4, 26, 12, PAPER)
        c.text(246, y + 6, str(pr), INK, anchor="r")
        c.item("bell_coin", 224, y + 5, 10)
    # 右: 吊った紙に選んだ品
    c.vline(300, 24, 8, (90, 90, 96))
    c.vline(352, 24, 8, (90, 90, 96))
    c.rect(262, 32, 104, 146, PAPER)
    c.frame(262, 32, 104, 146, PAPER_LO)
    c.item(SHOP[SEL][0], 290, 38, 48)
    c.text(314, 90, SHOP[SEL][1], (150, 60, 40), anchor="c")
    for j, (k, v) in enumerate(R.DETAIL):
        c.text(270, 106 + j * 12, k, INK)
        c.text(358, 106 + j * 12, v, INK, anchor="r")
    for j, ln in enumerate(R.FLAVOR):
        c.text(270, 146 + j * 10, ln, (110, 96, 74))
    # 台の上: 手持ちと看板の釦
    c.rect(32, 191, 52, 14, PAPER)
    c.item("bell_coin", 35, 193, 10)
    c.text(48, 194, "5,000", INK)
    f_button(c, 254, 190, 52, "閉じる", "sub")
    f_button(c, 312, 190, 56, "買う 10", "main")
    c.save("F_shop.png")


def f_map():
    c = cv(0.45)
    # 製図台の天板の額に地図を留める。四隅は鎖で吊る
    tex(c, "cartography_table_top", 12, 20, 376, 168, 0.9)
    tex(c, "dark_oak_planks", 12, 20, 376, 6, 0.7)
    c.rect(20, 28, 360, 152, PAPER)
    R.map_view(c, 22, 30, 356, 148, 2)
    for x in (24, 372):
        tex(c, "chain", x, 4, 4, 18, 1.0)
    w = c.tw("旅の地図") + 24
    f_sign(c, 200 - w / 2, 3, w, 18, "旅の地図")
    tex(c, "oak_planks", 12, 188, 376, 32, 0.95)
    c.rect(20, 196, 56, 14, PAPER)
    c.text(24, 199, "半径 250", INK)
    f_button(c, 236, 194, 22, "-", "sub")
    f_button(c, 262, 194, 22, "+", "sub")
    f_button(c, 300, 194, 72, "閉じる", "main")
    c.save("F_map.png")


def f_parts(c):
    c.im.paste(R.backdrop(0.45).crop((0, 0, GW * S, 64 * S)), (0, 0))
    tex(c, "oak_planks", 0, 4, GW, 36, 0.95)
    f_button(c, 8, 14, 40, "買う", "main")
    f_button(c, 54, 14, 40, "買う", "main", pressed=True)
    f_button(c, 100, 14, 40, "閉じる", "sub")
    f_button(c, 146, 14, 40, "買う", "off")
    f_tag(c, 192, 12, "買う", True)
    f_tag(c, 226, 12, "売る", False)
    tex(c, "birch_planks", 268, 12, 20, 20)
    c.rect(270, 14, 16, 16, (60, 44, 28))
    c.item("whale_road_chestplate", 270, 14)
    c.frame(267, 11, 22, 22, (255, 220, 120))
    c.rect(300, 16, 30, 12, PAPER)
    c.item("bell_coin", 302, 17, 10)
    c.text(328, 18, "300", INK, anchor="r")
    f_sign(c, 340, 12, 52, 18, "看板")
    R.labels(c, [(28, "主の釦"), (74, "押した"), (120, "釦"), (166, "押せない"), (220, "つまみ"), (278, "選んだ品"), (315, "値札"), (366, "題")], WHITE)


# ================================================================
def parts(name, draw):
    c = R.Cv(Image.new("RGB", (GW * S, 64 * S), (20, 22, 30)), F)
    draw(c)
    c.save(name)


def sheet():
    w, h = 800, 450
    out = Image.new("RGB", (w * 2 + 8, (h + 8) * 3), (8, 8, 10))
    for j, p in enumerate("DEF"):
        for i, n in enumerate(("shop", "map")):
            im = Image.open(os.path.join(OUT, "%s_%s.png" % (p, n)))
            out.paste(im.resize((w, h), Image.LANCZOS), (i * (w + 8), j * (h + 8)))
    out.save(os.path.join(OUT, "sheet.png"), optimize=True)


def main():
    global F, BLOCKS, FACE
    ap = argparse.ArgumentParser()
    ap.add_argument("--font", required=True)
    ap.add_argument("--blocks", required=True)
    ap.add_argument("--face", required=True)
    a = ap.parse_args()
    F = R.Font(a.font)
    R.F = F
    BLOCKS = a.blocks
    FACE = a.face
    d_shop()
    d_map()
    e_shop()
    e_map()
    f_shop()
    f_map()
    parts("D_parts.png", d_parts)
    parts("E_parts.png", e_parts)
    parts("F_parts.png", f_parts)
    sheet()
    print("wrote", OUT)


if __name__ == "__main__":
    main()
