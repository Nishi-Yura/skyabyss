# -*- coding: utf-8 -*-
# 技の木 5 案 (12/01): SA 縦の枝 (ゴースト・オブ・ツシマ・ゴッド・オブ・ウォー) / SB 星座 (原神・ジェダイ) /
# SC 人物と菱形 (Clair Obscur・サイバーパンク) / SD 一覧と札 (NieR・モンハン) / SE 根から伸びる木 (Diablo IV・Horizon)。
# 技の絵は本物 (textures/gui/skill/icons.png、32 画素 8×6)。技の名前と数は絵のための例。分析は docs/review/ui_skill/SKILL.md。
# python -I tools/rough/ui_skill.py --font <フォルダ> --bg <町の背景のフォルダ>
import argparse
import os
import sys

from PIL import Image, ImageEnhance, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ui_rough_1130 as R  # noqa: E402
import ui_px_kit as K  # noqa: E402
import ui_rough_1201c as C  # noqa: E402
import ui_o3_skins as SK  # noqa: E402
import ui_w1 as W  # noqa: E402

S = R.S
GW, GH = R.GW, R.GH
OUT = os.path.join(R.ROOT, "docs/review/ui_skill")
R.OUT = OUT
hx = C.hx
F = None
BG = None
ICONS = os.path.join(R.ROOT, "src/main/resources/assets/skyabyss/textures/gui/skill/icons.png")
SKIN = next(s for s in SK.SKINS if s.key == "capital")
GOLD = hx("E8C060")
DIM = hx("5A5E6A")

# 例の木 (魔法使い・星読み): 3 本の枝 × 5 段。状態 2 = 覚えた / 1 = 覚えられる / 0 = まだ
BR = [("雷", [(41, 2), (30, 2), (43, 1), (15, 0), (22, 0)]),
      ("火", [(18, 2), (21, 1), (39, 0), (23, 0), (40, 0)]),
      ("潮", [(13, 2), (37, 2), (38, 2), (14, 1), (42, 0)])]
SEL = (0, 2)  # 選んでいる技


def world(bright=0.4, blur=6):
    im = Image.open(os.path.join(BG, "bg_elder.png")).convert("RGB").filter(ImageFilter.GaussianBlur(blur))
    im = ImageEnhance.Brightness(im).enhance(bright).resize((GW * S, GH * S), Image.LANCZOS)
    return R.Cv(im, F)


_ic = None


