# -*- coding: utf-8 -*-
"""潮殻の浜・夜 (field_tide_night)。昼の曲 (track_field_tide) の和音と旋律を借りた夜の曲 (night.py)。
寄せては返す波の旋律を、オルゴールとクラリネットで。打楽器なし。
"""
import night

_n = night.make("field_tide", ('musicbox', 'clarinet'), scale=0.72)
BPM, BAR, BARS = _n["BPM"], _n["BAR"], _n["BARS"]
CHORD_PLAN, MELODY_GROUPS, LEVELS = _n["CHORD_PLAN"], _n["MELODY_GROUPS"], _n["LEVELS"]
build = _n["build"]
