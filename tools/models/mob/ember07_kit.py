# -*- coding: utf-8 -*-
"""組 ember07（lava_wyrm・lord_ash・ox_smith）の小さな道具（12/02、手順 1）。
zseg: a から b へ伸びる角材を、X（上下の傾き）と Y（左右の向き）だけで回して置く。断面は転がらない（上の面はいつも上）。
  mobkit.seg は Z に沿って上がる角材だと断面が転がるので、とぐろ・首・火ばさみなどはこちらを使う。
geo_pt: geo の座標の点を箱の回し方（Blockbench と同じ直し）で回した先。zseg の確かめに使う。
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, face_wh  # noqa: E402
from geo_preview import rot_about, bb_rot, bb_piv  # noqa: E402


def geo_pt(p, rot, pivot):
    q = rot_about([-p[0], p[1], p[2]], bb_rot(rot), bb_piv(pivot))
    return [-q[0], q[1], q[2]]


def zseg(name, bone, a, b, h, w, mat, ext0=0.0, ext1=0.0, **kw):
    """a→b の角材。断面は高さ h・幅 w。ext0/ext1 で両端を延ばす（継ぎ目を沈める）"""
    dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
    ln = math.sqrt(dx * dx + dy * dy + dz * dz)
    rx = math.degrees(math.asin(max(-1, min(1, dy / ln))))
    ry = math.degrees(math.atan2(dx, dz))
    frm = [a[0] - w / 2, a[1] - h / 2, a[2] - ext0]
    to = [a[0] + w / 2, a[1] + h / 2, a[2] + ln + ext1]
    return Box(name, bone, frm, to, mat, rot=[rx, ry, 0], pivot=list(a), **kw)


FI = {f: i for i, f in enumerate(('north', 'south', 'east', 'west', 'up', 'down'))}


def fit(box, face, lines, pal, glow='', ppu=2, flip=False):
    """絵を面の画素の大きさへ近い画素で引き伸ばして box.art[face] に入れる（flip で左右を返す）。box を返す"""
    w, h = face_wh(box, ppu)[FI[face]]
    src = [ln[::-1] for ln in lines] if flip else lines
    out = [''.join(src[int(y * len(src) / h)][int(x * len(src[0]) / w)] for x in range(w)) for y in range(h)]
    box.art[face] = (out, pal, glow)
    return box


def both(box, face, lines, pal, glow='', ppu=2):
    """向かい合う面（east/west・north/south）の両方へ。もう一方は左右を返す"""
    opp = {'east': 'west', 'west': 'east', 'north': 'south', 'south': 'north'}[face]
    fit(box, face, lines, pal, glow, ppu)
    return fit(box, opp, lines, pal, glow, ppu, flip=True)


def _selftest():
    for a, b in (((0, 0, 0), (10, 0, 0)), ((1, 2, 3), (-5, 9, -8)), ((4, 8, -3), (4, 30, -9)), ((0, 5, 0), (-3, 2, 12))):
        bx = zseg('t', 'x', a, b, 2, 2, 'm')
        tip = geo_pt([a[0], a[1], a[2] + math.dist(a, b)], bx.rot, bx.pivot)
        assert all(abs(tip[i] - b[i]) < 1e-6 for i in range(3)), (a, b, tip)
        up = geo_pt([a[0], a[1] + 1, a[2]], bx.rot, bx.pivot)
        assert abs(up[0] - a[0]) < 1e-6 or abs(b[1] - a[1]) > 0, (a, b, up)


_selftest()
