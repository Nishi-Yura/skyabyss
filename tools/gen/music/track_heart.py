# -*- coding: utf-8 -*-
"""巨神の心臓 (heart、心臓と心臓の番人との戦い)。ヘ短調 4/4、138。心臓そのものの曲: 和太鼓の鼓動 (ドッ・クン) が曲の骨で、
低い弦が巨神の動機 F → C → Db → C (短 6 度のため息) を 3+3+2 の足どりで回し続ける。低音の F は動かず、上の声だけが苦しげに動く
(12/23 書き直し。前は Fm-Db-Eb-C の進行だった)。5 小節の句。
形: 鼓動 2 → A 10 (合唱) → A' 10 (+ ホルンと金管) → 詰まり 8 (動機が 2 小節ごとに半音ずつ上がる。鼓動が速くなる)
→ 止まる 2 (打つ音が一つだけ) → C 10 (全部)
"""
from arrange import TAIKO_TO, Song
from score import shift

BPM, BAR = 138, 4
INTRO, A1, A2, B, STOP, C, BARS = 0, 2, 12, 22, 30, 32, 42

INTRO_CH = "F5 | F5"
A_CH = "Fm | Fm | Db/F | Gb/F | Fm | Fm | Bbm/F | Db/F | Gb/F | Fm"
B_CH = "F#m | F#m | Gm | Gm | G#m | G#m | Am | Am"
STOP_CH = "F5 | F5"
MOTIF = "F3:1.5 C4:1.5 Db4:1 | C4:3 r:1"
# 動機を 5 小節の和音に沿わせたもの (Db・Gb の小節で C を伸ばすと濁る)
GROUND = ("F3:1.5 C4:1.5 Db4:1 | C4:3 r:1 | F3:1.5 Ab3:1.5 Db4:1 | Db4:3 r:1 | C4:1.5 Ab3:1.5 F3:1 | "
          "F3:1.5 C4:1.5 Db4:1 | Db4:3 r:1 | F3:1.5 Ab3:1.5 Db4:1 | Db4:1.5 Bb3:1.5 Gb3:1 | F3:3 C4:1")
A_MEL = ("C5:4 | C5:3 Ab4:1 | F5:4 | Gb5:2 Bb4:2 | C5:4 | "
         "Ab4:4 | Bb4:3 Db5:1 | F5:4 | Db5:2 Bb4:2 | C5:4")
C_MEL = ("C5:1.5 F5:1.5 Ab5:1 | C6:3 Ab5:1 | F5:2 Db5:2 | Gb5:3 Bb5:1 | C6:4 | "
         "Ab5:1.5 F5:1.5 C5:1 | Db5:3 Bb5:1 | Ab5:2 F5:2 | Gb5:2 Db5:2 | C5:4")

CHORD_PLAN = [(INTRO_CH, INTRO), (A_CH, A1), (A_CH, A2), (B_CH, B), (STOP_CH, STOP), (A_CH, C)]
MELODY_GROUPS = ("melody", "second")
LEVELS = {"melody": -7, "second": -10, "motif": -9, "strings": -13, "inner": -15, "brass": -13, "bass": -12, "heart": -9, "timp": -15,
          "snare": -19, "cymbal": -20}


