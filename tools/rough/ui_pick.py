# -*- coding: utf-8 -*-
# 選ぶ画面 5 案 (12/01)。どの案も「職選び」と「挑戦の加護 (二枚)」の 2 枚を描く (同じ組み方を深い層の門・巡りの報いにも使う)。
# PA 人物と札の列 (Clair Obscur・Slay the Spire) / PB 並んだ柱 (Elden Ring・Path of Exile) / PC 声と申し出 (Hades) /
# PD 格子と札 (Into the Breach) / PE 立てた旗 (原神の報い・Slay the Spire の札選び)。
# 武器の絵は本物 (祠の武器 = 職の始めの武器)。分析は docs/review/ui_pick/PICK.md。
# python -I tools/rough/ui_pick.py --font <フォルダ> --bg <背景の絵 1 枚> --doll <人物の姿の絵>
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
OUT = os.path.join(R.ROOT, "docs/review/ui_pick")
R.OUT = OUT
hx = C.hx
F = None
BG = None
DOLL = None
SKIN = next(s for s in SK.SKINS if s.key == "whale_back")
GOLD = hx("E8C060")
CREAM = hx("F4F0E6")

JOBS = [("戦士", "E0A040", "shrine_sword", "剣と盾で前に立つ。敵の狙いを引く壁", "近い", 1),
        ("鍛冶師", "E07040", "shrine_hammer", "鎚と斧に火を宿す、重い一撃", "近い", 2),
        ("魔法使い", "A8A0F0", "shrine_staff", "杖で雷と火を放つ、遠い魔法の攻め", "遠い", 2),
        ("弓使い", "90D060", "shrine_bow", "遠くから射抜き、罠で縛る", "遠い", 2),
        ("暗殺者", "F06080", "shrine_dagger", "短剣で背後を突く、速い攻め", "近い", 3),
        ("呪術師", "50D0C0", "shrine_bell_staff", "唄で守り、呪いで弱らせる支え", "中", 3)]
PICK = 2
BOONS = [("力", "与えるダメージが", "15% 増える。", "E0A040"), ("守り", "受けるダメージが", "15% 減る。", "60B0E0")]


def world(bright=0.45, blur=5):
    im = Image.open(BG).convert("RGB").filter(ImageFilter.GaussianBlur(blur))
    im = ImageEnhance.Brightness(im).enhance(bright).resize((GW * S, GH * S), Image.LANCZOS)
    return R.Cv(im, F)


def doll(cv, x, y, h):
    im = Image.open(DOLL).convert("RGBA")
    w = int(im.width * h / im.height)
    cv.im.alpha_composite(im.resize((w * S, h * S), Image.NEAREST), (int(x * S), int(y * S)))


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


def pips(p, x, y, n, col, of=3):
    for i in range(of):
        p.rect(x + i * 7, y, 5, 5, col if i < n else (40, 40, 48))


def bell_btn(p, sk, tx, x, y, w, label):
    SK.box(p, sk, x, y, w, 18, 61)
    tx.append((x + w / 2, y + 5, label, sk.acc, "c"))


# ================================================================ PA 人物と札の列
def pa_job():
    sk = SKIN
    cv = world()
    p = K.P(GW, GH)
    tx, its = [], []
    n, col, wp, line, rng, dif = JOBS[PICK]
    # 左上に職の名を大きく、その下に一行と間合い・難しさ
    tx += [(18, 16, "職を選ぶ", hx("C8C4B8"), "l", "ol"), (18, 34, n, hx(col), "l", "ol"), (18, 50, line, CREAM, "l", "ol")]
    tx += [(18, 66, "間合い  " + rng, hx("C8C4B8"), "l", "ol"), (18, 78, "難しさ", hx("C8C4B8"), "l", "ol")]
    pips(p, 52, 80, dif, hx(col))
    its.append((wp, 18, 94, 32))
    tx += [(56, 100, "始めの武器", hx("C8C4B8"), "l", "ol"), (56, 112, "祠の杖", CREAM, "l", "ol")]
    # 下: 六枚の札。選んだ札は持ち上がる
    for i, (jn, jc, jw, *_r) in enumerate(JOBS):
        x = 18 + i * 46
        y = 170 if i != PICK else 162
        SK.box(p, sk, x, y, 40, 46, 62 + i)
        p.rect(x + 3, y + 3, 34, 2, hx(jc))
        its.append((jw, x + 12, y + 10, 16))
        tx.append((x + 20, y + 32, jn, sk.acc if i == PICK else sk.ink, "c"))
    bell_btn(p, sk, tx, 300, 196, 92, "この職で始める")
    finish(cv, p, tx, its, "pa_job.png", [(250, 30, 150)])


