# -*- coding: utf-8 -*-
"""汐守の港 (town_tide)。ハ長調 6/8 (8 分音符 = 180)。浜の港の舟歌 (12/21 書き直し)。
形: A 8 (アコーディオン。G7 からイ短調へ落ちる) → B 8 (クラリネットがイ短調で歌う)
→ A' 8 (全音上のニ長調へ上がる。フルートとアコーディオン、ハープの波) → 戻り 2 (Am7 | G7 でハ長調へ帰る)
拍は 8 分音符で数える (一小節 6)
"""
from arrange import HAND_TO, Song

BPM, BAR = 180, 6
A, B, A2, TURN, BARS = 0, 8, 16, 24, 26

A_CH = "C | Am | F | G | C | E7 | Am | G7"
B_CH = "Am | Dm | G | C | F | Dm | E | E7"
A2_CH = "D | Bm | G | A | D | F#7 | Bm | A7"
TURN_CH = "Am7 | G7"
A_MEL = ("E5:3 D5:2 C5:1 | C5:3 A4:3 | A4:2 C5:1 F5:2 E5:1 | D5:6 | "
         "E5:2 G5:1 C6:2 G5:1 | G#5:3 B4:3 | C5:2 A4:1 E5:2 C5:1 | B4:3 D5:3")
B_MEL = "A4:2 C5:1 E5:3 | F5:2 D5:1 A4:3 | B4:2 D5:1 G5:3 | E5:6 | A4:2 C5:1 F5:3 | D5:2 F5:1 A5:3 | G#5:3 E5:3 | D5:3 B4:3"
A2_MEL = ("F#5:3 E5:2 D5:1 | D5:3 B4:3 | B4:2 D5:1 G5:2 F#5:1 | E5:6 | "
          "F#5:2 A5:1 D6:2 A5:1 | A#5:3 C#5:3 | D5:2 B4:1 F#5:2 D5:1 | C#5:3 E5:3")
TURN_MEL = "C5:3 E5:3 | D5:3 B4:3"

CHORD_PLAN = [(A_CH, A), (B_CH, B), (A2_CH, A2), (TURN_CH, TURN)]
MELODY_GROUPS = ("melody", "second")
LEVELS = {"melody": -7, "second": -10, "guitar": -12, "harp": -13, "pad": -16, "bass": -14, "hand": -18}


def build(mute=()):
    s = Song(BPM, BAR, BARS, seed=41)
    s.phrase_bars = 2
    s.dyn = [(0, -2), (B, -3), (A2, 0.5), (TURN, -1), (BARS, -2)]
    sway = [0, 3, 4, 2, 3, 4]
    for prog, bar0, n in ((A_CH, A, 8), (B_CH, B, 8), (A2_CH, A2, 8), (TURN_CH, TURN, 2)):
        s.arp("guitar", prog, bar0, "guitar", sway, step=1, vel=0.55, center=60, pan=-0.3, wet=0.25, ring=1.5)
        s.bassline("pizz", prog, bar0, "bass", ((0, "R", 0.5), (3, "5", 0.5)), vel=0.6, low=(36, 48))
    # A: アコーディオン
    s.line("accordion", A_MEL, A, "melody", pan=0.1, vel=0.68)
    s.perc("hand", A, 8, [(0, 0.45), (3, 0.3)], "hand", pan=-0.2, bend=HAND_TO["C"])
    # B: クラリネット、ハープがゆっくり
    s.line("clarinet", B_MEL, B, "melody", pan=-0.1, vel=0.7)
    s.arp("harp", B_CH, B, "harp", [0, 2, 3, 4, 3, 2], step=1, vel=0.42, center=64, pan=0.35, wet=0.5, ring=2.2)
    s.pad("strings", B_CH, B, "pad", vel=0.34, center=57)
    # A': ニ長調へ上がる
    s.line("flute", A2_MEL, A2, "melody", pan=0.15, vel=0.72)
    s.line("accordion", A2_MEL, A2, "second", pan=-0.15, vel=0.5, octave=-1)
    s.pad("strings", A2_CH, A2, "pad", vel=0.4, center=59)
    for k in range(0, 8, 2):
        s.gliss("harp", (A2 + k) * BAR + 3, "D4", "D", 7, beats=2.5, vel=0.4)
    s.perc("hand", A2, 8, [(0, 0.55), (2, 0.25), (3, 0.4), (5, 0.25)], "hand", pan=-0.2, bend=HAND_TO["D"])
    # 戻り: ハ長調へ
    s.line("clarinet", TURN_MEL, TURN, "melody", pan=-0.1, vel=0.6)
    s.pad("accordion", TURN_CH, TURN, "pad", vel=0.34, center=57, count=3)
    return s.render(LEVELS, mute)