def icon(cv, idx, x, y, size, state=2):
    global _ic
    if _ic is None:
        _ic = Image.open(ICONS).convert("RGBA")
    c = _ic.crop(((idx % 8) * 32, (idx // 8) * 32, (idx % 8) * 32 + 32, (idx // 8) * 32 + 32)).resize((size * S, size * S), Image.NEAREST)
    if state == 0:
        g = ImageEnhance.Brightness(ImageEnhance.Color(c).enhance(0.0)).enhance(0.45)
        c = g
    elif state == 1:
        c = ImageEnhance.Brightness(c).enhance(0.8)
    cv.im.alpha_composite(c, (int(x * S), int(y * S)))


def ring(p, x, y, size, state, sel=False):
    col = GOLD if sel else (hx("8FE0F0") if state == 1 else None)
    if col:
        r = size / 2 + 1.5
        cx, cy = x + size / 2 - 0.5, y + size / 2 - 0.5
        for yy in range(int(y - 3), int(y + size + 3)):
            for xx in range(int(x - 3), int(x + size + 3)):
                d = ((xx - cx) ** 2 + (yy - cy) ** 2) ** 0.5
                if r - 1 <= d < r + 0.6:
                    p.dot(xx, yy, col)


def line(p, x0, y0, x1, y1, on):
    col = GOLD if on else DIM
    n = int(max(abs(x1 - x0), abs(y1 - y0)))
    for i in range(n + 1):
        p.dot(int(x0 + (x1 - x0) * i / max(n, 1)), int(y0 + (y1 - y0) * i / max(n, 1)), col)


def finish(cv, p, tx, icons, name, post=None):
    p.onto(cv, S)
    for ic in icons:
        icon(cv, *ic)
    if post:
        post(cv)
    for t in tx:
        x, y, s, col = t[:4]
        anchor = t[4] if len(t) > 4 else "l"
        if len(t) > 5 and t[5] == "ol":
            W.outlined(cv, x, y, s, col, anchor=anchor)
        else:
            cv.text(x, y, s, col, anchor=anchor)
    cv.save(name)


def detail(p, tx, icons, sk, x, y, w, h, big=24):
    SK.box(p, sk, x, y, w, h, 21)
    icons.append((43, x + 8, y + 8, big, 1))
    tx += [(x + big + 14, y + 9, "帯電", sk.acc), (x + big + 14, y + 21, "発動 ・ Lv 0/5", sk.soft)]
    yy = y + big + 16
    for i, (k, v) in enumerate((("マナ", "12"), ("待ち", "8 秒"))):
        tx += [(x + 8, yy + i * 11, k, sk.soft), (x + w - 8, yy + i * 11, v, sk.ink, "r")]
    tx += [(x + 8, yy + 26, "雷をまとい、次の 3 回の", sk.ink), (x + 8, yy + 37, "攻撃に雷を足す。", sk.ink)]
    # 習得の釦
    bx, by = x + 8, y + h - 24
    SK.box(p, sk, bx, by, w - 16, 18, 22)
    tx.append((x + w / 2, by + 5, "覚える (SP 1)", sk.acc, "c"))


def foot(p, tx, icons, sk, x, y, w):
    SK.box(p, sk, x, y, w, 30, 23)
    tx += [(x + 8, y + 6, "SP", sk.soft), (x + 24, y + 6, "11", GOLD), (x + 8, y + 17, "マナ 20/20", sk.soft)]
    keys = ["R", "G", "V", "Z"]
    for i, k in enumerate(keys):
        sx = x + 74 + i * 24
        K.well(p, sx, y + 5, 20, 20, K.mix(sk.card, (0, 0, 0), 0.35), K.mix(sk.card, (0, 0, 0), 0.6), K.mix(sk.card, (255, 255, 255), 0.18))
        tx.append((sx + 19, y + 17, k, hx("F4F0E6"), "r", "ol"))
    icons.append((41, 76 + x, y + 7, 16, 2))
    tx.append((x + 176, y + 6, "秘伝", sk.soft))
    for i in range(2):
        K.well(p, x + 176 + i * 18, y + 15, 14, 11, K.mix(sk.card, (0, 0, 0), 0.35), K.mix(sk.card, (0, 0, 0), 0.6), K.mix(sk.card, (255, 255, 255), 0.18))


def tabs(p, cv, sk, tx, x, y):
    SK.tabs(p, cv, sk, x, y, ["記録", "技", "旅"], 1, tx)


# ================================================================ SA 縦の枝
def sa():
    sk = SKIN
    cv = world(0.3)
    p = K.P(GW, GH)
    tx, icons = [], []
    SK.box(p, sk, 8, 24, 254, 160, 30)
    tabs(p, cv, sk, tx, 16, 24)
    tx += [(254, 14, "魔法使い ・ 星読み", hx("F4F0E6"), "r", "ol")]
    for b, (name, nodes) in enumerate(BR):
        cx = 50 + b * 84
        tx.append((cx, 32, name + "の枝", sk.acc, "c"))
        for i, (ic, st) in enumerate(nodes):
            y = 44 + i * 25
            if i:
                line(p, cx, y - 9, cx, y - 1, st > 0 and nodes[i - 1][1] == 2)
            sz = 20 if i in (0, 2, 4) else 14
            ring(p, cx - sz // 2, y, sz, st, (b, i) == SEL)
            icons.append((ic, cx - sz // 2, y, sz, st))
        tx.append((cx, 172, "%d/5" % sum(1 for _, s in nodes if s == 2), sk.soft, "c"))
    detail(p, tx, icons, sk, 270, 24, 122, 160)
    foot(p, tx, icons, sk, 8, 190, 254)
    SK.box(p, sk, 270, 190, 122, 30, 24)
    tx += [(278, 196, "型 1 ・ 2", sk.soft), (384, 196, "保存", sk.acc, "r"), (278, 207, "振り直す", sk.soft), (384, 207, "試す", sk.acc, "r")]
    finish(cv, p, tx, icons, "sa.png")


# ================================================================ SB 星座
def sb():
    sk = SKIN
    cv = world(0.12, 10)
    p = K.P(GW, GH)
    tx, icons = [], []
    # 夜空の星
    import random
    rnd = random.Random(7)
    for _ in range(90):
        p.dot(rnd.randint(0, GW - 1), rnd.randint(0, GH - 1), rnd.choice([hx("3A4058"), hx("6A7090"), hx("C8D0E8")]))
    cx, cy = 150, 106
    tx += [(16, 12, "星読み", GOLD, "l", "ol"), (16, 24, "魔法使い", hx("A8B0C8"))]
    # 3 本の枝は真ん中の星から三方に伸びる星座
    import math
    centre = (cx, cy)
    p.rect(cx - 1, cy - 1, 3, 3, GOLD)
    for b, (name, nodes) in enumerate(BR):
        ang = -math.pi / 2 + b * 2 * math.pi / 3
        prev = centre
        for i, (ic, st) in enumerate(nodes):
            r = 22 + i * 18
            wob = (0.25 if i % 2 else -0.2) * (1 if b != 1 else -1)
            x = cx + r * math.cos(ang + wob * (i > 0)) * 1.4
            y = cy + r * math.sin(ang + wob * (i > 0))
            line(p, prev[0], prev[1], x, y, st > 0)
            prev = (x, y)
            sz = 18 if i in (0, 2, 4) else 12
            ring(p, int(x - sz / 2), int(y - sz / 2), sz, st, (b, i) == SEL)
            icons.append((ic, int(x - sz / 2), int(y - sz / 2), sz, st))
        lx = cx + 112 * math.cos(ang) * 1.4
        ly = cy + 112 * math.sin(ang)
        tx.append((max(30, min(270, lx)), max(40, min(200, ly + (8 if b == 0 else -4))), name, hx("C8D0E8"), "c", "ol"))
    detail(p, tx, icons, sk, 280, 14, 112, 156)
    foot(p, tx, icons, sk, 70, 190, 220)
    tx += [(392, 186, "型 1 ・ 2   振り直す", hx("A8B0C8"), "r", "ol"), (392, 206, "K 閉じる", hx("A8B0C8"), "r", "ol")]
    finish(cv, p, tx, icons, "sb.png")


# ================================================================ SC 人物と菱形
def sc():
    sk = SKIN
    cv = world(0.22)
    p = K.P(GW, GH)
    tx, icons = [], []
    # 菱形の格子 (左)。3 本の枝を菱形の札の縦の列に、互い違いに置く
    ox, oy = 112, 98

    def diamond(x, y, r, col):
        for yy in range(-r, r + 1):
            w = r - abs(yy)
            p.hl(x - w, y + yy, 2 * w + 1, col)
    cols = [60, 112, 164]
    for b, (name, nodes) in enumerate(BR):
        pts = []
        for i, (ic, st) in enumerate(nodes):
            x = cols[b] + (12 if i % 2 else -12)
            y = 168 - i * 31
            pts.append((x, y, ic, st, (b, i)))
        for (x0, y0, _, _, _), (x1, y1, _, st, _) in zip(pts, pts[1:]):
            line(p, x0, y0, x1, y1, st > 0)
        for x, y, ic, st, key in pts:
            col = GOLD if key == SEL else (hx("8FE0F0") if st == 1 else (hx("A89060") if st == 2 else DIM))
            diamond(x, y, 15, col)
            diamond(x, y, 13, (18, 18, 24))
            icons.append((ic, x - 8, y - 8, 16, st))
    tx += [(ox, 20, "星読み ・ 技", GOLD, "c", "ol")]
    for b, (name, _) in enumerate(BR):
        tx.append((cols[b], 190, name, hx("C8D0E8"), "c", "ol"))
    # 右: 人物の大きな姿と、選んだ技の小さな札
    SK.box(p, sk, 288, 14, 104, 118, 31)
    tx += [(296, 20, "Dev", sk.acc), (296, 31, "Lv 12 魔法使い", sk.soft)]
    for i, (k, v) in enumerate((("知恵", "18"), ("精神", "24"), ("体", "9"), ("技", "11"))):
        tx += [(296, 46 + i * 11, k, sk.soft), (384, 46 + i * 11, v, sk.ink, "r")]
    tx += [(296, 94, "SP 11 ・ マナ 20", GOLD), (296, 108, "R G V Z", sk.soft)]
    for i in range(4):
        pass
    SK.box(p, sk, 200, 140, 192, 72, 32)
    icons.append((43, 208, 148, 20, 1))
    tx += [(234, 148, "帯電", sk.acc), (234, 159, "発動 ・ マナ 12 ・ 待ち 8 秒", sk.soft), (208, 174, "雷をまとい、次の 3 回の攻撃に", sk.ink), (208, 185, "雷を足す。", sk.ink), (384, 198, "長押しで覚える (SP 1)", GOLD, "r")]

    def post(cv):
        d = Image.open(os.path.join(R.ROOT, "docs/review/ui_inv/doll.png")) if os.path.exists(os.path.join(R.ROOT, "docs/review/ui_inv/doll.png")) else None
        if DOLL and os.path.exists(DOLL):
            im = Image.open(DOLL).convert("RGBA")
            h = 120
            w = int(im.width * h / im.height)
            im = im.resize((w * S, h * S), Image.NEAREST)
            cv.im.alpha_composite(im, (int(232 * S), int(16 * S)))
    finish(cv, p, tx, icons, "sc.png", post)


# ================================================================ SD 一覧と札
def sd():
    sk = SKIN
    cv = world(0.4)
    p = K.P(GW, GH)
    tx, icons = [], []
    SK.box(p, sk, 8, 24, 200, 160, 40)
    SK.tabs(p, cv, sk, 16, 24, ["雷", "火", "潮", "受け身"], 0, tx)
    rows = [("轟き", 41, 2, 5, 3), ("雷雲", 30, 2, 5, 1), ("帯電", 43, 1, 5, 0), ("落雷の印", 15, 0, 3, 0), ("天の目", 22, 0, 1, 0)]
    for i, (n, ic, st, mx, lv) in enumerate(rows):
        y = 34 + i * 28
        if i == 2:
            p.rect(12, y - 2, 192, 26, K.mix(sk.face, sk.acc, 0.22))
        icons.append((ic, 16, y, 22, st))
        tx += [(44, y + 2, n, sk.acc if i == 2 else (sk.ink if st else sk.soft))]
        for k in range(mx):
            p.rect(44 + k * 8, y + 15, 6, 4, GOLD if k < lv else K.mix(sk.card, (0, 0, 0), 0.4))
        tx.append((198, y + 6, "Lv 6 で開く" if st == 0 and i == 3 else ("Lv 9 で開く" if st == 0 else ""), sk.soft, "r"))
    detail(p, tx, icons, sk, 214, 24, 178, 160, 28)
    foot(p, tx, icons, sk, 8, 190, 254)
    SK.box(p, sk, 270, 190, 122, 30, 24)
    tx += [(278, 196, "型 1 ・ 2", sk.soft), (384, 196, "保存", sk.acc, "r"), (278, 207, "振り直す", sk.soft), (384, 207, "試す", sk.acc, "r")]
    finish(cv, p, tx, icons, "sd.png")


# ================================================================ SE 根から伸びる木
def se():
    sk = SKIN
    cv = world(0.16, 8)
    p = K.P(GW, GH)
    tx, icons = [], []
    # 幹 (下) から上へ。段ごとに「Lv で開く」の門
    trunk = (150, 206)
    tiers = [190, 150, 110, 70, 32]
    for t, y in enumerate(tiers):
        p.hl(40, y + 10, 220, hx("3A3A44"))
        tx.append((6, y + 6, "Lv %d" % (1 + t * 4), GOLD if t < 3 else DIM, "l", "ol"))
    tx.append((26, 0, "", sk.soft))
    pos = {}
    for b, (name, nodes) in enumerate(BR):
        for i, (ic, st) in enumerate(nodes):
            x = 150 + (b - 1) * (40 + i * 12)
            y = tiers[i] - 4
            pos[(b, i)] = (x, y)
    for b, (name, nodes) in enumerate(BR):
        prev = trunk
        for i, (ic, st) in enumerate(nodes):
            x, y = pos[(b, i)]
            for k in range(3):
                line(p, prev[0] + k - 1, prev[1], x + k - 1, y + 8, st > 0)
            prev = (x, y)
    for b, (name, nodes) in enumerate(BR):
        for i, (ic, st) in enumerate(nodes):
            x, y = pos[(b, i)]
            sz = 18 if i in (0, 2, 4) else 13
            ring(p, x - sz // 2, y - sz // 2 + 4, sz, st, (b, i) == SEL)
            icons.append((ic, x - sz // 2, y - sz // 2 + 4, sz, st))
        tx.append((pos[(b, 4)][0], 14, name, hx("C8D0E8"), "c", "ol"))
    p.rect(142, 204, 16, 6, hx("6A4A2A"))
    detail(p, tx, icons, sk, 270, 14, 122, 150)
    SK.box(p, sk, 270, 170, 122, 48, 41)
    tx += [(278, 176, "SP 11 ・ マナ 20/20", GOLD), (278, 188, "枠 R G V Z ・ 秘伝 2", sk.soft), (278, 200, "型 1・2 ・ 振り直す", sk.soft)]
    finish(cv, p, tx, icons, "se.png")


def sheet():
    w, h = 800, 450
    names = ("sa", "sb", "sc", "sd", "se")
    out = Image.new("RGB", (w * 2 + 8, h * 3 + 16), (8, 8, 10))
    for i, n in enumerate(names):
        out.paste(Image.open(os.path.join(OUT, n + ".png")).resize((w, h), Image.LANCZOS), ((i % 2) * (w + 8), (i // 2) * (h + 8)))
    out.save(os.path.join(OUT, "sheet.png"), optimize=True)


DOLL = None


def main():
    global F, BG, DOLL
    ap = argparse.ArgumentParser()
    ap.add_argument("--font", required=True)
    ap.add_argument("--bg", required=True)
    ap.add_argument("--doll", default="")
    a = ap.parse_args()
    F = R.Font(a.font)
    R.F = F
    W.F = F
    SK.F = F
    BG, DOLL = a.bg, a.doll
    os.makedirs(OUT, exist_ok=True)
    for fn in (sa, sb, sc, sd, se):
        fn()
    sheet()
    print("wrote", OUT)


if __name__ == "__main__":
    main()
