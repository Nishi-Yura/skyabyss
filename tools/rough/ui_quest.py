# -*- coding: utf-8 -*-
# 頼みの帳 4 案 (12/01): QA 人の札 (ゴースト・オブ・ツシマ) / QB 三段の帳 (ウィッチャー 3・BotW) / QC 地図と頼み (Horizon・サイバーパンク) / QD 小さな手帳 (Stardew・DQ XI)。
# 皮は店 (ui_o3_skins) と同じ部品で、場所で替わる。見本は鯨見の町の皮。分析は docs/review/ui_quest/QUEST.md。
# python -I tools/rough/ui_quest.py --font <フォルダ> --bg <町の背景のフォルダ>
import argparse
import os
import sys

from PIL import Image, ImageEnhance, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ui_rough_1130 as R  # noqa: E402
import ui_px_kit as K  # noqa: E402
import ui_rough_1201c as C  # noqa: E402
import ui_rough_1202 as L  # noqa: E402
import ui_o3_skins as SK  # noqa: E402
import ui_w1 as W  # noqa: E402

S = R.S
GW, GH = R.GW, R.GH
OUT = os.path.join(R.ROOT, "docs/review/ui_quest")
R.OUT = OUT
hx = C.hx
F = None
BG = None
FACES = os.path.join(R.ROOT, "src/main/resources/assets/skyabyss/textures/gui/npc/face")
SKIN = next(s for s in SK.SKINS if s.key == "whale_town")

QUESTS = [  # (題, 種類, 頼んだ人の顔, 頼んだ人, 次の一歩)
    ("雲の下の歌", "メイン", "storyteller", "語り部", "歌に耳をすまし、岩鯨を探す"),
    ("師範の稽古", "サブ", "attendant_training_master", "師範", "訓練場で型を三つ見せる"),
    ("潮だまりの見回り", "日替わり", "attendant_food_vendor", "屋台の女将", "潮だまりの蟹を 6 匹"),
    ("鯨追いの組合へ", "サブ", "whale_chaser", "イサナ", "組合の板で名を書く"),
    ("熾の鼓動をもう一度", "週替わり", "attendant_smith", "鍛冶屋", "余燼の背で心臓の欠片を拾う"),
]
QSEL = 0
BODY = ["支度はととのった。鉄を着て、研いだ刃と盾を持っている。", "前の旅人と同じ身なりだ。歌の主は、空を泳ぐ岩の鯨だという。",
        "ときどき雲の下まで降りてきて、鎖を垂らす。"]
STEPS = [("語り部と話す", True), ("鍛冶場で旅装をそろえる", True), ("歌に耳をすまし、岩鯨を探す", False)]


def world(dark=0.55, blur=2):
    im = Image.open(os.path.join(BG, "bg_hutkeeper.png")).convert("RGB")
    if blur:
        im = im.filter(ImageFilter.GaussianBlur(blur * 2))
    im = ImageEnhance.Brightness(im).enhance(dark).resize((GW * S, GH * S), Image.LANCZOS)
    return R.Cv(im, F)


def face(cv, name, x, y, size):
    im = Image.open(os.path.join(FACES, name + "_neutral.png")).convert("RGBA").resize((size * S, size * S), Image.NEAREST)
    cv.im.alpha_composite(im, (int(x * S), int(y * S)))


def well_face(p, sk, x, y, s):
    K.rounded(p, x - 1, y - 1, s + 2, s + 2, 2, sk.edge)
    p.rect(x, y, s, s, K.mix(sk.face, (0, 0, 0), 0.35))


def check(p, x, y, done, sk):
    p.rect(x, y, 7, 7, sk.edge)
    p.rect(x + 1, y + 1, 5, 5, sk.card)
    if done:
        p.sprite([".....", "....#", "#..#.", ".##..", "....."], x + 1, y + 1, {"#": sk.acc})


