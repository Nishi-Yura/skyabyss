# -*- coding: utf-8 -*-
"""巨神の姿 (awe)。ハ短調 4/4、54。巨神をはじめて見る場面 (whale_first_sight・titan_first_*) の曲。大きさに息をのむ:
低い弦のトレモロの持続、合唱 (アー) の和音、ホルンが心臓の動機 (ため息の短 6 度) をハ短調で C-G-Ab-G、ティンパニの寄せ、管の鐘。
形: 深み 2 (低い C の持続とトレモロだけ) → A 8 (ホルンの動機、合唱の和音。ナポリの Db で影) → B 8 (トランペットと合唱が上へ。Ab Bb Eb)
→ A' 6 (全部。ホルンと弦が重なる) → 戻り 2 (Ab | G)
"""
from arrange import Song

BPM, BAR = 54, 4
DEEP, A1, B, A3, TURN, BARS = 0, 2, 10, 18, 24, 26

DEEP_CH = "Cm | Cm"
A_CH = "Cm | Ab | Fm | G | Cm | Ab | Db | G"
B_CH = "Ab | Bb | Eb | Cm | Ab | Bb | Gsus4 G | G"
A3_CH = "Cm | Ab | Fm | G | Db | G"
TURN_CH = "Ab | G"
A_MEL = ("C4:2 G4:2 | Ab4:3 G4:1 | F4:2 C5:2 | B4:4 | "
         "C4:2 G4:2 | Ab4:2 Bb4:1 C5:1 | Db5:2 C5:2 | B4:4")
A3_MEL = "C4:2 G4:2 | Ab4:3 G4:1 | F4:2 C5:2 | B4:4 | Db5:2 C5:2 | B4:4"
B_MEL = ("C5:2 Eb5:2 | D5:2 F5:2 | G5:3 Eb5:1 | Eb5:4 | C5:1 Eb5:1 Ab5:2 | Bb5:2 F5:2 | G5:2 C5:1 D5:1 | B4:4")

CHORD_PLAN = [(DEEP_CH, DEEP), (A_CH, A1), (B_CH, B), (A3_CH, A3), (TURN_CH, TURN)]
MELODY_GROUPS = ("melody", "second")
LEVELS = {"melody": -7, "second": -11, "tremolo": -14, "choir": -13, "brass": -15, "bass": -12, "timp": -15, "bell": -22}


def build(mute=()):
    s = Song(BPM, BAR, BARS, seed=661)
    s.dyn = [(0, -6), (A1, -3), (B, -1), (B + 6, 1), (A3, 1), (TURN, -2), (BARS, -6)]
    for prog, bar0 in ((DEEP_CH, DEEP), (A_CH, A1), (B_CH, B), (A3_CH, A3), (TURN_CH, TURN)):
        s.pad("tremolo", prog, bar0, "tremolo", vel=0.45, center=50, count=3)
        s.bassline("contrabass", prog, bar0, "bass", ((0, "R", 1.0),), vel=0.5, low=(31, 43), wet=0.35)
        if bar0 == DEEP:
            continue
        s.pad("choir", prog, bar0, "choir", vel=0.5 if bar0 != A1 else 0.42, center=60, count=4)
        s.timp(prog, bar0, [(0, 0.5), (3, 0.2), (3.5, 0.3)], "timp", wet=0.5)
        if bar0 in (B, A3):
            s.pad("brass", prog, bar0, "brass", vel=0.5, center=55, count=3)
    s.line("horn", A_MEL, A1, "melody", pan=-0.1, vel=0.78)
    s.line("trumpet", B_MEL, B, "melody", pan=0.1, vel=0.72, octave=-1)
    s.line("horn", B_MEL, B + 4, "second", pan=-0.2, vel=0.5, octave=-1)
    s.line("horn", A3_MEL, A3, "melody", pan=-0.1, vel=0.85)
    s.line("strings", A3_MEL, A3, "second", pan=0.2, vel=0.6, octave=1)
    for t, m in ((A1 * BAR, 48), (B * BAR, 56), (A3 * BAR, 48), (TURN * BAR + 2, 55)):
        s.hit("tubular", m, t, 0.4, "bell", pan=0.4, wet=0.9, dur=4.0)
    return s.render(LEVELS, mute, reverb=4.6, damp=0.55, target_rms_db=-19.5)
