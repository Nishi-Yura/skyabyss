# -*- coding: utf-8 -*-
# W1「下の箱」の清書の絵 (12/01)。会話 → 店をひと続きで、本物の鍛冶場の中身で描く。昼・明るい浜・夜の背景で読みやすさを見る。
# 決まりは docs/review/ui_w1/W1.md。背景は tools/shots/ui_world_bg.txt。
# python -I tools/rough/ui_w1.py --font <フォルダ> --bg <背景のフォルダ> --face <顔の絵>
import argparse
import os
import sys

from PIL import Image, ImageEnhance

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ui_rough_1130 as R  # noqa: E402
import ui_px_kit as K  # noqa: E402
import ui_rough_1201c as C  # noqa: E402

S = R.S
GW, GH = R.GW, R.GH
OUT = os.path.join(R.ROOT, "docs/review/ui_w1")
R.OUT = OUT
hx = C.hx
F = None
BG = None
FACE = None

# 色 (世界の色。字は 3 つ + 意味の赤)
NIGHT = hx("141824")
EDGE = hx("07080C")
CU_HI, CU, CU_LO, CU_DD = hx("F2C47C"), hx("C48A44"), hx("83502A"), hx("4C2C1A")
TXT = hx("ECE6D6")
SOFT = hx("A9ABB8")
GOLD = hx("F2C47C")
LACK = hx("F0607A")
WELL = hx("0C0F18")
MAIN = [hx("FFE3A8"), hx("D09A52"), hx("A06A32"), hx("4C2C1A")]
SUB = [hx("4A5270"), hx("2C3246"), hx("222738"), hx("10131C")]

GOODS = [  # 本物の鍛冶場 (smithy.json の最初の 8 品と 2 章の品)
    ("rock_whetstone", "岩の砥石", 2, 3, [("rock_shell_scrap", 2, True), ("bone_chip", 1, True)], "使うと 20 分、刃が研がれる（攻撃 +15）", None),
    ("stone_whale_call", "岩鯨の呼び笛", 1, 3, [("stone_whale_core", 1, False), ("stone_whale_shard", 1, True)], "吹くと岩鯨の子が来る", None),
    ("whale_road_boots", "鯨道の旅靴", 1, 2, [("rock_shell_scrap", 2, True), ("bone_chip", 2, True)], "防具 ・ 防御力 +2 ・ 必要 Lv 5", None),
    ("whale_road_chestplate", "鯨道の旅着", 1, 10, [("rock_shell_scrap", 5, False)], "防具 ・ 防御力 +7 ・ 必要 Lv 7", None),
    ("whale_road_helmet", "鯨道の旅帽", 1, 8, [("rock_shell_scrap", 3, True)], "防具 ・ 防御力 +3 ・ 必要 Lv 6", None),
    ("whale_road_leggings", "鯨道の脚当て", 1, 15, [("rock_shell_scrap", 2, True)], "防具 ・ 防御力 +5 ・ 必要 Lv 7", None),
    ("salt_whetstone", "？？？", 2, 4, [], "2 章から", "lock"),
    ("tide_hourglass", "？？？", 1, 5, [], "2 章から", "lock"),
]
SEL = 3
# 会話と店で同じ箱 (窓の下端に固定。GUI の画素)
BOX = (50, 132, 300, 88)


def world(name, bright=1.0, night=False):
    im = Image.open(os.path.join(BG, name + ".png")).convert("RGB").resize((GW * S, GH * S), Image.LANCZOS)
    if night:
        im = ImageEnhance.Brightness(im).enhance(0.32)
        tint = Image.new("RGB", im.size, (20, 30, 70))
        im = Image.blend(im, tint, 0.28)
    elif bright != 1.0:
        im = ImageEnhance.Brightness(im).enhance(bright)
    return R.Cv(im, F)


def outlined(cv, x, y, s, col, k=1, anchor="l", ol=(12, 10, 8)):
    # 縁取りの字 (世界の上にじかに書く字。8 方向に暗い縁)
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, -1), (-1, 1), (1, 1)):
        cv.text(x + dx * 0.5 * k, y + dy * 0.5 * k, s, ol, k=k, anchor=anchor)
    cv.text(x, y, s, col, k=k, anchor=anchor)


