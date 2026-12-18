# -*- coding: utf-8 -*-
"""雷の王の「手描きの画素」（Wynncraft の石肌に当たる、鉄板の継ぎ目・リベット・擦れ・緑青の垂れ）。kt_rebuild.make が箱を組んだあとに通す。
色は kt_layout.MATS の段だけ（色数は増えない）。1 字 = 1 画素、'.' は下地のまま。"""
from mobkit import face_wh, hsh

IR = ['#0f1220', '#1b2034', '#2b3350', '#434f74', '#62739c']
CU = ['#4a2418', '#7a3f26', '#b0693c', '#e0a06a']
VD = ['#1f4a46', '#34766b', '#5fa898']
FI = {'north': 0, 'south': 1, 'east': 2, 'west': 3, 'up': 4, 'down': 5}


def _put(g, x, y, ch):
    if 0 <= y < len(g) and 0 <= x < len(g[0]):
        g[y][x] = ch


def _grid(b, face):
    w, h = face_wh(b, 1)[FI[face]]
    return [['.'] * w for _ in range(h)], w, h


def plates(b, face, seed, cw=7, ch=6, rivets=True, drip=True, top=True):
    k = int(hsh(seed, 99, 99) * 3)
    if ch < 30:
        cw, ch = ((cw, ch), (cw + 4, ch + 3), (cw + 7, ch + 5))[k]
    """面を、半分ずつずらした不揃いの鉄板に割る。継ぎ目 = 暗い線、板の上と左の縁 = 明るい線、隅にリベット、下に緑青の垂れ、擦れ 1〜2 本"""
    g, w, h = _grid(b, face)
    if w < 5 or h < 5:
        return
    pal = {'s': IR[0], 'l': IR[3], 'h': IR[4], 'r': CU[2], 'v': VD[1], 'w': VD[2], 'k': IR[1], 't': CU[1], 'u': CU[0]}
    riv = []
    row = 0
    y = 0
    while y < h:
        rh = ch + int(hsh(seed, row, 1) * 3) - 1
        off = int(hsh(seed, row, 2) * cw)
        x = -off
        col = 0
        while x < w:
            cwid = cw + int(hsh(seed, row * 31 + col, 3) * 4) - 1
            # 継ぎ目（板の右と下）
            for yy in range(max(0, y), min(h, y + rh)):
                _put(g, x + cwid - 1, yy, 's')
            for xx in range(max(0, x), min(w, x + cwid)):
                _put(g, xx, y + rh - 1, 's')
            # 明るい縁（上と左）
            for xx in range(max(0, x + 1), min(w, x + cwid - 1)):
                if top:
                    _put(g, xx, y, 'l')
            for yy in range(max(0, y + 1), min(h, y + rh - 1)):
                _put(g, x, yy, 'l')
            if rivets and cwid >= 6 and rh >= 5 and hsh(seed, row * 17 + col, 4) > 0.45:
                _put(g, x + 2, y + 2, 'r')
                riv.append((x + 2, y + 2))
            # 板ごとの欠け（明るい 1 画素）
            if hsh(seed, row * 13 + col, 5) > 0.7:
                _put(g, x + 1 + int(hsh(seed, col, row) * (cwid - 3)), y + 1 + int(hsh(seed, row, col) * (rh - 3)), 'h')
            x += cwid
            col += 1
        y += rh
        row += 1
    # 錆の筋: リベットの下へ赤銅の細い筋が垂れる（面ごとに本数が違う）
    for (rx, ry) in riv:
        if hsh(seed + 21, rx, ry) > 0.5:
            for i in range(1, 3 + int(hsh(seed + 22, rx, ry) * 4)):
                _put(g, rx, ry + i, 't' if i < 3 else 'u')
    # 煤の斑（暗い 3×2）と、板をまたぐ大きなひび 1 本
    for n in range(int(hsh(seed + 23, 0, 0) * 3)):
        sx, sy = int(hsh(seed + 24, n, 0) * max(1, w - 3)), int(hsh(seed + 25, n, 0) * max(1, h - 2))
        for dx in range(3):
            for dy in range(2):
                if g[min(h - 1, sy + dy)][min(w - 1, sx + dx)] == '.':
                    _put(g, sx + dx, sy + dy, 'k')
    if hsh(seed + 26, 0, 0) > 0.35 and h >= 8:
        cx = int(hsh(seed + 27, 0, 0) * w)
        for i in range(0, h - 1):
            _put(g, cx, i, 's')
            _put(g, cx + 1, i, 'h') if i % 3 == 0 else None
            r = hsh(seed + 28, i, 0)
            cx += 1 if r > 0.7 else (-1 if r < 0.25 else 0)
            cx = max(0, min(w - 1, cx))
    # 擦れ: 斜めの細い明るい線を 1〜2 本
    for n in range(1 + (w * h > 150)):
        sx = int(hsh(seed + 5, n, 0) * w)
        sy = int(hsh(seed + 6, n, 0) * h)
        for i in range(2 + int(hsh(seed + 7, n, 0) * 4)):
            _put(g, sx + i, sy + i // 2, 'h')
    # 緑青: 下の縁から 2〜4 画素、まばらに垂れる
    if drip and h >= 8:
        for x in range(1, w - 1):
            if hsh(seed + 9, x, 0) > 0.82:
                for i in range(2 + int(hsh(seed + 10, x, 0) * 3)):
                    _put(g, x, h - 2 - i, 'v' if i < 2 else 'w')
    b.art[face] = ([''.join(r) for r in g], pal, '')


def copper(b, face, seed):
    """赤銅の板: 細い縦の継ぎ目と鋲、緑青の斑"""
    g, w, h = _grid(b, face)
    if w < 4 or h < 3:
        return
    pal = {'s': CU[0], 'l': CU[3], 'v': VD[1], 'w': VD[2]}
    for x in range(3, w, 6):
        for y in range(h):
            _put(g, x, y, 's')
        _put(g, x + 1, 1, 'l')
    if h >= 4:
        for x in range(w):
            if hsh(seed, x, 0) > 0.86:
                _put(g, x, h - 1, 'v')
                _put(g, x, h - 2, 'w')
    b.art[face] = ([''.join(r) for r in g], pal, '')


def mail(b, face, seed):
    """外套: 鎖かたびら風の小さな鱗（3×2 の弧。段ごとに半分ずらす。明るい上辺・暗い下辺）"""
    g, w, h = _grid(b, face)
    if w < 4 or h < 4:
        return
    pal = {'a': IR[3], 'b': IR[1], 'c': IR[0], 'd': IR[4]}
    for y in range(0, h, 2):
        off = (y // 2 % 2) * 2
        for x in range(-off, w, 4):
            _put(g, x + 1, y, 'a')
            _put(g, x + 2, y, 'a')
            _put(g, x, y + 1, 'b')
            _put(g, x + 3, y + 1, 'b')
            if hsh(seed, x, y) > 0.9:
                _put(g, x + 1, y, 'd')
    for x in range(w):
        if hsh(seed + 3, x, 0) > 0.93:
            _put(g, x, h - 1, 'c')
    b.art[face] = ([''.join(r) for r in g], pal, '')


def flute(b, face, seed):
    """胴の縦板: 縦の溝（暗い線 + 隣の明るい線）、ときどき割れとリベットの列"""
    g, w, h = _grid(b, face)
    if w < 4 or h < 4:
        return
    pal = {'s': IR[0], 'l': IR[3], 'h': IR[4], 'r': CU[2], 't': CU[1], 'v': VD[1], 'w': VD[2]}
    for x in range(1, w, 3):
        for y in range(h):
            _put(g, x, y, 's')
            _put(g, x + 1, y, 'l')
    for y in range(2, h, 5):
        _put(g, w // 2, y, 'r')
        _put(g, w // 2, y + 1, 't')
    if hsh(seed, 5, 5) > 0.5:
        cx = int(hsh(seed, 6, 6) * w)
        for y in range(h):
            _put(g, cx, y, 'h')
            cx = max(0, min(w - 1, cx + (1 if hsh(seed + 1, y, 0) > 0.7 else (-1 if hsh(seed + 1, y, 0) < 0.2 else 0))))
    b.art[face] = ([''.join(r) for r in g], pal, '')


def patina(b, face, seed, n=2):
    """既にある絵の上に、緑青のかたまり（4×3 前後の不揃いな斑）を n 個重ねる"""
    if face not in b.art:
        g, w, h = _grid(b, face)
        pal = {}
    else:
        rows, pal, gl = b.art[face]
        g = [list(r) for r in rows]
        h = len(g)
        w = len(g[0]) if g else 0
    if w < 6 or h < 5:
        return
    pal = dict(pal)
    pal.update({'v': VD[1], 'w': VD[2], 'z': VD[0]})
    for k in range(n):
        bx = int(hsh(seed + 40, k, 0) * (w - 4))
        by = int(hsh(seed + 41, k, 0) * (h - 3))
        for dy in range(3):
            for dx in range(4):
                r = hsh(seed + 42, bx + dx, by + dy)
                if r > 0.3:
                    _put(g, bx + dx, by + dy, 'w' if (dx + dy) % 3 == 0 else ('v' if r > 0.6 else 'z'))
    b.art[face] = ([''.join(r) for r in g], pal, '')


def decorate(boxes):
    for i, b in enumerate(boxes):
        n = b.name
        if 'Oc' in n:
            continue
        if n.startswith('ir_robe'):
            for fc in ('north', 'south', 'east', 'west'):
                mail(b, fc, i * 7 + FI[fc])
        elif n.startswith('ir_torso') and 'S' in n:
            for fc in ('north', 'south'):
                flute(b, fc, i * 7 + FI[fc])
        elif n.startswith('ir_') and not n.startswith(('ir_ridge', 'ir_spine')):
            sides = ('north', 'south', 'east', 'west') + (('up',) if n.startswith(('ir_pauld', 'ir_palm', 'ir_cuff', 'ir_helm3', 'ir_shard')) else ())
            big = max(b.size()) >= 8
            for fc in sides:
                plates(b, fc, i * 7 + FI[fc], cw=8 if big else 6, ch=6 if big else 5)
                if n.startswith(('ir_pauld', 'ir_cuff', 'ir_shard')) and hsh(i, 1, 1) > 0.4:
                    patina(b, fc, i * 5 + FI[fc], n=1)
        elif n.startswith(('cu_hem', 'cu_band', 'cu_sash', 'cu_padRim', 'cu_knuckle', 'cu_wrist', 'cu_helmBand', 'cu_frame')):
            for fc in ('north', 'south'):
                copper(b, fc, i + FI[fc])
