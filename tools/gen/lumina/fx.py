# -*- coding: utf-8 -*-
"""録音の素材集にない音 (電気・光・月・影・時・鐘・癒やし・鼓動) を作る。

lumina-sfx には電気や魔法の録音がない。前は蜂の巣・納屋のきしみ・山羊の鈴で代えていて合わなかった (12/23)。ここでは
  - 電気: 爆竹と落雷の実録 (lumina-sfx の素の書き出し) を数ミリ秒の粒に切り、放電の間合い (100 Hz の脈と、ばらけた火花) で並べ直す
  - 光・月・影・時・鐘・癒やし: 生の楽器の音源 (tools/gen/music の GeneralUser GS) の短い書き。拍や音階は出来事の名から決まる
se_map の層の id を "fx:<名>" と書くと、build.py がここで作って重ねる (gain・offsetSec・durationSec・macros.pitchShift が効く)。
"""
import math
import os
import sys
import zlib

import numpy as np
from scipy import signal

SR = 44100
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
SRC = os.path.join(ROOT, "build", "lumina_se", "src")
GRAINS = ["forked-lightning-with-a-late-hill-return", "close-lightning-thunder"]  # 粒の元 (爆竹・落雷の録音)
_C = {}


def _arr():
    if "arr" not in _C:
        sys.path.insert(0, os.path.join(ROOT, "tools", "gen", "music"))
        import gm  # noqa
        import arrange  # noqa
        import sf2  # noqa
        gm.use_soundfont()
        _C["arr"], _C["sf2"] = arrange, sf2
    return _C["arr"]


def tone(role, m, dur, vel=0.6):
    a = _arr()
    if isinstance(role, tuple):
        y = _C["sf2"].bank().note(role[0], role[1], int(m), dur, int(30 + vel * 95), pitch_bend_cents=0)
    else:
        y = a.play(role, m, dur, vel)
    y = np.asarray(y, dtype=float)
    return y.mean(axis=1) if y.ndim == 2 else y


HEART, CHIMES, REVCYM, VIBES, KALIMBA, BREATH = (4, 126), (5, 124), (0, 119), (0, 11), (0, 108), (0, 121)


class Mix:
    def __init__(self, T):
        self.T = T
        self.y = np.zeros(int((T + 6) * SR))

    def add(self, x, t, g=1.0):
        a = max(0, int(t * SR))
        x = x[: max(0, len(self.y) - a)]
        self.y[a:a + len(x)] += x * g
        return self

    def note(self, role, m, t, dur, vel=0.6, g=1.0, rev=False, fade=None):
        x = tone(role, m, dur, vel)
        k = int(dur * SR)
        if rev:  # 逆さ: t + dur で山になる
            x = x[:k][::-1].copy()
            x[: int(0.02 * SR)] *= np.linspace(0, 1, int(0.02 * SR))
            x[-64:] *= np.linspace(1, 0, 64)
        elif fade:
            x[:min(len(x), int(fade * SR))] *= np.linspace(0, 1, min(len(x), int(fade * SR)))
        return self.add(x, t, g)

    def env(self, pts):
        t = np.arange(len(self.y)) / SR
        self.y *= np.interp(t, [p[0] for p in pts], [p[1] for p in pts])
        return self

    def done(self, room=0.18, tail=None):
        y = self.y
        if room:
            y = y + _room(y) * room
        end = int((self.T + (0.35 if tail is None else tail)) * SR)
        y = y[:end].copy()
        f = min(len(y), int(0.3 * SR))
        y[-f:] *= np.linspace(1, 0, f) ** 2
        return y


def _room(y):
    if "ir" not in _C:
        r = np.random.default_rng(7)
        n = int(1.1 * SR)
        ir = r.standard_normal(n) * np.exp(-np.arange(n) / SR * 5.2)
        b, a = signal.butter(2, [220 / (SR / 2), 5200 / (SR / 2)], "band")
        ir = signal.lfilter(b, a, ir)
        ir[: int(0.012 * SR)] = 0
        _C["ir"] = ir / np.sqrt(np.sum(ir ** 2))
    return signal.fftconvolve(y, _C["ir"])[: len(y)]


