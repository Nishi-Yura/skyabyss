# -*- coding: utf-8 -*-
# 持ち物 4 案 (12/01): IA 人物と装備の柱 (ウィッチャー 3・サイバーパンク) / IB 格子と姿 (ゼルダ BotW・TotK) /
# IC 帳と姿 (ドラクエ XI・エルデンリング) / ID 小さな箱 (Stardew・バニラ)。皮は場所で替わる (見本は岩鯨の背)。
# 升の並び (袋 9×3 + 手もと 9・装備 4・逆手・装飾 3・技の枠 4) は本物の持ち物と同じ数。分析は docs/review/ui_inv/INV.md。
# python -I tools/rough/ui_inv.py --font <フォルダ> --bg <町の背景のフォルダ> --doll <人物の姿の絵>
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
OUT = os.path.join(R.ROOT, "docs/review/ui_inv")
R.OUT = OUT
hx = C.hx
F = None
BG = None
DOLL = None
SKIN = next(s for s in SK.SKINS if s.key == "whale_back")

BAG = ["rock_whetstone", "stone_whale_call", "bone_chip", "rock_shell_scrap", None, None, "salt_crystal", None, None,
       None, "stone_whale_shard", None, None, None, None, None, None, None,
       None, None, None, None, None, None, None, None, None]
HOT = ["whale_road_boots", None, None, None, None, None, None, None, None]
ARMOR = [("頭", "whale_road_helmet"), ("胴", "whale_road_chestplate"), ("脚", "whale_road_leggings"), ("足", "whale_road_boots")]


def world():
    im = Image.open(os.path.join(BG, "bg_hutkeeper.png")).convert("RGB").filter(ImageFilter.GaussianBlur(6))
    im = ImageEnhance.Brightness(im).enhance(0.5).resize((GW * S, GH * S), Image.LANCZOS)
    return R.Cv(im, F)


def slot(p, sk, x, y, s=18, on=False):
    K.well(p, x, y, s, s, K.mix(sk.card, (0, 0, 0), 0.35), K.mix(sk.card, (0, 0, 0), 0.6), K.mix(sk.card, (255, 255, 255), 0.18))
    if on:
        for (a, b, w, h) in ((x - 1, y - 1, s + 2, 1), (x - 1, y + s, s + 2, 1), (x - 1, y - 1, 1, s + 2), (x + s, y - 1, 1, s + 2)):
            p.rect(a, b, w, h, sk.sel)


