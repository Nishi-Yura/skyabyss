# -*- coding: utf-8 -*-
# A 組 3 組目（ボス級）の作り込み（12/04）: 薄い被弾を全部 4 段に広げ、鯨骨の船長の背の棘に波を足す。
#   python -I tools/models/mob/anims/batch_a3.py
import os, sys, json
sys.path.insert(0, os.path.dirname(__file__))
from animkit import enrich_all_hurts, load, ANIM_DIR, ch

BOSSES = ['lava_wyrm', 'ice_lord', 'temple_keeper', 'tower_master', 'whalebone_captain', 'fort_warlord', 'forge_giant',
          'lord_ash', 'lord_salt', 'lord_storm', 'king_ash', 'king_bone', 'king_salt', 'king_shadow', 'king_storm']


def spine_wave(name, clip_short, n, amp, period_div):
    """背の棘 spine0..n-1 に、前から後ろへ流れる波を足す（今のクリップに骨を足すだけ）。"""
    path = os.path.join(ANIM_DIR, name + '.animation.json')
    d = json.load(open(path, encoding='utf-8'))
    a = d['animations']['animation.%s.%s' % (name, clip_short)]
    L = a['animation_length']
    for i in range(n):
        ph = i / n
        ks = []
        steps = 4
        for k in range(steps + 1):
            t = L * k / steps
            import math
            v = amp * math.sin(2 * math.pi * (k / steps * period_div - ph))
            ks.append((t, [round(v, 2), 0, 0]))
        a['bones']['spine%d' % i] = {'rotation': ch(ks)}
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(d, f, ensure_ascii=False, indent=1)


if __name__ == '__main__':
    for b in BOSSES:
        print(b, enrich_all_hurts(b))
    spine_wave('whalebone_captain', 'idle', 8, 6, 1)
    spine_wave('whalebone_captain', 'walk', 8, 9, 1)
    print('spines ok')