# ---------------------------------------------------------------- 電気 (実録の粒)
def _grain_src():
    if "gr" not in _C:
        import soundfile as sf
        out = []
        for n in GRAINS:
            y, _ = sf.read(os.path.join(SRC, n + ".wav"), always_2d=True)
            y = y.mean(axis=1)
            b, a = signal.butter(3, 900 / (SR / 2), "high")
            y = signal.lfilter(b, a, y)
            e = np.abs(y)
            w = int(0.004 * SR)
            p = np.sqrt(np.convolve(y ** 2, np.ones(w) / w, "same"))
            idx, _ = signal.find_peaks(p, height=p.max() * 0.12, distance=int(0.006 * SR))
            for i in idx[:240]:
                g = y[max(0, i - 40): i + int(0.012 * SR)].copy()
                if len(g) < 200:
                    continue
                g *= np.exp(-np.arange(len(g)) / (0.0032 * SR))
                out.append(g / (np.abs(g).max() + 1e-9))
            del e
        _C["gr"] = out
    return _C["gr"]


def _spark(r, bright=0.0):
    """火花の 1 粒: 録音の粒を少し詰めて (高く) 使う"""
    g = _grain_src()[r.integers(len(_grain_src()))]
    k = 1.0 + r.random() * 1.2 + bright
    return np.interp(np.arange(0, len(g) - 1, k), np.arange(len(g)), g)


def _arc_run(r, dur, rate=100.0):
    """放電の「ジジッ」: 1/100 秒の脈に粒を並べる。脈はわずかに揺れ、ところどころ抜ける"""
    y = np.zeros(int((dur + 0.03) * SR))
    t = 0.0
    while t < dur:
        if r.random() > 0.12:
            for _ in range(1 + int(r.random() < 0.45)):
                s = _spark(r) * (0.35 + 0.65 * r.random())
                a = int((t + r.random() * 0.0035) * SR)
                s = s[: max(0, len(y) - a)]
                y[a:a + len(s)] += s
        t += (1.0 / rate) * (0.93 + 0.14 * r.random())
    return y * np.interp(np.arange(len(y)) / SR, [0, 0.008, dur * 0.7, dur + 0.03], [0.4, 1, 0.8, 0])


def _crack(r, m, t, g=1.0):
    """放電のはじめの「パッ」: 粒を密に重ね、落雷の頭を短く足す"""
    for _ in range(16):
        m.add(_spark(r, -0.5) * (0.5 + 0.5 * r.random()), t + r.random() ** 2 * 0.02, g * 0.6)
    import soundfile as sf
    if "clap" not in _C:
        y, _ = sf.read(os.path.join(SRC, GRAINS[1] + ".wav"), always_2d=True)
        y = y.mean(axis=1)
        i = int(np.abs(y).argmax())
        c = y[max(0, i - int(0.01 * SR)): i + int(0.35 * SR)].copy()
        c *= np.exp(-np.arange(len(c)) / (0.07 * SR))
        _C["clap"] = c / np.abs(c).max()
    c = _C["clap"]
    m.add(np.interp(np.arange(0, len(c) - 1, 1.5), np.arange(len(c)), c), t, g * 1.1)


def arc_loop(m, T, r, root):
    t = 0.05
    while t < T + 0.5:
        d = 0.05 + r.random() ** 2 * 0.32
        m.add(_arc_run(r, d), t, 0.35 + 0.65 * r.random())
        t += d + 0.03 + r.random() ** 2 * 0.5
        for _ in range(int(r.integers(0, 3))):
            m.add(_spark(r), t - r.random() * 0.2, 0.5 * r.random())
    return m.done(0.06, 1.0)


