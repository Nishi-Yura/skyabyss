# -*- coding: utf-8 -*-
"""終章の雲海 (cloudsea、docs/design/50)。ニ・リディア 3/4、72。雲の上の静かな広さと、旅の終わりの寂しさ:
ハープの分散和音、フルートの旋律、合唱 (ウー) と弦の敷き、オルゴールとグロッケン、遠いチャイム。
形 (12/21 書き直し、12/22 組み替え): A 8 (ハープ + フルート) → A' 8 (フルート + バイオリン + グロッケン、すぐ重ねる)
→ B 8 (合唱が歌い、弦。フルートが後半で 8 度下に添う) → 漂い 4 (旋律が消え、ハープと風鈴だけで雲の上を流れ、D の上で E と D が行き来したまま頭へ。12/23 G の和音をやめ、最後までリディア (G#) の明るさで通す)
"""
from arrange import Song

BPM, BAR = 72, 3
A1, A3, B, DRIFT, BARS = 0, 8, 16, 24, 28

A_CH = "D | E/D | D | E/D | Bm | F#m | E/D | D"
B_CH = "Bm | E/B | Bm | C#m | F#m | E/F# | D | E/D"
DRIFT_CH = "E/D | D | E/D | D"
A_MEL = ("A5:2 F#5:1 | G#5:2 B5:1 | A5:1 F#5:1 D5:1 | E5:3 | "
         "F#5:2 D5:1 | A5:2 C#5:1 | B4:1 E5:1 G#5:1 | F#5:3")
B_MEL = ("D6:2 B5:1 | B5:2 G#5:1 | F#5:1 B5:1 D6:1 | C#6:3 | A5:2 F#5:1 | G#5:2 E5:1 | D5:1 F#5:1 A5:1 | G#5:3")

CHORD_PLAN = [(A_CH, A1), (A_CH, A3), (B_CH, B), (DRIFT_CH, DRIFT)]
MELODY_GROUPS = ("melody", "second", "box")
LEVELS = {"melody": -9, "second": -12, "box": -16, "harp": -12, "choir": -15, "pad": -16, "bass": -15, "chimes": -24}


def build(mute=()):
    s = Song(BPM, BAR, BARS, seed=501)
    s.phrase_bars = 2
    s.dyn = [(0, -3), (A3, -1), (B, 0), (DRIFT - 0.25, -1), (DRIFT, -5), (BARS, -4)]
    for prog, bar0, n in ((A_CH, A1, 8), (A_CH, A3, 8), (B_CH, B, 8), (DRIFT_CH, DRIFT, 4)):
        s.arp("harp", prog, bar0, "harp", [0, 2, 3, 4, 3, 2], step=0.5, vel=0.5, center=64, count=4, low=(38, 50), pan=-0.25,
              wet=0.5, ring=2.0)
        s.perc("chimes", bar0, max(1, n // 4), [(0, 0.2)], "chimes", pan=0.5, wet=0.8)
        if bar0 == DRIFT:
            continue
        s.bassline("contrabass", prog, bar0, "bass", ((0, "R", 1.0),), vel=0.35, low=(33, 45), wet=0.3)
        s.pad("oohs", prog, bar0, "choir", vel=0.38 if bar0 == A1 else 0.45, center=62, count=4)
        if bar0 != A1:
            s.pad("strings", prog, bar0, "pad", vel=0.4, center=57, count=3)
    s.perc("chimes", DRIFT + 2, 1, [(1, 0.16)], "chimes", pan=-0.5, wet=0.85)
    s.line("flute", A_MEL, A1, "melody", pan=0.15, vel=0.65)
    s.line("flute", A_MEL, A3, "melody", pan=0.15, vel=0.7)
    s.line("violin", A_MEL, A3, "second", pan=-0.15, vel=0.5, octave=-1)
    s.line("glock", A_MEL, A3, "box", pan=-0.35, vel=0.4)
    s.line("oohs", B_MEL, B, "melody", pan=0.0, vel=0.66, legato=1.0)
    s.line("flute", B_MEL, B + 4, "second", pan=0.25, vel=0.42, octave=-1)
    return s.render(LEVELS, mute, reverb=4.4, damp=0.45, target_rms_db=-20.0)
