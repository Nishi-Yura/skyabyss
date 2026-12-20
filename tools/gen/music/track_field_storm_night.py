# -*- coding: utf-8 -*-
"""雷翼の高地・夜 (field_storm_night)。昼の曲 (track_field_storm) の和音と旋律を借りた夜の曲 (night.py)。
嵐の去った高地。尺八とフルートが遠くで呼び合う。打楽器なし。
"""
import night

_n = night.make("field_storm", ('shakuhachi', 'flute'), scale=0.66)
BPM, BAR, BARS = _n["BPM"], _n["BAR"], _n["BARS"]
CHORD_PLAN, MELODY_GROUPS, LEVELS = _n["CHORD_PLAN"], _n["MELODY_GROUPS"], _n["LEVELS"]
build = _n["build"]
