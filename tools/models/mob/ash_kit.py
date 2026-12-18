# -*- coding: utf-8 -*-
"""灰の敵（ash_striker・ash_thrall・ash_smith）の設計ファイルが共に使う小さな道具（12/02、手順 1 の組 ember02）。
mobkit にない分だけ: 面の画素の大きさ・絵を式で描く・絵の大きさの確かめ・X か Y だけで回す角材。"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, face_wh  # noqa: E402

PPU = 2
FI = {'north': 0, 'south': 1, 'east': 2, 'west': 3, 'up': 4, 'down': 5}


def wh(b, face, ppu=PPU):
    """面の画素の大きさ (w, h)"""
    return face_wh(b, ppu)[FI[face]]


def draw(b, face, fn, pal=None, glow=''):
    """fn(x, y, w, h) -> 1 字（'.' は下地のまま）で面いっぱいの絵を作り、b.art へ入れる"""
    w, h = wh(b, face)
    b.art[face] = ([''.join(fn(x, y, w, h) for x in range(w)) for y in range(h)], pal, glow)
    return b


def draw2(b, faces, fn, pal, glow=''):
    for f in faces:
        draw(b, f, fn, pal, glow)
    return b


def check(boxes, mats, ppu=PPU):
    """art の行数・列数が面の大きさに合うか（透ける板は引き伸ばされるので除く）。合わないと黙って切られるため"""
    bad = []
    for b in boxes:
        if mats[b.mat].get('pat') == 'clear':
            continue
        for f, (lines, _, _) in b.art.items():
            w, h = wh(b, f, ppu)
            if len(lines) != h or any(len(ln) != w for ln in lines):
                bad.append(f'{b.name}.{f}: 絵 {len(lines[0]) if lines else 0}x{len(lines)} / 面 {w}x{h}')
    assert not bad, '絵の大きさが面と合わない:\n' + '\n'.join(bad)


def rod_x(name, bone, a, b, w, d, mat, **kw):
    """YZ の面の中で a から b へ伸びる角材（X だけで回す。断面は幅 w（X）・奥行き d）。
    箱の rot の X は + で上の端が -Z へ倒れる（+Z の端が上がる）"""
    dy, dz = b[1] - a[1], b[2] - a[2]
    ln = math.hypot(dy, dz)
    th = math.degrees(math.atan2(-dz, dy))
    return Box(name, bone, [a[0] - w / 2, a[1], a[2] - d / 2], [a[0] + w / 2, a[1] + ln, a[2] + d / 2], mat,
               rot=[round(th, 2), 0, 0], pivot=list(a), **kw)


def rod_z(name, bone, a, b, w, d, mat, **kw):
    """XY の面の中で a から b へ伸びる角材（Z だけで回す。断面は幅 w（Z）・厚さ d（X と Y の面に直角））。
    mobkit.seg と同じ回し方で、Z を含まないので断面は転がらない"""
    from mobkit import seg
    return seg(name, bone, [a[0], a[1], a[2]], [b[0], b[1], a[2]], d, w, mat, **kw)


def ramp(c0, c1, n=8):
    """2 色のあいだの 8 段"""
    h = lambda s: [int(s[i:i + 2], 16) for i in (1, 3, 5)]
    a, b = h(c0), h(c1)
    return ['#%02x%02x%02x' % tuple(int(a[k] + (b[k] - a[k]) * i / (n - 1)) for k in range(3)) for i in range(n)]
