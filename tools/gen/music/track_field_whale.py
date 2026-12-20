# -*- coding: utf-8 -*-
"""岩鯨の丘陵 (field_whale、土地 2)。ホ短調 4/4、112。冒険の行進 (12/21 書き直し、12/22 形を組み替え)。
形: 前 2 (チェロの刻みとティンパニだけ。歩き出し) → A 8 (ホルン) → A' 8 (ホルン + フルート、ビオラの長い対旋律。行進が太る)
→ B 8 (バイオリンがト長調で歌う) → 峠 4 (金管の短いファンファーレ C D G B7。ここで終わり、B7 から頭の歩き出しへ戻る)
戻りの 2 小節は持たない。峠のファンファーレがそのまま次の周回を呼ぶ。
"""
from arrange import Song

BPM, BAR = 112, 4
INTRO, A1, A2, B, PASS, BARS = 0, 2, 10, 18, 26, 30

A_CH = "Em | C | G | D | Em | C | Am | B"
B_CH = "C | D | G | Em | C | Am | B7 | B7"
INTRO_CH = "Em | Em"
PASS_CH = "C | D | G | B7"
PASS_MEL = "G4:1 C5:1 E5:2 | F#5:1 A5:1 D5:2 | B4:1 D5:1 G5:2 | F#5:2 D#5:1 r:1"
COUNTER = "E4:4 | E4:4 | D4:4 | D4:4 | E4:4 | E4:2 G4:2 | A4:4 | B4:4"
A_MEL = ("B4:2 E5:1 G5:1 | G5:2 E5:1.5 C5:.5 | D5:2 B4:1 G4:1 | A4:3 D5:1 | "
         "B4:2 E5:1 G5:1 | G5:1.5 A5:.5 G5:1 E5:1 | E5:2 C5:1 A4:1 | B4:2 D#5:1 F#5:1")
B_MEL = ("G5:2 E5:2 | F#5:2 D5:1 A4:1 | B4:1.5 D5:.5 G5:2 | E5:3 B4:1 | "
         "C5:1 E5:1 G5:1 C6:1 | A5:2 E5:1 C5:1 | D#5:1 F#5:1 A5:1 B5:1 | B5:2 A5:1 F#5:1")

CHORD_PLAN = [(INTRO_CH, INTRO), (A_CH, A1), (A_CH, A2), (B_CH, B), (PASS_CH, PASS)]
MELODY_GROUPS = ("melody", "flute", "brass", "counter")
LEVELS = {"melody": -6, "flute": -11, "ostinato": -12, "pad": -16, "bass": -12, "timp": -15, "snare": -21, "cymbal": -24, "brass": -10, "counter": -14}


def build(mute=()):
    s = Song(BPM, BAR, BARS, seed=71)
    s.dyn = [(0, -5), (A1, -3), (A2, -1), (B - 0.25, 0), (B, -2), (PASS, 1), (BARS - 0.5, 0), (BARS, -4)]
    ost = [0, 1, 2, 1, 3, 1, 2, 1]
    for prog, bar0, n in ((INTRO_CH, INTRO, 2), (A_CH, A1, 8), (A_CH, A2, 8), (B_CH, B, 8), (PASS_CH, PASS, 4)):
        s.arp("cello", prog, bar0, "ostinato", ost, step=0.5, vel=0.55, center=55, count=3, low=(40, 52), pan=-0.25,
              wet=0.25, ring=0.9)
        s.timp(prog, bar0, [(0, 0.55), (2, 0.35)], "timp", wet=0.35)
        if bar0 == INTRO:
            continue
        s.bassline("contrabass", prog, bar0, "bass", ((0, "R", 0.5), (2, "R", 0.5)), vel=0.6, low=(36, 48))
        if bar0 != A1:
            s.pad("strings", prog, bar0, "pad", vel=0.42, center=60)
        if bar0 in (A2, PASS):
            s.perc("snare", bar0, n, [(1, 0.25), (3, 0.3), (3.5, 0.2)], "snare", pan=0.2)
    s.line("horn", A_MEL, A1, "melody", pan=-0.1, vel=0.74)
    s.line("horn", A_MEL, A2, "melody", pan=-0.1, vel=0.82)
    s.line("flute", A_MEL, A2, "flute", pan=0.25, vel=0.5, octave=1)
    s.line("viola", COUNTER, A2, "counter", pan=-0.3, vel=0.5, legato=1.0)
    s.perc("cymbal", A2, 1, [(0, 0.35)], "cymbal", pan=0.3, wet=0.5)
    s.line("violin", B_MEL, B, "melody", pan=0.1, vel=0.74)
    s.line("flute", "|".join(B_MEL.split("|")[4:]), B + 4, "flute", pan=0.25, vel=0.45)
    s.line("trumpet", PASS_MEL, PASS, "brass", pan=0.1, vel=0.75)
    s.pad("brass", PASS_CH, PASS, "brass", vel=0.5, center=60)
    s.perc("cymbal", PASS, 1, [(0, 0.45)], "cymbal", pan=0.3, wet=0.5)
    s.perc(("timpani", 47), PASS + 3, 1, [(2, 0.4), (2.5, 0.45), (3, 0.5), (3.5, 0.6)], "timp")
    return s.render(LEVELS, mute)
