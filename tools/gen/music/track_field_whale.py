# -*- coding: utf-8 -*-
"""岩鯨の丘陵 (field_whale、土地 2)。ホのドリア、4/4、112。冒険の行進。和音は 2 小節に一つでゆったり変わり、明るい A (長 6 度の C#) と
D から主音へ戻る。導音の D# は使わない = 古い歌のような足どり (12/23 書き直し。前は Em-C-G-D の進行だった)。
形: 前 2 (チェロの刻みとティンパニだけ) → A 12 (ホルン。6+6 小節) → B 6 (バイオリンがト長調で歌う) → A' 12 (ホルン + フルート、ビオラの長い対旋律)
→ 峠 4 (金管のファンファーレ D A/C# G/B A)
"""
from arrange import Song

BPM, BAR = 112, 4
INTRO, A1, B, A2, PASS, BARS = 0, 2, 14, 20, 32, 36

INTRO_CH = "Em | Em"
A_CH = "Em | Em | A | A | G | D | Em | Em | A | A | D | Em"
B_CH = "G | G | D/F# | D/F# | A/E | A/E"
PASS_CH = "D | A/C# | G/B | A"
PASS_MEL = "A4:1 D5:1 F#5:2 | E5:1 A5:1 C#5:2 | D5:1 G5:1 B5:2 | A5:3 r:1"
COUNTER = "E4:4 | E4:4 | E4:4 | C#4:4 | D4:4 | F#4:4 | G4:4 | E4:4 | E4:4 | C#4:4 | D4:4 | E4:4"
A_MEL = ("B4:2 E5:1 G5:1 | F#5:1 E5:3 | C#5:2 E5:1 A5:1 | E5:4 | D5:2 B4:1 G4:1 | A4:3 D5:1 | "
         "B4:2 E5:1 G5:1 | B5:3 G5:1 | A5:2 E5:1 C#5:1 | E5:3 C#5:1 | D5:1 F#5:1 A4:2 | B4:4")
B_MEL = "D5:2 G5:2 | B5:3 G5:1 | A5:2 F#5:2 | D5:4 | E5:2 A5:2 | C#6:3 A5:1"

CHORD_PLAN = [(INTRO_CH, INTRO), (A_CH, A1), (B_CH, B), (A_CH, A2), (PASS_CH, PASS)]
MELODY_GROUPS = ("melody", "flute", "brass", "counter")
LEVELS = {"melody": -6, "flute": -11, "ostinato": -12, "pad": -16, "bass": -12, "timp": -15, "snare": -21, "cymbal": -24, "brass": -10, "counter": -14}


def build(mute=()):
    s = Song(BPM, BAR, BARS, seed=71)
    s.phrase_bars = 6
    s.dyn = [(0, -5), (A1, -3), (B - 0.25, -2), (B, -2), (A2, 0), (PASS, 1), (BARS - 0.5, 0), (BARS, -4)]
    ost = [0, 2, 1, 0, 2, 1, 3, 1]  # 歩く荷獣の揺れ (3+3+2)
    for prog, bar0, n in ((INTRO_CH, INTRO, 2), (A_CH, A1, 12), (B_CH, B, 6), (A_CH, A2, 12), (PASS_CH, PASS, 4)):
        s.arp("cello", prog, bar0, "ostinato", ost, step=0.5, vel=0.55, center=55, count=3, low=(40, 52), pan=-0.25, wet=0.25, ring=0.9)
        s.timp(prog, bar0, [(0, 0.55), (3, 0.32)], "timp", wet=0.35)
        if bar0 == INTRO:
            continue
        s.bassline("contrabass", prog, bar0, "bass", ((0, "R", 0.7), (3, "5", 0.25)), vel=0.6, low=(36, 48))
        if bar0 != A1:
            s.pad("strings", prog, bar0, "pad", vel=0.42, center=60)
        if bar0 in (A2, PASS):
            s.perc("snare", bar0, n, [(1.5, 0.22), (3, 0.3), (3.5, 0.2)], "snare", pan=0.2)
    s.line("horn", A_MEL, A1, "melody", pan=-0.1, vel=0.74)
    s.line("violin", B_MEL, B, "melody", pan=0.1, vel=0.74)
    s.line("horn", A_MEL, A2, "melody", pan=-0.1, vel=0.82)
    s.line("flute", "|".join(A_MEL.split("|")[6:]), A2 + 6, "flute", pan=0.25, vel=0.5, octave=1)
    s.line("viola", COUNTER, A2, "counter", pan=-0.3, vel=0.5, legato=1.0)
    s.perc("cymbal", A2, 1, [(0, 0.35)], "cymbal", pan=0.3, wet=0.5)
    s.line("trumpet", PASS_MEL, PASS, "brass", pan=0.1, vel=0.75)
    s.pad("brass", PASS_CH, PASS, "brass", vel=0.5, center=60)
    s.perc("cymbal", PASS, 1, [(0, 0.45)], "cymbal", pan=0.3, wet=0.5)
    s.perc(("timpani", 45), PASS + 3, 1, [(2, 0.4), (2.5, 0.45), (3, 0.5), (3.5, 0.6)], "timp")
    return s.render(LEVELS, mute)
