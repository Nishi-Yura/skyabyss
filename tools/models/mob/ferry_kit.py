# -*- coding: utf-8 -*-
"""渡し守 3 人と灯守見習い（手順 1 の組 npc08）の設計ファイルが共に使う小さな道具（12/02）。
mobkit・ash_kit にない分だけ: 今の geo の骨の支点を読む・脇の絵の前後も返す鏡写し・2 色から素材を作る・
人の体の型（脚・袖・肘から手へ斜めの前腕・頭）。前は -Z。服・帽子・持ち物は各自の設計ファイルで書く。"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build  # noqa: E402
from ash_kit import ramp, rod_x, check  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
PPU = 2


def geo_path(name):
    return ROOT / f'src/main/resources/assets/skyabyss/geo/entity/{name}_lowpoly.geo.json'


def pivots(name):
    d = json.load(open(geo_path(name), encoding='utf-8'))
    return {b['name']: b.get('pivot', [0, 0, 0]) for b in d['minecraft:geometry'][0]['bones']}


def mir(b, name=None, bone=None):
    """mobkit.mirror は east/west の絵の前後を返さないので、ここで返す"""
    m = mirror(b, name, bone)
    for f in ('east', 'west'):
        if f in m.art:
            lines, pal, gl = m.art[f]
            m.art[f] = ([ln[::-1] for ln in lines], pal, gl)
    return m


SIDE = {'legL': 'legR', 'armL': 'armR', 'foreL': 'foreR', 'prop_l': 'prop_r'}


def pair(b):
    """左（+X）の箱とその鏡写し。名前の _l は _r に"""
    name = b.name[:-2] + '_r' if b.name.endswith('_l') else b.name + '_r'
    return [b, mir(b, name, SIDE.get(b.bone, b.bone))]


def mat(c0, c1, pat='plain', noise=0.4, **kw):
    m = {'ramp': ramp(c0, c1), 'pat': pat, 'noise': noise}
    m.update(kw)
    return m


def fill(b, face, lines, pal, glow=''):
    b.art[face] = (lines, pal, glow)
    return b


def grid(w, h, fn):
    """fn(x, y) -> 1 字 の w×h の絵"""
    return [''.join(fn(x, y) for x in range(w)) for y in range(h)]


def forearm(name, bone, elbow, hand, w, mat_, over=0.8):
    """肘（骨の支点）から手（受け口の支点）へ斜めの前腕。肘の側を少し上へ伸ばして袖に沈める"""
    ey, ez = elbow[1], elbow[2]
    hy, hz = hand[1], hand[2]
    ln = ((hy - ey) ** 2 + (hz - ez) ** 2) ** 0.5
    uy, uz = (ey - hy) / ln, (ez - hz) / ln
    x = (elbow[0] + hand[0]) / 2
    a = (x, ey + uy * over, ez + uz * over)
    return rod_x(name, bone, a, (x, hy, hz), w, w, mat_)


def save(name, boxes, mats, out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    check(boxes, mats)
    return build(boxes, mats, geo_path(name), out / f'{name}_F.geo.json', out / f'{name}_F.png', PPU,
                 f'geometry.{name}_lowpoly', glow_png=out / f'{name}_glow.png')
