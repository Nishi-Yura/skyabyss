# -*- coding: utf-8 -*-
# O3「吹き出しと品の札」の清書 (12/01)。組み方と部品の文法は共通、皮だけを場所で替える (町 = 木組み、巨神の背 = 骨と鐘、深淵 = 石碑)。
# 会話 → 店 (買う) を 3 か所で描く。背景は tools/shots/ui_world_bg.txt と ui_place_bg.txt で撮った素の画面。
# python -I tools/rough/ui_o3.py --font <フォルダ> --bg-town <フォルダ> --bg-place <フォルダ>
import argparse
import os
import random
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ui_rough_1130 as R  # noqa: E402
import ui_px_kit as K  # noqa: E402
import ui_rough_1201c as C  # noqa: E402
import ui_w1 as W  # noqa: E402

S = R.S
GW, GH = R.GW, R.GH
OUT = os.path.join(R.ROOT, "docs/review/ui_o3")
R.OUT = OUT
hx = C.hx
F = None
BGS = {}
GOODS = W.GOODS
SEL = W.SEL


class Skin:
    def __init__(self, key, name, face, edge, border, ink, soft, acc, tag, tag_ink, card, card_edge, card_sel, choice, choice_acc, ol):
        self.key, self.name = key, name
        self.face, self.edge, self.border = face, edge, border
        self.ink, self.soft, self.acc = ink, soft, acc
        self.tag, self.tag_ink = tag, tag_ink
        self.card, self.card_edge, self.card_sel = card, card_edge, card_sel
        self.choice, self.choice_acc = choice, choice_acc
        self.ol = ol


# 町: 明るい樫の板 (紙でなく木の色)、樫の縁と銅の鋲。字は焦げ茶、差し色は銅の赤
TOWN = Skin("town", "町", hx("E2CFA6"), hx("3A2412"), hx("8A5A34"), hx("2E2014"), hx("6E5636"), hx("9A3E22"), C.BRONZE, hx("2A1808"),
            hx("F0E2C0"), hx("B89466"), hx("C48A44"), hx("FFF4DC"), hx("FFD080"), (30, 20, 10))
# 巨神の背: 夜の布に骨の縁。字は骨色、差し色は碑文の青緑
TITAN = Skin("titan", "巨神の背", hx("1C2236"), hx("0A0C14"), None, hx("ECE6D6"), hx("A9ABB8"), hx("8FE0D0"),
             [hx("FFFFFF"), C.BONE[1], C.BONE[2], C.BONE[4]], hx("3A2A18"), hx("232A40"), hx("4A5470"), hx("5FB8A8"), hx("ECE6D6"), hx("8FE0D0"), (8, 10, 18))
# 深淵: 石板に石の縁と光る碑文の線。字は白い石、差し色は結晶の青緑
ABYSS = Skin("abyss", "深淵", hx("1A1D27"), hx("06070C"), None, hx("E6E8F0"), hx("9CA2B6"), hx("8FE0D0"),
             [hx("B8BED0"), C.STONE[1], C.STONE[2], C.STONE[3]], hx("E6E8F0"), hx("22252F"), hx("444A5E"), hx("6CC8B6"), hx("E6E8F0"), hx("8FE0D0"), (4, 6, 10))


def world(key):
    im = Image.open(BGS[key]).convert("RGB").resize((GW * S, GH * S), Image.LANCZOS)
    return R.Cv(im, F)


