# -*- coding: utf-8 -*-
# 地図 5 案 (12/01): MA 一枚の絵地図 (BotW・原神) / MB 広げた地図と目的 (ドラクエ XI・RDR2) /
# MC 地図と一覧 (Horizon・ゴッド・オブ・ウォー) / MD 道と行き先 (Bad North・どうぶつの森) / ME 見つけた所だけの線 (Hollow Knight・Hades)。
# 大陸の絵は本物 (textures/gui/map/continent.png)。皮は場所で替わる (見本は鐘の都)。分析は docs/review/ui_map/MAP.md。
# python -I tools/rough/ui_map.py --font <フォルダ> --bg <町の背景のフォルダ>
import argparse
import os
import sys

from PIL import Image, ImageChops, ImageEnhance, ImageFilter, ImageOps

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ui_rough_1130 as R  # noqa: E402
import ui_px_kit as K  # noqa: E402
import ui_rough_1201c as C  # noqa: E402
import ui_o3_skins as SK  # noqa: E402
import ui_w1 as W  # noqa: E402

S = R.S
GW, GH = R.GW, R.GH
OUT = os.path.join(R.ROOT, "docs/review/ui_map")
R.OUT = OUT
hx = C.hx
F = None
BG = None
CONT = os.path.join(R.ROOT, "src/main/resources/assets/skyabyss/textures/gui/map/continent.png")
SKIN = next(s for s in SK.SKINS if s.key == "capital")

# 大陸の絵の中の場所 (0〜1)。名前は lang の map.skyabyss.continent.*
PLACES = [("鐘の野", 0.40, 0.52, "land"), ("嵐の高地", 0.63, 0.22, "land"), ("潮の浜", 0.86, 0.44, "land"),
          ("灰の荒野", 0.62, 0.73, "land"), ("内海", 0.74, 0.52, "sea")]
PINS = [(0.42, 0.47, "town", "鐘の都"), (0.30, 0.62, "town", "鯨見の町"), (0.80, 0.55, "town", "潮の港"),
        (0.58, 0.30, "shrine", "嵐の祠"), (0.27, 0.38, "shrine", "雪の祠"), (0.66, 0.70, "boss", "灰の巨神"),
        (0.50, 0.40, "quest", "岩鯨の笛"), (0.45, 0.58, "view", "鐘の丘"), (0.38, 0.50, "me", "")]

SPR = {
    "town": (["..#..", ".###.", "#####", ".#.#.", ".###."], {"#": hx("F0E2C0")}),
    "shrine": (["#####", ".#.#.", ".#.#.", ".#.#."], {"#": hx("E05A48")}),
    "boss": ([".###.", "#.#.#", "#####", ".#.#."], {"#": hx("E8E0D0")}),
    "quest": (["..#..", ".###.", "#####", ".###.", "..#.."], {"#": hx("F2C040")}),
    "view": (["..#..", ".#.#.", "#...#", ".#.#.", "..#.."], {"#": hx("8FE0F0")}),
    "me": (["..#..", ".###.", "#####", "..#..", "..#.."], {"#": hx("70E8FF")}),
}


def world(name="bg_hutkeeper.png", blur=6, bright=0.5):
    im = Image.open(os.path.join(BG, name)).convert("RGB").filter(ImageFilter.GaussianBlur(blur))
    im = ImageEnhance.Brightness(im).enhance(bright).resize((GW * S, GH * S), Image.LANCZOS)
    return R.Cv(im, F)


def cont_img(mode, w, h):
    im = Image.open(CONT).convert("RGBA").resize((w * S, h * S), Image.NEAREST)
    a = im.split()[3]
    if mode == "paint":
        sea = Image.new("RGBA", im.size, (52, 92, 112, 255))
        sea.alpha_composite(im)
        return sea
    if mode == "paper":
        g = ImageOps.grayscale(im.convert("RGB"))
        sep = ImageOps.colorize(g, (92, 62, 34), (236, 214, 168)).convert("RGBA")
        paper = Image.new("RGBA", im.size, (222, 198, 150, 255))
        m = a.point(lambda v: 255 if v > 200 else 0)
        paper.paste(sep, (0, 0), m)
        edge = ImageChops.subtract(m, m.filter(ImageFilter.MinFilter(5)))
        paper.paste((70, 44, 22, 255), (0, 0), edge)
        return paper
    if mode == "ink":
        m = a.point(lambda v: 255 if v > 200 else 0)
        out = Image.new("RGBA", im.size, (0, 0, 0, 0))
        fill = Image.new("RGBA", im.size, (38, 44, 58, 255))
        out.paste(fill, (0, 0), m)
        # 土地の中の線 (色の境 = 土地の境・川・山)
        q = im.convert("RGB").filter(ImageFilter.MedianFilter(9)).quantize(7).convert("L").filter(ImageFilter.FIND_EDGES)
        q = ImageChops.multiply(q.point(lambda v: 150 if v > 8 else 0), m)
        out.paste((150, 146, 132, 255), (0, 0), q)
        edge = ImageChops.subtract(m, m.filter(ImageFilter.MinFilter(9)))
        out.paste((236, 232, 216, 255), (0, 0), edge)
        return out
    return im