def pa_boon():
    sk = SKIN
    cv = world(0.35)
    p = K.P(GW, GH)
    tx, its = [], []
    tx += [(200, 18, "挑戦の加護", GOLD, "c", "ol"), (200, 32, "一つ選ぶ ・ 残り 30 秒", hx("C8C4B8"), "c", "ol")]
    for i, (n, a, b, c) in enumerate(BOONS):
        x = 112 + i * 96
        y = 58 if i == 0 else 66
        SK.box(p, sk, x, y, 80, 110, 70 + i)
        p.rect(x + 3, y + 3, 74, 2, hx(c))
        p.sprite(["..#..", ".###.", "#####", ".###.", "..#.."], x + 37, y + 18, {"#": hx(c)})
        tx += [(x + 40, y + 30, n, sk.acc if i == 0 else sk.ink, "c"), (x + 40, y + 52, a, sk.ink, "c"), (x + 40, y + 63, b, sk.ink, "c"), (x + 40, y + 92, "1" if i == 0 else "2", sk.soft, "c")]
    tx.append((200, 196, "押すか 1・2 で選ぶ。時間切れなら左", hx("C8C4B8"), "c", "ol"))
    finish(cv, p, tx, its, "pa_boon.png")


# ================================================================ PB 並んだ柱
def pb_job():
    sk = SKIN
    cv = world(0.3)
    p = K.P(GW, GH)
    tx, its = [], []
    tx += [(200, 8, "職を選ぶ", GOLD, "c", "ol")]
    w = 62
    for i, (n, c, wp, line, rng, dif) in enumerate(JOBS):
        x = 8 + i * (w + 2)
        on = i == PICK
        SK.box(p, sk, x, 22, w, 170, 80 + i)
        if not on:
            p.rect(x + 3, 25, w - 6, 164, K.mix(sk.face, (0, 0, 0), 0.25))
        p.rect(x + 3, 25, w - 6, 2, hx(c))
        its.append((wp, x + w / 2 - 12, 34, 24))
        tx.append((x + w / 2, 64, n, sk.acc if on else sk.ink, "c"))
        tx += [(x + 6, 82, "間合い", sk.soft), (x + w - 6, 82, rng, sk.ink, "r"), (x + 6, 94, "難しさ", sk.soft)]
        pips(p, x + 6, 106, dif, hx(c))
        # 役目を 3 行に
        parts = [line[k:k + 6] for k in range(0, len(line), 6)]
        for k, s in enumerate(parts[:3]):
            tx.append((x + 6, 120 + k * 11, s, sk.ink))
        tx += [(x + 6, 160, "始めの技", sk.soft), (x + 6, 171, ["盾打ち", "火床", "帯電", "射抜き", "影走り", "鈴の唄"][i], sk.ink)]
    bell_btn(p, sk, tx, 150, 198, 100, "魔法使いで始める")
    finish(cv, p, tx, its, "pb_job.png")


def pb_boon():
    sk = SKIN
    cv = world(0.3)
    p = K.P(GW, GH)
    tx, its = [], []
    tx += [(200, 8, "挑戦の加護 ・ 残り 30 秒", GOLD, "c", "ol")]
    for i, (n, a, b, c) in enumerate(BOONS):
        x = 96 + i * 108
        SK.box(p, sk, x, 22, 100, 170, 90 + i)
        if i:
            p.rect(x + 3, 25, 94, 164, K.mix(sk.face, (0, 0, 0), 0.25))
        p.rect(x + 3, 25, 94, 2, hx(c))
        p.sprite(["..#..", ".###.", "#####", ".###.", "..#.."], x + 47, 46, {"#": hx(c)})
        tx += [(x + 50, 62, n, sk.acc if i == 0 else sk.ink, "c"), (x + 50, 90, a, sk.ink, "c"), (x + 50, 101, b, sk.ink, "c"), (x + 50, 172, "[%d]" % (i + 1), sk.soft, "c")]
    finish(cv, p, tx, its, "pb_boon.png")