def bubble(p, sk, x, y, w, h, tail_x):
    # 吹き出し: 角の丸い板 + 上へ向く尾 (店主の方)。縁は皮ごと
    K.rounded(p, x, y, w, h, 5, sk.edge)
    if sk.key == "town":
        K.rounded(p, x + 1, y + 1, w - 2, h - 2, 4, sk.border)
        K.rounded(p, x + 3, y + 3, w - 6, h - 6, 3, sk.face)
        # 木目 (横に薄く) と四隅の銅の鋲
        wood(p, x + 3, y + 3, w - 6, h - 6, 3)
        for (a, b) in ((x + 4, y + 4), (x + w - 8, y + 4), (x + 4, y + h - 8), (x + w - 8, y + h - 8)):
            K.bolt(p, a, b, C.BRONZE)
    elif sk.key == "titan":
        K.rounded(p, x + 1, y + 1, w - 2, h - 2, 4, sk.face)
        K.dither_fill(p, x + 4, y + 4, w - 8, h - 8, sk.face, hx("232A40"), 0.12)
        C.bone_run(p, x + 2, y - 3, w - 4, 7, True, 5)
        C.bone_run(p, x + 2, y + h - 4, w - 4, 7, True, 6)
    else:
        K.rounded(p, x + 1, y + 1, w - 2, h - 2, 4, C.STONE[2])
        K.rounded(p, x + 3, y + 3, w - 6, h - 6, 3, sk.face)
        p.hl(x + 3, y + 3, w - 6, hx("2C303C"))
        # 内側の青緑の光の縁と、下の縁に光る碑文の字
        K.rounded(p, x + 3, y + 3, w - 6, 1, 0, C.GLOW[3])
        p.vl(x + 3, y + 4, h - 8, C.GLOW[3])
        p.vl(x + w - 4, y + 4, h - 8, C.GLOW[3])
        rnd = random.Random(7)
        xx = x + 12
        while xx < x + w - 14:
            gph = rnd.choice(C.RUNES)
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                p.sprite(gph, xx + dx, y + h - 9 + dy, {"#": (63, 160, 144, 60)})
            p.sprite(gph, xx, y + h - 9, {"#": C.GLOW[2]})
            xx += 9
        C.crystal(p, x - 3, y - 4)
        C.crystal(p, x + w - 4, y - 4, flip=True)
    # 尾
    face = sk.face if sk.key != "titan" else sk.face
    p.sprite(["....o.....", "...ofo....", "..offfo...", ".offfffo..", "offfffffo.", "fffffffff."], tail_x, y - 5, {"o": sk.edge, "f": face})


