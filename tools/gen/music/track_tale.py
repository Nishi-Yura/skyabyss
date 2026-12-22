# -*- coding: utf-8 -*-
"""語り (tale)。ニ・ドリア 3/4、84。語りの紙芝居 (StoryReelScreen: 開幕・章の巨神・終章へ上る・月の核の終わり) の後ろで流す。
語り部の曲: ハープの分散和音、フルートの旋律、チェロの合いの手、チェレスタ。頭はタイトルの「上がる」D-A-D を語りの速さで。
形: 前 2 (ハープだけ) → A 8 (フルート) → B 8 (チェロが歌い、フルートが休む。語りの声の邪魔をしない低い所) → A' 6 (チェレスタ + フルート)
→ 戻り 2 (Bb | A)
"""
from arrange import Song

BPM, BAR = 84, 3
INTRO, A1, B, A3, TURN, BARS = 0, 2, 10, 18, 24, 26

INTRO_CH = "Dm | Dm"
A_CH = "Dm | G | Dm | C | Dm | F | Am | Dm"
B_CH = "Dm | Am | C | F | Bb | Am | G | Asus4"
A3_CH = "Dm | G | Dm | C | Am | Dm"
TURN_CH = "Bb | Asus4"
A_MEL = ("D5:1 A5:1 D6:1 | B5:2 A5:1 | F5:1 E5:1 D5:1 | E5:3 | "
         "D5:1 A5:1 D6:1 | F6:2 E6:1 | C6:1 A5:1 E5:1 | D5:3")
A3_MEL = "D5:1 A5:1 D6:1 | B5:2 A5:1 | F5:1 E5:1 D5:1 | E5:3 | C6:1 A5:1 E5:1 | D5:3"
B_MEL = ("F3:2 D3:1 | C3:2 A2:1 | E3:2 G3:1 | F3:3 | D3:1 F3:1 Bb3:1 | A3:2 C4:1 | B3:2 G3:1 | A3:3")
TURN_MEL = "D5:2 F5:1 | E5:2 D5:1"

CHORD_PLAN = [(INTRO_CH, INTRO), (A_CH, A1), (B_CH, B), (A3_CH, A3), (TURN_CH, TURN)]
MELODY_GROUPS = ("melody", "second")
LEVELS = {"melody": -9, "second": -13, "harp": -12, "pad": -18, "bass": -16}


def build(mute=()):
    s = Song(BPM, BAR, BARS, seed=881)
    s.phrase_bars = 2
    s.dyn = [(0, -5), (A1, -3), (B, -2), (A3, -2), (TURN, -3), (BARS, -5)]
    for prog, bar0 in ((INTRO_CH, INTRO), (A_CH, A1), (B_CH, B), (A3_CH, A3), (TURN_CH, TURN)):
        s.arp("harp", prog, bar0, "harp", [0, 2, 3, 4, 3, 2], step=0.5, vel=0.48, center=62, count=5, low=(38, 50), pan=0.25,
              wet=0.45, ring=2.0)
        if bar0 == INTRO:
            continue
        s.bassline("contrabass", prog, bar0, "bass", ((0, "R", 1.0),), vel=0.32, low=(33, 45), wet=0.3)
        if bar0 in (B, A3):
            s.pad("strings", prog, bar0, "pad", vel=0.28, center=60, count=3, overlap=1.1)
    s.line("flute", A_MEL, A1, "melody", pan=-0.1, vel=0.62)
    s.line("cello", B_MEL, B, "melody", pan=-0.2, vel=0.66, legato=0.98)
    s.line("flute", "|".join(A_MEL.split("|")[4:]), B + 4, "second", pan=0.25, vel=0.32)
    s.line("celesta", A3_MEL, A3, "melody", pan=0.2, vel=0.55)
    s.line("flute", A3_MEL, A3, "second", pan=-0.2, vel=0.4, octave=-1)
    s.line("flute", TURN_MEL, TURN, "melody", pan=-0.1, vel=0.55)
    return s.render(LEVELS, mute, reverb=3.4, damp=0.5, target_rms_db=-21.0)
