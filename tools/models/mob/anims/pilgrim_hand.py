# -*- coding: utf-8 -*-
# 巡礼の手（巨大な手首と 4 指＋親指）の気づき・仕草（12/05）。指は X - で反る・+ で曲がる（叩きのキー）。
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from animkit import rclip, write

N = 'pilgrim_hand'
F = ['f1', 'f2', 'f3', 'f4']


def notice():
    # 気づき: 指を 1 本ずつ順に開いて掌を相手へ向け（止まれ）、最後に親指が立つ
    L = 1.4
    b = {'wrist': {'rotation': [(0, [0, 0, 0]), (0.3, [-30, 0, 0], 'easeOutQuad'), (1.0, [-28, 0, 0]), (L, [0, 0, 0])],
                   'position': [(0, [0, 0, 0]), (0.3, [0, 1.6, 0]), (1.0, [0, 1.4, 0]), (L, [0, 0, 0])]}}
    for i, f in enumerate(F):
        t = 0.2 + i * 0.1
        b[f] = {'rotation': [(0, [0, 0, 0]), (t, [30, 0, 0]), (t + 0.15, [-20, 0, 0], 'easeOutBack'), (1.0, [-16, 0, 0]), (L, [0, 0, 0])]}
    b['thumb'] = {'rotation': [(0, [0, 0, 0]), (0.7, [0, 0, 0]), (0.85, [0, 0, -30], 'easeOutBack'), (1.0, [0, 0, -26]), (L, [0, 0, 0])]}
    return rclip(N, L, b)


def fidget():
    # 仕草: 指先で地面をとんとんと順に叩く（待ちくたびれた指）、2 巡
    L = 2.6
    b = {'wrist': {'rotation': [(0, [0, 0, 0]), (0.3, [6, 0, 0]), (2.2, [6, 0, 0]), (L, [0, 0, 0])]}}
    for i, f in enumerate(F):
        ks = [(0, [0, 0, 0])]
        for r in range(2):
            t = 0.4 + r * 0.8 + i * 0.12
            ks += [(t, [0, 0, 0]), (t + 0.06, [-24, 0, 0], 'easeOutQuad'), (t + 0.14, [6, 0, 0], 'easeInQuad'), (t + 0.22, [0, 0, 0])]
        ks.append((L, [0, 0, 0]))
        b[f] = {'rotation': ks}
    b['thumb'] = {'rotation': [(0, [0, 0, 0]), (2.1, [0, 0, 0]), (2.3, [0, 0, 20]), (L, [0, 0, 0])]}
    return rclip(N, L, b)


if __name__ == '__main__':
    write(N, {'notice': notice(), 'fidget': fidget()}, keep=True)