def wood(p, x, y, w, h, seed):
    # 明るい樫の板: 9 画素ごとの継ぎ目 (暗い線と明るい線) と、ところどころの木目
    rnd = random.Random(seed)
    for j in range(y + 9, y + h - 2, 9):
        p.hl(x + 1, j, w - 2, hx("B89A6A"))
        p.hl(x + 1, j + 1, w - 2, hx("EEDDB8"))
        k = x + rnd.randrange(20, max(21, w - 20))
        p.vl(k, j - 8, 8, hx("C8AA7A"))
    for _ in range(w * h // 70):
        xx, yy = x + 2 + rnd.randrange(w - 4), y + 2 + rnd.randrange(h - 4)
        p.hl(xx, yy, rnd.randrange(3, 9), hx("D2BA8A"))


def nametag(p, cv, sk, x, y, name, tx):
    w = int(cv.tw(name)) + 16
    K.slab(p, x, y, w, 14, sk.tag, r=2, outline=sk.edge)
    tx.append((x + w / 2, y + 3, name, sk.tag_ink, "c"))
    return w


def card(p, sk, x, y, w, h, on):
    K.rounded(p, x, y, w, h, 3, sk.card_sel if on else sk.card_edge)
    K.rounded(p, x + 1, y + 1, w - 2, h - 2, 2, sk.card_sel if on else sk.card_edge)
    K.rounded(p, x + 2, y + 2, w - 4, h - 4, 2, sk.card)
    if sk.key == "town":
        for j in range(y + 10, y + h - 4, 10):
            p.hl(x + 3, j, w - 6, hx("E4D2AA"))
    p.hl(x + 3, y + 2, w - 6, K.light(sk.card, 0.15))
    p.hl(x + 3, y + h - 3, w - 6, K.dark(sk.card, 0.12))


def panel(p, cv, sk, x, y, w, h, title, tx):
    # 品の札を並べる台 (皮ごと)
    if sk.key == "town":
        K.rounded(p, x, y, w, h, 5, sk.edge)
        K.rounded(p, x + 1, y + 1, w - 2, h - 2, 4, sk.border)
        K.rounded(p, x + 3, y + 3, w - 6, h - 6, 3, hx("B8946A"))
        wood(p, x + 3, y + 3, w - 6, h - 6, 11)
    elif sk.key == "titan":
        K.rounded(p, x, y, w, h, 5, sk.edge)
        K.vignette(p, x + 1, y + 1, w - 2, h - 2, hx("161B2C"), hx("0C0F1A"), 5)
        C.bone_run(p, x + 2, y - 2, w - 4, 7, True, 8)
        C.bone_run(p, x + 2, y + h - 5, w - 4, 7, True, 9)
    else:
        K.slab(p, x, y, w, h, [hx("4E5466"), hx("22252F"), hx("1C1F28"), hx("0E1016")], r=2, outline=sk.edge)
        C.crystal(p, x + w - 5, y - 5, flip=True)
    # つまみ: 札の上に字を並べ、選んだものだけ差し色と下の線
    tw = sum(int(cv.tw(s)) + 12 for s in title) + 6
    K.slab(p, x + 10, y - 7, tw, 14, sk.tag, r=2, outline=sk.edge)
    xx = x + 16
    for i, s in enumerate(title):
        on = i == 0
        tx.append((xx, y - 4, s, sk.tag_ink if on else K.mix(sk.tag_ink, sk.tag[1], 0.32)))
        if on:
            p.hl(xx - 1, y + 5, int(cv.tw(s)) + 2, sk.tag_ink)
        xx += int(cv.tw(s)) + 12


def choices(p, cv, sk, x, y, items, tx):
    # 選択肢: 吹き出しの右に字で (縁取り)。選んだ行は左の印と差し色
    for i, (s, on) in enumerate(items):
        yy = y + i * 15
        if on:
            p.sprite(["#..", "##.", "###", "##.", "#.."], x, yy + 2, {"#": sk.choice_acc})
        tx.append((x + 8, yy, s, sk.choice_acc if on else sk.choice, "l", "ol", sk.ol))


def price(cv, tx, its, right, y, g, sk):
    x = right
    for m, n, ok in reversed(g[4]):
        s = str(n)
        x -= int(cv.tw(s))
        tx.append((x, y, s, sk.ink if ok else W.LACK))
        x -= 13
        its.append((m, x, y - 2, 12))
        x -= 5
    s = str(g[3])
    x -= int(cv.tw(s))
    tx.append((x, y, s, sk.ink))
    x -= 13
    its.append(("bell_coin", x, y - 1, 10))


def purse(p, cv, sk, coins, tx, its):
    w = int(cv.tw(coins)) + 26
    x = 392 - w
    if sk.key == "town":
        K.rounded(p, x, 146, w, 16, 4, sk.edge)
        K.rounded(p, x + 1, 147, w - 2, 14, 3, sk.face)
    else:
        K.rounded(p, x, 146, w, 16, 4, sk.edge)
        K.rounded(p, x + 1, 147, w - 2, 14, 3, sk.card)
    its.append(("bell_coin", x + 5, 149, 10))
    tx.append((x + w - 5, 150, coins, sk.ink, "r"))


def finish(cv, p, tx, its, name):
    p.onto(cv, S)
    for it in its:
        cv.item(*it)
    for t in tx:
        x, y, s, col = t[:4]
        anchor = t[4] if len(t) > 4 else "l"
        if len(t) > 5 and t[5] == "ol":
            W.outlined(cv, x, y, s, col, anchor=anchor, ol=t[6] if len(t) > 6 else (12, 10, 8))
        else:
            cv.text(x, y, s, col, anchor=anchor)
    cv.save(name)


NPC = {"town": "山小屋の番", "titan": "背の行商人", "abyss": "淵の商人"}
LINES = {"town": ("峠を越えるのか。……なら、その前に", "わしの小屋で支度をしていけ。"),
         "titan": ("この背の上で店を開くのは骨が折れる。", "揺れには慣れたがね。"),
         "abyss": ("ここまで降りてきたか。", "灯りの分だけ、品を置いてある。")}
SAY = {"town": "旅着か。素材も持ってきな。", "titan": "旅着か。背の風は冷えるぞ。", "abyss": "旅着か。淵では心もとないが。"}


def talk(sk):
    cv = world(sk.key)
    p = K.P(GW, GH)
    tx, its = [], []
    bubble(p, sk, 22, 160, 258, 54, 120)
    nametag(p, cv, sk, 32, 153, NPC[sk.key], tx)
    a, b = LINES[sk.key]
    tx += [(36, 174, a, sk.ink), (36, 188, b, sk.ink)]
    choices(p, cv, sk, 290, 160, [("品を見る", True), ("ここは何をする所？", False), ("また来る", False)], tx)
    finish(cv, p, tx, its, "o3_%s_talk.png" % sk.key)


def shop(sk):
    cv = world(sk.key)
    p = K.P(GW, GH)
    tx, its = [], []
    panel(p, cv, sk, 196, 14, 196, 128, ["買う", "売る", "買い戻す"], tx)
    for k, g in enumerate(GOODS):
        cx, cy = 206 + (k % 4) * 46, 26 + (k // 4) * 56
        on = k == SEL
        lock = g[6] == "lock"
        card(p, sk, cx, cy, 40, 50, on)
        if lock:
            tx += [(cx + 20, cy + 15, "？", sk.soft, "c"), (cx + 20, cy + 36, "2 章", sk.soft, "c")]
        else:
            its.append((g[0], cx + 4, cy + 3, 32))
            its.append(("bell_coin", cx + 5, cy + 37, 10))
            tx.append((cx + 35, cy + 38, str(g[3]), sk.ink, "r"))
    purse(p, cv, sk, "5,009", tx, its)
    g = GOODS[SEL]
    bubble(p, sk, 22, 160, 258, 54, 120)
    nametag(p, cv, sk, 32, 153, NPC[sk.key], tx)
    tx += [(36, 172, g[1] + " ── " + SAY[sk.key], sk.ink), (36, 188, "防具 ・ 防御力 +7 ・ 必要 Lv 7", sk.soft)]
    price(cv, tx, its, 272, 188, g, sk)
    choices(p, cv, sk, 290, 160, [("1 つ買う", True), ("8 つ買う", False), ("やめておく", False)], tx)
    finish(cv, p, tx, its, "o3_%s_shop.png" % sk.key)


def sheet():
    w, h = 800, 450
    out = Image.new("RGB", (w * 2 + 8, (h + 8) * 3), (8, 8, 10))
    for j, k in enumerate(("town", "titan", "abyss")):
        for i, n in enumerate(("talk", "shop")):
            f = os.path.join(OUT, "o3_%s_%s.png" % (k, n))
            if os.path.exists(f):
                out.paste(Image.open(f).resize((w, h), Image.LANCZOS), (i * (w + 8), j * (h + 8)))
    out.save(os.path.join(OUT, "sheet.png"), optimize=True)


def main():
    global F
    ap = argparse.ArgumentParser()
    ap.add_argument("--font", required=True)
    ap.add_argument("--bg-town", required=True)
    ap.add_argument("--bg-place", required=True)
    a = ap.parse_args()
    F = R.Font(a.font)
    R.F = F
    W.F = F
    BGS["town"] = os.path.join(a.bg_town, "bg_hutkeeper.png")
    BGS["titan"] = os.path.join(a.bg_place, "bg_titan.png")
    BGS["abyss"] = os.path.join(a.bg_place, "bg_abyss.png")
    os.makedirs(OUT, exist_ok=True)
    for sk in (TOWN, TITAN, ABYSS):
        if os.path.exists(BGS[sk.key]):
            talk(sk)
            shop(sk)
    sheet()
    print("wrote", OUT)


if __name__ == "__main__":
    main()
