# -*- coding: utf-8 -*-
"""タイトル (title)「天と淵のあいだ」。ニ短調 (ドリア)、4/4、76。主題: 天へ上がる (D → A → D → F) と、淵へ下りる (Bb → A → F → D)。
動機はそのままに、和音だけを組み直した (12/23): 前は Dm-Bb-F-C と A の折り返しだった。いまは動機の F が明るい G の和音の上に乗り (シのナチュラル)、
終わりは属和音で引っぱらずに、開いた 4 度のまま頭へ戻る。
形: 前 2 (ハープとチェレスタが「上がる」を鳴らす) → A 8 (ホルンの独奏、ハープだけが支える) → B 8 (全部。弦が歌い、ホルンが「上がる」を答える)
→ A' 6 (チェレスタとウーで静かに) → 終わり 2 (「下りる」とハープの下り)
"""
from arrange import Song

BPM, BAR = 76, 4
INTRO, A1, B, A3, TAIL, BARS = 0, 2, 10, 18, 24, 26

INTRO_CH = "Dm | G/D"
A_CH = "Dm | G/D | F | C/E | Dm | Am | G | Dm"
B_CH = "F | G | Am | Dm/A | F | Em | G/D | Asus4"
A6_CH = "Dm | G/D | F | C/E | G | Dm"
TAIL_CH = "Bb/D | Asus4"
RISE = "D5:1 A5:1 D6:2 | F6:2 D6:1 B5:1"
A_MEL = ("D4:1 A4:1 D5:2 | F5:2 D5:1 B4:1 | C5:1 F5:1 A5:2 | G5:3 E5:1 | "
         "A5:1.5 G5:.5 F5:1 E5:1 | C5:2 E5:2 | D5:1 G5:1 B5:1 G5:1 | A5:4")
B_MEL = ("C5:2 F5:2 | D5:2 G5:2 | E5:2 C6:2 | A5:3 F5:1 | F5:1 A5:1 C6:2 | B5:2 G5:2 | G5:2 D5:2 | E5:2 D5:2")
FALL = "Bb5:1 A5:1 F5:1 D5:1 | E5:2 D5:2"
CALL = "D4:1 A4:1 D5:2"

CHORD_PLAN = [(INTRO_CH, INTRO), (A_CH, A1), (B_CH, B), (A6_CH, A3), (TAIL_CH, TAIL)]
MELODY_GROUPS = ("melody", "second", "motif")
LEVELS = {"melody": -6, "second": -10, "motif": -11, "harp": -12, "pad": -14, "choir": -15, "bass": -14, "timp": -18,
          "cymbal": -23}


def build(mute=()):
    s = Song(BPM, BAR, BARS, seed=161)
    s.dyn = [(0, -5), (A1, -4), (B - 1, -3), (B, 1), (B + 7.8, 0), (A3, -4), (TAIL, -5), (BARS, -6)]
    a6 = "|".join(A_MEL.split("|")[:4] + A_MEL.split("|")[6:])
    secs = ((INTRO_CH, INTRO), (A_CH, A1), (B_CH, B), (A6_CH, A3), (TAIL_CH, TAIL))
    for prog, bar0 in secs:
        # A はハープを 2 拍ごとの広い和音に (分散和音の流しっぱなしにしない)。B だけ波打つ
        pat = [0, None, 2, 4, None, 3, 5, None] if bar0 != B else [0, 2, 3, 4, 5, 4, 3, 2]
        s.arp("harp", prog, bar0, "harp", pat, step=0.5, vel=0.5 if bar0 != B else 0.55, center=62, count=5, low=(38, 50), pan=0.3, wet=0.5, ring=3.0)
        s.bassline("contrabass", prog, bar0, "bass", ((0, "R", 1.0),), vel=0.45 if bar0 != B else 0.6, low=(33, 45))
    s.pad("strings", B_CH, B, "pad", vel=0.55, center=60)
    s.pad("choir", B_CH, B, "choir", vel=0.58, center=62)
    s.timp(B_CH, B, [(0, 0.45)], "timp")
    s.perc("cymbal", B, 1, [(0, 0.35)], "cymbal", pan=0.3, wet=0.6)
    s.pad("oohs", A6_CH, A3, "choir", vel=0.38, center=62)
    s.pad("strings", A6_CH, A3, "pad", vel=0.3, center=60)
    s.line("celesta", RISE, INTRO, "motif", pan=-0.2, vel=0.6)
    s.line("horn", A_MEL, A1, "melody", pan=-0.1, vel=0.74, octave=-1)
    s.line("strings_fast", B_MEL, B, "melody", pan=0.1, vel=0.8)
    s.line("horn", CALL, B + 3, "second", pan=-0.2, vel=0.62)
    s.line("horn", CALL, B + 7, "second", pan=-0.2, vel=0.68)
    s.line("celesta", a6, A3, "melody", pan=0.2, vel=0.6)
    s.line("flute", a6, A3, "second", pan=-0.2, vel=0.42)
    s.line("celesta", FALL, TAIL, "motif", pan=-0.2, vel=0.6)
    s.line("horn", FALL, TAIL, "second", pan=0.1, vel=0.5, octave=-1)
    s.gliss("harp", BARS * BAR - 2, "D6", "D", 12, beats=2, down=True, mode=(0, 2, 5, 7, 9))
    return s.render(LEVELS, mute, reverb=3.6, damp=0.5)
