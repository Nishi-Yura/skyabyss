# -*- coding: utf-8 -*-
"""あいだの塔 (tower、docs/design/54 の超大型レイド)。ホ短調 4/4、120。天と淵のあいだを上る緊張:
速い弦の刻み、ホルンの旋律、金管の和音、合唱、和太鼓とスネア、チェレスタとグロッケンのきらめき (割れた欠片)。
形: A 8 (刻み + ホルン) → A 8 (+ 合唱・太鼓) → B 8 (金管と合唱) → A 8 (全部) → 戻り 2 (C | B)
"""
from arrange import Song

BPM, BAR = 120, 4
A1, A2, B, A3, TURN, BARS = 0, 8, 16, 24, 32, 34

A_CH = "Em | C | D | B | Em | C | Am | B"
B_CH = "C | D | Em | Em | C | D | B | B"
TURN_CH = "C | B"
A_MEL = ("E5:1 G5:1 B5:2 | C6:2 B5:1 G5:1 | A5:1 F#5:1 D5:2 | D#5:4 | "
         "E5:1 G5:1 B5:2 | E6:2 C6:1 G5:1 | A5:1 C6:1 E6:1 C6:1 | B5:2 D#5:2")
B_MEL = ("G5:2 E5:2 | F#5:2 A5:2 | B5:3 G5:1 | E5:4 | E6:2 C6:2 | D6:2 A5:2 | B5:1 A5:1 F#5:1 D#5:1 | B4:4")
TURN_MEL = "E5:2 G5:2 | F#5:2 D#5:2"

CHORD_PLAN = [(A_CH, A1), (A_CH, A2), (B_CH, B), (A_CH, A3), (TURN_CH, TURN)]
MELODY_GROUPS = ("melody", "second", "spark")
LEVELS = {"melody": -8, "second": -11, "spark": -18, "ostinato": -12, "brass": -14, "choir": -15, "bass": -13,
          "drums": -14, "snare": -19, "timp": -17}


def build(mute=()):
    s = Song(BPM, BAR, BARS, seed=541)
    ost = [0, 1, 2, 1, 3, 1, 2, 1]
    for prog, bar0, n in ((A_CH, A1, 8), (A_CH, A2, 8), (B_CH, B, 8), (A_CH, A3, 8), (TURN_CH, TURN, 2)):
        s.arp("strings_fast", prog, bar0, "ostinato", ost, step=0.5, vel=0.55, center=59, count=3, low=(40, 52), pan=-0.15,
              wet=0.25, ring=0.9)
        s.bassline("contrabass", prog, bar0, "bass", ((0, "R", 1.0), (2, "R", 0.7)), vel=0.5, low=(28, 40))
        if bar0 != A1:
            s.pad("oohs", prog, bar0, "choir", vel=0.45, center=62, count=4)
            s.perc("taiko", bar0, n, [(0, 0.6), (1.5, 0.35), (2, 0.5), (3.5, 0.3)], "drums", wet=0.35)
            s.perc("snare", bar0, n, [(3, 0.25), (3.5, 0.3)], "snare", pan=0.2, wet=0.3)
        if bar0 in (B, A3):
            s.pad("brass", prog, bar0, "brass", vel=0.5, center=57, count=3)
            s.timp(prog, bar0, [(0, 0.5), (2, 0.3)], "timp")
    s.line("horn", A_MEL, A1, "melody", pan=-0.1, vel=0.7, octave=-1)
    s.line("horn", A_MEL, A2, "melody", pan=-0.1, vel=0.75, octave=-1)
    s.line("celesta", A_MEL, A2, "spark", pan=0.4, vel=0.45)
    s.line("trumpet", B_MEL, B, "melody", pan=0.1, vel=0.72, octave=-1)
    s.line("choir", B_MEL, B, "second", pan=-0.1, vel=0.55, legato=1.0, octave=-1)
    s.line("strings", A_MEL, A3, "melody", pan=0.1, vel=0.78)
    s.line("horn", A_MEL, A3, "second", pan=-0.2, vel=0.6, octave=-1)
    s.line("glock", A_MEL, A3, "spark", pan=0.4, vel=0.4)
    s.line("horn", TURN_MEL, TURN, "melody", pan=0.0, vel=0.7, octave=-1)
    s.perc(("timpani", 40), TURN + 1, 1, [(2, 0.35), (2.5, 0.4), (3, 0.5), (3.5, 0.6)], "timp")
    return s.render(LEVELS, mute, reverb=3.0, damp=0.5)
