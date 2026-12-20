# -*- coding: utf-8 -*-
"""結び (epilogue)。ニ長調 4/4、72。終章の三つの結末の語り (finale_end_calm・break・accept) の後ろで流す。
タイトルの主題をニ長調でほどく: 「上がる」は D-A-D-F# (長 3 度で閉じる)。旅の終わりの温かさと、少しの寂しさ。
形: A 8 (ホルンが主題を歌い、弦が敷く) → B 8 (弦が歌い、合唱。Em から A へ) → A' 8 (バイオリン + フルートの 8 度上、ハープ、全部)
→ 戻り 2 (G | A)
"""
from arrange import Song

BPM, BAR = 72, 4
A1, B, A3, TURN, BARS = 0, 8, 16, 24, 26

A_CH = "D | F#m | Bm | G | D | A | G | A"
B_CH = "G | D/F# | Em | A | G | D/F# | Em | A"
TURN_CH = "G | A"
A_MEL = ("D4:1 A4:1 D5:2 | F#5:2 E5:2 | D5:1 C#5:1 B4:2 | G4:2 B4:2 | "
         "A4:1 D5:1 F#5:2 | E5:3 C#5:1 | D5:1 B4:1 G4:1 B4:1 | A4:4")
B_MEL = ("B5:2 A5:1 G5:1 | F#5:2 D5:2 | G5:1 F#5:1 E5:2 | E5:3 C#5:1 | "
         "B5:2 D6:1 B5:1 | A5:2 F#5:2 | G5:1 B5:1 E5:1 G5:1 | A5:4")
TURN_MEL = "B4:2 D5:2 | C#5:2 E5:2"

CHORD_PLAN = [(A_CH, A1), (B_CH, B), (A_CH, A3), (TURN_CH, TURN)]
MELODY_GROUPS = ("melody", "second")
LEVELS = {"melody": -8, "second": -12, "harp": -13, "pad": -15, "choir": -16, "bass": -14, "timp": -19}


def build(mute=()):
    s = Song(BPM, BAR, BARS, seed=991)
    s.dyn = [(0, -4), (B, -1), (A3, 0), (TURN, -2), (BARS, -4)]
    for prog, bar0 in ((A_CH, A1), (B_CH, B), (A_CH, A3), (TURN_CH, TURN)):
        s.arp("harp", prog, bar0, "harp", [0, 2, 3, 4, 3, 2, 1, 2], step=0.5, vel=0.42, center=64, count=5, low=(38, 50), pan=0.3,
              wet=0.45, ring=1.8)
        s.bassline("contrabass", prog, bar0, "bass", ((0, "R", 1.0),), vel=0.4, low=(33, 45), wet=0.25)
        s.pad("strings", prog, bar0, "pad", vel=0.36 if bar0 == A1 else 0.44, center=60, count=4, overlap=1.06)
        if bar0 != A1:
            s.pad("oohs", prog, bar0, "choir", vel=0.38, center=64, count=4)
        if bar0 in (B, A3):
            s.timp(prog, bar0, [(0, 0.35)], "timp", wet=0.5)
    s.line("horn", A_MEL, A1, "melody", pan=-0.1, vel=0.72)
    s.line("strings", B_MEL, B, "melody", pan=0.1, vel=0.72, legato=1.0)
    s.line("horn", "|".join(B_MEL.split("|")[4:]), B + 4, "second", pan=-0.2, vel=0.45, octave=-1)
    s.line("violin", A_MEL, A3, "melody", pan=0.1, vel=0.75, octave=1)
    s.line("flute", A_MEL, A3, "second", pan=-0.25, vel=0.42, octave=2)
    s.line("horn", TURN_MEL, TURN, "melody", pan=-0.1, vel=0.62)
    return s.render(LEVELS, mute, reverb=3.8, damp=0.45, target_rms_db=-20.0)
