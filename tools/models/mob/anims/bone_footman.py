# -*- coding: utf-8 -*-
# 骨の歩兵の気づき・仕草（12/05）。python -I tools/models/mob/anims/bone_footman.py
# 値は待機の姿勢からの差（rclip）。X の - は腕を前へ上げる・頭を上げる、body の + は前のめり。
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from animkit import rclip, write, shake

N = 'bone_footman'


def notice():
    # 気づき: 頭蓋がカクッと振り向き、槍を一度胸の前へ引きつけて盾を上げる（骨の鳴るような止め）
    L = 0.85
    return rclip(N, L, {
        'head': {'rotation': [(0, [0, 0, 0]), (0.08, [-8, 24, 0], 'easeOutQuad'), (0.16, [-6, 22, 4], 'linear'), (0.3, [-4, 0, 0]), (L, [0, 0, 0])]},
        'body': {'rotation': [(0, [0, 0, 0]), (0.12, [-6, 0, 0], 'easeOutBack'), (0.6, [-3, 0, 0]), (L, [0, 0, 0])]},
        'left_arm': {'rotation': [(0, [0, 0, 0]), (0.2, [-18, 6, 0], 'easeOutBack'), (0.6, [-16, 6, 0]), (L, [0, 0, 0])]},
        'right_arm': {'rotation': [(0, [0, 0, 0]), (0.25, [-30, 0, 4], 'easeOutBack'), (0.6, [-26, 0, 4]), (L, [0, 0, 0])]},
        'right_forearm': {'rotation': [(0, [0, 0, 0]), (0.25, [-10, 0, 0]), (L, [0, 0, 0])]},
        'leg_r': {'rotation': [(0, [0, 0, 0]), (0.15, [-10, 0, 0]), (0.3, [4, 0, 0]), (L, [0, 0, 0])]},
    })


def fidget():
    # 仕草: 顎のずれた頭蓋を手で押し戻す（ゴキッ）→ 首を左右にひねって鳴らす
    L = 2.4
    return rclip(N, L, {
        'left_arm': {'rotation': [(0, [0, 0, 0]), (0.4, [-70, 20, -10]), (0.9, [-70, 20, -10]), (1.0, [-76, 24, -12], 'easeOutQuad'), (1.3, [0, 0, 0]), (L, [0, 0, 0])]},
        'left_forearm': {'rotation': [(0, [0, 0, 0]), (0.4, [-60, 0, 0]), (1.0, [-64, 0, 0]), (1.3, [0, 0, 0]), (L, [0, 0, 0])]},
        'head': {'rotation': [(0, [0, 0, 0]), (0.4, [6, 0, 14]), (0.9, [6, 0, 14]), (1.0, [0, 0, -4], 'easeOutBack'), (1.4, [0, 0, 0]),
                              (1.6, [0, 0, 16], 'easeOutQuad'), (1.68, [0, 0, 12], 'linear'), (1.9, [0, 0, -16], 'easeOutQuad'), (1.98, [0, 0, -12], 'linear'), (L, [0, 0, 0])]},
        'body': {'rotation': [(0, [0, 0, 0]), (0.4, [0, 0, 4]), (1.0, [0, 0, 0]), (1.6, [0, 0, 3]), (1.9, [0, 0, -3]), (L, [0, 0, 0])]},
    })


if __name__ == '__main__':
    write(N, {'notice': notice(), 'fidget': fidget()}, keep=True)
