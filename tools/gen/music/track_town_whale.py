# -*- coding: utf-8 -*-
"""鯨見の町 (town_whale)。イ・ドリア 6/8 (8 分音符 = 204)。鯨追いの丘の町のジグ (12/21 書き直し)。
形: A 8 (笛とマンドリン。低音は A-G-F#-D-C-G-E-A と下る) → A' 8 (笛が呼び、フィドルが 1 小節ずつ答える)
→ 間 2 (手太鼓と拍子木だけ。足を踏む) → B 8 (フィドルがハ長調へ明るく歌う) → A'' 8 (全員。フィドルは笛の 8 度下)
拍は 8 分音符で数える (一小節 6)
"""
from arrange import HAND_TO, Song

BPM, BAR = 204, 6
A1, A2, BRK, B, A3, BARS = 0, 8, 16, 18, 26, 34

A_CH = "Am | Am/G | D/F# | D | C | G | Em | Am"
BRK_CH = "Am | Am"
B_CH = "C | G/B | C | Am | D | D/F# | G | Em"
A_MEL = ("A4:1 B4:1 C5:1 E5:2 A4:1 | G4:2 A4:1 C5:2 E5:1 | F#5:2 E5:1 D5:2 A4:1 | F#4:3 A4:3 | "
         "E5:1 D5:1 C5:1 G4:2 C5:1 | D5:2 B4:1 G4:2 B4:1 | E5:1 F#5:1 G5:1 B5:2 G5:1 | A5:3 E5:2 C5:1")
CALL = ("A4:1 B4:1 C5:1 E5:2 A4:1 | r:6 | F#5:2 E5:1 D5:2 A4:1 | r:6 | "
        "E5:1 D5:1 C5:1 G4:2 C5:1 | r:6 | E5:1 F#5:1 G5:1 B5:2 G5:1 | r:6")
ANSWER = ("r:6 | G4:2 A4:1 C5:2 E5:1 | r:6 | F#4:3 A4:3 | "
          "r:6 | D5:2 B4:1 G4:2 B4:1 | r:6 | A4:3 E4:2 C4:1")
B_MEL = ("E5:2 G5:1 C6:2 G5:1 | D5:2 G5:1 B5:2 G5:1 | E5:2 C5:1 G5:2 E5:1 | C5:3 A4:3 | "
         "F#5:2 A5:1 D5:2 F#5:1 | A5:2 F#5:1 D5:2 F#5:1 | G5:2 D5:1 B4:2 D5:1 | E5:3 B4:3")

CHORD_PLAN = [(A_CH, A1), (A_CH, A2), (BRK_CH, BRK), (B_CH, B), (A_CH, A3)]
MELODY_GROUPS = ("melody", "fiddle")
LEVELS = {"melody": -7, "fiddle": -8, "mandolin": -11, "accordion": -17, "bass": -13, "hand": -18, "clap": -24, "tamb": -27}


def build(mute=()):
    s = Song(BPM, BAR, BARS, seed=31)
    s.phrase_bars = 2
    s.dyn = [(0, -2), (A2, -1), (BRK, -3), (B, -1.5), (A3, 0.5), (BARS, -2)]
    strum = [0, 2, 3, 1, 3, 2]
    for prog, bar0, n in ((A_CH, A1, 8), (A_CH, A2, 8), (B_CH, B, 8), (A_CH, A3, 8)):
        s.arp("mandolin", prog, bar0, "mandolin", strum, step=1, vel=0.58, center=64, pan=-0.35, wet=0.22, ring=1.3, low=(52, 64))
        s.bassline("bass", prog, bar0, "bass", ((0, "R", 0.5), (3, "5", 0.5)), vel=0.6, low=(40, 52))
        s.perc("hand", bar0, n, [(0, 0.6), (2, 0.28), (3, 0.45), (5, 0.3)], "hand", pan=-0.15, bend=HAND_TO["A"])
    s.pad("accordion", B_CH, B, "accordion", vel=0.36, center=57, count=3)
    s.pad("accordion", A_CH, A3, "accordion", vel=0.34, center=57, count=3)
    # A: 笛
    s.line("whistle", A_MEL, A1, "melody", pan=0.15, vel=0.7, octave=1)
    # A': 呼びと答え
    s.line("whistle", CALL, A2, "melody", pan=0.2, vel=0.72, octave=1)
    s.line("violin", ANSWER, A2, "fiddle", pan=-0.25, vel=0.7)
    # 間: 手太鼓と拍子木で足を踏む
    s.perc("hand", BRK, 2, [(0, 0.75), (1, 0.3), (2, 0.5), (3, 0.75), (4, 0.3), (5, 0.55)], "hand", pan=-0.15, bend=HAND_TO["A"])
    s.perc("claves", BRK, 2, [(0, 0.4), (3, 0.4), (4.5, 0.28)], "clap", pan=0.3, wet=0.4)
    s.bassline("bass", BRK_CH, BRK, "bass", ((0, "R", 0.4),), vel=0.55, low=(40, 52))
    # B: フィドルが明るく
    s.line("violin", B_MEL, B, "fiddle", pan=-0.2, vel=0.74)
    s.line("whistle", B_MEL, B + 4, "melody", pan=0.2, vel=0.45)
    # A'': 全員
    s.line("whistle", A_MEL, A3, "melody", pan=0.15, vel=0.78, octave=1)
    s.line("violin", A_MEL, A3, "fiddle", pan=-0.2, vel=0.6)
    s.perc("tamb", A3, 8, [(0, 0.3), (3, 0.3)], "tamb", pan=0.45)
    return s.render(LEVELS, mute)
