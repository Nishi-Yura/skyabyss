# -*- coding: utf-8 -*-
"""ボス (boss)。7/8、8 分音符 = 304。D の音を鳴らし続ける上で、低い弦が半音 (D-Eb) でかみつく刻みを回す。
和音を順に進めない: 低音が D → F → Ab と居場所を変え、そのたびに空気が変わる (12/23 書き直し。前は Dm-Bb-C-A の 4 拍子)。
形: 前 2 (刻みと和太鼓) → A 8 (ホルン。2+2+3 の足どり) → A' 8 (+ トランペットの 5 度と合唱) → B 8 (F の上。3+2+2 に替わり、バイオリンの長い音)
→ C 6 (D から三全音はなれた Ab の上) → 止め 4 (太鼓と金管の打ちだけ。すき間) → A'' 8 (全部) → 尾 4 (全員で刻みを同じ音で)
"""
from arrange import TAIKO_TO, Song

BPM, BAR = 304, 7
INTRO, A1, A2, B, C, BRK, A3, TURN, BARS = 0, 2, 10, 18, 26, 32, 36, 44, 48

INTRO_CH = "D5 | D5"
A_CH = "D5 | D5 | Eb/D | D5 | D5 | Cm/D | Eb/D | D5"
B_CH = "F5 | G/F | F5 | G/F | F5 | G/F | Eb/F | Eb/F"
C_CH = "Abm | Abm | Bb/Ab | Abm | Bb/Ab | A5"
BRK_CH = "D5 | D5 | Eb/D | D5"
TURN_CH = "Eb/D | Eb/D | D5 | D5"
RIFF_D = "D3:1 D3:1 Eb3:1 D3:1 A3:1 G3:1 Eb3:1 | D3:1 D3:1 F3:1 Eb3:1 D3:1 C3:1 Eb3:1"
RIFF_F = "F3:1 F3:1 C4:1 F3:1 F3:1 B3:1 G3:1 | F3:1 A3:1 G3:1 F3:1 B3:1 C4:1 G3:1"
RIFF_AB = "Ab2:1 Ab2:1 Eb3:1 Ab2:1 B2:1 Bb2:1 Ab2:1 | Ab2:1 Eb3:1 D3:1 Ab2:1 B2:1 Bb2:1 Eb3:1"
RIFF_A = "A2:1 A2:1 E3:1 A2:1 E3:1 D3:1 C3:1"  # D へ戻る足がかり
A_MEL = ("D4:4 Eb4:3 | D4:2 r:2 A4:3 | Bb4:4 G4:3 | F4:2 Eb4:2 D4:3 | "
         "D4:4 Eb4:3 | G4:2 r:2 C5:3 | Bb4:4 G4:3 | D5:4 C5:1 Bb4:1 A4:1")
B_MEL = "C5:7 | B4:4 G4:3 | A4:4 C5:3 | D5:7 | F5:4 C5:3 | D5:4 B4:3 | Bb4:4 G4:3 | Eb5:7"
C_MEL = "Eb5:4 Ab5:3 | B5:7 | Bb5:4 F5:3 | Eb5:4 Ab5:3 | D6:4 Bb5:3 | A5:7"

CHORD_PLAN = [(INTRO_CH, INTRO), (A_CH, A1), (A_CH, A2), (B_CH, B), (C_CH, C), (BRK_CH, BRK), (A_CH, A3), (TURN_CH, TURN)]
MELODY_GROUPS = ("melody", "second")
LEVELS = {"melody": -6, "second": -10, "ostinato": -10, "stab": -12, "choir": -15, "bass": -13, "taiko": -11, "snare": -18,
          "timp": -14, "cymbal": -20}
STAB = {"D": (50, 57, 62), "Eb": (51, 58, 63), "F": (53, 60, 65), "Ab": (56, 59, 63)}


def riff(s, text, bar0, n, octave=0):
    """2 小節の刻みを n 小節ぶん。チェロとコントラバスの 8 度"""
    bars = [x.strip() for x in text.split("|")]
    t = " | ".join(bars[i % 2] for i in range(n))
    s.line("cello", t, bar0, "ostinato", pan=-0.2, vel=0.66, octave=octave, legato=0.75, wet=0.18)
    s.line("strings_fast", t, bar0, "ostinato", pan=0.2, vel=0.5, octave=octave, legato=0.7, wet=0.2)


def stab(s, bar, beats, name, vel=0.62):
    for beat in beats:
        for m in STAB[name]:
            s.hit("brass", m, bar * BAR + beat, vel, "stab", pan=0.1, wet=0.25, dur=1.1)