def frame(p, x, y, w, h, place="town"):
    # 下の箱: 外の暗い線・銅の縁 2 画素 (上と左が明るい)・内の暗い線・夜の石の地 (透かさない)。
    # 場所の印は上の二隅だけ (町 = 樫の留め木と銅の鋲、巨神 = 骨の節、淵 = 石と結晶)
    K.rounded(p, x, y, w, h, 2, EDGE)
    K.rounded(p, x + 1, y + 1, w - 2, h - 2, 1, CU)
    p.hl(x + 2, y + 1, w - 4, CU_HI)
    p.vl(x + 1, y + 2, h - 4, CU_HI)
    p.hl(x + 2, y + h - 2, w - 4, CU_LO)
    p.vl(x + w - 2, y + 2, h - 4, CU_LO)
    p.rect(x + 2, y + 2, w - 4, h - 4, EDGE)
    p.rect(x + 3, y + 3, w - 6, h - 6, NIGHT)
    p.hl(x + 3, y + 3, w - 6, hx("1E2334"))
    if place == "town":
        for cx in (x - 3, x + w - 9):
            K.slab(p, cx, y - 3, 12, 9, [hx("C29060"), C.OAK[0], C.OAK[1], C.OAK[3]], r=1)
            K.bolt(p, cx + 4, y - 1, C.BRONZE)


def well(p, x, y, s, on=False):
    K.well(p, x, y, s, s, WELL, hx("05060A"), hx("2E3448"))
    if on:
        for (a, b, ww, hh) in ((x - 1, y - 1, s + 2, 1), (x - 1, y + s, s + 2, 1), (x - 1, y - 1, 1, s + 2), (x + s, y - 1, 1, s + 2)):
            p.rect(a, b, ww, hh, GOLD)


def arrow_btn(p, x, y, left, pressed=False):
    t = K.button(p, x, y, 13, 18, SUB, "sub", pressed=pressed, outline=EDGE)
    rows = [".#", "##", ".#"] if left else ["#.", "##", "#."]
    rows = ["..#", ".##", "###", ".##", "..#"] if left else ["#..", "##.", "###", "##.", "#.."]
    p.sprite(rows, x + 5, t + 4, {"#": TXT})


def button(p, cv, x, y, w, label, main, tx):
    t = K.button(p, x, y, w, 19, MAIN if main else SUB, "main" if main else "sub", outline=EDGE)
    tx.append((x + w / 2, t + 4, label, hx("2A1808") if main else TXT, "c"))


def purse(p, cv, coins, tx, its):
    w = int(cv.tw(coins)) + 26
    x = 392 - w
    frame(p, x, 6, w, 15, place=None)
    its.append(("bell_coin", x + 5, 9, 10))
    tx.append((x + 18, 10, coins, TXT))


def header(cv, name, quote):
    outlined(cv, 200, 8, name, GOLD, k=2, anchor="c")
    if quote:
        outlined(cv, 200, 30, "「" + quote + "」", TXT, anchor="c")


def finish(cv, p, tx, its, name):
    p.onto(cv, S)
    for it in its:
        cv.item(*it)
    for t in tx:
        x, y, s, col = t[:4]
        cv.text(x, y, s, col, shadow=t[5] if len(t) > 5 else None, anchor=t[4] if len(t) > 4 else "l")
    cv.save(name)


# ---------------------------------------------------------------- 会話
def talk(bg="bg_hutkeeper", name="w1_talk.png"):
    cv = world(bg)
    p = K.P(GW, GH)
    tx, its = [], []
    X, Y, W, H = BOX
    frame(p, X, Y, W, H)
    # 顔の窓 (左) と名前の札 (上の縁に掛ける)
    well(p, X + 8, Y + 10, 46)
    tx += [(X + 62, Y + 9, "峠を越えるのか。……なら、その前に", TXT), (X + 62, Y + 22, "わしの小屋で支度をしていけ。", TXT)]
    # 選択肢: 行 (地を塗らない)。選んだ行は左の印と金の字
    opts = [("品を見る", True), ("ここは何をするところ？", False), ("また来る", False)]
    for i, (s, on) in enumerate(opts):
        y = Y + 40 + i * 12
        if on:
            p.sprite(["#..", "##.", "###", "##.", "#.."], X + 62, y + 1, {"#": GOLD})
        tx.append((X + 70, y, "%d. %s" % (i + 1, s), GOLD if on else TXT))
    p.hl(X + 60, Y + 37, W - 70, hx("2A3044"))
    header(cv, "山小屋の番", None)
    p.onto(cv, S)
    face = Image.open(FACE).convert("RGBA").resize((44 * S, 44 * S), Image.NEAREST)
    cv.im.alpha_composite(face, ((X + 9) * S, (Y + 11) * S))
    for t in tx:
        x, y, s, col = t[:4]
        cv.text(x, y, s, col, anchor=t[4] if len(t) > 4 else "l")
    cv.save(name)


