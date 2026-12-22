# -*- coding: utf-8 -*-
"""はじまりの島 (island、土地 1)。ト長調 6/8 (8 分音符 = 192)。朝の目覚め (12/23 和音と旋律を書き直し。前は G-D-Em-C の進行だった)。
低い G がとどまり、C へ傾いては戻る。A' で F (七つ目を下げた和音) が一度だけ差し、外の海が見える。終わりは C から G へ静かに着く。
形: 夜明け 2 (ハープだけ) → A 8 (笛とギター、まだ薄い) → B 6 (6 小節の句。フルートと弦がホ短調へ陰る)
→ A' 8 (笛にクラリネットの長い対旋律、振り物) → 余韻 4 (笛のこだまだけ残して夜明けへ戻る)
拍は 8 分音符で数える (一小節 6)
"""
from arrange import Song

BPM, BAR = 192, 6
DAWN, A, B, A2, TAG, BARS = 0, 2, 10, 16, 24, 28

DAWN_CH = "G | C/G"
A_CH = "G | C/G | G | Am | Em | D | C | G"
B_CH = "Em | Am | Em | C | Bm | D"
A2_CH = "G | C/G | G | Am | F | C | D | G"
TAG_CH = "C/G | G | C/G | G"
A_MEL = ("D4:2 G4:1 B4:2 D5:1 | C5:3 G4:2 E4:1 | D4:2 G4:1 B4:2 G4:1 | A4:3 r:3 | "
         "B4:2 E5:1 G5:2 E5:1 | D5:2 A4:1 F#4:2 A4:1 | G4:2 C5:1 E5:2 C5:1 | B4:6")
B_MEL = "B4:3 E5:3 | C5:2 E5:1 A5:3 | G5:2 E5:1 B4:3 | G4:2 C5:1 E5:3 | D5:2 F#5:1 B5:3 | A5:6"
A2_MEL = ("D4:2 G4:1 B4:2 D5:1 | C5:3 G4:2 E4:1 | D4:2 G4:1 B4:2 G4:1 | A4:3 E4:3 | "
          "A4:2 F4:1 C5:2 A4:1 | G4:2 C5:1 E5:2 C5:1 | D5:2 A4:1 F#4:2 A4:1 | G4:6")
COUNTER = "B3:6 | C4:6 | B3:6 | C4:6 | C4:6 | G3:6 | A3:6 | B3:6"
ECHO = "r:3 C5:3 | B4:3 D5:3 | C5:3 E5:3 | D5:6"

CHORD_PLAN = [(DAWN_CH, DAWN), (A_CH, A), (B_CH, B), (A2_CH, A2), (TAG_CH, TAG)]
MELODY_GROUPS = ("melody", "flute", "counter")
LEVELS = {"melody": -7, "flute": -9, "counter": -13, "guitar": -12, "harp": -13, "pad": -17, "bass": -15, "shaker": -25}


def build(mute=()):
    s = Song(BPM, BAR, BARS, seed=21)
    s.phrase_bars = 2
    s.dyn = [(0, -5), (DAWN, -5), (A, -3), (B, -2), (A2, 0), (TAG, -3), (BARS, -5)]
    roll = [0, 2, 3, 4, 3, 2]
    strum = [0, 2, 3, 1, 3, 2]
    # 夜明け: ハープだけ
    s.arp("harp", DAWN_CH, DAWN, "harp", roll, step=1, vel=0.45, center=64, pan=0.3, wet=0.5, ring=2.4)
    # A: 笛とギター (弦はまだ入らない)
    s.line("whistle", A_MEL, A, "melody", pan=0.15, vel=0.66, octave=1)
    s.arp("guitar", A_CH, A, "guitar", strum, step=1, vel=0.55, center=59, pan=-0.3, wet=0.25, ring=1.4)
    s.bassline("contrabass", A_CH, A, "bass", ((0, "R", 0.9),), vel=0.4, low=(38, 50), wet=0.25)
    # B: 6 小節の句。フルートと弦が陰る
    s.line("flute", B_MEL, B, "flute", pan=-0.1, vel=0.66)
    s.pad("strings", B_CH, B, "pad", vel=0.42, center=59)
    s.arp("harp", B_CH, B, "harp", roll, step=1, vel=0.45, center=64, pan=0.3, wet=0.5, ring=2.4)
    s.bassline("contrabass", B_CH, B, "bass", ((0, "R", 1.0),), vel=0.42, low=(38, 50), wet=0.25)
    # A': 笛にクラリネットの長い対旋律、振り物
    s.line("whistle", A2_MEL, A2, "melody", pan=0.15, vel=0.72, octave=1)
    s.line("clarinet", COUNTER, A2, "counter", pan=-0.25, vel=0.45, octave=1, legato=1.0)
    s.arp("guitar", A2_CH, A2, "guitar", strum, step=1, vel=0.6, center=59, pan=-0.3, wet=0.25, ring=1.4)
    s.pad("strings", A2_CH, A2, "pad", vel=0.36, center=59)
    s.bassline("contrabass", A2_CH, A2, "bass", ((0, "R", 0.5), (3, "5", 0.5)), vel=0.45, low=(38, 50), wet=0.2)
    s.perc("shaker", A2, 8, [(0, 0.3), (2, 0.18), (3, 0.25), (5, 0.18)], "shaker", pan=0.4)
    # 余韻: 笛のこだまとハープだけ
    s.line("whistle", ECHO, TAG, "melody", pan=0.3, vel=0.5, octave=1)
    s.arp("harp", TAG_CH, TAG, "harp", roll, step=1, vel=0.42, center=64, pan=0.3, wet=0.55, ring=2.4)
    s.pad("strings", TAG_CH, TAG, "pad", vel=0.3, center=59)
    return s.render(LEVELS, mute)