def put(cv, im, x, y):
    cv.im.alpha_composite(im, (int(x * S), int(y * S)))


def pin(p, x, y, kind):
    rows, pal = SPR[kind]
    w = len(rows[0])
    p.rect(int(x - w / 2) - 1, int(y - len(rows) / 2) - 1, w + 2, len(rows) + 2, (16, 14, 18))
    p.sprite(rows, int(x - w / 2), int(y - len(rows) / 2), pal)


def pins(p, tx, mx, my, mw, mh, labels=True, only=None, cap=None):
    for u, v, k, n in PINS:
        if only and k not in only:
            continue
        x, y = mx + u * mw, my + v * mh
        pin(p, x, y, k)
        if labels and n and (cap is None or k in cap):
            tx.append((x + 5, y - 4, n, hx("F4F0E6"), "l", "ol"))


def lands(tx, mx, my, mw, mh, col=None):
    for n, u, v, k in PLACES:
        tx.append((mx + u * mw, my + v * mh, n, col or (hx("C8E8F0") if k == "sea" else hx("FFF4D8")), "c", "ol"))


def finish(cv, p, tx, its, name, after=None):
    p.onto(cv, S)
    if after:
        after(cv)
    for it in its:
        cv.item(*it)
    for t in tx:
        x, y, s, col = t[:4]
        anchor = t[4] if len(t) > 4 else "l"
        if len(t) > 5 and t[5] == "ol":
            W.outlined(cv, x, y, s, col, anchor=anchor)
        else:
            cv.text(x, y, s, col, anchor=anchor)
    cv.save(name)


def keys(tx, x, y, pairs, col, anchor="r"):
    s = "   ".join(k + " " + v for k, v in pairs)
    tx.append((x, y, s, col, anchor, "ol"))


# ================================================================ MA 一枚の絵地図
def ma():
    sk = SKIN
    cv = world()
    mw, mh = 300, 300
    mx, my = 50, -48
    sea = Image.new("RGBA", (GW * S, GH * S), (52, 92, 112, 255))
    cv.im.alpha_composite(sea)
    put(cv, cont_img("paint", mw, mh), mx, my)
    p = K.P(GW, GH)
    tx, its = [], []
    # 上の帯: 今いる所と時刻。右上に見つけた数
    p.rect(0, 0, GW, 18, (14, 20, 28))
    p.hl(0, 18, GW, sk.rim)
    tx += [(10, 5, "鐘の野 ・ 都の北", sk.acc), (130, 5, "昼 ・ 晴れ", hx("B8C4CC"))]
    tx += [(390, 5, "祠 4/12   見どころ 9/30", hx("B8C4CC"), "r")]
    lands(tx, mx, my, mw, mh)
    pins(p, tx, mx, my, mw, mh, cap=("town", "quest", "boss"))
    # 選んだ印の吹き出し
    x, y = mx + 0.50 * mw + 6, my + 0.40 * mh - 30
    SK.box(p, sk, int(x), int(y), 92, 26, 3)
    tx += [(x + 6, y + 4, "岩鯨の笛", sk.acc), (x + 6, y + 14, "北東 ・ 120 歩", sk.soft)]
    keys(tx, 392, 212, [("左クリック", "目的地にする"), ("右クリック", "ピン"), ("ホイール", "寄せる"), ("M", "閉じる")], hx("E8E4D8"))
    finish(cv, p, tx, its, "ma.png")


