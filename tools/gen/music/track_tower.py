# -*- coding: utf-8 -*-
"""あいだの塔 (tower、docs/design/54 の超大型レイド)。ホ短調 4/4、120。天と淵のあいだを上る緊張:
速い弦の刻み、ホルンの旋律、金管の和音、合唱、和太鼓とスネア、チェレスタとグロッケンのきらめき (割れた欠片)。
形 (12/21 書き直し、12/22 組み替え): 前 2 (弦の刻みだけ) → A 8 (ホルン) → 段 2 (旋律が消え、金管の和音が Am C と一段上がる)
→ B 6 (トランペットと合唱。6 小節で詰める) → 段 4 (合唱と金管が C D E B と二段目を上がる。合唱は高く)
→ A' 8 (弦が歌い、全部) → 戻り 2 (C | B)。踊り場が上へ行くほど長く高くなる。
"""
from arrange import Song

BPM, BAR = 120, 4
INTRO, A1, S1, B, S2, A3, TURN, BARS = 0, 2, 10, 12, 18, 22, 30, 32

A_CH = "Em | C | D | B | Em | C | Am | B"
B_CH = "C | D | Em | Em | B | B"
TURN_CH = "C | B"
INTRO_CH = "Em | Em"
S1_CH = "Am | C"
S2_CH = "C | D | E | B"
A_MEL = ("E5:1 G5:1 B5:2 | C6:2 B5:1 G5:1 | A5:1 F#5:1 D5:2 | D#5:4 | "
         "E5:1 G5:1 B5:2 | E6:2 C6:1 G5:1 | A5:1 C6:1 E6:1 C6:1 | B5:2 D#5:2")
B_MEL = ("G5:2 E5:2 | F#5:2 A5:2 | B5:3 G5:1 | E5:4 | E6:2 C6:2 | D6:2 A5:2 | B5:1 A5:1 F#5:1 D#5:1 | B4:4")
TURN_MEL = "E5:2 G5:2 | F#5:2 D#5:2"

CHORD_PLAN = [(INTRO_CH, INTRO), (A_CH, A1), (S1_CH, S1), (B_CH, B), (S2_CH, S2), (A_CH, A3), (TURN_CH, TURN)]
MELODY_GROUPS = ("melody", "second", "spark")
LEVELS = {"melody": -8, "second": -11, "spark": -18, "ostinato": -12, "brass": -14, "choir": -15, "bass": -13,
          "drums": -14, "snare": -19, "timp": -17}


def build(mute=()):
    s = Song(BPM, BAR, BARS, seed=541)
    s.dyn = [(0, -5), (A1, -3), (S1, -2), (B, -1), (S2, -2), (S2 + 4, 0.5), (A3, 1), (TURN, -1), (BARS, -5)]
    b6 = "|".join(B_MEL.split("|")[:4] + B_MEL.split("|")[6:])
    ost = [0, 1, 2, 1, 3, 1, 2, 1]
    stairs = (S1, S2)
    for prog, bar0, n in ((INTRO_CH, INTRO, 2), (A_CH, A1, 8), (S1_CH, S1, 2), (B_CH, B, 6), (S2_CH, S2, 4), (A_CH, A3, 8),
                          (TURN_CH, TURN, 2)):
        s.arp("strings_fast", prog, bar0, "ostinato", ost, step=0.5, vel=0.55, center=59, count=3, low=(40, 52), pan=-0.15,
              wet=0.25, ring=0.9)
        if bar0 == INTRO:
            continue
        s.bassline("contrabass", prog, bar0, "bass", ((0, "R", 1.0), (2, "R", 0.7)), vel=0.5, low=(28, 40))
        if bar0 != A1:
            s.pad("oohs", prog, bar0, "choir", vel=0.45, center={S1: 62, S2: 67}.get(bar0, 62), count=4)
            s.perc("taiko", bar0, n, [(0, 0.6), (1.5, 0.35), (2, 0.5), (3.5, 0.3)], "drums", wet=0.35)
            s.perc("snare", bar0, n, [(3, 0.25), (3.5, 0.3)], "snare", pan=0.2, wet=0.3)
        if bar0 in (B, A3) + stairs:
            s.pad("brass", prog, bar0, "brass", vel=0.58 if bar0 in stairs else 0.5,
                  center={S1: 59, S2: 63}.get(bar0, 57), count=3)
            s.timp(prog, bar0, [(0, 0.5), (2, 0.3)], "timp")
    s.line("horn", A_MEL, A1, "melody", pan=-0.1, vel=0.72, octave=-1)
    s.line("celesta", A_MEL, A1 + 4, "spark", pan=0.4, vel=0.4)
    s.line("trumpet", b6, B, "melody", pan=0.1, vel=0.72, octave=-1)
    s.line("choir", b6, B, "second", pan=-0.1, vel=0.55, legato=1.0, octave=-1)
    s.line("strings", A_MEL, A3, "melody", pan=0.1, vel=0.78)
    s.line("horn", A_MEL, A3, "second", pan=-0.2, vel=0.6, octave=-1)
    s.line("glock", A_MEL, A3, "spark", pan=0.4, vel=0.4)
    s.line("horn", TURN_MEL, TURN, "melody", pan=0.0, vel=0.7, octave=-1)
    s.perc(("timpani", 40), TURN + 1, 1, [(2, 0.35), (2.5, 0.4), (3, 0.5), (3.5, 0.6)], "timp")
    return s.render(LEVELS, mute, reverb=3.0)
