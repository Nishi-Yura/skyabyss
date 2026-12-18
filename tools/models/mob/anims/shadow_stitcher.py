# -*- coding: utf-8 -*-
# 影の綴じ手のアニメ（12/05、形 D: 燕の尾に裂けた帯 7 本・胸の X の綴じ目・肩の針山・右手の綴じ針）。python -I tools/models/mob/anims/shadow_stitcher.py
# walk・reach・attack・exposed は今のものを残す（keep=True）。ここで書くのは idle・hurt・death・notice・fidget。
# 骨: body（支点の高さ 18。帯ごと）・head（33。八角の輪と星の目）・arm_l（-X、針山の肩）・arm_r（+X、綴じ針）。前は -Z（X の - で腕が前へ上がる）。脚はない。
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from animkit import clip, cyc, write

Z = [0, 0, 0]


def idle():
    # 床から少し浮いて帯がゆらぎ、体がゆっくり上下。長い腕は垂れて指が開いたり閉じたり、頭の輪がかしぐ
    L = 4.0
    return clip(L, {
        'body': {'position': cyc(L, [[0, 0.3, 0], [0, 0.9, 0]]), 'rotation': cyc(L, [[0, -4, 1], [0, 4, -1]])},
        'arm_l': {'rotation': cyc(L, [[-3, 0, -2], [3, 0, -4]], 0.2)},
        'arm_r': {'rotation': cyc(L, [[3, 0, 2], [-3, 0, 4]], 0.2)},
        'head': {'rotation': [(0, Z), (1.4, [0, 0, 14], 'easeInOutSine'), (2.4, [0, 0, 14]), (3.4, Z, 'easeInOutSine'), (L, Z)]},
    }, loop=True)


def hurt():
    # 4 段: 打たれて体が縫い目から裂けるように左右へよじれ、頭の輪が跳ねる → 戻りかける → 小さくよじれる → 戻る
    L = 0.6
    return clip(L, {
        'body': {'rotation': [(0, Z), (0.05, [8, 18, -6], 'easeOutQuad'), (0.2, [-3, -8, 3]), (0.34, [0, 3, -1]), (L, Z)],
                 'position': [(0, Z), (0.05, [0, 0.8, 1.4], 'easeOutQuad'), (0.24, [0, 0.2, 0.3]), (L, Z)]},
        'head': {'rotation': [(0, Z), (0.06, [16, 0, -20]), (0.24, [-6, 0, 10]), (0.4, [0, 0, -4]), (L, Z)]},
        'arm_l': {'rotation': [(0, Z), (0.06, [-10, 0, -24]), (0.3, Z)]},
        'arm_r': {'rotation': [(0, Z), (0.06, [-10, 0, 24]), (0.3, Z)]},
    })


def death():
    # 綴じ目がほどけて崩れる: 頭の輪が後ろへ落ち、体が帯ごとくしゃりと床へ沈んで平たく広がる
    L = 2.2
    return clip(L, {
        'head': {'rotation': [(0, Z), (0.3, [-20, 0, 0]), (0.8, [40, 0, 30], 'easeInQuad'), (L, [70, 0, 40])],
                 'position': [(0, Z), (0.3, [0, 1.0, 0]), (1.0, [0, -6.0, 3.0], 'easeInQuad'), (L, [0, -10.0, 4.0])]},
        'body': {'position': [(0, Z), (0.3, [0, 0.8, 0]), (1.3, [0, -14.0, 0], 'easeInQuad'), (L, [0, -16.0, 0])],
                 'scale': [(0, [1, 1, 1]), (0.3, [0.92, 1.08, 0.92]), (1.3, [1.3, 0.5, 1.3]), (L, [1.5, 0.25, 1.5])],
                 'rotation': [(0, Z), (0.3, [-6, 0, 0]), (1.3, [10, 30, 6]), (L, [12, 40, 6])]},
        'arm_l': {'rotation': [(0, Z), (0.4, [-30, 0, -20]), (1.3, [10, 0, -70], 'easeInQuad'), (L, [10, 0, -80])]},
        'arm_r': {'rotation': [(0, Z), (0.4, [-30, 0, 20]), (1.3, [10, 0, 70], 'easeInQuad'), (L, [10, 0, 80])]},
    }, loop='hold_on_last_frame')


def notice():
    # 気づき: 星の目の輪がぐるりと相手へ向き、針を持つ右腕をゆっくり持ち上げて切っ先で指し、帯がふわりと広がる
    L = 1.6
    return clip(L, {
        'head': {'rotation': [(0, [0, 30, 0]), (0.3, [0, -6, 0], 'easeOutBack'), (0.5, [0, 0, -10]), (1.1, [0, 0, -10]), (L, Z)]},
        'arm_r': {'rotation': [(0, Z), (0.7, [-80, 0, 10], 'easeInOutQuad'), (1.1, [-78, 0, 10]), (L, Z)]},
        'arm_l': {'rotation': [(0, Z), (0.5, [0, 0, -16]), (1.1, [0, 0, -14]), (L, Z)]},
        'body': {'position': [(0, Z), (0.5, [0, 1.6, 0]), (1.1, [0, 1.4, 0]), (L, Z)],
                 'scale': [(0, [1, 1, 1]), (0.5, [1.08, 1, 1.08]), (1.1, [1.06, 1, 1.06]), (L, [1, 1, 1])]},
    })


def fidget():
    # 待機の仕草: 肩の針山から針を 1 本抜くように右手を回し、胸の綴じ目を確かめるように指でなぞる
    L = 3.0
    return clip(L, {
        'arm_r': {'rotation': [(0, Z), (0.6, [-110, 40, -30], 'easeInOutQuad'), (0.9, [-116, 46, -34]), (1.1, [-100, 30, -20]), (1.6, [-60, 30, -10], 'easeInOutQuad'),
                               (1.9, [-50, 30, -6]), (2.2, [-60, 30, -10]), (2.6, Z, 'easeInOutQuad'), (L, Z)]},
        'head': {'rotation': [(0, Z), (0.6, [0, -20, 0]), (1.1, [0, -20, 0]), (1.6, [16, 0, 0]), (2.2, [16, 0, 0]), (2.6, Z), (L, Z)]},
        'body': {'rotation': [(0, Z), (0.6, [0, -8, 0]), (1.1, [0, -8, 0]), (1.6, Z), (L, Z)]},
    })


if __name__ == '__main__':
    write('shadow_stitcher', {'idle': idle(), 'hurt': hurt(), 'death': death(), 'notice': notice(), 'fidget': fidget()}, keep=True)
