# -*- coding: utf-8 -*-
# UI の組み方 3 案 (12/01 夜): α 帳場 / β 三つの柱 / γ 舞台と札。どれも 店・頼みの帳・地図 の 3 画面で描く。
# 見た目は場所で変える (店 = 木組み、頼み = 骨と鐘、地図 = 石碑)。部品の文法と、題・操作の帯・釦の場所は共通。
# 原則は docs/review/ui_rough_1201/DESIGN.md の 6 章。画素の道具は ui_px_kit、材料は ui_rough_1201c。
# python -I tools/rough/ui_rough_1202.py --font <フォルダ> --face <店主の顔>
import argparse
import os
import random
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ui_rough_1130 as R  # noqa: E402
import ui_px_kit as K  # noqa: E402
import ui_rough_1201c as C  # noqa: E402

S = R.S
GW, GH = R.GW, R.GH
OUT = os.path.join(R.ROOT, "docs/review/ui_rough_1202")
R.OUT = OUT
hx = C.hx
F = None
FACE = None

SHOP = R.SHOP
SEL = R.SEL
QUESTS = [("一章 岩鯨", None), ("雲の下の歌", "メイン"), ("師範の稽古", "サブ"), ("潮だまりの見回り", "日替わり"), ("熾の鼓動をもう一度", "週替わり"),
          ("二章 潮殻", None), ("足もとの鼓動", "メイン")]
QSEL = 1
LEGEND = [("bell_coin", "町・碑"), ("rock_whetstone", "見どころ"), ("mount_whistle", "祠・巨神"), ("whale_road_boots", "名のある敵"), ("whale_road_helmet", "巡り路")]


# ---------------------------------------------------------------- 皮 (場所ごとの見た目)
class Skin:
    def __init__(self, name, txt, soft, acc, main, sub, outline, wall_txt, wall_soft, sh=None):
        self.name = name
        self.txt, self.soft, self.acc = txt, soft, acc
        self.main, self.sub = main, sub
        self.outline = outline
        self.wall_txt, self.wall_soft = wall_txt, wall_soft
        self.sh = sh


WOOD = Skin("wood", C.H_INK, C.H_INK2, C.H_RED, C.H_GREEN, C.H_WOODBTN, K.OUTLINE, hx("FFE6B0"), hx("C8A880"), hx("2A1A0E"))
BONE = Skin("bone", C.G_TXT, C.G_SOFT, C.G_GOLD, C.TEAL, C.G_BONEBTN, K.OUTLINE, C.G_TXT, C.G_SOFT)
STONE = Skin("stone", C.I_TXT, C.I_SOFT, C.I_TEAL, C.I_CRYSTAL, C.I_STONEBTN, hx("0C0E14"), C.I_TXT, C.I_SOFT)


