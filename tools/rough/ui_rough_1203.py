# -*- coding: utf-8 -*-
# 世界を隠さない組み方 3 案 (12/01 夜): W1 下の帯 / W2 横の札 / W3 小さな箱。店・頼みの帳・地図を、町の人の前の素の画面の上に描く。
# 原則は docs/review/ui_rough_1201/DESIGN.md の 7 章。背景は tools/shots/ui_world_bg.txt で撮る。
# python -I tools/rough/ui_rough_1203.py --font <フォルダ> --bg <背景のフォルダ>
import argparse
import os
import sys

from PIL import Image, ImageEnhance

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ui_rough_1130 as R  # noqa: E402
import ui_px_kit as K  # noqa: E402
import ui_rough_1201c as C  # noqa: E402
import ui_rough_1202 as L  # noqa: E402

S = R.S
GW, GH = R.GW, R.GH
OUT = os.path.join(R.ROOT, "docs/review/ui_rough_1203")
R.OUT = OUT
hx = C.hx
F = None
BG = None
SHOP = R.SHOP
SEL = R.SEL
QUESTS = L.QUESTS
QSEL = L.QSEL
WOOD, BONE, STONE = L.WOOD, L.BONE, L.STONE
WHITE = (255, 255, 255)


def world(name, dx=0, dark=1.0, bottom=0.0):
    # 背景: 撮った素の画面 (dx は GUI の画素で左右にずらす)。下ほど少し暗く (字のため)
    im = Image.open(os.path.join(BG, name + ".png")).convert("RGB").resize((GW * S, GH * S), Image.LANCZOS)
    if dark != 1.0:
        im = ImageEnhance.Brightness(im).enhance(dark)
    if dx:
        canvas = Image.new("RGB", im.size, (0, 0, 0))
        canvas.paste(im, (dx * S, 0))
        if dx < 0:
            canvas.paste(im.crop((im.width + dx * S - 1, 0, im.width, im.height)).resize((-dx * S, im.height)), (im.width + dx * S, 0))
        im = canvas
    cv = R.Cv(im, F)
    if bottom:
        g = Image.new("RGBA", (GW * S, GH * S), (0, 0, 0, 0))
        px = g.load()
        for y in range(GH * S):
            a = int(max(0, (y / (GH * S) - 0.45) / 0.55) * 255 * bottom)
            for x in range(0, GW * S):
                px[x, y] = (6, 8, 12, a)
        cv.im.alpha_composite(g)
    return cv


def say(tx, cx, y, name, line, acc=hx("FFE6B0")):
    # 店主の名前と台詞 (世界の上にじか。影つき)
    tx.append((cx, y, name, acc, "c", (20, 14, 8)))
    if line:
        tx.append((cx, y + 12, line, (240, 236, 226), "c", (16, 12, 8)))


def band_wood(p, x, y, w, h, seed=5):
    # 下の帯 (木組み): 上の縁は樫の梁、中は暗いトウヒの板
    p.rect(x, y + 6, w, h - 6, C.SPRUCE[1])
    for xx in range(x, x + w, 12):
        p.vl(xx, y + 6, h - 6, C.SPRUCE[3])
        p.vl(xx + 1, y + 6, h - 6, C.SPRUCE[0])
        K.grain_v(p, xx + 3, y + 6, 8, h - 6, C.SPRUCE, seed + xx)
    C.h_beam(p, x - 4, y, w + 8, 8, seed + 1)
    for xx in (x - 6, x + w - 6):
        K.slab(p, xx, y - 2, 12, 12, C.BRONZE, r=2)
        K.bolt(p, xx + 4, y + 2, C.BRONZE)


def band_dark(p, sk, x, y, w, h, seed=7):
    # 下の帯 (骨・石): 夜の布 / 石板。上の縁に骨 / 石の帯
    if sk.name == "bone":
        K.vignette(p, x, y + 4, w, h - 4, C.NIGHT, hx("0E1220"), 6)
        C.bone_run(p, x - 2, y, w + 4, 8, True, seed)
    else:
        K.vignette(p, x, y + 4, w, h - 4, C.SLATE, hx("0A0C12"), 6)
        C.stone_run(p, x - 4, y, w + 8, 9, True, seed)


