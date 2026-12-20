# -*- coding: utf-8 -*-
"""都のまわりの野・夜 (meadow_night)。昼の曲 (track_meadow) の和音と旋律を借りた夜の曲 (night.py)。
ホルンの旅立ちの旋律を、チェレスタとフルートが交代で小さく歌う。打楽器なし。
"""
import night

_n = night.make("meadow", ('celesta', 'flute'), scale=0.78)
BPM, BAR, BARS = _n["BPM"], _n["BAR"], _n["BARS"]
CHORD_PLAN, MELODY_GROUPS, LEVELS = _n["CHORD_PLAN"], _n["MELODY_GROUPS"], _n["LEVELS"]
build = _n["build"]
