# -*- coding: utf-8 -*-
"""灰炉の村 (town_ember)。ニ短調 3/4、76。灰の荒野の生き残りの村。温かく哀しい (12/21 書き直し)。
形: A 8 (チェロとギターだけ) → B 8 (イングリッシュホルンと弦、ヘ長調へ明るむ) → A' 6 (オーボエが 8 度上で歌い、
6 小節に縮めて早く家へ帰る) → 結び 4 (ギターだけ。Gm | Dm/F | Gm6 | A7、チェロの拾い上げで頭へ)
"""
from arrange import HAND_TO, Song

BPM, BAR = 76, 3
A1, B, A3, CODA, BARS = 0, 8, 16, 22, 26

A_CH = "Dm | Gm | C | F | Bb | Gm | A7 | Dm"
B_CH = "F | C/E | F | Bb | Gm | Dm | E7 | A"
TURN_CH = "Gm | A7"
A6_CH = "Dm | Gm | C | F | A7 | Dm"
CODA_CH = "Gm | Dm/F | Gm6 | A7"
CODA_MEL = "r:3 | r:3 | Bb3:1 C4:1 D4:1 | C#4:2 E4:1"
A_MEL = ("A3:2 D4:1 | D4:1.5 C4:.5 Bb3:1 | C4:1 E4:1 G4:1 | F4:3 | "
         "F4:1 D4:1 Bb3:1 | G4:1.5 F4:.5 D4:1 | E4:1 C#4:1 A3:1 | D4:3")
B_MEL = ("A4:2 C5:1 | G4:2 E4:1 | F4:1 A4:1 C5:1 | D5:2 Bb4:1 | "
         "Bb4:1 A4:1 G4:1 | F4:1.5 E4:.5 D4:1 | G#4:2 B4:1 | A4:3")
TURN_MEL = "Bb3:1 C4:1 D4:1 | C#4:2 E4:1"

CHORD_PLAN = [(A_CH, A1), (B_CH, B), (A6_CH, A3), (CODA_CH, CODA)]
MELODY_GROUPS = ("melody", "second")
LEVELS = {"melody": -7, "second": -11, "guitar": -12, "pad": -15, "bass": -14, "hand": -21}


def build(mute=()):
    s = Song(BPM, BAR, BARS, seed=61)
    s.phrase_bars = 2
    s.dyn = [(0, -4), (B, -1.5), (A3, 0), (CODA, -4), (BARS, -5)]
    a6 = "|".join(A_MEL.split("|")[:4] + A_MEL.split("|")[6:])
    gp = [0, 2, 3, 4, 3, 2]
    for prog, bar0, n in ((A_CH, A1, 8), (B_CH, B, 8), (A6_CH, A3, 6), (CODA_CH, CODA, 4)):
        s.arp("guitar", prog, bar0, "guitar", gp, step=0.5, vel=0.5, center=57, pan=-0.35, wet=0.3, ring=2.0)
        if bar0 != CODA:
            s.bassline("contrabass", prog, bar0, "bass", ((0, "R", 1.0),), vel=0.5, low=(36, 48))
        if bar0 in (B, A3):
            s.pad("strings", prog, bar0, "pad", vel=0.42, center=57)
            s.perc("hand", bar0, n, [(0, 0.35)], "hand", pan=-0.2, wet=0.4, bend=HAND_TO["A"])
    s.line("cello", A_MEL, A1, "melody", pan=-0.1, vel=0.72, legato=0.98)
    s.line("english_horn", B_MEL, B, "melody", pan=0.1, vel=0.72, legato=0.97)
    s.line("oboe", a6, A3, "melody", pan=0.1, vel=0.72, octave=1, legato=0.97)
    s.line("cello", a6, A3, "second", pan=-0.15, vel=0.55, legato=0.98)
    s.line("cello", CODA_MEL, CODA, "melody", pan=-0.1, vel=0.68, legato=0.98)
    return s.render(LEVELS, mute, reverb=3.0)
