# -*- coding: utf-8 -*-
"""岩鯨の丘陵・夜 (field_whale_night)。昼の曲 (track_field_whale) の和音と旋律を借りた夜の曲 (night.py)。
行進を止め、野営の火のそばで旋律だけを思い出す。打楽器なし。
"""
import night

_n = night.make("field_whale", ('celesta', 'clarinet'), scale=0.72)
BPM, BAR, BARS = _n["BPM"], _n["BAR"], _n["BARS"]
CHORD_PLAN, MELODY_GROUPS, LEVELS = _n["CHORD_PLAN"], _n["MELODY_GROUPS"], _n["LEVELS"]
build = _n["build"]