def outer(p, cv, sk, title, seed=3):
    # 外の額 (x 6..394, y 8..222)。中身は y 30..190、操作の帯は y 194..218
    if sk.name == "wood":
        p.rect(20, 26, 360, 168, C.SPRUCE[1])
        for x in range(20, 380, 12):
            p.vl(x, 26, 168, C.SPRUCE[3])
            p.vl(x + 1, 26, 168, C.SPRUCE[0])
            K.grain_v(p, x + 3, 26, 8, 168, C.SPRUCE, seed + x)
        for k in range(6):
            p.hl(20, 26 + k, 360, K.mix(hx("100A06"), C.SPRUCE[1], k / 6))
        C.h_post(p, 6, 22, 16, 176, seed + 1)
        C.h_post(p, 378, 22, 16, 176, seed + 2)
        C.h_beam(p, 2, 8, 396, 16, seed + 3)
        K.slab(p, 6, 22, 388, 5, [K.light(C.OAK[0], 0.1), C.OAK[0], C.OAK[1], C.OAK[3]], r=0)
        for x in range(20, 380, 40):
            K.bolt(p, x, 22, C.BRONZE)
        for x in (0, 388):
            K.slab(p, x, 6, 12, 20, C.BRONZE, r=2)
            K.bolt(p, x + 4, 13, C.BRONZE)
        K.slab(p, 2, 192, 396, 5, [K.light(C.OAK[0], 0.2), C.OAK[0], C.OAK[1], C.OAK[3]], r=0)
        C.h_beam(p, 6, 196, 388, 25, seed + 4)
    elif sk.name == "bone":
        K.vignette(p, 16, 20, 368, 200, C.NIGHT, hx("0E1220"), 12)
        K.dither_fill(p, 28, 32, 344, 150, C.NIGHT, hx("20283E"), 0.10)
        C.bone_run(p, 12, 15, 376, 10, True, seed)
        C.bone_run(p, 12, 214, 376, 10, True, seed + 1)
        C.bone_run(p, 11, 20, 196, 10, False, seed + 2)
        C.bone_run(p, 379, 20, 196, 10, False, seed + 3)
        for (x, y, fx, fy) in ((8, 12, False, False), (382, 12, True, False), (8, 211, False, True), (382, 211, True, True)):
            C.corner_plate(p, x, y, fx, fy)
        C.bone_run(p, 22, 191, 356, 5, True, seed + 9)
    else:
        K.vignette(p, 18, 22, 364, 194, C.SLATE, hx("0A0C12"), 12)
        rnd = random.Random(seed)
        for _ in range(140):
            p.dot(22 + rnd.randrange(356), 26 + rnd.randrange(186), hx("20242F"))
        C.stone_run(p, 8, 12, 384, 12, True, seed)
        C.stone_run(p, 8, 212, 384, 12, True, seed + 1)
        C.stone_run(p, 8, 23, 190, 12, False, seed + 2)
        C.stone_run(p, 380, 23, 190, 12, False, seed + 3)
        for x0, x1 in ((26, 140), (260, 374)):
            p.rect(x0, 14, x1 - x0, 9, hx("12141C"))
            x = x0 + 3
            while x < x1 - 6:
                g = rnd.choice(C.RUNES)
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    p.sprite(g, x + dx, 16 + dy, {"#": (63, 160, 144, 60)})
                p.sprite(g, x, 16, {"#": C.GLOW[1]})
                x += 8
        C.crystal(p, 2, 4)
        C.crystal(p, 391, 4, flip=True)
        C.crystal(p, 4, 208)
        C.crystal(p, 389, 208, flip=True)
        p.hl(20, 191, 360, hx("06070C"))
        p.hl(20, 192, 360, C.STONE[3])
    return plaque(p, cv, sk, title)


def plaque(p, cv, sk, title):
    w = int(cv.tw(title)) + 28
    x0 = 200 - w // 2
    if sk.name == "wood":
        p.vl(x0 + 8, 20, 6, hx("4A4E58"))
        p.vl(x0 + w - 9, 20, 6, hx("4A4E58"))
        K.slab(p, x0, 1, w, 19, [K.light(C.OAK[0], 0.3), hx("C29060"), hx("A87446"), C.OAK[3]], r=2)
        p.rect(x0 + 4, 4, w - 8, 13, hx("2A1A0E"))
        C.bell(p, x0 - 13, 5)
        C.bell(p, x0 + w + 3, 5)
        return (200, 6, title, hx("FFE6B0"), "c", hx("2A1A0E"))
    if sk.name == "bone":
        K.slab(p, x0, 6, w, 17, [hx("FFFFFF"), C.BONE[1], C.BONE[2], C.BONE[4]], r=2)
        p.rect(x0 + 3, 9, w - 6, 11, C.BONE[0])
        C.medallion(p, x0 - 9, 14, 9, C.BRONZE, C.BRONZE[2])
        C.bell(p, x0 - 14, 9)
        C.medallion(p, x0 + w + 8, 14, 9, C.BRONZE, C.BRONZE[2])
        C.bell(p, x0 + w + 3, 9)
        return (200, 10, title, hx("4A3320"), "c")
    K.slab(p, x0, 2, w, 18, [hx("B8BED0"), C.STONE[1], C.STONE[2], C.STONE[3]], r=1, outline=hx("0C0E14"))
    p.rect(x0 + 3, 5, w - 6, 12, hx("1A1D27"))
    return (200, 7, title, C.I_TEAL, "c", hx("0C2A26"))


