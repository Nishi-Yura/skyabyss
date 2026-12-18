# -*- coding: utf-8 -*-
# 押し石（石の体、核 core、輪 ring）の気づき・仕草（12/05）。
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from animkit import rclip, write

N = 'push_stone'


def notice():
    # 気づき: 石の体が相手の側へずずっと傾いて揺り戻り、核が 1 度光る（膨らむ）。輪が締まる
    L = 1.2
    return rclip(N, L, {
        'body': {'rotation': [(0, [0, 0, 0]), (0.3, [10, 0, 0], 'easeOutQuad'), (0.5, [-4, 0, 0]), (0.7, [2, 0, 0]), (L, [0, 0, 0])]},
        'core': {'scale': [(0, [1, 1, 1]), (0.3, [1.3, 1.3, 1.3], 'easeOutBack'), (0.8, [1.1, 1.1, 1.1]), (L, [1, 1, 1])]},
        'ring': {'rotation': [(0, [0, 0, 0]), (0.5, [0, 0, 60], 'easeOutQuad'), (L, [0, 0, 0])], 'scale': [(0, [1, 1, 1]), (0.3, [0.85, 0.85, 0.85]), (0.8, [1, 1, 1]), (L, [1, 1, 1])]},
    })


def fidget():
    # 仕草: 苔をはらうように体を左右にがたがた 3 度揺すり、輪がゆっくり 1 周回る
    L = 2.6
    return rclip(N, L, {
        'body': {'rotation': [(0, [0, 0, 0]), (0.3, [0, 0, 5], 'linear'), (0.45, [0, 0, -5], 'linear'), (0.6, [0, 0, 4], 'linear'), (0.75, [0, 0, -4], 'linear'), (0.9, [0, 0, 2], 'linear'), (1.05, [0, 0, 0]), (L, [0, 0, 0])]},
        'ring': {'rotation': [(0, [0, 0, 0]), (1.2, [0, 0, 0]), (2.4, [0, 0, 360]), (L, [0, 0, 360])]},
    })


if __name__ == '__main__':
    write(N, {'notice': notice(), 'fidget': fidget()}, keep=True)
