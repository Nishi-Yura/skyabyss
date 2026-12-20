# -*- coding: utf-8 -*-
"""ラスボス「雲上の巡礼者」(finale、docs/design/50 の 4.3)。ニ短調 4/4、150。タイトルの主題 (天へ上がる D-A-D、
淵へ下りる F-D-Bb) を戦いの速さで鳴らす: 速い弦の刻み、金管の主題、合唱、和太鼓・スネア・シンバル、ティンパニ。
形 (12/21 書き直し): 前 2 (和太鼓と刻み) → A 8 (ホルンの主題。頭は表題の「上がる」D-A-D-F) → B 8 (トランペットと合唱) → 割れ 4 (金管と弦が抜け、和太鼓と合唱の上でホルンが「上がる」を 2 度呼ぶ) → A' 8 (全部、弦が歌う) → 戻り 2 (Gm | A)
"""
from arrange import TAIKO_TO, Song

BPM, BAR = 150, 4
INTRO, A1, B, BRK, A3, TURN, BARS = 0, 2, 10, 18, 22, 30, 32

A_CH = "Dm | Bb | F | C | Dm | Bb | Gm | A"
B_CH = "Bb | C | Dm | Dm | Gm | Bb | Gm | A"
TURN_CH = "Gm | A"
INTRO_CH = "Dm | Dm"
BRK_CH = "Dm | Bb | Dm | A"
CALL = "D4:1 A4:1 D5:2 | F5:4 | D4:1 A4:1 D5:2 | E5:2 C#5:2"
A_MEL = ("D5:1 A5:1 D6:2 | F6:2 D6:1 Bb5:1 | C6:1 F5:1 A5:2 | G5:3 E5:1 | "
         "D5:1 A5:1 D6:2 | F6:2 D6:1 Bb5:1 | Bb5:1 G5:1 D5:1 G5:1 | A5:2 C#6:2")
B_MEL = ("F5:2 D5:2 | E5:2 G5:2 | A5:3 F5:1 | D5:4 | G5:2 Bb5:2 | F5:2 D5:2 | Bb5:1 A5:1 G5:1 D5:1 | E5:2 C#5:2")
TURN_MEL = "G5:2 Bb5:2 | A5:2 C#6:2"

CHORD_PLAN = [(INTRO_CH, INTRO), (A_CH, A1), (B_CH, B), (BRK_CH, BRK), (A_CH, A3), (TURN_CH, TURN)]
MELODY_GROUPS = ("melody", "second")
LEVELS = {"melody": -7, "second": -10, "ostinato": -11, "brass": -13, "choir": -13, "bass": -12, "drums": -12,
          "snare": -17, "cymbal": -20, "timp": -15}


def build(mute=()):
    s = Song(BPM, BAR, BARS, seed=561)
    s.dyn = [(0, -3), (A1, -2), (B, 0), (BRK, -3), (A3, 1.5), (TURN, 0), (BARS, -3)]
    ost = [0, 1, 2, 3, 2, 1, 2, 3]
    for prog, bar0, n in ((INTRO_CH, INTRO, 2), (A_CH, A1, 8), (B_CH, B, 8), (BRK_CH, BRK, 4), (A_CH, A3, 8), (TURN_CH, TURN, 2)):
        s.perc("taiko", bar0, n, [(0, 0.7), (1.5, 0.4), (2, 0.6), (3, 0.35), (3.5, 0.45)], "drums", wet=0.3, bend=TAIKO_TO["D"])
        if bar0 == BRK:
            s.pad("choir", prog, bar0, "choir", vel=0.6, center=62, count=4)
            s.bassline("contrabass", prog, bar0, "bass", ((0, "R", 1.0),), vel=0.55, low=(26, 38))
            continue
        s.arp("strings_fast", prog, bar0, "ostinato", ost, step=0.5, vel=0.6, center=60, count=3, low=(38, 50), pan=-0.1,
              wet=0.25, ring=0.85)
        if bar0 == INTRO:
            continue
        s.bassline("contrabass", prog, bar0, "bass", ((0, "R", 1.0), (1.5, "R", 0.6), (2, "R", 0.8), (3.5, "R", 0.6)),
                   vel=0.55, low=(26, 38))
        if bar0 != A1:
            s.pad("choir", prog, bar0, "choir", vel=0.55, center=62, count=4)
            s.pad("brass", prog, bar0, "brass", vel=0.5, center=57, count=3)
            s.perc("snare", bar0, n, [(1, 0.3), (3, 0.35), (3.75, 0.25)], "snare", pan=0.2, wet=0.25)
            s.perc("cymbal", bar0, 1, [(0, 0.4)], "cymbal", pan=0.3, wet=0.5)
            s.timp(prog, bar0, [(0, 0.55), (2, 0.35)], "timp")
    s.line("horn", A_MEL, A1, "melody", pan=-0.1, vel=0.75, octave=-1)
    s.line("trumpet", B_MEL, B, "melody", pan=0.1, vel=0.78)
    s.line("choir", B_MEL, B, "second", pan=-0.1, vel=0.6, legato=1.0, octave=-1)
    s.line("horn", CALL, BRK, "melody", pan=-0.1, vel=0.8)
    s.line("strings", A_MEL, A3, "melody", pan=0.1, vel=0.85)
    s.line("trumpet", A_MEL, A3, "second", pan=-0.2, vel=0.6, octave=-1)
    s.line("horn", TURN_MEL, TURN, "melody", pan=0.0, vel=0.75, octave=-1)
    s.perc(("timpani", 38), TURN + 1, 1, [(2, 0.4), (2.5, 0.45), (3, 0.55), (3.5, 0.65)], "timp")
    return s.render(LEVELS, mute, reverb=2.6, damp=0.5)
