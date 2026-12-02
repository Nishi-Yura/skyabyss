# -*- coding: utf-8 -*-
"""組 npc04（鐘見の里のオトメ・イワオ、骨垣の砦村のトウジ・セツ）の設計ファイルが共に使う小さな道具（12/02、手順 1）。
mobkit・ash_kit にない分だけ: 左右の対（east/west の絵の前後も返す）・面へ小さな絵を押す・走らせる口。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, seg, dbl  # noqa: E402,F401
from ash_kit import check, rod_x, wh, draw, ramp  # noqa: E402,F401

ROOT = Path(__file__).resolve().parents[3]
PPU = 2
_SIDE = {'legL': 'legR', 'armL': 'armR', 'foreL': 'foreR', 'prop_l': 'prop_r'}
_SIDE.update({v: k for k, v in list(_SIDE.items())})


def bones(name):
    return ROOT / f'src/main/resources/assets/skyabyss/geo/entity/{name}_lowpoly.geo.json'


def mir(b, name=None, bone=None):
    """左右の対。骨も L/R を入れ替え、mobkit.mirror が返さない east/west の絵の前後も返す"""
    if name is None:
        name = b.name[:-2] + '_r' if b.name.endswith('_l') else b.name + '_m'
    m = mirror(b, name, bone or _SIDE.get(b.bone, b.bone))
    for f in ('east', 'west'):
        if f in m.art:
            lines, pal, gl = m.art[f]
            m.art[f] = ([ln[::-1] for ln in lines], pal, gl)
    return m


def pairs(boxes, names):
    """names の箱の左右の写しを後ろへ足す"""
    out = list(boxes)
    for b in boxes:
        if b.name in names:
            out.append(mir(b))
    return out


def stamp(b, face, lines, pal, x0=None, y0=None, glow='', base=None):
    """面の (x0, y0) へ小さな絵を押す（None なら真ん中）。base があればその上に重ねる"""
    w, h = wh(b, face)
    if face in b.art and base is None:
        base = b.art[face][0]
        pal = {**b.art[face][1], **pal}
        glow = b.art[face][2] + glow
    grid = [list(r) for r in (base or ['.' * w] * h)]
    lw, lh = max(len(r) for r in lines), len(lines)
    x0 = (w - lw) // 2 if x0 is None else x0
    y0 = (h - lh) // 2 if y0 is None else y0
    for yy, r in enumerate(lines):
        for xx, c in enumerate(r):
            if c != '.' and 0 <= x0 + xx < w and 0 <= y0 + yy < h:
                grid[y0 + yy][x0 + xx] = c
    b.art[face] = ([''.join(r) for r in grid], pal, glow)
    return b


def run(name, boxes, mats):
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    check(boxes, mats)
    r = build(boxes, mats, bones(name), out / f'{name}_F.geo.json', out / f'{name}_F.png', PPU,
              f'geometry.{name}_lowpoly', glow_png=out / f'{name}_glow.png')
    print(r)