def arc_charge(m, T, r, root):
    t = 0.0
    while t < T:
        k = t / T
        m.add(_arc_run(r, 0.03 + 0.09 * k, 80 + 60 * k), t, 0.2 + 0.8 * k * k)
        t += (0.22 * (1 - k) + 0.035) * (0.6 + 0.8 * r.random())
    m.note("tremolo", root - 24, 0, T, 0.55, 0.5)
    m.env([(0, 0.3), (T, 1), (T + 0.05, 0.5), (T + 0.4, 0)])
    return m.done(0.08, 0.2)


def arc_burst(m, T, r, root):
    _crack(r, m, 0.0)
    m.add(_arc_run(r, 0.10 + 0.08 * r.random()), 0.03, 0.8)
    t = 0.2
    while t < min(T, 0.8):
        m.add(_arc_run(r, 0.02 + 0.04 * r.random()), t, 0.45 * math.exp(-t * 2.5))
        t += 0.05 + r.random() * 0.16
    return m.done(0.15, 0.3)


def arc_fade(m, T, r, root):
    t = 0.0
    while t < T:
        k = t / T
        m.add(_arc_run(r, 0.02 + 0.10 * (1 - k)), t, (1 - k) ** 1.5 + 0.05)
        t += 0.05 + (0.05 + 0.4 * k) * r.random()
    return m.done(0.1)


def arc_voice(m, T, r, root):
    m.add(_arc_run(r, min(0.28, T * 0.3)), 0, 0.9).add(_arc_run(r, min(0.16, T * 0.2)), min(0.4, T * 0.42), 0.7)
    m.note("contrabass", root - 26, 0, T * 0.8, 0.5, 0.5, fade=0.05)
    return m.done(0.1)


# ---------------------------------------------------------------- 光 (チェレスタ・ハープ・声)
def light_loop(m, T, r, root):
    for d, g in ((0, 1.0), (7, 0.7)):
        m.note("oohs", root + d, 0, T + 0.9, 0.35, g)
    t = 0.4
    while t < T:
        m.note(VIBES, root + 12 + int(r.choice([0, 2, 7, 9])), t, 1.6, 0.25, 0.7)
        t += 1.1 + r.random() * 1.3
    return m.done(0.3, 1.0)


def light_charge(m, T, r, root):
    n = max(4, int(T * 6))
    seq = [0, 7, 12, 14, 19, 21, 24, 26, 31]
    for i in range(n):  # だんだん詰まって上がる
        k = i / n
        m.note("harp", root + seq[min(len(seq) - 1, int(k * len(seq)))], T * (1 - (1 - k) ** 1.6), 0.7, 0.3 + 0.4 * k, 0.5 + 0.5 * k)
    m.note("celesta", root + 24, 0, T, 0.6, 0.8, rev=True)
    return m.done(0.2, 0.25)


def light_burst(m, T, r, root):
    for i, d in enumerate((0, 7, 14, 21)):
        m.note("celesta", root + 12 + d, 0.012 * i, 1.1, 0.7, 1.0)
        m.note("harp", root + d, 0.008 * i, 1.2, 0.7, 0.8)
    m.note("glock", root + 24, 0.0, 0.8, 0.5, 0.5)
    return m.done(0.25)


def light_fade(m, T, r, root):
    for i, d in enumerate((21, 19, 14, 12, 7)):
        m.note("celesta", root + d, T * 0.8 * (i / 5) ** 1.25, 1.2, 0.5 - 0.07 * i, 1 - 0.13 * i)
    m.note("oohs", root + 12, 0, T * 0.7, 0.3, 0.6)
    return m.done(0.3)


def light_voice(m, T, r, root):
    a = [int(x) for x in r.choice([0, 2, 7, 9, 12, 14], 3, replace=False)]
    for i, d in enumerate(a):
        m.note(KALIMBA if i % 2 else "celesta", root + 12 + d, i * min(0.22, T * 0.22), 0.9, 0.5 - 0.08 * i)
    m.note("oohs", root + 12, 0, max(0.4, T * 0.8), 0.3, 0.45, fade=0.12)
    return m.done(0.25)


