# -*- coding: utf-8 -*-
"""あいだの塔 (tower、docs/design/54 の超大型レイド)。4/4、120。上り続ける曲: 低音が 5 小節で E-F#-G-A-B と一段ずつ上がる主題を、
くり返すたびに短 3 度ずつ上の調で鳴らす (ホ → ト → 変ロ → 嬰ハ → またホ)。4 つ上ると 8 度上の同じ所に着くので、曲の終わりがそのまま頭につながり、
どこまで上っても塔が続く (12/23 書き直し。前は Em-C-D-B の進行だった)。
形 (5 小節ずつ 7 段): ホ (刻みとチェレスタ) → ホ (ホルン) → ト (対の旋律と合唱) → ト (トランペットと太鼓) → 変ロ (合唱と金管)
→ 変ロ (全部) → 嬰ハ (急に薄くなり、グロッケンと刻みだけ。頭へ)
"""
from arrange import Song
from score import shift

BPM, BAR = 120, 4
STEP = 5
KEYS = (0, 0, 3, 3, 6, 6, 9)
BARS = STEP * len(KEYS)

GROUND = "Em | D/F# | G | Am | Bm"
T1 = "E5:1 G5:1 B5:2 | A5:2 F#5:2 | G5:1 B5:1 D6:2 | C6:2 A5:2 | B5:4"
T2 = "B4:4 | D5:3 F#5:1 | D5:1 G5:1 B5:2 | E5:2 C5:2 | F#5:3 D5:1"

CHORD_PLAN = [(shift(GROUND, k), i * STEP) for i, k in enumerate(KEYS)]
MELODY_GROUPS = ("melody", "second", "spark")
LEVELS = {"melody": -8, "second": -11, "spark": -17, "ostinato": -12, "brass": -14, "choir": -15, "bass": -11,
          "drums": -14, "snare": -19, "timp": -17, "cymbal": -22}


def build(mute=()):
    s = Song(BPM, BAR, BARS, seed=541)
    s.phrase_bars = STEP
    s.dyn = [(0, -6), (5, -4), (10, -3), (15, -1), (20, 0), (25, 1.5), (29.8, 1.5), (30, -5), (BARS, -6)]
    up = [0, 1, 2, 3, 1, 2, 3, 5]
    for i, k in enumerate(KEYS):
        b, prog = i * STEP, shift(GROUND, k)
        s.arp("strings_fast", prog, b, "ostinato", up, step=0.5, vel=0.52, center=57 + k // 2, count=3, low=(40, 52), pan=-0.15, wet=0.25, ring=0.85)
        # 段を踏む低音 (これが主題)
        s.bassline("contrabass", prog, b, "bass", ((0, "R", 0.7), (3, "R", 0.25)), vel=0.6, low=(28, 41))
        s.bassline("cello", prog, b, "bass", ((0, "R", 0.9),), vel=0.5, low=(40, 53))
        if i in (2, 3, 4, 5):
            s.pad("oohs", prog, b, "choir", vel=0.42 + 0.03 * i, center=60 + k // 2, count=4)
        if i in (3, 5):
            s.perc("taiko", b, STEP, [(0, 0.62), (1.5, 0.35), (2.5, 0.45), (3.5, 0.3)], "drums", wet=0.35)
            s.perc("snare", b, STEP, [(1, 0.2), (3, 0.3), (3.5, 0.24)], "snare", pan=0.2, wet=0.3)
        if i in (4, 5):
            s.pad("brass", prog, b, "brass", vel=0.5, center=57, count=3)
            s.timp(prog, b, [(0, 0.5), (3, 0.3)], "timp")
            s.perc("cymbal", b, 1, [(0, 0.4)], "cymbal", pan=0.3, wet=0.6)
    s.line("celesta", T1, 0, "spark", pan=0.4, vel=0.42)
    s.line("horn", T1, 5, "melody", pan=-0.1, vel=0.72, octave=-1)
    s.line("horn", shift(T2, 3), 10, "melody", pan=-0.1, vel=0.74, octave=-1)
    s.line("flute", shift(T1, 3), 10, "second", pan=0.25, vel=0.42)
    s.line("trumpet", shift(T1, 3), 15, "melody", pan=0.1, vel=0.72, octave=-1)
    s.line("strings", shift(T2, 3), 15, "second", pan=-0.2, vel=0.5)
    s.line("choir", shift(T2, 6), 20, "melody", vel=0.7, octave=-1, legato=1.0)
    s.line("trumpet", shift(T2, 6), 20, "second", pan=0.2, vel=0.5, octave=-1)
    s.line("strings", shift(T1, 6), 25, "melody", pan=0.1, vel=0.8, octave=-1)
    s.line("horn", shift(T1, 6), 25, "second", pan=-0.2, vel=0.66, octave=-1)
    s.line("glock", shift(T1, 6), 25, "spark", pan=0.4, vel=0.36, octave=-1)
    s.line("glock", shift(T1, -3), 30, "spark", pan=-0.4, vel=0.4)
    s.line("celesta", shift(T2, 9), 30, "spark", pan=0.4, vel=0.36, octave=-1)
    return s.render(LEVELS, mute, reverb=3.0)
