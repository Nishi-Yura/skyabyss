# -*- coding: utf-8 -*-
# 苔石の丸獣のアニメ（12/04 夜、形 E: 苔むした岩の塊の甲）。python -I tools/models/mob/anims/moss_roller.py
# 前は -Z。甲は shell_f（頭が子）と shell_b（尾が子）の 2 つ。roll で前後の甲が ±48° 閉じて岩の玉になる。
# X の + は、下へ伸びる脚の先を後ろへ・前へ伸びる頭の先を下へ・後ろへ伸びる尾の先を上へ。
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from animkit import clip, cyc, write

LEGS = ['leg_fl', 'leg_fr', 'leg_bl', 'leg_br']


def curled(t0, t1, amt=1.0):
    """丸まった形（roll と同じ）を t0〜t1 に置くための値"""
    return {
        'shell_f': [48 * amt, 0, 0], 'shell_b': [-48 * amt, 0, 0], 'head': [60 * amt, 0, 0], 'tail': [-70 * amt, 0, 0],
        'shell_f_p': [0, -0.6 * amt, 1.0 * amt], 'shell_b_p': [0, -0.6 * amt, -1.0 * amt], 'head_p': [0, -0.4 * amt, 1.8 * amt],
        'leg_p': [0, 2.4 * amt, 0], 'lo_p': [0, 1.2 * amt, 0]}


def idle():
    # 岩のように重く座り、ときどき鼻だけ出して嗅ぐ
    L = 4.0
    return clip(L, {
        'body': {'position': cyc(L, [[0, 0, 0], [0, 0.1, 0]] * 2)},
        'head': {'rotation': [(0, [0, 0, 0]), (1.2, [0, 0, 0]), (1.5, [-8, 8, 0]), (1.65, [-6, 8, 0]), (1.8, [-8, 8, 0]), (2.6, [4, -6, 0]), (L, [0, 0, 0])]},
        'tail': {'rotation': cyc(L, [[0, 4, 0], [0, -4, 0]])},
    }, loop=True)


def walk():
    # 短い脚でちょこちょこ、重い甲が左右に揺れる
    L = 0.6
    h = L / 2
    b = {
        'body': {'rotation': cyc(L, [[0, 0, 3], [0, 0, -3]]), 'position': cyc(L, [[0, 0, 0], [0, 0.3, 0]] * 2)},
        'head': {'rotation': cyc(L, [[2, 3, 0], [-2, -3, 0]], 0.05)},
        'tail': {'rotation': cyc(L, [[0, 8, 0], [0, -8, 0]], 0.1)},
    }
    for u in LEGS:
        a = u in ('leg_fl', 'leg_br')
        b[u] = {'rotation': [(0, [-22 if a else 22, 0, 0]), (h, [22 if a else -22, 0, 0]), (L, [-22 if a else 22, 0, 0])]}
    return clip(L, b, loop=True)


def run():
    # 逃げ足: 速い小走り、甲が上下に跳ねる
    L = 0.36
    h = L / 2
    b = {
        'body': {'rotation': cyc(L, [[-4, 0, 0], [4, 0, 0]]), 'position': cyc(L, [[0, 0, 0], [0, 0.7, 0]] * 2)},
        'head': {'rotation': cyc(L, [[-6, 0, 0], [2, 0, 0]], 0.04)},
        'tail': {'rotation': cyc(L, [[10, 0, 0], [-4, 0, 0]], 0.06)},
    }
    for u in LEGS:
        a = u in ('leg_fl', 'leg_br')
        b[u] = {'rotation': [(0, [-36 if a else 36, 0, 0]), (h, [36 if a else -36, 0, 0]), (L, [-36 if a else 36, 0, 0])]}
    return clip(L, b, loop=True)


def roll():
    # 丸まって転がる: 甲を閉じた岩の玉が前へ一定の速さで回る
    L = 0.6
    c = curled(0, L)
    b = {
        'body': {'rotation': [(0, [0, 0, 0], 'linear'), (0.3, [-180, 0, 0], 'linear'), (L, [-360, 0, 0], 'linear')],
                 'position': [(0, [0, -0.8, 0]), (0.15, [0, -0.5, 0]), (0.3, [0, -0.8, 0]), (0.45, [0, -0.5, 0]), (L, [0, -0.8, 0])]},
        'shell_f': {'rotation': [(0, c['shell_f']), (L, c['shell_f'])], 'position': [(0, c['shell_f_p']), (L, c['shell_f_p'])]},
        'shell_b': {'rotation': [(0, c['shell_b']), (L, c['shell_b'])], 'position': [(0, c['shell_b_p']), (L, c['shell_b_p'])]},
        'head': {'rotation': [(0, c['head']), (L, c['head'])], 'position': [(0, c['head_p']), (L, c['head_p'])]},
        'tail': {'rotation': [(0, c['tail']), (L, c['tail'])]},
    }
    for u in LEGS:
        b[u] = {'position': [(0, c['leg_p']), (L, c['leg_p'])]}
        b[u + '_lo'] = {'position': [(0, c['lo_p']), (L, c['lo_p'])]}
    return clip(L, b, loop=True)


