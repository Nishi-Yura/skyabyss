# -*- coding: utf-8 -*-
# 社の番人（面の左右 mask_l/r、衣の裾に 4 本の触手）の気づき・仕草（12/05）。
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from animkit import rclip, write

N = 'temple_keeper'


def notice():
    # 気づき: 割れた面が左右へわずかに開いて中を見せ、裾の触手が一斉に跳ね上がる
    L = 1.2
    return rclip(N, L, {
        'mask_l': {'rotation': [(0, [0, 0, 0]), (0.2, [0, 24, 0], 'easeOutBack'), (0.8, [0, 20, 0]), (L, [0, 0, 0])]},
        'mask_r': {'rotation': [(0, [0, 0, 0]), (0.2, [0, -24, 0], 'easeOutBack'), (0.8, [0, -20, 0]), (L, [0, 0, 0])]},
        'tent0': {'rotation': [(0, [0, 0, 0]), (0.15, [-40, 0, 0], 'easeOutQuad'), (0.5, [-10, 0, 0]), (L, [0, 0, 0])]},
        'tent1': {'rotation': [(0, [0, 0, 0]), (0.2, [0, 0, -40], 'easeOutQuad'), (0.55, [0, 0, -10]), (L, [0, 0, 0])]},
        'tent2': {'rotation': [(0, [0, 0, 0]), (0.25, [40, 0, 0], 'easeOutQuad'), (0.6, [10, 0, 0]), (L, [0, 0, 0])]},
        'tent3': {'rotation': [(0, [0, 0, 0]), (0.3, [0, 0, 40], 'easeOutQuad'), (0.65, [0, 0, 10]), (L, [0, 0, 0])]},
        'torso': {'rotation': [(0, [0, 0, 0]), (0.2, [-8, 0, 0]), (0.8, [-4, 0, 0]), (L, [0, 0, 0])]},
        'arm_r': {'rotation': [(0, [0, 0, 0]), (0.3, [-40, 0, 0]), (0.8, [-36, 0, 0]), (L, [0, 0, 0])]},
    })


def fidget():
    # 仕草: 触手が 1 本ずつ順に床を探ってうねり、面をそっと片手で押さえ直す
    L = 3.0
    T = ['tent0', 'tent1', 'tent2', 'tent3']
    bones = {}
    axes = [[1, 0, 0], [0, 0, 1], [-1, 0, 0], [0, 0, -1]]
    for i, b in enumerate(T):
        t0 = 0.2 + i * 0.35
        a = axes[i]
        bones[b] = {'rotation': [(0, [0, 0, 0]), (t0, [0, 0, 0]), (t0 + 0.25, [x * 24 for x in a]), (t0 + 0.5, [x * -10 for x in a]), (t0 + 0.75, [0, 0, 0]), (L, [0, 0, 0])]}
    bones['arm_l'] = {'rotation': [(0, [0, 0, 0]), (1.8, [0, 0, 0]), (2.2, [-150, 0, -10]), (2.6, [-150, 0, -10]), (L, [0, 0, 0])]}
    bones['fore_l'] = {'rotation': [(0, [0, 0, 0]), (1.8, [0, 0, 0]), (2.2, [-30, 0, 0]), (2.6, [-30, 0, 0]), (L, [0, 0, 0])]}
    bones['head'] = {'rotation': [(0, [0, 0, 0]), (0.3, [14, 0, 0]), (1.6, [14, 0, 0]), (2.2, [4, 0, 6]), (L, [0, 0, 0])]}
    return rclip(N, L, bones)


if __name__ == '__main__':
    write(N, {'notice': notice(), 'fidget': fidget()}, keep=True)
