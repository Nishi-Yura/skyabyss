# -*- coding: utf-8 -*-
# 巡礼の月（月 moon と歯車 sw_cgear*、鎖 chains、時計 clock と針 sw_hand*）の気づき・仕草（12/05）。sw_* は式の揺れなので触らない。
# moon・chains・clock は親を持たない別々の骨。
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from animkit import rclip, write

N = 'pilgrim_moon'


def notice():
    # 気づき: 時計が 1 周逆回りして（時を戻す）、月が相手の側へ顔を向け、鎖がぴんと張る
    L = 1.4
    return rclip(N, L, {
        'clock': {'rotation': [(0, [0, 0, 0]), (0.8, [0, 0, -360], 'easeInOutSine'), (L, [0, 0, -360])]},
        'moon': {'rotation': [(0, [0, 0, 0]), (0.4, [0, 40, 0], 'easeOutBack'), (1.0, [0, 36, 0]), (L, [0, 0, 0])],
                 'position': [(0, [0, 0, 0]), (0.4, [0, 1.6, 0]), (1.0, [0, 1.4, 0]), (L, [0, 0, 0])]},
        'chains': {'rotation': [(0, [0, 0, 0]), (0.4, [-10, 0, 0]), (0.55, [-6, 0, 0]), (1.0, [-8, 0, 0]), (L, [0, 0, 0])],
                   'position': [(0, [0, 0, 0]), (0.4, [0, 1.6, 0]), (1.0, [0, 1.4, 0]), (L, [0, 0, 0])]},
    })


def fidget():
    # 仕草: 月がゆっくり満ち欠けの向きを変えるように半回転して戻り、鎖が遅れて揺れる
    L = 3.2
    return rclip(N, L, {
        'moon': {'rotation': [(0, [0, 0, 0]), (1.2, [0, 0, 30]), (2.4, [0, 0, 0]), (L, [0, 0, 0])]},
        'chains': {'rotation': [(0, [0, 0, 0]), (1.4, [0, 0, 10]), (2.0, [0, 0, -6]), (2.6, [0, 0, 2]), (L, [0, 0, 0])]},
        'clock': {'rotation': [(0, [0, 0, 0]), (1.0, [0, 0, 0]), (1.1, [0, 0, 30], 'linear'), (1.6, [0, 0, 30]), (1.7, [0, 0, 60], 'linear'), (2.2, [0, 0, 60]), (2.3, [0, 0, 90], 'linear'),
                              (2.8, [0, 0, 90]), (3.0, [0, 0, 0]), (L, [0, 0, 0])]},
    })


if __name__ == '__main__':
    write(N, {'notice': notice(), 'fidget': fidget()}, keep=True)