def build(mute=()):
    s = Song(BPM, BAR, BARS, seed=121)
    s.dyn = [(0, -4), (A1, -2), (A2, 0), (B, -2), (C, 0), (BRK - 0.1, 1), (BRK, -2), (A3 - 0.1, -1), (A3, 1.5), (TURN, 1), (BARS, -4)]
    for t, bar0, n in ((RIFF_D, INTRO, 2), (RIFF_D, A1, 8), (RIFF_D, A2, 8), (RIFF_F, B, 8), (RIFF_AB, C, 5), (RIFF_A, C + 5, 1), (RIFF_D, A3, 8), (RIFF_D, TURN, 4)):
        riff(s, t, bar0, n)
    # 低音は動かない (持続)
    for prog, bar0 in ((A_CH, A1), (A_CH, A2), (B_CH, B), (C_CH, C), (A_CH, A3), (TURN_CH, TURN)):
        s.bassline("contrabass", prog, bar0, "bass", ((0, "R", 0.55), (4, "R", 0.4)), vel=0.62, low=(29, 41))
    walk = [(0, 0.75), (2, 0.45), (4, 0.65), (5, 0.35), (6, 0.42)]     # 2+2+3
    turn = [(0, 0.72), (3, 0.5), (5, 0.55), (6, 0.35)]                 # 3+2+2
    for bar0, n, p in ((INTRO, 2, walk), (A1, 8, walk), (A2, 8, walk), (B, 8, turn), (C, 6, walk), (A3, 8, walk), (TURN, 4, walk)):
        s.perc("taiko", bar0, n, p, "taiko", pan=-0.1, wet=0.3, bend=TAIKO_TO["D"])
    for bar0, n in ((A2, 8), (C, 6), (A3, 8), (TURN, 4)):
        s.perc("snare", bar0, n, [(2, 0.3), (4, 0.38), (6, 0.22)], "snare", pan=0.2)
    # 金管の打ち: 毎小節ではなく、2 小節に 1 度の合いの手
    for k in range(8):
        name = "Eb" if k in (2, 6) else "D"
        if k % 2:
            stab(s, A1 + k, (2,), name, 0.5)
        stab(s, A2 + k, (0, 4) if k % 2 else (4,), name, 0.6)
        stab(s, A3 + k, (0, 4) if k % 2 else (2, 4), name, 0.68)
    for k in range(6):
        stab(s, C + k, (4,), "Ab", 0.55)
    # 止め: 打って、黙る
    for k, beats in enumerate(((0,), (0, 4), (0,), (0, 2, 4))):
        stab(s, BRK + k, beats, "D" if k != 2 else "Eb", 0.75)
        s.perc("taiko", BRK + k, 1, [(b, 0.85) for b in beats], "taiko", pan=-0.1, wet=0.5, bend=TAIKO_TO["D"])
    s.perc(("timpani", 50), BRK + 3, 1, [(4, 0.4), (4.5, 0.4), (5, 0.45), (5.5, 0.5), (6, 0.55), (6.5, 0.65)], "timp")
    for bar0 in (A2, C, A3):
        s.perc("crash", bar0, 1, [(0, 0.45)], "cymbal", pan=0.3, wet=0.5)
    s.pad("choir", A_CH, A2, "choir", vel=0.48, center=57, count=3)
    s.pad("tremolo", B_CH, B, "choir", vel=0.45, center=60, count=4)
    s.pad("choir", C_CH, C, "choir", vel=0.55, center=59, count=4)
    s.pad("choir", A_CH, A3, "choir", vel=0.58, center=60, count=4)
    s.line("horn", A_MEL, A1, "melody", pan=-0.1, vel=0.8)
    s.line("horn", A_MEL, A2, "melody", pan=-0.1, vel=0.85)
    from score import shift
    s.line("trumpet", shift(A_MEL, 7), A2, "second", pan=0.2, vel=0.5)   # 5 度で重ねる
    s.line("violin", B_MEL, B, "melody", pan=0.1, vel=0.8, legato=1.0)
    s.line("violin", C_MEL, C, "melody", pan=0.1, vel=0.85, legato=1.0)
    s.line("horn", C_MEL, C, "second", pan=-0.2, vel=0.62, octave=-1)
    s.line("horn", A_MEL, A3, "melody", pan=-0.1, vel=0.9)
    s.line("trumpet", A_MEL, A3, "second", pan=0.2, vel=0.68, octave=1)
    s.line("trombone", RIFF_D + " | " + RIFF_D, TURN, "second", pan=-0.1, vel=0.6, legato=0.7)
    s.perc(("timpani", 50), TURN, 4, [(0, 0.55), (2, 0.4), (4, 0.5), (6, 0.45)], "timp")
    return s.render(LEVELS, mute, reverb=2.2, damp=0.6)