def card(p, sk, x, y, w, h, seed=1):
    # 中の頁・札 (読む所の地)。木 = 紙、骨 = 細い骨の縁の夜の札、石 = 石の縁の石板
    if sk.name == "wood":
        C.h_paper(p, x, y, w, h, seed)
    elif sk.name == "bone":
        K.rounded(p, x, y, w, h, 2, K.OUTLINE)
        K.vignette(p, x + 1, y + 1, w - 2, h - 2, hx("161B2C"), hx("0C0F1A"), 5)
        C.bone_run(p, x + 1, y - 2, w - 2, 5, True, seed)
        C.bone_run(p, x + 1, y + h - 3, w - 2, 5, True, seed + 1)
    else:
        K.slab(p, x, y, w, h, [hx("4E5466"), hx("22252F"), hx("1C1F28"), hx("0E1016")], r=1, outline=hx("0C0E14"))
        p.hl(x + 2, y + 2, w - 4, hx("2C303C"))


def bar(p, cv, sk, left_text, hint, buttons):
    # 操作の帯 (どの画面も同じ): 左に手持ちや縮尺、真ん中に手引き、右に釦 (右端が決め)
    tx = []
    on_wall = sk.name == "wood"
    tc = sk.wall_txt if on_wall else sk.txt
    sc = sk.wall_soft if on_wall else sk.soft
    if left_text:
        icon, s = left_text
        tx.append((32 if icon else 24, 201, s, tc, "l", sk.sh if on_wall else None))
    if hint:
        tx.append((100, 201, hint, sc, "l", sk.sh if on_wall else None))
    x = 376
    for label, kind in reversed(buttons):
        w = max(22, int(cv.tw(label)) + 16)
        x -= w
        top = K.button(p, x, 194, w, 19, sk.main if kind == "main" else sk.sub, kind, outline=sk.outline)
        ink = (255, 255, 255) if kind == "main" else (hx("FFF0D8") if sk.name == "wood" else hx("4A3320") if sk.name == "bone" else C.I_TXT)
        shc = (sk.main[3] if kind == "main" else (C.OAK[3] if sk.name == "wood" else None))
        tx.append((x + w / 2, top + 4, label, ink, "c", shc))
        x -= 6
    return tx


def mark(p, sk, x, y):
    C.mark(p, x, y, sk.acc, sk.outline)


def slot(p, sk, x, y, s=18):
    if sk.name == "wood":
        K.well(p, x, y, s, s, hx("D9C49A"), hx("9C7E50"), hx("FFF6DC"))
    elif sk.name == "bone":
        K.well(p, x, y, s, s, hx("121628"), hx("080A14"), hx("3A4466"))
    else:
        K.well(p, x, y, s, s, hx("0E1018"), hx("06070C"), hx("444A5E"))


def dots(p, sk, x0, x1, y):
    col = C.PAPER[2] if sk.name == "wood" else hx("343C5A") if sk.name == "bone" else hx("2C303C")
    for x in range(x0, x1, 3):
        p.dot(x, y, col)


def tabs(p, sk, x, y, labels, on, tx):
    # つまみ: 字と、選んだものの下の線 (厚みなし)
    for i, s in enumerate(labels):
        cx = x + i * 34
        tx.append((cx, y, s, sk.acc if i == on else sk.soft, "c"))
        if i == on:
            p.hl(cx - 10, y + 10, 20, sk.acc)


def face(cv, x, y, size):
    im = Image.open(FACE).convert("RGBA").resize((size * S, size * S), Image.NEAREST)
    cv.im.alpha_composite(im, (int(x * S), int(y * S)))


