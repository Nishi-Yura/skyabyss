# -*- coding: utf-8 -*-
"""風待の里・夜 (town_storm_night)。昼の曲 (track_town_storm) の和音と旋律を借りた夜の曲 (night.py)。
尺八の歌に、風鈴のようなチェレスタ。打楽器なし。
"""
import night

_n = night.make("town_storm", ('shakuhachi', 'celesta'), scale=0.85)
BPM, BAR, BARS = _n["BPM"], _n["BAR"], _n["BARS"]
CHORD_PLAN, MELODY_GROUPS, LEVELS = _n["CHORD_PLAN"], _n["MELODY_GROUPS"], _n["LEVELS"]
build = _n["build"]