# ---------------------------------------------------------------- 月 (ビブラフォン・オルゴール。#4 の響き)
def moon_loop(m, T, r, root):
    for d, g in ((0, 1.0), (6, 0.45), (11, 0.4)):
        m.note("oohs", root + d, 0, T + 0.9, 0.3, g)
    t = 0.3
    while t < T:
        m.note(VIBES, root + int(r.choice([0, 6, 7, 11, 18])), t, 2.2, 0.3, 0.8)
        t += 1.5 + r.random() * 1.4
    return m.done(0.4, 1.0)


def moon_charge(m, T, r, root):
    t, i = 0.0, 0
    while t < T:  # ビブラフォンの細かい打ち寄せ
        k = t / T
        m.note(VIBES, root + (0, 6, 11)[i % 3], t, 0.6, 0.2 + 0.5 * k, 0.3 + 0.7 * k)
        t += 0.11 - 0.045 * k
        i += 1
    m.note(VIBES, root + 18, 0, T, 0.7, 0.9, rev=True)
    return m.done(0.3, 0.25)


def moon_burst(m, T, r, root):
    for i, d in enumerate((0, 6, 11, 18)):
        m.note(VIBES, root + d, 0.006 * i, 1.5, 0.8, 1.0)
    m.note("musicbox", root + 30, 0.02, 1.0, 0.6, 0.6)
    m.note("tubular", root - 12, 0.0, 1.4, 0.5, 0.6)
    return m.done(0.3)


def moon_fade(m, T, r, root):
    for i, d in enumerate((18, 11, 6, 0)):
        m.note("musicbox", root + 12 + d, T * 0.75 * (i / 4) ** 1.2, 1.3, 0.5 - 0.07 * i)
    m.note(VIBES, root, 0, T, 0.35, 0.5)
    return m.done(0.4)


def moon_voice(m, T, r, root):
    d = min(0.45, T * 0.4)
    m.note(VIBES, root + 6, 0, d, 0.6, 0.8, rev=True)
    m.note(VIBES, root + int(r.choice([0, 7, 11])), d, 1.2, 0.5)
    return m.done(0.35)


# ---------------------------------------------------------------- 影 (低い弦の半音・息・声の逆さ)
def shadow_loop(m, T, r, root):
    m.note("contrabass", root - 26, 0, T + 0.9, 0.4, 1.0).note("cello", root - 25, 0, T + 0.9, 0.3, 0.55)
    t = 0.6
    while t < T:
        m.note("oohs", root - 12 + int(r.choice([0, 1])), t, 1.1, 0.35, 0.35, rev=True)
        t += 1.9 + r.random() * 1.8
    return m.done(0.3, 1.0)


def shadow_charge(m, T, r, root):
    for d in (-24, -23, -17):
        m.note("tremolo", root + d, 0, T, 0.65, 0.7)
    m.note("oohs", root - 11, 0, T, 0.55, 0.9, rev=True)
    m.env([(0, 0.12), (T * 0.6, 0.45), (T, 1.0), (T + 0.12, 0.1), (T + 0.4, 0)])
    return m.done(0.2, 0.15)


def shadow_burst(m, T, r, root):
    m.note("timpani", root - 26, 0, 0.8, 0.85, 1.2)
    for d in (-24, -23, -13):
        m.note("pizz", root + d, 0.004, 0.5, 0.8, 0.8)
    m.note("oohs", root - 11, 0.05, min(0.6, T), 0.5, 0.5)
    return m.done(0.3)


def shadow_fade(m, T, r, root):
    for i, d in enumerate((-10, -11, -13)):
        m.note("oohs", root + d, i * T * 0.24, T * 0.34, 0.45 - 0.08 * i, 0.9 - 0.2 * i, fade=0.08)
    m.note("contrabass", root - 26, 0, T * 0.8, 0.35, 0.7, fade=0.1)
    m.env([(0, 1), (T, 0.15), (T + 0.4, 0)])
    return m.done(0.35)


