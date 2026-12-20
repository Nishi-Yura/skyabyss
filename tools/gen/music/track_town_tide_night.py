# -*- coding: utf-8 -*-
"""汐守の港・夜 (town_tide_night)。昼の曲 (track_town_tide) の和音と旋律を借りた夜の曲 (night.py)。
舟歌を、もやった舟のそばのクラリネットで。打楽器なし。
"""
import night

_n = night.make("town_tide", ('clarinet', 'musicbox'), scale=0.66)
BPM, BAR, BARS = _n["BPM"], _n["BAR"], _n["BARS"]
CHORD_PLAN, MELODY_GROUPS, LEVELS = _n["CHORD_PLAN"], _n["MELODY_GROUPS"], _n["LEVELS"]
build = _n["build"]