def portrait(p, sk, x, y, s):
    # 顔の窓 (皮の材料の縁)
    if sk.name == "wood":
        K.slab(p, x - 3, y - 3, s + 6, s + 6, C.LOG, r=1)
    elif sk.name == "bone":
        K.slab(p, x - 3, y - 3, s + 6, s + 6, [hx("FFFFFF"), C.BONE[1], C.BONE[2], C.BONE[4]], r=1)
    else:
        K.slab(p, x - 3, y - 3, s + 6, s + 6, C.STONE, r=1, outline=hx("0C0E14"))
    p.rect(x, y, s, s, hx("2A2018"))


def chapter_emblem(p, cx, cy, r):
    # 章の紋: 銅の座に岩鯨の背の形
    C.medallion(p, cx, cy, r, C.BRONZE, hx("1C2236"))
    for i in range(-r + 4, r - 3):
        h = int((1 - (i / (r - 3)) ** 2) * (r * 0.45))
        p.vl(cx + i, cy + 3 - h, h + 1, hx("6E7486"))
        p.dot(cx + i, cy + 3 - h, hx("9AA0B2"))
    p.hl(cx - r + 4, cy + 4, 2 * r - 8, hx("3E8C80"))


def finish(cv, p, tx, its, name):
    p.onto(cv, S)
    for it in its:
        if it[0] == "face":
            face(cv, *it[1:])
        elif it[0] == "map":
            R.map_view(cv, *it[1:])
        else:
            cv.item(*it)
    for t in tx:
        x, y, s, col = t[:4]
        anchor = t[4] if len(t) > 4 else "l"
        sh = t[5] if len(t) > 5 else None
        cv.text(x, y, s, col, shadow=sh, anchor=anchor)
    cv.save(name)


def detail_lines(sk, x0, x1, y, tx):
    for j, (k, v) in enumerate(R.DETAIL):
        tx += [(x0, y + j * 11, k, sk.txt), (x1, y + j * 11, v, sk.txt, "r")]
    for j, ln in enumerate(R.FLAVOR):
        tx += [(x0, y + 36 + j * 10, ln, sk.soft)]


# ================================================================ α 帳場
def a_shop(sk=WOOD):
    cv = R.Cv(R.backdrop(0.72), F)
    p = K.P(GW, GH)
    tx = [outer(p, cv, sk, "鍛冶場の誂え")]
    its = []
    # 文脈の帯: 顔・名前・一言 (壁の上にじか)
    portrait(p, sk, 30, 32, 24)
    its.append(("face", 30, 32, 24))
    tx += [(62, 34, "鍛冶屋のオド", sk.wall_txt, "l", sk.sh), (62, 46, "「鯨の骨は硬い。鉄で包めば長く持つ」", sk.wall_soft, "l", sk.sh)]
    card(p, sk, 24, 64, 196, 124, 21)
    card(p, sk, 226, 64, 150, 124, 22)
    tabs(p, sk, 50, 70, ["買う", "売る"], 0, tx)
    for i, (it, nm, pr) in enumerate(SHOP[:5]):
        y = 86 + i * 20
        slot(p, sk, 32, y, 18)
        if i == SEL:
            mark(p, sk, 27, y + 5)
        if i < 4:
            dots(p, sk, 56, 212, y + 19)
        tx += [(56, y + 5, nm, sk.acc if i == SEL else sk.txt), (200, y + 5, str(pr), sk.txt, "r")]
        its.append((it, 33, y + 1, 16))
        its.append(("bell_coin", 202, y + 4, 10))
    its.append((SHOP[SEL][0], 278, 70, 32))
    tx += [(301, 105, SHOP[SEL][1], sk.acc, "c"), (301, 116, "鯨道の旅装", sk.soft, "c")]
    detail_lines(sk, 234, 368, 130, tx)
    tx += bar(p, cv, sk, ("coin", "5,000"), "Shift: 8 回ぶん", [("閉じる", "sub"), ("買う 10", "main")])
    its.append(("bell_coin", 20, 200, 10))
    finish(cv, p, tx, its, "a_shop.png")


