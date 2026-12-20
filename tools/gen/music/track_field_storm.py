# -*- coding: utf-8 -*-
"""雷翼の高地 (field_storm、土地 4)。ロ短調 4/4、126。嵐の緊張 (12/21 書き直し、12/22 形を組み替え)。
形: 来る 2 (和太鼓とトレモロだけ) → A 8 (尺八とフルート) → B 6 (ホルン。6 小節の句で前のめりに)
→ A' 8 (尺八 + ホルンの 8 度下、金管の強音) → B' 6 (尺八が B を歌い、弦が 8 度上で叫ぶ。いちばん荒れる)
→ 目 4 (嵐の目。打楽器が止み、フルートと薄い弦だけ。F# で止まり、また嵐が来る)
"""
from arrange import TAIKO_TO, Song

BPM, BAR = 126, 4
IN, A1, B, A3, B2, EYE, BARS = 0, 2, 10, 16, 24, 30, 34

A_CH = "Bm | G | A | F# | Bm | G | Em | F#"
B_CH = "G | A | Bm | Bm | F#sus4 F# | F#"
IN_CH = "Bm | Bm"
EYE_CH = "Gmaj7 | Em7 | Gmaj7 | F#sus4 F#"
EYE_MEL = "B5:4 | G5:2 E5:2 | D5:4 | C#5:4"
A_MEL = ("F#5:2 B5:1 A5:1 | G5:1.5 F#5:.5 D5:2 | E5:1 F#5:1 A5:1 E5:1 | F#5:2 C#5:2 | "
         "B4:1 D5:1 F#5:2 | G5:2 B5:1 G5:1 | E5:1 G5:1 B5:1.5 A5:.5 | A#5:2 F#5:2")
B_MEL = ("D5:2 B4:2 | C#5:2 E5:2 | F#5:3 E5:.5 D5:.5 | D5:2 B4:2 | "
         "G5:2 D5:1 B4:1 | A4:1 C#5:1 E5:2 | B4:2 A#4:2 | C#5:4")

CHORD_PLAN = [(IN_CH, IN), (A_CH, A1), (B_CH, B), (A_CH, A3), (B_CH, B2), (EYE_CH, EYE)]
MELODY_GROUPS = ("melody", "second")
LEVELS = {"melody": -6, "second": -10, "tremolo": -12, "bass": -12, "taiko": -14, "timp": -16, "stab": -14, "cymbal": -22}


def build(mute=()):
    s = Song(BPM, BAR, BARS, seed=91)
    s.dyn = [(0, -3), (A1, -2), (B, 0), (A3, 0.5), (B2, 1.5), (EYE - 0.25, 1), (EYE, -7), (BARS, -6)]
    b6 = "|".join(B_MEL.split("|")[:4] + B_MEL.split("|")[6:])
    for prog, bar0, n in ((IN_CH, IN, 2), (A_CH, A1, 8), (B_CH, B, 6), (A_CH, A3, 8), (B_CH, B2, 6)):
        s.pad("tremolo", prog, bar0, "tremolo", vel=0.5 if bar0 in (IN, A1) else 0.62, center=59, count=4)
        s.perc("taiko", bar0, n, [(0, 0.6), (1.5, 0.35), (2, 0.45), (3.5, 0.4)], "taiko", pan=-0.1, wet=0.35, bend=TAIKO_TO["F#"])
        if bar0 == IN:
            continue
        s.bassline("contrabass", prog, bar0, "bass", ((0, "R", 0.5), (2, "R", 0.25), (3, "R", 0.25)), vel=0.6, low=(35, 47))
        s.timp(prog, bar0, [(0, 0.5), (3.5, 0.35)], "timp", wet=0.4)
        if bar0 in (B, A3, B2):
            s.pad("brass", prog, bar0, "stab", vel=0.55 if bar0 != B2 else 0.62, center=57, count=3, overlap=0.25)
    s.line("shakuhachi", A_MEL, A1, "melody", pan=0.1, vel=0.75)
    s.line("flute", A_MEL, A1, "second", pan=-0.15, vel=0.48)
    s.line("horn", b6, B, "melody", pan=-0.1, vel=0.8)
    s.line("strings_fast", b6, B, "second", pan=0.2, vel=0.5, octave=1)
    s.line("shakuhachi", A_MEL, A3, "melody", pan=0.1, vel=0.82)
    s.line("horn", A_MEL, A3, "second", pan=-0.2, vel=0.55, octave=-1)
    s.perc("crash", A3, 1, [(0, 0.45)], "cymbal", pan=0.3, wet=0.5)
    s.line("shakuhachi", b6, B2, "melody", pan=0.1, vel=0.85, octave=1)
    s.line("strings_fast", b6, B2, "second", pan=-0.2, vel=0.55, octave=1)
    s.perc("crash", B2, 1, [(0, 0.5)], "cymbal", pan=-0.3, wet=0.5)
    # 嵐の目
    s.pad("strings", EYE_CH, EYE, "tremolo", vel=0.32, center=62, count=4)
    s.line("flute", EYE_MEL, EYE, "melody", pan=0.15, vel=0.55, legato=1.0)
    return s.render(LEVELS, mute, reverb=3.0)
