# -*- coding: utf-8 -*-
# 灰引き（丸まる甲殻の虫、6 脚）の気づき・仕草（12/05）。頭の支点が -Z なので通常の向き（丸まりは頭と尾が背の上へ上がる U の字）。
# 丸まっている間（state が curled/rolling）は Java 側で流さない。
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from animkit import rclip, write

N = 'ash_dragger'
F = False  # 12/05 見直し: 頭の支点が -Z（前が -Z）で、元の跳躍・丸まりも通常の向き。flip は要らない
LEGS = ['leg_l1', 'leg_l2', 'leg_l3', 'leg_r1', 'leg_r2', 'leg_r3']


def notice():
    # 気づき: 半ば丸まりかけて止まり（身構え）、頭だけを殻の縁から出して触れるように揺らす。脚が殻の下へ縮む
    L = 1.1
    b = {
        'body': {'rotation': [(0, [0, 0, 0]), (0.2, [-10, 0, 0], 'easeOutQuad'), (0.8, [-8, 0, 0]), (L, [0, 0, 0])]},
        'head': {'rotation': [(0, [0, 0, 0]), (0.2, [30, 0, 0], 'easeOutQuad'), (0.45, [-10, 10, 0]), (0.6, [-10, -10, 0]), (0.8, [-6, 0, 0]), (L, [0, 0, 0])]},
        'tail': {'rotation': [(0, [0, 0, 0]), (0.2, [-24, 0, 0]), (0.8, [-20, 0, 0]), (L, [0, 0, 0])]},
    }
    for leg in LEGS:
        s = 1 if '_l' in leg else -1
        b[leg] = {'rotation': [(0, [0, 0, 0]), (0.2, [0, 0, 26 * s], 'easeOutQuad'), (0.8, [0, 0, 22 * s]), (L, [0, 0, 0])]}
    return rclip(N, L, b, flip=F)


def fidget():
    # 仕草: 脚を前から順に波打たせて（掃除）、殻の継ぎ目から灰を払うように体をねじる
    L = 2.6
    b = {'body': {'rotation': [(0, [0, 0, 0]), (1.4, [0, 0, 0]), (1.6, [0, 0, 8]), (1.8, [0, 0, -8]), (2.0, [0, 0, 5]), (2.2, [0, 0, 0]), (L, [0, 0, 0])]},
         'head': {'rotation': [(0, [0, 0, 0]), (0.3, [10, 0, 0]), (1.3, [10, 0, 0]), (1.6, [0, 0, 0]), (L, [0, 0, 0])]}}
    for i, leg in enumerate(['leg_l1', 'leg_r1', 'leg_l2', 'leg_r2', 'leg_l3', 'leg_r3']):
        t = 0.2 + i * 0.16
        b[leg] = {'rotation': [(0, [0, 0, 0]), (t, [0, 0, 0]), (t + 0.12, [-30, 0, 0]), (t + 0.24, [10, 0, 0]), (t + 0.36, [0, 0, 0]), (L, [0, 0, 0])]}
    return rclip(N, L, b, flip=F)


if __name__ == '__main__':
    write(N, {'notice': notice(), 'fidget': fidget()}, keep=True)
