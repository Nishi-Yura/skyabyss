# -*- coding: utf-8 -*-
# 店と会話の 3 案 (12/01 夜。RPG 15 作を見直して): O1 BotW 型 / O2 エルデン型 / O3 どうぶつの森型。会話 → 店をひと続きで描く。
# 分析は docs/review/ui_rough_1201/DESIGN.md の 8 章。背景は tools/shots/ui_world_bg.txt。
# python -I tools/rough/ui_o.py --font <フォルダ> --bg <背景のフォルダ>
import argparse
import os
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ui_rough_1130 as R  # noqa: E402
import ui_px_kit as K  # noqa: E402
import ui_w1 as W  # noqa: E402

S = R.S
GW, GH = R.GW, R.GH
OUT = os.path.join(R.ROOT, "docs/review/ui_o")
R.OUT = OUT
hx = W.hx
F = None
BG = None
GOODS = W.GOODS
SEL = W.SEL
TXT, SOFT, GOLD, LACK = W.TXT, W.SOFT, W.GOLD, W.LACK
INK = hx("2E2418")
INK_SOFT = hx("6E5E46")
PAPER = hx("ECE4CC")
DARK = (12, 15, 24, 214)
LINE = (236, 230, 214, 70)


def world(name="bg_hutkeeper"):
    im = Image.open(os.path.join(BG, name + ".png")).convert("RGB").resize((GW * S, GH * S), Image.LANCZOS)
    return R.Cv(im, F)


def glass(p, x, y, w, h, r=2):
    # 半透明の暗い板 (細い明るい縁)
    K.rounded(p, x, y, w, h, r, LINE)
    K.rounded(p, x + 1, y + 1, w - 2, h - 2, max(0, r - 1), DARK)


def pill(p, x, y, w, h, on=False):
    K.rounded(p, x, y, w, h, 3, (236, 230, 214, 150) if on else LINE)
    K.rounded(p, x + 1, y + 1, w - 2, h - 2, 2, (20, 24, 36, 230) if on else DARK)


def mark(p, x, y, c=GOLD):
    p.sprite(["#..", "##.", "###", "##.", "#.."], x, y, {"#": c})


def price(cv, tx, its, right, y, g, col=TXT):
    x = right
    for m, n, ok in reversed(g[4]):
        s = str(n)
        x -= int(cv.tw(s))
        tx.append((x, y, s, col if ok else LACK))
        x -= 13
        its.append((m, x, y - 2, 12))
        x -= 5
    s = str(g[3])
    x -= int(cv.tw(s))
    tx.append((x, y, s, col))
    x -= 13
    its.append(("bell_coin", x, y - 1, 10))
    return x


def finish(cv, p, tx, its, name, shadow=False):
    p.onto(cv, S)
    for it in its:
        cv.item(*it)
    for t in tx:
        x, y, s, col = t[:4]
        anchor = t[4] if len(t) > 4 else "l"
        if len(t) > 5 and t[5] == "ol":
            W.outlined(cv, x, y, s, col, anchor=anchor)
        else:
            cv.text(x, y, s, col, shadow=t[5] if len(t) > 5 else None, anchor=anchor)
    cv.save(name)


LINE1 = "峠を越えるのか。……なら、その前に"
LINE2 = "わしの小屋で支度をしていけ。"


# ================================================================ O1 BotW 型
def o1_talk():
    cv = world()
    p = K.P(GW, GH)
    tx, its = [], []
    glass(p, 60, 176, 220, 40, 4)
    tx += [(72, 168, "山小屋の番", GOLD, "l", "ol"), (170, 183, LINE1, TXT, "c"), (170, 196, LINE2, TXT, "c")]
    for i, (s, on) in enumerate((("品を見る", True), ("ここは何をする所？", False), ("また来る", False))):
        y = 160 + i * 18
        pill(p, 288, y, 104, 15, on)
        if on:
            mark(p, 293, y + 5)
        tx.append((300, y + 4, s, GOLD if on else TXT))
    finish(cv, p, tx, its, "o1_talk.png")