def build(mute=()):
    s = Song(BPM, BAR, BARS, seed=131)
    s.phrase_bars = 5
    s.dyn = [(0, -4), (A1, -3), (A2, -1), (B, -2), (STOP - 0.1, 2), (STOP, -8), (C - 0.1, -8), (C, 1.5), (BARS - 1, 1), (BARS, -4)]
    beat = [(0, 0.85), (0.5, 0.5), (2, 0.75), (2.5, 0.42)]
    fast = [(0, 0.85), (0.5, 0.5), (1.5, 0.75), (2, 0.42), (3, 0.8), (3.5, 0.5)]
    for bar0, n, p in ((INTRO, 2, beat), (A1, 10, beat), (A2, 10, beat), (B, 4, beat), (B + 4, 4, fast), (C, 10, beat)):
        s.perc("taiko", bar0, n, p, "heart", pan=0.0, wet=0.35, bend=TAIKO_TO["F"])
    s.perc("taiko", STOP, 1, [(0, 0.9), (0.5, 0.5)], "heart", wet=0.7, bend=TAIKO_TO["F"])
    s.perc("taiko", STOP + 1, 1, [(2, 0.7), (2.5, 0.45)], "heart", wet=0.7, bend=TAIKO_TO["F"])

    def motif(bar0, n, semis=0, both=True):
        for k in range(0, n, 2):
            t = shift(MOTIF, semis)
            s.line("cello", t, bar0 + k, "motif", pan=-0.2, vel=0.8, legato=0.9)
            if both:
                s.line("contrabass", t, bar0 + k, "motif", pan=0.15, vel=0.7, octave=-1, legato=0.9)
    motif(INTRO, 2)
    for bar0 in (A1, A2, C):
        s.line("cello", GROUND, bar0, "motif", pan=-0.2, vel=0.8, legato=0.9)
        s.line("viola", GROUND, bar0, "motif", pan=0.2, vel=0.55, legato=0.9)
    # 低い F は動かない
    for prog, bar0 in ((A_CH, A1), (A_CH, A2), (B_CH, B), (A_CH, C)):
        s.bassline("contrabass", prog, bar0, "bass", ((0, "R", 0.6), (3, "R", 0.25)), vel=0.6, low=(29, 41))
    for k in range(4):
        motif(B + 2 * k, 2, k + 1)
        s.line("horn", shift("C5:1.5 F5:1.5 Ab5:1 | C5:3 r:1", k + 1), B + 2 * k, "melody", pan=-0.1, vel=0.72 + 0.05 * k, octave=-1)
        s.line("violin", shift("r:2 C6:2 | Ab5:3 r:1", k + 1), B + 2 * k, "second", pan=0.2, vel=0.6 + 0.05 * k)
    # 刻みは 3+3+2 の頭をそろえる
    for prog, bar0 in ((A_CH, A2), (B_CH, B), (A_CH, C)):
        s.arp("strings_fast", prog, bar0, "strings", [1, 2, 3, 1, 2, 3, 2, 3], step=0.5, vel=0.52, center=60, count=3, pan=0.15, wet=0.25, ring=0.8)
    for prog, bar0, v in ((A_CH, A1, 0.38), (A_CH, A2, 0.42), (B_CH, B, 0.45), (A_CH, C, 0.52)):
        s.pad("tremolo", prog, bar0, "inner", vel=v, center=58, count=4)
    for bar0, n in ((B, 8), (C, 10)):
        s.perc("snare", bar0, n, [(1.5, 0.25), (3, 0.32), (3.5, 0.25)], "snare", pan=0.2)
    for prog, bar0 in ((A_CH, A2), (A_CH, C)):
        for at, m in ((0, 0), (1.5, 0), (3, 0)):
            for k in range(0, 10, 5):  # 金管は句の頭の小節だけ、3+3+2 で打つ
                for key in (53, 60, 65):
                    s.hit("brass", key, (bar0 + k) * BAR + at, 0.62, "brass", pan=0.1, wet=0.3, dur=0.9)
        s.pad("trombone", prog, bar0, "brass", vel=0.4, center=50, count=2)
        s.perc("crash", bar0, 1, [(0, 0.5)], "cymbal", pan=0.3, wet=0.5)
    s.perc(("timpani", 53), STOP + 1, 1, [(3, 0.35), (3.25, 0.4), (3.5, 0.5), (3.75, 0.6)], "timp")
    s.timp(A_CH, C, [(0, 0.5), (1.5, 0.35), (3, 0.4)], "timp", wet=0.4)
    s.line("choir", A_MEL, A1, "melody", vel=0.72, legato=1.0)
    s.line("choir", A_MEL, A2, "melody", vel=0.78, legato=1.0)
    s.line("horn", A_MEL, A2, "second", pan=-0.2, vel=0.66, octave=-1)
    s.line("violin", C_MEL, C, "melody", pan=0.1, vel=0.86)
    s.line("choir", A_MEL, C, "second", vel=0.72, legato=1.0)
    return s.render(LEVELS, mute, reverb=3.0, damp=0.55)
