# -*- coding: utf-8 -*-
"""組 npc07（漁師・矢羽師・狩人・薬草摘み）の設計ファイルが共に使う小さな道具（12/02、手順 1）。
mobkit にない分だけ: east/west の絵の前後も返す写し・左右の対を足す・顔の絵の大きさの確かめ・書き出し。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build  # noqa: E402
from ash_kit import check, ramp  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
PPU = 2
LR = {'legL': 'legR', 'armL': 'armR', 'foreL': 'foreR', 'prop_l': 'prop_r'}


def mir(b, name=None, bone=None):
    """mobkit.mirror は east/west の絵の前後を返さないので、ここで返す"""
    m = mirror(b, name or (b.name[:-2] + '_r' if b.name.endswith('_l') else b.name + '_m'), bone or LR.get(b.bone, b.bone))
    for f in ('east', 'west'):
        if f in m.art:
            lines, pal, gl = m.art[f]
            m.art[f] = ([ln[::-1] for ln in lines], pal, gl)
    return m


def pair(boxes):
    """名前が _l で終わる箱に右の写しを足す"""
    out = []
    for b in boxes:
        out.append(b)
        if b.name.endswith('_l'):
            out.append(mir(b))
    return out


def mat(c0, c1, pat='cloth', noise=0.4, **kw):
    d = {'ramp': ramp(c0, c1), 'pat': pat, 'noise': noise}
    d.update(kw)
    return d


def face(rows, pal, glow=''):
    assert len(rows) == 16 and all(len(r) == 16 for r in rows), [len(r) for r in rows]
    return (rows, pal, glow)


def write(name, boxes, mats, argv):
    out = Path(argv[1])
    out.mkdir(parents=True, exist_ok=True)
    check(boxes, mats)
    bones = ROOT / f'src/main/resources/assets/skyabyss/geo/entity/{name}_lowpoly.geo.json'
    r = build(boxes, mats, bones, out / f'{name}_F.geo.json', out / f'{name}_F.png', PPU,
              f'geometry.{name}_lowpoly', glow_png=out / f'{name}_glow.png')
    print(name, r)
