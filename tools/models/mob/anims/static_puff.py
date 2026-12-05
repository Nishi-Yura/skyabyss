# -*- coding: utf-8 -*-
# 静電の毛玉（四方と上の房 tuft_*）の気づき・仕草（12/05）。房は外へ開く向き: n は X +、s は X -、e は Z -、w は Z +（溜めのキー）。
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from animkit import rclip, write

N = 'static_puff'
OUT = {'tuft_n': [1, 0, 0], 'tuft_s': [-1, 0, 0], 'tuft_e': [0, 0, -1], 'tuft_w': [0, 0, 1]}


def notice():
    # 気づき: 驚いた猫のように全身の房がばっと逆立ち、体がぽんと跳ねる
    L = 1.0
    b = {'body': {'position': [(0, [0, 0, 0]), (0.1, [0, 1.6, 0], 'easeOutQuad'), (0.25, [0, 0, 0], 'easeInQuad'), (L, [0, 0, 0])],
                  'scale': [(0, [1, 1, 1]), (0.1, [1.15, 1.15, 1.15], 'easeOutBack'), (0.7, [1.08, 1.08, 1.08]), (L, [1, 1, 1])]},
         'tuft_t': {'scale': [(0, [1, 1, 1]), (0.1, [1.2, 1.5, 1.2], 'easeOutBack'), (0.7, [1.1, 1.3, 1.1]), (L, [1, 1, 1])]}}
    for t, a in OUT.items():
        b[t] = {'rotation': [(0, [0, 0, 0]), (0.1, [x * 40 for x in a], 'easeOutBack'), (0.7, [x * 30 for x in a]), (L, [0, 0, 0])]}
    return rclip(N, L, b)


def fidget():
    # 仕草: その場でころころと左右に転がり、房が 1 本ずつぱちっと弾ける
    L = 2.6
    b = {'body': {'rotation': [(0, [0, 0, 0]), (0.4, [0, 0, 30]), (0.9, [0, 0, -30]), (1.3, [0, 0, 0]), (L, [0, 0, 0])]}}
    for i, (t, a) in enumerate(OUT.items()):
        s = 1.4 + i * 0.2
        b[t] = {'rotation': [(0, [0, 0, 0]), (s, [0, 0, 0]), (s + 0.05, [x * 36 for x in a], 'easeOutQuad'), (s + 0.25, [0, 0, 0]), (L, [0, 0, 0])]}
    return rclip(N, L, b)


if __name__ == '__main__':
    write(N, {'notice': notice(), 'fidget': fidget()}, keep=True)
