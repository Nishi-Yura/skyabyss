# -*- coding: utf-8 -*-
# 海月の巫女（傘 bell と 8 本の触手、中に巫女 priest）の気づき・仕草（12/05）。
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from animkit import rclip, write

N = 'jelly_priestess'


def notice():
    # 気づき: 傘が一度大きく縮んで開き（脈打つ）、触手が外へ放射状に広がる。中の巫女が顔を上げる
    L = 1.3
    b = {
        'bell': {'scale': [(0, [1, 1, 1]), (0.2, [0.85, 1.12, 0.85], 'easeOutQuad'), (0.45, [1.15, 0.92, 1.15], 'easeOutQuad'), (0.8, [1, 1, 1]), (L, [1, 1, 1])]},
        'body': {'position': [(0, [0, 0, 0]), (0.2, [0, -0.6, 0]), (0.45, [0, 1.4, 0], 'easeOutQuad'), (1.0, [0, 0.8, 0]), (L, [0, 0, 0])]},
        'phead': {'rotation': [(0, [0, 0, 0]), (0.4, [-20, 0, 0]), (1.0, [-16, 0, 0]), (L, [0, 0, 0])]},
        'priest': {'rotation': [(0, [0, 0, 0]), (0.4, [-6, 0, 0]), (L, [0, 0, 0])]},
    }
    for i in range(8):
        a = [-1, 1][i % 2] * 30 if i < 4 else 0
        b['tent%d' % i] = {'rotation': [(0, [0, 0, 0]), (0.2, [10, 0, 0]), (0.45 + i * 0.02, [-30, 0, a], 'easeOutBack'), (1.0, [-20, 0, a * 0.7]), (L, [0, 0, 0])]}
    return rclip(N, L, b)


def fidget():
    # 仕草: 触手を 1 本ずつ巫女の手元へ巻き上げて撫でさせ、ほどく（祈りの数珠のように順に）
    L = 3.0
    b = {'priest': {'rotation': [(0, [0, 0, 0]), (0.5, [10, 0, 0]), (2.4, [10, 0, 0]), (L, [0, 0, 0])]},
         'phead': {'rotation': [(0, [0, 0, 0]), (0.5, [16, 0, 0]), (1.4, [16, 20, 0]), (2.3, [16, -20, 0]), (L, [0, 0, 0])]},
         'bell': {'rotation': [(0, [0, 0, 0]), (1.0, [0, 0, 4]), (2.0, [0, 0, -4]), (L, [0, 0, 0])]}}
    for i in range(8):
        t = 0.3 + i * 0.25
        b['tent%d' % i] = {'rotation': [(0, [0, 0, 0]), (t, [0, 0, 0]), (t + 0.3, [-60, 0, 0]), (t + 0.6, [-20, 0, 0]), (t + 0.9, [0, 0, 0]), (L, [0, 0, 0])]}
    return rclip(N, L, b)


if __name__ == '__main__':
    write(N, {'notice': notice(), 'fidget': fidget()}, keep=True)
