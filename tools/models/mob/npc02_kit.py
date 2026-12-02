# -*- coding: utf-8 -*-
"""NPC の組 npc02（酔いどれ・食べ物屋・墓守・鯨追いの見習い）の設計ファイルが共に使う小さな道具（12/02、手順 1）。
mobkit・ash_kit にない分だけ: 骨の支点を読む・east/west の絵も返す鏡写し・プレイヤーの比率の脚と腕（前へ曲げた腕は rod_x）・顔・書き出し。
前は -Z（顔は north の面）。1 単位 = 2 画素。"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build  # noqa: E402
from ash_kit import check, rod_x, rod_z, ramp, draw  # noqa: E402,F401

ROOT = Path(__file__).resolve().parents[3]
PPU = 2


def geo_path(name):
    return ROOT / f'src/main/resources/assets/skyabyss/geo/entity/{name}_lowpoly.geo.json'


def pivots(name):
    g = json.loads(geo_path(name).read_text(encoding='utf-8'))['minecraft:geometry'][0]['bones']
    return {b['name']: b['pivot'] for b in g}


def mir(b, name, bone=None):
    """X を反転した写し。mobkit.mirror は east/west の絵の前後を返さないので、ここで返す"""
    sw = {'armL': 'armR', 'armR': 'armL', 'foreL': 'foreR', 'foreR': 'foreL', 'legL': 'legR', 'legR': 'legL',
          'prop_l': 'prop_r', 'prop_r': 'prop_l'}
    m = mirror(b, name, bone or sw.get(b.bone, b.bone))
    for f in ('east', 'west'):
        if f in m.art:
            lines, pal, gl = m.art[f]
            m.art[f] = ([ln[::-1] for ln in lines], pal, gl)
    return m


def pair(b, name=None):
    """左の箱と、その鏡写し（名前の _l を _r に）"""
    return [b, mir(b, name or (b.name[:-2] + '_r' if b.name.endswith('_l') else b.name + '_r'))]


def M(c0, c1, pat='cloth', noise=0.3, **kw):
    d = {'ramp': ramp(c0, c1), 'pat': pat, 'noise': noise}
    d.update(kw)
    return d


def legs(pants, boot, boot_top=4.2, cuff=None, w=(0.05, 3.85), d=2.0):
    """プレイヤーの脚（0〜11.8）と靴。cuff = 靴の上の折り返しの素材"""
    b = [Box('leg_l', 'legL', [w[0], boot_top - 0.4, -d], [w[1], 11.9, d], pants),
         Box('boot_l', 'legL', [w[0] - 0.2, 0, -d - 0.4], [w[1] + 0.2, boot_top, d + 0.3], boot),
         Box('toe_l', 'legL', [w[0] - 0.1, 0, -d - 1.0], [w[1] + 0.1, 1.6, -d + 0.2], boot)]
    if cuff:
        b.append(Box('shin_l', 'legL', [w[0] - 0.3, boot_top - 0.6, -d - 0.5], [w[1] + 0.3, boot_top + 0.6, d + 0.4], cuff))
    out = []
    for x in b:
        out += pair(x)
    return out


def arm(pv, side, sleeve, hand, fore=None, bent=False, w=3.2, cuff=None, fore_len=None):
    """腕 1 本（side 'l' / 'r'）。上腕は armL、前腕と手は foreL。bent=True なら肘から手の受け口（prop_*）へ向けて曲げる"""
    s = 1 if side == 'l' else -1
    A = 'armL' if side == 'l' else 'armR'
    F = 'foreL' if side == 'l' else 'foreR'
    P = 'prop_l' if side == 'l' else 'prop_r'
    ax = pv[A][0]
    x0, x1 = sorted((ax - s * 0.3, ax + s * (w - 0.3)))
    c = (x0 + x1) / 2
    fore = fore or sleeve
    b = [Box(f'sleeve_{side}', A, [x0, 15.6, -w / 2 + 0.1], [x1, 21.8, w / 2 + 0.1], sleeve)]
    fw = w - 0.4
    if not bent:
        b += [Box(f'fore_{side}', F, [c - fw / 2, 11.4, -fw / 2 + 0.1], [c + fw / 2, 15.9, fw / 2 + 0.1], fore),
              Box(f'hand_{side}', F, [c - fw / 2 + 0.2, 9.6, -fw / 2 + 0.3], [c + fw / 2 - 0.2, 11.7, fw / 2 - 0.1], hand)]
        if cuff:
            b.append(Box(f'cuff_{side}', F, [c - fw / 2 - 0.2, 11.2, -fw / 2 - 0.1], [c + fw / 2 + 0.2, 12.4, fw / 2 + 0.3], cuff))
    else:
        E, Pp = pv[F], pv[P]
        dy, dz = Pp[1] - E[1], Pp[2] - E[2]
        ln = math.hypot(dy, dz)
        uy, uz = dy / ln, dz / ln
        S = (c, E[1] - uy * 0.8, E[2] - uz * 0.8)
        if fore_len is None:
            fore_len = ln - 0.1  # 手の中心が受け口の支点に来る長さ
        at = lambda t: (c, S[1] + uy * t, S[2] + uz * t)
        b += [rod_x(f'fore_{side}', F, S, at(fore_len), fw, fw, fore),
              rod_x(f'hand_{side}', F, at(fore_len - 0.3), at(fore_len + 2.1), fw - 0.4, fw - 0.4, hand)]
        if cuff:
            b.append(rod_x(f'cuff_{side}', F, at(fore_len - 1.4), at(fore_len - 0.1), fw + 0.4, fw + 0.4, cuff))
    return b


def head_box(face, pal, skin='sk'):
    h = Box('head', 'head', [-4, 21.6, -4], [4, 29.6, 4], skin)
    h.art['north'] = (face, pal, '')
    return h


def ears(skin='sk', y=(24.4, 26.4)):
    return pair(Box('ear_l', 'head', [3.9, y[0], -0.6], [4.6, y[1], 0.9], skin))


def run(name, model_fn, mats, glow=False):
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    boxes = model_fn()
    check(boxes, mats)
    r = build(boxes, mats, geo_path(name), out / f'{name}_F.geo.json', out / f'{name}_F.png', PPU,
              f'geometry.{name}_lowpoly', glow_png=out / f'{name}_glow.png')
    print(r)
