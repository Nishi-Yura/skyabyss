# -*- coding: utf-8 -*-
"""都のまわりの野 (meadow、土地 0)。ヘ長調 4/4、104。旅立ちの曲 (12/21 書き直し: ありきたりの和音の回しと型どおりの形をやめる)。
形: 前置き 2 (ギターだけ) → A 8 (ホルンが歌う。低音は下がっていく) → A' 8 (フルートが合いの手、D7・借りた Bbm の色)
→ B 8 (短調で弦が静かに歌う。太鼓は休む) → A'' 8 (全員。ホルンと弦が重なる) → 戻り 2 (Bbmaj7 | Csus4 C7)
強弱は区切りごとに上げ下げし (dyn)、頭と終わりは同じ大きさ。
"""
from arrange import HAND_TO, Song

BPM, BAR = 104, 4
INTRO, A, A2, B, A3, TURN, BARS = 0, 2, 10, 18, 26, 34, 36

INTRO_CH = "F | Fmaj7"
A_CH = "F | C/E | Dm | Dm/C | Bb | F/A | Gm7 | C7"
A2_CH = "F | C/E | Dm | D7 | Gm | Bbm | F/C | C7"
B_CH = "Dm | Gm/D | Dm | Am | Bb | F/A | Gm7 | Csus4 C"
TURN_CH = "Bbmaj7 | Csus4 C7"
A_MEL = ("r:1 C4:.5 F4:.5 A4:1.5 G4:.5 | G4:2 E4:1 r:1 | F4:.5 G4:.5 A4:1 D5:1.5 C5:.5 | C5:3 r:1 | "
         "Bb4:1 D5:1 F5:1.5 D5:.5 | C5:2 A4:1 F4:1 | G4:1 Bb4:.5 A4:.5 G4:1 F4:1 | E4:2 G4:1 r:1")
A2_MEL = ("r:1 C4:.5 F4:.5 A4:1.5 G4:.5 | G4:2 E4:1 r:1 | F4:.5 G4:.5 A4:1 D5:1.5 C5:.5 | C5:2 A4:1 F#4:1 | "
          "G4:1 Bb4:1 D5:1.5 C5:.5 | Db5:2 Bb4:1 F4:1 | C5:1.5 A4:.5 F4:1 A4:1 | G4:3 r:1")
# フルートの合いの手 (ホルンの休みに答える)
ANSWER = "A5:.5 C6:.5 r:3 | r:3 G5:.5 Bb5:.5 | r:4 | r:3 A5:1 | r:4 | r:4 | r:4 | r:3 E5:.5 G5:.5"
B_MEL = "A4:2 D5:2 | D5:3 Bb4:1 | D5:2 F5:1.5 D5:.5 | C5:4 | Bb4:2 D5:2 | F5:2 A5:1.5 F5:.5 | D5:2 Bb4:2 | G4:2 E4:2"
TURN_MEL = "r:2 D5:1 C5:1 | Bb4:1 A4:1 G4:1 C4:1"

CHORD_PLAN = [(INTRO_CH, INTRO), (A_CH, A), (A2_CH, A2), (B_CH, B), (A2_CH, A3), (TURN_CH, TURN)]
MELODY_GROUPS = ("melody", "flute", "strings_mel")
LEVELS = {"melody": -6, "flute": -10, "strings_mel": -8, "guitar": -12, "pizz": -12, "pad": -16, "harp": -14,
          "perc": -19, "tamb": -24, "timp": -19}