# ---------------------------------------------------------------- 店
def shop(bg="bg_hutkeeper", name="w1_shop.png", night=False, bright=1.0, sel=SEL, tab=0):
    cv = world(bg, bright=bright, night=night)
    p = K.P(GW, GH)
    tx, its = [], []
    X, Y, W, H = BOX
    frame(p, X, Y, W, H)
    # つまみ: 箱の上の縁に字 (厚みなし)。選んだものは金の字と下の線
    tabs = ["買う", "売る", "買い戻す"]
    tx_ = X + 14
    for i, s in enumerate(tabs):
        w = int(cv.tw(s))
        if i == tab:
            p.rect(tx_ - 4, Y - 1, w + 8, 4, NIGHT)
            p.hl(tx_ - 1, Y + 11, w + 2, GOLD)
        tx.append((tx_, Y + 2, s, GOLD if i == tab else SOFT))
        tx_ += w + 14
    it, nm, cnt, price, mats, line, flag = GOODS[sel]
    # 上の段: 品の窓・名前・一行・値段 (足りない素材は赤)
    well(p, X + 8, Y + 16, 20)
    its.append((it, X + 10, Y + 18, 16))
    tx += [(X + 34, Y + 17, nm + ("" if cnt == 1 else " ×%d" % cnt), GOLD), (X + 34, Y + 29, line, SOFT)]
    # 値段: 右寄せ。銭 → 素材
    x = X + W - 10
    for m, n, ok in reversed(mats):
        s = str(n)
        x -= int(cv.tw(s))
        tx.append((x, Y + 17, s, TXT if ok else LACK))
        x -= 13
        its.append((m, x, Y + 15, 12))
        x -= 5
    s = str(price)
    x -= int(cv.tw(s))
    tx.append((x, Y + 17, s, TXT))
    x -= 13
    its.append(("bell_coin", x, Y + 16, 10))
    p.hl(X + 8, Y + 41, W - 16, CU_LO)
    p.hl(X + 8, Y + 42, W - 16, EDGE)
    # 品の帯: ◀ 升 ×10 ▶ (選んだ升は金の縁。鍵の升は暗く ?)
    arrow_btn(p, X + 8, Y + 45, True)
    sx = X + 26
    for i, g in enumerate(GOODS + [None, None]):
        on = i == sel
        well(p, sx, Y + 46, 20, on)
        if g:
            if g[6] == "lock":
                tx.append((sx + 10, Y + 52, "？", hx("4A5068"), "c"))
            else:
                its.append((g[0], sx + 2, Y + 48, 16))
        sx += 23
    arrow_btn(p, X + W - 21, Y + 45, False)
    # 釦の段: 出る (左)・手引き (真ん中)・買う (右)
    button(p, cv, X + 8, Y + 67, 46, "出る", False, tx)
    tx.append((X + 62, Y + 73, "Shift で 8 回ぶん", SOFT))
    button(p, cv, X + W - 8 - 66, Y + 67, 66, "買う", True, tx)
    purse(p, cv, "5,009", tx, its)
    header(cv, "山小屋の番", "峠を越えるなら、支度はここで")
    finish(cv, p, tx, its, name)


def sheet():
    names = ["w1_talk", "w1_shop", "w1_shop_bright", "w1_shop_night"]
    w, h = 800, 450
    out = Image.new("RGB", (w * 2 + 8, h * 2 + 8), (8, 8, 10))
    for i, n in enumerate(names):
        im = Image.open(os.path.join(OUT, n + ".png"))
        out.paste(im.resize((w, h), Image.LANCZOS), ((i % 2) * (w + 8), (i // 2) * (h + 8)))
    out.save(os.path.join(OUT, "sheet.png"), optimize=True)


def main():
    global F, BG, FACE
    ap = argparse.ArgumentParser()
    ap.add_argument("--font", required=True)
    ap.add_argument("--bg", required=True)
    ap.add_argument("--face", required=True)
    a = ap.parse_args()
    F = R.Font(a.font)
    R.F = F
    BG, FACE = a.bg, a.face
    os.makedirs(OUT, exist_ok=True)
    talk()
    shop()
    shop(bg="bg_keeper", name="w1_shop_bright.png", bright=1.15)
    shop(name="w1_shop_night.png", night=True)
    sheet()
    print("wrote", OUT)


if __name__ == "__main__":
    main()
