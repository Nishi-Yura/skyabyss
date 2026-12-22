# -*- coding: utf-8 -*-
"""巨神の姿 (awe)。4/4、54。巨神をはじめて見る場面 (whale_first_sight・titan_first_*) の曲。低い C が鳴りやまず、その上を
和音のかたまりがそのままの形で半音・短 3 度と平行にずれる (Cm・Db・Ebm)。どこへも解決しない = 大きすぎて測れない。
ホルンが心臓の動機 (ため息の短 6 度) を C-G-Ab-G で。拍はほとんど打たない (12/23 書き直し。前は Cm-Ab-Fm-G の進行だった)。
形: 深み 3 (低い C とトレモロだけ) → A 7 (ホルンの動機) → B 8 (低音がはじめて動く。Ab、そして C から三全音の F#)
→ A' 6 (C に戻り、全部) → 消える 2 (トレモロと鐘)
"""
from arrange import Song

BPM, BAR = 54, 4
DEEP, A1, B, A3, TURN, BARS = 0, 3, 10, 18, 24, 26

DEEP_CH = "C5 | C5 | C5"
A_CH = "Cm | Db/C | Cm | Ebm/C | Cm | Db/C | Cm"
B_CH = "Abm | Abm | Bb/Ab | Abm | F#m | F#m | G#m/F# | D/F#"
A3_CH = "Cm | Db/C | Cm | Ebm/C | Db/C | Cm"
TURN_CH = "C5 | C5"
A_MEL = "C4:2 G4:2 | Ab4:3 F4:1 | G4:4 | Gb4:2 Bb4:2 | C4:2 G4:2 | Ab4:2 Db5:2 | C5:4"
B_MEL = "Eb5:4 | B4:2 Eb5:2 | F5:3 D5:1 | Eb5:4 | C#5:4 | A4:2 C#5:2 | D#5:3 B4:1 | D5:4"
A3_MEL = "C4:2 G4:2 | Ab4:3 F4:1 | G4:2 C5:2 | Bb4:2 Gb4:2 | Ab4:2 Db5:2 | C5:4"

CHORD_PLAN = [(DEEP_CH, DEEP), (A_CH, A1), (B_CH, B), (A3_CH, A3), (TURN_CH, TURN)]
MELODY_GROUPS = ("melody", "second")
LEVELS = {"melody": -7, "second": -11, "tremolo": -14, "choir": -12, "brass": -15, "bass": -11, "timp": -17, "bell": -21}


def build(mute=()):
    s = Song(BPM, BAR, BARS, seed=661)
    s.phrase_depth = 0.08
    s.dyn = [(0, -7), (A1, -4), (B, -2), (B + 4, 1), (A3 - 0.1, 1), (A3, 1.5), (TURN, -4), (BARS, -7)]
    for prog, bar0 in ((DEEP_CH, DEEP), (A_CH, A1), (B_CH, B), (A3_CH, A3), (TURN_CH, TURN)):
        s.pad("tremolo", prog, bar0, "tremolo", vel=0.42, center=48, count=3)
        s.bassline("contrabass", prog, bar0, "bass", ((0, "R", 1.02),), vel=0.5, low=(30, 41), wet=0.35)
    s.pad("oohs", A_CH, A1, "choir", vel=0.42, center=58, count=4)
    s.pad("choir", B_CH, B, "choir", vel=0.5, center=60, count=4)
    s.pad("choir", A3_CH, A3, "choir", vel=0.6, center=60, count=5)
    s.pad("trombone", B_CH, B, "brass", vel=0.4, center=50, count=3)
    s.pad("brass", A3_CH, A3, "brass", vel=0.52, center=55, count=3)
    # 打つのは区切りの前の寄せだけ
    for bar in (A1 - 1, B - 1, B + 3, A3 - 1):
        s.perc(("timpani", 48 if bar != B + 3 else 44), bar, 1, [(2, 0.12), (2.5, 0.18), (3, 0.26), (3.25, 0.32), (3.5, 0.4), (3.75, 0.5)], "timp", wet=0.5)
    s.line("horn", A_MEL, A1, "melody", pan=-0.1, vel=0.78)
    s.line("strings", B_MEL, B, "melody", pan=0.1, vel=0.74, legato=1.0)
    s.line("horn", B_MEL, B + 0, "second", pan=-0.2, vel=0.5, octave=-1)
    s.line("horn", A3_MEL, A3, "melody", pan=-0.1, vel=0.86)
    s.line("trumpet", A3_MEL, A3, "second", pan=0.2, vel=0.55)
    for bar, m in ((0, 48), (A1, 48), (B, 56), (B + 4, 54), (A3, 48), (TURN, 48)):
        s.hit("tubular", m, bar * BAR, 0.4, "bell", pan=0.4, wet=0.9, dur=4.0)
    return s.render(LEVELS, mute, reverb=4.8, damp=0.55, target_rms_db=-19.5)
