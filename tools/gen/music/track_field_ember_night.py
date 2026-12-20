# -*- coding: utf-8 -*-
"""余燼の荒野・夜 (field_ember_night)。昼の曲 (track_field_ember) の和音と旋律を借りた夜の曲 (night.py)。
熾火の残る荒れ地。オーボエの低い歌とチェレスタの火の粉。打楽器なし。
"""
import night

_n = night.make("field_ember", ('oboe', 'celesta'), scale=0.8)
BPM, BAR, BARS = _n["BPM"], _n["BAR"], _n["BARS"]
CHORD_PLAN, MELODY_GROUPS, LEVELS = _n["CHORD_PLAN"], _n["MELODY_GROUPS"], _n["LEVELS"]
build = _n["build"]