def chip(p, cv, sk, x, y, s, tx):
    w = int(cv.tw(s)) + 8
    K.rounded(p, x - w, y, w, 11, 2, K.mix(sk.face, (0, 0, 0), 0.18))
    tx.append((x - w / 2, y + 2, s, sk.soft, "c"))


def finish(cv, p, tx, its, faces, name, extra=None):
    p.onto(cv, S)
    if extra:
        extra(cv)
    for f in faces:
        face(cv, *f)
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


def btn(p, cv, sk, x, y, w, label, main, tx):
    top = K.button(p, x, y, w, 19, SK.SKINS[0].tag if False else (sk.tag if main else [K.light(sk.face, 0.2), sk.face, K.mix(sk.face, (0, 0, 0), 0.15), sk.edge]),
                   "main" if main else "sub", outline=sk.edge)
    tx.append((x + w / 2, top + 4, label, sk.tag_ink if main else sk.ink, "c"))


# ================================================================ QA 人の札
def qa():
    sk = SKIN
    cv = world()
    p = K.P(GW, GH)
    tx, its, fc = [], [], []
    # 左: 章の札 (紋・章の名・進み)
    SK.box(p, sk, 10, 14, 118, 198, 3)
    L.chapter_emblem(p, 69, 48, 22)
    tx += [(69, 76, "一章", sk.soft, "c"), (69, 88, "岩鯨の背", sk.acc, "c"), (69, 104, "頼み 5 ・ 済み 7", sk.ink, "c")]
    p.hl(20, 118, 98, K.mix(sk.face, (0, 0, 0), 0.2))
    for i, (s, n, on) in enumerate((("メイン", 1, True), ("サブ", 2, False), ("日替わり", 1, False), ("週替わり", 1, False), ("済み", 7, False))):
        y = 124 + i * 15
        if on:
            p.sprite(["#..", "##.", "###", "##.", "#.."], 20, y + 2, {"#": sk.acc})
        tx += [(28, y, s, sk.acc if on else sk.ink), (118, y, str(n), sk.soft, "r")]
    # 右: 頼みの札 (頼んだ人の顔・題・次の一歩)。選んだ札は開いて中身
    y = 14
    for i, (ttl, kind, fn, who, step) in enumerate(QUESTS[:4]):
        on = i == QSEL
        h = 108 if on else 28
        SK.card(p, sk, 136, y, 254, h, on, 40 + i)
        well_face(p, sk, 142, y + 3, 22)
        fc.append((fn, 142, y + 3, 22))
        tx += [(170, y + 5, ttl, sk.acc if on else sk.ink), (170, y + 17, "依頼: " + who + " ・ " + step, sk.soft)]
        chip(p, cv, sk, 384, y + 4, kind, tx)
        if on:
            for j, ln in enumerate(BODY[:2]):
                tx.append((144, y + 32 + j * 11, ln, sk.ink))
            for j, (s, d) in enumerate(STEPS):
                check(p, 145, y + 58 + j * 11, d, sk)
                tx.append((156, y + 57 + j * 11, s, sk.soft if d else sk.ink))
            tx.append((144, y + 91, "報酬: 経験値 120 ・ 鐘銭 30", sk.soft))
            btn(p, cv, sk, 276, y + 84, 52, "地図で見る", False, tx)
            btn(p, cv, sk, 332, y + 84, 52, "追跡する", True, tx)
        y += h + 3
    finish(cv, p, tx, its, fc, "qa.png")


