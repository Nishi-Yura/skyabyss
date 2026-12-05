# -*- coding: utf-8 -*-
# 晶洞の岩人形の気づき（12/05）。仕草 fidget は前からある（作り直さない）。
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from animkit import rclip, write

N = 'geode_golem'


def notice():
    # 気づき: 岩の頭が胴の上でごろりと半回転して相手を向き、両拳を地へ突いて胸を張る（ゴリラの構え）
    L = 1.4
    return rclip(N, L, {
        'head': {'rotation': [(0, [0, 0, 0]), (0.25, [0, -40, 0], 'easeOutQuad'), (0.45, [0, 20, 0], 'easeOutBack'), (0.6, [0, 10, 0]), (1.0, [-8, 10, 0]), (L, [0, 0, 0])]},
        'torso': {'rotation': [(0, [0, 0, 0]), (0.5, [24, 0, 0], 'easeOutQuad'), (1.0, [22, 0, 0]), (L, [0, 0, 0])]},
        'arm_l': {'rotation': [(0, [0, 0, 0]), (0.5, [-20, 0, -10], 'easeInQuad'), (1.0, [-18, 0, -10]), (L, [0, 0, 0])]},
        'arm_r': {'rotation': [(0, [0, 0, 0]), (0.5, [-20, 0, 10], 'easeInQuad'), (1.0, [-18, 0, 10]), (L, [0, 0, 0])]},
        'body': {'position': [(0, [0, 0, 0]), (0.5, [0, -1.5, 0], 'easeInQuad'), (0.6, [0, -1.2, 0]), (1.0, [0, -1.3, 0]), (L, [0, 0, 0])]},
        'leg_l': {'rotation': [(0, [0, 0, 0]), (0.5, [-14, 0, -6]), (1.0, [-12, 0, -6]), (L, [0, 0, 0])]},
        'leg_r': {'rotation': [(0, [0, 0, 0]), (0.5, [-14, 0, 6]), (1.0, [-12, 0, 6]), (L, [0, 0, 0])]},
    })


if __name__ == '__main__':
    write(N, {'notice': notice()}, keep=True)
