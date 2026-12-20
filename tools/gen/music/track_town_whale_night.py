# -*- coding: utf-8 -*-
"""鯨見の町・夜 (town_whale_night)。昼の曲 (track_town_whale) の和音と旋律を借りた夜の曲 (night.py)。
ジグの旋律を、家の灯りのオルゴールでゆっくり。打楽器なし。
"""
import night

_n = night.make("town_whale", ('musicbox', 'flute'), scale=0.6)
BPM, BAR, BARS = _n["BPM"], _n["BAR"], _n["BARS"]
CHORD_PLAN, MELODY_GROUPS, LEVELS = _n["CHORD_PLAN"], _n["MELODY_GROUPS"], _n["LEVELS"]
build = _n["build"]
