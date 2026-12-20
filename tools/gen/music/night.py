# -*- coding: utf-8 -*-
"""夜の曲 (<id>_night) を昼の曲から作る。地上の土地・都・町で、夜 (MusicDirector) に替わって流す。
昼の曲の和音 (CHORD_PLAN) と旋律 (build の中の melody の組の line) をそのまま借り、遅く・小さく・柔らかい楽器で鳴らす:
ハープの分散和音、うすい弦の敷き、低い根音、旋律は夜の声 (チェレスタ・オルゴール・フルートなど。土地ごとに選ぶ)。
旋律を借りるので、夜でも「同じ土地の曲」と分かる。打楽器は使わない。
"""
import importlib

import arrange
from arrange import Song


class _Rec(Song):
    """昼の曲の build を、音を作らずに流して line の呼び出しだけを集める"""
    calls = []

    def line(self, role, text, bar0, group, pan=0.0, wet=0.35, vel=0.75, octave=0, legato=0.95, accent=0.06):
        _Rec.calls.append(dict(role=role, text=text, bar0=bar0, group=group, octave=octave))

    def _noop(self, *a, **k):
        return None

    arp = pad = bassline = perc = timp = hit = _noop

    def render(self, *a, **k):
        return None


def borrow(day_id):
    mod = importlib.import_module("track_" + day_id)
    _Rec.calls = []
    keep = mod.Song
    mod.Song = _Rec
    try:
        mod.build()
    finally:
        mod.Song = keep
    # 旋律の組 ("melody") を先に、ほかの旋律の組 (MELODY_GROUPS) は空いている小節だけ。同じ小節に重ねては鳴らさない
    groups = ["melody"] + [g for g in getattr(mod, "MELODY_GROUPS", ()) if g != "melody"]
    mels, covered = [], set()
    for g in groups:
        for c in sorted((c for c in _Rec.calls if c["group"] == g), key=lambda c: c["bar0"]):
            span = set(range(int(c["bar0"]), int(c["bar0"]) + c["text"].count("|") + 1))
            if not span & covered:
                covered |= span
                mels.append(c)
    mels.sort(key=lambda c: c["bar0"])
    return mod, mels


def make(day_id, voices, scale=0.8, seed=0, melodies=None, bars=None, night_octave=0):
    """夜の曲の部品 (BPM, BAR, BARS, CHORD_PLAN, MELODY_GROUPS, LEVELS, build) を返す"""
    if melodies is None:
        mod, mels = borrow(day_id)
    else:
        mod = importlib.import_module("track_" + day_id)
        mels = [dict(text=t, bar0=b, octave=o) for t, b, o in melodies]
    bpm = round(mod.BPM * scale, 1)
    bar = mod.BAR
    nbars = bars or mod.BARS
    plan = list(mod.CHORD_PLAN)
    if bar == 3:
        step, pat = 0.5, [0, 2, 4, 2, 3, 2]
    elif bar == 6:
        step, pat = 1, [0, 2, 3, 4, 3, 2]
    else:
        step, pat = 0.5, [0, 2, 3, 4, 3, 2, 1, 2]
    levels = {"melody": -9, "harp": -12, "pad": -18, "bass": -17, "chimes": -26}

    def build(mute=()):
        s = Song(bpm, bar, nbars, seed=seed or 300 + len(day_id))
        s.phrase_bars = 2 if bar == 3 else 4
        s.phrase_depth = 0.1
        s.dyn = [(0, -4), (nbars * 0.5, -2), (nbars, -4)]
        for text, bar0 in plan:
            s.arp("harp", text, bar0, "harp", pat, step=step, vel=0.4, center=62, count=5, low=(38, 50), pan=0.25, wet=0.55,
                  ring=2.2)
            s.pad("strings", text, bar0, "pad", vel=0.24, center=57, count=3, overlap=1.1)
            s.bassline("contrabass", text, bar0, "bass", ((0, "R", 1.0),), vel=0.3, low=(33, 45), wet=0.3)
        for i, m in enumerate(mels):
            role = voices[i % len(voices)]
            octave = max(m["octave"], 0) + night_octave
            s.line(role, m["text"], m["bar0"], "melody", pan=-0.1 if i % 2 else 0.15, vel=0.55, octave=octave, legato=0.98,
                   wet=0.5)
        for k in range(0, nbars, 8):
            s.perc("chimes", k, 1, [(0, 0.14)], "chimes", pan=0.5, wet=0.9)
        return s.render(levels, mute, reverb=4.2, damp=0.5, target_rms_db=-22.0)

    return dict(BPM=bpm, BAR=bar, BARS=nbars, CHORD_PLAN=plan, MELODY_GROUPS=("melody",), LEVELS=levels, build=build)
