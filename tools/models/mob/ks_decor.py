# -*- coding: utf-8 -*-
"""塩の王の「手描きの画素」の仕上げ（塩のひび・層・欠け・金の縫い目）。ks_rebuild.make が箱を組んだあとに通す。
色は ks_layout.MATS の段だけ（色数は増えない）。1 字 = 1 画素、'.' は下地のまま。"""
from mobkit import face_wh, hsh

SL = ['#565c80', '#8186aa', '#adb1cc', '#d3d6e6', '#eef0f7']
GY = ['#272c4a', '#3a4166', '#4f577f']
AC = ['#6b4f22', '#a07a30', '#d4ac52']
CL = ['#2c6074', '#3f8590', '#5aa9a6', '#84cabf', '#b0e6d8']
FI = {'north': 0, 'south': 1, 'east': 2, 'west': 3, 'up': 4, 'down': 5}


def _put(g, x, y, ch):
    if 0 <= y < len(g) and 0 <= x < len(g[0]):
        g[y][x] = ch


def _grid(b, face):
    w, h = face_wh(b, 1)[FI[face]]
    return [['.'] * w for _ in range(h)], w, h


def _set(b, face, g, pal):
    b.art[face] = ([''.join(r) for r in g], pal, '')


def crack(g, w, h, x, y, seed, ch, n=None, down=True):
    """上（または下）から割れ目が 1 本、ときどき横へずれる"""
    n = n or h
    for i in range(n):
        _put(g, x, y, ch)
        y += 1 if down else -1
        r = hsh(seed, i, 7)
        x += 1 if r > .72 else (-1 if r < .2 else 0)
        x = max(0, min(w - 1, x))
        if not 0 <= y < h:
            break


def robe(b, face, seed):
    """法衣: 塩の層の薄い横線・割れ 1 本・白い欠け"""
    g, w, h = _grid(b, face)
    pal = {'a': SL[1], 'b': SL[3], 'c': SL[0], 'd': SL[4]}
    for y in range(3, h - 1, 6):  # 塩の層: まばらな横の線（点でなく線）
        x0 = int(hsh(seed, y, 0) * w * .5)
        for x in range(x0, min(w, x0 + max(3, w // 2))):
            _put(g, x, y, 'a')
    if h >= 8:
        crack(g, w, h, int(hsh(seed + 1, 0, 0) * w), 0, seed + 2, 'c', n=h // 2)
    for i in range(1):
        _put(g, int(hsh(seed + 3, i, 0) * w), int(hsh(seed + 4, i, 0) * h), 'd')
    _set(b, face, g, pal)


def face(b, fc, seed):
    """顔の正面: 左の大きな目から割れ目が走る・右頬に短い割れ・層"""
    g, w, h = _grid(b, fc)
    pal = {'a': SL[1], 'c': SL[0], 'd': SL[4], 'k': GY[0]}
    crack(g, w, h, w - 2, 0, seed + 5, 'k', n=h - 2)
    crack(g, w, h, 0, h - 2, seed + 6, 'c', n=3, down=False)
    for i in range(1):
        _put(g, int(hsh(seed + 3, i, 0) * w), int(hsh(seed + 4, i, 0) * h), 'd')
    _set(b, fc, g, pal)


def gold(b, fc, seed):
    """金の帯: 縫い目の破線"""
    g, w, h = _grid(b, fc)
    pal = {'a': AC[0], 'b': AC[2]}
    for x in range(w):
        _put(g, x, h // 2, 'a' if x % 2 == 0 else 'b')
    _set(b, fc, g, pal)


def crystal(b, fc, seed):
    """晶: 細い縦の明るい筋"""
    g, w, h = _grid(b, fc)
    if w < 3 or h < 4:
        return
    pal = {'l': '#b4f8ee', 'd': CL[1]}  # 芯の光る筋（光の段 gl の 2 番目。発光に回す）
    for y in range(1, h - 1):
        if y % 4 != 3:
            _put(g, w // 2, y, 'l')
    _put(g, 0, h - 1, 'd')
    b.art[fc] = ([''.join(r) for r in g], pal, 'l')


def decorate(boxes):
    for i, b in enumerate(boxes):
        n = b.name
        if n.startswith('sl_robe') or n in ('sl_torso', 'sl_collar') or n.startswith('sl_pad'):
            for fc in ('north', 'south', 'east', 'west'):
                robe(b, fc, i * 7 + FI[fc])
        elif n == 'sl_face':
            face(b, 'north', 11)
            robe(b, 'east', 12)
            robe(b, 'west', 13)
        elif n.startswith(('ac_band', 'ac_sash', 'ac_wrist', 'ac_hemF')):
            for fc in ('north', 'south'):
                gold(b, fc, i)
        elif n.startswith('cl_') and ('ring' in n or 'shCry' in n or 'bk' in n) and n[-1] in '01' and n[-2] != 'f':
            for fc in ('north', 'south', 'east', 'west'):
                crystal(b, fc, i + FI[fc])
