# -*- coding: utf-8 -*-
"""潮殻の浜 (field_tide、土地 3)。変ロ長調 6/8 (8 分音符 = 168)。寄せては返す波 (12/21 書き直し、12/22 形を組み替え)。
形: 凪 4 (頭。クラリネットの独り歌とハープだけ。拍が止まったように始まる) → A 8 (フルート)
→ B 8 (弦がト短調で歌い、フルートが後半で重なる) → A' 8 (フルート + クラリネットの 3 度下、シンバルの寄せ)
→ 波 2 (ハープの上りと低い弦だけ。引き波で凪へ戻る)
拍は 8 分音符で数える (一小節 6)
"""
from arrange import Song

BPM, BAR = 168, 6
CALM, A1, B, A3, WAVE, BARS = 0, 4, 12, 20, 28, 30

A_CH = "Bb | F/A | Gm | Eb | Bb | F | Eb | F"
B_CH = "Gm | Eb | Bb | F | Gm | Eb | Cm | F"
WAVE_CH = "Bb | Ebmaj7"
CALM_CH = "Gm | Ebmaj7 | Cm7 | F"
CALM_MEL = "D5:6 | Eb5:3 G5:3 | C5:6 | C5:3 A4:3"
A_MEL = ("F5:3 D5:2 Bb4:1 | C5:3 A4:3 | Bb4:2 D5:1 G5:3 | G5:4 F5:1 Eb5:1 | "
         "D5:3 F5:2 Bb5:1 | A5:3 F5:2 C5:1 | G5:2 F5:1 Eb5:3 | F5:6")
A_LOW = ("D5:3 Bb4:2 F4:1 | A4:3 F4:3 | G4:2 Bb4:1 D5:3 | Eb5:4 D5:1 C5:1 | "
         "Bb4:3 D5:2 F5:1 | F5:3 C5:2 A4:1 | Eb5:2 D5:1 Bb4:3 | C5:6")
B_MEL = ("G5:3 Bb5:3 | Bb5:2 G5:1 Eb5:3 | F5:3 D5:3 | C5:2 D5:1 F5:3 | "
         "D5:2 G5:1 Bb5:3 | Bb5:3 G5:3 | Eb5:2 G5:1 C6:3 | A5:6")

CHORD_PLAN = [(CALM_CH, CALM), (A_CH, A1), (B_CH, B), (A_CH, A3), (WAVE_CH, WAVE)]
MELODY_GROUPS = ("melody", "second")
LEVELS = {"melody": -7, "second": -11, "harp": -11, "pad": -15, "bass": -14, "cymbal": -24}


def build(mute=()):
    s = Song(BPM, BAR, BARS, seed=81)
    s.phrase_bars = 2
    s.dyn = [(0, -6), (A1 - 0.5, -5), (A1, -3), (B, -1), (A3, 0), (WAVE, -3), (BARS, -5)]
    wave = [0, 2, 3, 4, 5, 4]
    for prog, bar0 in ((CALM_CH, CALM), (A_CH, A1), (B_CH, B), (A_CH, A3), (WAVE_CH, WAVE)):
        s.arp("harp", prog, bar0, "harp", wave, step=1, vel=0.5, center=62, count=5, low=(43, 55), pan=0.3, wet=0.45, ring=2.4)
        if bar0 != CALM:
            s.bassline("contrabass", prog, bar0, "bass", ((0, "R", 1.0),), vel=0.5, low=(34, 46))
        if bar0 in (B, A3):
            s.pad("strings", prog, bar0, "pad", vel=0.45, center=60, overlap=1.1)
    s.pad("strings", CALM_CH, CALM, "pad", vel=0.25, center=55, overlap=1.1)
    s.line("clarinet", CALM_MEL, CALM, "melody", pan=-0.1, vel=0.6, legato=1.0)
    s.line("flute", A_MEL, A1, "melody", pan=0.1, vel=0.7)
    s.line("strings_fast", B_MEL, B, "melody", pan=-0.1, vel=0.7)
    s.line("flute", "|".join(B_MEL.split("|")[4:]), B + 4, "second", pan=0.25, vel=0.5)
    s.line("flute", A_MEL, A3, "melody", pan=0.1, vel=0.78)
    s.line("clarinet", A_LOW, A3, "second", pan=-0.2, vel=0.56)
    for k in (0, 4):
        s.perc("cymbal", A3 + k, 1, [(0, 0.3)], "cymbal", pan=0.4, wet=0.6)
    return s.render(LEVELS, mute, reverb=3.2)
