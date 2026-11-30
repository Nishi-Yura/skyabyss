# -*- coding: utf-8 -*-
# O3 (店) の場所の皮を 12 種 (12/01)。組み方は ui_o3.py と同じで、吹き出し・品の台・札・名前の札の材料と飾りだけを替える。
# python -I tools/rough/ui_o3_skins.py --font <フォルダ> --bg-town <フォルダ> --bg-place <フォルダ>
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
BG = {}
GOODS = W.GOODS
SEL = W.SEL
OL = (24, 16, 10)


def mix(a, b, t):
    return K.mix(a, b, t)


# ---------------------------------------------------------------- 面の模様
def pat_planks(p, x, y, w, h, base, seed, step=9):
    p.rect(x, y, w, h, base)
    rnd = random.Random(seed)
    for j in range(y + step, y + h - 2, step):
        p.hl(x + 1, j, w - 2, mix(base, (0, 0, 0), 0.16))
        p.hl(x + 1, j + 1, w - 2, mix(base, (255, 255, 255), 0.18))
        k = x + rnd.randrange(16, max(17, w - 16))
        p.vl(k, j - step + 1, step - 1, mix(base, (0, 0, 0), 0.12))
    for _ in range(w * h // 70):
        p.hl(x + 2 + rnd.randrange(w - 4), y + 2 + rnd.randrange(h - 4), rnd.randrange(3, 9), mix(base, (0, 0, 0), 0.07))


def pat_plaster(p, x, y, w, h, base, seed):
    p.rect(x, y, w, h, base)
    rnd = random.Random(seed)
    for _ in range(w * h // 30):
        p.dot(x + rnd.randrange(w), y + rnd.randrange(h), mix(base, (0, 0, 0), 0.05 if rnd.random() < 0.6 else -0.0) if True else base)


def pat_cloth(p, x, y, w, h, base, seed):
    p.rect(x, y, w, h, base)
    K.dither_fill(p, x, y, w, h, base, mix(base, (255, 255, 255), 0.08), 0.14)


def pat_blocks(p, x, y, w, h, base, seed):
    p.rect(x, y, w, h, base)
    rnd = random.Random(seed)
    for j in range(y, y + h, 10):
        off = 0 if (j // 10) % 2 else 9
        p.hl(x, j, w, mix(base, (0, 0, 0), 0.3))
        for i in range(x + off, x + w, 18):
            p.vl(i, j, 10, mix(base, (0, 0, 0), 0.3))
    for _ in range(w * h // 60):
        p.dot(x + rnd.randrange(w), y + rnd.randrange(h), mix(base, (255, 255, 255), 0.06))


def pat_iron(p, x, y, w, h, base, seed):
    p.rect(x, y, w, h, base)
    rnd = random.Random(seed)
    for j in range(y + 14, y + h, 14):
        p.hl(x, j, w, mix(base, (0, 0, 0), 0.35))
        p.hl(x, j + 1, w, mix(base, (255, 255, 255), 0.08))
    for _ in range(w * h // 45):
        p.dot(x + rnd.randrange(w), y + rnd.randrange(h), mix(base, (0, 0, 0), 0.2))


def pat_bands(p, x, y, w, h, base, seed, cols):
    # 貝・螺鈿: 斜めの細い光の帯
    p.rect(x, y, w, h, base)
    for k in range(-h, w, 7):
        c = cols[(k // 7) % len(cols)]
        for t in range(h):
            if 0 <= k + t < w and (t + k) % 7 < 2:
                p.dot(x + k + t, y + t, c)


def pat_cloud(p, x, y, w, h, base, seed):
    p.rect(x, y, w, h, base)
    rnd = random.Random(seed)
    for _ in range(w * h // 260):
        cx, cy, r = x + rnd.randrange(w), y + rnd.randrange(h), rnd.randrange(4, 9)
        for j in range(-r, r + 1):
            for i in range(-r, r + 1):
                if i * i + j * j <= r * r and x <= cx + i < x + w and y <= cy + j < y + h:
                    p.dot(cx + i, cy + j, mix(base, (255, 255, 255), 0.35))


def pat_magma(p, x, y, w, h, base, seed):
    p.rect(x, y, w, h, base)
    rnd = random.Random(seed)
    for _ in range(max(3, w // 30)):
        cx, cy = x + rnd.randrange(w), y + rnd.randrange(h)
        for _ in range(rnd.randrange(8, 18)):
            if x <= cx < x + w and y <= cy < y + h:
                p.dot(cx, cy, hx("E8703A"))
                if x <= cx + 1 < x + w:
                    p.dot(cx + 1, cy, hx("7A2A10"))
            cx += rnd.choice([-1, 0, 1])
            cy += rnd.choice([0, 1])


def pat_slate(p, x, y, w, h, base, seed):
    # 重ねた石の瓦 (風待の屋根)
    p.rect(x, y, w, h, base)
    for j in range(y, y + h, 7):
        off = 0 if (j // 7) % 2 else 6
        for i in range(x + off, x + w, 12):
            p.hl(i, j + 6, 11, mix(base, (0, 0, 0), 0.3))
            p.vl(i, j, 6, mix(base, (0, 0, 0), 0.2))
            p.hl(i + 1, j, 10, mix(base, (255, 255, 255), 0.1))


# ---------------------------------------------------------------- 縁の飾り
def orn(p, kind, x, y, w, h, sk):
    if kind == "bolts":
        for (a, b) in ((x + 4, y + 4), (x + w - 8, y + 4), (x + 4, y + h - 8), (x + w - 8, y + h - 8)):
            K.bolt(p, a, b, C.BRONZE)
    elif kind == "bone":
        C.bone_run(p, x + 2, y - 3, w - 4, 7, True, 5)
        C.bone_run(p, x + 2, y + h - 4, w - 4, 7, True, 6)
    elif kind == "runes":
        rnd = random.Random(7)
        xx = x + 12
        while xx < x + w - 14:
            g = rnd.choice(C.RUNES)
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                p.sprite(g, xx + dx, y + h - 9 + dy, {"#": (63, 160, 144, 60)})
            p.sprite(g, xx, y + h - 9, {"#": C.GLOW[2]})
            xx += 9
        C.crystal(p, x - 3, y - 4)
        C.crystal(p, x + w - 4, y - 4, flip=True)
    elif kind == "rope":
        for i in range(x + 2, x + w - 2):
            c = hx("C8A878") if (i // 2) % 2 else hx("8A6A40")
            p.dot(i, y + 1, c)
            p.dot(i, y + h - 2, c)
        for (a, b) in ((x - 2, y - 2), (x + w - 6, y - 2)):
            p.sprite([".oo.", "obbo", "obbo", ".oo."], a, b, {"o": hx("3A2A18"), "b": hx("E8F0F4")})
    elif kind == "gold":
        for (a, b, fx, fy) in ((x - 1, y - 1, False, False), (x + w - 9, y - 1, True, False), (x - 1, y + h - 9, False, True), (x + w - 9, y + h - 9, True, True)):
            p.sprite(["ggggggggg", "gwww.....", "gw.......", "gw.g.....", "g..g.....", "g........", "g........", "g........", "g........"],
                     a, b, {"g": hx("E8B868"), "w": hx("FFF0C8")}, flip=fx, flipv=fy)
    elif kind == "embers":
        rnd = random.Random(3)
        for _ in range(14):
            p.dot(x + rnd.randrange(w), y - 2 - rnd.randrange(5), hx("E8703A") if rnd.random() < 0.6 else hx("FFC060"))
        for (a, b) in ((x + 4, y + 4), (x + w - 8, y + 4)):
            K.bolt(p, a, b, [hx("8A8E98"), hx("5A5E68"), hx("3A3E48"), hx("1A1C22")])
    elif kind == "storm":
        for (a, b) in ((x + w - 30, y - 6), (x + 18, y + h - 2)):
            p.sprite(["...#", "..##", ".##.", "####", ".##.", "##..", "#..."], a, b, {"#": hx("F4E070")})
    elif kind == "stars":
        rnd = random.Random(11)
        for _ in range(10):
            sx, sy = x + rnd.randrange(w), y + rnd.randrange(3) - 1
            p.sprite([".w.", "www", ".w."], sx, sy, {"w": hx("F4F0FF")})
    elif kind == "pearl":
        for (a, b) in ((x - 3, y - 3), (x + w - 5, y - 3), (x - 3, y + h - 5), (x + w - 5, y + h - 5)):
            p.sprite([".oo.", "owho", "ohho", ".oo."], a, b, {"o": hx("3A4858"), "w": hx("FFFFFF"), "h": hx("D8E8F0")})


class Sk:
    def __init__(self, key, title, npc, bg, pat, face, edge, rim, ink, soft, acc, tag, tag_ink, card, card_edge, sel, ornament, choice_acc, say, **kw):
        self.__dict__.update(locals())
        del self.__dict__["self"]
        self.__dict__.update(kw)


def paint_face(p, sk, x, y, w, h, seed, for_card=False):
    base = sk.card if for_card else sk.face
    kind = sk.pat if not for_card else sk.__dict__.get("card_pat", sk.pat)
    if kind == "planks":
        pat_planks(p, x, y, w, h, base, seed, 10 if for_card else 9)
    elif kind == "plaster":
        pat_plaster(p, x, y, w, h, base, seed)
    elif kind == "cloth":
        pat_cloth(p, x, y, w, h, base, seed)
    elif kind == "blocks":
        pat_blocks(p, x, y, w, h, base, seed)
    elif kind == "iron":
        pat_iron(p, x, y, w, h, base, seed)
    elif kind == "shell":
        pat_bands(p, x, y, w, h, base, seed, [mix(base, hx("FFFFFF"), 0.25), mix(base, hx("9FE0E8"), 0.25), mix(base, hx("F0D0E0"), 0.2)])
    elif kind == "nacre":
        pat_bands(p, x, y, w, h, base, seed, [mix(base, hx("9FE0E8"), 0.22), mix(base, hx("C8B8F0"), 0.2), mix(base, hx("F4F0FF"), 0.18)])
    elif kind == "cloud":
        pat_cloud(p, x, y, w, h, base, seed)
    elif kind == "magma":
        pat_magma(p, x, y, w, h, base, seed)
    elif kind == "slate":
        pat_slate(p, x, y, w, h, base, seed)
    else:
        p.rect(x, y, w, h, base)


def box(p, sk, x, y, w, h, seed):
    K.rounded(p, x, y, w, h, 5, sk.edge)
    K.rounded(p, x + 1, y + 1, w - 2, h - 2, 4, sk.rim)
    K.rounded(p, x + 3, y + 3, w - 6, h - 6, 3, sk.face)
    paint_face(p, sk, x + 4, y + 4, w - 8, h - 8, seed)
    orn(p, sk.ornament, x, y, w, h, sk)


def tail(p, sk, x, y):
    p.sprite(["....o.....", "...ofo....", "..offfo...", ".offfffo..", "offfffffo."], x, y - 5, {"o": sk.edge, "f": sk.rim})


def tag(p, cv, sk, x, y, labels, sel, tx):
    tw = sum(int(cv.tw(s)) + 12 for s in labels) + 6
    K.slab(p, x, y, tw, 14, sk.tag, r=2, outline=sk.edge)
    xx = x + 6
    for i, s in enumerate(labels):
        on = i == sel
        tx.append((xx, y + 3, s, sk.tag_ink if on else mix(sk.tag_ink, sk.tag[1], 0.32)))
        if on and len(labels) > 1:
            p.hl(xx - 1, y + 12, int(cv.tw(s)) + 2, sk.tag_ink)
        xx += int(cv.tw(s)) + 12


def tabs(p, cv, sk, x, y, labels, sel, tx):
    # つまみ: 台の上の縁から出る耳を一つずつ。選んだ耳は台の面とつながり (下の縁がない)、ほかは一段暗く下に影
    xx = x
    for i, s in enumerate(labels):
        w = int(cv.tw(s)) + 14
        on = i == sel
        top = y - 13 if on else y - 11
        face = sk.face if on else mix(sk.face, (0, 0, 0), 0.22)
        K.rounded(p, xx, top, w, (y - top) + 3, 3, sk.edge)
        K.rounded(p, xx + 1, top + 1, w - 2, (y - top) + 2, 2, sk.rim)
        p.rect(xx + 2, top + 2, w - 4, (y - top) + 1, face)
        p.hl(xx + 3, top + 2, w - 6, mix(face, (255, 255, 255), 0.25))
        if on:
            p.rect(xx + 2, y, w - 4, 4, sk.face)
        else:
            p.hl(xx + 1, y + 1, w - 2, sk.edge)
        ink = sk.acc if on else mix(sk.ink, face, 0.25)
        tx.append((xx + w / 2, top + 3, s, ink, "c"))
        xx += w + 2


def card(p, sk, x, y, w, h, on, seed):
    K.rounded(p, x, y, w, h, 3, sk.sel if on else sk.card_edge)
    K.rounded(p, x + 1, y + 1, w - 2, h - 2, 2, sk.sel if on else sk.card_edge)
    K.rounded(p, x + 2, y + 2, w - 4, h - 4, 2, sk.card)
    paint_face(p, sk, x + 3, y + 3, w - 6, h - 6, seed, for_card=True)
    p.hl(x + 3, y + 2, w - 6, mix(sk.card, (255, 255, 255), 0.15))


def shop(sk):
    cv = R.Cv(Image.open(BG[sk.bg]).convert("RGB").resize((GW * S, GH * S), Image.LANCZOS), F)
    p = K.P(GW, GH)
    tx, its = [], []
    box(p, sk, 196, 14, 196, 128, 21)
    tabs(p, cv, sk, 204, 14, ["買う", "売る", "買い戻す"], 0, tx)
    for k, g in enumerate(GOODS):
        cx, cy = 206 + (k % 4) * 46, 26 + (k // 4) * 56
        on = k == SEL
        card(p, sk, cx, cy, 40, 50, on, 30 + k)
        if g[6] == "lock":
            tx += [(cx + 20, cy + 15, "？", sk.soft, "c"), (cx + 20, cy + 36, "2 章", sk.soft, "c")]
        else:
            its += [(g[0], cx + 4, cy + 3, 32), ("bell_coin", cx + 5, cy + 37, 10)]
            tx.append((cx + 35, cy + 38, str(g[3]), sk.card_ink if hasattr(sk, "card_ink") else sk.ink, "r"))
    # 手持ち
    w = int(cv.tw("5,009")) + 26
    K.rounded(p, 392 - w, 146, w, 16, 4, sk.edge)
    K.rounded(p, 393 - w, 147, w - 2, 14, 3, sk.rim)
    K.rounded(p, 394 - w, 148, w - 4, 12, 2, sk.face)
    its.append(("bell_coin", 397 - w, 149, 10))
    tx.append((387, 150, "5,009", sk.ink, "r"))
    # 吹き出し
    box(p, sk, 22, 160, 258, 54, 41)
    tail(p, sk, 120, 160)
    tag(p, cv, sk, 32, 153, [sk.npc], 0, tx)
    g = GOODS[SEL]
    tx += [(36, 172, g[1] + " ── " + sk.say, sk.ink), (36, 188, "防具 ・ 防御力 +7 ・ 必要 Lv 7", sk.soft)]
    x = 272
    for m, n, ok in reversed(g[4]):
        s = str(n)
        x -= int(cv.tw(s))
        tx.append((x, 188, s, sk.ink if ok else W.LACK))
        x -= 13
        its.append((m, x, 186, 12))
        x -= 5
    x -= int(cv.tw(str(g[3])))
    tx.append((x, 188, str(g[3]), sk.ink))
    its.append(("bell_coin", x - 13, 187, 10))
    for i, (s, on) in enumerate((("1 つ買う", True), ("8 つ買う", False), ("やめておく", False))):
        yy = 160 + i * 15
        if on:
            p.sprite(["#..", "##.", "###", "##.", "#.."], 290, yy + 2, {"#": sk.choice_acc})
        tx.append((298, yy, s, sk.choice_acc if on else hx("F4F0E6"), "l", "ol"))
    # 左上に場所の名前 (札でなく字。皮の見本の印)
    tx.append((10, 8, sk.title, hx("F4F0E6"), "l", "ol"))
    p.onto(cv, S)
    for it in its:
        cv.item(*it)
    for t in tx:
        x, y, s, col = t[:4]
        anchor = t[4] if len(t) > 4 else "l"
        if len(t) > 5 and t[5] == "ol":
            W.outlined(cv, x, y, s, col, anchor=anchor)
        else:
            cv.text(x, y, s, col, anchor=anchor)
    cv.save("skin_%s.png" % sk.key)


BRONZE = C.BRONZE
SKINS = [
    Sk("capital", "鐘の宿り（都）", "市の番頭", "town", "plaster", hx("ECE6D6"), hx("2A1A0E"), hx("6E4628"), hx("2E2418"), hx("6E5E46"), hx("9A3E22"),
       BRONZE, hx("2A1808"), hx("F4EEE0"), hx("B8A88A"), hx("C48A44"), "gold", hx("FFD080"), "都の品は確かだよ。", card_pat="plaster"),
    Sk("whale_town", "鯨見の町（一章）", "山小屋の番", "town", "planks", hx("E2CFA6"), hx("3A2412"), hx("8A5A34"), hx("2E2014"), hx("6E5636"), hx("9A3E22"),
       BRONZE, hx("2A1808"), hx("F0E2C0"), hx("B89466"), hx("C48A44"), "bolts", hx("FFD080"), "素材も持ってきな。"),
    Sk("tide_port", "汐守の港（二章）", "網干しの女将", "keeper", "plaster", hx("E4EEF0"), hx("1A2A38"), hx("3E6A84"), hx("1E2C38"), hx("5A6E7C"), hx("2E7A8C"),
       [hx("E8F4F8"), hx("9CC8D8"), hx("5A8CA8"), hx("2A4A60")], hx("102838"), hx("F4FAFC"), hx("A8C4D0"), hx("3E8CA8"), "rope", hx("9FE0F0"), "潮風に強い布だよ。", card_pat="plaster"),
    Sk("storm_village", "風待の里（三章）", "風待の針子", "town", "cloth", hx("D4D8DC"), hx("1C2028"), hx("4C5460"), hx("1E2228"), hx("545A64"), hx("8A6A10"),
       [hx("F8EEB0"), hx("E0C860"), hx("A88C30"), hx("5A4810")], hx("2A2008"), hx("E4E6E8"), hx("8E949C"), hx("D8B840"), "storm", hx("F4E070"), "風を通さない縫い目だ。", card_pat="cloth"),
    Sk("ember_village", "灰炉の村（四章）", "灰炉の鍛冶", "town", "iron", hx("3A3A40"), hx("0A0A0C"), hx("5A5A62"), hx("ECE6D6"), hx("A9A4A0"), hx("F0904A"),
       [hx("8A8E98"), hx("5A5E68"), hx("3A3E48"), hx("1A1C22")], hx("F0E6DA"), hx("2C2C32"), hx("4A4A52"), hx("E8703A"), "embers", hx("FFB070"), "灰の中で鍛えた。", card_pat="iron"),
    Sk("whale_back", "岩鯨の背", "背の行商人", "titan", "cloth", hx("1C2236"), hx("0A0C14"), hx("2A3048"), hx("ECE6D6"), hx("A9ABB8"), hx("8FE0D0"),
       [hx("FFFFFF"), C.BONE[1], C.BONE[2], C.BONE[4]], hx("3A2A18"), hx("232A40"), hx("4A5470"), hx("5FB8A8"), "bone", hx("8FE0D0"), "背の風は冷えるぞ。"),
    Sk("tide_back", "潮殻の背", "殻の上の商い", "titan", "shell", hx("2A3E4C"), hx("0A1418"), hx("4E7A88"), hx("EEF6F8"), hx("A8C0C8"), hx("9FE0E8"),
       [hx("F4FAFC"), hx("C8DCE4"), hx("8AA8B4"), hx("3A5460")], hx("1A2A30"), hx("334E5C"), hx("5A8090"), hx("9FE0E8"), "pearl", hx("C8F4F8"), "殻の内は濡れない。"),
    Sk("storm_back", "雷翼の背", "羽根の商い", "titan", "cloth", hx("262438"), hx("0C0A14"), hx("3C3A58"), hx("F0ECF8"), hx("ACA8C0"), hx("F4E070"),
       [hx("FFF8C8"), hx("E8D068"), hx("A89030"), hx("504010")], hx("2A2008"), hx("302E48"), hx("56527A"), hx("F4E070"), "storm", hx("F4E070"), "雷も羽根で受け流す。"),
    Sk("ember_back", "余燼の背", "燠火の商い", "titan", "magma", hx("221A18"), hx("080404"), hx("4A2A20"), hx("F0E2D8"), hx("B09A90"), hx("F0904A"),
       [hx("E8A070"), hx("B8683A"), hx("7A3A1C"), hx("3A1A0C")], hx("FFF0E0"), hx("2E2220"), hx("5A3A30"), hx("E8703A"), "embers", hx("FFB070"), "熱いうちに選びな。", card_pat="iron"),
    Sk("abyss", "深淵", "淵の商人", "abyss", "blocks", hx("1A1D27"), hx("06070C"), hx("4C5264"), hx("E6E8F0"), hx("9CA2B6"), hx("8FE0D0"),
       [hx("B8BED0"), C.STONE[1], C.STONE[2], C.STONE[3]], hx("E6E8F0"), hx("22252F"), hx("444A5E"), hx("6CC8B6"), "runes", hx("8FE0D0"), "淵では心もとないが。"),
    Sk("moon", "月", "月の螺鈿師", "keeper", "nacre", hx("D8DCEC"), hx("1A1E30"), hx("6A7098"), hx("1A1E34"), hx("5A6080"), hx("4A58B0"),
       [hx("FFFFFF"), hx("D8DCF0"), hx("9CA2C4"), hx("4A5070")], hx("1A1E30"), hx("ECEEF8"), hx("A8ACC8"), hx("6A78D0"), "pearl", hx("D8E0FF"), "月の光で磨いた。"),
    Sk("cloud_sea", "雲海", "雲の守り手", "keeper", "cloud", hx("E8ECF4"), hx("4A4030"), hx("C8A050"), hx("2A2820"), hx("6E6A5E"), hx("A87C20"),
       [hx("FFF4C8"), hx("F0D080"), hx("C8A050"), hx("7A5A20")], hx("3A2A08"), hx("F8FAFF"), hx("D8C890"), hx("E8B848"), "gold", hx("FFE090"), "雲の上でも鐘は鳴る。", card_pat="cloud"),
]


def sheet():
    w, h = 640, 360
    cols = 3
    rows = (len(SKINS) + cols - 1) // cols
    out = Image.new("RGB", (w * cols + 8 * (cols - 1), (h + 8) * rows), (8, 8, 10))
    for k, sk in enumerate(SKINS):
        im = Image.open(os.path.join(OUT, "skin_%s.png" % sk.key))
        out.paste(im.resize((w, h), Image.LANCZOS), ((k % cols) * (w + 8), (k // cols) * (h + 8)))
    out.save(os.path.join(OUT, "skins_sheet.png"), optimize=True)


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
    BG["town"] = os.path.join(a.bg_town, "bg_hutkeeper.png")
    BG["keeper"] = os.path.join(a.bg_town, "bg_keeper.png")
    BG["titan"] = os.path.join(a.bg_place, "bg_titan.png")
    BG["abyss"] = os.path.join(a.bg_place, "bg_abyss.png")
    os.makedirs(OUT, exist_ok=True)
    for sk in SKINS:
        shop(sk)
    sheet()
    print("wrote", OUT)


if __name__ == "__main__":
    main()
