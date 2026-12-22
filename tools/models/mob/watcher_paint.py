# -*- coding: utf-8 -*-
"""見る者の絵（12/23）。青みの黒い布、欠けた白墨のような面、縦の切れ目の目だけが光る（目の光は watcher_glow.png）。"""
import numpy as np

from abfl_paint import _lv

PICK = 1
PALETTES = {1: dict(name='1 夜の青黒・薄い灰の面・青白い目',
                    cl=[(20, 25, 36), (30, 38, 54), (44, 55, 75), (62, 76, 100)],
                    ed=[(15, 18, 27), (23, 28, 41), (34, 41, 58), (50, 60, 82)],
                    fc=[(52, 60, 76), (78, 88, 106), (110, 121, 138), (146, 156, 170)],
                    dk=[(6, 7, 11), (9, 10, 16), (12, 14, 21), (16, 19, 28)],
                    eye=(214, 236, 255), eye2=(160, 200, 240))}


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        if p.mat == 'eye':
            col = np.tile(np.array(pal['eye']), (k, 1))
            col[d < .1] = pal['eye2']
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), np.ones(k, bool)
        ramp = np.array(pal[p.mat])
        lv = np.full(k, _lv(n, len(ramp), 0.0))
        if p.mat in ('cl', 'ed') and p.bone != 'mist':  # 襞: 縦の暗い筋。裾と袖の先ほど沈む
            t = np.arctan2(X[:, 0], -X[:, 2]) * 5.0 + X[:, 1] * .05
            lv = lv - (np.abs((t % 2.0) - 1.0) < .22)
            lv = lv - (X[:, 1] < 4.5)
        if p.mat == 'fc':  # 面の割れ: 切れ目から頬へ 2 本
            for s, y in ((1, 33.4), (-1, 31.6)):
                c = np.abs(X[:, 1] - y - .5 * np.abs(((X[:, 0] * 1.1) % 2) - 1)) < .13
                lv = lv - 2 * (c & (X[:, 0] * s > .6) & (n[2] < -.2))
        return np.concatenate([ramp[np.clip(lv, 0, len(ramp) - 1)], np.full((k, 1), 255)], 1).astype(np.uint8), np.zeros(k, bool)
    return paint
