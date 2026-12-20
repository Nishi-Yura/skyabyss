# -*- coding: utf-8 -*-
"""巨神の背 (back、試練の道)。ハ短調 4/4、96。謎めいた緊張 (12/21 書き直し、12/22 形を組み替え)。
形: A 8 (ピチカートの刻み + チェレスタの「巨神の歌」) → 息 4 (刻みが止まる。低い C の持続と合唱のかたまり、遠いチャイムだけ。
巨神が息をする間) → A' 8 (チェレスタ + グロッケン。合唱が敷く) → B 8 (合唱が歌い、ティンパニの脈。曲の山は終わりに来る)
→ 戻り 2 (Ab | G)
"""
from arrange import Song

BPM, BAR = 96, 4
A1, BREATH, A3, B, TURN, BARS = 0, 8, 12, 20, 28, 30

A_CH = "Cm | Ab | Fm | G | Cm | Ab | Db | G"
B_CH = "Ab | Eb | Fm | Cm | Ab | Eb | Fm | G"
TURN_CH = "Ab | G"
BREATH_CH = "Cm | Db | Cm | G"
A_MEL = ("G5:1 Eb5:1 C5:2 | C6:1 Ab5:1 Eb5:2 | F5:1 Ab5:1 C6:1 Ab5:1 | B4:2 D5:1 G5:1 | "
         "G5:1 Eb5:1 C5:2 | Ab5:2 G5:1 Eb5:1 | F5:1 Ab5:1 Db6:2 | B5:4")
B_MEL = ("C5:4 | Bb4:2 G4:2 | Ab4:2 C5:2 | G4:4 | Eb5:2 C5:2 | Eb5:2 Bb4:2 | F5:2 Ab5:2 | G5:2 F5:1 D5:1")
TURN_MEL = "Eb5:2 C5:2 | B4:2 D5:2"

CHORD_PLAN = [(A_CH, A1), (BREATH_CH, BREATH), (A_CH, A3), (B_CH, B), (TURN_CH, TURN)]
MELODY_GROUPS = ("melody", "choir_mel")
LEVELS = {"melody": -9, "choir_mel": -8, "ostinato": -12, "choir": -15, "bass": -13, "timp": -16, "chimes": -24}


def build(mute=()):
    s = Song(BPM, BAR, BARS, seed=111)
    s.dyn = [(0, -3), (BREATH - 0.25, -3), (BREATH, -7), (A3 - 0.25, -6), (A3, -1), (B, 0.5), (TURN, -2), (BARS, -3)]
    ost = [0, None, 2, 0, 1, None, 2, 1]
    for prog, bar0, n in ((A_CH, A1, 8), (A_CH, A3, 8), (B_CH, B, 8), (TURN_CH, TURN, 2)):
        s.arp("pizz", prog, bar0, "ostinato", ost, step=0.5, vel=0.6, center=52, count=3, low=(36, 48), pan=-0.2, wet=0.3,
              ring=0.8)
        s.bassline("contrabass", prog, bar0, "bass", ((0, "R", 1.0),), vel=0.45, low=(31, 43))
        if bar0 != A1:
            s.pad("oohs", prog, bar0, "choir", vel=0.4 if bar0 == A3 else 0.45, center=60, count=4)
        if bar0 in (B, TURN):
            s.timp(prog, bar0, [(0, 0.45), (2, 0.25)], "timp", wet=0.4)
        s.perc("chimes", bar0, n // 2 if n > 1 else 1, [(0, 0.2)], "chimes", pan=0.5, wet=0.7)
    # 息: 刻みが止まり、低い C と合唱のかたまりだけ
    for k, m in enumerate((36, 37, 36, 31)):
        s.hit("contrabass", m, (BREATH + k) * BAR, 0.45, "bass", wet=0.5, dur=BAR * 1.05)
    s.pad("oohs", BREATH_CH, BREATH, "choir", vel=0.4, center=58, count=4)
    s.perc("chimes", BREATH + 1, 1, [(0, 0.22)], "chimes", pan=-0.5, wet=0.8)
    s.perc("chimes", BREATH + 3, 1, [(2, 0.18)], "chimes", pan=0.5, wet=0.8)
    s.line("celesta", A_MEL, A1, "melody", pan=0.3, vel=0.66)
    s.line("celesta", A_MEL, A3, "melody", pan=0.3, vel=0.7)
    s.line("glock", A_MEL, A3, "melody", pan=-0.3, vel=0.4)
    s.line("oohs", B_MEL, B, "choir_mel", pan=0.0, vel=0.68, legato=1.0)
    s.line("celesta", "|".join(B_MEL.split("|")[4:]), B + 4, "melody", pan=0.35, vel=0.45, octave=1)
    s.line("oohs", TURN_MEL, TURN, "choir_mel", pan=0.0, vel=0.6, legato=1.0)
    s.perc(("timpani", 43), TURN + 1, 1, [(2, 0.35), (2.5, 0.4), (3, 0.45), (3.5, 0.55)], "timp")
    return s.render(LEVELS, mute, reverb=3.6, damp=0.5)