# ================================================================ PC 声と申し出 (Hades)
def pc_rows(p, sk, tx, its, rows, x, y, w, rh, sel):
    for i, r in enumerate(rows):
        yy = y + i * (rh + 3)
        on = i == sel
        K.rounded(p, x, yy, w, rh, 3, GOLD if on else sk.edge)
        p.rect(x + 1, yy + 1, w - 2, rh - 2, K.mix(sk.face, sk.acc, 0.2) if on else sk.face)
        p.hl(x + 2, yy + 1, w - 4, K.mix(sk.face, (255, 255, 255), 0.15))
        p.rect(x + 3, yy + 3, 2, rh - 6, hx(r["col"]))
        if r.get("item"):
            its.append((r["item"], x + 10, yy + (rh - 16) // 2, 16))
        else:
            p.sprite(["..#..", ".###.", "#####", ".###.", "..#.."], x + 14, yy + rh // 2 - 2, {"#": hx(r["col"])})
        tx += [(x + 32, yy + 5, r["name"], sk.acc if on else sk.ink), (x + 32, yy + 16, r["line"], sk.soft)]
        if r.get("right"):
            tx.append((x + w - 8, yy + 5, r["right"], sk.soft, "r"))


def pc_job():
    sk = SKIN
    cv = world(0.3)
    p = K.P(GW, GH)
    tx, its = [], []
    # 左: 祠の宿り木の声 (人物の代わりに祠の主)。右: 申し出の行
    tx += [(16, 16, "宿り木の祠", GOLD, "l", "ol"), (16, 30, "六つの得物を", CREAM, "l", "ol"), (16, 42, "差し出している。", CREAM, "l", "ol"), (16, 58, "一つ選べ。", CREAM, "l", "ol")]
    rows = [{"name": n, "line": line, "col": c, "item": wp, "right": "間合い " + rng} for n, c, wp, line, rng, d in JOBS]
    pc_rows(p, sk, tx, its, rows, 132, 12, 260, 27, PICK)
    bell_btn(p, sk, tx, 300, 196, 92, "この職で始める")
    finish(cv, p, tx, its, "pc_job.png", [(30, 80, 120)])


def pc_boon():
    sk = SKIN
    cv = world(0.3)
    p = K.P(GW, GH)
    tx, its = [], []
    tx += [(16, 16, "挑戦の加護", GOLD, "l", "ol"), (16, 30, "残り 30 秒", CREAM, "l", "ol")]
    rows = [{"name": n, "line": a + b, "col": c, "right": "[%d]" % (i + 1)} for i, (n, a, b, c) in enumerate(BOONS)]
    pc_rows(p, sk, tx, its, rows, 132, 70, 260, 30, 0)
    finish(cv, p, tx, its, "pc_boon.png", [(30, 80, 120)])


# ================================================================ PD 格子と札 (Into the Breach)
def pd_job():
    sk = SKIN
    cv = world(0.35)
    p = K.P(GW, GH)
    tx, its = [], []
    SK.box(p, sk, 20, 14, 360, 196, 110)
    tx += [(30, 22, "職を選ぶ", sk.acc), (370, 22, "街の職の間で替えられる", sk.soft, "r")]
    # 上: 選んだ職の大きな札 (人物 + 説明)
    n, c, wp, line, rng, dif = JOBS[PICK]
    p.rect(30, 36, 120, 96, K.mix(sk.card, (0, 0, 0), 0.4))
    p.rect(156, 36, 214, 96, K.mix(sk.face, hx(c), 0.12))
    tx += [(164, 44, n, sk.acc), (164, 58, line, sk.ink), (164, 76, "間合い " + rng, sk.soft), (164, 88, "難しさ", sk.soft)]
    pips(p, 200, 90, dif, hx(c))
    its.append((wp, 164, 104, 20))
    tx += [(190, 106, "祠の杖 ・ 始めの技 帯電", sk.ink)]
    # 下: 六つの升
    for i, (jn, jc, jw, *_r) in enumerate(JOBS):
        x = 30 + i * 58
        on = i == PICK
        K.well(p, x, 140, 52, 40, K.mix(sk.card, (0, 0, 0), 0.35), K.mix(sk.card, (0, 0, 0), 0.6), K.mix(sk.card, (255, 255, 255), 0.18))
        if on:
            for (a, b, w, h) in ((x - 1, 139, 54, 1), (x - 1, 180, 54, 1), (x - 1, 139, 1, 42), (x + 52, 139, 1, 42)):
                p.rect(a, b, w, h, GOLD)
        p.rect(x + 2, 142, 48, 2, hx(jc))
        its.append((jw, x + 18, 148, 16))
        tx.append((x + 26, 168, jn, sk.acc if on else sk.ink, "c"))
    bell_btn(p, sk, tx, 270, 186, 100, "この職で始める")
    finish(cv, p, tx, its, "pd_job.png", [(60, 38, 92)])


def pd_boon():
    sk = SKIN
    cv = world(0.35)
    p = K.P(GW, GH)
    tx, its = [], []
    SK.box(p, sk, 80, 40, 240, 140, 111)
    tx += [(90, 48, "挑戦の加護", sk.acc), (310, 48, "残り 30 秒", sk.soft, "r")]
    for i, (n, a, b, c) in enumerate(BOONS):
        x = 92 + i * 112
        K.well(p, x, 66, 104, 80, K.mix(sk.card, (0, 0, 0), 0.35), K.mix(sk.card, (0, 0, 0), 0.6), K.mix(sk.card, (255, 255, 255), 0.18))
        if i == 0:
            for (a_, b_, w, h) in ((x - 1, 65, 106, 1), (x - 1, 146, 106, 1), (x - 1, 65, 1, 82), (x + 104, 65, 1, 82)):
                p.rect(a_, b_, w, h, GOLD)
        p.sprite(["..#..", ".###.", "#####", ".###.", "..#.."], x + 50, 76, {"#": hx(c)})
        tx += [(x + 52, 88, n, CREAM, "c"), (x + 52, 108, a, hx("C8C4B8"), "c"), (x + 52, 119, b, hx("C8C4B8"), "c")]
    tx.append((200, 156, "押すか 1・2 で選ぶ", sk.soft, "c"))
    finish(cv, p, tx, its, "pd_boon.png")


# ================================================================ PE 立てた旗 (原神・StS)
def banner(p, sk, x, y, w, h, col, on, seed):
    # 上が尖った旗の札
    face = sk.face if on else K.mix(sk.face, (0, 0, 0), 0.3)
    p.rect(x, y + 6, w, h - 6, sk.edge)
    p.rect(x + 1, y + 7, w - 2, h - 8, face)
    for k in range(6):
        p.hl(x + w // 2 - k * (w // 12) - 1, y + k, k * (w // 6) + 2, sk.edge)
    p.rect(x + 1, y + 7, w - 2, 3, hx(col))
    # 下の燕尾
    for k in range(5):
        p.hl(x + w // 2 - k, y + h - 5 + k, 2 * k, (0, 0, 0, 0) if False else sk.edge)
    if on:
        p.hl(x - 1, y + h, w + 2, GOLD)
        p.hl(x - 1, y + 5, w + 2, GOLD)


def pe_job():
    sk = SKIN
    cv = world(0.3)
    p = K.P(GW, GH)
    tx, its = [], []
    tx += [(200, 10, "職を選ぶ", GOLD, "c", "ol")]
    for i, (n, c, wp, line, rng, dif) in enumerate(JOBS):
        on = i == PICK
        w, h = (58, 156) if on else (48, 132)
        x = [12, 66, 120, 184, 248, 302][i] + (0 if on else 0)
        x = 16 + i * 62 - (5 if on else 0)
        y = 26 if on else 38
        banner(p, sk, x, y, w, h, c, on, i)
        its.append((wp, x + w / 2 - 12, y + 30, 24))
        tx.append((x + w / 2, y + 62, n, sk.acc if on else sk.ink, "c"))
        pips(p, int(x + w / 2 - 10), y + 78, dif, hx(c))
        tx.append((x + w / 2, y + 90, rng, sk.soft, "c"))
    n, c, wp, line, rng, dif = JOBS[PICK]
    tx += [(200, 192, line, CREAM, "c", "ol")]
    bell_btn(p, sk, tx, 150, 204, 100, "この職で始める")
    finish(cv, p, tx, its, "pe_job.png")


def pe_boon():
    sk = SKIN
    cv = world(0.3)
    p = K.P(GW, GH)
    tx, its = [], []
    tx += [(200, 10, "挑戦の加護 ・ 残り 30 秒", GOLD, "c", "ol")]
    for i, (n, a, b, c) in enumerate(BOONS):
        on = i == 0
        w, h = (90, 160) if on else (80, 140)
        x = 106 + i * 104 - (5 if on else 0)
        y = 26 if on else 36
        banner(p, sk, x, y, w, h, c, on, i)
        p.sprite(["..#..", ".###.", "#####", ".###.", "..#.."], int(x + w / 2 - 2), y + 34, {"#": hx(c)})
        tx += [(x + w / 2, y + 50, n, sk.acc if on else sk.ink, "c"), (x + w / 2, y + 76, a, sk.ink, "c"), (x + w / 2, y + 87, b, sk.ink, "c")]
    tx.append((200, 204, "押すか 1・2 で選ぶ", CREAM, "c", "ol"))
    finish(cv, p, tx, its, "pe_boon.png")


NAMES = ["pa", "pb", "pc", "pd", "pe"]


def sheet():
    w, h = 640, 360
    out = Image.new("RGB", (w * 2 + 8, h * 5 + 32), (8, 8, 10))
    for i, n in enumerate(NAMES):
        for k, kind in enumerate(("job", "boon")):
            out.paste(Image.open(os.path.join(OUT, "%s_%s.png" % (n, kind))).resize((w, h), Image.LANCZOS), (k * (w + 8), i * (h + 8)))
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
    for fn in (pa_job, pa_boon, pb_job, pb_boon, pc_job, pc_boon, pd_job, pd_boon, pe_job, pe_boon):
        fn()
    sheet()
    print("wrote", OUT)


if __name__ == "__main__":
    main()
