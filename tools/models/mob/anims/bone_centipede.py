# -*- coding: utf-8 -*-
# 骨の大百足の気づき（12/05）。仕草 fidget は前からある（作り直さない）。
# 口: lip_u は X -・lip_d は X +・lip_l は Y -・lip_r は Y + で開く（bite のキー）。頭側の節 f5→f0、胴 r7→r13。
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from animkit import rclip, write

N = 'bone_centipede'


def notice():
    # 気づき: 頭側の節が順に持ち上がって鎌首をもたげ、四方の口が花のように開いて閉じる。胴の脚が波打つ
    L = 1.5
    b = {}
    for i, s in enumerate(['f5', 'f4', 'f3', 'f2', 'f1']):
        t = 0.08 + i * 0.06
        b[s] = {'rotation': [(0, [0, 0, 0]), (t + 0.2, [-10, 0, 0], 'easeOutBack'), (1.1, [-8, 0, 0]), (L, [0, 0, 0])]}
    b['f0'] = {'rotation': [(0, [0, 0, 0]), (0.5, [16, 0, 0]), (1.1, [14, 0, 0]), (L, [0, 0, 0])]}
    for lip, v in (('lip_u', [-50, 0, 0]), ('lip_d', [50, 0, 0]), ('lip_l', [0, -50, 0]), ('lip_r', [0, 50, 0])):
        b[lip] = {'rotation': [(0, [0, 0, 0]), (0.55, [0, 0, 0]), (0.7, v, 'easeOutBack'), (0.95, v), (1.1, [0, 0, 0], 'easeInQuad'), (L, [0, 0, 0])]}
    b['jaw_l'] = {'rotation': [(0, [0, 0, 0]), (0.7, [0, -24, 0]), (0.95, [0, -24, 0]), (1.1, [0, 4, 0]), (L, [0, 0, 0])]}
    b['jaw_r'] = {'rotation': [(0, [0, 0, 0]), (0.7, [0, 24, 0]), (0.95, [0, 24, 0]), (1.1, [0, -4, 0]), (L, [0, 0, 0])]}
    for i in range(7, 14):
        t = 0.1 + (i - 7) * 0.08
        for side, s in (('l', 1), ('r', -1)):
            b['leg%d%s' % (i, side)] = {'rotation': [(0, [0, 0, 0]), (t, [-20, 0, 0]), (t + 0.15, [14, 0, 0]), (t + 0.3, [0, 0, 0]), (L, [0, 0, 0])]}
    return rclip(N, L, b)


if __name__ == '__main__':
    write(N, {'notice': notice()}, keep=True)
