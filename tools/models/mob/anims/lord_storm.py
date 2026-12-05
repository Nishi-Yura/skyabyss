# -*- coding: utf-8 -*-
# 嵐の主（6 本脚 leg/shin、胸の心臓 heart、顎、芽 buds）の気づき・仕草（12/05）。顎は X - で開く。脚の開きは偶数 Z +・奇数 Z -（phase のキー）。
# 注: 主は BossLook の見た目の枠（stem）で流れる → クリップだけ。
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from animkit import rclip, write

N = 'lord_storm'


def notice():
    # 気づき: 6 本の脚を一斉に突っ張って体を持ち上げ、心臓が 2 度強く光って（膨らむ）、顎を開く
    L = 1.4
    b = {
        'body': {'position': [(0, [0, 0, 0]), (0.25, [0, 2.0, 0], 'easeOutBack'), (1.0, [0, 1.8, 0]), (L, [0, 0, 0])], 'rotation': [(0, [0, 0, 0]), (0.25, [-8, 0, 0]), (1.0, [-6, 0, 0]), (L, [0, 0, 0])]},
        'heart': {'scale': [(0, [1, 1, 1]), (0.3, [1.3, 1.3, 1.3], 'easeOutQuad'), (0.45, [1, 1, 1]), (0.6, [1.3, 1.3, 1.3], 'easeOutQuad'), (0.75, [1, 1, 1]), (L, [1, 1, 1])]},
        'jaw': {'rotation': [(0, [0, 0, 0]), (0.35, [-36, 0, 0], 'easeOutQuad'), (1.0, [-30, 0, 0]), (L, [0, 0, 0])]},
        'buds': {'rotation': [(0, [0, 0, 0]), (0.3, [16, 0, 0]), (1.0, [12, 0, 0]), (L, [0, 0, 0])]},
    }
    for i in range(6):
        s = 1 if i % 2 == 0 else -1
        b['leg%d' % i] = {'rotation': [(0, [0, 0, 0]), (0.25, [0, 0, -12 * s], 'easeOutBack'), (1.0, [0, 0, -10 * s]), (L, [0, 0, 0])]}
        b['shin%d' % i] = {'rotation': [(0, [0, 0, 0]), (0.25, [0, 0, 14 * s]), (1.0, [0, 0, 12 * s]), (L, [0, 0, 0])]}
    return rclip(N, L, b)


def fidget():
    # 仕草: 脚を前から順に 1 本ずつ持ち上げて置き直し（波）、芽をそよがせる
    L = 3.0
    b = {'buds': {'rotation': [(0, [0, 0, 0]), (0.8, [10, 0, 6]), (1.6, [6, 0, -6]), (2.4, [0, 0, 0]), (L, [0, 0, 0])]},
         'body': {'rotation': [(0, [0, 0, 0]), (0.6, [0, 0, 3]), (1.4, [0, 0, -3]), (2.2, [0, 0, 0]), (L, [0, 0, 0])]}}
    for i in range(6):
        s = 1 if i % 2 == 0 else -1
        t = 0.2 + i * 0.3
        b['leg%d' % i] = {'rotation': [(0, [0, 0, 0]), (t, [0, 0, 0]), (t + 0.15, [-16, 0, 18 * s]), (t + 0.35, [0, 0, 0], 'easeInQuad'), (L, [0, 0, 0])]}
    return rclip(N, L, b)


if __name__ == '__main__':
    write(N, {'notice': notice(), 'fidget': fidget()}, keep=True)