# ================================================================ QB 三段の帳
def qb():
    sk = SKIN
    cv = world()
    p = K.P(GW, GH)
    tx, its, fc = [], [], []
    SK.box(p, sk, 8, 22, 384, 192, 5)
    SK.tabs(p, cv, sk, 16, 22, ["メイン", "サブ", "日替わり", "週替わり", "済み"], 0, tx)
    tx.append((384, 9, "一章 岩鯨の背", sk.acc, "r", "ol"))
    # 1 段目: 一覧
    y = 30
    tx.append((16, y, "一章", sk.soft))
    y += 13
    for i, (ttl, kind, fn, who, step) in enumerate(QUESTS):
        on = i == QSEL
        if on:
            p.sprite(["#..", "##.", "###", "##.", "#.."], 14, y + 2, {"#": sk.acc})
        tx += [(22, y, ttl, sk.acc if on else sk.ink), (22, y + 10, kind, sk.soft)]
        y += 24
    p.vl(126, 30, 176, K.mix(sk.face, (0, 0, 0), 0.2))
    # 2 段目: 題・頼んだ人・やること・報酬
    well_face(p, sk, 134, 32, 28)
    fc.append(("storyteller", 134, 32, 28))
    tx += [(168, 34, "雲の下の歌", sk.acc), (168, 46, "依頼: 語り部", sk.soft), (134, 68, "やること", sk.acc)]
    for j, (s, d) in enumerate(STEPS):
        check(p, 135, 82 + j * 13, d, sk)
        tx.append((146, 81 + j * 13, s, sk.soft if d else sk.ink))
    tx += [(134, 126, "報酬", sk.acc), (134, 138, "経験値 120", sk.ink), (134, 149, "鐘銭 30", sk.ink)]
    p.vl(262, 30, 176, K.mix(sk.face, (0, 0, 0), 0.2))
    # 3 段目: 物語の文
    lines = ["支度はととのった。", "鉄を着て、研いだ刃と", "盾を持っている。", "前の旅人と同じ", "身なりだ。", "", "歌の主は、空を泳ぐ", "岩の鯨だという。", "ときどき雲の下まで", "降りてきて、鎖を垂らす。"]
    for j, ln in enumerate(lines):
        tx.append((270, 34 + j * 12, ln, sk.ink))
    btn(p, cv, sk, 276, 188, 52, "地図で見る", False, tx)
    btn(p, cv, sk, 332, 188, 52, "追跡する", True, tx)
    finish(cv, p, tx, its, fc, "qb.png")