def a_quest(sk=BONE):
    cv = R.Cv(R.backdrop(0.82), F)
    p = K.P(GW, GH)
    tx = [outer(p, cv, sk, "頼みの帳")]
    its = []
    chapter_emblem(p, 42, 44, 13)
    tx += [(62, 34, "一章 岩鯨の背", sk.acc), (62, 46, "語り部の頼みを 2 つ受けている", sk.soft)]
    card(p, sk, 24, 64, 150, 124, 31)
    card(p, sk, 180, 64, 196, 124, 32)
    tabs(p, sk, 46, 70, ["進行中", "済み"], 0, tx)
    y = 86
    for i, (nm, kind) in enumerate(QUESTS[:6]):
        if kind is None:
            tx.append((32, y + 2, nm, sk.soft))
            y += 13
            continue
        if i == QSEL:
            mark(p, sk, 27, y + 2)
        tx += [(40, y + 2, nm, sk.acc if i == QSEL else sk.txt), (168, y + 2, kind, sk.soft, "r")]
        y += 14
    tx += [(190, 72, "雲の下の歌", sk.acc), (370, 72, "メイン", sk.soft, "r"), (190, 86, "依頼: 語り部", sk.soft)]
    for j, ln in enumerate(["支度はととのった。鉄を着て、研いだ", "刃と盾を持っている。歌の主は、", "空を泳ぐ岩の鯨だという。"]):
        tx.append((190, 102 + j * 11, ln, sk.txt))
    tx += [(190, 140, "やること", sk.acc), (196, 152, "□ 歌に耳をすまし、岩鯨を探す", sk.txt), (190, 170, "報酬: 経験値 120、鐘銭 30", sk.soft)]
    tx += bar(p, cv, sk, None, "クリックで選ぶ ・ ホイールで送る", [("閉じる", "sub"), ("追跡する", "main")])
    finish(cv, p, tx, its, "a_quest.png")


def a_map(sk=STONE):
    cv = R.Cv(R.backdrop(0.84), F)
    p = K.P(GW, GH)
    tx = [outer(p, cv, sk, "旅の地図")]
    its = []
    tx += [(24, 32, "鯨見の町", sk.acc), (24, 44, "一章 岩鯨の背 ・ 昼", sk.soft)]
    card(p, sk, 22, 58, 262, 130, 41)
    card(p, sk, 290, 30, 88, 158, 42)
    its.append(("map", 25, 61, 256, 124, 2))
    tx.append((298, 36, "地図に出す", sk.acc))
    for j, (it, s) in enumerate(LEGEND):
        its.append((it, 298, 52 + j * 18, 12))
        tx.append((314, 54 + j * 18, s, sk.txt))
    tx += bar(p, cv, sk, (None, "半径 250"), None, [("-", "sub"), ("+", "sub"), ("閉じる", "main")])
    finish(cv, p, tx, its, "a_map.png")


