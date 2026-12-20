# -*- coding: utf-8 -*-
"""はじまりの島・夜 (island_night)。昼の曲 (track_island) の和音と旋律を借りた夜の曲 (night.py)。
朝の笛の旋律をオルゴールで。波の島の眠り。打楽器なし。
"""
import night

_n = night.make("island", ('musicbox', 'flute'), scale=0.72)
BPM, BAR, BARS = _n["BPM"], _n["BAR"], _n["BARS"]
CHORD_PLAN, MELODY_GROUPS, LEVELS = _n["CHORD_PLAN"], _n["MELODY_GROUPS"], _n["LEVELS"]
build = _n["build"]
