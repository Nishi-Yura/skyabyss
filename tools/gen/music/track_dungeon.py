# -*- coding: utf-8 -*-
"""地下のダンジョン (dungeon、docs/design/55)。イ短調 4/4、84。湿った岩の奥へ下りる探検:
低いピチカートの刻み、ダルシマーとハープの滴、ファゴットとイングリッシュホルンの旋律、遠い和太鼓、まれな管の鐘。
形: A 8 (刻み + ファゴット) → A 8 (+ 合唱・太鼓) → B 8 (イングリッシュホルンが歌う) → A 8 (全部) → 戻り 2 (F | E)
"""
from arrange import Song

BPM, BAR = 84, 4
A1, A2, B, A3, TURN, BARS = 0, 8, 16, 24, 32, 34

A_CH = "Am | F | G | Em | Am | Dm | E | E"
B_CH = "Dm | Am | Bb | E | Dm | Am | F | E"
TURN_CH = "F | E"
A_MEL = ("E5:2 C5:1 A4:1 | F5:2 E5:1 C5:1 | D5:1 B4:1 G4:2 | E5:4 | "
         "A5:2 G5:1 E5:1 | F5:1 E5:1 D5:2 | B4:1 C5:1 D5:1 G#5:1 | E5:4")
B_MEL = ("D5:2 F5:2 | E5:3 C5:1 | D5:2 Bb4:2 | G#4:4 | A4:1 D5:1 F5:2 | E5:2 A5:2 | A5:1 G5:1 F5:1 C5:1 | B4:2 G#4:2")
TURN_MEL = "C5:2 A4:2 | B4:2 G#4:2"

CHORD_PLAN = [(A_CH, A1), (A_CH, A2), (B_CH, B), (A_CH, A3), (TURN_CH, TURN)]
MELODY_GROUPS = ("melody", "second")
LEVELS = {"melody": -9, "second": -12, "ostinato": -12, "drip": -17, "choir": -16, "bass": -13, "drums": -17, "bell": -24}


def build(mute=()):
    s = Song(BPM, BAR, BARS, seed=551)
    ost = [0, None, 1, 0, 2, None, 1, None]
    drip = [4, None, None, 3, None, 5, None, None]
    for prog, bar0, n in ((A_CH, A1, 8), (A_CH, A2, 8), (B_CH, B, 8), (A_CH, A3, 8), (TURN_CH, TURN, 2)):
        s.arp("pizz", prog, bar0, "ostinato", ost, step=0.5, vel=0.6, center=50, count=3, low=(33, 45), pan=-0.2, wet=0.3,
              ring=0.8)
        s.bassline("contrabass", prog, bar0, "bass", ((0, "R", 1.0), (2.5, "R", 0.6)), vel=0.45, low=(28, 40))
        s.arp("dulcimer", prog, bar0, "drip", drip, step=0.5, vel=0.45, center=76, count=6, low=(64, 76), pan=0.45, wet=0.7,
              ring=1.0)
        if bar0 != A1:
            s.pad("oohs", prog, bar0, "choir", vel=0.4, center=57, count=4)
            s.perc("taiko", bar0, n, [(0, 0.5), (2.5, 0.3)], "drums", wet=0.6)
    s.line("bassoon", A_MEL, A1, "melody", pan=0.1, vel=0.7, octave=-1)
    s.line("bassoon", A_MEL, A2, "melody", pan=0.1, vel=0.7, octave=-1)
    s.line("harp", A_MEL, A2, "second", pan=-0.3, vel=0.45)
    s.line("english_horn", B_MEL, B, "melody", pan=0.0, vel=0.75)
    s.line("english_horn", A_MEL, A3, "melody", pan=0.0, vel=0.75)
    s.line("bassoon", A_MEL, A3, "second", pan=0.2, vel=0.55, octave=-1)
    s.line("english_horn", TURN_MEL, TURN, "melody", pan=0.0, vel=0.65)
    for bar0 in (7, 23):
        s.hit("tubular", 64, bar0 * BAR + 2, 0.35, "bell", pan=0.4, wet=0.85, dur=3.0)
    return s.render(LEVELS, mute, reverb=4.2, damp=0.6, target_rms_db=-20.0)
