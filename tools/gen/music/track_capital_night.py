# -*- coding: utf-8 -*-
"""鐘の都・夜 (capital_night)。昼の曲 (track_capital) の和音と旋律を借りた夜の曲 (night.py)。
都の鐘から生まれた笛の旋律を、灯の落ちた広場で。打楽器なし。
"""
import night
import track_capital as _d

_n = night.make("capital", ('flute', 'celesta'), scale=0.8,
                   melodies=[(_d.A_MEL, _d.A, 0), (_d.B_MEL, _d.B, 0), (_d.A_MEL, _d.A2, 0), (_d.TURN_MEL, _d.TURN, 0)], bars=_d.LOOP_BARS)
BPM, BAR, BARS = _n["BPM"], _n["BAR"], _n["BARS"]
CHORD_PLAN, MELODY_GROUPS, LEVELS = _n["CHORD_PLAN"], _n["MELODY_GROUPS"], _n["LEVELS"]
build = _n["build"]