# ================================================================ MB 広げた地図と目的
def mb():
    sk = SKIN
    cv = world()
    p = K.P(GW, GH)
    tx, its = [], []
    # 紙の地図 (左)。縁は破れた紙
    px_, py_, pw, ph = 14, 14, 236, 200
    p.rect(px_ + 3, py_ + 4, pw, ph, (10, 8, 6))
    finish_paper = (px_, py_, pw, ph)
    # 右: 目的の札と、今いる土地の札と、方位盤
    SK.box(p, sk, 262, 14, 128, 70, 4)
    tx += [(270, 22, "いまの目的", sk.soft), (270, 34, "岩鯨の笛", sk.acc), (270, 48, "見張り小屋の主に頼まれて、", sk.ink), (270, 59, "背の上の祠で笛を吹く。", sk.ink), (270, 70, "北東 ・ 120 歩", sk.soft)]
    SK.box(p, sk, 262, 92, 128, 58, 5)
    tx += [(270, 100, "鐘の野", sk.acc), (270, 112, "都と鯨見の町のある", sk.ink), (270, 123, "なだらかな草の野。", sk.ink), (270, 136, "祠 2/4 ・ 見どころ 5/9", sk.soft)]
    keys(tx, 390, 160, [("左", "目的地")], hx("E8E4D8"))
    keys(tx, 390, 172, [("右", "ピン")], hx("E8E4D8"))
    keys(tx, 390, 184, [("ホイール", "寄せる")], hx("E8E4D8"))
    keys(tx, 390, 196, [("M", "閉じる")], hx("E8E4D8"))

    def after(cv):
        x, y, w, h = finish_paper
        paper = cont_img("paper", w, h + 30).crop((0, 12 * S, w * S, (h + 12) * S))
        # 破れた縁: 縁の画素を少し欠く
        msk = Image.new("L", paper.size, 255)
        import random
        rnd = random.Random(4)
        from PIL import ImageDraw
        d = ImageDraw.Draw(msk)
        for i in range(0, w, 3):
            d.rectangle([i * S, 0, (i + 3) * S, rnd.randint(0, 2) * S], fill=0)
            d.rectangle([i * S, (h - rnd.randint(0, 2)) * S, (i + 3) * S, h * S], fill=0)
        for j in range(0, h, 3):
            d.rectangle([0, j * S, rnd.randint(0, 2) * S, (j + 3) * S], fill=0)
            d.rectangle([(w - rnd.randint(0, 2)) * S, j * S, w * S, (j + 3) * S], fill=0)
        paper.putalpha(msk)
        cv.im.alpha_composite(paper, (x * S, y * S))
        q = K.P(GW, GH)
        mx, my, mw, mh = x, y - 12, w, h + 30
        for u, v, k, n in PINS:
            q.sprite(SPR[k][0], int(mx + u * mw - 2), int(my + v * mh - 2), {"#": hx("5A2A18") if k != "me" else hx("C03020")})
        q.onto(cv, S)
        for n, u, v, k in PLACES:
            cv.text(mx + u * mw, my + v * mh, n, hx("4A2C16"), anchor="c")
        cv.text(x + 10, y + 8, "旅の地図", hx("4A2C16"))
    finish(cv, p, tx, its, "mb.png", after)