def o1_shop():
    cv = world()
    p = K.P(GW, GH)
    tx, its = [], []
    # 左上: 品の表 (名前・在庫・値段)
    glass(p, 10, 10, 190, 140)
    tx += [(18, 16, "全部の品", GOLD), (150, 16, "在庫", SOFT, "r"), (192, 16, "値段", SOFT, "r")]
    p.hl(16, 26, 178, LINE)
    y = 30
    for i, g in enumerate(GOODS):
        on = i == SEL
        lock = g[6] == "lock"
        if on:
            K.rounded(p, 14, y - 2, 182, 16, 2, (236, 230, 214, 120))
            K.rounded(p, 15, y - 1, 180, 14, 1, (30, 34, 50, 235))
        if not lock:
            its.append((g[0], 18, y - 2, 12) if False else (g[0], 18, y - 1, 12))
        tx += [(34, y + 2, g[1], (GOLD if on else TXT) if not lock else hx("5A6078")), (150, y + 2, "—" if lock else "3", SOFT, "r")]
        if not lock:
            tx.append((192, y + 2, str(g[3]), TXT, "r"))
        y += 15
    # 右: 選んだ品
    g = GOODS[SEL]
    glass(p, 206, 10, 128, 104)
    its.append((g[0], 254, 16, 32))
    tx += [(270, 52, g[1], GOLD, "c"), (270, 64, "防具 ・ 防御力 +7", SOFT, "c"), (214, 80, "岩殻の肩当てを縫いつけた", TXT), (214, 91, "旅の装い。必要 Lv 7", TXT)]
    price(cv, tx, its, 326, 102, g)
    # 手持ち (右上)
    glass(p, 340, 10, 52, 16, 3)
    its.append(("bell_coin", 344, 13, 10))
    tx.append((388, 14, "5,009", TXT, "r"))
    # 下: 会話の帯と、右に選択肢
    glass(p, 60, 176, 220, 40, 4)
    tx += [(72, 168, "山小屋の番", GOLD, "l", "ol"), (170, 189, "旅着か。それなら素材も持ってきな。", TXT, "c")]
    for i, (s, on) in enumerate((("買う", True), ("8 つ買う", False), ("やめる", False))):
        y = 160 + i * 18
        pill(p, 288, y, 104, 15, on)
        if on:
            mark(p, 293, y + 5)
        tx.append((300, y + 4, s, GOLD if on else TXT))
    finish(cv, p, tx, its, "o1_shop.png")


# ================================================================ O2 エルデン型
def shade_left(p, w):
    for x in range(w):
        a = int(200 * (1 - x / w) ** 1.4)
        p.vl(x, 0, GH, (6, 8, 12, a))


def o2_talk():
    cv = world()
    p = K.P(GW, GH)
    tx, its = [], []
    shade_left(p, 170)
    tx += [(18, 22, "山小屋の番", GOLD), (18, 34, "峠の小屋の主", SOFT)]
    p.hl(18, 46, 120, (236, 230, 214, 90))
    for i, (s, on) in enumerate((("品を見る", True), ("話す", False), ("ここは何をする所？", False), ("去る", False))):
        y = 56 + i * 15
        if on:
            mark(p, 18, y + 1)
        tx.append((26, y, s, GOLD if on else TXT))
    for y in range(160, GH):
        p.hl(0, y, GW, (6, 8, 12, int(170 * (y - 160) / 65)))
    tx += [(200, 192, "山小屋の番: " + LINE1, TXT, "c", "ol"), (200, 205, LINE2, TXT, "c", "ol")]
    finish(cv, p, tx, its, "o2_talk.png")


def o2_shop():
    cv = world()
    p = K.P(GW, GH)
    tx, its = [], []
    shade_left(p, 230)
    tx += [(18, 22, "山小屋の番", GOLD), (18, 34, "買う", SOFT)]
    p.hl(18, 46, 134, (236, 230, 214, 90))
    y = 52
    for i, g in enumerate(GOODS):
        on = i == SEL
        lock = g[6] == "lock"
        if on:
            mark(p, 12, y + 4)
        if not lock:
            its.append((g[0], 18, y, 12))
        tx += [(34, y + 2, g[1], (GOLD if on else TXT) if not lock else hx("6A7088"))]
        if not lock:
            tx.append((150, y + 2, str(g[3]), TXT, "r"))
        y += 15
    # 右: 選んだ品 (板なし。右の端を暗く)
    for x in range(150):
        a = int(190 * (x / 150) ** 1.4)
        p.vl(GW - 150 + x, 0, GH, (6, 8, 12, a))
    g = GOODS[SEL]
    its.append((g[0], 330, 30, 48))
    tx += [(388, 84, g[1], GOLD, "r"), (388, 96, "防具 ・ 防御力 +7", SOFT, "r"), (388, 112, "岩殻の肩当てを縫いつけた", TXT, "r"), (388, 123, "旅の装い。必要 Lv 7", TXT, "r")]
    price(cv, tx, its, 388, 140, g)
    its.append(("bell_coin", 330, 16, 10))
    tx.append((388, 17, "5,009", TXT, "r"))
    tx += [(18, 212, "決める: 買う   Shift: 8 つ   Esc: 戻る", SOFT)]
    finish(cv, p, tx, its, "o2_shop.png")


