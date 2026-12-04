# -*- coding: utf-8 -*-
"""骨の王の「手描きの画素」の仕上げ（縫い目・割れ・骨の溝・布の裂けと擦れ）。kb_rebuild.make が箱を組んだあとに通す。
色は kb_layout.MATS の段だけを使う（色数は増やさない）。1 字 = 1 画素。'.' は下地のまま、' ' は透明（布の裂け目）。"""
from mobkit import face_wh, hsh

BN = ['#4a3f3c', '#6e6256', '#9a8c76', '#c8b99b', '#ece0c4', '#fff6dc']
DK = ['#1d1618', '#2e2322', '#463631', '#614b3f']
RB = ['#07080f', '#0e1020', '#171b32', '#232a47']
CR = ['#2a0a10', '#4a121a', '#721c22']
GL = ['#b01c16', '#ee4a28', '#ffc890']
FI = {'north': 0, 'south': 1, 'east': 2, 'west': 3, 'up': 4, 'down': 5}


def _put(g, x, y, ch):
    if 0 <= y < len(g) and 0 <= x < len(g[0]):
        g[y][x] = ch


def _grid(b, face):
    w, h = face_wh(b, 1)[FI[face]]
    return [['.'] * w for _ in range(h)], w, h


def _set(b, face, g, pal, glow=''):
    b.art[face] = (([''.join(r) for r in g]), pal, glow)


