# -*- coding: utf-8 -*-
"""灰炉の村・夜 (town_ember_night)。昼の曲 (track_town_ember) の和音と旋律を借りた夜の曲 (night.py)。
炉の火の番をするチェロ。打楽器なし。
"""
import night

_n = night.make("town_ember", ('cello', 'celesta'), scale=0.88)
BPM, BAR, BARS = _n["BPM"], _n["BAR"], _n["BARS"]
CHORD_PLAN, MELODY_GROUPS, LEVELS = _n["CHORD_PLAN"], _n["MELODY_GROUPS"], _n["LEVELS"]
build = _n["build"]
