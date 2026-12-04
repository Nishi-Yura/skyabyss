# -*- coding: utf-8 -*-
# B 組の薄い被弾（キー 3 つ）を 4 段に広げる（12/04）。対象は b_tier_hurt.txt。元は tools/sources/anim_orig/ に残る。
#   python -I tools/models/mob/anims/batch_b_hurt.py
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from animkit import enrich_all_hurts
names = [l.strip() for l in open(os.path.join(os.path.dirname(__file__), 'b_tier_hurt.txt'), encoding='utf-8') if l.strip()]
total = 0
# 広げると付け根が離れる種（監査で見つかったもの）は倍率を下げる
GAIN = {'shadow_embracer': 0.8}
for n in names:
    total += enrich_all_hurts(n, gain=GAIN.get(n, 1.4))
print('files', len(names), 'clips', total)