def grid(p, sk, its, x, y, items, cols, s=18, gap=1, sel=None):
    for i, it in enumerate(items):
        cx, cy = x + (i % cols) * (s + gap), y + (i // cols) * (s + gap)
        slot(p, sk, cx, cy, s, sel == i)
        if it:
            its.append((it, cx + (s - 16) // 2, cy + (s - 16) // 2, 16))


def doll(cv, x, y, h):
    im = Image.open(DOLL).convert("RGBA")
    w = int(im.width * h / im.height)
    im = im.resize((w * S, h * S), Image.NEAREST)
    cv.im.alpha_composite(im, (int(x * S), int(y * S)))


def stat(tx, sk, x, y, k, v):
    tx += [(x, y, k, sk.soft), (x + 70, y, v, sk.ink, "r")]


def bar(p, x, y, w, frac, col):
    p.rect(x, y, w, 4, (8, 10, 16))
    p.rect(x + 1, y + 1, int((w - 2) * frac), 2, col)


def finish(cv, p, tx, its, name, dolls=()):
    p.onto(cv, S)
    for d in dolls:
        doll(cv, *d)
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


TABS = ["持ち物", "旅袋", "封印の箱"]


def detail(p, cv, sk, tx, its, x, y, w, h=50):
    SK.box(p, sk, x, y, w, h, 77)
    its.append(("whale_road_chestplate", x + 6, y + 6, 16))
    tx += [(x + 26, y + 6, "鯨道の旅着", sk.acc), (x + 26, y + 17, "防具 ・ 防御力 +7", sk.soft), (x + 8, y + 30, "岩殻の肩当てを縫いつけた", sk.ink), (x + 8, y + 40, "旅の装い。", sk.ink)]


# ================================================================ IA 人物と装備の柱
def ia():
    sk = SKIN
    cv = world()
    p = K.P(GW, GH)
    tx, its = [], []
    SK.box(p, sk, 74, 22, 252, 200, 3)
    SK.tabs(p, cv, sk, 82, 22, TABS, 0, tx)
    # 左の柱: 装備 4 と逆手 / 右の柱: 装飾 3 と技の枠 4
    for i, (k, it) in enumerate(ARMOR):
        slot(p, sk, 84, 32 + i * 22, 20, i == 1)
        its.append((it, 86, 34 + i * 22, 16))
    slot(p, sk, 84, 124, 20)
    tx.append((94, 146, "逆手", sk.soft, "c"))
    for i in range(3):
        slot(p, sk, 296, 32 + i * 22, 20)
    its.append(("mount_whistle", 298, 34, 16))
    tx.append((306, 100, "装飾", sk.soft, "c"))
    for i in range(4):
        slot(p, sk, 296 - (0 if i < 2 else 0), 112 + i * 20, 18)
    tx.append((306, 192, "技", sk.soft, "c"))
    # 真ん中: 人物と名前・Lv・帯
    tx += [(200, 32, "Dev ・ Lv 12 魔法使い", sk.acc, "c")]
    bar(p, 140, 120, 120, 0.8, hx("D8505C"))
    bar(p, 140, 126, 120, 0.6, hx("4E8AE0"))
    tx += [(140, 132, "攻撃 10", sk.ink), (260, 132, "守り 7", sk.ink, "r")]
    # 下: 袋 9×3 と手もと 9
    grid(p, sk, its, 116, 144, BAG, 9, 18, 1)
    grid(p, sk, its, 116, 203, HOT, 9, 18, 1)
    finish(cv, p, tx, its, "ia.png", [(176, 42, 76)])


# ================================================================ IB 格子と姿
def ib():
    sk = SKIN
    cv = world()
    p = K.P(GW, GH)
    tx, its = [], []
    SK.box(p, sk, 8, 22, 194, 196, 4)
    SK.tabs(p, cv, sk, 16, 22, TABS, 0, tx)
    tx.append((20, 30, "袋", sk.soft))
    grid(p, sk, its, 18, 42, BAG, 9, 19, 1, sel=1)
    tx.append((20, 106, "手もと", sk.soft))
    grid(p, sk, its, 18, 118, HOT, 9, 19, 1)
    tx.append((20, 144, "作業台", sk.soft))
    grid(p, sk, its, 18, 156, [None] * 4, 2, 19, 1)
    slot(p, sk, 70, 166, 22)
    tx.append((60, 170, "→", sk.soft))
    # 右: 人物を大きく、体の横に装備の升 (頭・胴・脚・足)、その下に選んだ品
    for i, (k, it) in enumerate(ARMOR):
        y = 34 + i * 26
        slot(p, sk, 218, y, 20)
        its.append((it, 220, y + 2, 16))
        tx.append((244, y + 6, k, sk.soft, "l", "ol"))
    for i in range(3):
        slot(p, sk, 372, 34 + i * 26, 20)
    tx.append((382, 112, "装飾", sk.soft, "c", "ol"))
    tx += [(310, 26, "Dev ・ Lv 12", hx("F4F0E6"), "c", "ol")]
    detail(p, cv, sk, tx, its, 214, 166, 178)
    finish(cv, p, tx, its, "ib.png", [(266, 34, 128)])


# ================================================================ IC 帳と姿
def ic():
    sk = SKIN
    cv = world()
    p = K.P(GW, GH)
    tx, its = [], []
    SK.box(p, sk, 8, 22, 170, 196, 5)
    SK.tabs(p, cv, sk, 16, 22, TABS, 0, tx)
    rows = [("頭", "whale_road_helmet", "鯨道の旅帽", "+3"), ("胴", "whale_road_chestplate", "鯨道の旅着", "+7"), ("脚", "whale_road_leggings", "鯨道の脚当て", "+5"),
            ("足", "whale_road_boots", "鯨道の旅靴", "+2"), ("逆手", None, "なし", ""), ("装飾", "mount_whistle", "岩鯨の呼び笛", ""), ("装飾", None, "なし", ""), ("装飾", None, "なし", "")]
    for i, (k, it, nm, v) in enumerate(rows):
        y = 32 + i * 17
        on = i == 1
        if on:
            p.sprite(["#..", "##.", "###", "##.", "#.."], 13, y + 5, {"#": sk.acc})
        slot(p, sk, 20, y, 16)
        if it:
            its.append((it, 20, y, 16))
        tx += [(40, y + 4, k, sk.soft), (64, y + 4, nm, sk.acc if on else (sk.ink if it else sk.soft)), (172, y + 4, v, sk.ink, "r")]
    p.hl(16, 172, 154, K.mix(sk.face, (255, 255, 255), 0.1))
    stat(tx, sk, 20, 178, "攻撃", "10")
    stat(tx, sk, 20, 190, "守り", "7  → 9", )
    tx.append((100, 190, "▲", hx("8FE0A0")))
    stat(tx, sk, 20, 202, "体力", "225")
    # 右: 人物と袋
    tx += [(232, 26, "Dev ・ Lv 12 魔法使い", hx("F4F0E6"), "c", "ol")]
    SK.box(p, sk, 222, 132, 172, 86, 6)
    grid(p, sk, its, 228, 138, BAG, 9, 18, 1)
    grid(p, sk, its, 228, 196, HOT, 9, 18, 1)
    detail(p, cv, sk, tx, its, 286, 34, 106)
    finish(cv, p, tx, its, "ic.png", [(196, 36, 92)])


# ================================================================ ID 小さな箱
def idd():
    sk = SKIN
    cv = world()
    p = K.P(GW, GH)
    tx, its = [], []
    # バニラの持ち物と同じ大きさの箱 (幅 176) を真ん中に。周りは世界が見える。左右に小さな札
    SK.box(p, sk, 112, 36, 176, 170, 8)
    SK.tabs(p, cv, sk, 120, 36, TABS, 0, tx)
    for i, (k, it) in enumerate(ARMOR):
        slot(p, sk, 120, 44 + i * 19, 18)
        its.append((it, 121, 45 + i * 19, 16))
    slot(p, sk, 184, 100, 18)
    p.rect(140, 44, 42, 74, K.mix(sk.card, (0, 0, 0), 0.5))
    # 作業台はない。その場所に装飾 3 (SkyInventoryScreen と同じ) と技の枠 4
    tx.append((206, 46, "装飾", sk.soft))
    for i in range(3):
        slot(p, sk, 206 + i * 19, 56, 18)
    its.append(("mount_whistle", 207, 57, 16))
    tx.append((206, 80, "技", sk.soft))
    for i in range(4):
        slot(p, sk, 206 + i * 19, 90, 18)
    grid(p, sk, its, 120, 124, BAG, 9, 18, 0)
    grid(p, sk, its, 120, 182, HOT, 9, 18, 0)
    # 左の札: 名前・Lv・帯・能力 / 右の札: 選んだ品
    SK.box(p, sk, 20, 36, 86, 90, 9)
    tx += [(28, 44, "Dev", sk.acc), (28, 55, "Lv 12 魔法使い", sk.soft)]
    bar(p, 28, 70, 70, 0.8, hx("D8505C"))
    bar(p, 28, 76, 70, 0.6, hx("4E8AE0"))
    stat(tx, sk, 28, 88, "攻撃", "10")
    stat(tx, sk, 28, 100, "守り", "7")
    detail(p, cv, sk, tx, its, 294, 36, 100, 90)
    finish(cv, p, tx, its, "id.png", [(150, 46, 70)])


# ================================================================ ID の左右の札 (12/01: 左は情報を増やす・鐘銭は必ず、右は案を並べる)
COIN = [".##.", "#oo#", "#oo#", ".##."]


def left_full(p, sk, tx):
    x, y = 20, 36
    SK.box(p, sk, x, y, 86, 170, 9)
    tx += [(x + 8, y + 8, "Dev", sk.acc), (x + 8, y + 19, "Lv 12 魔法使い", sk.soft)]
    tx += [(x + 8, y + 31, "経験", sk.soft), (x + 78, y + 31, "62%", sk.ink, "r")]
    bar(p, x + 8, y + 41, 70, 0.62, hx("E0B050"))
    tx += [(x + 8, y + 49, "体力", sk.soft), (x + 78, y + 49, "180/225", sk.ink, "r")]
    bar(p, x + 8, y + 59, 70, 0.8, hx("D8505C"))
    tx += [(x + 8, y + 67, "マナ", sk.soft), (x + 78, y + 67, "54/90", sk.ink, "r")]
    bar(p, x + 8, y + 77, 70, 0.6, hx("4E8AE0"))
    p.hl(x + 6, y + 87, 74, K.mix(sk.face, (255, 255, 255), 0.12))
    for i, (k, v) in enumerate((("攻撃", "10"), ("守り", "7"), ("会心", "5%"), ("速さ", "100"))):
        tx += [(x + 8, y + 93 + i * 11, k, sk.soft), (x + 78, y + 93 + i * 11, v, sk.ink, "r")]
    # 鐘銭: いつも左の札の下に
    p.rect(x + 4, y + 142, 78, 22, K.mix(sk.card, (0, 0, 0), 0.35))
    p.hl(x + 4, y + 142, 78, sk.rim)
    p.sprite(COIN, x + 10, y + 149, {"#": hx("8A6A20"), "o": hx("E8C060")})
    tx += [(x + 20, y + 148, "鐘銭", sk.soft), (x + 78, y + 148, "1,250", hx("E8C060"), "r")]


def right_card(p, sk, tx, its, kind):
    x, y, w = 294, 36, 100
    SK.box(p, sk, x, y, w, 170, 10)
    L = lambda i: y + 8 + i * 11
    if kind == "item":
        its.append(("whale_road_chestplate", x + 6, y + 6, 16))
        tx += [(x + 26, y + 6, "鯨道の旅着", sk.acc), (x + 26, y + 17, "防具 ・ 胴", sk.soft)]
        tx += [(x + 8, L(3), "岩殻の肩当てを縫いつけた", sk.ink), (x + 8, L(4), "旅の装い。", sk.ink)]
        for i, (k, v) in enumerate((("守り", "+7"), ("体力", "+15"), ("強靭", "+1"))):
            tx += [(x + 8, L(6 + i), k, sk.soft), (x + 92, L(6 + i), v, sk.ink, "r")]
        tx += [(x + 8, L(11), "鯨道の装い 3/4", hx("8FE0A0")), (x + 8, L(13), "右クリック: 外す", sk.soft)]
    elif kind == "compare":
        its.append(("abyss_diver_chestplate", x + 6, y + 6, 16))
        tx += [(x + 26, y + 6, "潜り手の胸当て", sk.acc), (x + 26, y + 17, "袋の中 ・ 胴", sk.soft)]
        tx += [(x + 8, L(3), "いま着ている旅着と比べて", sk.soft)]
        rows = (("守り", "7 → 9", "▲"), ("体力", "225 → 240", "▲"), ("速さ", "100 → 94", "▼"), ("強靭", "1 → 3", "▲"))
        for i, (k, v, m) in enumerate(rows):
            col = hx("8FE0A0") if m == "▲" else hx("E07070")
            tx += [(x + 8, L(5 + i), k, sk.soft), (x + 80, L(5 + i), v, sk.ink, "r"), (x + 92, L(5 + i), m, col, "r")]
        tx += [(x + 8, L(10), "一式 3/4 → 1/4", hx("E07070")), (x + 8, L(13), "右クリック: 着ける", sk.soft)]
    elif kind == "set":
        tx += [(x + 8, L(0), "一式の効果", sk.soft), (x + 8, L(1), "鯨道の装い", sk.acc)]
        for i, (k, it) in enumerate(ARMOR):
            have = i < 3
            slot(p, sk, x + 8 + i * 21, L(3) - 2, 18)
            if have:
                its.append((it, x + 9 + i * 21, L(3) - 1, 16))
        tx += [(x + 92, L(4) + 2, "3/4", sk.ink, "r")]
        rows = (("2 つ", "歩く速さ +5%", True), ("3 つ", "岩鯨の背で", True), ("", "守り +2", True), ("4 つ", "落ちても", False), ("", "傷が浅い", False))
        for i, (k, v, on) in enumerate(rows):
            c = hx("8FE0A0") if on else K.mix(sk.soft, sk.card, 0.4)
            tx += [(x + 8, L(6 + i), k, c), (x + 32, L(6 + i), v, c)]
        tx += [(x + 8, L(13), "あと 1 つ: 鯨道の脚絆", sk.soft)]
    elif kind == "quest":
        tx += [(x + 8, L(0), "追いかけている頼み", sk.soft)]
        tx += [(x + 8, L(1) + 2, "岩鯨の笛", sk.acc), (x + 8, L(2) + 2, "頼んだ人: 見張り小屋の主", sk.soft)]
        tx += [(x + 8, L(4), "次: 背の上の祠で", sk.ink), (x + 8, L(5), "笛を吹く", sk.ink), (x + 8, L(6), "北東 ・ 120 歩", sk.soft)]
        p.hl(x + 6, L(8) - 2, 88, K.mix(sk.face, (255, 255, 255), 0.12))
        tx += [(x + 8, L(8), "要るもの", sk.soft)]
        its.append(("stone_whale_call", x + 8, L(9), 16))
        tx += [(x + 28, L(9) + 4, "呼び笛", sk.ink), (x + 92, L(9) + 4, "1/1", hx("8FE0A0"), "r")]
        tx += [(x + 8, L(13), "J: 頼みの帳", sk.soft)]
    elif kind == "skill":
        tx += [(x + 8, L(0), "技の枠 1", sk.soft), (x + 8, L(1), "霜の槍", sk.acc)]
        for i, (k, v) in enumerate((("マナ", "20"), ("待ち", "6 秒"), ("届く", "12 歩"))):
            tx += [(x + 8, L(3 + i), k, sk.soft), (x + 92, L(3 + i), v, sk.ink, "r")]
        tx += [(x + 8, L(7), "氷の槍を放ち、当たった", sk.ink), (x + 8, L(8), "相手を少し遅くする。", sk.ink)]
        tx += [(x + 8, L(10), "技の木 Lv 3/5", hx("8FE0A0")), (x + 8, L(13), "K: 技の木を開く", sk.soft)]


RIGHT = [("item", "選んだ品"), ("compare", "着けた品と比べる"), ("set", "一式の効果"), ("quest", "追いかけている頼み"), ("skill", "技の説明")]


def id_variant(kind, name):
    sk = SKIN
    cv = world()
    p = K.P(GW, GH)
    tx, its = [], []
    SK.box(p, sk, 112, 36, 176, 170, 8)
    SK.tabs(p, cv, sk, 120, 36, TABS, 0, tx)
    for i, (k, it) in enumerate(ARMOR):
        slot(p, sk, 120, 44 + i * 19, 18, on=(kind == "item" and i == 1))
        its.append((it, 121, 45 + i * 19, 16))
    slot(p, sk, 184, 100, 18)
    p.rect(140, 44, 42, 74, K.mix(sk.card, (0, 0, 0), 0.5))
    tx.append((206, 46, "装飾", sk.soft))
    for i in range(3):
        slot(p, sk, 206 + i * 19, 56, 18)
    its.append(("mount_whistle", 207, 57, 16))
    tx.append((206, 80, "技", sk.soft))
    for i in range(4):
        slot(p, sk, 206 + i * 19, 90, 18, on=(kind == "skill" and i == 0))
    grid(p, sk, its, 120, 124, BAG, 9, 18, 0, sel=(1 if kind == "compare" else None))
    grid(p, sk, its, 120, 182, HOT, 9, 18, 0)
    left_full(p, sk, tx)
    right_card(p, sk, tx, its, kind)
    finish(cv, p, tx, its, name, [(150, 46, 70)])


def sheet_r():
    w, h = 800, 450
    out = Image.new("RGB", (w * 2 + 8, h * 3 + 16), (8, 8, 10))
    for i, (k, _) in enumerate(RIGHT):
        out.paste(Image.open(os.path.join(OUT, "idr_" + k + ".png")).resize((w, h), Image.LANCZOS), ((i % 2) * (w + 8), (i // 2) * (h + 8)))
    out.save(os.path.join(OUT, "sheet_r.png"), optimize=True)


def sheet():
    w, h = 800, 450
    out = Image.new("RGB", (w * 2 + 8, h * 2 + 8), (8, 8, 10))
    for i, n in enumerate(("ia", "ib", "ic", "id")):
        out.paste(Image.open(os.path.join(OUT, n + ".png")).resize((w, h), Image.LANCZOS), ((i % 2) * (w + 8), (i // 2) * (h + 8)))
    out.save(os.path.join(OUT, "sheet.png"), optimize=True)


def main():
    global F, BG, DOLL
    ap = argparse.ArgumentParser()
    ap.add_argument("--font", required=True)
    ap.add_argument("--bg", required=True)
    ap.add_argument("--doll", required=True)
    a = ap.parse_args()
    F = R.Font(a.font)
    R.F = F
    W.F = F
    SK.F = F
    BG, DOLL = a.bg, a.doll
    os.makedirs(OUT, exist_ok=True)
    ia()
    ib()
    ic()
    idd()
    sheet()
    for k, _ in RIGHT:
        id_variant(k, "idr_" + k + ".png")
    sheet_r()
    print("wrote", OUT)


if __name__ == "__main__":
    main()
