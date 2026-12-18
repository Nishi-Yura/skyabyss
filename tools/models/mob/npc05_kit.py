# -*- coding: utf-8 -*-
"""組 npc05（野営の旅人 3 人と雷を怖がる子）の設計ファイルが共に使う小さな道具（12/02、手順 1）。
mobkit・ash_kit にない分だけ: 脇の絵も返す左右の写し・2 色の素材・人の体の土台（前は -Z、プレイヤーと同じ割り）・作る口。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build  # noqa: E402
from ash_kit import check, ramp, rod_x, draw  # noqa: E402,F401

ROOT = Path(__file__).resolve().parents[3]
PPU = 2
SIDE = {'legL': 'legR', 'armL': 'armR', 'foreL': 'foreR', 'prop_l': 'prop_r'}


def mir(b, name=None, bone=None):
    """mobkit.mirror は east/west の絵の前後を返さないので、ここで返す。名前 *_l → *_r、骨も左右を替える"""
    nm = name or (b.name[:-2] + '_r' if b.name.endswith('_l') else b.name + '_m')
    m = mirror(b, nm, bone or SIDE.get(b.bone, b.bone))
    for f in ('east', 'west'):
        if f in m.art:
            lines, pal, gl = m.art[f]
            m.art[f] = ([ln[::-1] for ln in lines], pal, gl)
    return m


def pair(*bs):
    out = []
    for b in bs:
        out += [b, mir(b)]
    return out


def mat(c0, c1, pat='cloth', noise=0.3, **kw):
    d = {'ramp': ramp(c0, c1), 'pat': pat, 'noise': noise}
    d.update(kw)
    return d


def grid(lines, w, h):
    """1 字 = 1 画素の絵の大きさを確かめて返す"""
    assert len(lines) == h and all(len(x) == w for x in lines), [len(lines)] + [len(x) for x in lines]
    return lines


def make(name, boxes, mats, out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    check(boxes, mats)
    bones = ROOT / f'src/main/resources/assets/skyabyss/geo/entity/{name}_lowpoly.geo.json'
    r = build(boxes, mats, bones, out / f'{name}_F.geo.json', out / f'{name}_F.png', PPU,
              f'geometry.{name}_lowpoly', glow_png=out / f'{name}_glow.png')
    print(r)
