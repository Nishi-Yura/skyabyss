# -*- coding: utf-8 -*-
"""灰の王の「手描きの画素」の仕上げ（胴の模様と、全体の擦れ・煤）。ka_rebuild.make が箱を組んだあとに通す。
色は MATS の段と灰の素材 as の段だけを使う（色数は増やさない）。1 字 = 1 画素。"""
from mobkit import face_wh, hsh

SK = ['#100c14', '#1b1417', '#2a1e1d', '#3d2c27', '#573e33']
IR = ['#0a0c16', '#151a2a', '#222a40', '#34415c', '#4f607f']
RS = ['#34101a', '#5c2619', '#8d4a26', '#c27a3c']
AS = ['#2c2a33', '#4d4749', '#7c706d', '#aa9b92']
FI = {'north': 0, 'south': 1, 'east': 2, 'west': 3, 'up': 4, 'down': 5}


def _put(g, x, y, ch):
    if 0 <= y < len(g) and 0 <= x < len(g[0]):
        g[y][x] = ch


def _grid(b, face):
    w, h = face_wh(b, 1)[FI[face]]
    return [['.'] * w for _ in range(h)], w, h


def _set(b, face, g, pal):
    b.art[face] = ([''.join(r) for r in g], pal, '')


def robe(b, face, seed):
    g, w, h = _grid(b, face)
    pal = {'3': SK[3], '0': SK[0], '1': SK[1], 'r': RS[1], 'e': RS[2], 'a': AS[1], 'A': AS[2]}
    c = (w - 1) / 2
    for y in range(h - 4):
        for x in range(w):
            if (y + int(abs(x - c))) % 5 == 0 and hsh(seed, x, y) > 0.18:  # 切れ目のあるＶ字の縫い
                g[y][x] = '3'
    for y in range(h - 4, h):  # 裾の煤
        for x in range(w):
            if hsh(seed + 1, x, y) < 0.55:
                g[y][x] = '0' if y > h - 3 else '1'
    x = 2 + seed % 3  # 上から垂れる裂け目（錆の暗い赤）
    for y in range(1, 9):
        _put(g, x, y, 'r')
        x += 1 if hsh(seed + 2, y, 0) > 0.55 else 0
        if hsh(seed + 3, y, 0) > 0.7:
            _put(g, x - 1, y, 'r')
    for i in range(4):  # 残り火の点
        _put(g, int(hsh(seed + 4, i, 0) * w), int(hsh(seed + 5, i, 0) * (h - 5)), 'e')
    for i in range(7):  # 灰の溜まり
        _put(g, int(hsh(seed + 6, i, 0) * w), h - 1 - int(hsh(seed + 7, i, 0) * 4), 'a' if i % 3 else 'A')
    _set(b, face, g, pal)


def waist(b, face, seed):
    g, w, h = _grid(b, face)
    pal = {'3': SK[3], '0': SK[0], 'e': RS[2]}
    for y in range(1, h, 3):  # 縫い目の帯（破線）
        for x in range(w):
            if x % 4 != 3:
                g[y][x] = '3'
    for i in range(2):
        _put(g, int(hsh(seed, i, 0) * w), int(hsh(seed + 1, i, 0) * h), '0')
    _put(g, int(hsh(seed + 2, 0, 0) * w), int(hsh(seed + 3, 0, 0) * h), 'e')
    _set(b, face, g, pal)


def plate(b, face, seed, seams, rows=None):
    g, w, h = _grid(b, face)
    pal = {'0': IR[0], '4': IR[4], '3': IR[3], 'r': RS[1], 'e': RS[3], 'a': AS[1]}
    for sx in seams:  # 縦の継ぎ目と、その上下の鋲
        for y in range(1, h - 1):
            _put(g, sx, y, '0')
        _put(g, sx - 1, 1, '4')
        _put(g, sx + 1, h - 2, '4')
    for sy in (rows or []):  # 横の彫り線
        for x in range(1, w - 1):
            if g[sy][x] == '.':
                g[sy][x] = '0'
    for cx in (1, w - 2):
        _put(g, cx, 1, '4')
        _put(g, cx, h - 2, '4')
    x, y = int(hsh(seed, 0, 0) * (w - 4)) + 1, 1  # ひび（暗い赤）と、そこへ溜まった灰
    for i in range(min(5, h - 1)):
        _put(g, x, y + i, 'r')
        x += 1 if hsh(seed + 1, i, 0) > 0.5 else -1
    _put(g, x, y + 5, 'e')
    for i in range(3):
        _put(g, int(hsh(seed + 2, i, 0) * w), h - 1, 'a')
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
            b.art[f] = ([''.join(r) for r in g], {'d': ramp[1], 'l': ramp[3]}, '')


def decorate(boxes):
    byname = {b.name: b for b in boxes}
    if 'sk_robeF' in byname:
        robe(byname['sk_robeF'], 'north', 11)
    if 'sk_robeB' in byname:
        robe(byname['sk_robeB'], 'south', 23)
    for nm, f in (('sk_waist', 'north'), ('sk_waist', 'south')):
        if nm in byname:
            waist(byname[nm], f, 5 if f == 'north' else 9)
    if 'ir_chest' in byname:
        plate(byname['ir_chest'], 'north', 31, [3, 12], [4])
    if 'ir_packA' in byname:
        plate(byname['ir_packA'], 'south', 41, [3, 8], [3])
    for i, b in enumerate(boxes):
        r = {'ir': IR, 'sk': SK, 'rs': RS}.get(b.name[:2])
        if r:
            wear(b, r, 100 + i)
