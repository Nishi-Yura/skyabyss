# -*- coding: utf-8 -*-
"""曲の骨組みを耳の代わりに検める (音は作らない。数秒)。

1. よくある進行 (王道進行・小室進行・i-VI-III-VII・属和音の折り返しなど) が、低音の度数の並びに出ていないか
2. 曲どうしで和音の並び (移調して同じ 4 つ) を分け合っていないか
3. 旋律の長い音 (1.5 拍以上) が、その小節の和音の音と半音でぶつかっていないか
使い方 (リポジトリ直下で): python tools/gen/music/cliche.py [<id> ...]
"""
import glob
import importlib
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from score import chord, melody, pitch, progression  # noqa: E402

# 名前: (度数 (主音から半音), 短い三和音か) の 4 つの並び
STOCK = {
    "I-V-vi-IV": ((0, 0), (7, 0), (9, 1), (5, 0)), "vi-IV-I-V": ((9, 1), (5, 0), (0, 0), (7, 0)), "I-vi-IV-V": ((0, 0), (9, 1), (5, 0), (7, 0)),
    "IV-V-iii-vi": ((5, 0), (7, 0), (4, 1), (9, 1)), "i-VI-III-VII": ((0, 1), (8, 0), (3, 0), (10, 0)), "i-VI-VII-V": ((0, 1), (8, 0), (10, 0), (7, 0)),
    "i-VI-iv-V": ((0, 1), (8, 0), (5, 1), (7, 0)), "VI-VII-i-i": ((8, 0), (10, 0), (0, 1), (0, 1)), "i-VII-VI-V": ((0, 1), (10, 0), (8, 0), (7, 0)),
    "I-V-vi-iii": ((0, 0), (7, 0), (9, 1), (4, 1)), "I-iii-vi-IV": ((0, 0), (4, 1), (9, 1), (5, 0)),
}


def parse(name):
    m = re.fullmatch(r"([A-G][#b]?)([a-z0-9]*)(?:/.*)?", name)
    q = m.group(2)
    return pitch(m.group(1) + "4") % 12, int(q.startswith("m") and not q.startswith("maj"))


def names(text):
    out = []
    for bar in text.split("|"):
        for n in bar.split():
            if not out or out[-1] != n:
                out.append(n)
    return out


def ids():
    here = os.path.dirname(os.path.abspath(__file__))
    return sorted(os.path.basename(p)[6:-3] for p in glob.glob(os.path.join(here, "track_*.py")))


def main(args):
    grams = {}
    for tid in args or ids():
        if tid.endswith("_night"):
            continue
        mod = importlib.import_module("track_" + tid)
        plan = getattr(mod, "CHORD_PLAN", None)
        if not plan:
            continue
        stock, turn, bars = set(), 0, 0
        for text, bar0 in plan:
            ns = names(text)
            ps = [parse(n) for n in ns]
            tonic = [parse(names(t)[0])[0] for t, _ in plan]
            for i in range(len(ps) - 3):
                w = ps[i:i + 4]
                if any("/" in n for n in ns[i:i + 4]):  # 低音が別の音に留まるものは、並びが同じでも別の響き
                    continue
                key = tuple(((r - w[0][0]) % 12, m) for r, m in w)
                grams.setdefault(key, {}).setdefault(tid, " ".join(ns[i:i + 4]))
                for nm, st in STOCK.items():
                    for t in set(tonic):
                        if tuple(((r - t) % 12, m) for r, m in w) == st:
                            stock.add(nm)
            t0 = parse(names(plan[0][0])[0])[0]
            bars += 1
            turn += (ps[-1][0] - t0) % 12 == 7 and ps[-1][1] == 0 and not ns[-1].split("/")[0].endswith("sus4")
        clash = []
        for v in dir(mod):
            if not v.endswith("_MEL"):
                continue
            ch = getattr(mod, {"A3_MEL": "A3_CH"}.get(v, v[:-4] + "_CH"), None)
            if ch is None or len(ch.split("|")) != len(getattr(mod, v).split("|")):
                continue
            prog = progression(ch, mod.BAR)
            for at, ln, p, _ in melody(getattr(mod, v), mod.BAR):
                if p is None or ln < 1.5 * (mod.BAR / 4 if mod.BAR >= 6 else 1):
                    continue
                name = [n for a, l, n in prog if a <= at + 1e-6 < a + l][0]
                tones = chord(name)[1]
                if p % 12 not in tones and any((p - t) % 12 in (1, 11) for t in tones):
                    clash.append("%s %d 小節 %s の上の %d" % (v, at // mod.BAR + 1, name, p))
        print("%-12s 型どおり: %-28s 属和音で終わる区切り %d/%d  ぶつかり %d %s" % (tid, ",".join(sorted(stock)) or "-", turn, bars, len(clash), clash[:4]))
    print("== 2 曲以上で同じ 4 つの並び")
    for k, v in sorted(grams.items(), key=lambda kv: -len(kv[1])):
        if len(v) > 1:
            print("  ", "・".join("%s (%s)" % kv for kv in v.items()))


if __name__ == "__main__":
    main(sys.argv[1:])