# ================================================================ β 三つの柱
def b_shop(sk=WOOD):
    cv = R.Cv(R.backdrop(0.72), F)
    p = K.P(GW, GH)
    tx = [outer(p, cv, sk, "鍛冶場の誂え")]
    its = []
    # 左の柱: 顔・名前・一言・つまみ (縦)
    portrait(p, sk, 38, 36, 40)
    its.append(("face", 38, 36, 40))
    tx += [(58, 82, "鍛冶屋のオド", sk.wall_txt, "c", sk.sh), (24, 96, "「鯨の骨は硬い。", sk.wall_soft, "l", sk.sh), (24, 107, "鉄で包めば", sk.wall_soft, "l", sk.sh),
           (24, 118, "長く持つ」", sk.wall_soft, "l", sk.sh)]
    for j, (s, on) in enumerate((("買う", True), ("売る", False), ("買い戻す", False))):
        y = 136 + j * 16
        if on:
            mark(p, sk, 24, y + 1)
        tx.append((32, y, s, (hx("FFD080") if on else sk.wall_soft) if sk.name == "wood" else (sk.acc if on else sk.soft), "l", sk.sh))
    # 真ん中の柱: 品の升の格子
    card(p, sk, 100, 30, 154, 158, 51)
    for k in range(16):
        cx, cy = 108 + (k % 4) * 36, 38 + (k // 4) * 36
        slot(p, sk, cx, cy, 30)
        if k < len(SHOP):
            its.append((SHOP[k][0], cx + 7, cy + 7, 16))
            its.append(("bell_coin", cx + 2, cy + 19, 8))
            tx.append((cx + 28, cy + 21, str(SHOP[k][2]), sk.txt, "r"))
        if k == SEL:
            p.rect(cx - 1, cy - 1, 32, 1, sk.acc)
            p.rect(cx - 1, cy + 30, 32, 1, sk.acc)
            p.rect(cx - 1, cy - 1, 1, 32, sk.acc)
            p.rect(cx + 30, cy - 1, 1, 32, sk.acc)
    # 右の柱: 選んだ物と決め
    card(p, sk, 260, 30, 118, 158, 52)
    its.append((SHOP[SEL][0], 295, 36, 48))
    tx += [(319, 88, SHOP[SEL][1], sk.acc, "c"), (319, 99, "鯨道の旅装", sk.soft, "c")]
    for j, (k, v) in enumerate(R.DETAIL):
        tx += [(268, 113 + j * 11, k, sk.txt), (370, 113 + j * 11, v, sk.txt, "r")]
    tx += [(268, 149, "岩殻の肩当てを縫い", sk.soft), (268, 159, "つけた旅の装い。", sk.soft)]
    tx += bar(p, cv, sk, ("coin", "5,000"), "Shift: 8 回ぶん", [("閉じる", "sub"), ("買う 10", "main")])
    its.append(("bell_coin", 20, 200, 10))
    finish(cv, p, tx, its, "b_shop.png")


def b_quest(sk=BONE):
    cv = R.Cv(R.backdrop(0.82), F)
    p = K.P(GW, GH)
    tx = [outer(p, cv, sk, "頼みの帳")]
    its = []
    chapter_emblem(p, 58, 54, 22)
    tx += [(58, 82, "一章 岩鯨の背", sk.acc, "c"), (58, 94, "頼み 2 ・ 済み 5", sk.soft, "c")]
    for j, (s, on) in enumerate((("一章 岩鯨", True), ("二章 潮殻", False), ("三章 雷翼", False), ("日替わり", False), ("済み", False))):
        y = 112 + j * 15
        if on:
            mark(p, sk, 24, y + 1)
        tx.append((32, y, s, sk.acc if on else sk.soft))
    card(p, sk, 100, 30, 154, 158, 61)
    y = 38
    for i, (nm, kind) in enumerate(QUESTS[1:5], start=1):
        if i == QSEL:
            mark(p, sk, 104, y + 6)
        tx += [(112, y + 2, nm, sk.acc if i == QSEL else sk.txt), (112, y + 13, kind, sk.soft)]
        dots(p, sk, 110, 248, y + 25)
        y += 28
    card(p, sk, 260, 30, 118, 158, 62)
    tx += [(268, 38, "雲の下の歌", sk.acc), (268, 50, "依頼: 語り部", sk.soft)]
    for j, ln in enumerate(["支度はととのった。", "歌の主は、空を泳ぐ", "岩の鯨だという。"]):
        tx.append((268, 66 + j * 11, ln, sk.txt))
    tx += [(268, 106, "やること", sk.acc), (268, 118, "□ 歌に耳をすまし", sk.txt), (276, 129, "岩鯨を探す", sk.txt), (268, 148, "報酬", sk.acc), (268, 160, "経験値 120・鐘銭 30", sk.soft)]
    tx += bar(p, cv, sk, None, "クリックで選ぶ", [("閉じる", "sub"), ("追跡する", "main")])
    finish(cv, p, tx, its, "b_quest.png")


def b_map(sk=STONE):
    cv = R.Cv(R.backdrop(0.84), F)
    p = K.P(GW, GH)
    tx = [outer(p, cv, sk, "旅の地図")]
    its = []
    tx += [(24, 32, "鯨見の町", sk.acc), (24, 44, "一章 ・ 昼", sk.soft), (24, 62, "地図に出す", sk.acc)]
    for j, (it, s) in enumerate(LEGEND):
        its.append((it, 24, 76 + j * 18, 12))
        tx.append((40, 78 + j * 18, s, sk.txt))
    card(p, sk, 100, 30, 278, 158, 71)
    its.append(("map", 103, 33, 272, 152, 2))
    tx += bar(p, cv, sk, (None, "半径 250"), None, [("-", "sub"), ("+", "sub"), ("閉じる", "main")])
    finish(cv, p, tx, its, "b_map.png")


# ================================================================ γ 舞台と札
def c_shop(sk=WOOD):
    cv = R.Cv(R.backdrop(0.72), F)
    p = K.P(GW, GH)
    tx = [outer(p, cv, sk, "鍛冶場の誂え")]
    its = []
    # 舞台: 店主 (大きく) と一言、帳場の台の上に選んだ品と値段
    its.append(("face", 30, 40, 72))
    K.slab(p, 22, 148, 214, 8, [K.light(C.OAK[0], 0.2), C.OAK[0], C.OAK[1], C.OAK[3]], r=0)
    C.h_beam(p, 22, 155, 214, 34, 81)
    card(p, sk, 110, 36, 124, 48, 82)
    tx += [(118, 42, "鍛冶屋のオド", sk.acc), (118, 55, "鯨の骨は硬い。", sk.txt), (118, 66, "鉄で包めば長く持つ。", sk.txt)]
    its.append((SHOP[SEL][0], 140, 98, 48))
    tx += [(120, 160, SHOP[SEL][1], hx("FFE6B0"), "l", hx("2A1A0E")), (120, 172, "防御力 +7 ・ 必要 Lv 7", hx("E8C898"), "l", hx("2A1A0E"))]
    its.append(("bell_coin", 30, 162, 10))
    tx.append((42, 163, "10", hx("FFE6B0"), "l", hx("2A1A0E")))
    # 右の札: つまみと一覧 (選んだ行はその場で開く)
    card(p, sk, 242, 30, 136, 158, 83)
    tabs(p, sk, 262, 36, ["買う", "売る"], 0, tx)
    y = 52
    for i, (it, nm, pr) in enumerate(SHOP):
        on = i == SEL
        h = 30 if on else 18
        if on:
            mark(p, sk, 246, y + 5)
            p.rect(252, y + 18, 118, 1, C.PAPER[2])
        slot(p, sk, 252, y, 18)
        its.append((it, 253, y + 1, 16))
        tx += [(274, y + 5, nm, sk.acc if on else sk.txt), (366, y + 5, str(pr), sk.txt, "r")]
        if on:
            tx.append((274, y + 20, "岩殻の肩当ての旅着", sk.soft))
        y += h + 2
    tx += bar(p, cv, sk, ("coin", "5,000"), "Shift: 8 回ぶん", [("閉じる", "sub"), ("買う 10", "main")])
    its.append(("bell_coin", 20, 200, 10))
    finish(cv, p, tx, its, "c_shop.png")


def c_quest(sk=BONE):
    cv = R.Cv(R.backdrop(0.82), F)
    p = K.P(GW, GH)
    tx = [outer(p, cv, sk, "頼みの帳")]
    its = []
    # 舞台: 章の絵 (地図の一部を切って額に) と、選んだ頼みを大きく
    card(p, sk, 24, 32, 210, 74, 91)
    its.append(("map", 27, 35, 204, 68, 2))
    chapter_emblem(p, 42, 50, 13)
    tx += [(26, 112, "雲の下の歌", sk.acc), (26, 124, "メイン ・ 依頼: 語り部", sk.soft)]
    for j, ln in enumerate(["支度はととのった。歌の主は、", "空を泳ぐ岩の鯨だという。"]):
        tx.append((26, 140 + j * 11, ln, sk.txt))
    tx += [(26, 166, "□ 歌に耳をすまし、岩鯨を探す", sk.txt), (26, 178, "報酬: 経験値 120 ・ 鐘銭 30", sk.soft)]
    card(p, sk, 242, 30, 136, 158, 92)
    tabs(p, sk, 266, 36, ["進行中", "済み"], 0, tx)
    y = 54
    for i, (nm, kind) in enumerate(QUESTS):
        if kind is None:
            tx.append((250, y, nm, sk.soft))
            y += 13
            continue
        on = i == QSEL
        if on:
            mark(p, sk, 246, y + 2)
        tx += [(254, y, nm, sk.acc if on else sk.txt)]
        if on:
            tx.append((254, y + 11, "あと 1 段", sk.soft))
            y += 11
        y += 14
    tx += bar(p, cv, sk, None, "クリックで選ぶ", [("閉じる", "sub"), ("追跡する", "main")])
    finish(cv, p, tx, its, "c_quest.png")


def c_map(sk=STONE):
    cv = R.Cv(R.backdrop(0.84), F)
    p = K.P(GW, GH)
    tx = [outer(p, cv, sk, "旅の地図")]
    its = [("map", 21, 25, 358, 164, 2)]
    # 地図が舞台いっぱい。札は上に重ねる (左上に今いる所、右に選んだ場所)
    q = K.P(GW, GH)
    card(q, sk, 26, 30, 92, 34, 101)
    card(q, sk, 272, 30, 102, 92, 102)
    tx += [(32, 36, "鯨見の町", sk.acc), (32, 48, "一章 ・ 昼", sk.soft), (280, 36, "灯台の丘", sk.acc), (280, 48, "見どころ", sk.soft),
           (280, 62, "984 ブロック", sk.txt), (280, 74, "南西", sk.txt), (280, 92, "印を付ける", sk.soft)]
    tx += bar(p, cv, sk, (None, "半径 250"), None, [("-", "sub"), ("+", "sub"), ("閉じる", "main")])
    p.onto(cv, S)
    for it in its:
        R.map_view(cv, *it[1:])
    q.onto(cv, S)
    for t in tx:
        x, y, s, col = t[:4]
        cv.text(x, y, s, col, shadow=t[5] if len(t) > 5 else None, anchor=t[4] if len(t) > 4 else "l")
    cv.save("c_map.png")


def sheet():
    w, h = 640, 360
    out = Image.new("RGB", (w * 3 + 16, (h + 8) * 3), (8, 8, 10))
    for j, L in enumerate("abc"):
        for i, n in enumerate(("shop", "quest", "map")):
            im = Image.open(os.path.join(OUT, "%s_%s.png" % (L, n)))
            out.paste(im.resize((w, h), Image.LANCZOS), (i * (w + 8), j * (h + 8)))
    out.save(os.path.join(OUT, "sheet.png"), optimize=True)


def main():
    global F, FACE
    ap = argparse.ArgumentParser()
    ap.add_argument("--font", required=True)
    ap.add_argument("--face", required=True)
    a = ap.parse_args()
    F = R.Font(a.font)
    R.F = F
    C.F = F
    FACE = a.face
    os.makedirs(OUT, exist_ok=True)
    for fn in (a_shop, a_quest, a_map, b_shop, b_quest, b_map, c_shop, c_quest, c_map):
        fn()
    sheet()
    print("wrote", OUT)


if __name__ == "__main__":
    main()