def shadow_voice(m, T, r, root):
    a = int(r.choice([0, 1, 3]))
    m.note("oohs", root - 14 + a, 0, T * 0.55, 0.55, 1.0, rev=True)
    m.note("oohs", root - 13 + a, T * 0.4, T * 0.45, 0.4, 0.8, fade=0.05)
    m.note("cello", root - 26, 0, T * 0.9, 0.35, 0.5, fade=0.15)
    return m.done(0.35)


# ---------------------------------------------------------------- 時 (木の時計の拍・逆さのハープ)
def _tick(m, t, k, g=1.0):
    m.note(("kit"), 76 if k % 2 == 0 else 77, t, 0.12, 0.55, g)
    m.note("pizz", 74 if k % 2 == 0 else 69, t, 0.1, 0.3, g * 0.4)


def time_loop(m, T, r, root):
    n = max(2, int(round(T / 0.5)))  # 長さをちょうど割る拍 (つなぎ目でずれない)
    for i in range(n + 3):
        _tick(m, i * T / n, i)
    m.note(VIBES, root - 12, 0, T + 0.9, 0.25, 0.7)
    return m.done(0.2, 1.0)


def time_charge(m, T, r, root):
    t, i = 0.0, 0
    while t < T:
        k = t / T
        _tick(m, t, i, 0.5 + 0.5 * k)
        t += 0.34 * (1 - k) + 0.05
        i += 1
    m.note("harp", root, 0, T, 0.7, 0.9, rev=True).note("harp", root + 7, 0, T, 0.6, 0.7, rev=True)
    return m.done(0.2, 0.2)


def time_burst(m, T, r, root):
    d = 0.16
    m.note("harp", root, 0, d, 0.8, 0.9, rev=True)
    _tick(m, d, 0, 1.4)
    for x in (0, 1, 7):
        m.note("tubular", root + x, d, 1.2, 0.5, 0.6)
    return m.done(0.3)


def time_fade(m, T, r, root):
    t, i = 0.0, 0
    while t < T:
        k = t / T
        _tick(m, t, i, 1 - 0.7 * k)
        t += 0.12 + 0.5 * k
        i += 1
    for j, x in enumerate((12, 7, 1)):
        m.note("harp", root + x, j * T * 0.22, 1.0, 0.4, 0.6)
    return m.done(0.3)


def time_voice(m, T, r, root):
    _tick(m, 0, 0)
    _tick(m, min(0.25, T * 0.3), 1)
    m.note("harp", root + int(r.choice([0, 1, 7])), 0, min(0.8, T * 0.7), 0.6, 0.8, rev=True)
    return m.done(0.25)


# ---------------------------------------------------------------- 鐘 (教会の鐘・管の鐘)
def bell_loop(m, T, r, root):
    n = max(1, int(round(T / 2.7)))
    for i in range(n + 1):
        m.note("church", root - 12, i * T / n, 2.5, 0.35, 1.0)
        m.note("church", root - 11, i * T / n + 0.04, 2.0, 0.2, 0.35)
    return m.done(0.4, 1.0)


def bell_charge(m, T, r, root):
    m.note("church", root - 12, 0, T, 0.7, 1.0, rev=True).note("tubular", root, 0, T, 0.5, 0.5, rev=True)
    return m.done(0.3, 0.2)


def bell_burst(m, T, r, root):
    m.note("church", root - 12, 0, 1.8, 0.85, 1.0).note("tubular", root - 5, 0, 1.4, 0.6, 0.5)
    return m.done(0.4)


def bell_fade(m, T, r, root):
    for i in range(3):
        m.note("church", root - 12, i * T * 0.3, 1.6, 0.55 - 0.15 * i, 1 - 0.28 * i)
    return m.done(0.5)


def bell_voice(m, T, r, root):  # ひびの入った鐘: 半音ずれた二つの打ち
    m.note("church", root - 12, 0, T, 0.6, 1.0).note("church", root - 11, 0.05, T * 0.8, 0.4, 0.55)
    m.note("oohs", root - 12, 0.1, T * 0.7, 0.35, 0.4, fade=0.15)
    return m.done(0.4)


