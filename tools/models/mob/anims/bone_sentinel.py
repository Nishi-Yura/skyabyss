# -*- coding: utf-8 -*-
# 骨の番兵の気づき・仕草（12/05）。値は待機からの差（rclip）。
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from animkit import rclip, write

N = 'bone_sentinel'


def notice():
    # 気づき: 盾を前へ叩きつけるように構え、剣の腹で盾の縁を 1 度打つ（ガン）
    L = 0.95
    return rclip(N, L, {
        'left_arm': {'rotation': [(0, [0, 0, 0]), (0.18, [-70, 0, 0], 'easeOutBack'), (0.7, [-66, 0, 0]), (L, [0, 0, 0])]},
        'left_forearm': {'rotation': [(0, [0, 0, 0]), (0.18, [0, 12, 70], 'easeOutBack'), (0.7, [0, 12, 66]), (L, [0, 0, 0])]},
        'right_arm': {'rotation': [(0, [0, 0, 0]), (0.3, [-60, 0, -14]), (0.42, [-46, -30, 0], 'easeInQuad'), (0.7, [-40, -10, 0]), (L, [0, 0, 0])]},
        'body': {'rotation': [(0, [0, 0, 0]), (0.18, [8, 6, 0], 'easeOutQuad'), (0.42, [10, -4, 0]), (L, [0, 0, 0])]},
        'head': {'rotation': [(0, [0, 0, 0]), (0.12, [-10, 0, 0]), (L, [0, 0, 0])]},
        'leg_l': {'rotation': [(0, [0, 0, 0]), (0.18, [-16, 0, 0]), (0.7, [-14, 0, 0]), (L, [0, 0, 0])]},
    })


def fidget():
    # 仕草: 持ち場を見張る — 首だけをゆっくり左へ、止め、右へ、止め。最後に盾を持ち直す
    L = 3.0
    return rclip(N, L, {
        'head': {'rotation': [(0, [0, 0, 0]), (0.6, [0, 40, 0]), (1.1, [2, 40, 0]), (1.8, [0, -40, 0]), (2.3, [2, -40, 0]), (2.7, [0, 0, 0]), (L, [0, 0, 0])]},
        'body': {'rotation': [(0, [0, 0, 0]), (0.6, [0, 8, 0]), (1.8, [0, -8, 0]), (2.7, [0, 0, 0]), (L, [0, 0, 0])]},
        'left_arm': {'rotation': [(0, [0, 0, 0]), (2.5, [0, 0, 0]), (2.65, [-14, 0, 6], 'easeOutQuad'), (L, [0, 0, 0])]},
    })


if __name__ == '__main__':
    write(N, {'notice': notice(), 'fidget': fidget()}, keep=True)
