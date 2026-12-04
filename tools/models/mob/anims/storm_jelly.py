# -*- coding: utf-8 -*-
# 雷雲くらげのアニメ（12/05、形 D: 丸い積雲の塔と後ろへ流れる金床・雨の幕・芯の棘・太く枝分かれする稲妻の糸）。python -I tools/models/mob/anims/storm_jelly.py
# charge・burst は今のものを残す（keep=True）。ここで書くのは idle・walk・hurt・death・notice・fidget。
# 骨: bell（支点の高さ 40）・core（bell の子）・t0〜t5（bell の子、高さ 36 の輪に並ぶ稲妻の糸。t0・t2・t4 が長い）。
# 糸を外へ開くには、骨の位置 (x, z) へ向けて X を z の向きに +、Z を x の向きに + 回す（下の _out）。
import math
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from animkit import clip, cyc, write

PIV = {'t0': (2.77, 1.6), 't1': (0.0, 3.2), 't2': (-2.77, 1.6), 't3': (-2.77, -1.6), 't4': (0.0, -3.2), 't5': (2.77, -1.6)}


def _out(b, deg):
    x, z = PIV[b]
    r = math.hypot(x, z)
    return [round(deg * z / r, 2), 0, round(deg * x / r, 2)]


def _all(fn):
    return {b: fn(b, i) for i, b in enumerate(PIV)}


def idle():
    # 嵐の雲が漂う: 傘がゆっくり上下して金床がわずかに傾き、糸は 1 本ずつずれて揺れる。芯が脈打つ
    L = 3.0
    out = {'bell': {'position': cyc(L, [[0, 0, 0], [0, 1.0, 0]]), 'rotation': cyc(L, [[2, 0, -2], [-2, 0, 2]])},
           'core': {'scale': [(0, [1, 1, 1]), (0.3, [1.12, 1.12, 1.12]), (0.6, [1, 1, 1]), (L, [1, 1, 1])]}}
    out.update(_all(lambda b, i: {'rotation': cyc(L, [_out(b, 4), _out(b, -3)], 0.15 * i)}))
    return clip(L, out, loop=True)


def walk():
    # 風に流されて寄る: 傘が進む先へ傾き、糸が後ろへなびく
    L = 2.0
    out = {'bell': {'rotation': cyc(L, [[-8, 0, 3], [-8, 0, -3]]), 'position': cyc(L, [[0, 0, 0], [0, 0.6, 0]])}}
    out.update(_all(lambda b, i: {'rotation': cyc(L, [[14 + _out(b, 6)[0], 0, _out(b, 6)[2]], [10, 0, 0]], 0.1 * i)}))
    return clip(L, out, loop=True)


def hurt():
    # 4 段: 打たれて雲がひしゃげて横へ流れる → 糸がばっと開いて火花 → 縮んで戻る → 静まる
    L = 0.6
    out = {'bell': {'rotation': [(0, [0, 0, 0]), (0.05, [-12, 0, 18], 'easeOutQuad'), (0.22, [6, 0, -8]), (0.36, [-2, 0, 3]), (L, [0, 0, 0])],
                    'position': [(0, [0, 0, 0]), (0.05, [0, -0.6, 1.4], 'easeOutQuad'), (0.3, [0, 0.3, 0.3]), (L, [0, 0, 0])],
                    'scale': [(0, [1, 1, 1]), (0.05, [1.12, 0.86, 1.12]), (0.2, [0.96, 1.04, 0.96]), (L, [1, 1, 1])]},
           'core': {'scale': [(0, [1, 1, 1]), (0.05, [1.4, 1.4, 1.4]), (0.25, [0.9, 0.9, 0.9]), (L, [1, 1, 1])]}}
    out.update(_all(lambda b, i: {'rotation': [(0, [0, 0, 0]), (0.06, _out(b, 30)), (0.24, _out(b, -8)), (0.4, _out(b, 4)), (L, [0, 0, 0])]}))
    return clip(L, out)


def death():
    # 最後の大放電で糸が開ききり、芯の光が抜けて雲がしぼむ。糸は縮んで消え、傘はゆっくり床へ降りて平たく潰れる
    L = 2.2
    out = {'bell': {'position': [(0, [0, 0, 0]), (0.3, [0, 1.6, 0]), (1.6, [0, -30.0, 0], 'easeInQuad'), (1.75, [0, -29.0, 0]), (1.9, [0, -30.0, 0]), (L, [0, -30.0, 0])],
                    'rotation': [(0, [0, 0, 0]), (0.3, [-6, 0, 0]), (1.6, [10, 0, 14]), (L, [8, 0, 12])],
                    'scale': [(0, [1, 1, 1]), (0.3, [1.1, 1.1, 1.1]), (1.6, [1.0, 0.9, 1.0]), (1.75, [1.2, 0.6, 1.2]), (L, [1.18, 0.62, 1.18])]},
           'core': {'scale': [(0, [1, 1, 1]), (0.3, [1.6, 1.6, 1.6]), (0.6, [0.5, 0.5, 0.5]), (L, [0.4, 0.4, 0.4])]}}
    out.update(_all(lambda b, i: {'rotation': [(0, [0, 0, 0]), (0.3, _out(b, 50)), (0.9, _out(b, 20)), (L, _out(b, 20))],
                                   'scale': [(0, [1, 1, 1]), (0.3, [1, 1, 1]), (1.2, [1, 0.15, 1], 'easeInQuad'), (L, [1, 0.15, 1])]}))
    return clip(L, out, loop='hold_on_last_frame')


def notice():
    # 気づき: 雲がもくりと膨らんで持ち上がり、糸が一度だけ外へ開いて芯が強く光る（放電の前の唸り）
    L = 1.3
    out = {'bell': {'position': [(0, [0, 0, 0]), (0.2, [0, 1.6, 0], 'easeOutBack'), (0.9, [0, 1.4, 0]), (L, [0, 0, 0])],
                    'scale': [(0, [1, 1, 1]), (0.2, [1.1, 1.14, 1.1], 'easeOutBack'), (0.9, [1.06, 1.08, 1.06]), (L, [1, 1, 1])]},
           'core': {'scale': [(0, [1, 1, 1]), (0.2, [1.4, 1.4, 1.4]), (0.35, [1.1, 1.1, 1.1]), (0.5, [1.4, 1.4, 1.4]), (0.9, [1.2, 1.2, 1.2]), (L, [1, 1, 1])]}}
    out.update(_all(lambda b, i: {'rotation': [(0, [0, 0, 0]), (0.2, _out(b, 22), 'easeOutBack'), (0.9, _out(b, 16)), (L, [0, 0, 0])]}))
    return clip(L, out)


def fidget():
    # 待機の仕草: 雲の塔がぐるりとゆっくり 1 周回り（渦を巻く）、糸が順にぴりっと跳ねる
    L = 2.8
    out = {'bell': {'rotation': [(0, [0, 0, 0]), (2.0, [0, 360, 0], 'easeInOutQuad'), (2.01, [0, 0, 0]), (L, [0, 0, 0])]}}
    out.update(_all(lambda b, i: {'rotation': [(0, [0, 0, 0]), (0.3 + 0.25 * i, [0, 0, 0]), (0.38 + 0.25 * i, _out(b, 18)), (0.5 + 0.25 * i, [0, 0, 0]), (L, [0, 0, 0])]}))
    return clip(L, out)


if __name__ == '__main__':
    write('storm_jelly', {'idle': idle(), 'walk': walk(), 'hurt': hurt(), 'death': death(), 'notice': notice(), 'fidget': fidget()}, keep=True)
