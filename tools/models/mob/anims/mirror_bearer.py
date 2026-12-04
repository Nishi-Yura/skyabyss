# -*- coding: utf-8 -*-
# 鏡背負いのアニメ（12/05、形 D: 鋸の縁の甲板 12 枚・甲羅の後ろの月長石・鏡の縁の銀の三日月・眉の甲とあごのひだ）。python -I tools/models/mob/anims/mirror_bearer.py
# walk・aim・beam・attack・hide・unhide は今のものを残す（keep=True）。ここで書くのは idle・hurt・death・notice・fidget。
# 骨: body（8）・mirror（14、背の鏡と星）・head（前 z -9）・tail・leg_fl/bl（-X。Z の - で上がる）・leg_fr/br（+X。Z の + で上がる）。前は -Z（X の - で前が上がる）。
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from animkit import clip, cyc, write

Z = [0, 0, 0]
LEGS = {'leg_fl': -1, 'leg_bl': -1, 'leg_fr': 1, 'leg_br': 1}


def idle():
    # 甲羅がゆっくり息をし、背の鏡が月を追うように少しずつ角度を変え、老いた頭が重たげに下がっては持ち上がる
    L = 5.0
    return clip(L, {
        'body': {'position': cyc(L, [Z, [0, 0.25, 0]])},
        'mirror': {'rotation': [(0, Z), (1.6, [0, 10, 0], 'easeInOutSine'), (2.6, [-4, 10, 0]), (4.0, [0, -8, 0], 'easeInOutSine'), (L, Z)]},
        'head': {'rotation': [(0, Z), (1.2, [12, 0, 0], 'easeInOutSine'), (2.4, [12, 0, 0]), (3.2, [-4, 8, 0], 'easeInOutSine'), (L, Z)]},
        'tail': {'rotation': cyc(L, [[0, -6, 0], [0, 6, 0]], 0.2)},
    }, loop=True)


def hurt():
    # 4 段: 打たれて甲羅が横へ傾き、頭が甲羅へ縮み、鏡が揺れる → 戻る → 小さく揺れる → 戻る
    L = 0.6
    return clip(L, {
        'body': {'rotation': [(0, Z), (0.05, [4, 0, 10], 'easeOutQuad'), (0.2, [-2, 0, -4]), (0.34, [0, 0, 1]), (L, Z)],
                 'position': [(0, Z), (0.05, [0, -0.6, 1.0], 'easeOutQuad'), (0.24, [0, 0, 0.2]), (L, Z)]},
        'head': {'position': [(0, Z), (0.06, [0, 0, 2.0]), (0.3, [0, 0, 0.4]), (L, Z)], 'rotation': [(0, Z), (0.06, [-14, 0, 0]), (0.3, Z)]},
        'mirror': {'rotation': [(0, Z), (0.06, [8, 0, -12]), (0.22, [-4, 0, 6]), (0.36, [1, 0, -2]), (L, Z)]},
    })


def death():
    # 脚が外へ崩れて甲羅が地へ落ち、鏡が後ろへ倒れて星の光が落ちるように縮み、最後に頭が力なく前へ伸びる
    L = 2.4
    out = {
        'body': {'position': [(0, Z), (0.6, [0, -3.6, 0], 'easeInQuad'), (0.7, [0, -3.0, 0]), (0.8, [0, -3.6, 0]), (L, [0, -3.6, 0])],
                 'rotation': [(0, Z), (0.6, [0, 0, 6]), (L, [2, 0, 8])]},
        'mirror': {'rotation': [(0, Z), (0.8, Z), (1.5, [50, 0, 10], 'easeInQuad'), (1.6, [44, 0, 10]), (1.7, [50, 0, 10]), (L, [50, 0, 10])]},
        'head': {'rotation': [(0, Z), (0.6, [-10, 0, 0]), (1.6, Z), (2.1, [24, 0, 12], 'easeInQuad'), (L, [26, 0, 12])],
                 'position': [(0, Z), (1.6, Z), (2.1, [0, -1.0, -1.4]), (L, [0, -1.0, -1.4])]},
        'tail': {'rotation': [(0, Z), (1.0, [20, 0, 0]), (L, [24, 20, 0])]},
    }
    for b, s in LEGS.items():
        out[b] = {'rotation': [(0, Z), (0.6, [0, 0, s * 40], 'easeInQuad'), (L, [0, 0, s * 44])]}
    return clip(L, out, loop='hold_on_last_frame')


def notice():
    # 気づき: 首を伸ばして頭を高く持ち上げ、背の鏡をぐるりと相手へ向けて傾け直し、前脚で踏ん張る（光を集める前ぶれ）
    L = 1.6
    return clip(L, {
        'head': {'rotation': [(0, Z), (0.35, [-22, 0, 0], 'easeOutBack'), (1.1, [-18, 0, 0]), (L, Z)],
                 'position': [(0, Z), (0.35, [0, 0.6, -1.2]), (1.1, [0, 0.6, -1.0]), (L, Z)]},
        'mirror': {'rotation': [(0, [0, 20, 0]), (0.5, [-12, -6, 0], 'easeOutBack'), (0.7, [-10, 0, 0]), (1.1, [-10, 0, 0]), (L, Z)]},
        'body': {'rotation': [(0, Z), (0.4, [-4, 0, 0]), (1.1, [-4, 0, 0]), (L, Z)]},
        'leg_fl': {'rotation': [(0, Z), (0.4, [8, 0, -4]), (1.1, [8, 0, -4]), (L, Z)]},
        'leg_fr': {'rotation': [(0, Z), (0.4, [8, 0, 4]), (1.1, [8, 0, 4]), (L, Z)]},
    })


def fidget():
    # 待機の仕草: 頭をひねって背の鏡をのぞき込み、曇りを拭うように鏡を 2 度小さく揺すり、満足げに首を戻す
    L = 3.4
    return clip(L, {
        'head': {'rotation': [(0, Z), (0.7, [-24, 50, 0], 'easeInOutQuad'), (1.8, [-24, 50, 0]), (2.4, Z, 'easeInOutQuad'), (L, Z)]},
        'mirror': {'rotation': [(0, Z), (1.0, Z), (1.15, [0, 0, 8]), (1.3, [0, 0, -6]), (1.45, [0, 0, 6]), (1.6, [0, 0, -4]), (1.8, Z), (L, Z)]},
        'body': {'rotation': [(0, Z), (0.7, [0, 0, -3]), (1.8, [0, 0, -3]), (2.4, Z), (L, Z)]},
        'tail': {'rotation': [(0, Z), (2.4, Z), (2.7, [0, 16, 0]), (3.0, [0, -12, 0]), (L, Z)]},
    })


if __name__ == '__main__':
    write('mirror_bearer', {'idle': idle(), 'hurt': hurt(), 'death': death(), 'notice': notice(), 'fidget': fidget()}, keep=True)