def cloth(b, face, seed):
    """黒い布の帯: 縫い目の破線・紅の紐の筋・裾の裂け（透明）と擦れ"""
    g, w, h = _grid(b, face)
    pal = {'a': RB[3], 'b': RB[0], 'c': CR[1], 'd': CR[2], 'e': BN[1]}
    for y in range(1, h - 3):
        if (y // 2) % 2 == 0:
            _put(g, 0, y, 'a')
            _put(g, w - 1, y, 'a')
    x = int(hsh(seed, 0, 0) * w)
    for y in range(2, h - 2):  # 縦の紅い筋（ところどころ切れる）
        if hsh(seed + 1, y, 0) > 0.28:
            _put(g, x, y, 'c')
    for i in range(3):
        _put(g, int(hsh(seed + 2, i, 0) * w), 1 + int(hsh(seed + 3, i, 0) * (h - 4)), 'b')
    for x2 in range(w):  # 裾のぎざぎざ（透明）
        cut = int(hsh(seed + 4, x2, 0) * 4)
        for y in range(h - cut, h):
            g[y][x2] = ' '
    _put(g, int(hsh(seed + 5, 0, 0) * w), h - 5, 'e')
    _set(b, face, g, pal)


def pleat(b, face, seed, red=False):
    """衣の板（12/04）: 左の縁 1 列を明るい布、右の縁 1 列を影（ひだ）。裾は透明のぎざぎざ。red の板だけ紅の縫い目 1 本"""
    g, w, h = _grid(b, face)
    pal = {'a': RB[3], 'b': RB[0], 'c': CR[2]}
    for y in range(h):
        _put(g, 0, y, 'a')
        _put(g, w - 1, y, 'b')
    if red and w >= 4:
        x = w // 2
        for y in range(2, h - 3):
            if (y // 3) % 2 == 0:
                _put(g, x, y, 'c')
    for x2 in range(w):  # 裾のぎざぎざ（裾は面の下側 = 行の大きい側）
        cut = int(hsh(seed + 4, x2, 0) * 3)
        for y in range(h - cut, h):
            g[y][x2] = ' '
    _set(b, face, g, pal)


def vert(b, face, seed):
    """椎骨: 縦の割れと欠け、真ん中の暗い溝"""
    g, w, h = _grid(b, face)
    pal = {'k': DK[1], 'm': DK[2], 'l': BN[4], 'n': BN[1]}
    cx = int(hsh(seed, 0, 0) * max(1, w - 2)) + 1
    for y in range(h):
        if hsh(seed + 1, y, 0) > 0.35:
            _put(g, cx, y, 'k')
        if y == h // 2:
            _put(g, cx + 1, y, 'm')
    _put(g, 0, h - 1, 'n')
    _put(g, w - 1, 0, 'l')
    _set(b, face, g, pal)


def rib(b, face, seed):
    """肋・扇の骨: 長い面の真ん中に細い溝、端に欠け"""
    g, w, h = _grid(b, face)
    pal = {'k': BN[2], 'l': BN[4], 'n': BN[1]}
    if w >= 2 and h >= 4:
        cx = w // 2
        for y in range(1, h - 1):  # 溝は中間の骨色で薄く（暗い色だと細い骨が縞に見えた）
            if (y + seed) % 6 not in (0, 1):
                _put(g, cx, y, 'k')
        _put(g, 0, int(hsh(seed, 1, 1) * h), 'n')
        _put(g, w - 1, int(hsh(seed, 2, 2) * h), 'l')
    _set(b, face, g, pal)


def skull_front(b, face, seed):
    """頭蓋骨の正面: 縫合線（ぎざぎざ）・割れ・割れ目の赤い光"""
    g, w, h = _grid(b, face)
    pal = {'k': DK[1], 'm': DK[2], 'g': GL[0], 'G': GL[1], 'l': BN[5], 'n': BN[2]}
    x = w // 2
    for y in range(0, h):  # 額から鼻へ割れ
        _put(g, x, y, 'k' if y % 3 else 'm')
        x += 1 if hsh(seed, y, 0) > 0.55 else (-1 if hsh(seed, y, 1) > 0.7 else 0)
        x = max(1, min(w - 2, x))
    for i in range(3):
        _put(g, x, h - 2 - i, 'g' if i != 1 else 'G')
    for xx in range(1, w - 1, 3):  # 上の縫合線
        _put(g, xx, 1, 'k')
        _put(g, xx + 1, 2, 'k')
    for i in range(5):
        _put(g, int(hsh(seed + 3, i, 0) * w), int(hsh(seed + 4, i, 0) * h), 'l' if i % 2 else 'n')
    _set(b, face, g, pal, 'gG')


def palm(b, face, seed):
    """手の甲・掌: 骨の継ぎ目の格子と割れ"""
    g, w, h = _grid(b, face)
    pal = {'k': DK[1], 'm': DK[2], 'l': BN[4], 'n': BN[1], 'g': GL[0]}
    for y in range(h):
        for x in range(w):
            if y in (h // 3, 2 * h // 3) and x % 3 != 2:
                g[y][x] = 'k'
            if x in (w // 3, 2 * w // 3) and y % 4 != 3:
                g[y][x] = 'k'
    x = 1 + seed % max(1, w - 3)
    for y in range(h):
        if hsh(seed, y, 0) > 0.4:
            _put(g, x, y, 'm')
            x += 1 if hsh(seed + 1, y, 0) > 0.6 else 0
    _put(g, int(hsh(seed + 2, 0, 0) * w), int(hsh(seed + 3, 0, 0) * h), 'g')
    _set(b, face, g, pal, 'g')


def hub(b, face, seed):
    """扇の台（背）: 放射状の溝と光る目の縁"""
    g, w, h = _grid(b, face)
    pal = {'k': DK[1], 'm': DK[2], 'l': BN[4], 'g': GL[0], 'G': GL[1]}
    cx, cy = (w - 1) / 2, (h - 1) / 2
    for y in range(h):
        for x in range(w):
            dx, dy = x - cx, y - cy
            if abs(abs(dx) - abs(dy)) < 0.6 or abs(dx) < 0.4 or abs(dy) < 0.4:
                if hsh(seed, x, y) > 0.25:
                    g[y][x] = 'k'
    _put(g, int(cx), int(cy), 'G')
    _set(b, face, g, pal, 'G')


def plate(b, face, seed):
    """肩甲・鎖骨: 紅の縁取りの帯と鋲"""
    g, w, h = _grid(b, face)
    pal = {'r': CR[1], 'R': CR[2], 'k': DK[0], 'l': BN[3]}
    for x in range(w):
        _put(g, x, h - 1, 'r')
        if x % 3 == 1:
            _put(g, x, h - 1, 'R')
    for x in range(1, w - 1, 4):
        _put(g, x, 1, 'l')
    x = int(hsh(seed, 0, 0) * w)
    for y in range(h - 1):
        if hsh(seed + 1, y, 0) > 0.4:
            _put(g, x, y, 'k')
    _set(b, face, g, pal)


def coil(b, face, seed):
    """台座の渦: 横の割れと骨粉の溜まり"""
    g, w, h = _grid(b, face)
    pal = {'k': DK[0], 'm': DK[2], 'l': BN[4], 'n': BN[2]}
    for x in range(w):
        if hsh(seed, x, 0) > 0.3:
            _put(g, x, h // 2, 'k')
    for i in range(max(2, w // 6)):
        _put(g, int(hsh(seed + 1, i, 0) * w), int(hsh(seed + 2, i, 0) * h), 'l' if i % 2 else 'n')
    for i in range(max(2, w // 8)):
        _put(g, int(hsh(seed + 3, i, 0) * w), h - 1, 'm')
    _set(b, face, g, pal)


def shell(b, face):
    """核を包む透ける殻: 面は透明（' '）、縁だけ骨色の線、左上に光の筋 2 画素（光源は左上）。中の灯が透けて見える"""
    g, w, h = _grid(b, face)
    pal = {'a': BN[2], 'b': BN[4]}
    for y in range(h):
        for x in range(w):
            edge = x in (0, w - 1) or y in (0, h - 1)
            g[y][x] = 'a' if edge else ' '
    for (x, y) in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)):
        _put(g, x, y, 'b')
    for k in range(2):
        _put(g, 1 + k, 2 - k if h > 3 else 1, 'b')
    _set(b, face, g, pal)


def wear(b, ramp, seed):
    """どの面にも、擦れ（明）と煤（暗）の 1 画素の点を薄く散らす（すでに絵のある面は飛ばす）"""
    for fi, f in enumerate(('north', 'south', 'east', 'west', 'up', 'down')):
        if f in b.art:
            continue
        w, h = face_wh(b, 1)[fi]
        if w * h < 10:
            continue
        g = [['.'] * w for _ in range(h)]
        n = 0
        for y in range(h):
            for x in range(w):
                v = hsh(seed + fi * 13, x, y)
                if v < 0.05:
                    g[y][x] = 'd'
                    n += 1
                elif v > 0.965:
                    g[y][x] = 'l'
                    n += 1
        if n:
            b.art[f] = ([''.join(r) for r in g], {'d': ramp[1], 'l': ramp[-2]}, '')


def decorate(boxes):
    for i, b in enumerate(boxes):
        n = b.name
        if n.startswith(('rb_robe', 'dk_robe')):
            for f in ('north', 'south'):
                pleat(b, f, 11 + i, red=n.startswith('rb_robe') and i % 4 == 0)
        elif n.startswith(('rb_clothF', 'rb_clothB')):
            for f in ('north', 'south'):
                cloth(b, f, 11 + i)
        elif n == 'cs_shell':
            for f in ('north', 'south', 'east', 'west', 'up', 'down'):
                shell(b, f)
        elif n.startswith('bn_vert'):
            for f in ('north', 'south', 'east', 'west'):
                vert(b, f, 31 + i)
        elif '_rib' in n and n[:2] in ('bn', 'dk') and False:  # 12/04 檻の肋: 溝と欠け
            for f in ('north', 'south', 'east', 'west'):
                rib(b, f, 3 + i)
        elif n.startswith('bn_fan'):  # 暗い根元の節に明るい欠けを置くと散らかったので骨色の節だけ
            for f in ('north', 'south'):
                rib(b, f, 5 + i)
        elif n == 'bn_cranium':
            skull_front(b, 'north', 7)
            skull_front(b, 'up', 19)
        elif n == 'bn_snout':
            skull_front(b, 'north', 3)
        elif n.startswith('bn_palm') or n.startswith('dk_knuckle'):
            for f in ('north', 'south'):
                palm(b, f, 9 + i)
        elif n == 'bn_hubB':
            hub(b, 'south', 5)
            hub(b, 'north', 6)
        elif n.startswith('dk_blade') or n.startswith('bn_clav'):
            for f in ('north', 'south'):
                plate(b, f, 13 + i)
        elif n.startswith('dk_core'):
            for f in ('north', 'south', 'east', 'west'):
                coil(b, f, 17 + i)
    # 12/04: wear()（1 画素の点の散らし）はノイズに見えるので使わない