# ---------------------------------------------------------------- 合図の部品
def heal(m, T, r, root):
    s = [[0, 4, 7, 12, 16], [0, 2, 7, 9, 14], [0, 5, 9, 12, 17]][int(r.integers(3))]
    st = min(0.07, T * 0.08)
    for i, d in enumerate(s):
        m.note("harp", root + d, st * i, 1.3, 0.5)
    m.note("oohs", root + s[2], st * 2, max(0.6, T * 0.8), 0.35, 0.6, fade=0.15)
    m.note("oohs", root + s[1], st * 2, max(0.6, T * 0.8), 0.3, 0.45, fade=0.15)
    return m.done(0.25)


def rune(m, T, r, root):
    s = [[0, 7, 5], [0, 3, 10], [7, 0, 2], [0, 10, 7]][int(r.integers(4))]
    for i, d in enumerate(s):
        m.note("dulcimer" if i < 2 else "koto", root + d, 0.11 * i, 0.9, 0.55)
    return m.done(0.2)


def blink(m, T, r, root):
    d = min(0.22, T * 0.4)
    m.note("harp", root + 12, 0, d, 0.6, 0.9, rev=True).note("harp", root + 17, 0, d, 0.5, 0.6, rev=True)
    m.note("pizz", root, d + 0.02, 0.3, 0.6, 0.6)
    return m.done(0.2)


def heart(m, T, r, root):
    t = 0.0
    while t < max(0.5, T - 0.35):
        for dt, g in ((0, 1.0), (0.29, 0.72)):
            m.note(HEART, 57, t + dt, 0.25, 0.8, 1.6 * g)
            m.note("taiko", 38, t + dt, 0.35, 0.45, 0.5 * g)
        t += 1.02
    return m.done(0.12, 0.3)


def swell(m, T, r, root):
    """大きなものの予兆: 低い弦の寄せ"""
    for d in (-24, -17, -12):
        m.note("strings", root + d, 0, T, 0.5, 0.7)
    m.note("timpani", root - 24, T * 0.86, 0.5, 0.5, 0.6)
    m.env([(0, 0.08), (T * 0.9, 1), (T + 0.4, 0)])
    return m.done(0.25)


KINDS = {k: v for k, v in list(globals().items()) if callable(v) and k in (
    "heal rune blink heart swell " + " ".join(e + "_" + a for e in ("arc", "light", "moon", "shadow", "time", "bell")
                                              for a in ("loop", "charge", "burst", "fade", "voice"))).split()}
ROOTS = [62, 64, 67, 69, 71]  # 出来事の名から決まる基の音


def render(kind, T, name, v=0, ps=0.0):
    """kind: KINDS の名。T: 長さの目安。name: 出来事 (同じ持ち主なら同じ基の音になるよう、呼ぶ側が決める)。ps: 半音"""
    h = zlib.crc32(name.encode())
    r = np.random.default_rng(h + v * 101 + zlib.crc32(kind.encode()))
    root = ROOTS[h % len(ROOTS)] + (int(round(ps)) if not kind.startswith("arc") else 0)
    while root < 52:
        root += 12
    y = KINDS[kind](Mix(T), T, r, root)
    e = np.sqrt(np.mean(y[np.abs(y) > np.abs(y).max() * 0.02] ** 2)) + 1e-9
    return y / e


if __name__ == "__main__":  # 確かめ: 全部の種類を短く作って、長さ・山・重心を出す
    for k in sorted(KINDS):
        y = render(k, 1.4, "check")
        sp = np.abs(np.fft.rfft(y))
        f = np.fft.rfftfreq(len(y), 1 / SR)
        fr = np.sqrt((y[: len(y) // 2205 * 2205].reshape(-1, 2205) ** 2).mean(1))
        print("%-14s %.2fs crest %.1f centroid %5.0f" % (k, len(y) / SR, np.abs(y).max(), (sp * f).sum() / sp.sum()),
              "".join(" .:-=+*#%@"[int(9 * x / fr.max())] for x in fr))