def build(mute=()):
    s = Song(BPM, BAR, BARS, seed=11)
    s.dyn = [(0, -4), (INTRO, -4), (A, -3), (A2, -1.5), (B, -3.5), (B + 6, -1), (A3, 0.5), (TURN, -1), (BARS, -4)]
    pick = [0, 2, 1, 3, 2, 1, 3, 2]
    # 前置き: ギターだけ
    s.arp("guitar", INTRO_CH, INTRO, "guitar", pick, step=0.5, vel=0.55, center=57, pan=-0.3, wet=0.3)
    s.gliss("harp", (A * BAR) - 1.5, "F4", "F", 8)
    # A: ホルンが歌う。低音は F-E-D-C-Bb-A-G-C と下がる (和音の転回)
    s.line("horn", A_MEL, A, "melody", pan=-0.1, vel=0.7)
    s.arp("guitar", A_CH, A, "guitar", pick, step=0.5, vel=0.6, center=57, pan=-0.35, wet=0.25)
    s.bassline("pizz", A_CH, A, "pizz", ((0, "R", 0.5), (2, "5", 0.5)), vel=0.7)
    s.pad("strings", A_CH, A, "pad", vel=0.32)
    # A': フルートの合いの手、手太鼓が入る
    s.line("horn", A2_MEL, A2, "melody", pan=-0.1, vel=0.75)
    s.line("flute", ANSWER, A2, "flute", pan=0.3, vel=0.6)
    s.arp("guitar", A2_CH, A2, "guitar", [0, 2, 1, 3, 4, 3, 2, 1], step=0.5, vel=0.62, center=57, pan=-0.35, wet=0.25)
    s.bassline("pizz", A2_CH, A2, "pizz", ((0, "R", 0.5), (2, "5", 0.4), (3.5, "P", 0.4)), vel=0.74)
    s.pad("strings", A2_CH, A2, "pad", vel=0.38)
    s.perc("hand", A2, 8, [(0, 0.45), (2.5, 0.28)], "perc", pan=-0.2, bend=HAND_TO["A"])
    # B: 短調で弦が歌う。太鼓は休み、ハープがゆっくり和音をほどく
    s.line("violin", B_MEL, B, "strings_mel", pan=0.1, vel=0.62, legato=1.0)
    s.line("clarinet", B_MEL, B + 4, "flute", pan=-0.25, vel=0.4, octave=-1)
    s.arp("harp", B_CH, B, "harp", [0, 2, 3, 4, 3, 2], step=0.75, vel=0.5, center=62, pan=0.35, wet=0.45, ring=2.2)
    s.bassline("contrabass", B_CH, B, "pizz", ((0, "R", 1.0),), vel=0.5, low=(33, 45), wet=0.25)
    s.pad("strings", B_CH, B, "pad", vel=0.42, center=55)
    s.perc(("timpani", 41), B + 7, 1, [(2, 0.3), (2.5, 0.35), (3, 0.42), (3.5, 0.5)], "timp")
    # A'': 全員。ホルンに弦が 8 度上で重なり、フルートの合いの手
    s.line("horn", A2_MEL, A3, "melody", pan=-0.1, vel=0.8)
    s.line("strings_fast", A2_MEL, A3, "strings_mel", pan=0.15, vel=0.5, octave=1)
    s.line("flute", ANSWER, A3, "flute", pan=0.3, vel=0.66)
    s.arp("guitar", A2_CH, A3, "guitar", [0, 2, 1, 3, 4, 3, 2, 1], step=0.5, vel=0.66, center=57, pan=-0.35, wet=0.25)
    s.bassline("pizz", A2_CH, A3, "pizz", ((0, "R", 0.5), (1.5, "8", 0.3), (2, "5", 0.4), (3.5, "P", 0.4)), vel=0.8)
    s.pad("strings", A2_CH, A3, "pad", vel=0.5)
    s.perc("tamb", A3, 8, [(1, 0.35), (3, 0.3), (3.5, 0.18)], "tamb", pan=0.4)
    s.perc("hand", A3, 8, [(0, 0.55), (1.5, 0.28), (2.5, 0.35)], "perc", pan=-0.2, bend=HAND_TO["A"])
    # 戻り: 前置きへ静かに下りる
    s.line("horn", TURN_MEL, TURN, "melody", pan=-0.1, vel=0.62)
    s.arp("guitar", TURN_CH, TURN, "guitar", pick, step=0.5, vel=0.55, center=57, pan=-0.35, wet=0.3)
    s.bassline("pizz", TURN_CH, TURN, "pizz", ((0, "R", 0.5), (2, "5", 0.5)), vel=0.65)
    s.pad("strings", TURN_CH, TURN, "pad", vel=0.34)
    return s.render(LEVELS, mute)