def _curl_keys(times, amts):
    """amt の列で丸まり具合を時間に沿って変える"""
    keys = {}
    for t, a in zip(times, amts):
        c = curled(0, 0, a)
        for bone, k in (('shell_f', 'shell_f'), ('shell_b', 'shell_b'), ('head', 'head'), ('tail', 'tail')):
            keys.setdefault(bone, {}).setdefault('rotation', []).append((t, c[k]))
        for bone, k in (('shell_f', 'shell_f_p'), ('shell_b', 'shell_b_p'), ('head', 'head_p')):
            keys[bone].setdefault('position', []).append((t, c[k]))
        for u in LEGS:
            keys.setdefault(u, {}).setdefault('position', []).append((t, c['leg_p']))
            keys.setdefault(u + '_lo', {}).setdefault('position', []).append((t, c['lo_p']))
    return keys


def hurt():
    # 打たれると半分だけ甲を閉じて身を守り、ほどく
    L = 0.55
    b = _curl_keys([0, 0.06, 0.24, L], [0, 0.6, 0.45, 0])
    b['body'] = {'rotation': [(0, [0, 0, 0]), (0.06, [-6, 0, 8], 'easeOutQuad'), (0.24, [3, 0, -4]), (L, [0, 0, 0])],
                 'position': [(0, [0, 0, 0]), (0.06, [0, 0.2, 0.8], 'easeOutQuad'), (L, [0, 0, 0])]}
    return clip(L, b)


def death():
    # 丸まりかけて横へ倒れ、甲がほどけて脚が上を向く。転がって止まる
    L = 1.4
    b = _curl_keys([0, 0.3, 0.7, 1.0, L], [0, 0.8, 0.8, 0.3, 0.3])
    b['body'] = {'rotation': [(0, [0, 0, 0]), (0.3, [0, 0, -20], 'easeOutQuad'), (0.7, [0, 0, 150], 'easeInQuad'), (0.85, [0, 0, 170], 'easeOutQuad'),
                              (1.0, [0, 0, 165]), (L, [0, 0, 168])],
                 'position': [(0, [0, 0, 0]), (0.3, [0, 0.6, 0]), (0.7, [0, 4.6, 0], 'easeInQuad'), (L, [0, 4.6, 0])]}
    for i, u in enumerate(LEGS):
        s = 1 if i % 2 == 0 else -1
        b[u]['rotation'] = [(0, [0, 0, 0]), (1.0, [0, 0, 0]), (1.15, [-14 * s, 0, 0]), (1.3, [8 * s, 0, 0]), (L, [-4 * s, 0, 0])]
    return clip(L, b, loop='hold_on_last_frame')


def notice():
    # 気づき: 頭をすくめて甲を少し閉じ、甲の隙間から覗いてから首を出す
    L = 1.0
    b = _curl_keys([0, 0.12, 0.55, L], [0, 0.4, 0.4, 0])
    b['head']['rotation'] = [(0, [0, 0, 0]), (0.12, [24, 0, 0]), (0.35, [18, 14, 0]), (0.55, [18, -14, 0]), (0.8, [-8, 0, 0]), (L, [0, 0, 0])]
    b['body'] = {'position': [(0, [0, 0, 0]), (0.12, [0, -0.3, 0]), (0.55, [0, -0.3, 0]), (L, [0, 0, 0])]}
    return clip(L, b)


def fidget():
    # 待機の仕草: 体を揺すって甲の苔を震わせ、後ろ足で脇腹を掻く
    L = 2.2
    return clip(L, {
        'body': {'rotation': [(0, [0, 0, 0]), (0.1, [0, 8, 6]), (0.2, [0, -8, -6]), (0.3, [0, 7, 5]), (0.4, [0, -6, -4]), (0.5, [0, 3, 2]), (0.6, [0, 0, 0]),
                              (1.0, [0, 0, 6]), (1.8, [0, 0, 6]), (L, [0, 0, 0])]},
        'shell_f': {'rotation': [(0, [0, 0, 0]), (0.15, [-4, 0, 0]), (0.3, [3, 0, 0]), (0.45, [-2, 0, 0]), (0.6, [0, 0, 0]), (L, [0, 0, 0])]},
        'shell_b': {'rotation': [(0, [0, 0, 0]), (0.15, [4, 0, 0]), (0.3, [-3, 0, 0]), (0.45, [2, 0, 0]), (0.6, [0, 0, 0]), (L, [0, 0, 0])]},
        'leg_bl': {'rotation': [(0, [0, 0, 0]), (1.0, [-40, 0, -30]), (1.15, [-55, 0, -30]), (1.3, [-40, 0, -30]), (1.45, [-55, 0, -30]), (1.6, [-40, 0, -30]),
                                (1.8, [-40, 0, -30]), (L, [0, 0, 0])]},
        'head': {'rotation': [(0, [0, 0, 0]), (1.0, [6, 20, 0]), (1.8, [6, 20, 0]), (L, [0, 0, 0])]},
    })


if __name__ == '__main__':
    write('moss_roller', {'idle': idle(), 'walk': walk(), 'run': run(), 'roll': roll(), 'hurt': hurt(), 'death': death(),
                          'notice': notice(), 'fidget': fidget()})