# ================================================================ QC 地図と頼み
def qc():
    sk = SKIN
    cv = world()
    p = K.P(GW, GH)
    tx, its, fc = [], [], []
    SK.box(p, sk, 8, 22, 148, 192, 7)
    SK.tabs(p, cv, sk, 14, 22, ["メイン", "サブ", "日替わり"], 0, tx)
    y = 32
    for i, (ttl, kind, fn, who, step) in enumerate(QUESTS):
        on = i == QSEL
        if on:
            p.sprite(["#..", "##.", "###", "##.", "#.."], 13, y + 7, {"#": sk.acc})
        well_face(p, sk, 20, y + 2, 18)
        fc.append((fn, 20, y + 2, 18))
        tx += [(42, y + 2, ttl, sk.acc if on else sk.ink), (42, y + 13, step[:10] + ("…" if len(step) > 10 else ""), sk.soft)]
        y += 30
    # 右上: 地図 (行き先の印と道)
    SK.box(p, sk, 162, 10, 230, 118, 8)
    # 右下: 題・やること・報酬・釦
    SK.box(p, sk, 162, 132, 230, 82, 9)
    tx += [(172, 140, "雲の下の歌 ・ 依頼: 語り部", sk.acc), (172, 153, "次: 歌に耳をすまし、岩鯨を探す", sk.ink), (172, 165, "ここから北東へ 340 ブロック", sk.soft),
           (172, 181, "報酬: 経験値 120 ・ 鐘銭 30", sk.soft)]
    btn(p, cv, sk, 276, 189, 52, "地図を開く", False, tx)
    btn(p, cv, sk, 332, 189, 52, "追跡する", True, tx)

    def extra(cv2):
        R.map_view(cv2, 168, 16, 218, 106, 2)
        q = K.P(GW, GH)
        # 行き先の印と点線の道
        for k in range(0, 50, 3):
            q.dot(277 + k, 69 - k // 2, (255, 230, 150))
        q.sprite(["..###..", ".#####.", "#######", ".#####.", "..###..", "...#..."], 324, 38, {"#": sk.acc})
        q.onto(cv2, S)
    finish(cv, p, tx, its, fc, "qc.png", extra)


# ================================================================ QD 小さな手帳
def qd():
    sk = SKIN
    cv = world(0.45)
    p = K.P(GW, GH)
    tx, its, fc = [], [], []
    # 革の表紙と二枚の頁 (骨の色の頁、真ん中に綴じ糸)、上にしおりの紐
    K.rounded(p, 60, 18, 280, 194, 4, hx("1A0E08"))
    K.rounded(p, 61, 19, 278, 192, 3, hx("5A3420"))
    K.dither_fill(p, 63, 21, 274, 188, hx("5A3420"), hx("6A4028"), 0.2)
    for x0 in (68, 202):
        K.rounded(p, x0, 24, 130, 182, 2, hx("3A2412"))
        p.rect(x0 + 1, 25, 128, 180, hx("E6DCC4"))
        p.rect(x0 + 1, 25, 128, 2, hx("F4ECD8"))
    p.vl(200, 24, 182, hx("3A2412"))
    p.vl(201, 24, 182, hx("A89878"))
    p.rect(176, 12, 5, 30, hx("9A3E22"))
    p.sprite(["#.#", "###"][::-1], 176, 41, {"#": hx("9A3E22")})
    tx += [(133, 30, "留まる者の手帳", hx("6E5636"), "c"), (133, 42, "一章 岩鯨の背", hx("9A3E22"), "c")]
    p.hl(78, 54, 110, hx("B8A888"))
    y = 60
    for i, (ttl, kind, fn, who, step) in enumerate(QUESTS):
        on = i == QSEL
        check(p, 78, y + 2, i == 3, sk)
        tx += [(90, y, ttl, hx("9A3E22") if on else hx("2E2014")), (90, y + 10, kind + " ・ " + who, hx("7A6646"))]
        if on:
            p.hl(90, y + 19, int(cv.tw(ttl)), hx("9A3E22"))
        y += 26
    # 右の頁: 頼んだ人の顔 (枠の絵)・文・やること
    p.rect(212, 32, 28, 28, hx("3A2412"))
    fc.append(("storyteller", 213, 33, 26))
    tx += [(246, 34, "雲の下の歌", hx("9A3E22")), (246, 46, "語り部より", hx("7A6646"))]
    for j, ln in enumerate(["支度はととのった。歌の主", "は、空を泳ぐ岩の鯨だと", "いう。雲の下まで降りて", "きて、鎖を垂らす。"]):
        tx.append((212, 68 + j * 11, ln, hx("2E2014")))
    for j, (s, d) in enumerate(STEPS):
        check(p, 213, 120 + j * 12, d, sk)
        tx.append((224, 119 + j * 12, s[:11], hx("7A6646") if d else hx("2E2014")))
    tx.append((212, 162, "報酬: 経験値 120・鐘銭 30", hx("7A6646")))
    btn(p, cv, sk, 268, 180, 62, "追跡する", True, tx)
    finish(cv, p, tx, its, fc, "qd.png")


def sheet():
    w, h = 800, 450
    out = Image.new("RGB", (w * 2 + 8, h * 2 + 8), (8, 8, 10))
    for i, n in enumerate(("qa", "qb", "qc", "qd")):
        out.paste(Image.open(os.path.join(OUT, n + ".png")).resize((w, h), Image.LANCZOS), ((i % 2) * (w + 8), (i // 2) * (h + 8)))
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
    SK.F = F
    BG = a.bg
    os.makedirs(OUT, exist_ok=True)
    qa()
    qb()
    qc()
    qd()
    sheet()
    print("wrote", OUT)


if __name__ == "__main__":
    main()