# ================================================================ MC 地図と一覧
def mc():
    sk = SKIN
    cv = world(bright=0.35)
    p = K.P(GW, GH)
    tx, its = [], []
    mx, my, mw, mh = 92, 6, 216, 216
    p.rect(mx - 2, my, mw + 4, mh, (12, 16, 22))
    # 左: 印の種類と数 (目で出し入れ)
    SK.box(p, sk, 6, 8, 80, 210, 6)
    tx.append((12, 14, "地図に出す", sk.soft))
    rows = [("town", "町", "6"), ("shrine", "祠", "4/12"), ("view", "見どころ", "9/30"), ("boss", "名のある敵", "3/8"), ("quest", "頼み", "5"), ("me", "仲間", "2")]
    for i, (k, n, c) in enumerate(rows):
        y = 30 + i * 16
        pin(p, 16, y + 3, k)
        tx += [(24, y, n, sk.ink), (80, y, c, sk.soft, "r")]
        p.sprite([".###.", "#.#.#", ".###."], 70 - 26, y + 1, {"#": sk.acc if i != 3 else K.mix(sk.soft, sk.card, 0.5)})
    p.hl(10, 132, 72, K.mix(sk.face, (255, 255, 255), 0.12))
    tx += [(12, 138, "ピン", sk.soft), (80, 138, "3/5", sk.ink, "r")]
    # 右: 土地のまとめ
    SK.box(p, sk, 314, 8, 80, 210, 7)
    tx += [(320, 14, "鐘の野", sk.acc), (320, 26, "見つけた 48%", sk.soft)]
    p.rect(320, 38, 68, 4, (8, 10, 16))
    p.rect(321, 39, 32, 2, hx("8FE0A0"))
    for i, (k, v) in enumerate((("祠", "2/4"), ("見どころ", "5/9"), ("宝の箱", "3/7"), ("名のある敵", "1/3"), ("釣り場", "2/2"), ("頼み", "4/6"))):
        tx += [(320, 50 + i * 12, k, sk.ink), (388, 50 + i * 12, v, sk.soft, "r")]
    p.hl(318, 128, 72, K.mix(sk.face, (255, 255, 255), 0.12))
    tx += [(320, 134, "選んだ印", sk.soft), (320, 146, "嵐の祠", sk.acc), (320, 158, "まだ開いていない", sk.ink), (320, 170, "北 ・ 340 歩", sk.soft)]
    keys(tx, 308, 212, [("左", "目的地"), ("右", "ピン"), ("M", "閉じる")], hx("E8E4D8"))

    def after(cv):
        put(cv, cont_img("paint", mw, mh), mx, my)
        q = K.P(GW, GH)
        t2 = []
        pins(q, t2, mx, my, mw, mh, cap=("town",))
        q.onto(cv, S)
        for n, u, v, k in PLACES:
            W.outlined(cv, mx + u * mw, my + v * mh, n, hx("FFF4D8"), anchor="c")
        for t in t2:
            W.outlined(cv, t[0], t[1], t[2], t[3])
    finish(cv, p, tx, its, "mc.png", after)


# ================================================================ MD 道と行き先
def md():
    sk = SKIN
    cv = world()
    p = K.P(GW, GH)
    tx, its = [], []
    mx, my, mw, mh = 40, -10, 240, 240
    nodes = [(u, v, k, n) for u, v, k, n in PINS if k in ("town", "shrine", "boss", "quest")]
    # 道: 点線でつなぐ
    links = [(0, 1), (0, 2), (0, 3), (0, 6), (1, 4), (3, 6), (2, 5), (1, 5)]
    pts = [(mx + u * mw, my + v * mh) for u, v, k, n in nodes]

    def after(cv):
        im = cont_img("paint", mw, mh)
        # 色を減らして絵本の島に
        im = ImageEnhance.Color(im.convert("RGB").filter(ImageFilter.MedianFilter(7))).enhance(1.3).convert("RGBA")
        sea = Image.new("RGBA", im.size, (0, 0, 0, 0))
        a = Image.open(CONT).convert("RGBA").resize((mw * S, mh * S), Image.NEAREST).split()[3].point(lambda v: 255 if v > 200 else 0)
        sea.paste(im, (0, 0), a)
        put(cv, sea, mx, my)
        q = K.P(GW, GH)
        for a_, b_ in links:
            (x0, y0), (x1, y1) = pts[a_], pts[b_]
            n = int(max(abs(x1 - x0), abs(y1 - y0)) / 4)
            for i in range(1, n):
                q.rect(int(x0 + (x1 - x0) * i / n), int(y0 + (y1 - y0) * i / n), 2, 2, hx("FFF4D8"))
        for (x, y), (u, v, k, n) in zip(pts, nodes):
            K.rounded(q, int(x) - 7, int(y) - 7, 14, 14, 3, sk.edge)
            q.rect(int(x) - 6, int(y) - 6, 12, 12, sk.face if n != "鐘の都" else sk.acc)
            q.sprite(SPR[k][0], int(x) - 2, int(y) - 2, {"#": sk.ink if n != "鐘の都" else sk.edge})
        q.onto(cv, S)
        for (x, y), (u, v, k, n) in zip(pts, nodes):
            W.outlined(cv, x, y + 9, n, hx("FFF4D8"), anchor="c")
    # 右: 行ける所 (巨神の子の海図もここ)
    SK.box(p, sk, 290, 10, 104, 170, 8)
    tx += [(298, 18, "行き先", sk.soft)]
    dest = [("鐘の都", "ここ", True), ("鯨見の町", "4 分", False), ("潮の港", "9 分", False), ("嵐の祠", "6 分", False), ("灰の巨神", "まだ", False)]
    for i, (n, t, on) in enumerate(dest):
        y = 32 + i * 18
        if i == 1:
            p.rect(294, y - 3, 96, 16, K.mix(sk.face, sk.acc, 0.25))
        tx += [(300, y, n, sk.acc if i == 1 else sk.ink), (386, y, t, sk.soft, "r")]
    SK.box(p, sk, 300, 130, 84, 18, 9)
    tx.append((342, 135, "出発", sk.acc, "c"))
    tx += [(298, 156, "巨神の子に乗って", sk.soft), (298, 166, "鯨見の町へ", sk.soft)]
    # 下: いっしょに行く仲間
    SK.box(p, sk, 290, 186, 104, 30, 10)
    tx += [(298, 192, "仲間", sk.soft), (298, 203, "Yura ・ Kai も行く", sk.ink)]
    finish(cv, p, tx, its, "md.png", after)


