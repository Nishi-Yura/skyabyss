# -*- coding: utf-8 -*-
# 影の竹馬のアニメ（12/05、形 D: 背の黒硝子の欠片の冠・脛の銀の輪と鰭・三日月の仮面）。python -I tools/models/mob/anims/shade_strider.py
# walk・stomp・fold・unfold は今のものを残す（keep=True）。ここで書くのは idle・hurt・death・notice・fidget。
# 骨: body（支点の高さ 40。脚は body の子なので胴を大きく動かすと足が浮く）・head（仮面）・cloth（裂けた布）・leg_fl/bl（-X。Z の - で膝が上がる）・leg_fr/br（+X。Z の + で上がる）・shin_*。前は -Z（X の - で前が上がる）。
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from animkit import clip, cyc, write

Z = [0, 0, 0]
LEGS = {'leg_fl': -1, 'leg_bl': -1, 'leg_fr': 1, 'leg_br': 1}


def idle():
    # 高い所で胴がかすかに揺れ（足は動かさない）、裂けた布がなびき、仮面がゆっくり左右を見下ろす
    L = 4.0
    return clip(L, {
        'body': {'position': cyc(L, [Z, [0, -0.3, 0]]), 'rotation': cyc(L, [[0, -2, 0], [0, 2, 0]])},
        'cloth': {'rotation': cyc(L, [[4, 0, -4], [-4, 0, 4]], 0.2)},
        'head': {'rotation': [(0, [6, 0, 0]), (1.2, [10, 18, 0], 'easeInOutSine'), (2.0, [10, 18, 0]), (3.2, [10, -16, 0], 'easeInOutSine'), (L, [6, 0, 0])]},
    }, loop=True)


def hurt():
    # 4 段: 打たれて胴が脚の上で横へよろけ、膝ががくりと折れかける → 踏ん張る → 揺れ戻る → 戻る
    L = 0.6
    out = {
        'body': {'rotation': [(0, Z), (0.05, [6, 0, 10], 'easeOutQuad'), (0.2, [-2, 0, -4]), (0.34, [0, 0, 1]), (L, Z)],
                 'position': [(0, Z), (0.05, [0, -1.6, 0.8], 'easeOutQuad'), (0.24, [0, -0.3, 0.2]), (L, Z)]},
        'head': {'rotation': [(0, Z), (0.06, [-20, 0, 12]), (0.3, [4, 0, -4]), (L, Z)]},
        'cloth': {'rotation': [(0, Z), (0.06, [-16, 0, -10]), (0.3, [6, 0, 4]), (L, Z)]},
    }
    for b, s in LEGS.items():
        out[b] = {'rotation': [(0, Z), (0.06, [0, 0, -s * 6]), (0.3, Z)]}
    return clip(L, out)


def death():
    # 4 本の膝が外へ折れて胴が真下へ落ち、仮面が床に当たって跳ね、脚は平たく広がって止まる（割れた硝子のように）
    L = 1.8
    out = {
        'body': {'position': [(0, Z), (0.3, [0, 1.0, 0]), (1.0, [0, -32.0, 0], 'easeInQuad'), (1.1, [0, -30.6, 0]), (1.22, [0, -32.0, 0]), (L, [0, -32.0, 0])],
                 'rotation': [(0, Z), (0.3, [-6, 0, 0]), (1.0, [8, 0, 10]), (1.1, [4, 0, 6]), (L, [6, 0, 8])]},
        'head': {'rotation': [(0, Z), (0.3, [-16, 0, 0]), (1.0, [30, 0, 0]), (1.1, [14, 0, 0]), (1.25, [24, 0, 0]), (L, [22, 0, 0])]},
        'cloth': {'rotation': [(0, Z), (1.0, [-30, 0, 0]), (L, [-40, 0, 10])]},
    }
    for b, s in LEGS.items():
        out[b] = {'rotation': [(0, Z), (0.3, [0, 0, -s * 4]), (1.0, [-30, 0, -s * 50], 'easeInQuad'), (L, [-30, 0, -s * 54])]}
        sh = 'shin_' + b[4:]
        out[sh] = {'rotation': [(0, Z), (1.0, [0, 0, -s * 30]), (1.15, [0, 0, -s * 24]), (L, [0, 0, -s * 28])]}
    return clip(L, out, loop='hold_on_last_frame')


def notice():
    # 気づき: 後ろ脚で踏ん張って胴の前を持ち上げ、前脚 2 本を高く振り上げて仮面の三日月を相手へ向ける（踏みつけの前ぶれ）
    L = 1.6
    return clip(L, {
        'body': {'rotation': [(0, Z), (0.4, [-14, 0, 0], 'easeOutBack'), (1.1, [-12, 0, 0]), (L, Z)],
                 'position': [(0, Z), (0.4, [0, 1.6, 1.2]), (1.1, [0, 1.4, 1.0]), (L, Z)]},
        'leg_fl': {'rotation': [(0, Z), (0.4, [-10, 0, -30], 'easeOutBack'), (1.1, [-8, 0, -28]), (L, Z)]},
        'leg_fr': {'rotation': [(0, Z), (0.4, [-10, 0, 30], 'easeOutBack'), (1.1, [-8, 0, 28]), (L, Z)]},
        'leg_bl': {'rotation': [(0, Z), (0.4, [8, 0, 6]), (1.1, [8, 0, 6]), (L, Z)]},
        'leg_br': {'rotation': [(0, Z), (0.4, [8, 0, -6]), (1.1, [8, 0, -6]), (L, Z)]},
        'head': {'rotation': [(0, Z), (0.4, [20, 0, 0]), (0.6, [20, 0, -12]), (1.1, [18, 0, -10]), (L, Z)]},
        'cloth': {'rotation': [(0, Z), (0.4, [16, 0, 0]), (1.1, [12, 0, 0]), (L, Z)]},
    })


def fidget():
    # 待機の仕草: 前の 1 本を持ち上げて爪先で 2 度床をとんとんと突き、背の欠片を震わせるように胴をすくめる
    L = 3.0
    return clip(L, {
        'leg_fr': {'rotation': [(0, Z), (0.4, [0, 0, 22], 'easeOutQuad'), (0.6, [0, 0, 8]), (0.8, [0, 0, 20]), (1.0, [0, 0, 8]), (1.3, Z), (L, Z)]},
        'shin_fr': {'rotation': [(0, Z), (0.4, [0, 0, -14]), (1.0, [0, 0, -14]), (1.3, Z), (L, Z)]},
        'body': {'rotation': [(0, Z), (1.8, Z), (1.9, [0, 0, 3]), (2.0, [0, 0, -3]), (2.1, [0, 0, 2]), (2.25, Z), (L, Z)],
                 'position': [(0, Z), (1.8, Z), (1.9, [0, -0.6, 0]), (2.3, Z), (L, Z)]},
        'head': {'rotation': [(0, Z), (0.4, [14, 14, 0]), (1.1, [14, 14, 0]), (1.4, Z), (L, Z)]},
    })


if __name__ == '__main__':
    write('shade_strider', {'idle': idle(), 'hurt': hurt(), 'death': death(), 'notice': notice(), 'fidget': fidget()}, keep=True)
