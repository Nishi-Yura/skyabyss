# -*- coding: utf-8 -*-
"""影の王の「手描きの画素」の仕上げ（布のひだ・縫い目・刃の縁と光る筋・面のひび・触手の節）。ds_rebuild.make が箱を組んだあとに通す。
色は ds_layout.MATS の段だけ（色数は増えない）。1 字 = 1 画素、'.' は下地のまま。"""
from mobkit import face_wh, hsh

BK = ['#08080b', '#101015', '#1a1a22', '#26262f', '#3a3a48']
CR = ['#3a0e16', '#5e1622', '#8a2232', '#b53246']
PW = ['#4a4e58', '#6a6f7b', '#8a8f9b', '#aeb2bb']
GI = ['#1c1c26', '#2a2a37', '#3a3a4b', '#4e4e63']
BN = ['#6e6656', '#a39b86', '#cfc7b2', '#ebe4d2']
GL = ['#ff6a4c', '#ffb48a', '#fff0dc']
FI = {'north': 0, 'south': 1, 'east': 2, 'west': 3, 'up': 4, 'down': 5}


def _put(g, x, y, ch):
    if 0 <= y < len(g) and 0 <= x < len(g[0]):
        g[y][x] = ch


def _grid(b, face):
    w, h = face_wh(b, 1)[FI[face]]
    return [['.'] * w for _ in range(h)], w, h


def _set(b, face, g, pal, glow=''):
    b.art[face] = ([''.join(r) for r in g], pal, glow)


def folds(b, face, seed, lt=None, dk=None):
    """法衣: 縦のひだの線（明るい縁 + 暗い溝）。長さを不揃いに"""
    g, w, h = _grid(b, face)
    pal = {'a': lt or BK[4], 'b': dk or BK[0], 'c': CR[0]}
    x = 1 + int(hsh(seed, 0) * 2)
    k = 0
    while x < w - 1:
        y0 = int(hsh(seed, x, 1) * h * .3)
        y1 = h - int(hsh(seed, x, 2) * h * .35)
        for y in range(y0, y1):
            _put(g, x, y, 'b')
            _put(g, x - 1, y, 'a' if y % 5 else '.')
        x += 4 + int(hsh(seed, x, 3) * 3)
        k += 1
    if h >= 6:  # 下端の暗い縁
        for xx in range(w):
            _put(g, xx, h - 1, 'b')
    _set(b, face, g, pal)


def hem(b, face, seed):
    """血赤の縁: 縫い目の破線"""
    g, w, h = _grid(b, face)
    pal = {'a': CR[1], 'b': CR[3]}
    for x in range(w):
        _put(g, x, h // 2, 'b' if x % 3 == 0 else 'a')
    _set(b, face, g, pal)


def blade(b, face, seed, glow=False):
    """銀の刃: 縁に明るい線・背に暗い線、ところどころ欠け。glow = 中央に光る筋"""
    g, w, h = _grid(b, face)
    if w < 2 or h < 3:
        return
    pal = {'l': PW[3], 'd': PW[0], 'g': GL[1], 'k': BK[1]}
    for y in range(h):
        _put(g, 0, y, 'l')
        _put(g, w - 1, y, 'd')
    for i in range(max(1, h // 9)):
        _put(g, 1 + int(hsh(seed, i, 4) * max(1, w - 2)), 1 + int(hsh(seed, i, 5) * (h - 2)), 'k')
    if glow and w >= 3:
        for y in range(1, h - 1):
            if y % 5 != 4:
                _put(g, w // 2, y, 'g')
    _set(b, face, g, pal, 'g' if glow else '')


def mask(b, face, seed):
    """骨色の面: 左上から走る細い割れと欠け、右頬の暗い窪み"""
    g, w, h = _grid(b, face)
    pal = {'c': BN[0], 'l': BN[3], 'k': BK[1], 'm': BN[1]}
    x = 1
    for y in range(0, h - 2):
        _put(g, x, y, 'c')
        r = hsh(seed, y, 6)
        x += 1 if r > .7 else (-1 if r < .15 else 0)
        x = max(0, min(w - 1, x))
    for y in range(2, h - 2):
        _put(g, w - 1, y, 'm')
    for y in range(h // 2 + 1, h - 1):
        for xx in (w - 3, w - 2):
            _put(g, xx, y, 'k')
    for xx in range(w):
        _put(g, xx, 0, 'l')
    _set(b, face, g, pal)


def bone(b, face, seed):
    """骨の手: 関節の線と影"""
    g, w, h = _grid(b, face)
    pal = {'a': BN[0], 'b': BN[3]}
    for x in range(w):
        _put(g, x, h - 1, 'a')
        _put(g, x, 0, 'b')
    if h >= 4:
        for y in range(1, h - 1):
            if y % 3 == 0:
                _put(g, w // 2, y, 'a')
    _set(b, face, g, pal)


def tent(b, face, seed):
    """影の触手: 節の薄い横線"""
    g, w, h = _grid(b, face)
    pal = {'a': BK[4], 'b': BK[0]}
    for y in range(1, h, 3):
        for x in range(w):
            _put(g, x, y, 'a' if x % 2 == 0 else '.')
    _set(b, face, g, pal)


def decorate(boxes):
    for i, b in enumerate(boxes):
        n = b.name
        if n.startswith('gi_'):
            for fc in ('north', 'south', 'east', 'west'):
                folds(b, fc, i * 7 + FI[fc], GI[3], GI[0])
        elif n.startswith(('bk_robe', 'bk_torso', 'bk_plateB', 'bk_slab', 'bk_hood', 'bk_core', 'bk_skirt', 'bk_sleeve')):
            for fc in ('north', 'south', 'east', 'west'):
                folds(b, fc, i * 7 + FI[fc])
        elif n.startswith(('cr_hem', 'cr_flapF', 'cr_plateBr')):
            for fc in ('north', 'south'):
                hem(b, fc, i)
        elif n.startswith('pw_blade'):
            for fc in ('north', 'south', 'east', 'west'):
                blade(b, fc, i + FI[fc], glow=n[-2] == '1')
        elif n.startswith('bn_mask'):
            mask(b, 'north', 3)
        elif n.startswith(('bn_palm', 'bn_knuckle', 'bn_claw')):
            for fc in ('north', 'south', 'east', 'west'):
                bone(b, fc, i + FI[fc])
        elif n.startswith('bk_tent'):
            for fc in ('north', 'south', 'east', 'west'):
                tent(b, fc, i + FI[fc])