# ================================================================ ME 見つけた所だけの線
def me():
    sk = SKIN
    cv = world(bright=0.12, blur=8)
    p = K.P(GW, GH)
    tx, its = [], []
    mx, my, mw, mh = 70, -6, 260, 240

    def after(cv):
        im = cont_img("ink", mw, mh)
        # まだ行っていない所は描かない (霧): 鐘の野と嵐の高地のまわりだけ
        from PIL import ImageDraw
        fog = Image.new("L", im.size, 0)
        d = ImageDraw.Draw(fog)
        for u, v, r in ((0.40, 0.50, 0.22), (0.60, 0.26, 0.14), (0.30, 0.64, 0.12)):
            d.ellipse([(u - r) * mw * S, (v - r) * mh * S, (u + r) * mw * S, (v + r) * mh * S], fill=255)
        fog = fog.filter(ImageFilter.GaussianBlur(6 * S))
        a = ImageChops.multiply(im.split()[3], fog)
        im.putalpha(a)
        put(cv, im, mx, my)
        q = K.P(GW, GH)
        for u, v, k, n in PINS:
            if k in ("town", "shrine", "quest", "me", "view"):
                if (u - 0.40) ** 2 + (v - 0.5) ** 2 < 0.05 or (u - 0.6) ** 2 + (v - 0.26) ** 2 < 0.02:
                    q.sprite(SPR[k][0], int(mx + u * mw - 2), int(my + v * mh - 2), {"#": hx("E2DECE") if k != "me" else hx("70E8FF")})
        q.onto(cv, S)
        for n, u, v, k in PLACES[:2]:
            cv.text(mx + u * mw, my + v * mh - 14, n, hx("E2DECE"), anchor="c")
    # 上: 土地の名前を大きく、下に飾りの罫
    tx.append((200, 8, "鐘の野", sk.acc, "c"))
    p.hl(150, 20, 100, hx("8A8478"))
    p.sprite(["..#..", ".#.#.", "#...#", ".#.#.", "..#.."], 198, 18, {"#": hx("E2DECE")})
    # 右下: 地図を描き足すには地図屋で買う・歩くと描ける
    tx += [(392, 186, "歩いた所が描き足される", hx("8A8478"), "r"), (392, 198, "地図屋で土地の地図を買える", hx("8A8478"), "r")]
    keys(tx, 392, 212, [("左", "目的地"), ("M", "閉じる")], hx("C8C4B8"))
    tx += [(8, 212, "鐘銭 1,250", hx("E8C060"))]
    finish(cv, p, tx, its, "me.png", after)


def sheet():
    w, h = 800, 450
    names = ("ma", "mb", "mc", "md", "me")
    out = Image.new("RGB", (w * 2 + 8, h * 3 + 16), (8, 8, 10))
    for i, n in enumerate(names):
        out.paste(Image.open(os.path.join(OUT, n + ".png")).resize((w, h), Image.LANCZOS), ((i % 2) * (w + 8), (i // 2) * (h + 8)))
    out.save(os.path.join(OUT, "sheet.png"), optimize=True)


def main():
    global F, BG
    ap = argparse.ArgumentParser()
    ap.add_argument("--font", required=True)
    ap.add_argument("--bg", required=True)
    ap.add_argument("--only", default="")
    a = ap.parse_args()
    F = R.Font(a.font)
    R.F = F
    W.F = F
    SK.F = F
    BG = a.bg
    os.makedirs(OUT, exist_ok=True)
    for n, fn in (("ma", ma), ("mb", mb), ("mc", mc), ("md", md), ("me", me)):
        if not a.only or n in a.only.split(","):
            fn()
    sheet()
    print("wrote", OUT)


if __name__ == "__main__":
    main()
