# -*- coding: utf-8 -*-
"""汐守の港 (town_tide)。ハ長調 6/8 (8 分音符 = 180)。浜の港の舟歌 (12/23 和音と旋律を書き直し。前は C-Am-F-G の進行だった)。
低音が C-B-(D)-C-F-E-D-G と隣の音へ歩く (和音が跳ばない)。B はイ短調のまま F# を使い、古い舟歌の明るさにする。
形: A 8 (アコーディオン) → B 8 (クラリネット。Am と D を行き来する) → A' 8 (全音上のニ長調へ上がる。フルートとアコーディオン、ハープの波)
→ 戻り 2 (Em7 | G でハ長調へ帰る)
拍は 8 分音符で数える (一小節 6)
"""
from arrange import HAND_TO, Song
from score import shift

BPM, BAR = 180, 6
A, B, A2, TURN, BARS = 0, 8, 16, 24, 26

A_CH = "C | G/B | Dm | C | F | C/E | Dm | G"
B_CH = "Am | D/A | Am | Em | C | G | Em | A"
A2_CH = shift(A_CH, 2)
TURN_CH = "Em7 | G"
A_MEL = ("E5:3 D5:2 C5:1 | D5:3 B4:3 | A4:2 D5:1 F5:2 E5:1 | C5:6 | "
         "A4:2 C5:1 F5:2 A5:1 | G5:3 E5:3 | F5:2 D5:1 A4:2 D5:1 | B4:3 D5:3")
B_MEL = "A4:2 C5:1 E5:3 | F#5:2 D5:1 A4:3 | C5:2 E5:1 A5:3 | G5:3 E5:3 | E5:2 G5:1 C6:3 | B5:2 G5:1 D5:3 | E5:2 G5:1 B5:3 | A5:3 E5:3"
A2_MEL = shift(A_MEL, 2)
TURN_MEL = "B4:3 E5:3 | D5:3 B4:3"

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
