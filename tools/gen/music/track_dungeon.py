# -*- coding: utf-8 -*-
"""地下のダンジョン (dungeon、docs/design/55)。4/4、84。湿った岩の奥へ下りる探検: 低い A の上で Bb (半音) と Eb (三全音) が影のように差す。
属和音も終わりの形も使わず、5 小節の句で足もとをずらす。低いピチカート、ダルシマーの滴、ファゴットとイングリッシュホルン、遠い和太鼓、まれな管の鐘
(12/23 書き直し。前は Am-F-G-Em の進行だった)。
形: A 10 (ファゴット) → 間 2 (滴と低い音だけ。部屋を抜ける) → B 10 (低音が E・D へ。イングリッシュホルンと合唱) → 間 2 → A' 10 (全部)
"""
from arrange import Song

BPM, BAR = 84, 4
A1, D1, B, D2, A3, BARS = 0, 10, 12, 22, 24, 34

A_CH = "Am | Am | Bb/A | Am | Eb/A | Am | Am | Gm/A | Bb/A | Am"
B_CH = "Em | F/E | Em | Bb/E | Em | Dm | Dm | Eb/D | Dm | Bb/E"
D1_CH = "Eb/A | A5"
D2_CH = "Bb/E | A5"
A_MEL = ("E5:3 C5:1 | A4:4 | Bb4:2 D5:2 | E5:2 C5:2 | Eb5:3 Bb4:1 | "
         "C5:2 E5:2 | A5:4 | G5:2 D5:2 | F5:2 D5:2 | E5:4")
B_MEL = ("B4:2 E5:2 | F5:3 C5:1 | B4:4 | Bb4:2 D5:2 | E5:4 | "
         "F5:2 A5:2 | D5:4 | Eb5:2 G5:2 | A5:3 F5:1 | D5:4")

CHORD_PLAN = [(A_CH, A1), (D1_CH, D1), (B_CH, B), (D2_CH, D2), (A_CH, A3)]
MELODY_GROUPS = ("melody", "second")
LEVELS = {"melody": -9, "second": -12, "ostinato": -12, "drip": -17, "choir": -16, "bass": -12, "drums": -17, "bell": -23}


def build(mute=()):
    s = Song(BPM, BAR, BARS, seed=551)
    s.phrase_bars = 5
    s.dyn = [(0, -3), (D1 - 0.25, -3), (D1, -7), (B - 0.25, -6), (B, -1), (D2 - 0.25, -1), (D2, -8), (A3 - 0.25, -7), (A3, 0), (BARS, -3)]
    ost = [0, None, 1, 0, None, 2, None, None]
    drip = [4, None, None, 3, None, None, 5, None, None, None]  # 5 拍で一回り: 小節の頭とそろわない滴
    for prog, bar0, n in ((A_CH, A1, 10), (D1_CH, D1, 2), (B_CH, B, 10), (D2_CH, D2, 2), (A_CH, A3, 10)):
        s.arp("dulcimer", prog, bar0, "drip", drip, step=0.5, vel=0.45, center=76, count=6, low=(64, 76), pan=0.45, wet=0.75, ring=1.0)
        if bar0 in (D1, D2):
            s.bassline("contrabass", prog, bar0, "bass", ((0, "R", 1.0),), vel=0.42, low=(28, 40))
            continue
        s.arp("pizz", prog, bar0, "ostinato", ost, step=0.5, vel=0.6, center=50, count=3, low=(33, 45), pan=-0.2, wet=0.3, ring=0.8)
        s.bassline("contrabass", prog, bar0, "bass", ((0, "R", 1.0),), vel=0.45, low=(28, 40))
        if bar0 != A1:
            s.pad("oohs", prog, bar0, "choir", vel=0.4, center=56, count=4)
            s.perc("taiko", bar0, n, [(0, 0.45), (2.5, 0.3)], "drums", wet=0.65)
    s.line("bassoon", A_MEL, A1, "melody", pan=0.1, vel=0.7, octave=-1)
    s.line("english_horn", B_MEL, B, "melody", vel=0.75)
    s.line("english_horn", A_MEL, A3, "melody", vel=0.75)
    s.line("bassoon", A_MEL, A3, "second", pan=0.2, vel=0.55, octave=-1)
    for t, p, m in ((D1 * BAR + 1, 0.4, 63), ((D2 + 1) * BAR, -0.4, 64), (4 * BAR, 0.3, 58)):
        s.hit("tubular", m, t, 0.35, "bell", pan=p, wet=0.85, dur=3.0)
    return s.render(LEVELS, mute, reverb=4.2, damp=0.6, target_rms_db=-20.0)
