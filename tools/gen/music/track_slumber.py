# -*- coding: utf-8 -*-
"""巨神の眠り (slumber)。ヘ長調 3/4、60。心臓が止まり、巨神が眠りにつく場面 (titan_end_*) と、塔を上り切った場面 (tower_clear) の子守歌。
心臓の曲の動機 F → C → Db → C (短 6 度のため息) を、ここでは長調で D (ナチュラル) へほどく: F → C → D → C。
低い F がゆりかごのように動かず、上の和音だけが揺れる (12/23 書き直し。前は F-Dm-Bb-C の進行だった)。
形: A 8 (ハープの揺れの上でチェレスタ) → B 8 (チェロが心臓の動機を静かに歌い、合唱が敷く。借りた Bbm でいちど陰る)
→ A' 6 (オルゴールとフルート) → 寝息 2 (ハープだけ)
"""
from arrange import Song

BPM, BAR = 60, 3
A1, B, A3, TAIL, BARS = 0, 8, 16, 22, 24

A_CH = "F | Gm/F | F | Bb/F | Am | Gm | Bb | F"
B_CH = "F | F | Bb/F | F | Eb | Bbm | F/C | C7sus4"
A3_CH = "F | Gm/F | F | Bb/F | Bb | F"
TAIL_CH = "Bb/F | F"
A_MEL = ("A5:2 G5:1 | Bb5:2 G5:1 | F5:1 A5:1 C6:1 | D6:2 Bb5:1 | "
         "C6:2 A5:1 | G5:2 D5:1 | F5:1 D5:1 Bb4:1 | C5:3")
# 心臓の動機を長調でほどく: F → C → D → C
B_MEL = "F4:3 | C4:3 | D4:2 F4:1 | C4:3 | Bb3:1 Eb4:1 G4:1 | F4:2 Db4:1 | C4:2 A3:1 | C4:3"
B_ECHO = "G5:2 Eb5:1 | F5:2 Db5:1 | A5:1 F5:1 C5:1 | C5:3"
A3_MEL = "A5:2 G5:1 | Bb5:2 G5:1 | F5:1 A5:1 C6:1 | D6:2 Bb5:1 | F5:1 D5:1 F5:1 | A5:3"

CHORD_PLAN = [(A_CH, A1), (B_CH, B), (A3_CH, A3), (TAIL_CH, TAIL)]
MELODY_GROUPS = ("melody", "second")
LEVELS = {"melody": -9, "second": -13, "harp": -12, "pad": -17, "choir": -16, "bass": -16, "chimes": -25}


def build(mute=()):
    s = Song(BPM, BAR, BARS, seed=777)
    s.phrase_bars = 2
    s.dyn = [(0, -4), (B, -2), (B + 5, -1), (A3, -3), (TAIL, -6), (BARS, -6)]
    for prog, bar0, n in ((A_CH, A1, 8), (B_CH, B, 8), (A3_CH, A3, 6), (TAIL_CH, TAIL, 2)):
        # ゆりかご: 1 拍目と 3 拍目に揺れる (6 つの均等な分散和音にしない)
        s.arp("harp", prog, bar0, "harp", [0, 3, None, None, 2, 4], step=0.5, vel=0.45, center=62, count=5, low=(41, 53), pan=0.25, wet=0.55, ring=3.0)
        if bar0 == TAIL:
            continue
        s.bassline("contrabass", prog, bar0, "bass", ((0, "R", 1.0),), vel=0.32, low=(29, 41), wet=0.35)
        s.pad("strings", prog, bar0, "pad", vel=0.3 if bar0 != B else 0.38, center=57, count=3, overlap=1.1)
        if bar0 == B:
            s.pad("oohs", prog, bar0, "choir", vel=0.4, center=62, count=4)
    s.line("celesta", A_MEL, A1, "melody", pan=-0.1, vel=0.6)
    s.line("cello", B_MEL, B, "melody", pan=-0.15, vel=0.68, legato=1.0)
    s.line("celesta", B_ECHO, B + 4, "second", pan=0.35, vel=0.35)
    s.line("musicbox", A3_MEL, A3, "melody", pan=0.1, vel=0.55)
    s.line("flute", A3_MEL, A3, "second", pan=-0.25, vel=0.4, octave=-1)
    for k in (0, 8, 16):
        s.perc("chimes", k, 1, [(0, 0.16)], "chimes", pan=0.5, wet=0.85)
    return s.render(LEVELS, mute, reverb=4.6, damp=0.45, target_rms_db=-21.0)
