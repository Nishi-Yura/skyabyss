# -*- coding: utf-8 -*-
# 殻の大蛸の気づき（12/05）。仕草 fidget は前からある（作り直さない）。腕は armN→armN_m→armN_tip、X の - で持ち上がる。
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from animkit import rclip, write

N = 'shell_octopus'


def notice():
    # 気づき: 5 本の腕を順に高く持ち上げて先を巻き込み（扇のように開く）、嘴を 1 度鳴らす。頭が殻から伸び上がる
    L = 1.5
    b = {
        'head': {'position': [(0, [0, 0, 0]), (0.3, [0, 1.6, -0.8], 'easeOutBack'), (1.1, [0, 1.4, -0.6]), (L, [0, 0, 0])],
                 'rotation': [(0, [0, 0, 0]), (0.3, [-12, 0, 0]), (1.1, [-10, 0, 0]), (L, [0, 0, 0])]},
        'beak_u': {'rotation': [(0, [0, 0, 0]), (0.6, [-20, 0, 0]), (0.7, [0, 0, 0], 'easeInQuad'), (L, [0, 0, 0])]},
        'beak_d': {'rotation': [(0, [0, 0, 0]), (0.6, [30, 0, 0]), (0.7, [0, 0, 0], 'easeInQuad'), (L, [0, 0, 0])]},
        'shell': {'rotation': [(0, [0, 0, 0]), (0.3, [6, 0, 0]), (1.1, [4, 0, 0]), (L, [0, 0, 0])]},
    }
    spread = [-24, -12, 0, 12, 24]
    for i in range(5):
        t = 0.1 + abs(i - 2) * 0.08
        y = spread[i]
        b['arm%d' % i] = {'rotation': [(0, [0, 0, 0]), (t + 0.25, [-40, y, 0], 'easeOutBack'), (1.1, [-36, y, 0]), (L, [0, 0, 0])]}
        b['arm%d_m' % i] = {'rotation': [(0, [0, 0, 0]), (t + 0.3, [-24, 0, 0]), (1.1, [-20, 0, 0]), (L, [0, 0, 0])]}
        b['arm%d_tip' % i] = {'rotation': [(0, [0, 0, 0]), (t + 0.35, [40, 0, 0]), (0.8, [20, 0, 0]), (1.1, [36, 0, 0]), (L, [0, 0, 0])]}
    return rclip(N, L, b)


if __name__ == '__main__':
    write(N, {'notice': notice()}, keep=True)