# ================================================================ O3 どうぶつの森型
def bubble(p, x, y, w, h):
    K.rounded(p, x, y, w, h, 5, hx("3A3020"))
    K.rounded(p, x + 1, y + 1, w - 2, h - 2, 4, PAPER)
    p.hl(x + 6, y + h - 2, w - 12, hx("D6CCAE"))
    p.sprite(["####", ".##.", ".#.."], x + 26, y + h - 1, {"#": PAPER})


def nametag(p, cv, tx, x, y, name):
    w = int(cv.tw(name)) + 14
    K.rounded(p, x, y, w, 13, 3, hx("4C2C1A"))
    K.rounded(p, x + 1, y + 1, w - 2, 11, 2, hx("C48A44"))
    tx.append((x + w / 2, y + 3, name, hx("2A1808"), "c"))


def o3_talk():
    cv = world()
    p = K.P(GW, GH)
    tx, its = [], []
    bubble(p, 30, 162, 250, 50)
    nametag(p, cv, tx, 40, 155, "山小屋の番")
    tx += [(44, 174, LINE1, INK), (44, 188, LINE2, INK)]
    for i, (s, on) in enumerate((("品を見る", True), ("ここは何をする所？", False), ("また来る", False))):
        y = 140 + i * 15
        if on:
            mark(p, 288, y + 2, hx("C48A44"))
        tx.append((296, y, s, GOLD if on else TXT, "l", "ol"))
    finish(cv, p, tx, its, "o3_talk.png")


def o3_shop():
    cv = world()
    p = K.P(GW, GH)
    tx, its = [], []
    # 右上: 品の大きな札 (4 × 2)
    K.rounded(p, 196, 10, 196, 132, 5, hx("3A3020"))
    K.rounded(p, 197, 11, 194, 130, 4, PAPER)
    nametag(p, cv, tx, 206, 4, "旅の品")
    for k, g in enumerate(GOODS):
        cx, cy = 206 + (k % 4) * 46, 22 + (k // 4) * 58
        on = k == SEL
        lock = g[6] == "lock"
        K.rounded(p, cx, cy, 40, 52, 3, hx("C48A44") if on else hx("D6CCAE"))
        K.rounded(p, cx + 1, cy + 1, 38, 50, 2, hx("FFF6E0") if on else hx("F4ECD6"))
        if lock:
            tx.append((cx + 20, cy + 16, "？", INK_SOFT, "c"))
            tx.append((cx + 20, cy + 38, "2 章", INK_SOFT, "c"))
        else:
            its.append((g[0], cx + 4, cy + 3, 32))
            its.append(("bell_coin", cx + 6, cy + 38, 10))
            tx.append((cx + 34, cy + 39, str(g[3]), INK, "r"))
    # 手持ち
    K.rounded(p, 336, 146, 56, 16, 4, hx("3A3020"))
    K.rounded(p, 337, 147, 54, 14, 3, PAPER)
    its.append(("bell_coin", 341, 149, 10))
    tx.append((387, 150, "5,009", INK, "r"))
    # 店主の吹き出し
    g = GOODS[SEL]
    bubble(p, 20, 166, 260, 46)
    nametag(p, cv, tx, 30, 159, "山小屋の番")
    tx += [(34, 178, g[1] + "か。いい目をしてる。", INK)]
    price(cv, tx, its, 270, 194, g, INK)
    tx.append((34, 194, "防具 ・ 防御力 +7", INK_SOFT))
    for i, (s, on) in enumerate((("1 つ買う", True), ("8 つ買う", False), ("やめておく", False))):
        y = 168 + i * 15
        if on:
            mark(p, 288, y + 2, hx("C48A44"))
        tx.append((296, y, s, GOLD if on else TXT, "l", "ol"))
    finish(cv, p, tx, its, "o3_shop.png")


def sheet():
    w, h = 800, 450
    out = Image.new("RGB", (w * 2 + 8, (h + 8) * 3), (8, 8, 10))
    for j, k in enumerate(("o1", "o2", "o3")):
        for i, n in enumerate(("talk", "shop")):
            im = Image.open(os.path.join(OUT, "%s_%s.png" % (k, n)))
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
    W.F = F
    BG = a.bg
    os.makedirs(OUT, exist_ok=True)
    for fn in (o1_talk, o1_shop, o2_talk, o2_shop, o3_talk, o3_shop):
        fn()
    sheet()
    print("wrote", OUT)


if __name__ == "__main__":
    main()
