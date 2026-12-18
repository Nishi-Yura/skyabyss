# -*- coding: utf-8 -*-
# 骨の坑夫のアニメ（12/05、形 D: 深い猫背・背の袋の灯・垂れた長いあご・左手が鋤・肩の蝋燭 3 本）。python -I tools/models/mob/anims/pit_digger.py
# walk・swing は今のものを残す（keep=True）。ここで書くのは idle・hurt・death・notice・fidget。
# 骨: body（14）・torso（15、背の袋と灯ごと）・head（23.4）・arm_l（+X、鋤の手）・arm_r（-X、鶴嘴）・leg_l/leg_r。前は -Z（X の - で前が上がる）。
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from animkit import clip, cyc, write

Z = [0, 0, 0]


def idle():
    # 猫背のまま息をつき（背の灯が揺れる）、垂れたあごの頭が下を探るように左右へ振れ、鋤の手がだらりと揺れる
    L = 4.0
    return clip(L, {
        'torso': {'rotation': cyc(L, [[2, 0, 0], [-2, 0, 0]])},
        'head': {'rotation': [(0, Z), (1.2, [10, 14, 0], 'easeInOutSine'), (2.0, [10, 14, 0]), (3.2, [10, -12, 0], 'easeInOutSine'), (L, Z)]},
        'arm_l': {'rotation': cyc(L, [[0, 0, 0], [-6, 0, 3]], 0.2)},
        'arm_r': {'rotation': cyc(L, [[0, 0, 0], [-3, 0, -2]], 0.3)},
    }, loop=True)


def hurt():
    # 4 段: 打たれて猫背がさらに折れ、頭が跳ね上がる → 鋤で踏ん張る → 揺れ戻る → 戻る
    L = 0.6
    return clip(L, {
        'torso': {'rotation': [(0, Z), (0.05, [-12, 6, 4], 'easeOutQuad'), (0.2, [5, -2, -2]), (0.34, [-1, 0, 1]), (L, Z)]},
        'body': {'position': [(0, Z), (0.05, [0, -0.4, 1.4], 'easeOutQuad'), (0.24, [0, 0, 0.3]), (L, Z)]},
        'head': {'rotation': [(0, Z), (0.06, [-22, 0, 8]), (0.26, [6, 0, -4]), (L, Z)]},
        'arm_l': {'rotation': [(0, Z), (0.06, [-30, 0, 10]), (0.3, [-10, 0, 2]), (L, Z)]},
    })


def death():
    # 膝が折れて前へ崩れ、鋤を地に突き立てたまま体が寄りかかり、最後に背の袋の重みで横へ倒れる
    L = 2.2
    return clip(L, {
        'body': {'position': [(0, Z), (0.5, [0, -4.0, 0], 'easeInQuad'), (1.4, [0, -10.0, -2.0], 'easeInQuad'), (1.5, [0, -9.4, -2.0]), (1.6, [0, -10.0, -2.0]), (L, [0, -10.0, -2.0])],
                 'rotation': [(0, Z), (0.5, [8, 0, 0]), (1.0, [14, 0, 4]), (1.4, [20, 0, 60], 'easeInQuad'), (1.5, [20, 0, 54]), (L, [20, 0, 58])]},
        'leg_l': {'rotation': [(0, Z), (0.5, [-50, 0, 0], 'easeInQuad'), (L, [-70, 0, 6])]},
        'leg_r': {'rotation': [(0, Z), (0.5, [-50, 0, 0], 'easeInQuad'), (L, [-70, 0, -6])]},
        'torso': {'rotation': [(0, Z), (0.5, [12, 0, 0]), (L, [20, 0, 0])]},
        'arm_l': {'rotation': [(0, Z), (0.5, [-50, 0, 0]), (1.0, [-56, 0, 6]), (1.4, [-20, 0, 40], 'easeInQuad'), (L, [-16, 0, 46])]},
        'arm_r': {'rotation': [(0, Z), (0.6, [-20, 0, -10]), (1.4, [-10, 0, -30]), (L, [-8, 0, -34])]},
        'head': {'rotation': [(0, Z), (0.5, [-12, 0, 0]), (1.4, [30, 0, 10], 'easeInQuad'), (L, [34, 0, 12])]},
    }, loop='hold_on_last_frame')


def notice():
    # 気づき: 猫背を起こして頭を持ち上げ、鋤の手で背の灯を掲げるように前へ差し出して照らし、鶴嘴を肩へ担ぎ直す
    L = 1.6
    return clip(L, {
        'torso': {'rotation': [(0, Z), (0.35, [-12, 0, 0], 'easeOutBack'), (1.1, [-10, 0, 0]), (L, Z)]},
        'head': {'rotation': [(0, Z), (0.3, [-20, 0, 0], 'easeOutBack'), (0.5, [-16, 10, 0]), (0.8, [-16, -8, 0]), (1.1, [-14, 0, 0]), (L, Z)]},
        'arm_l': {'rotation': [(0, Z), (0.4, [-60, -10, 0], 'easeOutQuad'), (1.1, [-56, -10, 0]), (L, Z)]},
        'arm_r': {'rotation': [(0, Z), (0.5, [-40, 0, -6]), (0.65, [-34, 0, -6]), (1.1, [-36, 0, -6]), (L, Z)]},
    })


def fidget():
    # 待機の仕草: 鋤で足もとの土を 2 度掘り返してのぞき込み、何もないと首を振る
    L = 3.0
    return clip(L, {
        'torso': {'rotation': [(0, Z), (0.5, [16, 0, 0], 'easeInOutQuad'), (1.6, [16, 0, 0]), (2.0, Z), (L, Z)]},
        'arm_l': {'rotation': [(0, Z), (0.5, [-40, 0, 0]), (0.75, [-10, 0, 0]), (0.95, [-44, 0, 0]), (1.2, [-10, 0, 0]), (1.6, [-20, 0, 0]), (2.0, Z), (L, Z)]},
        'head': {'rotation': [(0, Z), (0.5, [20, 0, 0]), (1.4, [24, 0, 0]), (1.9, [10, 0, 0]), (2.1, [10, 16, 0]), (2.3, [10, -16, 0]), (2.5, [10, 10, 0]), (2.8, Z), (L, Z)]},
    })


if __name__ == '__main__':
    write('pit_digger', {'idle': idle(), 'hurt': hurt(), 'death': death(), 'notice': notice(), 'fidget': fidget()}, keep=True)
