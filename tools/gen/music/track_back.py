# -*- coding: utf-8 -*-
"""巨神の背 (back、試練の道)。5/4、96。大きな生き物の背を歩く: 3 小節で一息 (二つ吸って一つ吐く) の句と、3+2 のピチカートの足どり。
低い C の上で Db が半音こすれる。属和音で折り返さない (12/23 書き直し。前は 4/4 の Cm-Ab-Fm-G)。
形: A 9 (チェレスタの「巨神の歌」G-Eb-C) → 息 3 (足が止まる。低い C と合唱だけ) → A' 9 (グロッケンの影と合唱) → B 6 (合唱が変ホ短調で歌う)
→ 尾 2
"""
from arrange import Song

BPM, BAR = 96, 5
A1, BREATH, A3, B, TURN, BARS = 0, 9, 12, 21, 27, 29

A_CH = "Cm | Db/C | Cm | Cm | Fm/C | Cm | Ab/C | Db/C | Cm"
BREATH_CH = "C5 | Db/C | C5"
B_CH = "Ebm | Ebm | Fm/Eb | Db | Db | Cm"
TURN_CH = "Db/C | Cm"
A_MEL = ("G5:1 Eb5:1 C5:3 | Db5:1 F5:1 Ab5:3 | G5:5 | G5:1 Eb5:1 C5:3 | C6:1 Ab5:1 F5:3 | G5:5 | "
         "Eb5:1 Ab5:1 C6:3 | Db6:1 Ab5:1 F5:3 | Eb5:3 C5:2")
B_MEL = "Bb4:3 Gb4:2 | Eb4:5 | Ab4:3 C5:2 | F4:3 Ab4:2 | Db5:5 | C5:5"

CHORD_PLAN = [(A_CH, A1), (BREATH_CH, BREATH), (A_CH, A3), (B_CH, B), (TURN_CH, TURN)]
MELODY_GROUPS = ("melody", "choir_mel")
LEVELS = {"melody": -9, "choir_mel": -8, "ostinato": -12, "choir": -15, "bass": -13, "timp": -17, "chimes": -24}


def build(mute=()):
    s = Song(BPM, BAR, BARS, seed=111)
    s.phrase_bars = 3
    s.phrase_depth = 0.24  # 息の山
    s.dyn = [(0, -3), (BREATH - 0.2, -3), (BREATH, -7), (A3 - 0.2, -6), (A3, -1), (B, 0.5), (TURN, -2), (BARS, -3)]
    step = [0, None, 2, 0, 1, None, 0, 2, None, 1]  # 3+2
    for prog, bar0, n in ((A_CH, A1, 9), (A_CH, A3, 9), (B_CH, B, 6), (TURN_CH, TURN, 2)):
        s.arp("pizz", prog, bar0, "ostinato", step, step=0.5, vel=0.6, center=52, count=3, low=(36, 48), pan=-0.2, wet=0.3, ring=0.8)
        s.bassline("contrabass", prog, bar0, "bass", ((0, "R", 0.6), (3, "R", 0.4)), vel=0.45, low=(31, 43))
        if bar0 != A1:
            s.pad("oohs", prog, bar0, "choir", vel=0.4 if bar0 == A3 else 0.45, center=58, count=4)
        if bar0 == B:
            s.timp(prog, bar0, [(0, 0.45), (3, 0.28)], "timp", wet=0.4)
        for k in range(2, n, 3):  # 息の終わりにだけ鳴る
            s.perc("chimes", bar0 + k, 1, [(1, 0.18)], "chimes", pan=0.5, wet=0.7)
    for k, m in enumerate((36, 37, 36)):
        s.hit("contrabass", m, (BREATH + k) * BAR, 0.45, "bass", wet=0.5, dur=BAR * 1.05)
    s.pad("oohs", BREATH_CH, BREATH, "choir", vel=0.4, center=56, count=3)
    s.perc("chimes", BREATH + 1, 1, [(0, 0.22)], "chimes", pan=-0.5, wet=0.8)
    s.line("celesta", A_MEL, A1, "melody", pan=0.3, vel=0.66)
    s.line("celesta", A_MEL, A3, "melody", pan=0.3, vel=0.7)
    s.line("glock", A_MEL, A3, "melody", pan=-0.3, vel=0.36)
    s.line("oohs", B_MEL, B, "choir_mel", vel=0.68, legato=1.0)
    s.line("cello", B_MEL, B, "melody", pan=-0.25, vel=0.42, octave=-1, legato=1.0)
    return s.render(LEVELS, mute, reverb=3.6, damp=0.5)
