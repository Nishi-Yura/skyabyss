# -*- coding: utf-8 -*-
"""雷翼の高地 (field_storm、土地 4)。ロのドリア、4/4、126。嵐の緊張。低い B が風のように鳴り続け、上は 4 度を積んだ和音 (長調でも短調でもない)。
尺八は 5 小節で一息。拍に合わせて歌わず、長く伸ばしてから落とす (12/23 書き直し。前は Bm-G-A-F# の進行だった)。
形: 来る 2 (和太鼓とトレモロだけ) → A 10 (尺八) → B 10 (低音が E へ動く。ホルン) → A' 10 (尺八 + ホルンの 8 度下、金管の打ち)
→ 目 5 (嵐の目。打楽器が止み、フルートと薄い弦だけ)
"""
from arrange import TAIKO_TO, Song

BPM, BAR = 126, 4
IN, A1, B, A3, EYE, BARS = 0, 2, 12, 22, 32, 37

IN_CH = "Bq | Bq"
A_CH = "Bq | Bq | A/B | E/B | Bq | Bq | Bq | E/B | A/B | Bq"
B_CH = "E | E | D/E | A/E | E | F#m | F#m | E/F# | A/F# | F#q"
EYE_CH = "E/B | E/B | A/B | A/B | Bq"
A_MEL = ("F#5:3 E5:1 | B4:4 | r:1 A4:1 C#5:1 E5:1 | G#5:3 E5:1 | E5:2 B4:2 | "
         "F#5:3 A5:1 | B5:4 | G#5:1 F#5:1 E5:2 | C#5:3 E5:1 | B4:4")
B_MEL = ("E4:2 G#4:1 B4:1 | E5:3 B4:1 | D5:2 A4:2 | C#5:3 A4:1 | B4:4 | "
         "A4:2 C#5:1 F#5:1 | A5:3 F#5:1 | G#5:2 E5:2 | E5:2 C#5:2 | B4:4")
EYE_MEL = "B5:4 | G#5:3 E5:1 | C#5:4 | E5:2 A5:2 | B5:4"

CHORD_PLAN = [(IN_CH, IN), (A_CH, A1), (B_CH, B), (A_CH, A3), (EYE_CH, EYE)]
MELODY_GROUPS = ("melody", "second")
LEVELS = {"melody": -6, "second": -10, "tremolo": -12, "bass": -11, "taiko": -13, "timp": -17, "stab": -14, "cymbal": -22}


def build(mute=()):
    s = Song(BPM, BAR, BARS, seed=91)
    s.phrase_bars = 5
    s.phrase_depth = 0.2
    s.dyn = [(0, -4), (A1, -2), (B, 0), (A3, 1), (EYE - 0.25, 1.5), (EYE, -7), (BARS, -6)]
    gust = [(0, 0.62), (0.75, 0.3), (1.5, 0.45), (3, 0.5), (3.5, 0.28)]
    for prog, bar0, n in ((IN_CH, IN, 2), (A_CH, A1, 10), (B_CH, B, 10), (A_CH, A3, 10)):
        s.pad("tremolo", prog, bar0, "tremolo", vel=0.5 if bar0 in (IN, A1) else 0.6, center=59, count=4)
        s.perc("taiko", bar0, n, gust, "taiko", pan=-0.1, wet=0.35, bend=TAIKO_TO["B" if bar0 != B else "E"])
        s.bassline("contrabass", prog, bar0, "bass", ((0, "R", 1.02),), vel=0.58, low=(35, 47))  # 持続
        if bar0 == IN:
            continue
        for k in range(4, n, 5):  # 息の終わりにティンパニが寄せる
            s.perc(("timpani", 47 if bar0 != B else 52), bar0 + k, 1, [(2, 0.2), (2.5, 0.28), (3, 0.38), (3.5, 0.5)], "timp", wet=0.4)
    for k in (0, 3, 5, 8):  # 金管: 嵐の合いの手 (毎小節は鳴らさない)
        for key in (59, 64, 69):
            for beat in (0, 1.5):
                s.hit("brass", key, (A3 + k) * BAR + beat, 0.6, "stab", pan=0.1, wet=0.3, dur=0.6)
    s.line("shakuhachi", A_MEL, A1, "melody", pan=0.1, vel=0.76)
    s.line("horn", B_MEL, B, "melody", pan=-0.1, vel=0.8)
    s.line("strings_fast", "|".join(B_MEL.split("|")[5:]), B + 5, "second", pan=0.2, vel=0.5, octave=1)
    s.line("shakuhachi", A_MEL, A3, "melody", pan=0.1, vel=0.85)
    s.line("horn", A_MEL, A3, "second", pan=-0.2, vel=0.58, octave=-1)
    for bar in (B, A3):
        s.perc("crash", bar, 1, [(0, 0.45)], "cymbal", pan=0.3, wet=0.5)
    s.pad("strings", EYE_CH, EYE, "tremolo", vel=0.32, center=62, count=4)
    s.line("flute", EYE_MEL, EYE, "melody", pan=0.15, vel=0.55, legato=1.0)
    return s.render(LEVELS, mute, reverb=3.0)
