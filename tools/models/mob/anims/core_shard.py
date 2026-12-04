# -*- coding: utf-8 -*-
# 月の欠片の盾のアニメ（12/05、形 D: 玄武岩の縁取りの三日月の盾・クレーター・重なる板の欠け）。python -I tools/models/mob/anims/core_shard.py
# CoreShard は GuardMob ではなく、月の核のまわりを回る盾（Java は idle だけを流す）。hurt・death・notice・fidget の口はないので idle だけを書く。
# 骨: shard（1 本）。前 -Z が核の側（鏡）。
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from animkit import clip, cyc, write


def idle():
    # 宙で重く漂う盾: 三日月の角がゆっくり上下に傾き、ときどき身構えるように鏡の面を核へ向け直す（小さく揺れて止まる）
    L = 4.0
    return clip(L, {
        'shard': {'rotation': [(0, [0, 0, -4]), (1.4, [3, 6, 4], 'easeInOutSine'), (2.0, [3, 6, 4]), (2.2, [-2, -3, 2]), (2.4, [1, 2, 3]),
                               (3.2, [0, 0, -2], 'easeInOutSine'), (L, [0, 0, -4])],
                  'position': cyc(L, [[0, 0, 0], [0, 0.8, 0]])},
    }, loop=True)


if __name__ == '__main__':
    write('core_shard', {'idle': idle()}, keep=True)
