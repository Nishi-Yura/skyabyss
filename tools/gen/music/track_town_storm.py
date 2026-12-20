# -*- coding: utf-8 -*-
"""風待の里 (town_storm)。ホ短調の五音音階 (E G A B D) 4/4、84。高地の風の民の里 (12/21 書き直し: 間を聞かせる)。
形: A 6 (琴だけで始まり、2 小節目から尺八。6 小節の句) → B 8 (尺八が歌い、琴が分散和音で答える)
→ 間 4 (尺八も琴も休む。風鈴と遠い和太鼓と弦の持続音だけ) → A' 8 (全員。弦が支える) → 終わり 2 (琴だけ、D | Bm → 頭へ)
"""
from arrange import TAIKO_TO, Song

BPM, BAR = 84, 4
A, B, MA, A2, TAIL, BARS = 0, 6, 14, 18, 26, 28

A_CH = "Em | D | Am | Em | G | Bm"
B_CH = "Em | G | D | Am | Em | G | Bm7 | Em"
MA_CH = "Am | Em | Am | Bm"
A2_CH = "Em | D | Am | Em | G | Bm | Am | Em"
TAIL_CH = "D | Bm"
A_MEL = "r:4 | r:2 A4:1 B4:1 | E5:3 D5:1 | B4:4 | D5:2 B4:1 G4:1 | F#4:2 D4:2"
B_MEL = "E5:3 G5:1 | G5:2 D5:2 | D5:4 | E5:2 C5:2 | B4:3 E5:1 | D5:2 B4:1 G4:1 | B4:2 A4:1 F#4:1 | E4:4"
A2_MEL = "E4:2 G4:1 B4:1 | r:2 A4:1 B4:1 | E5:3 D5:1 | B4:4 | D5:2 B4:1 G4:1 | F#4:2 D4:2 | C5:2 B4:1 A4:1 | B4:4"

CHORD_PLAN = [(A_CH, A), (B_CH, B), (MA_CH, MA), (A2_CH, A2), (TAIL_CH, TAIL)]
MELODY_GROUPS = ("melody",)
LEVELS = {"melody": -7, "koto": -11, "pad": -17, "drone": -18, "bass": -16, "chimes": -31, "taiko": -24}


def build(mute=()):
    s = Song(BPM, BAR, BARS, seed=51)
    s.phrase_depth = 0.2
    s.dyn = [(0, -5), (B, -2), (MA, -6), (A2, 0), (TAIL, -2), (BARS, -3)]
    koto = [0, 2, 3, 4, None, 3, 2, None]
    for prog, bar0 in ((A_CH, A), (B_CH, B), (A2_CH, A2), (TAIL_CH, TAIL)):
        s.arp("koto", prog, bar0, "koto", koto, step=0.5, vel=0.55, center=64, pan=-0.3, wet=0.35, ring=2.0)
    s.line("shakuhachi", A_MEL, A, "melody", pan=0.15, vel=0.66, legato=1.0)
    s.line("shakuhachi", B_MEL, B, "melody", pan=0.15, vel=0.72, legato=1.0)
    s.bassline("contrabass", B_CH, B, "bass", ((0, "R", 1.0),), vel=0.4, low=(36, 48), wet=0.3)
    # 間: 風鈴・遠い和太鼓・弦の持続音だけ
    s.pad("tremolo", MA_CH, MA, "drone", vel=0.3, center=52, count=2)
    s.perc("chimes", MA, 4, [(0, 0.25), (2.5, 0.18)], "chimes", pan=0.5, wet=0.85)
    s.perc("taiko", MA + 1, 1, [(0, 0.5), (0.6, 0.3)], "taiko", wet=0.7, bend=TAIKO_TO["E"])
    s.perc("taiko", MA + 3, 1, [(0, 0.55)], "taiko", wet=0.7, bend=TAIKO_TO["B"])
    # A': 全員
    s.line("shakuhachi", A2_MEL, A2, "melody", pan=0.15, vel=0.76, legato=1.0)
    s.pad("strings", A2_CH, A2, "pad", vel=0.4, center=57)
    s.bassline("contrabass", A2_CH, A2, "bass", ((0, "R", 1.0),), vel=0.42, low=(36, 48), wet=0.3)
    s.perc("taiko", A2, 8, [(0, 0.45)], "taiko", wet=0.6, bend=TAIKO_TO["E"])
    s.perc("chimes", A2, 4, [(0, 0.18)], "chimes", pan=0.5, wet=0.85)
    s.pad("strings", TAIL_CH, TAIL, "pad", vel=0.3, center=57)
    return s.render(LEVELS, mute, reverb=3.4, target_rms_db=-20.5)