def buttons(p, cv, sk, right, y, items, tx):
    x = right
    for label, kind in reversed(items):
        w = max(22, int(cv.tw(label)) + 16)
        x -= w
        top = K.button(p, x, y, w, 19, sk.main if kind == "main" else sk.sub, kind, outline=sk.outline)
        ink = WHITE if kind == "main" else (hx("FFF0D8") if sk.name == "wood" else hx("4A3320") if sk.name == "bone" else C.I_TXT)
        shc = sk.main[3] if kind == "main" else (C.OAK[3] if sk.name == "wood" else None)
        tx.append((x + w / 2, top + 4, label, ink, "c", shc))
        x -= 6


def finish(cv, p, tx, its, name):
    p.onto(cv, S)
    for it in its:
        if it[0] == "map":
            R.map_view(cv, *it[1:])
        else:
            cv.item(*it)
    for t in tx:
        x, y, s, col = t[:4]
        cv.text(x, y, s, col, shadow=t[5] if len(t) > 5 else None, anchor=t[4] if len(t) > 4 else "l")
    cv.save(name)


LIGHT = hx("ECE0C4")
LIGHT_SOFT = hx("B8A888")
GOLD = hx("FFD080")


# ================================================================ W1 下の帯
def w1_shop():
    cv = world("bg_hutkeeper", bottom=0.6)
    p = K.P(GW, GH)
    tx, its = [], []
    say(tx, 200, 16, "山小屋の番の店", "「峠を越えるなら、支度はここで」")
    band_wood(p, 10, 148, 380, 74)
    # 帯の左上: つまみ (梁の上に字)
    for i, (s, on) in enumerate((("買う", True), ("売る", False), ("買い戻す", False))):
        x = 26 + i * 38
        tx.append((x, 160, s, GOLD if on else LIGHT_SOFT, "l", C.OAK[3]))
        if on:
            p.hl(x - 1, 170, int(cv.tw(s)) + 2, GOLD)
    # 品の升を横一列 (選んだ升は大きく、浮かない。縁が金)
    x = 22
    for i, (it, nm, pr) in enumerate(SHOP):
        on = i == SEL
        s = 28 if on else 22
        y = 176 if on else 179
        K.well(p, x, y, s, s, hx("1A1410"), hx("0C0806"), hx("5A4630"))
        if on:
            p.rect(x - 1, y - 1, s + 2, 1, GOLD)
            p.rect(x - 1, y + s, s + 2, 1, GOLD)
            p.rect(x - 1, y - 1, 1, s + 2, GOLD)
            p.rect(x + s, y - 1, 1, s + 2, GOLD)
        its.append((it, x + (s - 16) // 2, y + (s - 16) // 2, 16))
        tx.append((x + s - 1, y + s - 8, str(pr), WHITE, "r", (0, 0, 0)))
        x += s + 4
    tx += [(30, 209, "◀ ▶ で送る ・ Shift: 8 回ぶん", LIGHT_SOFT, "l")]
    # 右: 選んだ品
    p.vl(214, 160, 56, C.SPRUCE[3])
    tx += [(222, 160, SHOP[SEL][1], GOLD, "l", C.OAK[3]), (222, 172, "防御力 +7 ・ 必要 Lv 7", LIGHT, "l"), (222, 183, "岩殻の肩当てを縫いつけた旅の装い", LIGHT_SOFT, "l")]
    its.append(("bell_coin", 222, 198, 10))
    tx.append((235, 199, "10", WHITE, "l", (0, 0, 0)))
    its.append(("bell_coin", 352, 140, 10))
    tx.append((364, 141, "5,000", WHITE, "l", (0, 0, 0)))
    buttons(p, cv, WOOD, 384, 194, [("出る", "sub"), ("買う", "main")], tx)
    finish(cv, p, tx, its, "w1_shop.png")


def w1_quest():
    cv = world("bg_elder", bottom=0.7)
    p = K.P(GW, GH)
    tx, its = [], []
    say(tx, 200, 14, "頼みの帳", "一章 岩鯨の背 ・ 頼み 2")
    band_dark(p, BONE, 10, 120, 380, 102)
    tx += [(26, 130, "進行中", C.G_GOLD), (66, 130, "済み", C.G_SOFT)]
    p.hl(25, 140, 26, C.G_GOLD)
    y = 146
    for i, (nm, kind) in enumerate(QUESTS[1:6], start=1):
        if kind is None:
            continue
        on = i == QSEL
        if on:
            L.mark(p, BONE, 20, y + 1)
        tx += [(28, y, nm, C.G_GOLD if on else C.G_TXT), (150, y, kind, C.G_SOFT, "r")]
        y += 13
    C.bone_run(p, 158, 128, 88, 4, False, 3)
    tx += [(168, 130, "雲の下の歌", C.G_GOLD), (168, 142, "依頼: 語り部 ・ メイン", C.G_SOFT), (168, 156, "支度はととのった。歌の主は、空を泳ぐ", C.G_TXT),
           (168, 167, "岩の鯨だという。", C.G_TXT), (168, 182, "□ 歌に耳をすまし、岩鯨を探す", C.G_TXT), (168, 197, "報酬: 経験値 120 ・ 鐘銭 30", C.G_SOFT)]
    buttons(p, cv, BONE, 384, 197, [("閉じる", "sub"), ("追跡する", "main")], tx)
    finish(cv, p, tx, its, "w1_quest.png")


def w1_map():
    cv = world("bg_keeper", dark=0.5)
    p = K.P(GW, GH)
    tx, its = [], [("map", 0, 0, 400, 172, 2)]
    say(tx, 200, 6, "旅の地図", None, C.I_TEAL)
    band_dark(p, STONE, 10, 170, 380, 52)
    for i, (it, s) in enumerate(L.LEGEND):
        x = 22 + i * 62
        its.append((it, x, 184, 12))
        tx.append((x + 15, 186, s, C.I_TXT))
    tx += [(22, 204, "半径 250 ・ 鯨見の町", C.I_SOFT)]
    buttons(p, cv, STONE, 384, 199, [("-", "sub"), ("+", "sub"), ("閉じる", "main")], tx)
    p2 = p
    cv2 = cv
    # 地図を先に敷く (帯は上に)
    R.map_view(cv2, 0, 0, 400, 174, 2)
    p2.onto(cv2, S)
    for it in its[1:]:
        cv2.item(*it)
    for t in tx:
        x, y, s, col = t[:4]
        cv2.text(x, y, s, col, shadow=t[5] if len(t) > 5 else None, anchor=t[4] if len(t) > 4 else "l")
    cv2.save("w1_map.png")


# ================================================================ W2 横の札
def w2_card(p, sk, seed):
    L.card(p, sk, 238, 8, 152, 210, seed)


def w2_shop():
    cv = world("bg_hutkeeper", dx=-80)
    p = K.P(GW, GH)
    tx, its = [], []
    say(tx, 120, 18, "山小屋の番", "「峠を越えるなら、支度はここで」")
    w2_card(p, WOOD, 11)
    tx.append((314, 16, "山小屋の店", WOOD.acc, "c"))
    L.tabs(p, WOOD, 266, 30, ["買う", "売る"], 0, tx)
    y = 46
    for i, (it, nm, pr) in enumerate(SHOP):
        on = i == SEL
        if on:
            L.mark(p, WOOD, 242, y + 5)
        L.slot(p, WOOD, 248, y, 18)
        its.append((it, 249, y + 1, 16))
        tx += [(270, y + 5, nm, WOOD.acc if on else WOOD.txt), (370, y + 5, str(pr), WOOD.txt, "r")]
        its.append(("bell_coin", 372, y + 4, 10))
        if on:
            tx += [(270, y + 17, "防御力 +7 ・ 必要 Lv 7", WOOD.soft)]
            y += 12
        if i < len(SHOP) - 1:
            L.dots(p, WOOD, 248, 382, y + 20)
        y += 22
    p.hl(246, 186, 136, C.PAPER[2])
    its.append(("bell_coin", 248, 196, 10))
    tx.append((261, 197, "5,000", WOOD.txt))
    buttons(p, cv, WOOD, 382, 192, [("出る", "sub"), ("買う", "main")], tx)
    finish(cv, p, tx, its, "w2_shop.png")


def w2_quest():
    cv = world("bg_elder", dx=-215)
    p = K.P(GW, GH)
    tx, its = [], []
    say(tx, 120, 18, "風待の里の長", "「岩鯨のことなら、語り部に聞け」")
    w2_card(p, BONE, 21)
    tx.append((314, 16, "頼みの帳", BONE.acc, "c"))
    L.tabs(p, BONE, 266, 30, ["進行中", "済み"], 0, tx)
    y = 46
    for i, (nm, kind) in enumerate(QUESTS[:5]):
        if kind is None:
            tx.append((246, y, nm, BONE.soft))
            y += 12
            continue
        on = i == QSEL
        if on:
            L.mark(p, BONE, 242, y + 1)
        tx += [(252, y, nm, BONE.acc if on else BONE.txt), (382, y, kind, BONE.soft, "r")]
        y += 13
    C.bone_run(p, 244, y + 2, 140, 4, True, 9)
    y += 10
    for j, ln in enumerate(["雲の下の歌 ・ 依頼: 語り部", "支度はととのった。歌の主は", "空を泳ぐ岩の鯨だという。", "□ 歌に耳をすまし、岩鯨を探す", "報酬: 経験値 120 ・ 鐘銭 30"]):
        tx.append((246, y + j * 12, ln, BONE.acc if j == 0 else BONE.soft if j == 4 else BONE.txt))
    buttons(p, cv, BONE, 382, 192, [("閉じる", "sub"), ("追跡する", "main")], tx)
    finish(cv, p, tx, its, "w2_quest.png")


def w2_map():
    cv = world("bg_keeper", dark=0.45)
    p = K.P(GW, GH)
    tx, its = [], []
    L.card(p, STONE, 8, 8, 226, 210, 31)
    w2_card(p, STONE, 32)
    tx.append((314, 16, "旅の地図", STONE.acc, "c"))
    tx += [(246, 32, "鯨見の町", STONE.acc), (246, 44, "一章 ・ 昼", STONE.soft), (246, 62, "地図に出す", STONE.acc)]
    for j, (it, s) in enumerate(L.LEGEND):
        its.append((it, 246, 76 + j * 17, 12))
        tx.append((262, 78 + j * 17, s, STONE.txt))
    tx += [(246, 170, "半径 250", STONE.soft)]
    buttons(p, cv, STONE, 382, 192, [("-", "sub"), ("+", "sub"), ("閉じる", "main")], tx)
    p.onto(cv, S)
    R.map_view(cv, 11, 11, 220, 204, 2)
    for it in its:
        cv.item(*it)
    for t in tx:
        x, y, s, col = t[:4]
        cv.text(x, y, s, col, shadow=t[5] if len(t) > 5 else None, anchor=t[4] if len(t) > 4 else "l")
    cv.save("w2_map.png")


# ================================================================ W3 小さな箱
def box(p, sk, x, y, w, h, seed):
    if sk.name == "wood":
        K.slab(p, x, y, w, h, C.OAK, r=2)
        K.grain_h(p, x + 2, y + 2, w - 4, 4, C.OAK, seed)
        C.h_paper(p, x + 5, y + 6, w - 10, h - 11, seed)
    elif sk.name == "bone":
        K.rounded(p, x, y, w, h, 2, K.OUTLINE)
        K.vignette(p, x + 1, y + 1, w - 2, h - 2, hx("161B2C"), hx("0C0F1A"), 5)
        C.bone_run(p, x, y - 3, w, 8, True, seed)
        C.bone_run(p, x, y + h - 5, w, 8, True, seed + 1)
    else:
        L.card(p, STONE, x, y, w, h, seed)


def tab_title(p, cv, sk, x, y, title, tx):
    w = int(cv.tw(title)) + 14
    col = {"wood": [K.light(C.OAK[0], 0.2), C.OAK[0], C.OAK[1], C.OAK[3]], "bone": [hx("FFFFFF"), C.BONE[1], C.BONE[2], C.BONE[4]], "stone": C.STONE}[sk.name]
    K.slab(p, x, y, w, 14, col, r=1, outline=sk.outline)
    ink = {"wood": hx("FFF0D8"), "bone": hx("4A3320"), "stone": C.I_TXT}[sk.name]
    tx.append((x + w / 2, y + 3, title, ink, "c", C.OAK[3] if sk.name == "wood" else None))


def w3_shop():
    cv = world("bg_hutkeeper")
    p = K.P(GW, GH)
    tx, its = [], []
    say(tx, 200, 10, "", None)
    box(p, WOOD, 70, 100, 260, 118, 41)
    tab_title(p, cv, WOOD, 78, 88, "山小屋の番 ・ 店", tx)
    # 左: 取引の行 (村人の取引と同じ: 値段 → 品)
    y = 110
    for i, (it, nm, pr) in enumerate(SHOP[:5]):
        on = i == SEL
        if on:
            L.mark(p, WOOD, 78, y + 5)
            p.rect(84, y - 1, 92, 20, hx("E4CC98"))
        its += [("bell_coin", 88, y + 4, 10), (it, 150, y + 1, 16)]
        tx += [(100, y + 5, str(pr), WOOD.txt), (124, y + 5, "→", WOOD.soft)]
        y += 20
    # 右: 選んだ品の升と説明
    L.slot(p, WOOD, 184, 112, 26)
    its.append((SHOP[SEL][0], 189, 117, 16))
    tx += [(216, 113, SHOP[SEL][1], WOOD.acc), (216, 125, "鯨道の旅装", WOOD.soft), (186, 144, "防御力 +7 ・ 必要 Lv 7", WOOD.txt), (186, 156, "岩殻の肩当てを縫いつけた", WOOD.soft),
           (186, 167, "旅の装い。", WOOD.soft)]
    its.append(("bell_coin", 186, 191, 10))
    tx.append((199, 192, "5,000", WOOD.txt))
    buttons(p, cv, WOOD, 320, 186, [("出る", "sub"), ("買う", "main")], tx)
    finish(cv, p, tx, its, "w3_shop.png")


def w3_quest():
    cv = world("bg_elder")
    p = K.P(GW, GH)
    tx, its = [], []
    box(p, BONE, 50, 92, 300, 126, 51)
    tab_title(p, cv, BONE, 60, 80, "頼みの帳 ・ 一章 岩鯨の背", tx)
    y = 104
    for i, (nm, kind) in enumerate(QUESTS[1:6], start=1):
        if kind is None:
            continue
        on = i == QSEL
        if on:
            L.mark(p, BONE, 58, y + 1)
        tx += [(66, y, nm, BONE.acc if on else BONE.txt)]
        y += 14
    C.bone_run(p, 158, 100, 108, 4, False, 7)
    for j, ln in enumerate(["雲の下の歌 ・ 依頼: 語り部", "支度はととのった。歌の主は、", "空を泳ぐ岩の鯨だという。", "□ 歌に耳をすまし、岩鯨を探す", "報酬: 経験値 120 ・ 鐘銭 30"]):
        tx.append((170, 104 + j * 13, ln, BONE.acc if j == 0 else BONE.soft if j == 4 else BONE.txt))
    buttons(p, cv, BONE, 340, 190, [("閉じる", "sub"), ("追跡する", "main")], tx)
    finish(cv, p, tx, its, "w3_quest.png")


def w3_map():
    cv = world("bg_keeper", dark=0.7)
    p = K.P(GW, GH)
    tx, its = [], []
    L.card(p, STONE, 40, 30, 320, 188, 61)
    tab_title(p, cv, STONE, 50, 18, "旅の地図", tx)
    buttons(p, cv, STONE, 350, 192, [("-", "sub"), ("+", "sub"), ("閉じる", "main")], tx)
    tx.append((50, 198, "半径 250 ・ 鯨見の町", STONE.soft))
    p.onto(cv, S)
    R.map_view(cv, 44, 34, 312, 152, 2)
    for t in tx:
        x, y, s, col = t[:4]
        cv.text(x, y, s, col, shadow=t[5] if len(t) > 5 else None, anchor=t[4] if len(t) > 4 else "l")
    cv.save("w3_map.png")


def sheet():
    w, h = 640, 360
    out = Image.new("RGB", (w * 3 + 16, (h + 8) * 3), (8, 8, 10))
    for j, Lr in enumerate(("w1", "w2", "w3")):
        for i, n in enumerate(("shop", "quest", "map")):
            im = Image.open(os.path.join(OUT, "%s_%s.png" % (Lr, n)))
            out.paste(im.resize((w, h), Image.LANCZOS), (i * (w + 8), j * (h + 8)))
    out.save(os.path.join(OUT, "sheet.png"), optimize=True)


def main():
    global F, BG
    ap = argparse.ArgumentParser()
    ap.add_argument("--font", required=True)
    ap.add_argument("--bg", required=True)
    a = ap.parse_args()
    F = R.Font(a.font)
    R.F = F
    BG = a.bg
    os.makedirs(OUT, exist_ok=True)
    for fn in (w1_shop, w1_quest, w1_map, w2_shop, w2_quest, w2_map, w3_shop, w3_quest, w3_map):
        fn()
    sheet()
    print("wrote", OUT)


if __name__ == "__main__":
    main()
